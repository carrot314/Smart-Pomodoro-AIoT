/**
 * api.js - 統一 API 請求工具 (具備自動端口探測功能)
 */

(function() {
    let API_BASE_URL = window.API_BASE_URL || "";
    let isProbed = false;

    // 常見的後端開發端口列表
    const PROBE_PORTS = [8080, 8000, 8001];

    /**
     * 自動探測後端位址
     */
    async function probeBackend() {
        if (API_BASE_URL !== "" || isProbed) return;

        // 如果目前網頁本身就在這些端口上，就直接用相對路徑
        const currentPort = window.location.port;
        if (PROBE_PORTS.includes(parseInt(currentPort))) {
            API_BASE_URL = "";
            isProbed = true;
            console.log("[API] 已自動鎖定目前 Origin 作為 API 位址");
            return;
        }

        // 如果是 Live Server 或本地檔案，開始探測
        console.log("[API] 正在探測後端服務器...");
        
        // 建立多個探測請求，取最快回應的一個
        const probePromises = PROBE_PORTS.map(port => {
            const baseUrl = `http://localhost:${port}`;
            // 嘗試請求一個通常存在的路徑，設定極短的超時
            return fetch(`${baseUrl}/accounts/login/`, { method: 'HEAD', mode: 'no-cors' })
                .then(() => baseUrl)
                .catch(() => null);
        });

        const results = await Promise.all(probePromises);
        const foundBase = results.find(r => r !== null);

        if (foundBase) {
            API_BASE_URL = foundBase;
            console.log(`[API] 自動探測成功：已連結至 ${API_BASE_URL}`);
        } else {
            console.warn("[API] 未探測到運作中的後端服務，將使用預設路徑");
            API_BASE_URL = "http://localhost:8080"; // 最後的預設值
        }
        isProbed = true;
    }

    /**
     * 統一的 API 請求函式
     */
    async function apiFetch(path, options = {}) {
        // 確保發送請求前已完成探測
        if (!isProbed) {
            await probeBackend();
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
            const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
            
            if (response.status === 401 || response.status === 403) {
                console.warn("認證失效，即將導回登入頁面");
                localStorage.removeItem("smartPomodoroToken");
                localStorage.removeItem("smartPomodoroUser");
                window.location.href = "index.html";
                return null;
            }

            const data = await response.json().catch(() => null);
            if (!response.ok) {
                throw new Error(data?.detail || `API 請求失敗 (${response.status})`);
            }
            return data;
        } catch (error) {
            console.error(`[API Error] ${path}:`, error);
            throw error;
        }
    }

    function checkTokenExpiry() {
        // ... 原有的 Token 檢查邏輯 ...
        const expiry = localStorage.getItem("smartPomodoroTokenExpiry");
        if (expiry && new Date() > new Date(expiry)) {
            localStorage.clear();
            window.location.href = "index.html";
        }
    }

    // 將 API_BASE_URL 暴露出來以便偵錯
    window.getApiBaseUrl = () => API_BASE_URL;
    window.apiFetch = apiFetch;
    window.checkTokenExpiry = checkTokenExpiry;

    // 立即啟動初始探測
    probeBackend();
})();
