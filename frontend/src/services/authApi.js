/**
 * authApi.js - 處理所有認證相關請求
 */
import { apiFetch } from './api';

export const authApi = {
  /**
   * 登入
   */
  async login(payload) {
    const data = await apiFetch('/accounts/login/', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
    if (data) {
      localStorage.setItem("smartPomodoroToken", data.token);
      localStorage.setItem("smartPomodoroUser", JSON.stringify(data.user));
      localStorage.setItem("smartPomodoroTokenExpiry", data.expiry);
    }
    return data;
  },

  /**
   * 註冊
   */
  async register(payload) {
    return await apiFetch('/accounts/register/', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  },

  /**
   * 登出
   */
  async logout() {
    try {
      await apiFetch('/accounts/logout/', { method: 'POST' });
    } finally {
      localStorage.clear();
      window.location.href = "/";
    }
  }
};
