import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createPortal } from 'react-dom';
import { 
  ArrowLeft, CheckCircle2, History, Save, X, 
  AlignLeft, Activity, Edit3
} from 'lucide-react';
import { pomodorosApi, type PomodoroRecord } from '../api/pomodoros';

export default function HistoryEditScreen() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [record, setRecord] = useState<PomodoroRecord | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 編輯表單狀態
  const [formData, setFormData] = useState({
    summary: '',
    is_completed: false,
    tags: [] as string[],
    history: [] as any[]
  });

  const [tagInput, setTagInput] = useState('');

  useEffect(() => {
    if (id) fetchDetail();
  }, [id]);

  const fetchDetail = async () => {
    try {
      setIsLoading(true);
      const data = await pomodorosApi.getDetail(Number(id));
      setRecord(data);
      // 初始化表單
      setFormData({
        summary: data.summary || '',
        is_completed: data.is_completed,
        tags: (data.tags as any[]).map(t => t.name || t),
        history: [...data.history]
      });
    } catch (err) {
      setError('無法載入紀錄詳情');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSave = async () => {
    setIsSaving(true);
    try {
      await (await import('../api/axios')).default.patch(`/pomodoros/${id}/`, formData);
      setShowSuccess(true);
      // 延遲 1.5 秒後跳轉
      setTimeout(() => {
        navigate('/stats');
      }, 1500);
    } catch (err: any) {
      alert('儲存失敗：' + JSON.stringify(err.response?.data || err.message));
    } finally {
      setIsSaving(false);
    }
  };

  const handleAddTag = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && tagInput.trim()) {
      e.preventDefault();
      if (!formData.tags.includes(tagInput.trim())) {
        setFormData({ ...formData, tags: [...formData.tags, tagInput.trim()] });
      }
      setTagInput('');
    }
  };

  const removeTag = (tag: string) => {
    setFormData({ ...formData, tags: formData.tags.filter(t => t !== tag) });
  };

  const updateHistoryNote = (index: number, note: string) => {
    const newHistory = [...formData.history];
    newHistory[index] = { ...newHistory[index], note };
    setFormData({ ...formData, history: newHistory });
  };

  if (isLoading) {
    return <div className="flex flex-col items-center justify-center h-96 gap-4 text-slate-400">
      <RefreshCw className="animate-spin" size={32} />
      <span className="font-black uppercase tracking-widest text-sm">Synchronizing record...</span>
    </div>;
  }

  if (!record) return <div className="p-10 text-center text-red-500 font-bold">{error}</div>;

  return (
    <div className="max-w-6xl mx-auto pb-20 animate-in fade-in duration-500">
      {/* 成功彈窗 */}
      {showSuccess && createPortal(
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-md z-[500] flex items-center justify-center p-4 animate-in fade-in">
           <div className="bg-white p-10 rounded-[40px] shadow-2xl flex flex-col items-center border border-white animate-in zoom-in-95 duration-300">
              <div className="w-20 h-20 bg-emerald-500 rounded-full flex items-center justify-center text-white mb-6 shadow-lg shadow-emerald-200">
                 <CheckCircle2 size={40} />
              </div>
              <h3 className="text-2xl font-black text-slate-800 mb-2">儲存成功！</h3>
              <p className="text-slate-400 font-bold text-sm uppercase tracking-widest">Changes applied successfully</p>
           </div>
        </div>,
        document.body
      )}

      {/* 頂部導覽 */}
      <div className="flex items-center justify-between mb-8">
        <button 
          onClick={() => navigate('/stats')}
          className="flex items-center gap-2 text-slate-500 hover:text-indigo-600 font-bold transition group bg-white px-4 py-2 rounded-2xl shadow-sm border border-slate-100"
        >
          <ArrowLeft size={20} className="group-hover:-translate-x-1 transition-transform" /> 返回列表
        </button>
        <div className="flex gap-3">
          <button 
            onClick={() => navigate('/stats')}
            disabled={isSaving || showSuccess}
            className="px-6 py-3 bg-white border-2 border-slate-100 text-slate-500 rounded-2xl font-black hover:bg-slate-50 transition active:scale-95"
          >
            取消
          </button>
          <button 
            onClick={handleSave}
            disabled={isSaving || showSuccess}
            className="flex items-center gap-2 px-8 py-3 bg-indigo-600 text-white rounded-2xl font-black shadow-xl shadow-indigo-200 hover:bg-indigo-700 transition active:scale-95 disabled:opacity-50"
          >
            <Save size={20} /> {isSaving ? '正在儲存...' : '儲存變更'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* 左側：基礎資訊編輯 */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-white p-8 rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-xl mb-8 flex items-center gap-2">
              <Edit3 size={24} className="text-indigo-500"/> 基本資訊
            </h3>
            
            <div className="space-y-6">
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">專注 ID</label>
                <div className="bg-slate-50 px-4 py-2 rounded-xl text-slate-500 font-mono text-sm border border-slate-100">#{id}</div>
              </div>

              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">是否完成目標</label>
                <button 
                  onClick={() => setFormData({...formData, is_completed: !formData.is_completed})}
                  className={`w-full flex items-center justify-between p-4 rounded-2xl border-2 transition-all ${
                    formData.is_completed 
                      ? 'bg-emerald-50 border-emerald-200 text-emerald-700' 
                      : 'bg-slate-50 border-slate-200 text-slate-400'
                  }`}
                >
                  <span className="font-black uppercase tracking-tight">{formData.is_completed ? 'Goal Reached' : 'Incomplete'}</span>
                  {formData.is_completed ? <CheckCircle2 size={24}/> : <X size={24}/>}
                </button>
              </div>

              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-widest mb-2">標籤分類 Tags</label>
                <div className="bg-slate-50 p-4 rounded-2xl border border-slate-200 focus-within:border-indigo-500 transition-colors">
                  <div className="flex flex-wrap gap-2 mb-3">
                    {formData.tags.map(tag => (
                      <span key={tag} className="bg-white px-3 py-1 rounded-xl text-xs font-black text-indigo-600 shadow-sm flex items-center gap-1 group">
                        {tag}
                        <button onClick={() => removeTag(tag)} className="text-slate-300 hover:text-red-500"><X size={14}/></button>
                      </span>
                    ))}
                  </div>
                  <input 
                    type="text" 
                    value={tagInput}
                    onChange={e => setTagInput(e.target.value)}
                    onKeyDown={handleAddTag}
                    placeholder="輸入標籤後按 Enter"
                    className="w-full bg-transparent outline-none text-sm font-bold text-slate-700 placeholder:text-slate-300"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 右側：詳細說明與時間軸 */}
        <div className="lg:col-span-2 space-y-8">
          {/* 說明區塊 */}
          <div className="bg-white p-8 rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-xl mb-6 flex items-center gap-2">
              <AlignLeft size={24} className="text-indigo-500"/> 整體說明 Summary
            </h3>
            <textarea 
              value={formData.summary}
              onChange={e => setFormData({...formData, summary: e.target.value})}
              rows={4}
              placeholder="這次專注時段做了什麼呢？"
              className="w-full bg-slate-50 p-6 rounded-3xl border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none leading-relaxed"
            />
          </div>

          {/* 時間軸編輯區 */}
          <div className="bg-white p-8 rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <div className="flex justify-between items-center mb-8">
               <h3 className="font-black text-slate-800 text-xl flex items-center gap-2">
                <History size={24} className="text-indigo-500"/> 狀態歷史 Timeline
               </h3>
               <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Editable Notes</p>
            </div>
            
            <div className="space-y-6">
              {formData.history.map((h, i) => (
                <div key={i} className="flex gap-6 group relative">
                   <div className="flex flex-col items-center">
                      <div className={`w-3 h-3 rounded-full mt-1.5 ${h.state === 'WORK' ? 'bg-indigo-500 shadow-lg shadow-indigo-200' : 'bg-slate-200'}`}></div>
                      {i !== formData.history.length - 1 && <div className="flex-1 w-0.5 bg-slate-100 my-1"></div>}
                   </div>
                   
                   <div className="flex-1 bg-slate-50 p-6 rounded-3xl border border-slate-100 group-hover:border-indigo-100 transition-colors">
                      <div className="flex justify-between items-center mb-4">
                         <div className="flex items-center gap-3">
                            <span className="font-mono text-xs font-black text-indigo-400 bg-white px-2 py-1 rounded-lg shadow-sm">
                              {new Date(h.start_time).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                            </span>
                            <span className={`text-[10px] font-black uppercase tracking-widest ${h.state === 'WORK' ? 'text-indigo-600' : 'text-slate-400'}`}>
                              {h.state}
                            </span>
                         </div>
                         <span className="text-xs font-black text-slate-300 italic">{h.duration ? `${Math.round(h.duration)}m` : 'Ongoing'}</span>
                      </div>
                      
                      <div className="space-y-2">
                        <input 
                          type="text" 
                          value={h.note || ''} 
                          onChange={e => updateHistoryNote(i, e.target.value)}
                          placeholder="點擊此處添加這段時間的筆記..."
                          className="w-full bg-white px-4 py-2.5 rounded-xl border border-transparent focus:border-indigo-200 outline-none text-sm font-bold text-slate-600 placeholder:text-slate-300 transition-all shadow-sm"
                        />
                      </div>
                   </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function RefreshCw(props: any) {
  return (
    <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8" /><path d="M21 3v5h-5" /><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16" /><path d="M3 21v-5h5" />
    </svg>
  );
}
