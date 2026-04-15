import { apiFetch } from "./api";

function persistAuth(data) {
  if (!data?.token || !data?.user) {
    throw new Error("登入回應缺少認證 token 或用戶資訊");
  }

  localStorage.setItem("smartPomodoroToken", data.token);
  localStorage.setItem("smartPomodoroUser", JSON.stringify(data.user));

  if (data.expiry) {
    localStorage.setItem("smartPomodoroTokenExpiry", data.expiry);
  } else {
    localStorage.removeItem("smartPomodoroTokenExpiry");
  }
}

export const authApi = {
  async login(payload) {
    const data = await apiFetch("/accounts/login/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    persistAuth(data);
    return data;
  },

  async register(payload) {
    const data = await apiFetch("/accounts/register/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    persistAuth(data);
    return data;
  },

  async logout() {
    try {
      await apiFetch("/accounts/logout/", { method: "POST" });
    } finally {
      localStorage.removeItem("smartPomodoroToken");
      localStorage.removeItem("smartPomodoroUser");
      localStorage.removeItem("smartPomodoroTokenExpiry");
    }
  },
};
