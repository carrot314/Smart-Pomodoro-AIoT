import React, { useState, useEffect, useRef } from 'react';
import { 
  Play, Pause, Square, Settings, BarChart2, MonitorSmartphone, 
  User, LogOut, Plus, Wifi, Camera, Clock, Zap, AlertCircle, 
  CheckCircle2, Flame, Calendar, ChevronRight, X, BrainCircuit, Activity
} from 'lucide-react';

// --- Mock Data ---
const MOCK_USER = { user_id: 'admin2', username: '超級管理員', email: 'admin@example.com' };
const MOCK_DEVICES = [
  { id: 'esp32-001', device_name: '桌面番茄鐘', device_type: 'pomodoro', is_online: true },
  { id: 'cam-001', device_name: '桌面攝影機', device_type: 'camera', is_online: true },
  { id: 'esp32-002', device_name: '客廳備用鐘', device_type: 'pomodoro', is_online: false },
];
const MOCK_STATS = { total_focus_minutes: 1420, current_streak: 5, longest_streak: 12 };

const MOCK_RECORDS = [
  { id: 1, title: '完成 4 輪專注', date: '今天 14:00 - 15:50', tags: ['Python', '學習'], note: '看完第三章並完成練習題', duration: 100 },
  { id: 2, title: '完成 2 輪專注', date: '昨天 09:30 - 10:25', tags: ['設計', 'UI/UX'], note: '規劃新版介面原型', duration: 50 },
  { id: 3, title: '完成 1 輪專注', date: '昨天 15:00 - 15:25', tags: ['回信'], note: '', duration: 25 },
];

// --- Main App Component ---
export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  if (!isAuthenticated) {
    return <LoginScreen onLogin={() => setIsAuthenticated(true)} />;
  }

  return <Dashboard onLogout={() => setIsAuthenticated(false)} />;
}

// --- Login Screen ---
function LoginScreen({ onLogin }) {
  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-md border border-slate-100">
        <div className="flex justify-center mb-6">
          <div className="bg-indigo-100 p-3 rounded-full text-indigo-500">
            <Clock size={32} />
          </div>
        </div>
        <h1 className="text-2xl font-bold text-center text-slate-800 mb-2">Smart Pomodoro</h1>
        <p className="text-center text-slate-500 mb-8">智慧 AI 輔助番茄鐘</p>
        
        <form onSubmit={(e) => { e.preventDefault(); onLogin(); }} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">帳號或 Email</label>
            <input type="text" defaultValue="admin2" className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition" />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">密碼</label>
            <input type="password" defaultValue="123456" className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition" />
          </div>
          <button type="submit" className="w-full bg-indigo-500 text-white py-2.5 rounded-lg font-semibold hover:bg-indigo-600 transition shadow-md shadow-indigo-200">
            登入
          </button>
        </form>
      </div>
    </div>
  );
}

// --- Dashboard Layout ---
function Dashboard({ onLogout }) {
  const [activeTab, setActiveTab] = useState('timer');

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col md:flex-row">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-white border-r border-slate-200 flex flex-col justify-between">
        <div className="p-4">
          <div className="flex items-center gap-3 font-bold text-xl text-slate-800 mb-8 px-2">
            <Clock className="text-indigo-500" /> SmartPomo
          </div>
          <nav className="space-y-1">
            <NavItem icon={<Clock />} label="計時器" active={activeTab === 'timer'} onClick={() => setActiveTab('timer')} />
            <NavItem icon={<BarChart2 />} label="統計數據" active={activeTab === 'stats'} onClick={() => setActiveTab('stats')} />
            <NavItem icon={<MonitorSmartphone />} label="設備管理" active={activeTab === 'devices'} onClick={() => setActiveTab('devices')} />
            <NavItem icon={<User />} label="個人設定" active={activeTab === 'profile'} onClick={() => setActiveTab('profile')} />
          </nav>
        </div>
        <div className="p-4 border-t border-slate-100">
          <button onClick={onLogout} className="flex items-center gap-3 w-full px-4 py-2 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition">
            <LogOut size={20} /> <span className="font-medium">登出</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-4 md:p-8">
        {activeTab === 'timer' && <TimerScreen />}
        {activeTab === 'stats' && <StatsScreen />}
        {activeTab === 'devices' && <DevicesScreen />}
        {activeTab === 'profile' && <ProfileScreen />}
      </main>
    </div>
  );
}

