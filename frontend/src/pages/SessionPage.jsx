import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { pomodoroApi } from "../services/pomodoroApi.js";
import { useLanguage } from "../state/LanguageContext.jsx";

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

export default function SessionPage() {
  const { t } = useLanguage();
  const [devices, setDevices] = useState([]);
  const [isRunning, setIsRunning] = useState(false);
  const [isWorkMode, setIsWorkMode] = useState(true);
  
  // 基礎設定
  const workMinutes = useMemo(() => readMinutes("pomodoroWorkMinutes", 25), []);
  const breakMinutes = useMemo(() => readMinutes("pomodoroShortBreakMinutes", 5), []);
  
  // 狀態變數
  const [timeLeft, setTimeLeft] = useState(workMinutes * 60);
  const [ws, setWs] = useState(null);
  const [concentration, setConcentration] = useState(0);
  const [aiStatusText, setAiStatusText] = useState(t("waitingDetection"));

  // 衍生運算
  const camera = useMemo(() => Array.isArray(devices) ? devices.find(d => d.device_type === "camera") : null, [devices]);
  const pomodoro = useMemo(() => Array.isArray(devices) ? devices.find(d => d.device_type === "pomodoro") : null, [devices]);
  const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60;
  
  const displayTime = useMemo(() => {
    const totalSeconds = Number.isFinite(timeLeft) ? timeLeft : 0;
    const m = String(Math.floor(totalSeconds / 60)).padStart(2, "0");
    const s = String(totalSeconds % 60).padStart(2, "0");
    return `${m}:${s}`;
  }, [timeLeft]);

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
    const socket = pomodoroApi.createTimerSocket();
    
    socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "status" || data.type === "started") {
          const s = data.status;
          if (s) {
            setTimeLeft(s.time_left);
            setIsRunning(s.state !== "PAUSE" && s.state !== "IDLE");
            setIsWorkMode(s.sub_state === "WORK");
          }
        }
        
        if (data.ai_event) {
          const eventName = data.ai_event;
          setAiStatusText(`${t("physicalDetection")}${eventName}`);
          if (eventName === "Normal") setConcentration(100);
          else if (eventName === "Yawning") setConcentration(70);
          else if (eventName === "Sleeping" || eventName === "No_Face") setConcentration(0);
        }
      } catch (e) {
        console.error("WS parsing error:", e);
      }
    };

    setWs(socket);
    return () => socket.close();
  }, [t]);

  useEffect(() => {
    try {
      if (isRunning) {
        updateSidebarStatus(isWorkMode ? t("focusModeStatus") : t("restModeStatus"), "#10b981");
      } else if (timeLeft < totalTime) {
        updateSidebarStatus(t("pausedStatus"), "#f59e0b");
      } else {
        updateSidebarStatus(t("idleStatus"), "#9ca3af");
      }
    } catch (e) {
      console.warn("Sidebar update failed");
    }
  }, [isRunning, isWorkMode, timeLeft, totalTime, t]);

  function handleToggle() {
    if (!ws) return;
    if (!isRunning && timeLeft >= totalTime) {
      ws.send(JSON.stringify({
        action: "start",
        camera: camera?.id,
        device: pomodoro?.id,
        context: {
          learning_t: workMinutes,
          short_rest_t: breakMinutes
        }
      }));
    } else {
      ws.send(JSON.stringify({ action: isRunning ? "pause" : "resume" }));
    }
  }

  function resetTimer() {
    if (ws) ws.send(JSON.stringify({ action: "stop" }));
    setIsRunning(false);
    setIsWorkMode(true);
    setTimeLeft(workMinutes * 60);
    setConcentration(0);
    setAiStatusText(t("detectionStopped"));
  }

  function getDisplayDeviceName(device) {
    if (!device) return t("notPaired");
    const typeLabel = getDeviceTypeLabel(device.device_type);
    const suffix = `-${device.id}`;
    const name = device.device_name || typeLabel;
    return name.endsWith(suffix) ? typeLabel : name;
  }

  function renderDeviceStatus(type, device) {
    const online = Boolean(device && (device.is_online ?? device.is_active));
    return (
      <div className="card setting-card device-status-card" key={type}>
        <div className="setting-layout">
          <div className={`setting-icon ${type === "camera" ? "text-blue" : "text-gray"}`}>
            <i className={`fa-solid ${type === "camera" ? "fa-camera" : "fa-microchip"}`} />
          </div>
          <div className="setting-content">
            <p className="setting-label">{type === "camera" ? "Camera" : "Pomodoros"} {t("connectionStatus")}</p>
            <h3 className="device-status-name">{getDisplayDeviceName(device)}</h3>
          </div>
          <div className="setting-status">
            <span className={`badge ${online ? "badge-green" : "badge-gray"}`}>{online ? t("online") : t("disconnected")}</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <>
      <PageHeader title={t("pomodoro")} subtitle={`${t("focus")} ${workMinutes}m | ${t("rest")} ${breakMinutes}m`} center />
      <div className="timer-container">
        <div className="timer-circle">
          <svg className="progress-ring" width="340" height="340">
            <circle className="progress-ring__bg" cx="170" cy="170" r="150" stroke="#f3f4f6" strokeWidth="24" fill="transparent" />
            <circle className="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" strokeWidth="24" strokeLinecap="round" fill="transparent" style={{ strokeDasharray: 942, strokeDashoffset: 942 - (timeLeft / totalTime) * 942 }} />
          </svg>
          <div className="timer-text">
            <h1>{displayTime}</h1>
            <p>{isWorkMode ? t("focusMode") : t("restMode")}</p>
          </div>
        </div>
      </div>

      <div className="timer-controls">
        <button className="btn-icon bg-white outline-muted" type="button" onClick={handleToggle}>
          <i className={`fa-solid ${isRunning ? "fa-pause" : "fa-play"}`} />
        </button>
        <button className="btn-primary btn-large" type="button" onClick={handleToggle}>
          {isRunning ? t("pause") : isWorkMode ? t("startFocus") : t("startRest")}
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
              <p className="setting-label">{t("aiFatigueDetection")}</p>
              <div className="progress-row">
                <span className="pl-label">{t("concentration")}</span>
                <span className="text-green font-bold text-sm">{concentration}%</span>
              </div>
              <div className="progress-bar-container"><div className="progress-bar" style={{ width: `${concentration}%` }} /></div>
              <p className="status-text text-gray text-xs mt-2"><span className={`dot-indicator ${concentration > 50 ? "green" : "red"} inline-dot`} /> {aiStatusText}</p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
