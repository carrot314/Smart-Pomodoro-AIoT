/**
 * deviceApi.js - 處理所有 IoT 裝置相關請求
 */

const deviceApi = {
    /**
     * 獲取裝置列表
     */
    async list() {
        return await window.apiFetch('/devices/');
    },

    /**
     * 註冊/配對新裝置
     */
    async create(payload) {
        return await window.apiFetch('/devices/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });
    },

    /**
     * 更新裝置名稱
     */
    async update(deviceId, payload) {
        return await window.apiFetch(`/devices/${deviceId}/`, {
            method: 'PATCH',
            body: JSON.stringify(payload)
        });
    },

    /**
     * 刪除裝置
     */
    async delete(deviceId) {
        return await window.apiFetch(`/devices/${deviceId}/`, {
            method: 'DELETE'
        });
    },

    /**
     * 獲取廣播搜尋狀態
     */
    async getBroadcastStatus() {
        const data = await window.apiFetch('/devices/broadcast/');
        return data.is_running;
    },

    /**
     * 切換廣播搜尋 (start/stop)
     */
    async setBroadcast(action) {
        return await window.apiFetch('/devices/broadcast/', {
            method: 'POST',
            body: JSON.stringify({ action })
        });
    },

    /**
     * 建立配對 WebSocket
     */
    createPairingSocket() {
        const url = `${window.API_CONFIG.wsBaseUrl}/devices/ws/pairing/`;
        return new WebSocket(url);
    }
};

window.deviceApi = deviceApi;
