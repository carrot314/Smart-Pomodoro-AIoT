const API_BASE_URL = window.API_BASE_URL || "http://localhost:8080";

/**
 * 統一的 API 請求函式
 * @param {string} path - API 路徑 (例如 /accounts/login/)
 * @param {Object} options - fetch 選項
 * @returns {Promise<any>} - 回傳 JSON 資料
 */
async function apiFetch(path, options = {}) {
    const token = localStorage.getItem("smartPomodoroToken");
    const headers = new Headers(options.headers || {});

    // 如果有 Token 則加入 Authorization Header
    if (token) {
        headers.set("Authorization", `Token ${token}`);
    }

    // 如果不是 FormData 且沒設定 Content-Type，則預設為 application/json
    if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
        headers.set("Content-Type", "application/json");
    }

    try {
        const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
        
        // 處理 401/403 授權失敗
        if (response.status === 401 || response.status === 403) {
            console.warn("認證失效，即將導回登入頁面");
            localStorage.removeItem("smartPomodoroToken");
            localStorage.removeItem("smartPomodoroUser");
            localStorage.removeItem("smartPomodoroTokenExpiry");
            window.location.href = "index.html";
            return null;
        }

        const data = await response.json().catch(() => null);

        if (!response.ok) {
            const errorMsg = data?.detail || data?.error || data?.message || `API 請求失敗 (${response.status})`;
            throw new Error(errorMsg);
        }

        return data;
    } catch (error) {
        console.error(`[API Error] ${path}:`, error);
        throw error;
    }
}

// 檢查 Token 是否過期
function checkTokenExpiry() {
    const expiry = localStorage.getItem("smartPomodoroTokenExpiry");
    if (expiry) {
        const expiryDate = new Date(expiry);
        if (new Date() > expiryDate) {
            console.warn("Token 已過期");
            localStorage.removeItem("smartPomodoroToken");
            localStorage.removeItem("smartPomodoroUser");
            localStorage.removeItem("smartPomodoroTokenExpiry");
            window.location.href = "index.html";
        }
    }
}

// 導出全局變數以供其他腳本使用
window.apiFetch = apiFetch;
window.checkTokenExpiry = checkTokenExpiry;
