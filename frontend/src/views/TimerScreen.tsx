import { useState, useEffect } from 'react';
import { Play, Pause, Square, Clock, Camera, AlertCircle, BrainCircuit, Settings2 } from 'lucide-react';
import { useTimerStore } from '../store/timerStore';
import { useTimerSocket } from '../hooks/useTimerSocket';
import { devicesApi, type Device } from '../api/devices';

export default function TimerScreen() {
  const { status, isConnected } = useTimerStore();
  const { sendAction } = useTimerSocket();
  
  const [devices, setDevices] = useState<Device[]>([]);
  const [selectedDevice, setSelectedDevice] = useState<string>('');
  const [selectedCamera, setSelectedCamera] = useState<string>('');
  const [showSettings, setShowSettings] = useState(false);
  
  // 番茄鐘設定
  const [config, setConfig] = useState({
    target_count: 4,
    learning_t: 25,
    short_rest_t: 5,
    long_rest_t: 15,
    long_rest_interval: 4
  });

  useEffect(() => {
    fetchDevices();
  }, []);

  const fetchDevices = async () => {
    try {
      const data = await devicesApi.list();
      const results = data.results as Device[];
      setDevices(results);
      
      const defaultPomo = results.find(d => d.device_type === 'pomodoro' && d.is_online);
      const defaultCam = results.find(d => d.device_type === 'camera' && d.is_online);
      if (defaultPomo) setSelectedDevice(defaultPomo.id);
      if (defaultCam) setSelectedCamera(defaultCam.id);
    } catch (err) {
      console.error('Failed to fetch devices', err);
    }
  };

  const handleStart = () => {
    sendAction('start', {
      device: selectedDevice || null,
      camera: selectedCamera || null,
      context: config
    });
  };

  const handlePause = () => sendAction('pause');
  const handleResume = () => sendAction('resume');
  const handleStop = () => {
    if (window.confirm('確定要停止當前番茄鐘嗎？')) {
      sendAction('stop');
    }
  };

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60).toString().padStart(2, '0');
    const s = Math.floor(seconds % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  };

  // 根據後端 StateEnum 進行配色
  const stateConfig = {
    IDLE: { color: 'text-slate-800', bg: 'bg-white', ring: 'ring-slate-100', text: '準備開始' },
    WORK: { color: 'text-indigo-500', bg: 'bg-indigo-50', ring: 'ring-indigo-200', text: '專注學習中' },
    PAUSE: { color: 'text-amber-500', bg: 'bg-amber-50', ring: 'ring-amber-200', text: '暫停中' },
    LEARNING: { color: 'text-indigo-500', bg: 'bg-indigo-50', ring: 'ring-indigo-200', text: '專注學習中' },
    REST: { color: 'text-emerald-500', bg: 'bg-emerald-50', ring: 'ring-emerald-200', text: '休息時間' }
  };

  // 優先檢查 sub_state (LEARNING/REST)，再檢查主 state
  const activeStateKey = (status.sub_state || status.state) as keyof typeof stateConfig;
  const currentUI = stateConfig[activeStateKey] || stateConfig.IDLE;

  return (
    <div className="max-w-4xl mx-auto h-full flex flex-col items-center py-4 min-h-[calc(100vh-6rem)]">
      {!isConnected && (
        <div className="mb-4 text-xs font-bold text-red-500 bg-red-50 px-4 py-2 rounded-full animate-pulse border border-red-100 shadow-sm flex items-center gap-2">
          <AlertCircle size={14} /> WebSocket 連線中斷，正在嘗試恢復...
        </div>
      )}

      {status.state === 'IDLE' && (
        <div className="w-full max-w-2xl space-y-4 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-2 shadow-sm focus-within:ring-2 focus-within:ring-indigo-500/20 transition-all">
              <Clock size={16} className="text-slate-400 shrink-0" />
              <select 
                value={selectedDevice}
                onChange={e => setSelectedDevice(e.target.value)}
                className="bg-transparent w-full text-sm font-bold outline-none text-slate-700 cursor-pointer"
              >
                <option value="">選擇番茄鐘硬體 (選填)</option>
                {devices.filter(d => d.device_type === 'pomodoro').map(d => (
                  <option key={d.id} value={d.id}>{d.device_name} {d.is_online ? '🟢' : '⚪'}</option>
                ))}
              </select>
            </div>
            <div className="bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-2 shadow-sm focus-within:ring-2 focus-within:ring-indigo-500/20 transition-all">
              <Camera size={16} className="text-slate-400 shrink-0" />
              <select 
                value={selectedCamera}
                onChange={e => setSelectedCamera(e.target.value)}
                className="bg-transparent w-full text-sm font-bold outline-none text-slate-700 cursor-pointer"
              >
                <option value="">選擇 AI 攝影機 (選填)</option>
                {devices.filter(d => d.device_type === 'camera').map(d => (
                  <option key={d.id} value={d.id}>{d.device_name} {d.is_online ? '🟢' : '⚪'}</option>
                ))}
              </select>
            </div>
          </div>
          
          <button 
            onClick={() => setShowSettings(!showSettings)}
            className="flex items-center gap-2 text-sm text-slate-500 hover:text-indigo-600 font-bold transition ml-auto bg-white px-3 py-1.5 rounded-lg border border-slate-100 shadow-sm"
          >
            <Settings2 size={16} /> 偏好時長設定
          </button>

          {showSettings && (
            <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-xl grid grid-cols-2 md:grid-cols-3 gap-6 animate-in fade-in slide-in-from-top-2">
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase mb-2">專注時長 (分)</label>
                <input type="number" value={config.learning_t} onChange={e => setConfig({...config, learning_t: Number(e.target.value)})} className="w-full bg-slate-50 px-3 py-2 rounded-lg border-none focus:ring-2 focus:ring-indigo-500 font-bold" />
              </div>
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase mb-2">短休息 (分)</label>
                <input type="number" value={config.short_rest_t} onChange={e => setConfig({...config, short_rest_t: Number(e.target.value)})} className="w-full bg-slate-50 px-3 py-2 rounded-lg border-none focus:ring-2 focus:ring-indigo-500 font-bold" />
              </div>
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase mb-2">長休息 (分)</label>
                <input type="number" value={config.long_rest_t} onChange={e => setConfig({...config, long_rest_t: Number(e.target.value)})} className="w-full bg-slate-50 px-3 py-2 rounded-lg border-none focus:ring-2 focus:ring-indigo-500 font-bold" />
              </div>
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase mb-2">目標輪次</label>
                <input type="number" value={config.target_count} onChange={e => setConfig({...config, target_count: Number(e.target.value)})} className="w-full bg-slate-50 px-3 py-2 rounded-lg border-none focus:ring-2 focus:ring-indigo-500 font-bold" />
              </div>
            </div>
          )}
        </div>
      )}

      {status.ai_event && (
        <div className="w-full max-w-md mb-6 bg-amber-50 border border-amber-200 p-4 rounded-2xl flex items-start gap-3 shadow-lg shadow-amber-100 animate-in fade-in zoom-in-95">
          <div className="bg-amber-500 p-2 rounded-xl text-white">
            <BrainCircuit size={20} />
          </div>
          <div className="flex-1">
            <h3 className="text-amber-900 font-black text-sm">AI 視覺介入</h3>
            <p className="text-amber-800 text-xs mt-0.5 font-medium">偵測到：<span className="underline decoration-2 decoration-amber-400">{status.ai_event}</span>，已自動暫停。</p>
          </div>
          <button onClick={handleResume} className="text-xs bg-amber-200 text-amber-900 px-4 py-2 rounded-xl font-black hover:bg-amber-300 transition shadow-sm">
            我回來了
          </button>
        </div>
      )}

      <div className={`relative flex items-center justify-center w-72 h-72 md:w-96 md:h-96 rounded-full ring-[16px] ${currentUI.ring} ${currentUI.bg} transition-all duration-700 shadow-2xl mb-12 mt-4`}>
        <div className="text-center">
          <div className="text-slate-400 font-black tracking-[0.2em] text-xs mb-3 uppercase">
            {status.sub_state === 'REST' ? (status.rest_type === 'LONG_REST' ? '長休息中' : '短休息中') : currentUI.text}
          </div>
          <div className={`text-7xl md:text-9xl font-black font-mono tracking-tighter ${currentUI.color} transition-colors duration-500`}>
            {formatTime(status.countdown)}
          </div>
          <div className="mt-6 text-slate-500 font-bold bg-white/80 backdrop-blur-sm inline-flex items-center gap-2 px-5 py-1.5 rounded-full text-xs border border-slate-200 shadow-sm">
            <span className="w-2 h-2 rounded-full bg-indigo-500 animate-pulse"></span>
            第 {status.current_count} / {status.target_count} 輪
          </div>
        </div>
      </div>

      <div className="flex items-center gap-8">
        {status.state !== 'IDLE' && (
          <button onClick={handleStop} className="w-16 h-16 flex items-center justify-center rounded-full bg-white border-2 border-slate-100 text-slate-400 hover:text-red-500 hover:border-red-100 hover:bg-red-50 transition-all shadow-xl active:scale-90">
            <Square fill="currentColor" size={24} />
          </button>
        )}
        
        <button 
          onClick={status.state === 'IDLE' ? handleStart : (status.state === 'PAUSE' ? handleResume : handlePause)}
          disabled={!isConnected && status.state === 'IDLE'}
          className={`w-24 h-24 flex items-center justify-center rounded-full shadow-2xl transition transform hover:scale-110 active:scale-95 disabled:opacity-30 ${
            (status.state === 'PAUSE' || status.state === 'IDLE') ? 'bg-indigo-600 shadow-indigo-200 text-white' : 'bg-amber-500 shadow-amber-200 text-white'
          }`}
        >
          {(status.state === 'PAUSE' || status.state === 'IDLE') ? <Play fill="currentColor" size={40} className="ml-1" /> : <Pause fill="currentColor" size={40} />}
        </button>
      </div>

      <div className="mt-auto pt-12 text-[10px] text-slate-400 font-mono font-bold tracking-widest flex items-center gap-3 bg-slate-100/50 px-4 py-1 rounded-full border border-slate-200/50">
        <div className={`w-1.5 h-1.5 rounded-full ${isConnected ? 'bg-emerald-500' : 'bg-red-500'}`}></div>
        WS: {isConnected ? 'LIVE' : 'OFFLINE'} | SID: {status.pomodoro_id || 'NULL'}
      </div>
    </div>
  );
}
