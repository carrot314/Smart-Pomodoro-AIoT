import { useEffect, useRef, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";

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

  return {
    ...payload,
    chip_id: chipId,
    device_type: deviceType,
  };
}

export default function DevicesPage() {
  const [pairedDevices, setPairedDevices] = useState([]);
  const [pendingDevices, setPendingDevices] = useState([]);
  const [isSearching, setIsSearching] = useState(true);
  const [message, setMessage] = useState("");
  const [socketStatus, setSocketStatus] = useState("connecting");
  const [socketUrl, setSocketUrl] = useState("");
  const [lastPayload, setLastPayload] = useState("");
  const socketRef = useRef(null);
  const pairingIdsRef = useRef(new Set());
  const pairedDeviceIdsRef = useRef(new Set());
  const reconnectTimerRef = useRef(null);

  async function loadDevices() {
    try {
      const data = await deviceApi.list();
      setPairedDevices(normalizeList(data));
    } catch (error) {
      setMessage(error.message || "裝置列表載入失敗");
      setPairedDevices([]);
    }
  }

  useEffect(() => {
    loadDevices();

    const timerId = window.setInterval(loadDevices, 3000);

    return () => window.clearInterval(timerId);
  }, []);

  useEffect(() => {
    pairedDeviceIdsRef.current = new Set(pairedDevices.map((device) => device.id));
  }, [pairedDevices]);

  useEffect(() => {
    let shouldReconnect = true;

    if (!isSearching) {
      setSocketStatus("closed");
      socketRef.current?.close();
      socketRef.current = null;
      return undefined;
    }

    async function connectPairingSocket() {
      if (!shouldReconnect || socketRef.current) return;

      let socket;

      try {
        setSocketStatus("connecting");
        socket = await deviceApi.createPairingSocket();
      } catch {
        setSocketStatus("error");
        setMessage("配對 WebSocket 連線失敗");
        if (shouldReconnect) {
          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
        }
        return;
      }

      if (!shouldReconnect) {
        socket.close();
        return;
      }

      socketRef.current = socket;
      setSocketUrl(socket.pairingUrl || "");

      socket.onopen = () => {
        setSocketStatus("connected");
        setMessage("WebSocket 已連線，等待設備 UDP 廣播。");
      };
      socket.onmessage = (event) => {
        try {
          setLastPayload(event.data);
          const device = normalizeDiscoveredDevice(parsePairingPayload(event.data));
          if (!device) return;

          setPendingDevices((current) => {
            if (current.some((item) => item.chip_id === device.chip_id)) return current;
            if (pairedDeviceIdsRef.current.has(device.chip_id)) return current;
            return [...current, device];
          });
          registerDevice(device);
        } catch {
          setSocketStatus("error");
          setMessage("配對訊息解析失敗");
        }
      };
      socket.onerror = () => {
        setSocketStatus("error");
        setMessage("配對 WebSocket 連線失敗");
      };
      socket.onclose = () => {
        socketRef.current = null;

        if (shouldReconnect) {
          setSocketStatus("reconnecting");
          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
        } else {
          setSocketStatus("closed");
        }
      };
    }

    connectPairingSocket();

    return () => {
      shouldReconnect = false;
      if (reconnectTimerRef.current) {
        window.clearTimeout(reconnectTimerRef.current);
        reconnectTimerRef.current = null;
      }
      socketRef.current?.close();
      socketRef.current = null;
      setSocketStatus("closed");
    };
  }, [isSearching]);

  async function registerDevice(device) {
    if (!device?.chip_id || pairingIdsRef.current.has(device.chip_id) || pairedDeviceIdsRef.current.has(device.chip_id)) return;
    pairingIdsRef.current.add(device.chip_id);

    try {
      const result = await deviceApi.create({
        id: device.chip_id,
        device_name: device.device_name || `${device.device_type || "other"}-${device.chip_id}`,
        device_type: device.device_type || "other",
        is_active: true,
      });
      setMessage(result?.key ? `配對成功，裝置金鑰：${result.key}` : "配對成功");
      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
      loadDevices();
    } catch (error) {
      setMessage(error.message || "配對失敗");
    } finally {
      pairingIdsRef.current.delete(device.chip_id);
    }
  }

  async function renameDevice(device) {
    const deviceName = window.prompt("請輸入新的裝置名稱：", device.device_name);
    if (!deviceName || deviceName === device.device_name) return;
    try {
      await deviceApi.update(device.id, { device_name: deviceName });
      loadDevices();
    } catch (error) {
      setMessage(error.message || "更新名稱失敗");
    }
  }

  async function deleteDevice(device) {
    if (!window.confirm(`確定刪除 ${device.device_name}？`)) return;
    try {
      await deviceApi.delete(device.id);
      loadDevices();
    } catch (error) {
      setMessage(error.message || "刪除失敗");
    }
  }

  return (
    <>
      <PageHeader title="裝置管理" subtitle="管理您的 IoT 裝置連線" />
      <section className="device-stats">
        <div className="card device-stat-card"><div className="stat-info"><p>已配對裝置</p><h3>{pairedDevices.length}</h3></div><div className="stat-icon icon-green-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>待配對裝置</p><h3 className="text-blue">{pendingDevices.length}</h3></div><div className="stat-icon icon-blue-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>總裝置數</p><h3>{pairedDevices.length + pendingDevices.length}</h3></div><div className="stat-icon icon-gray-bg"><i className="fa-solid fa-wifi" /></div></div>
      </section>

      {message && <p className="react-inline-message">{message}</p>}

      <div className="section-title">
        <div className="flex items-center gap-4">
          <h3>待配對裝置</h3>
          <span className={`badge ${isSearching ? "badge-green" : "badge-gray"}`}>{isSearching ? "自動搜尋中" : "未連線"}</span>
        </div>
        <p>前端會建立 WebSocket 連線，後端自動監聽 UDP Port 50005；偵測到設備後會自動配對。</p>
        <p className="text-gray text-sm mt-2">
          WebSocket 狀態：{socketStatus === "connected" ? "已連線" : socketStatus === "connecting" ? "連線中" : socketStatus === "reconnecting" ? "重新連線中" : socketStatus === "error" ? "連線異常" : "已關閉"}
          {socketUrl ? `（${socketUrl}）` : ""}
        </p>
        {lastPayload && <p className="text-gray text-sm mt-2">最後收到設備資料：{lastPayload}</p>}
      </div>

      <div className="devices-grid">
        {pendingDevices.length === 0 && <p className="react-empty-state">正在搜尋附近的裝置...</p>}
        {pendingDevices.map((device) => (
          <div className="device-card card-blue" key={device.chip_id}>
            <div className="device-header">
              <h4 className="device-name">{device.device_name || device.chip_id}</h4>
              <p>{device.device_type} (Chip ID: {device.chip_id})</p>
            </div>
            <div className="device-body"><div className="device-row"><span className="label">IP 位址</span><span className="value">{device.ip}</span></div></div>
            <span className="badge badge-green">自動配對中</span>
          </div>
        ))}
      </div>

      <div className="section-title mt-8"><h3>已配對裝置</h3><p>可編輯裝置名稱以便識別</p></div>
      <div className="devices-grid">
        {pairedDevices.length === 0 && <p className="react-empty-state">暫無已配對裝置</p>}
        {pairedDevices.map((device) => {
          const online = device.is_online ?? device.is_active;
          return (
            <div className="device-card card-green" key={device.id}>
              <div className="device-header">
                <h4 className="device-name">
                  <span>{device.device_name}</span>
                  <span className="react-row-actions">
                    <button className="btn-edit" type="button" onClick={() => renameDevice(device)}><i className="fa-solid fa-pen" /></button>
                    <button className="btn-edit" type="button" onClick={() => deleteDevice(device)}><i className="fa-solid fa-trash" /></button>
                  </span>
                </h4>
                <p>{device.device_type} (ID: {device.id})</p>
              </div>
              <div className="device-body"><div className="device-row"><span className="label">狀態</span><span className={`badge ${online ? "bg-green" : "bg-gray"}`}>{online ? "運作中" : "離線"}</span></div></div>
            </div>
          );
        })}
      </div>
    </>
  );
}
