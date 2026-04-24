import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { useToast } from "../components/Toast.jsx";
import { useTimer } from "../state/TimerContext.jsx";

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

function isDeviceOnline(device) {
  return Boolean(device?.is_online);
}

export default function SessionPage() {
  const [devices, setDevices] = useState([]);
  const { show: showToast } = useToast();
  const { 
    socket, 
    isRunning, 
    isPaused, 
    isWorkMode, 
    timeLeft, 
    setTimeLeft, 
    sendAction 
  } = useTimer();

  const workMinutes = useMemo(() => readMinutes("pomodoroWorkMinutes", 25), []);
  const breakMinutes = useMemo(() => readMinutes("pomodoroShortBreakMinutes", 5), []);
  
  const camera = useMemo(() => devices.find((device) => device.device_type === "camera"), [devices]);
  const pomodoro = useMemo(() => devices.find((device) => device.device_type === "pomodoro"), [devices]);
  
  const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60 || 1;
  const progressRatio = Math.min(Math.max(timeLeft / totalTime, 0), 1);
  const minutesDisplay = String(Math.floor(timeLeft / 60)).padStart(2, "0");
  const secondsDisplay = String(timeLeft % 60).padStart(2, "0");

  async function loadDevices() {
    try {
      const data = await deviceApi.list();
      setDevices(normalizeList(data));
    } catch {
      setDevices([]);
    }
  }

  useEffect(() => {
    loadDevices();
  }, []);

  useEffect(() => {
    const text = isPaused ? "暫停中" : isRunning ? (isWorkMode ? "專注模式中" : "休息模式中") : "待機中";
    const color = isPaused ? "#f59e0b" : isRunning ? "#10b981" : "#9ca3af";
    updateSidebarStatus(text, color);
  }, [isRunning, isWorkMode, isPaused]);

  async function handleToggle() {
    if (!isRunning && !isPaused) {
      const latestDevices = await deviceApi.list();
      const normalized = normalizeList(latestDevices);
      const connectedPomodoro = normalized.find(
        (device) => device.device_type === "pomodoro" && isDeviceOnline(device)
      );

      if (!connectedPomodoro) {
        showToast("請先確認 Pomodoros 裝置已連線", "error");
        return;
      }

      const connectedCamera = normalized.find(
        (device) => device.device_type === "camera" && isDeviceOnline(device)
      );

      sendAction("start", {
        device: connectedPomodoro.id,
        camera: connectedCamera?.id || camera?.id || null,
        context: {
          learning_t: workMinutes,
          short_rest_t: breakMinutes,
          long_rest_t: readMinutes("pomodoroLongBreakMinutes", 15),
          target_count: readMinutes("pomodoroDailyTarget", 8),
          long_rest_interval: 4
        }
      });
    } else if (isRunning) {
      sendAction("pause");
    } else if (isPaused) {
      sendAction("resume");
    }
  }

  function resetTimer() {
    sendAction("stop");
    if (!isRunning && !isPaused) {
        setTimeLeft(workMinutes * 60);
    }
  }

  function renderDeviceStatus(type, device) {
    const online = isDeviceOnline(device);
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
            <circle className="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" strokeWidth="24" strokeLinecap="round" fill="transparent" style={{ strokeDasharray: 942, strokeDashoffset: 942 - progressRatio * 942 }} />
          </svg>
          <div className="timer-text">
            <h1>{minutesDisplay}:{secondsDisplay}</h1>
            <p>{isWorkMode ? "專注模式" : "休息模式"}</p>
          </div>
        </div>
      </div>

      <div className="timer-controls">
        <button className="btn-primary btn-large" type="button" onClick={handleToggle}>
          {isRunning ? "暫停" : isPaused ? "繼續" : isWorkMode ? "開始專注" : "開始休息"}
        </button>
        <button className="btn-icon bg-blue text-white" type="button" onClick={resetTimer} title="停止並重設">
          <i className="fa-solid fa-stopwatch-20" />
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
              <p className="status-text text-gray text-xs mt-2">
                <span className={`dot-indicator ${socket?.readyState === WebSocket.OPEN ? "green" : "red"} inline-dot`} />
                {socket?.readyState === WebSocket.OPEN ? "已同步全域計時器" : "計時器連線中..."}
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
