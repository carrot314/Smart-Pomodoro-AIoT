/**
 * api.js - 基礎 API 請求封裝
 */

async function apiFetch(path, options = {}) {
    // 確保探測已完成
    if (!window.API_CONFIG || !window.API_CONFIG.isProbed) {
        await window.probeApiBase();
    }

    const token = localStorage.getItem("smartPomodoroToken");
    const headers = new Headers(options.headers || {});

    if (token) {
        headers.set("Authorization", `Token ${token}`);
    }

    if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
    }

    try {
        const fullUrl = `${window.API_CONFIG.httpBaseUrl}${path}`;
        const response = await fetch(fullUrl, { ...options, headers });
        
        if (response.status === 401 || response.status === 403) {
            console.warn("認證失效，即將導回登入頁面");
            localStorage.removeItem("smartPomodoroToken");
            localStorage.removeItem("smartPomodoroUser");
            window.location.href = "index.html";
            return null;
        }

        const data = await response.json().catch(() => null);
        if (!response.ok) {
            throw new Error(data?.detail || `API 失敗 (${response.status})`);
        }
        return data;
    } catch (error) {
        console.error(`[API Error] ${path}:`, error);
        throw error;
    }
}

function checkTokenExpiry() {
    const expiry = localStorage.getItem("smartPomodoroTokenExpiry");
    if (expiry && new Date() > new Date(expiry)) {
        localStorage.clear();
        window.location.href = "index.html";
    }
}

window.apiFetch = apiFetch;
window.checkTokenExpiry = checkTokenExpiry;
