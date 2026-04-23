import { useEffect, useRef, useCallback } from 'react';
import { useAuthStore } from '../store/authStore';
import { useTimerStore as useTimerDataStore } from '../store/timerStore';
import { API_BASE_URL } from '../config';

export function useTimerSocket() {
  const { setStatus, setConnected, reset } = useTimerDataStore();
  const token = useAuthStore((state) => state.token);
  const socketRef = useRef<WebSocket | null>(null);

  const connect = useCallback(() => {
    if (!token || socketRef.current) return;

    // 統一使用 'token' 作為鍵名，這是配合後端自定義 TokenAuthMiddleware 的標準做法
    const baseUrl = API_BASE_URL.replace('http', 'ws');
    const wsUrl = `${baseUrl}/pomodoros/ws/timer/?token=${token}`;
    
    console.log('🔗 Connecting to Pomodoro WS...');
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('✅ WS Handshake Successful');
      setConnected(true);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        // 如果後端回傳使用者未登入，通常會以 type: error 送出
        if (data.type === 'error') {
          console.error('❌ WS Auth/Logic Error:', data.message);
          // 如果是因為未登入，我們可以顯示更具體的提示
          if (data.message.includes('未登入')) {
             alert('WebSocket 認證失敗：後端未識別您的 Token。請確保後端已配置 TokenAuthMiddleware。');
          } else {
             alert(`番茄鐘錯誤: ${data.message}`);
          }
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
      console.log(`ℹ️ WS Closed (Code: ${event.code})`);
      setConnected(false);
      socketRef.current = null;
    };

    socketRef.current = ws;
  }, [token, setStatus, setConnected]);

  const disconnect = useCallback(() => {
    if (socketRef.current) {
      socketRef.current.close();
      socketRef.current = null;
      setConnected(false);
    }
  }, [setConnected]);

  const sendAction = useCallback((action: string, payload: any = {}) => {
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      const msg = JSON.stringify({ action, ...payload });
      console.log('📤 Action Sent:', action);
      socketRef.current.send(msg);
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
