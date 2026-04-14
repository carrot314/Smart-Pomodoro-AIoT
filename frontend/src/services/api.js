const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8080";

export function getApiBaseUrl() {
  return API_BASE_URL;
}

export function getWsBaseUrl() {
  return API_BASE_URL.replace(/^http/, "ws");
}

export async function apiFetch(path, options = {}) {
  const token = localStorage.getItem("smartPomodoroToken");
  const headers = new Headers(options.headers || {});

  if (token) {
    headers.set("Authorization", `Token ${token}`);
  }

  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  const data = await response.json().catch(() => null);

  if (response.status === 401 || response.status === 403) {
    localStorage.removeItem("smartPomodoroToken");
    localStorage.removeItem("smartPomodoroUser");
    localStorage.removeItem("smartPomodoroTokenExpiry");
    window.location.href = "/login";
    return null;
  }

  if (!response.ok) {
    throw new Error(data?.detail || data?.error || data?.message || `API 請求失敗 (${response.status})`);
  }

  return data;
}

export function normalizeList(data) {
  if (!data) return [];
  if (Array.isArray(data)) return data;
  if (Array.isArray(data.results)) return data.results;
  return [];
}
