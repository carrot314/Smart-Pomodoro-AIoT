import { useEffect, useRef, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { apiFetch, getWsBaseUrl, normalizeList } from "../services/api.js";

export default function DevicesPage({ autoPairing = false }) {
  const [pairedDevices, setPairedDevices] = useState([]);
  const [pendingDevices, setPendingDevices] = useState([]);
  const [isSearching, setIsSearching] = useState(false);
  const [message, setMessage] = useState("");
  const socketRef = useRef(null);

  async function loadDevices() {
    try {
      const data = await apiFetch("/devices/");
      setPairedDevices(normalizeList(data));
    } catch (error) {
      setMessage(error.message || "裝置列表載入失敗");
      setPairedDevices([]);
    }
  }

  async function loadBroadcastStatus() {
    try {
      const data = await apiFetch("/devices/broadcast/");
      setIsSearching(Boolean(data?.is_broadcasting));
    } catch {
      setIsSearching(false);
    }
  }

  useEffect(() => {
    loadDevices();
    loadBroadcastStatus();
  }, []);

  useEffect(() => {
    if (autoPairing && !isSearching) {
      toggleSearch(true);
    }
  }, [autoPairing]);

  useEffect(() => {
    if (!isSearching) {
      socketRef.current?.close();
      socketRef.current = null;
      return undefined;
    }

    const socket = new WebSocket(`${getWsBaseUrl()}/devices/ws/pairing/`);
    socketRef.current = socket;
    socket.onmessage = (event) => {
      try {
        const device = JSON.parse(event.data);
        if (!device.chip_id) return;
        setPendingDevices((current) => {
          if (current.some((item) => item.chip_id === device.chip_id)) return current;
          if (pairedDevices.some((item) => item.id === device.chip_id)) return current;
          return [...current, device];
        });
      } catch {
        setMessage("配對訊息解析失敗");
      }
    };
    socket.onerror = () => setMessage("配對 WebSocket 連線失敗");
    return () => socket.close();
  }, [isSearching, pairedDevices]);

  async function toggleSearch(nextState = !isSearching) {
    try {
      await apiFetch("/devices/broadcast/", {
        method: "POST",
        body: JSON.stringify({ action: nextState ? "start" : "stop" }),
      });
      setPendingDevices([]);
      setIsSearching(nextState);
    } catch (error) {
      setMessage(error.message || "切換搜尋狀態失敗");
    }
  }

  async function registerDevice(device) {
    try {
      const result = await apiFetch("/devices/", {
        method: "POST",
        body: JSON.stringify({
          id: device.chip_id,
          device_name: device.device_name || "未命名裝置",
          device_type: device.device_type || "other",
          is_active: true,
        }),
      });
      setMessage(result?.key ? `配對成功，裝置金鑰：${result.key}` : "配對成功");
      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
      loadDevices();
    } catch (error) {
      setMessage(error.message || "配對失敗");
    }
  }

  async function renameDevice(device) {
    const deviceName = window.prompt("請輸入新的裝置名稱：", device.device_name);
    if (!deviceName || deviceName === device.device_name) return;
    try {
      await apiFetch(`/devices/${device.id}/`, {
        method: "PATCH",
        body: JSON.stringify({ device_name: deviceName }),
      });
      loadDevices();
    } catch (error) {
      setMessage(error.message || "更新名稱失敗");
    }
  }

  async function deleteDevice(device) {
    if (!window.confirm(`確定刪除 ${device.device_name}？`)) return;
    try {
      await apiFetch(`/devices/${device.id}/`, { method: "DELETE" });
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
          <button className={`btn-small ${isSearching ? "bg-gray" : "bg-blue"} text-white`} type="button" onClick={() => toggleSearch()}>
            {isSearching ? "停止搜尋" : "啟動搜尋"}
          </button>
        </div>
        <p>點擊裝置卡片即可自動配對</p>
      </div>

      <div className="devices-grid">
        {pendingDevices.length === 0 && <p className="react-empty-state">{isSearching ? "正在搜尋附近的裝置..." : "點擊「啟動搜尋」來尋找附近的裝置"}</p>}
        {pendingDevices.map((device) => (
          <div className="device-card card-blue" key={device.chip_id}>
            <div className="device-header">
              <h4 className="device-name">{device.device_name || "未命名裝置"}</h4>
              <p>{device.device_type} (Chip ID: {device.chip_id})</p>
            </div>
            <div className="device-body"><div className="device-row"><span className="label">IP 位址</span><span className="value">{device.ip}</span></div></div>
            <button className="btn-pair bg-blue w-full" type="button" onClick={() => registerDevice(device)}>配對並新增</button>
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
