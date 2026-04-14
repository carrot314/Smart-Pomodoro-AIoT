/**
 * pomodoroApi.js - 處理番茄鐘專注紀錄
 */

const pomodoroApi = {
    /**
     * 後端狀態標記
     */
    isAvailable: false,

    /**
     * 獲取歷史紀錄
     */
    async list() {
        if (!this.isAvailable) {
            console.warn("後端 /pomodoros/ 路由尚未開放，將使用本地模擬數據");
            return null;
        }
        return await window.apiFetch('/pomodoros/');
    },

    /**
     * 新增一筆紀錄
     */
    async create(payload) {
        if (!this.isAvailable) return null;
        return await window.apiFetch('/pomodoros/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });
    }
};

window.pomodoroApi = pomodoroApi;
