import { useEffect, useRef, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { useLanguage } from "../state/LanguageContext.jsx";

function parsePairingPayload(rawPayload) {
  try {
    return JSON.parse(rawPayload);
  } catch {
    return JSON.parse(String(rawPayload).replace(/'/g, '"'));
  }
}

function normalizeDiscoveredDevice(payload) {
  const chipId = payload.chip_id || payload.chipId || payload.id;
  const deviceType = payload.device_type || payload.type || "other";
  if (!chipId) return null;
  return { ...payload, chip_id: chipId, device_type: deviceType };
}

function getDeviceTypeLabel(deviceType) {
  if (deviceType === "camera") return "Camera";
  if (deviceType === "pomodoro") return "Pomodoro";
  return deviceType || "Other";
}

function getDisplayDeviceName(device) {
  const typeLabel = getDeviceTypeLabel(device.device_type);
  const suffix = `-${device.id || device.chip_id}`;
  const name = device.device_name || typeLabel;
  if (name.endsWith(suffix)) return typeLabel;
  return name;
}

export default function DevicesPage() {
  const { t } = useLanguage();
  const [pairedDevices, setPairedDevices] = useState([]);
  const [pendingDevices, setPendingDevices] = useState([]);
  const [isSearching, setIsSearching] = useState(true);
  const [message, setMessage] = useState("");
  const [pairingDeviceIds, setPairingDeviceIds] = useState(new Set());

  const socketRef = useRef(null);
  const pairingIdsRef = useRef(new Set());
  const pairedDeviceIdsRef = useRef(new Set());
  const reconnectTimerRef = useRef(null);

  async function loadDevices() {
    try {
      const data = await deviceApi.list();
      setPairedDevices(normalizeList(data));
    } catch {
      setPairedDevices([]);
    }
  }

  useEffect(() => {
    loadDevices();
    const timerId = window.setInterval(loadDevices, 3000);
    return () => window.clearInterval(timerId);
  }, []);

  useEffect(() => {
    const pairedIds = new Set(pairedDevices.map((device) => device.id));
    pairedDeviceIdsRef.current = pairedIds;
    setPendingDevices((current) => current.filter((device) => !pairedIds.has(device.chip_id)));
  }, [pairedDevices]);

  useEffect(() => {
    if (!isSearching) return undefined;

    let searchActive = true;

    async function startBackendSearch() {
      try {
        await deviceApi.setBroadcast("start");
      } catch (error) {
        console.warn("啟動廣播失敗 (可能已在執行中):", error);
      }
    }

    startBackendSearch();

    return () => {
      searchActive = false;
      // 離開頁面或是停止搜尋時，嘗試關閉廣播以節省資源
      deviceApi.setBroadcast("stop").catch(() => {});
    };
  }, [isSearching]);

  useEffect(() => {
    let shouldReconnect = true;
    async function connectPairingSocket() {
      if (!shouldReconnect || socketRef.current || !isSearching) return;
      setMessage("");
      let socket;
      try {
        socket = await deviceApi.createPairingSocket();
      } catch {
        if (shouldReconnect) reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
        return;
      }
      if (!shouldReconnect) { socket.close(); return; }
      socketRef.current = socket;
      socket.onmessage = (event) => {
        try {
          const device = normalizeDiscoveredDevice(parsePairingPayload(event.data));
          if (!device) return;
          setPendingDevices((current) => {
            if (current.some((item) => item.chip_id === device.chip_id)) return current;
            if (pairedDeviceIdsRef.current.has(device.chip_id)) return current;
            return [...current, device];
          });
        } catch { setMessage("Parsing failed"); }
      };
      socket.onerror = () => { setMessage("Connection failed"); };
      socket.onclose = () => {
        socketRef.current = null;
        if (shouldReconnect) reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
      };
    }
    connectPairingSocket();
    return () => {
      shouldReconnect = false;
      if (reconnectTimerRef.current) { window.clearTimeout(reconnectTimerRef.current); reconnectTimerRef.current = null; }
      socketRef.current?.close();
      socketRef.current = null;
    };
  }, [isSearching]);

  const [confirmingDevice, setConfirmingDevice] = useState(null);

  async function registerDevice(device, requestedByUser = false) {
    if (!requestedByUser) return;
    if (!device?.chip_id || pairingIdsRef.current.has(device.chip_id) || pairedDeviceIdsRef.current.has(device.chip_id)) return;
    pairingIdsRef.current.add(device.chip_id);
    setPairingDeviceIds((current) => new Set(current).add(device.chip_id));
    try {
      await deviceApi.create({
        id: device.chip_id,
        device_name: device.device_name || getDeviceTypeLabel(device.device_type),
        device_type: device.device_type || "other",
        is_active: true,
      });
      setMessage(t("pairingSuccess"));
      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
      loadDevices();
    } catch (error) {
      setMessage(error.message || t("pairingFailed"));
    } finally {
      pairingIdsRef.current.delete(device.chip_id);
      setPairingDeviceIds((current) => {
        const next = new Set(current);
        next.delete(device.chip_id);
        return next;
      });
    }
  }

  async function renameDevice(device) {
    const currentName = getDisplayDeviceName(device);
    const deviceName = window.prompt("New name:", currentName);
    if (!deviceName || deviceName === currentName) return;
    try {
      await deviceApi.update(device.id, { device_name: deviceName });
      loadDevices();
    } catch (error) { setMessage("Rename failed"); }
  }

  async function deleteDevice(device) {
    if (!window.confirm(`${t("delete")} ${getDisplayDeviceName(device)}?`)) return;
    try {
      await deviceApi.delete(device.id);
      loadDevices();
    } catch (error) { setMessage("Delete failed"); }
  }

  return (
    <>
      <PageHeader title={t("devices")} />

      {confirmingDevice && (
        <div className="modal-overlay">
          <div className="custom-modal animate-pop">
            <div className="modal-icon"><i className="fa-solid fa-circle-plus"></i></div>
            <h3>{t("pair")}: {getDeviceTypeLabel(confirmingDevice.device_type)}</h3>
            <p>{t("confirmPairing")}</p>
            <div className="modal-actions">
              <button className="btn-cancel" onClick={() => setConfirmingDevice(null)}>{t("cancel")}</button>
              <button className="btn-confirm" onClick={() => {
                registerDevice(confirmingDevice, true);
                setConfirmingDevice(null);
              }}>{t("pair")}</button>
            </div>
          </div>
        </div>
      )}

      <section className="device-stats">
        <div className="card device-stat-card"><div className="stat-info"><p>{t("pairedDevices")}</p><h3>{pairedDevices.length}</h3></div><div className="stat-icon icon-green-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>{t("pendingDevices")}</p><h3 className="text-blue">{pendingDevices.length}</h3></div><div className="stat-icon icon-blue-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>{t("totalDevices")}</p><h3>{pairedDevices.length + pendingDevices.length}</h3></div><div className="stat-icon icon-gray-bg"><i className="fa-solid fa-wifi" /></div></div>
      </section>

      {message && <p className="react-inline-message">{message}</p>}

      <div className="section-title">
        <div className="flex-between w-full">
          <h3>{t("pendingDevices")}</h3>
          <div className="flex-gap-2">
            <span className={`badge search-status-badge ${isSearching ? "badge-green pulsate" : "badge-gray"}`}>
              {isSearching ? t("searching") : t("disconnected")}
            </span>
            <button 
              className={`btn-icon-text ${isSearching ? "text-gray" : "text-blue"}`}
              onClick={() => setIsSearching(!isSearching)}
              title={isSearching ? t("stopSearch") : t("reSearch")}
            >
              <i className={`fa-solid ${isSearching ? "fa-circle-stop" : "fa-magnifying-glass"}`}></i>
              {isSearching ? t("stop") : t("reSearch")}
            </button>
          </div>
        </div>
        <p>{t("searchHint")}</p>
      </div>

      <div className="devices-grid">
        {pendingDevices.length === 0 && <p className="react-empty-state">{t("searchHint")}</p>}
        {pendingDevices.map((device) => (
          <div className="device-card card-blue" key={device.chip_id}>
            <div className="device-header"><h4 className="device-name">{getDisplayDeviceName(device)}</h4></div>
            <div className="device-body">
              <div className="device-row"><span className="label">{t("status")}</span><span className={`badge ${pairingDeviceIds.has(device.chip_id) ? "bg-blue" : "bg-gray"}`}>{pairingDeviceIds.has(device.chip_id) ? t("pairing") : t("pending")}</span></div>
            </div>
            <button className="btn-pair bg-blue w-full" type="button" disabled={pairingDeviceIds.has(device.chip_id)} onClick={() => setConfirmingDevice(device)}>
              {pairingDeviceIds.has(device.chip_id) ? t("pairing") : t("pair")}
            </button>
          </div>
        ))}
      </div>

      <div className="section-title mt-8"><h3>{t("pairedDevices")}</h3></div>
      <div className="devices-grid">
        {pairedDevices.length === 0 && <p className="react-empty-state">{t("noDevices")}</p>}
        {pairedDevices.map((device) => {
          const online = Boolean(device.is_online);
          return (
            <div className="device-card card-green" key={device.id}>
              <div className="device-header">
                <h4 className="device-name">
                  <span>{getDisplayDeviceName(device)}</span>
                  <span className="react-row-actions">
                    <button className="btn-edit" type="button" onClick={() => renameDevice(device)} title={t("rename")}><i className="fa-solid fa-pen" /></button>
                    <button className="btn-edit" type="button" onClick={() => deleteDevice(device)} title={t("delete")}><i className="fa-solid fa-trash" /></button>
                  </span>
                </h4>
              </div>
              <div className="device-body">
                <div className="device-row"><span className="label">{t("status")}</span><span className={`badge ${online ? "bg-green" : "bg-gray"}`}>{online ? t("online") : t("offline")}</span></div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
}
