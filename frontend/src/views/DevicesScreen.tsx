import { useState, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { Plus, Clock, Camera, Wifi, CheckCircle2, X, RefreshCw, Trash2, Edit3, ShieldCheck, Activity, Radio } from 'lucide-react';
import { devicesApi, type Device } from '../api/devices';
import { API_BASE_URL } from '../config';

export default function DevicesScreen() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isBroadcasting, setIsBroadcasting] = useState(false);
  const [isBroadcastingLoading, setIsBroadcastingLoading] = useState(false);
  const [showPairingModal, setShowPairingModal] = useState(false);
  const [selectedDevice, setSelectedDevice] = useState<Device | null>(null);

  useEffect(() => {
    fetchDevices(true);
    fetchBroadcastStatus();

    // 2. 每隔 20 秒自動刷新在線情況 (靜默刷新)
    const interval = setInterval(() => {
      fetchDevices(false);
      fetchBroadcastStatus();
    }, 20000);

    return () => clearInterval(interval);
  }, []);

  const fetchDevices = async (showLoading: boolean) => {
    try {
      if (showLoading) setIsLoading(true);
      const data = await devicesApi.list();
      setDevices(data.results);
    } catch (err) {
      console.error('Failed to fetch devices', err);
    } finally {
      if (showLoading) setIsLoading(false);
    }
  };

  const fetchBroadcastStatus = async () => {
    try {
      const res = await devicesApi.getBroadcastStatus();
      setIsBroadcasting(res.is_broadcasting);
    } catch (err) {
      console.error('Failed to fetch broadcast status', err);
    }
  };

  const handleToggleBroadcast = async () => {
    setIsBroadcastingLoading(true);
    const action = isBroadcasting ? 'stop' : 'start';
    try {
      await devicesApi.controlBroadcast(action);
      setIsBroadcasting(!isBroadcasting);
    } catch (err: any) {
      console.error('Broadcast control failed', err.response?.data);
      // 如果已經是在該狀態，後端回傳 400，我們就重新抓取狀態同步
      fetchBroadcastStatus();
    } finally {
      setIsBroadcastingLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm('確定要刪除此設備嗎？此操作不可還原。')) return;
    try {
      await devicesApi.delete(id);
      setDevices(devices.filter(d => d.id !== id));
    } catch (err) {
      alert('刪除失敗');
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6 p-4 md:p-8 lg:p-10">
      <div className="flex flex-col md:flex-row md:justify-between md:items-start gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-800">設備管理</h2>
          <p className="text-slate-500 text-sm mt-1 flex items-center gap-2">
            <Activity size={14} className={devices.some(d => d.is_online) ? 'text-emerald-500' : 'text-slate-300'} />
            管理與配對您的硬體設備
          </p>
        </div>
        
        <div className="flex items-center gap-3">
          {/* 伺服器廣播開關 */}
          <div className="flex items-center gap-3 bg-white px-4 py-2 rounded-xl border border-slate-200 shadow-sm">
            <div className="flex flex-col">
              <span className="text-xs font-black text-slate-400 uppercase tracking-wider">伺服器廣播</span>
              <span className={`text-xs font-bold ${isBroadcasting ? 'text-indigo-600' : 'text-slate-500'}`}>
                {isBroadcasting ? '發送中' : '已關閉'}
              </span>
            </div>
            <button 
              onClick={handleToggleBroadcast}
              disabled={isBroadcastingLoading}
              className={`w-12 h-6 rounded-full transition-all relative flex items-center px-1 ${isBroadcasting ? 'bg-indigo-500' : 'bg-slate-200'} ${isBroadcastingLoading ? 'opacity-50' : ''}`}
            >
              <div className={`bg-white w-4 h-4 rounded-full shadow-sm transition-all transform ${isBroadcasting ? 'translate-x-6' : 'translate-x-0'}`}>
                {isBroadcastingLoading && <RefreshCw size={10} className="animate-spin text-indigo-500 m-auto mt-0.5" />}
              </div>
            </button>
          </div>

          <button 
            onClick={() => setShowPairingModal(true)}
            className="bg-slate-800 text-white px-6 py-2.5 rounded-xl font-bold flex items-center justify-center gap-2 hover:bg-slate-900 transition shadow-lg"
          >
            <Plus size={20} /> 配對掃描
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="flex flex-col items-center justify-center h-64 gap-4 text-slate-400">
          <RefreshCw className="animate-spin" size={32} />
          <p className="font-medium">正在載入設備清單...</p>
        </div>
      ) : devices.length === 0 ? (
        <div className="bg-white border-2 border-dashed border-slate-200 rounded-3xl p-12 flex flex-col items-center justify-center text-center">
          <div className="bg-slate-50 p-6 rounded-full text-slate-300 mb-4">
            <Radio size={48} />
          </div>
          <h3 className="text-lg font-bold text-slate-700">尚未綁定任何設備</h3>
          <p className="text-slate-500 max-w-sm mt-2">請先開啟上方「伺服器廣播」按鈕，然後點擊「配對掃描」開始發現設備。</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {devices.map((device) => (
            <DeviceCard 
              key={device.id} 
              device={device} 
              onEdit={() => setSelectedDevice(device)}
              onDelete={() => handleDelete(device.id)}
            />
          ))}
        </div>
      )}

      {showPairingModal && <PairingModal onClose={() => { setShowPairingModal(false); fetchDevices(false); }} />}
      {selectedDevice && (
        <DeviceSettingsModal 
          device={selectedDevice} 
          onClose={() => setSelectedDevice(null)} 
          onUpdate={(updated) => {
            setDevices(devices.map(d => d.id === updated.id ? updated : d));
            setSelectedDevice(null);
          }}
        />
      )}
    </div>
  );
}

