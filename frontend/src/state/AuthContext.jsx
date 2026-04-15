import { createContext, useContext, useMemo, useState } from "react";
import { apiFetch } from "../services/api.js";

const AuthContext = createContext(null);

function readUser() {
  try {
    return JSON.parse(localStorage.getItem("smartPomodoroUser") || "null");
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("smartPomodoroToken"));
  const [user, setUser] = useState(readUser);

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
    localStorage.removeItem("smartPomodoroToken");
    localStorage.removeItem("smartPomodoroUser");
    localStorage.removeItem("smartPomodoroTokenExpiry");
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
