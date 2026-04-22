/**
 * userApi.js - 處理個人資料相關請求
 */

const userApi = {
    /**
     * 獲取指定使用者資料
     */
    async get(userId) {
        return await window.apiFetch(`/accounts/users/${userId}/`);
    },

    /**
     * 更新個人資料
     */
    async update(userId, payload) {
        return await window.apiFetch(`/accounts/users/${userId}/`, {
            method: 'PUT',
            body: JSON.stringify(payload)
        });
    },

    /**
     * 檢查 ID 是否可用
     */
    async check(userIdOrEmail) {
        return await window.apiFetch(`/accounts/users/check/${userIdOrEmail}/`);
    }
};

window.userApi = userApi;
