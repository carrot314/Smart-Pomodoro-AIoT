/**
 * api.js - 基礎 API 請求封裝
 */
import { API_CONFIG, probeBackend } from '../config/apiConfig';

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
