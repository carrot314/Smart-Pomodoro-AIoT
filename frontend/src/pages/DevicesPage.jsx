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

function getDeviceTypeLabel(deviceType) {
  if (deviceType === "camera") return "camera";
  if (deviceType === "pomodoro") return "pomodoro";
  return deviceType || "other";
}

function getDisplayDeviceName(device) {
  const typeLabel = getDeviceTypeLabel(device.device_type);
  const suffix = `-${device.id || device.chip_id}`;
  const name = device.device_name || typeLabel;

  if (name.endsWith(suffix)) return typeLabel;

  return name;
}

export default function DevicesPage() {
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

  // 處理裝置狀態 WebSocket 同步
  useEffect(() => {
    if (pairedDevices.length === 0) return undefined;

    const sockets = {};
    pairedDevices.forEach(async (device) => {
      try {
        const ws = await deviceApi.createStatusSocket(device.id);
        ws.onmessage = (e) => {
          const data = JSON.parse(e.data);
          setPairedDevices(current => current.map(d => 
            d.id === device.id ? { ...d, is_online: data.is_online } : d
          ));
        };
        sockets[device.id] = ws;
      } catch (err) {
        console.warn(`Socket failed for ${device.id}`, err);
      }
    });

    return () => {
      Object.values(sockets).forEach(ws => ws.close());
    };
  }, [pairedDevices.length]); // 僅在裝置數量變動時重啟監聽

  useEffect(() => {
    loadDevices();
    const timerId = window.setInterval(loadDevices, 600000); // 10 分鐘刷新一次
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
        if (error?.status !== 400) {
          console.warn("啟動廣播失敗:", error);
        }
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
      if (!shouldReconnect || socketRef.current) return;
      
      // 嘗試連線時先清空舊的錯誤訊息
      setMessage("");

      let socket;

      try {
        socket = await deviceApi.createPairingSocket();
      } catch {
        // 靜默處理，不跳出錯誤提示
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

      socket.onmessage = (event) => {
        try {
          const device = normalizeDiscoveredDevice(parsePairingPayload(event.data));
          if (!device) return;

          setPendingDevices((current) => {
            if (current.some((item) => item.chip_id === device.chip_id)) return current;
            if (pairedDeviceIdsRef.current.has(device.chip_id)) return current;
            return [...current, device];
          });
        } catch {
          setMessage("配對訊息解析失敗");
        }
      };
      socket.onerror = () => {
        setMessage("裝置搜尋連線失敗");
      };
      socket.onclose = () => {
        socketRef.current = null;

        if (shouldReconnect) {
          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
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
    };
  }, [isSearching]);

  const [confirmingDevice, setConfirmingDevice] = useState(null);

  async function registerDevice(device, requestedByUser = false) {
    if (!requestedByUser) return;

    if (!device?.chip_id || pairingIdsRef.current.has(device.chip_id) || pairedDeviceIdsRef.current.has(device.chip_id)) return;
    pairingIdsRef.current.add(device.chip_id);
    setPairingDeviceIds((current) => new Set(current).add(device.chip_id));

    try {
      const result = await deviceApi.create({
        id: device.chip_id,
        device_name: device.device_name || getDeviceTypeLabel(device.device_type),
        device_type: device.device_type || "other",
        is_active: true,
      });
      setMessage(result?.key ? `配對成功！` : "配對成功");
      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
      loadDevices();
    } catch (error) {
      setMessage(error.message || "配對失敗");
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
    const deviceName = window.prompt("請輸入新的裝置名稱：", currentName);
    if (!deviceName || deviceName === currentName) return;
    try {
      await deviceApi.update(device.id, { device_name: deviceName });
      loadDevices();
    } catch (error) {
      setMessage(error.message || "更新名稱失敗");
    }
  }

  async function deleteDevice(device) {
    if (!window.confirm(`確定刪除 ${getDisplayDeviceName(device)}？`)) return;
    try {
      await deviceApi.delete(device.id);
      loadDevices();
    } catch (error) {
      setMessage(error.message || "刪除失敗");
    }
  }

  return (
    <>
      <PageHeader title="裝置管理" />
      
      {/* 🔮 自定義居中確認視窗 (Dead Center Modal) */}
      {confirmingDevice && (
        <div className="modal-overlay">
          <div className="custom-modal animate-pop">
            <div className="modal-icon"><i className="fa-solid fa-circle-plus"></i></div>
            <h3>發現新設備：{getDeviceTypeLabel(confirmingDevice.device_type)}</h3>
            <p>是否要將此設備配對到您的帳號？</p>
            <div className="modal-actions">
              <button className="btn-cancel" onClick={() => setConfirmingDevice(null)}>取消</button>
              <button className="btn-confirm" onClick={() => {
                registerDevice(confirmingDevice, true);
                setConfirmingDevice(null);
              }}>確定配對</button>
            </div>
          </div>
        </div>
      )}

      <section className="device-stats">
        <div className="card device-stat-card"><div className="stat-info"><p>已配對裝置</p><h3>{pairedDevices.length}</h3></div><div className="stat-icon icon-green-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>待配對裝置</p><h3 className="text-blue">{pendingDevices.length}</h3></div><div className="stat-icon icon-blue-bg"><i className="fa-solid fa-wifi" /></div></div>
        <div className="card device-stat-card"><div className="stat-info"><p>總裝置數</p><h3>{pairedDevices.length + pendingDevices.length}</h3></div><div className="stat-icon icon-gray-bg"><i className="fa-solid fa-wifi" /></div></div>
      </section>

      {message && <p className="react-inline-message">{message}</p>}

      <div className="section-title">
        <div className="flex-between w-full">
          <h3>待配對裝置</h3>
          <div className="flex-gap-2">
            <span className={`badge search-status-badge ${isSearching ? "badge-green" : "badge-gray"}`}>
              {isSearching ? "搜尋中" : "已停止"}
            </span>
            <button 
              className={`btn-icon-text ${isSearching ? "text-gray" : "text-blue"}`}
              onClick={() => setIsSearching(!isSearching)}
              title={isSearching ? "停止搜尋" : "開始搜尋"}
            >
              <i className={`fa-solid ${isSearching ? "fa-circle-stop" : "fa-magnifying-glass"}`}></i>
              {isSearching ? "停止" : "重新搜尋"}
            </button>
          </div>
        </div>
        <p>偵測到附近裝置後，請按配對完成連接。</p>
      </div>

      <div className="devices-grid">
        {pendingDevices.length === 0 && <p className="react-empty-state">正在搜尋附近的裝置...</p>}
        {pendingDevices.map((device) => (
          <PendingDeviceCard
            device={device}
            isPairing={pairingDeviceIds.has(device.chip_id)}
            onPair={(deviceToPair) => setConfirmingDevice(deviceToPair)}
            key={device.chip_id}
          />
        ))}
      </div>

      <div className="section-title mt-8"><h3>已配對裝置</h3></div>
      <div className="devices-grid">
        {pairedDevices.length === 0 && <p className="react-empty-state">暫無已配對裝置</p>}
        {pairedDevices.map((device) => {
          const online = Boolean(device.is_online);
          return (
            <div className="device-card card-green" key={device.id}>
              <div className="device-header">
                <h4 className="device-name">
                  <span>{getDisplayDeviceName(device)}</span>
                  <span className="react-row-actions">
                    <button className="btn-edit" type="button" onClick={() => renameDevice(device)}><i className="fa-solid fa-pen" /></button>
                    <button className="btn-edit" type="button" onClick={() => deleteDevice(device)}><i className="fa-solid fa-trash" /></button>
                  </span>
                </h4>
              </div>
              <div className="device-body">
                <div className="device-row"><span className="label">狀態</span><span className={`badge ${online ? "bg-green" : "bg-gray"}`}>{online ? "裝置連線中" : "已斷開連線"}</span></div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
}

function PendingDeviceCard({ device, isPairing, onPair }) {
  return (
    <div className="device-card card-blue">
      <div className="device-header">
        <h4 className="device-name">{getDisplayDeviceName(device)}</h4>
      </div>
      <div className="device-body">
        <div className="device-row"><span className="label">狀態</span><span className={`badge ${isPairing ? "bg-blue" : "bg-gray"}`}>{isPairing ? "配對中" : "等待配對"}</span></div>
      </div>
      <button className="btn-pair bg-blue w-full" type="button" disabled={isPairing} onClick={() => onPair(device)}>
        {isPairing ? "配對中" : "配對"}
      </button>
    </div>
  );
}
