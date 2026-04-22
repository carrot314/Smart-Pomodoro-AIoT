/**
 * Central API configuration.
 *
 * Order:
 * 1. VITE_API_BASE_URL / VITE_WS_BASE_URL, when explicitly provided.
 * 2. Auto-probe likely backend ports, with 8080 first because backend/run.sh
 *    currently starts Django on 8080.
 * 3. Fall back to 8080 only when no probe target responds.
 */

export const API_CONFIG = {
  httpBaseUrl: "",
  wsBaseUrl: "",
  isProbed: false,
  probePromise: null,
};

const DEFAULT_PROBE_PORTS = [8080, 8000, 8001];

function getProbePorts() {
  const rawPorts = import.meta.env.VITE_API_PROBE_PORTS;

  if (!rawPorts) return DEFAULT_PROBE_PORTS;

  const ports = rawPorts
    .split(",")
    .map((port) => Number.parseInt(port.trim(), 10))
    .filter((port) => Number.isInteger(port) && port > 0);

  return ports.length > 0 ? ports : DEFAULT_PROBE_PORTS;
}

function toWsBaseUrl(httpBaseUrl) {
  return httpBaseUrl.replace(/^http/i, "ws");
}

async function canReachBackend(baseUrl) {
  try {
    await fetch(`${baseUrl}/accounts/users/`, {
      method: "HEAD",
      mode: "no-cors",
      cache: "no-store",
    });
    return true;
  } catch {
    return false;
  }
}

export async function probeBackend() {
  if (API_CONFIG.isProbed) return;
  if (API_CONFIG.probePromise) return API_CONFIG.probePromise;

  API_CONFIG.probePromise = (async () => {
    const envUrl = import.meta.env.VITE_API_BASE_URL;

    if (envUrl) {
      API_CONFIG.httpBaseUrl = envUrl;
      API_CONFIG.wsBaseUrl = import.meta.env.VITE_WS_BASE_URL || toWsBaseUrl(envUrl);
      API_CONFIG.isProbed = true;
      return;
    }

    const probePorts = getProbePorts();
    const currentPort = Number.parseInt(window.location.port, 10);

    if (probePorts.includes(currentPort)) {
      API_CONFIG.httpBaseUrl = "";
      API_CONFIG.wsBaseUrl = `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}`;
      API_CONFIG.isProbed = true;
      return;
    }

    let found = null;

    for (const port of probePorts) {
      const baseUrl = `http://localhost:${port}`;
      const isReachable = await canReachBackend(baseUrl);

      if (isReachable) {
        found = { baseUrl, port };
        break;
      }
    }

    if (found) {
      API_CONFIG.httpBaseUrl = found.baseUrl;
      API_CONFIG.wsBaseUrl = `ws://localhost:${found.port}`;
    } else {
      API_CONFIG.httpBaseUrl = "http://localhost:8080";
      API_CONFIG.wsBaseUrl = "ws://localhost:8080";
      console.warn("[API Config] No backend probe matched. Falling back to localhost:8080.");
    }

    API_CONFIG.isProbed = true;
  })();

  return API_CONFIG.probePromise;
}

if (typeof window !== "undefined") {
  probeBackend();
}
