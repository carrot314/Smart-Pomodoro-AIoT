/**
 * deviceApi.js - 處理所有 IoT 裝置相關請求
 */
import { apiFetch } from './api';
import { API_CONFIG } from '../config/apiConfig';

export const deviceApi = {
  /**
   * 獲取裝置列表
   */
  async list(params = {}) {
    const query = new URLSearchParams(params).toString();
    const url = `/devices/${query ? '?' + query : ''}`;
    return await apiFetch(url);
  },

  /**
   * 註冊/配對新裝置
   */
  async create(payload) {
    return await apiFetch('/devices/', {
      method: 'POST',
      body: JSON.stringify(payload)
    });
  },

  /**
   * 更新裝置名稱
   */
  async update(deviceId, payload) {
    return await apiFetch(`/devices/${deviceId}/`, {
      method: 'PATCH',
      body: JSON.stringify(payload)
    });
  },

  /**
   * 刪除裝置
   */
  async delete(deviceId) {
    return await apiFetch(`/devices/${deviceId}/`, {
      method: 'DELETE'
    });
  },

  /**
   * 獲取廣播搜尋狀態
   */
  async getBroadcastStatus() {
    const data = await apiFetch('/devices/broadcast/');
    return data.is_running;
  },

  /**
   * 切換廣播搜尋 (start/stop)
   */
  async setBroadcast(action) {
    return await apiFetch('/devices/broadcast/', {
      method: 'POST',
      body: JSON.stringify({ action })
    });
  },

  /**
   * 建立配對 WebSocket
   */
  createPairingSocket() {
    const url = `${API_CONFIG.wsBaseUrl}/devices/ws/pairing/`;
    return new WebSocket(url);
  }
};
