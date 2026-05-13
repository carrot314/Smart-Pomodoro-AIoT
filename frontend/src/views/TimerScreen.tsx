import { useState, useEffect, useRef } from 'react';
import { Play, Pause, Square, Clock, Camera, AlertCircle, BrainCircuit, Settings2, AlertTriangle, X, ChevronDown } from 'lucide-react';
import { useTimerStore } from '../store/timerStore';
import { useTimerSocket } from '../hooks/useTimerSocket';
import { devicesApi, type Device } from '../api/devices';

interface CustomSelectProps {
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string; online?: boolean }[];
  placeholder: string;
  icon: React.ReactNode;
}

/**
 * 自定義下拉選單組件 - 用於取代原生 select 以便進行深度風格定制
 */
function CustomSelect({ value, onChange, options, placeholder, icon }: CustomSelectProps) {
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const selectedOption = options.find(o => o.value === value);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <div className="relative w-full" ref={containerRef}>
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-2 shadow-sm w-full text-left transition-all hover:border-indigo-200"
      >
        <span className="text-slate-400 shrink-0">{icon}</span>
        <span className="flex-1 text-sm font-bold text-slate-700 truncate">
          {selectedOption ? selectedOption.label : placeholder}
        </span>
        <ChevronDown size={16} className={`text-slate-400 transition-transform duration-300 ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {isOpen && (
        <div className="absolute top-full left-0 right-0 mt-2 bg-white/95 backdrop-blur-xl border border-slate-200 rounded-2xl shadow-2xl z-[120] overflow-hidden animate-in fade-in zoom-in-95 duration-200">
          <div className="max-h-60 overflow-y-auto p-1.5 custom-scrollbar">
            <button
              onClick={() => { onChange(''); setIsOpen(false); }}
              className={`w-full text-left px-4 py-3 rounded-xl text-sm font-bold transition-colors ${!value ? 'bg-indigo-50 text-indigo-600' : 'text-slate-500 hover:bg-slate-50'}`}
            >
              {placeholder}
            </button>
            {options.map((opt) => (
              <button
                key={opt.value}
                onClick={() => { onChange(opt.value); setIsOpen(false); }}
                className={`w-full text-left px-4 py-3 rounded-xl text-sm font-bold transition-colors flex items-center justify-between ${value === opt.value ? 'bg-indigo-50 text-indigo-600' : 'text-slate-700 hover:bg-slate-50'}`}
              >
                <span>{opt.label}</span>
                {opt.online !== undefined && (
                  <div className={`w-2 h-2 rounded-full ${opt.online ? 'bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.5)]' : 'bg-slate-300'}`} />
                )}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default function TimerScreen() {
  const { status, isConnected, reset, setStatus } = useTimerStore();
  const { sendAction } = useTimerSocket();
  
  const [devices, setDevices] = useState<Device[]>([]);
  const [selectedDevice, setSelectedDevice] = useState<string>('');
  const [selectedCamera, setSelectedCamera] = useState<string>('');
  const [showSettings, setShowSettings] = useState(false);
  const [showStopConfirm, setShowStopConfirm] = useState(false);
  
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
      setDevices(data.results as Device[]);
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
  
  const handleConfirmStop = () => {
    sendAction('stop');
    setShowStopConfirm(false);
    reset();
    setStatus({
      countdown: config.learning_t * 60,
      target_count: config.target_count,
      current_count: 1
    });
  };

  const formatTime = (seconds: number) => {
    if (isNaN(seconds)) return "00:00";
    const m = Math.floor(seconds / 60).toString().padStart(2, '0');
    const s = Math.floor(seconds % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  };

  const stateConfig = {
    IDLE: { color: 'text-slate-800', bg: 'bg-white', ring: 'ring-slate-100', text: '準備開始' },
    WORK: { color: 'text-indigo-500', bg: 'bg-indigo-50', ring: 'ring-indigo-200', text: '專注學習中' },
    PAUSE: { color: 'text-amber-500', bg: 'bg-amber-50', ring: 'ring-amber-200', text: '暫停中' },
    LEARNING: { color: 'text-indigo-500', bg: 'bg-indigo-50', ring: 'ring-indigo-200', text: '專注學習中' },
    REST: { color: 'text-emerald-500', bg: 'bg-emerald-200', ring: 'ring-emerald-200', text: '休息時間' }
  };

  const activeStateKey = (status?.sub_state || status?.state || 'IDLE') as keyof typeof stateConfig;
  const currentUI = stateConfig[activeStateKey] || stateConfig.IDLE;

  return (
    <div className="max-w-4xl mx-auto w-full flex-1 flex flex-col items-center justify-center relative overflow-hidden px-4 md:px-8 lg:px-10 py-6 md:py-8">
      
      {/* 1. 頂部區域 */}
      <div className="w-full flex flex-col items-center justify-center shrink-0">
        {!isConnected ? (
          <div className="mb-2 text-xs font-bold text-red-500 bg-red-50 px-4 py-2 rounded-full animate-pulse border border-red-100 shadow-sm flex items-center gap-2">
            <AlertCircle size={14} /> WebSocket 連線中斷...
          </div>
        ) : status.state === 'IDLE' ? (
          <div className="w-full max-w-2xl space-y-3 animate-in fade-in duration-500">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {/* <CustomSelect 
                value={selectedDevice}
                onChange={setSelectedDevice}
                placeholder="-- 不使用硬體設備 --"
                icon={<Clock size={16} />}
                options={devices.filter(d => d.device_type === 'pomodoro').map(d => ({
                  value: d.id,
                  label: d.device_name,
                  online: d.is_online
                }))}
              /> */}
              <CustomSelect 
                value={selectedCamera}
                onChange={setSelectedCamera}
                placeholder="-- 不啟動 AI 攝影機 --"
                icon={<Camera size={16} />}
                options={devices.filter(d => d.device_type === 'camera').map(d => ({
                  value: d.id,
                  label: d.device_name,
                  online: d.is_online
                }))}
              />
            </div>
            <div className="flex justify-between items-center">
              <div className="text-xs text-slate-400 font-mono font-bold flex items-center gap-2">
                <div className="w-1.5 h-1.5 rounded-full bg-emerald-500"></div>
                SYSTEM READY
              </div>
              <button 
                onClick={() => setShowSettings(true)}
                className="flex items-center gap-2 text-sm text-slate-500 hover:text-indigo-600 font-bold transition bg-white px-3 py-1.5 rounded-lg border border-slate-100 shadow-sm"
              >
                <Settings2 size={16} /> 設定
              </button>
            </div>
          </div>
        ) : (
          <div className="animate-in fade-in zoom-in-95 duration-500 flex flex-col items-center text-slate-300">
             <div className="text-xs font-black uppercase tracking-[0.3em] mb-2">Session in progress</div>
             <div className="h-1 w-12 bg-indigo-100 rounded-full"></div>
          </div>
        )}
      </div>

      {/* 2. AI 警告 (隱藏 Normal) */}
      {status.ai_event && status.ai_event !== 'Normal' && (
        <div className="w-full flex items-center justify-center relative z-10 mb-4 shrink-0">
          <div className="w-full max-w-md bg-amber-50 border border-amber-200 p-4 rounded-2xl flex items-start gap-3 shadow-xl animate-in slide-in-from-top-4">
            <BrainCircuit size={20} className="text-amber-500" />
            <div className="flex-1">
              <p className="text-amber-800 text-xs font-bold">
                AI 視覺介入：偵測到 <span className="underline decoration-2 decoration-amber-400">{status.ai_event}</span>，已自動暫停計時。
              </p>
            </div>
          </div>
        </div>
      )}

      {/* 3. 計時展示 (自適應尺寸) */}
      <div className="flex-1 flex flex-col items-center justify-center w-full px-4">
        <div className={`relative flex items-center justify-center w-64 h-64 sm:w-80 sm:h-80 md:w-[400px] md:h-[400px] rounded-full ring-[12px] md:ring-[16px] ${currentUI.ring} ${currentUI.bg} transition-all duration-700 shadow-2xl mb-8 md:mb-12`}>
          <div className="text-center px-4">
            <div className="text-slate-400 font-black tracking-[0.15em] md:tracking-[0.2em] text-[10px] md:text-xs mb-2 md:mb-3 uppercase">
              {status.sub_state === 'REST' ? (status.rest_type === 'LONG_REST' ? '長休息中' : '短休息中') : currentUI.text}
            </div>
            <div className={`text-6xl sm:text-8xl md:text-[120px] font-black font-mono tracking-tighter ${currentUI.color} transition-colors duration-500 leading-none`}>
              {formatTime(status.countdown)}
            </div>
            <div className="mt-6 md:mt-8 text-slate-500 font-bold bg-white/80 backdrop-blur-sm inline-flex items-center gap-2 px-4 py-1.5 md:px-6 md:py-2 rounded-full text-[10px] md:text-xs border border-slate-200 shadow-sm">
              <span className={`w-1.5 h-1.5 md:w-2 md:h-2 rounded-full ${status.state === 'WORK' ? 'bg-indigo-500 animate-pulse' : 'bg-slate-300'}`}></span>
              第 {status.current_count} / {status.target_count} 輪
            </div>
          </div>
        </div>

        {/* 4. 底部控制區 (手機端縮小按鈕) */}
        <div className="h-28 md:h-32 flex items-center gap-6 md:gap-10">
          {status.state !== 'IDLE' && (
            <button 
              onClick={() => setShowStopConfirm(true)}
              className="w-16 h-16 md:w-24 md:h-24 flex flex-col items-center justify-center rounded-full bg-red-500 text-white shadow-xl shadow-red-200 transition transform hover:scale-105 active:scale-95 group"
            >
              <Square fill="currentColor" className="w-5 h-5 md:w-8 md:h-8" />
              <span className="text-[9px] md:text-[10px] font-black mt-1 uppercase">STOP</span>
            </button>
          )}
          
          <button 
            onClick={status.state === 'IDLE' ? handleStart : (status.state === 'PAUSE' ? handleResume : handlePause)}
            disabled={!isConnected && status.state === 'IDLE'}
            className={`w-20 h-20 md:w-24 md:h-24 flex flex-col items-center justify-center rounded-full shadow-2xl transition transform hover:scale-105 active:scale-95 disabled:opacity-30 ${
              (status.state === 'PAUSE' || status.state === 'IDLE') ? 'bg-indigo-600 shadow-indigo-200 text-white' : 'bg-amber-500 shadow-amber-200 text-white'
            }`}
          >
            {(status.state === 'PAUSE' || status.state === 'IDLE') ? (
              <>
                <Play fill="currentColor" className="w-6 h-6 md:w-9 md:h-9 ml-1" />
                <span className="text-[9px] md:text-[10px] font-black mt-1 uppercase">START</span>
              </>
            ) : (
              <>
                <Pause fill="currentColor" className="w-6 h-6 md:w-9 md:h-9" />
                <span className="text-[9px] md:text-[10px] font-black mt-1 uppercase">PAUSE</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* --- Modals (不使用 createPortal 增加穩定性) --- */}

      {/* 5. 設定面板 */}
      {showSettings && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm z-[100] flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden border border-white/20 animate-in zoom-in-95">
            <div className="p-6 border-b border-slate-50 flex justify-between items-center bg-slate-50/50">
              <h3 className="font-black text-slate-800 flex items-center gap-2"><Settings2 size={20}/> 偏好時長設定</h3>
              <button onClick={() => setShowSettings(false)} className="text-slate-400 hover:text-slate-600"><X size={24}/></button>
            </div>
            <div className="p-8 grid grid-cols-2 gap-8">
              <div className="space-y-2">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-widest">專注時長 (分鐘)</label>
                <input 
                  type="number" 
                  value={config.learning_t} 
                  onChange={e => {
                    const val = Math.max(1, Number(e.target.value));
                    setConfig({...config, learning_t: val});
                    setStatus({ countdown: val * 60 });
                  }} 
                  className="w-full bg-slate-50 px-4 py-3 rounded-2xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-black text-xl text-indigo-600 outline-none" 
                />
              </div>
              <div className="space-y-2">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-widest">目標輪次</label>
                <input 
                  type="number" 
                  value={config.target_count} 
                  onChange={e => {
                    const val = Math.max(1, Number(e.target.value));
                    setConfig({...config, target_count: val});
                    setStatus({ target_count: val });
                  }} 
                  className="w-full bg-slate-50 px-4 py-3 rounded-2xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-black text-xl text-indigo-600 outline-none" 
                />
              </div>
              <div className="space-y-2">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-widest">短休息 (分鐘)</label>
                <input 
                  type="number" 
                  value={config.short_rest_t} 
                  onChange={e => setConfig({...config, short_rest_t: Math.max(1, Number(e.target.value))})} 
                  className="w-full bg-slate-50 px-4 py-3 rounded-2xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none" 
                />
              </div>
              <div className="space-y-2">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-widest">長休息 (分鐘)</label>
                <input 
                  type="number" 
                  value={config.long_rest_t} 
                  onChange={e => setConfig({...config, long_rest_t: Math.max(1, Number(e.target.value))})} 
                  className="w-full bg-slate-50 px-4 py-3 rounded-2xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none" 
                />
              </div>
              <div className="space-y-2">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-widest">長休息間隔 (輪次)</label>
                <input 
                  type="number" 
                  value={config.long_rest_interval} 
                  onChange={e => setConfig({...config, long_rest_interval: Math.max(1, Number(e.target.value))})} 
                  className="w-full bg-slate-50 px-4 py-3 rounded-2xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none" 
                />
              </div>
            </div>
            <div className="p-6 bg-slate-50 flex justify-end">
              <button onClick={() => setShowSettings(false)} className="bg-indigo-600 text-white px-8 py-3 rounded-2xl font-black shadow-lg hover:bg-indigo-700 transition">完成設定</button>
            </div>
          </div>
        </div>
      )}

      {/* 6. 終止確認 */}
      {showStopConfirm && (
        <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-md z-[110] flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-2xl w-full max-w-sm overflow-hidden border border-white/20 animate-in zoom-in-95">
            <div className="p-8 text-center">
              <div className="bg-red-50 w-20 h-20 rounded-2xl flex items-center justify-center mx-auto mb-6 text-red-500">
                <AlertTriangle size={40} />
              </div>
              <h3 className="text-xl font-black text-slate-800 mb-2">要終止番茄鐘嗎？</h3>
              <p className="text-slate-500 text-sm leading-relaxed">終止後，當前這一輪的進度將不會被計入完成次數。</p>
            </div>
            <div className="p-6 bg-slate-50 flex gap-3">
              <button onClick={() => setShowStopConfirm(false)} className="flex-1 px-4 py-3 bg-white border border-slate-200 text-slate-700 rounded-2xl font-bold hover:bg-slate-100 transition">繼續</button>
              <button onClick={handleConfirmStop} className="flex-1 px-4 py-3 bg-red-500 text-white rounded-2xl font-bold hover:bg-red-600 shadow-lg shadow-red-100 transition">確認終止</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
