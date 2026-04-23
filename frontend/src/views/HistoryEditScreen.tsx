import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createPortal } from 'react-dom';
import { 
  ArrowLeft, CheckCircle2, History, Save, X, 
  AlignLeft, Activity, Edit3, Search, Plus, Tag as TagIcon
} from 'lucide-react';
import { pomodorosApi, type PomodoroRecord } from '../api/pomodoros';
import { tagsApi, type Tag } from '../api/tags';

export default function HistoryEditScreen() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [record, setRecord] = useState<PomodoroRecord | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // 標籤搜尋相關
  const [tagInput, setTagInput] = useState('');
  const [suggestions, setSuggestions] = useState<Tag[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const suggestionRef = useRef<HTMLDivElement>(null);

  const [formData, setFormData] = useState({
    summary: '',
    is_completed: false,
    tags: [] as string[],
    history: [] as any[]
  });

  useEffect(() => {
    if (id) fetchDetail();
  }, [id]);

  // 監聽標籤輸入，進行模糊搜尋
  useEffect(() => {
    const timer = setTimeout(() => {
      if (tagInput.trim()) {
        tagsApi.list(tagInput).then(res => {
          // 過濾掉已經選取的標籤
          const filtered = res.results.filter(t => !formData.tags.includes(t.name));
          setSuggestions(filtered);
          setShowSuggestions(filtered.length > 0);
        });
      } else {
        setSuggestions([]);
        setShowSuggestions(false);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [tagInput, formData.tags]);

  // 點擊外部關閉建議清單
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (suggestionRef.current && !suggestionRef.current.contains(e.target as Node)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const fetchDetail = async () => {
    try {
      setIsLoading(true);
      const data = await pomodorosApi.getDetail(Number(id));
      setRecord(data);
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
      setTimeout(() => navigate('/stats'), 1500);
    } catch (err: any) {
      alert('儲存失敗：' + JSON.stringify(err.response?.data || err.message));
    } finally {
      setIsSaving(false);
    }
  };

  const addTag = (name: string) => {
    const cleanName = name.trim();
    if (cleanName && !formData.tags.includes(cleanName)) {
      setFormData({ ...formData, tags: [...formData.tags, cleanName] });
    }
    setTagInput('');
    setShowSuggestions(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      addTag(tagInput);
    } else if (e.key === 'Backspace' && !tagInput && formData.tags.length > 0) {
      // 支援 Backspace 刪除最後一個標籤
      const newTags = [...formData.tags];
      newTags.pop();
      setFormData({ ...formData, tags: newTags });
    }
  };

  const getTagStyle = (name: string) => {
    const colors = [
      'bg-blue-100 text-blue-700 border-blue-200',
      'bg-purple-100 text-purple-700 border-purple-200',
      'bg-pink-100 text-pink-700 border-pink-200',
      'bg-indigo-100 text-indigo-700 border-indigo-200',
      'bg-cyan-100 text-cyan-700 border-cyan-200',
      'bg-emerald-100 text-emerald-700 border-emerald-200'
    ];
    let hash = 0;
    for (let i = 0; i < name.length; i++) hash = name.charCodeAt(i) + ((hash << 5) - hash);
    return colors[Math.abs(hash) % colors.length];
  };

  if (isLoading) {
    return <div className="flex flex-col items-center justify-center h-96 gap-4 text-slate-400 font-black tracking-widest uppercase animate-pulse">Syncing...</div>;
  }

  if (!record) return <div className="p-10 text-center text-red-500 font-bold">{error}</div>;

  return (
    <div className="max-w-6xl mx-auto pb-20 animate-in fade-in duration-500">
      {/* 成功彈窗 */}
      {showSuccess && createPortal(
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-md z-[500] flex items-center justify-center p-4 animate-in fade-in">
           <div className="bg-white p-12 rounded-[50px] shadow-2xl flex flex-col items-center border border-white animate-in zoom-in-95">
              <div className="w-20 h-20 bg-emerald-500 rounded-full flex items-center justify-center text-white mb-6 shadow-lg shadow-emerald-200">
                 <CheckCircle2 size={40} />
              </div>
              <h3 className="text-2xl font-black text-slate-800 mb-2 uppercase tracking-tight">Saved!</h3>
              <p className="text-slate-400 font-bold text-xs uppercase tracking-[0.2em]">Record updated successfully</p>
           </div>
        </div>,
        document.body
      )}

      {/* Header */}
      <div className="flex items-center justify-between mb-10">
        <button 
          onClick={() => navigate('/stats')}
          className="flex items-center gap-2 text-slate-500 hover:text-indigo-600 font-bold transition group bg-white px-5 py-2.5 rounded-2xl shadow-sm border border-slate-100"
        >
          <ArrowLeft size={20} className="group-hover:-translate-x-1 transition-transform" /> Back to History
        </button>
        <div className="flex gap-4">
          <button onClick={() => navigate('/stats')} disabled={isSaving || showSuccess} className="px-8 py-3 bg-white border-2 border-slate-100 text-slate-500 rounded-2xl font-black hover:bg-slate-50 transition active:scale-95">CANCEL</button>
          <button onClick={handleSave} disabled={isSaving || showSuccess} className="flex items-center gap-2 px-10 py-3 bg-indigo-600 text-white rounded-2xl font-black shadow-xl shadow-indigo-200 hover:bg-indigo-700 transition active:scale-95 disabled:opacity-50"><Save size={20} /> {isSaving ? 'SAVING...' : 'SAVE CHANGES'}</button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-10">
        <div className="lg:col-span-1 space-y-8">
          <div className="bg-white p-10 rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-xl mb-8 flex items-center gap-3">
              <div className="bg-indigo-100 p-2 rounded-xl text-indigo-600"><Edit3 size={20}/></div> Basic Info
            </h3>
            
            <div className="space-y-8">
              <div>
                <label className="block text-xs font-black text-slate-400 uppercase tracking-[0.2em] mb-3">Session ID</label>
                <div className="bg-slate-50 px-5 py-3 rounded-2xl text-slate-500 font-mono text-sm border border-slate-100 shadow-inner">#{id}</div>
              </div>

              <div>
                <label className="block text-xs font-black text-slate-400 uppercase tracking-[0.2em] mb-3">Status</label>
                <button 
                  onClick={() => setFormData({...formData, is_completed: !formData.is_completed})}
                  className={`w-full flex items-center justify-between p-5 rounded-[25px] border-2 transition-all ${
                    formData.is_completed ? 'bg-emerald-50 border-emerald-500 text-emerald-700 shadow-lg shadow-emerald-100' : 'bg-slate-50 border-slate-200 text-slate-400 shadow-inner'
                  }`}
                >
                  <span className="font-black uppercase tracking-widest text-sm">{formData.is_completed ? 'Goal Completed' : 'Interrupted'}</span>
                  {formData.is_completed ? <CheckCircle2 size={24}/> : <X size={24}/>}
                </button>
              </div>

              <div className="relative">
                <label className="block text-xs font-black text-slate-400 uppercase tracking-[0.2em] mb-3">Tags & Categories</label>
                <div className="bg-slate-50 p-5 rounded-[30px] border-2 border-transparent focus-within:border-indigo-500 focus-within:bg-white transition-all shadow-inner">
                  <div className="flex flex-wrap gap-2 mb-4">
                    {formData.tags.map(tag => (
                      <span key={tag} className={`px-3 py-1 rounded-xl text-xs font-black shadow-sm flex items-center gap-1.5 border ${getTagStyle(tag)}`}>
                        {tag}
                        <button onClick={() => setFormData({...formData, tags: formData.tags.filter(t => t !== tag)})} className="hover:text-red-500 transition-colors"><X size={12}/></button>
                      </span>
                    ))}
                  </div>
                  <div className="flex items-center gap-2">
                    <TagIcon size={14} className="text-slate-300"/>
                    <input 
                      type="text" 
                      value={tagInput}
                      onChange={e => setTagInput(e.target.value)}
                      onKeyDown={handleKeyDown}
                      onFocus={() => setShowSuggestions(suggestions.length > 0)}
                      placeholder="Add tag..."
                      className="w-full bg-transparent outline-none text-sm font-bold text-slate-700 placeholder:text-slate-300"
                    />
                  </div>
                </div>

                {/* Tag Auto-suggest List */}
                {showSuggestions && (
                  <div ref={suggestionRef} className="absolute left-0 right-0 top-full mt-2 bg-white/90 backdrop-blur-xl rounded-3xl shadow-2xl border border-white z-50 overflow-hidden animate-in slide-in-from-top-2">
                    <div className="p-2 space-y-1">
                      {suggestions.map(s => (
                        <button
                          key={s.id}
                          onClick={() => addTag(s.name)}
                          className="w-full flex items-center justify-between px-4 py-3 hover:bg-indigo-600 hover:text-white rounded-2xl transition-all group"
                        >
                          <span className="font-bold text-sm">{s.name}</span>
                          <Plus size={16} className="text-slate-300 group-hover:text-white" />
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-2 space-y-10">
          <div className="bg-white p-10 rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-xl mb-6 flex items-center gap-3">
              <div className="bg-indigo-50 p-2 rounded-xl text-indigo-600"><AlignLeft size={20}/></div> Session Summary
            </h3>
            <textarea 
              value={formData.summary}
              onChange={e => setFormData({...formData, summary: e.target.value})}
              rows={4}
              placeholder="What did you achieve during this session?"
              className="w-full bg-slate-50 p-8 rounded-[35px] border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none leading-relaxed shadow-inner"
            />
          </div>

          <div className="bg-white p-10 rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <div className="flex justify-between items-center mb-10">
               <h3 className="font-black text-slate-800 text-xl flex items-center gap-3">
                <div className="bg-indigo-50 p-2 rounded-xl text-indigo-600"><History size={20}/></div> Event Timeline
               </h3>
               <span className="text-xs font-black bg-indigo-50 text-indigo-600 px-3 py-1 rounded-full uppercase tracking-widest">Interactive</span>
            </div>
            
            <div className="space-y-8 pl-4">
              {formData.history.map((h, i) => (
                <div key={i} className="flex gap-8 group relative">
                   <div className="flex flex-col items-center">
                      <div className={`w-4 h-4 rounded-full mt-2 outline outline-4 ${h.state === 'WORK' ? 'bg-indigo-600 outline-indigo-50 shadow-lg' : 'bg-slate-200 outline-slate-50'}`}></div>
                      {i !== formData.history.length - 1 && <div className="flex-1 w-0.5 bg-slate-100 my-2"></div>}
                   </div>
                   
                   <div className="flex-1 bg-slate-50 p-8 rounded-[35px] border border-slate-100 group-hover:border-indigo-200 group-hover:bg-white group-hover:shadow-lg transition-all duration-300">
                      <div className="flex justify-between items-center mb-6">
                         <div className="flex items-center gap-4">
                            <span className="font-mono text-xs font-black text-indigo-400 bg-white px-3 py-1.5 rounded-xl shadow-sm border border-indigo-50">
                              {new Date(h.start_time).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                            </span>
                            <span className={`text-xs font-black uppercase tracking-[0.2em] ${h.state === 'WORK' ? 'text-indigo-600' : 'text-slate-400'}`}>
                              {h.state}
                            </span>
                         </div>
                         <div className="bg-white px-3 py-1 rounded-full border border-slate-100 shadow-sm">
                           <span className="text-xs font-black text-slate-400 italic font-mono">{h.duration ? `${Math.round(h.duration)}m` : 'Live'}</span>
                         </div>
                      </div>
                      
                      <div className="relative">
                        <div className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-300 group-hover:text-indigo-400 transition-colors">
                           <Edit3 size={14}/>
                        </div>
                        <input 
                          type="text" 
                          value={h.note || ''} 
                          onChange={e => {
                            const newHist = [...formData.history];
                            newHist[i] = { ...newHist[i], note: e.target.value };
                            setFormData({ ...formData, history: newHist });
                          }}
                          placeholder="Add a thought for this phase..."
                          className="w-full bg-white/50 pl-10 pr-4 py-4 rounded-2xl border border-transparent focus:border-indigo-200 focus:bg-white outline-none text-sm font-bold text-slate-600 placeholder:text-slate-300 transition-all shadow-sm"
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
