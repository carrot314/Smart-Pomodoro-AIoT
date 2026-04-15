/**
 * apiConfig.js - 集中管理所有 API 與 WebSocket 的基礎位址 (包含自動端口探測)
 */

export const API_CONFIG = {
  httpBaseUrl: "",
  wsBaseUrl: "",
  isProbed: false,
  probePromise: null
};

// 常見的後端開發端口列表
const PROBE_PORTS = [8080, 8000, 8001];

/**
 * 自動探測後端位址
 */
export async function probeBackend() {
  if (API_CONFIG.isProbed) return;
  if (API_CONFIG.probePromise) return API_CONFIG.probePromise;

  API_CONFIG.probePromise = (async () => {
    // 1. 如果環境變數有強制指定，優先使用 (例如正式環境)
    const envUrl = import.meta.env.VITE_API_BASE_URL;
    if (envUrl) {
      API_CONFIG.httpBaseUrl = envUrl;
      API_CONFIG.wsBaseUrl = import.meta.env.VITE_WS_BASE_URL || envUrl.replace("http", "ws");
      API_CONFIG.isProbed = true;
      return;
    }

    // 2. 如果目前網頁本身就在後端端口上，使用相對路徑
    const currentPort = parseInt(window.location.port);
    if (PROBE_PORTS.includes(currentPort)) {
      API_CONFIG.httpBaseUrl = "";
      API_CONFIG.isProbed = true;
      console.log("[API Config] 已偵測到當前 Origin，自動鎖定相對路徑");
      return;
    }

    // 3. 否則，開始自動探測
    console.log("[API Config] 偵測環境中，正在探測後端服務器端口...");
    
    // 建立多個探測請求
    const probeRequests = PROBE_PORTS.map(async (port) => {
      const baseUrl = `http://localhost:${port}`;
      try {
        // 使用 HEAD 快速測試，並選擇一個允許 GET 的路徑 (/accounts/users/) 以獲得 200 OK
        await fetch(`${baseUrl}/accounts/users/`, { method: 'HEAD', mode: 'no-cors' });
        return { baseUrl, port };
      } catch (e) {
        return null;
      }
    });

    const results = await Promise.all(probeRequests);
    const found = results.find(r => r !== null);

    if (found) {
      API_CONFIG.httpBaseUrl = found.baseUrl;
      API_CONFIG.wsBaseUrl = `ws://localhost:${found.port}`;
      console.log(`[API Config] 自動探測成功：已連結至 ${API_CONFIG.httpBaseUrl}`);
    } else {
      console.warn("[API Config] 未偵測到運作中的後端，將使用預設值 8080");
      API_CONFIG.httpBaseUrl = "http://localhost:8080";
      API_CONFIG.wsBaseUrl = "ws://localhost:8080";
    }
    API_CONFIG.isProbed = true;
  })();

  return API_CONFIG.probePromise;
}

// 立即啟動初始探測
if (typeof window !== 'undefined') {
  probeBackend();
}
