import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { pomodoroApi } from "../services/pomodoroApi.js";
import { useToast } from "../components/Toast.jsx";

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
  const [socket, setSocket] = useState(null);
  const [isPaused, setIsPaused] = useState(false);
  const { show: showToast } = useToast();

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

    loadDevices();
    // 移除定時刷新，依賴進入頁面時的載入與 WebSocket

    // 建立 WebSocket 連線
    let ws;
    async function initSocket() {
      try {
        console.log("Initializing Timer WebSocket...");
        ws = await pomodoroApi.createTimerSocket();
        console.log("WebSocket instance created:", ws.url);

        ws.onopen = () => {
          console.log("Timer WebSocket connected ✅");
          setSocket(ws);
        };

        ws.onmessage = (e) => {
          const data = JSON.parse(e.data);
          console.log("Timer WS Message:", data);
          if (data.type === "status") {
            const { state, time_left, context } = data.status;
            setIsRunning(state === "WORK" || state === "REST");
            setIsPaused(state === "PAUSE");
            setIsWorkMode(state === "WORK" || (state === "PAUSE" && context?.mode === "WORK") || state === "IDLE");
            setTimeLeft(time_left);

            if (data.ai_event) {
              showToast(`AI 偵測：${data.ai_event}`, "info");
            }
          } else if (data.type === "error") {
            showToast(data.message, "error");
          }
        };

        ws.onerror = (err) => {
          console.error("Timer WebSocket Error ❌", err);
          showToast("無法連接至番茄鐘伺服器", "error");
        };

        ws.onclose = (e) => {
          console.log("Timer WebSocket disconnected 🔌", e.code, e.reason);
          setSocket(null);
        };
      } catch (err) {
        console.error("Socket Init Failed:", err);
        showToast("初始化連線失敗", "error");
      }
    }

    initSocket();

    return () => {
      if (ws) ws.close();
    };
  }, []);

  useEffect(() => {
    const text = isPaused ? "暫停中" : isRunning ? (isWorkMode ? "專注模式中" : "休息模式中") : "待機中";
    const color = isPaused ? "#f59e0b" : isRunning ? "#10b981" : "#9ca3af";
    updateSidebarStatus(text, color);
  }, [isRunning, isWorkMode, isPaused]);

  function handleToggle() {
    console.log("handleToggle clicked! isRunning:", isRunning, "isPaused:", isPaused, "socketReadyState:", socket?.readyState);

    if (!socket || socket.readyState !== WebSocket.OPEN) {
      showToast("尚未連線至伺服器，請稍候或重新整理", "error");
      return;
    }

    if (!isRunning && !isPaused) {
      console.log("Sending START action...");
      socket.send(JSON.stringify({
        action: "start",
        device: pomodoro?.id || null,
        camera: camera?.id || null,
        context: {
          learning_t: workMinutes,
          short_rest_t: breakMinutes,
          long_rest_t: readMinutes("pomodoroLongBreakMinutes", 15),
          target_count: readMinutes("pomodoroDailyTarget", 8),
          long_rest_interval: 4
        }
      }));
    } else if (isRunning) {
      console.log("Sending PAUSE action...");
      socket.send(JSON.stringify({ action: "pause" }));
    } else if (isPaused) {
      console.log("Sending RESUME action...");
      socket.send(JSON.stringify({ action: "resume" }));
    }
  }

  function resetTimer() {
    if (socket && socket.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ action: "stop" }));
    }
    setIsRunning(false);
    setIsPaused(false);
    setIsWorkMode(true);
    setTimeLeft(workMinutes * 60);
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
                {socket?.readyState === WebSocket.OPEN ? "已同步後端計時器" : "與後端連線中..."}
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
