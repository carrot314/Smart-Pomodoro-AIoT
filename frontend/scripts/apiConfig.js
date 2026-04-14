/**
 * apiConfig.js - 集中管理所有 API 與 WebSocket 的基礎位址
 */

const API_CONFIG = {
    // 預設後端位址，會由初始化探測邏輯自動更新
    httpBaseUrl: "http://localhost:8080",
    wsBaseUrl: "ws://localhost:8080",
    isProbed: false
};

/**
 * 自動探測後端是否存在於 8000 或 8080 端口
 */
async function probeApiBase() {
    if (API_CONFIG.isProbed) return;

    const ports = [8080, 8000];
    const currentPort = parseInt(window.location.port);

    // 如果當前網頁就在後端端口上，直接使用相對路徑
    if (ports.includes(currentPort)) {
        API_CONFIG.httpBaseUrl = "";
        API_CONFIG.wsBaseUrl = `ws://${window.location.host}`;
        API_CONFIG.isProbed = true;
        return;
    }

    // 否則，進行快速探測
    for (const port of ports) {
        try {
            const baseUrl = `http://localhost:${port}`;
            // 使用 HEAD 請求快速檢查
            const resp = await fetch(`${baseUrl}/accounts/login/`, { method: 'HEAD', mode: 'no-cors' });
            API_CONFIG.httpBaseUrl = baseUrl;
            API_CONFIG.wsBaseUrl = `ws://localhost:${port}`;
            API_CONFIG.isProbed = true;
            console.log(`[Config] API 自動鎖定於：${baseUrl}`);
            break;
        } catch (e) {
            continue;
        }
    }

    if (!API_CONFIG.isProbed) {
        console.warn("[Config] 未偵測到後端，使用預設值 8080");
        API_CONFIG.isProbed = true; // 避免重複探測
    }
}

// 立即啟動探測
probeApiBase();

// 暴露給全局使用
window.API_CONFIG = API_CONFIG;
window.probeApiBase = probeApiBase;
