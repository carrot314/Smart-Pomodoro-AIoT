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
  const [timeLeft, setTimeLeft] = useState(0);
  const { show: showToast } = useToast();
  const socketRef = useRef(null);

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
            const { state, time_left, context } = data.status || {};
            const running = state === "WORK" || state === "REST";
            setIsRunning(running);
            setIsPaused(state === "PAUSE");
            setIsWorkMode(state === "WORK" || (state === "PAUSE" && context?.mode === "WORK") || state === "IDLE");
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
