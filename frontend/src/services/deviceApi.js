/**
 * deviceApi.js - 處理所有 IoT 裝置相關請求
 */
import { apiFetch, resolveWsBaseUrl } from './api';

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
   * 取得單一裝置
   */
  async get(deviceId) {
    return await apiFetch(`/devices/${deviceId}/`);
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
   * ESP32 查詢裝置 key 產生狀態
   */
  async checkKey(deviceId) {
    return await apiFetch(`/devices/check_key/${deviceId}/`);
  },

  /**
   * 獲取廣播搜尋狀態
   */
  async getBroadcastStatus() {
    const data = await apiFetch('/devices/broadcast/');
    return Boolean(data?.is_broadcasting);
  },

  /**
   * 切換廣播搜尋 (start/stop)
   */
  async setBroadcast(action) {
    const isBroadcasting = await this.getBroadcastStatus();

    if (action === 'start' && isBroadcasting) {
      return { status: '廣播已經在執行中', is_broadcasting: true };
    }

    if (action === 'stop' && !isBroadcasting) {
      return { status: '廣播目前沒有在執行', is_broadcasting: false };
    }

    return await apiFetch('/devices/broadcast/', {
      method: 'POST',
      body: JSON.stringify({ action })
    });
  },

  /**
   * 建立配對 WebSocket
   */
  async createPairingSocket() {
    const wsBaseUrl = await resolveWsBaseUrl();
    const url = `${wsBaseUrl}/devices/ws/pairing/`;
    const socket = new WebSocket(url);
    socket.pairingUrl = url;
    return socket;
  },

  /**
   * 裝置狀態 WebSocket：裝置連線後會更新 is_online 與 last_seen
   */
  async createStatusSocket(deviceId) {
    const wsBaseUrl = await resolveWsBaseUrl();
    const url = `${wsBaseUrl}/devices/ws/status/${deviceId}/`;
    return new WebSocket(url);
  }
};