function DeviceCard({ device, onEdit, onDelete }: { device: Device, onEdit: () => void, onDelete: () => void }) {
  return (
    <div className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm hover:shadow-md transition-all flex flex-col h-full relative group">
      <div className="flex justify-between items-start mb-4">
        <div className={`p-3 rounded-xl ${device.device_type === 'pomodoro' ? 'bg-indigo-100 text-indigo-600' : 'bg-blue-100 text-blue-600'}`}>
          {device.device_type === 'pomodoro' ? <Clock size={24} /> : <Camera size={24} />}
        </div>
        <div className={`flex items-center gap-1.5 text-xs font-bold px-2.5 py-1 rounded-full ${device.is_online ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-100 text-slate-500'}`}>
          <span className={`w-1.5 h-1.5 rounded-full ${device.is_online ? 'bg-emerald-500' : 'bg-slate-400'}`}></span>
          {device.is_online ? '在線' : '離線'}
        </div>
      </div>
      
      <h3 className="font-bold text-lg text-slate-800">{device.device_name}</h3>
      <div className="space-y-1 mt-1">
        <p className="text-xs text-slate-400 uppercase font-mono tracking-tighter">CHIP ID: {device.id}</p>
        <p className="text-xs text-slate-400 uppercase font-bold tracking-wider">最後活動: {new Date(device.last_seen).toLocaleString()}</p>
      </div>
      
      <div className="mt-auto pt-6 flex justify-between items-center border-t border-slate-50 mt-6">
        <button onClick={onEdit} className="text-sm text-slate-600 hover:text-indigo-600 font-bold flex items-center gap-1 transition">
          <Edit3 size={14} /> 設定
        </button>
        <button onClick={onDelete} className="text-sm text-red-400 hover:text-red-600 font-bold flex items-center gap-1 transition">
          <Trash2 size={14} /> 移除
        </button>
      </div>
    </div>
  );
}

