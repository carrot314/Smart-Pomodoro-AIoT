/**
 * api.js - 基礎 API 請求封裝
 */
import { API_CONFIG, probeBackend } from '../config/apiConfig.js';

const FIELD_LABELS = {
  id: "裝置芯片ID",
  device_name: "裝置名稱",
  device_type: "裝置類型",
  id_or_email: "帳號或 Email",
  user_id: "帳號",
  username: "顯示名稱",
  email: "Email",
  password: "密碼",
  non_field_errors: "錯誤",
  detail: "錯誤",
};

const HIDDEN_ERROR_FIELDS = new Set([
  "code",
  "status",
  "status_code",
  "statusCode",
]);

function normalizeApiMessage(message) {
  const text = String(message || "").trim();
  const compactText = text.replace(/\s+/g, " ");

  if (
    compactText.includes("使用者 已經存在") ||
    compactText.includes("使用者已經存在") ||
    compactText.includes("user id") && compactText.includes("已經存在") ||
    compactText.toLowerCase().includes("user already exists")
  ) {
    return "該使用者已存在";
  }

  return text;
}

function joinMessages(value) {
  if (Array.isArray(value)) {
    return value.map(joinMessages).filter(Boolean).join("、");
  }

  if (value && typeof value === "object") {
    const messageLikeValue = value.detail || value.error || value.message || value.string;
    if (messageLikeValue) return joinMessages(messageLikeValue);

    return formatApiError(value, undefined, { allowFallback: false });
  }

  return value === undefined || value === null ? "" : normalizeApiMessage(value);
}

export function formatApiError(data, status, options = {}) {
  const { allowFallback = true } = options;
  const fallback = allowFallback ? "操作失敗，請確認輸入資料後再試一次。" : "";

  if (!data) return fallback;

  if (typeof data === "string") return data;

  if (Array.isArray(data)) {
    const message = data.map(joinMessages).filter(Boolean).join("\n");
    return message || fallback;
  }

  if (data.detail) return joinMessages(data.detail);
  if (data.error) return joinMessages(data.error);
  if (data.message) return joinMessages(data.message);

  if (typeof data === "object") {
    const message = Object.entries(data)
      .filter(([field]) => !HIDDEN_ERROR_FIELDS.has(field))
      .map(([field, value]) => {
        const text = joinMessages(value);
        if (!text) return "";
        return `${FIELD_LABELS[field] || field}：${text}`;
      })
      .filter(Boolean)
      .join("\n");

    if (message) return message;
  }

  return fallback;
}

export class ApiError extends Error {
  constructor(message, { status, data, path } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.data = data;
    this.path = path;
  }
}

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
      localStorage.removeItem("smartPomodoroTokenExpiry");
      window.location.href = "/login";
      return null;
    }

    const data = await response.json().catch(() => null);
    if (!response.ok) {
      throw new ApiError(formatApiError(data, response.status), {
        status: response.status,
        data,
        path,
      });
    }
    return data;
  } catch (error) {
    if (!(error instanceof ApiError && error.status >= 400 && error.status < 500)) {
      console.error(`[API Error] ${path}:`, error);
    }
    throw error;
  }
}

/**
 * 獲取基礎 WebSocket URL
 */
export function getWsBaseUrl() {
  return API_CONFIG.wsBaseUrl;
}

export async function resolveWsBaseUrl() {
  if (!API_CONFIG.isProbed) {
    await probeBackend();
  }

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

/**
 * 將後端返回的相對媒體路徑（/media/...）補上 httpBaseUrl，
 * 避免前端從 Vite dev server port 去讀媒體檔案。
 */
export function getMediaUrl(path) {
  if (!path) return null;
  if (/^https?:\/\//i.test(path)) return path;
  return `${API_CONFIG.httpBaseUrl}${path}`;
}
