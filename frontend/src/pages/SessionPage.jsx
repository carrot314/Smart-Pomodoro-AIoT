import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";

function readMinutes(key, fallback) {
  const value = Number(localStorage.getItem(key) || fallback);
  return Number.isFinite(value) && value > 0 ? value : fallback;
}

function updateSidebarStatus(text, color = "#10b981") {
  const status = { text, color };
  localStorage.setItem("pomodoroStatus", JSON.stringify(status));
  window.dispatchEvent(new CustomEvent("pomodoro-status-change", { detail: status }));
}

function getDeviceTypeLabel(deviceType) {
  if (deviceType === "camera") return "camera";
  if (deviceType === "pomodoro") return "pomodoro";
  return deviceType || "other";
}

function getDisplayDeviceName(device) {
  if (!device) return "尚未配對";

  const typeLabel = getDeviceTypeLabel(device.device_type);
  const suffix = `-${device.id}`;
  const name = device.device_name || typeLabel;

  return name.endsWith(suffix) ? typeLabel : name;
}

export default function SessionPage() {
  const [devices, setDevices] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const [isWorkMode, setIsWorkMode] = useState(true);
  const [workMinutes] = useState(() => readMinutes("pomodoroWorkMinutes", 25));
  const [breakMinutes] = useState(() => readMinutes("pomodoroShortBreakMinutes", 5));
  const [timeLeft, setTimeLeft] = useState(() => readMinutes("pomodoroWorkMinutes", 25) * 60);

  const camera = useMemo(() => devices.find((device) => device.device_type === "camera"), [devices]);
  const pomodoro = useMemo(() => devices.find((device) => device.device_type === "pomodoro"), [devices]);
  const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60;
  const minutes = String(Math.floor(timeLeft / 60)).padStart(2, "0");
  const seconds = String(timeLeft % 60).padStart(2, "0");

  useEffect(() => {
    async function loadDevices() {
      try {
        const data = await deviceApi.list();
        setDevices(normalizeList(data));
      } catch {
        setDevices([]);
      }
    }
    
    // 初始載入
    loadDevices();

    // 🌟 每 3 秒自動同步一次連線狀態
    const timerId = window.setInterval(loadDevices, 3000);

    return () => window.clearInterval(timerId);
  }, []);

  useEffect(() => {
    if (isRunning) {
      updateSidebarStatus(isWorkMode ? "專注模式中" : "休息模式中", "#10b981");
      return;
    }

    if (timeLeft < totalTime) {
      updateSidebarStatus("暫停中", "#f59e0b");
      return;
    }

    updateSidebarStatus("待機中", "#9ca3af");
  }, [isRunning, isWorkMode, timeLeft, totalTime]);

  useEffect(() => {
    if (!isRunning) return undefined;
    const timer = setInterval(() => {
      setTimeLeft((current) => {
        if (current > 1) return current - 1;
        const nextIsWork = !isWorkMode;
        setIsWorkMode(nextIsWork);
        setIsRunning(false);
        if (isWorkMode) {
          const count = Number(localStorage.getItem("completedPomodoros") || 0) + 1;
          localStorage.setItem("completedPomodoros", String(count));
          localStorage.setItem(`pomodoroCompleteHistory_${new Date().toDateString()}`, String(count));
        }
        return (nextIsWork ? workMinutes : breakMinutes) * 60;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [breakMinutes, isRunning, isWorkMode, workMinutes]);

  function resetTimer() {
    setIsRunning(false);
    setIsWorkMode(true);
    setTimeLeft(workMinutes * 60);
    updateSidebarStatus("待機中", "#9ca3af");
  }

  function renderDeviceStatus(type, device) {
    const online = Boolean(device && (device.is_online ?? device.is_active));
    return (
      <div className="card setting-card device-status-card">
        <div className="setting-layout">
          <div className={`setting-icon ${type === "camera" ? "text-blue" : "text-gray"}`}>
            <i className={`fa-solid ${type === "camera" ? "fa-camera" : "fa-microchip"}`} />
          </div>
          <div className="setting-content">
            <p className="setting-label">{type === "camera" ? "Camera" : "Pomodoros"} 連線狀態</p>
            <h3 className="device-status-name">{getDisplayDeviceName(device)}</h3>
          </div>
          <div className="setting-status">
            <span className={`badge ${online ? "badge-green" : "badge-gray"}`}>{online ? "已連線" : "未連線"}</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <>
      <PageHeader title="番茄鐘" subtitle={`專注 ${workMinutes}m | 休息 ${breakMinutes}m`} center />
      <div className="timer-container">
        <div className="timer-circle">
          <svg className="progress-ring" width="340" height="340">
            <circle className="progress-ring__bg" cx="170" cy="170" r="150" stroke="#f3f4f6" strokeWidth="24" fill="transparent" />
            <circle className="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" strokeWidth="24" strokeLinecap="round" fill="transparent" style={{ strokeDasharray: 942, strokeDashoffset: 942 - (timeLeft / totalTime) * 942 }} />
          </svg>
          <div className="timer-text">
            <h1>{minutes}:{seconds}</h1>
            <p>{isWorkMode ? "專注模式" : "休息模式"}</p>
          </div>
        </div>
      </div>

      <div className="timer-controls">
        <button className="btn-icon bg-white outline-muted" type="button" onClick={() => setIsRunning((value) => !value)}>
          <i className={`fa-solid ${isRunning ? "fa-pause" : "fa-play"}`} />
        </button>
        <button className="btn-primary btn-large" type="button" onClick={() => setIsRunning((value) => !value)}>
          {isRunning ? "暫停" : isWorkMode ? "開始專注" : "開始休息"}
        </button>
        <button className="btn-icon bg-blue text-white" type="button" onClick={resetTimer}>
          <i className="fa-solid fa-rotate-right" />
        </button>
      </div>

      <div className="settings-cards">
        <div className="device-status-grid">
          {renderDeviceStatus("camera", camera)}
          {renderDeviceStatus("pomodoros", pomodoro)}
        </div>
        <div className="card setting-card">
          <div className="setting-layout">
            <div className="setting-icon text-blue"><i className="fa-solid fa-camera" /></div>
            <div className="setting-content w-full">
              <p className="setting-label">AI 攝影機疲勞偵測</p>
              <div className="progress-row">
                <span className="pl-label">專注度</span>
                <span className="text-green font-bold text-sm">0%</span>
              </div>
              <div className="progress-bar-container"><div className="progress-bar" style={{ width: "0%" }} /></div>
              <p className="status-text text-gray text-xs mt-2"><span className="dot-indicator green inline-dot" /> 番茄鐘 WebSocket 已列入 API 文件，前端待接入即時控制</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
