/**
 * authApi.js - 處理所有認證相關請求
 */

const authApi = {
    /**
     * 登入
     */
    async login(payload) {
        // payload: { username, password }
        const data = await window.apiFetch('/accounts/login/', {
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
        // payload: { user_id, username, email, password }
        return await window.apiFetch('/accounts/register/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });
    },

    /**
     * 登出
     */
    async logout() {
        try {
            await window.apiFetch('/accounts/logout/', { method: 'POST' });
        } finally {
            localStorage.clear();
            window.location.href = "index.html";
        }
    }
};

window.authApi = authApi;
