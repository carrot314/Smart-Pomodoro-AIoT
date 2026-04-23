import { useEffect, useRef, useCallback } from 'react';
import { useAuthStore } from '../store/authStore';
import { useTimerStore as useTimerDataStore } from '../store/timerStore';
import { API_BASE_URL } from '../config';

export function useTimerSocket() {
  const { setStatus, setConnected, reset } = useTimerDataStore();
  const token = useAuthStore((state) => state.token);
  const socketRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const connect = useCallback(() => {
    if (!token || (socketRef.current && socketRef.current.readyState <= WebSocket.OPEN)) {
      return;
    }

    const baseUrl = API_BASE_URL.replace('http', 'ws');
    // 確保 Token 前後沒有空白，且不帶任何前綴，符合 KnoxTokenAuthMiddleware 預期
    const cleanToken = token.trim();
    const wsUrl = `${baseUrl}/pomodoros/ws/timer/?token=${cleanToken}`;
    
    console.log('🔄 Attempting WebSocket connection...');
    const ws = new WebSocket(wsUrl);
    socketRef.current = ws;

    ws.onopen = () => {
      console.log('✅ WebSocket Connected');
      setConnected(true);
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
        reconnectTimeoutRef.current = null;
      }
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('📩 WS Data Received:', data);
        
        if (data.type === 'error') {
          alert(`番茄鐘錯誤: ${data.message}`);
          return;
        }

        if (data.status) setStatus(data.status);
        if (data.ai_event) setStatus({ ai_event: data.ai_event });
        if (data.pomodoro_id) setStatus({ pomodoro_id: data.pomodoro_id });
        
      } catch (e) {
        console.error('Failed to parse WS message:', e);
      }
    };

    ws.onclose = (event) => {
      setConnected(false);
      socketRef.current = null;
      console.log(`ℹ️ WS Closed (Code: ${event.code})`);
      
      // 異常斷開 (非 1000) 且未被手動關閉時，嘗試重連
      if (event.code !== 1000 && !reconnectTimeoutRef.current) {
        console.log('嘗試在 3 秒後重連...');
        reconnectTimeoutRef.current = setTimeout(() => {
          reconnectTimeoutRef.current = null;
          connect();
        }, 3000);
      }
    };

    ws.onerror = (err) => {
      console.error('⚠️ WS Socket Error:', err);
    };

  }, [token, setStatus, setConnected]);

  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
      reconnectTimeoutRef.current = null;
    }
    if (socketRef.current) {
      socketRef.current.onclose = null; // 避免觸發重連邏輯
      socketRef.current.close(1000);
      socketRef.current = null;
      setConnected(false);
    }
  }, [setConnected]);

  const sendAction = useCallback((action: string, payload: any = {}) => {
    const ws = socketRef.current;
    if (ws && ws.readyState === WebSocket.OPEN) {
      const msg = JSON.stringify({ action, ...payload });
      console.log('📤 Sending Action:', action, payload);
      ws.send(msg);
    } else {
      console.warn('🚫 Cannot send action: WS is', ws ? `in state ${ws.readyState}` : 'NULL');
      // 如果還在連線中，稍後補發
      if (ws && ws.readyState === WebSocket.CONNECTING) {
        setTimeout(() => sendAction(action, payload), 500);
      } else {
        alert('連線尚未建立，請稍候。');
      }
    }
  }, []);

  useEffect(() => {
    connect();
    return () => {
      disconnect();
      reset();
    };
  }, [connect, disconnect, reset]);

  return { sendAction };
}
