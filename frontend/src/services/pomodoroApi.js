/**
 * pomodoroApi.js - 處理番茄鐘專注紀錄
 */
import { apiFetch } from './api';

export const pomodoroApi = {
  /**
   * 後端狀態標記 (可依環境變數或探測結果修正)
   */
  isAvailable: false,

  /**
   * 獲取歷史紀錄
   */
  async list() {
    if (!this.isAvailable) {
      console.warn("後端 /pomodoros/ 路由尚未掛載");
      return null;
    }
    return await apiFetch('/pomodoros/');
  },

  /**
   * 新增一筆紀錄
   */
  async create(payload) {
    if (!this.isAvailable) return null;
    return await apiFetch('/pomodoros/', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  }
};