// 配對模組
function PairingModal({ onClose }: { onClose: () => void }) {
  const [step, setStep] = useState<'SCANNING' | 'FOUND' | 'SUCCESS'>('SCANNING');
  const [discoveredDevices, setDiscoveredDevices] = useState<any[]>([]);
  const [targetDevice, setTargetDevice] = useState<any>(null);
  const [deviceName, setDeviceName] = useState('');
  const [isSubmitting, setIsSaving] = useState(false);
  const [generatedKey, setGeneratedKey] = useState<string | null>(null);
  
  const wsRef = useRef<WebSocket | null>(null);

  // 進入組件即開啟 WS 監聽
  useEffect(() => {
    const wsUrl = API_BASE_URL.replace('http', 'ws') + '/devices/ws/pairing/';
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      setDiscoveredDevices(prev => {
        if (prev.find(d => (d.id || d.chip_id) === (data.id || data.chip_id))) return prev;
        return [...prev, data];
      });
    };

    return () => {
      ws.close();
    };
  }, []);

  const handleSelectDevice = (device: any) => {
    setTargetDevice(device);
    const type = device.type || device.device_type;
    setDeviceName(type === 'pomodoro' ? '我的番茄鐘' : '我的攝影機');
    setStep('FOUND');
  };

  const handleRegister = async () => {
    if (!deviceName) return;
    setIsSaving(true);
    try {
      const deviceId = targetDevice.id || targetDevice.chip_id;
      const deviceType = targetDevice.type || targetDevice.device_type;
      
      const res = await devicesApi.create({
        id: deviceId,
        device_name: deviceName,
        device_type: deviceType
      });
      setGeneratedKey(res.key);
      setStep('SUCCESS');
    } catch (err: any) {
      console.error('Registration failed details:', err.response?.data || err.message);
      const backendError = err.response?.data ? JSON.stringify(err.response.data) : '伺服器無回應';
      alert(`註冊失敗：${backendError}`);
    } finally {
      setIsSaving(false);
    }
  };

  return createPortal(
    <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-md z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden flex flex-col border border-white/20">
        <div className="flex justify-between items-center p-6 border-b border-slate-100">
          <h3 className="font-bold text-xl text-slate-800">設備配對精靈</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600 rounded-full p-1 hover:bg-slate-100 transition"><X size={24}/></button>
        </div>
        
        <div className="p-10 flex flex-col items-center justify-center min-h-[400px]">
          {step === 'SCANNING' && (
            <div className="w-full">
              <div className="relative mb-10 flex justify-center">
                <div className="w-24 h-24 rounded-full bg-indigo-50 flex items-center justify-center z-10 relative">
                  <RefreshCw size={40} className="text-indigo-500 animate-spin" />
                </div>
                <div className="absolute inset-0 bg-indigo-400 rounded-full animate-ping opacity-20"></div>
              </div>
              <h4 className="font-bold text-slate-800 text-lg mb-2 text-center">正在搜尋設備...</h4>
              <p className="text-slate-400 text-xs text-center mb-8 italic">請確認上方「伺服器廣播」已開啟</p>
              <div className="space-y-3 max-h-48 overflow-y-auto pr-2">
                {discoveredDevices.length === 0 ? (
                  <div className="text-center p-8 bg-slate-50 rounded-2xl border border-slate-100 border-dashed">
                     <Wifi size={24} className="mx-auto text-slate-300 mb-2 animate-pulse" />
                     <p className="text-slate-400 text-sm">等待設備廣播中...</p>
                  </div>
                ) : (
                  discoveredDevices.map(d => (
                    <button 
                      key={d.id || d.chip_id} 
                      onClick={() => handleSelectDevice(d)}
                      className="w-full flex items-center justify-between p-4 bg-slate-50 hover:bg-indigo-50 border border-slate-100 hover:border-indigo-200 rounded-2xl transition group"
                    >
                      <div className="flex items-center gap-3">
                        <div className="p-2 bg-white rounded-lg shadow-sm group-hover:text-indigo-500">
                          {(d.type || d.device_type) === 'pomodoro' ? <Clock size={18}/> : <Camera size={18}/>}
                        </div>
                        <div className="text-left">
                          <p className="font-bold text-slate-700">{(d.type || d.device_type) === 'pomodoro' ? '番茄鐘' : '攝影機'}</p>
                          <p className="text-xs font-mono text-slate-400">{d.id || d.chip_id} (@{d.ip})</p>
                        </div>
                      </div>
                      <Plus size={20} className="text-slate-300 group-hover:text-indigo-500" />
                    </button>
                  ))
                )}
              </div>
            </div>
          )}

          {step === 'FOUND' && (
            <div className="w-full animate-in slide-in-from-bottom-4">
              <div className="bg-emerald-50 text-emerald-600 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-6">
                <CheckCircle2 size={32} />
              </div>
              <h4 className="font-bold text-slate-800 text-xl mb-6 text-center">初始化新設備</h4>
              
              <div className="space-y-5">
                <div>
                  <label className="block text-sm font-bold text-slate-700 mb-2">為設備取個名字</label>
                  <input 
                    type="text" 
                    value={deviceName}
                    onChange={e => setDeviceName(e.target.value)}
                    className="w-full px-4 py-3 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-indigo-500 transition"
                  />
                </div>
                <div className="bg-slate-50 p-4 rounded-2xl border border-slate-100 text-sm space-y-2">
                  <div className="flex justify-between"><span className="text-slate-400">晶片 ID</span> <span className="font-mono font-bold text-slate-600">{targetDevice.id || targetDevice.chip_id}</span></div>
                  <div className="flex justify-between"><span className="text-slate-400">類型</span> <span className="font-bold text-slate-600">{targetDevice.type || targetDevice.device_type}</span></div>
                </div>
                <button 
                  onClick={handleRegister}
                  disabled={isSubmitting}
                  className="w-full bg-indigo-600 text-white py-3.5 rounded-2xl font-bold hover:bg-indigo-700 transition shadow-xl shadow-indigo-100 disabled:opacity-50"
                >
                  {isSubmitting ? '正在綁定...' : '確認綁定'}
                </button>
              </div>
            </div>
          )}

          {step === 'SUCCESS' && (
            <div className="w-full text-center animate-in zoom-in-95">
              <div className="bg-indigo-600 text-white w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-8 shadow-2xl shadow-indigo-200">
                <ShieldCheck size={40} />
              </div>
              <h4 className="text-2xl font-black text-slate-800 mb-2">配對成功！</h4>
              <p className="text-slate-500 mb-8">設備已成功與您的帳號關聯。</p>
              
              <div className="bg-slate-900 text-indigo-400 p-6 rounded-2xl mb-8 text-left relative group">
                <p className="text-xs font-bold text-indigo-500/50 uppercase tracking-widest mb-2">Device Secret Key (僅顯示一次)</p>
                <code className="block font-mono text-sm break-all leading-relaxed">{generatedKey}</code>
                <p className="mt-4 text-xs text-slate-500 italic">請務必將此 Key 燒錄至您的設備中，若遺失需重新配對。</p>
              </div>
              
              <button onClick={onClose} className="w-full border-2 border-slate-200 text-slate-700 py-3 rounded-2xl font-bold hover:bg-slate-50 transition">返回列表</button>
            </div>
          )}
        </div>
      </div>
    </div>,
    document.body
  );
}

