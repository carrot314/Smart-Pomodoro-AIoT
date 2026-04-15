/**
 * api.js - 基礎 API 請求封裝
 */
import { API_CONFIG, probeBackend } from '../config/apiConfig';

/**
 * 核心 API 請求函式
 */
export async function apiFetch(path, options = {}) {
  // 確保在請求前完成探測
  if (!API_CONFIG.isProbed) {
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
    const fullUrl = `${API_CONFIG.httpBaseUrl}${path}`;
    const response = await fetch(fullUrl, { ...options, headers });
    
    if (response.status === 401 || response.status === 403) {
      console.warn("認證失效，清除數據並導回登入頁");
      localStorage.removeItem("smartPomodoroToken");
      localStorage.removeItem("smartPomodoroUser");
      window.location.href = "/";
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

/**
 * 獲取基礎 WebSocket URL
 */
export function getWsBaseUrl() {
  return API_CONFIG.wsBaseUrl;
}

/**
 * 規格化列表數據：處理 DRF 分頁格式
 */
export function normalizeList(data) {
  if (!data) return [];
  if (Array.isArray(data)) return data;
  if (data.results && Array.isArray(data.results)) return data.results;
  return [];
}

/**
 * 規格化單一對象數據
 */
export function normalizeItem(data) {
  if (!data) return null;
  if (data.data !== undefined) return data.data;
  return data;
}