function NavItem({ icon, label, active, onClick }) {
  return (
    <button
      onClick={onClick}
      className={`flex items-center gap-3 w-full px-4 py-3 rounded-xl transition ${
        active ? 'bg-indigo-50 text-indigo-600 font-semibold' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-800 font-medium'
      }`}
    >
      {React.cloneElement(icon, { size: 20 })}
      {label}
    </button>
  );
}

// --- Timer Screen (Core Feature) ---
function TimerScreen() {
  const [timerState, setTimerState] = useState('IDLE'); // IDLE, WORK, PAUSE, REST
  const [timeLeft, setTimeLeft] = useState(25 * 60);
  const [currentRound, setCurrentRound] = useState(1);
  const [aiEvent, setAiEvent] = useState(null);

  // Simulation: Countdown
  useEffect(() => {
    let interval;
    if ((timerState === 'WORK' || timerState === 'REST') && timeLeft > 0) {
      interval = setInterval(() => setTimeLeft((prev) => prev - 1), 1000);
    } else if (timeLeft === 0) {
      if (timerState === 'WORK') {
        setTimerState('REST');
        setTimeLeft(5 * 60); // 5 min rest
      } else if (timerState === 'REST') {
        setTimerState('IDLE');
        setTimeLeft(25 * 60);
        setCurrentRound(prev => prev + 1);
      }
    }
    return () => clearInterval(interval);
  }, [timerState, timeLeft]);

  const toggleTimer = () => {
    if (timerState === 'IDLE' || timerState === 'PAUSE') setTimerState('WORK');
    else if (timerState === 'WORK') setTimerState('PAUSE');
  };

  const stopTimer = () => {
    setTimerState('IDLE');
    setTimeLeft(25 * 60);
    setAiEvent(null);
  };

  const formatTime = (seconds) => {
    const m = Math.floor(seconds / 60).toString().padStart(2, '0');
    const s = (seconds % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  };

  // Mock WebSocket Push Events
  const triggerAiEvent = (type) => {
    if (type === 'sleep') {
      setTimerState('PAUSE');
      setAiEvent('AI 偵測到您已閉眼，自動暫停計時');
    } else if (type === 'no_face') {
      setTimerState('PAUSE');
      setAiEvent('畫面無人臉，自動暫停計時');
    } else if (type === 'resume') {
      setTimerState('WORK');
      setAiEvent(null);
    }
  };

  // UI styling based on state
  const stateConfig = {
    IDLE: { color: 'text-slate-800', bg: 'bg-white', ring: 'ring-slate-100', text: '準備開始' },
    WORK: { color: 'text-indigo-500', bg: 'bg-indigo-50', ring: 'ring-indigo-200', text: '專注學習中' },
    PAUSE: { color: 'text-amber-500', bg: 'bg-amber-50', ring: 'ring-amber-200', text: '暫停中' },
    REST: { color: 'text-emerald-500', bg: 'bg-emerald-50', ring: 'ring-emerald-200', text: '休息時間' }
  };

  const currentConfig = stateConfig[timerState];

  return (
    <div className="max-w-4xl mx-auto h-full flex flex-col items-center py-4">
      {/* Target Devices Selection (Visible only in IDLE) */}
      {timerState === 'IDLE' && (
        <div className="w-full max-w-md flex gap-4 mb-8">
          <div className="flex-1 bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-2">
            <Clock size={16} className="text-slate-400" />
            <select className="bg-transparent w-full text-sm font-medium outline-none text-slate-700">
              <option>選擇番茄鐘裝置</option>
              {MOCK_DEVICES.filter(d => d.device_type === 'pomodoro').map(d => (
                <option key={d.id}>{d.device_name} {d.is_online?'(在線)':'(離線)'}</option>
              ))}
            </select>
          </div>
          <div className="flex-1 bg-white p-3 rounded-xl border border-slate-200 flex items-center gap-2">
            <Camera size={16} className="text-slate-400" />
            <select className="bg-transparent w-full text-sm font-medium outline-none text-slate-700">
              <option>選擇 AI 攝影機</option>
              {MOCK_DEVICES.filter(d => d.device_type === 'camera').map(d => (
                <option key={d.id}>{d.device_name} {d.is_online?'(在線)':'(離線)'}</option>
              ))}
            </select>
          </div>
        </div>
      )}

      {/* AI Alert Banner */}
      {aiEvent && (
        <div className="w-full max-w-md mb-6 bg-amber-50 border-l-4 border-amber-500 p-4 rounded-r-lg flex items-start gap-3 shadow-sm animate-in fade-in slide-in-from-top-4">
          <AlertCircle className="text-amber-500 shrink-0" />
          <div className="flex-1">
            <h3 className="text-amber-800 font-bold text-sm">AI 介入提示</h3>
            <p className="text-amber-700 text-sm mt-1">{aiEvent}</p>
          </div>
          <button onClick={() => triggerAiEvent('resume')} className="text-sm bg-amber-200 text-amber-800 px-3 py-1 rounded-md font-medium hover:bg-amber-300">
            我回來了
          </button>
        </div>
      )}

      {/* Timer Circle */}
      <div className={`relative flex items-center justify-center w-72 h-72 md:w-96 md:h-96 rounded-full ring-8 ${currentConfig.ring} ${currentConfig.bg} transition-colors duration-500 shadow-2xl mb-8`}>
        <div className="text-center">
          <div className="text-slate-400 font-bold tracking-widest text-sm mb-2 uppercase">{currentConfig.text}</div>
          <div className={`text-6xl md:text-8xl font-black font-mono tracking-tight ${currentConfig.color}`}>
            {formatTime(timeLeft)}
          </div>
          <div className="mt-4 text-slate-500 font-medium bg-white/50 inline-block px-4 py-1 rounded-full text-sm border border-slate-200">
            第 {currentRound} / 4 輪
          </div>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-6">
        {timerState !== 'IDLE' && (
          <button onClick={stopTimer} className="w-14 h-14 flex items-center justify-center rounded-full bg-slate-100 text-slate-600 hover:bg-slate-200 hover:text-slate-800 transition">
            <Square fill="currentColor" size={24} />
          </button>
        )}
        <button 
          onClick={toggleTimer} 
          className={`w-20 h-20 flex items-center justify-center rounded-full shadow-lg text-white transition transform hover:scale-105 active:scale-95 ${
            timerState === 'WORK' ? 'bg-amber-500 shadow-amber-200' : 'bg-indigo-500 shadow-indigo-200'
          }`}
        >
          {timerState === 'WORK' ? <Pause fill="currentColor" size={32} /> : <Play fill="currentColor" size={32} className="ml-2" />}
        </button>
      </div>

      {/* --- Developer Mock Panel --- */}
      <div className="mt-auto pt-12 w-full max-w-md">
        <div className="bg-slate-100 p-4 rounded-xl border border-slate-200 border-dashed">
          <p className="text-xs text-slate-500 font-bold mb-3 uppercase flex items-center gap-1"><BrainCircuit size={14}/> 原型測試：模擬 AI WebSocket 推播</p>
          <div className="flex gap-2">
            <button onClick={() => triggerAiEvent('sleep')} className="flex-1 bg-white border border-slate-300 text-slate-700 text-xs py-2 rounded shadow-sm hover:bg-slate-50">模擬「打瞌睡」</button>
            <button onClick={() => triggerAiEvent('no_face')} className="flex-1 bg-white border border-slate-300 text-slate-700 text-xs py-2 rounded shadow-sm hover:bg-slate-50">模擬「人不在」</button>
          </div>
        </div>
      </div>
    </div>
  );
}

// --- Stats Screen ---
function StatsScreen() {
  const [selectedRecord, setSelectedRecord] = useState(null);

  // Mock generating heatmap data
  const generateHeatmap = () => {
    const days = [];
    for (let i = 0; i < 35; i++) {
      const val = Math.floor(Math.random() * 4); // 0-3 levels
      days.push(val);
    }
    return days;
  };

  const getHeatmapColor = (val) => {
    switch(val) {
      case 1: return 'bg-indigo-200';
      case 2: return 'bg-indigo-400';
      case 3: return 'bg-indigo-600';
      default: return 'bg-slate-100';
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <h2 className="text-2xl font-bold text-slate-800">數據分析</h2>
      
      {/* Top Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm flex items-center gap-4">
          <div className="bg-blue-100 p-4 rounded-xl text-blue-500"><Activity size={28} /></div>
          <div>
            <p className="text-sm text-slate-500 font-medium">總專注時間</p>
            <p className="text-2xl font-bold text-slate-800">{Math.floor(MOCK_STATS.total_focus_minutes / 60)} <span className="text-lg text-slate-500 font-medium">小時</span> {MOCK_STATS.total_focus_minutes % 60} <span className="text-lg text-slate-500 font-medium">分鐘</span></p>
          </div>
        </div>
        <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm flex items-center gap-4">
          <div className="bg-orange-100 p-4 rounded-xl text-orange-500"><Flame size={28} /></div>
          <div>
            <p className="text-sm text-slate-500 font-medium">當前連續專注</p>
            <p className="text-2xl font-bold text-slate-800">{MOCK_STATS.current_streak} <span className="text-lg text-slate-500 font-medium">天</span></p>
          </div>
        </div>
        <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm flex items-center gap-4">
          <div className="bg-purple-100 p-4 rounded-xl text-purple-500"><Zap size={28} /></div>
          <div>
            <p className="text-sm text-slate-500 font-medium">最高連續紀錄</p>
            <p className="text-2xl font-bold text-slate-800">{MOCK_STATS.longest_streak} <span className="text-lg text-slate-500 font-medium">天</span></p>
          </div>
        </div>
      </div>

      {/* Heatmap Section */}
      <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm">
        <div className="flex justify-between items-center mb-6">
          <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2"><Calendar size={20} className="text-slate-400"/> 近期活躍度 (模擬熱力圖)</h3>
          <select className="bg-slate-50 border border-slate-200 text-sm rounded-lg px-3 py-1.5 outline-none">
            <option>2026年 4月</option>
            <option>2026年 3月</option>
          </select>
        </div>
        <div className="flex flex-wrap gap-2 justify-center pb-4">
          {generateHeatmap().map((val, i) => (
            <div key={i} className={`w-6 h-6 md:w-8 md:h-8 rounded-md ${getHeatmapColor(val)} cursor-pointer hover:ring-2 hover:ring-slate-300 transition`} title={`4月${i+1}日`}></div>
          ))}
        </div>
        <div className="flex justify-end items-center gap-2 text-xs text-slate-500 mt-2">
          <span>少</span>
          <div className="w-3 h-3 rounded-sm bg-slate-100"></div>
          <div className="w-3 h-3 rounded-sm bg-indigo-200"></div>
          <div className="w-3 h-3 rounded-sm bg-indigo-400"></div>
          <div className="w-3 h-3 rounded-sm bg-indigo-600"></div>
          <span>多</span>
        </div>
      </div>

      {/* History List */}
      <div className="bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden">
        <div className="p-6 border-b border-slate-100">
          <h3 className="text-lg font-bold text-slate-800">最近紀錄</h3>
        </div>
        <div className="divide-y divide-slate-100">
          {MOCK_RECORDS.map((record, i) => (
            <div key={i} onClick={() => setSelectedRecord(record)} className="p-4 px-6 hover:bg-slate-50 flex items-center justify-between transition cursor-pointer">
              <div className="flex flex-col">
                <span className="font-bold text-slate-800">{record.title}</span>
                <span className="text-sm text-slate-500 mt-1 flex items-center gap-2">
                  <span>{record.date}</span>
                  <span className="w-1 h-1 bg-slate-300 rounded-full"></span>
                  <span className="flex gap-1">
                    {record.tags.map(tag => (
                      <span key={tag} className="bg-slate-100 text-slate-600 text-xs px-2 py-0.5 rounded-md">{tag}</span>
                    ))}
                  </span>
                </span>
              </div>
              <ChevronRight className="text-slate-300" />
            </div>
          ))}
        </div>
      </div>
      
      {selectedRecord && <RecordDetailModal record={selectedRecord} onClose={() => setSelectedRecord(null)} />}
    </div>
  );
}

// --- Devices Screen ---
function DevicesScreen() {
  const [showPairingModal, setShowPairingModal] = useState(false);
  const [selectedDevice, setSelectedDevice] = useState(null);

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-slate-800">我的設備</h2>
        <button 
          onClick={() => setShowPairingModal(true)}
          className="bg-slate-800 text-white px-4 py-2 rounded-lg font-medium flex items-center gap-2 hover:bg-slate-700 transition"
        >
          <Plus size={18} /> 新增設備
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {MOCK_DEVICES.map((device) => (
          <div key={device.id} className="bg-white p-5 rounded-2xl border border-slate-200 shadow-sm relative group overflow-hidden">
            <div className="flex justify-between items-start mb-4">
              <div className={`p-3 rounded-xl ${device.device_type === 'pomodoro' ? 'bg-indigo-100 text-indigo-500' : 'bg-blue-100 text-blue-500'}`}>
                {device.device_type === 'pomodoro' ? <Clock size={24} /> : <Camera size={24} />}
              </div>
              <div className={`flex items-center gap-1.5 text-xs font-bold px-2.5 py-1 rounded-full ${device.is_online ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-100 text-slate-500'}`}>
                <span className={`w-1.5 h-1.5 rounded-full ${device.is_online ? 'bg-emerald-500' : 'bg-slate-400'}`}></span>
                {device.is_online ? '連線中' : '已離線'}
              </div>
            </div>
            <h3 className="font-bold text-lg text-slate-800">{device.device_name}</h3>
            <p className="text-sm text-slate-500 mt-1 uppercase">ID: {device.id}</p>
            
            <div className="mt-4 pt-4 border-t border-slate-100 flex justify-between items-center">
              <button onClick={() => setSelectedDevice(device)} className="text-sm text-slate-600 hover:text-indigo-600 font-medium">設定</button>
              <button className="text-sm text-red-500 hover:text-red-700 font-medium">刪除</button>
            </div>
          </div>
        ))}
      </div>

      {showPairingModal && <PairingModal onClose={() => setShowPairingModal(false)} />}
      {selectedDevice && <DeviceSettingsModal device={selectedDevice} onClose={() => setSelectedDevice(null)} />}
    </div>
  );
}

// Pairing Modal (Simulating UDP Broadcast via WS docs)
function PairingModal({ onClose }) {
  const [step, setStep] = useState(1); // 1: scanning, 2: found
  const [foundDevice, setFoundDevice] = useState(null);

  useEffect(() => {
    // Simulate finding a device after 3 seconds
    const timer = setTimeout(() => {
      setFoundDevice({ ip: '192.168.1.105', chip_id: 'new-esp32-abc', device_type: 'pomodoro' });
      setStep(2);
    }, 3000);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden flex flex-col">
        <div className="flex justify-between items-center p-4 border-b border-slate-100">
          <h3 className="font-bold text-lg text-slate-800">新增設備配對</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600"><X size={20}/></button>
        </div>
        
        <div className="p-8 flex flex-col items-center justify-center min-h-[300px]">
          {step === 1 ? (
            <>
              <div className="relative mb-8">
                <div className="w-24 h-24 rounded-full bg-blue-50 flex items-center justify-center z-10 relative">
                  <Wifi size={40} className="text-blue-500 animate-pulse" />
                </div>
                <div className="absolute inset-0 bg-blue-400 rounded-full animate-ping opacity-20"></div>
                <div className="absolute inset-[-1rem] bg-blue-200 rounded-full animate-ping opacity-20" style={{ animationDelay: '0.2s'}}></div>
              </div>
              <h4 className="font-bold text-slate-800 text-lg mb-2">正在搜尋區域網路設備...</h4>
              <p className="text-slate-500 text-sm text-center">請確認您的硬體設備已開啟配對模式，並與此電腦/手機處於同一個 Wi-Fi 網路中。</p>
            </>
          ) : (
            <div className="w-full flex flex-col items-center animate-in slide-in-from-bottom-4">
              <div className="w-16 h-16 rounded-full bg-emerald-100 flex items-center justify-center mb-4 text-emerald-500">
                <CheckCircle2 size={32} />
              </div>
              <h4 className="font-bold text-slate-800 text-lg mb-6">找到新設備！</h4>
              
              <div className="w-full bg-slate-50 p-4 rounded-xl border border-slate-200 mb-6">
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-slate-500">設備類型</span>
                  <span className="font-bold text-slate-800">{foundDevice.device_type === 'pomodoro' ? '番茄鐘' : '攝影機'}</span>
                </div>
                <div className="flex justify-between text-sm mb-2">
                  <span className="text-slate-500">IP 位址</span>
                  <span className="font-mono text-slate-800">{foundDevice.ip}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-slate-500">晶片 ID</span>
                  <span className="font-mono text-slate-800">{foundDevice.chip_id}</span>
                </div>
              </div>

              <div className="w-full space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">為設備命名</label>
                  <input type="text" placeholder="例如：書房番茄鐘" className="w-full px-4 py-2 border border-slate-300 rounded-lg outline-none focus:border-blue-500" />
                </div>
                <button onClick={onClose} className="w-full bg-blue-600 text-white py-2.5 rounded-lg font-semibold hover:bg-blue-700 transition">
                  綁定設備
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// --- New Modals for Records and Device Settings ---
function RecordDetailModal({ record, onClose }) {
  return (
    <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden flex flex-col">
        <div className="flex justify-between items-center p-4 border-b border-slate-100">
          <h3 className="font-bold text-lg text-slate-800">專注紀錄詳情</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600"><X size={20}/></button>
        </div>
        <div className="p-6">
          <div className="mb-6">
            <h4 className="text-2xl font-bold text-slate-800 mb-1">{record.title}</h4>
            <p className="text-slate-500">{record.date}</p>
          </div>
          
          <div className="space-y-4">
            <div className="flex justify-between items-center bg-slate-50 p-3 rounded-lg border border-slate-100">
              <span className="text-slate-600 font-medium">總專注時長</span>
              <span className="text-indigo-600 font-bold text-lg">{record.duration} <span className="text-sm font-normal">分鐘</span></span>
            </div>
            
            <div>
              <p className="text-sm font-bold text-slate-700 mb-2">標籤</p>
              <div className="flex gap-2 flex-wrap">
                {record.tags.map(tag => (
                  <span key={tag} className="bg-indigo-50 text-indigo-600 text-sm px-3 py-1 rounded-md font-medium">{tag}</span>
                ))}
              </div>
            </div>

            <div>
              <p className="text-sm font-bold text-slate-700 mb-2">備註</p>
              <div className="bg-slate-50 p-3 rounded-lg border border-slate-100 text-slate-600 text-sm min-h-[60px]">
                {record.note || '無備註內容'}
              </div>
            </div>
          </div>
        </div>
        <div className="p-4 border-t border-slate-100 flex justify-end gap-2 bg-slate-50/50">
          <button onClick={onClose} className="px-4 py-2 bg-white border border-slate-200 text-slate-700 rounded-lg font-medium hover:bg-slate-50">關閉</button>
          <button className="px-4 py-2 bg-indigo-500 text-white rounded-lg font-medium hover:bg-indigo-600 shadow-sm">編輯</button>
        </div>
      </div>
    </div>
  );
}

function DeviceSettingsModal({ device, onClose }) {
  return (
    <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden flex flex-col">
        <div className="flex justify-between items-center p-4 border-b border-slate-100">
          <h3 className="font-bold text-lg text-slate-800">設備設定</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600"><X size={20}/></button>
        </div>
        <div className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">設備名稱</label>
            <input type="text" defaultValue={device.device_name} className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none" />
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">設備類型</label>
            <select defaultValue={device.device_type} disabled className="w-full px-4 py-2 bg-slate-50 border border-slate-200 rounded-lg text-slate-500 outline-none cursor-not-allowed">
              <option value="pomodoro">番茄鐘</option>
              <option value="camera">攝影機</option>
            </select>
            <p className="text-xs text-slate-400 mt-1">設備類型由硬體註冊時決定，無法手動修改。</p>
          </div>
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-1">晶片 ID (唯讀)</label>
            <input type="text" defaultValue={device.id} readOnly className="w-full px-4 py-2 bg-slate-50 border border-slate-200 rounded-lg font-mono text-slate-500 outline-none cursor-not-allowed" />
          </div>
        </div>
        <div className="p-4 border-t border-slate-100 flex justify-end gap-2 bg-slate-50/50">
          <button onClick={onClose} className="px-4 py-2 bg-white border border-slate-200 text-slate-700 rounded-lg font-medium hover:bg-slate-50">取消</button>
          <button onClick={onClose} className="px-4 py-2 bg-indigo-500 text-white rounded-lg font-medium hover:bg-indigo-600 shadow-sm">儲存變更</button>
        </div>
      </div>
    </div>
  );
}

// --- Profile Screen ---
function ProfileScreen() {
  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h2 className="text-2xl font-bold text-slate-800">個人設定</h2>
      
      <div className="bg-white p-6 rounded-2xl border border-slate-100 shadow-sm flex items-center gap-6">
        <div className="w-24 h-24 rounded-full bg-slate-200 flex items-center justify-center text-slate-400 overflow-hidden shrink-0">
          <User size={48} />
        </div>
        <div className="flex-1">
          <h3 className="text-xl font-bold text-slate-800">{MOCK_USER.username}</h3>
          <p className="text-slate-500 mt-1">{MOCK_USER.email}</p>
          <div className="mt-4 flex gap-3">
            <button className="px-4 py-2 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-sm font-medium transition">更換頭像</button>
            <button className="px-4 py-2 border border-slate-200 hover:bg-slate-50 text-slate-700 rounded-lg text-sm font-medium transition">編輯資料</button>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden">
        <div className="p-4 border-b border-slate-100 bg-slate-50/50">
          <h3 className="font-bold text-slate-800">系統設定</h3>
        </div>
        <div className="p-6 space-y-6">
          <div className="flex justify-between items-center">
            <div>
              <p className="font-medium text-slate-800">預設番茄鐘時長</p>
              <p className="text-sm text-slate-500">每次專注學習的時間 (分鐘)</p>
            </div>
            <input type="number" defaultValue="25" className="w-20 px-3 py-1.5 border border-slate-300 rounded text-center outline-none" />
          </div>
          <div className="flex justify-between items-center">
            <div>
              <p className="font-medium text-slate-800">預設短休息時長</p>
              <p className="text-sm text-slate-500">每輪結束後的休息時間 (分鐘)</p>
            </div>
            <input type="number" defaultValue="5" className="w-20 px-3 py-1.5 border border-slate-300 rounded text-center outline-none" />
          </div>
          <div className="flex justify-between items-center pt-4 border-t border-slate-100">
            <div>
              <p className="font-medium text-slate-800">修改密碼</p>
              <p className="text-sm text-slate-500">定期更新密碼以保護帳號安全</p>
            </div>
            <button className="px-4 py-2 bg-slate-800 text-white rounded-lg text-sm font-medium hover:bg-slate-700">更新</button>
          </div>
        </div>
      </div>
    </div>
  );
}