import { createContext, useContext, useEffect, useState, useCallback, useRef } from "react";
import { pomodoroApi } from "../services/pomodoroApi.js";
import { useToast } from "../components/Toast.jsx";

const TimerContext = createContext(null);

function normalizeSeconds(value, fallback) {
  const seconds = Number(value);
  if (!Number.isFinite(seconds) || seconds < 0) return fallback;
  return Math.floor(seconds);
}

export function TimerProvider({ children }) {
  const [socket, setSocket] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [isWorkMode, setIsWorkMode] = useState(true);
  const [timeLeft, setTimeLeft] = useState(1500); // 預設 25:00
  const [settings, setSettings] = useState({ learning_t: 25, short_rest_t: 5 });
  const { show: showToast } = useToast();
  const socketRef = useRef(null);

  // 1. 從本地讀取設定並初始化時間
  const loadSettings = useCallback(() => {
    const learning_t = Number(localStorage.getItem("pomodoroWorkMinutes") || 25);
    const short_rest_t = Number(localStorage.getItem("pomodoroShortBreakMinutes") || 5);
    
    const s = {
      learning_t,
      short_rest_t
    };
    setSettings(s);
    
    // 只有在完全沒有運行且沒有暫停時，才初始化 timeLeft
    setTimeLeft((prev) => (isRunning || isPaused) ? prev : (isWorkMode ? s.learning_t : s.short_rest_t) * 60);
  }, [isRunning, isPaused, isWorkMode]);

  useEffect(() => {
    loadSettings();
  }, [loadSettings]);

  const connect = useCallback(async () => {
    if (socketRef.current) return;

    try {
      const ws = await pomodoroApi.createTimerSocket();
      socketRef.current = ws;

      ws.onopen = () => {
        setSocket(ws);
      };

      ws.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data);
          if (data.type === "status") {
            const { state, time_left, sub_state } = data.status || {};
            
            // 狀態對齊：WORK 與 REST 都代表正在計時
            const running = (state === "WORK" || state === "REST");
            const paused = (state === "PAUSE");
            
            setIsRunning(running);
            setIsPaused(paused);
            
            // 判斷目前是專注還是休息 (優先看 state，再看 sub_state)
            const isWork = (state === "WORK" || sub_state === "WORK");
            setIsWorkMode(isWork);
            
            setTimeLeft(normalizeSeconds(time_left, 0));

            if (data.ai_event) {
              showToast(`AI 偵測：${data.ai_event}`, "info");
            }
          } else if (data.type === "error") {
            showToast(data.message || "計時器伺服器錯誤", "error");
          }
        } catch (err) {
          console.error("WS Parse Error:", err);
        }
      };

      ws.onerror = () => {
        showToast("連線發生異常", "error");
      };

      ws.onclose = () => {
        socketRef.current = null;
        setSocket(null);
        // 如果是意外斷開且在執行中，嘗試重連
        setTimeout(() => connect(), 3000);
      };
    } catch (err) {
      console.error("Socket Init Failed:", err);
    }
  }, [showToast]);

  useEffect(() => {
    connect();
    return () => {
      if (socketRef.current) {
        socketRef.current.close();
      }
    };
  }, [connect]);

  const sendAction = useCallback((action, payload = {}) => {
    if (socketRef.current && socketRef.current.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify({ action, ...payload }));
      return true;
    }
    showToast("尚未連線至伺服器", "error");
    return false;
  }, [showToast]);

  return (
    <TimerContext.Provider value={{
      socket,
      isRunning,
      isPaused,
      isWorkMode,
      timeLeft,
      setTimeLeft,
      settings,
      loadSettings,
      sendAction
    }}>
      {children}
    </TimerContext.Provider>
  );
}

export function useTimer() {
  const context = useContext(TimerContext);
  if (!context) {
    throw new Error("useTimer must be used within a TimerProvider");
  }
  return context;
}
