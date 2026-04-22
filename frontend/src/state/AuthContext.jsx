import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { apiFetch } from "../services/api.js";

const AuthContext = createContext(null);

function isDemoUser(user) {
  if (!user || typeof user !== "object") return false;
  return typeof user.profile_picture === "string" && user.profile_picture.includes("i.pravatar.cc");
}

function readUser() {
  try {
    const user = JSON.parse(localStorage.getItem("smartPomodoroUser") || "null");

    if (isDemoUser(user)) {
      localStorage.removeItem("smartPomodoroUser");
      return null;
    }

    return user;
  } catch {
    localStorage.removeItem("smartPomodoroUser");
    return null;
  }
}

function clearAuthStorage() {
  localStorage.removeItem("smartPomodoroToken");
  localStorage.removeItem("smartPomodoroUser");
  localStorage.removeItem("smartPomodoroTokenExpiry");
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("smartPomodoroToken"));
  const [user, setUser] = useState(() => {
    const storedToken = localStorage.getItem("smartPomodoroToken");

    if (!storedToken) {
      localStorage.removeItem("smartPomodoroUser");
      localStorage.removeItem("smartPomodoroTokenExpiry");
      return null;
    }

    return readUser();
  });

  useEffect(() => {
    if (token) return;

    clearAuthStorage();
    setUser(null);
  }, [token]);

  useEffect(() => {
    function syncAuthFromStorage() {
      const storedToken = localStorage.getItem("smartPomodoroToken");
      const storedUser = readUser();

      if (!storedToken || !storedUser) {
        clearAuthStorage();
        setToken(null);
        setUser(null);
        return;
      }

      setToken((currentToken) => (currentToken === storedToken ? currentToken : storedToken));
      setUser(storedUser);
    }

    syncAuthFromStorage();

    window.addEventListener("storage", syncAuthFromStorage);
    window.addEventListener("focus", syncAuthFromStorage);
    document.addEventListener("visibilitychange", syncAuthFromStorage);

    const intervalId = window.setInterval(syncAuthFromStorage, 1000);

    return () => {
      window.removeEventListener("storage", syncAuthFromStorage);
      window.removeEventListener("focus", syncAuthFromStorage);
      document.removeEventListener("visibilitychange", syncAuthFromStorage);
      window.clearInterval(intervalId);
    };
  }, []);

  function persistAuth(data) {
    if (!data?.token || !data?.user) {
      throw new Error("登入回應缺少認證 token 或用戶資訊");
    }
    localStorage.setItem("smartPomodoroToken", data.token);
    if (data.expiry) localStorage.setItem("smartPomodoroTokenExpiry", data.expiry);
    if (data.user) localStorage.setItem("smartPomodoroUser", JSON.stringify(data.user));
    setToken(data.token);
    setUser(data.user || null);
  }

  async function login(payload) {
    const data = await apiFetch("/accounts/login/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    persistAuth(data);
    return data;
  }

  async function register(payload) {
    const data = await apiFetch("/accounts/register/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    persistAuth(data);
    return data;
  }

  async function logout() {
    try {
      if (token) {
        await apiFetch("/accounts/logout/", { method: "POST" });
      }
    } catch {
      // Token cleanup still happens locally.
    }
    clearAuthStorage();
    setToken(null);
    setUser(null);
  }

  const value = useMemo(() => ({
    isAuthenticated: Boolean(token),
    token,
    user,
    setUser,
    login,
    register,
    logout,
  }), [token, user]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
