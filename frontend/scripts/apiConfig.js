/**
 * apiConfig.js - 傳統腳本版 (Global Variable 版)
 */

window.API_CONFIG = {
    httpBaseUrl: "http://localhost:8080",
    wsBaseUrl: "ws://localhost:8080",
    isProbed: false
};

/**
 * 自動探測探測函式
 */
window.probeApiBase = async function() {
    if (window.API_CONFIG.isProbed) return;

    const ports = [8080, 8000];
    const currentPort = parseInt(window.location.port);

    if (ports.includes(currentPort)) {
        window.API_CONFIG.httpBaseUrl = "";
        window.API_CONFIG.wsBaseUrl = `ws://${window.location.host}`;
        window.API_CONFIG.isProbed = true;
        return;
    }

    console.log("[Config] 傳統頁面探測中...");
    
    for (const port of ports) {
        try {
            const baseUrl = `http://localhost:${port}`;
            // 使用 GET 路徑獲取 200 OK
            await fetch(`${baseUrl}/accounts/users/`, { method: 'HEAD', mode: 'no-cors' });
            window.API_CONFIG.httpBaseUrl = baseUrl;
            window.API_CONFIG.wsBaseUrl = `ws://localhost:${port}`;
            window.API_CONFIG.isProbed = true;
            console.log(`[Config] 傳統頁面已鎖定：${baseUrl}`);
            return;
        } catch (e) {
            continue;
        }
    }

    window.API_CONFIG.isProbed = true;
};

// 立即執行初始探測
window.probeApiBase();