function DeviceSettingsModal({ device, onClose, onUpdate }: { device: Device, onClose: () => void, onUpdate: (d: Device) => void }) {
  const [name, setName] = useState(device.device_name);
  const [isActive, setIsActive] = useState(device.is_active);
  const [isSaving, setIsSaving] = useState(false);

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const updated = await devicesApi.update(device.id, { device_name: name, is_active: isActive });
      onUpdate(updated);
    } catch (err) {
      alert('更新失敗');
    } finally {
      setIsSaving(false);
    }
  };

  return createPortal(
    <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-3xl shadow-xl w-full max-w-md overflow-hidden border border-slate-100">
        <div className="p-6 border-b border-slate-50 flex justify-between items-center">
          <h3 className="font-bold text-lg text-slate-800">設備設定</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600 transition"><X size={20}/></button>
        </div>
        <div className="p-8 space-y-6">
          <div>
            <label className="block text-sm font-bold text-slate-700 mb-2">設備名稱</label>
            <input 
              type="text" 
              value={name}
              onChange={e => setName(e.target.value)}
              className="w-full px-4 py-2.5 border border-slate-200 rounded-xl focus:ring-2 focus:ring-indigo-500 outline-none transition" 
            />
          </div>
          
          <div className="flex items-center justify-between p-4 bg-slate-50 rounded-2xl">
            <div>
              <p className="font-bold text-slate-700 text-sm">啟用狀態</p>
              <p className="text-xs text-slate-400">停用後設備將無法上傳紀錄</p>
            </div>
            <button 
              onClick={() => setIsActive(!isActive)}
              className={`w-12 h-6 rounded-full transition-colors relative ${isActive ? 'bg-indigo-500' : 'bg-slate-300'}`}
            >
              <div className={`absolute top-1 bg-white w-4 h-4 rounded-full transition-all ${isActive ? 'right-1' : 'left-1'}`}></div>
            </button>
          </div>

          <div className="text-xs text-slate-400 bg-slate-50 p-4 rounded-2xl space-y-1 font-mono">
            <p>CHIP ID: {device.id}</p>
            <p>TYPE: {device.device_type}</p>
          </div>
        </div>
        <div className="p-6 bg-slate-50/50 border-t border-slate-50 flex gap-3">
          <button onClick={onClose} className="flex-1 px-4 py-2.5 bg-white border border-slate-200 text-slate-700 rounded-xl font-bold hover:bg-slate-50 transition">取消</button>
          <button 
            onClick={handleSave} 
            disabled={isSaving}
            className="flex-1 px-4 py-2.5 bg-indigo-600 text-white rounded-xl font-bold hover:bg-indigo-700 shadow-lg shadow-indigo-100 transition disabled:opacity-50"
          >
            {isSaving ? '儲存中...' : '儲存變更'}
          </button>
        </div>
      </div>
    </div>,
    document.body
  );
}
