import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createPortal } from 'react-dom';
import { 
  ArrowLeft, CheckCircle2, History, Save, X, 
  AlignLeft, Edit3, Plus, Tag as TagIcon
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

  useEffect(() => {
    const timer = setTimeout(() => {
      if (tagInput.trim()) {
        tagsApi.list(tagInput).then(res => {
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
    <div className="max-w-6xl mx-auto pb-20 animate-in fade-in duration-500 p-4 md:p-8 lg:p-10">
      {showSuccess && createPortal(
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-md z-[500] flex items-center justify-center p-4 animate-in fade-in">
           <div className="bg-white p-8 md:p-12 rounded-3xl md:rounded-[50px] shadow-2xl flex flex-col items-center border border-white animate-in zoom-in-95">
              <div className="w-16 h-16 md:w-20 md:h-20 bg-emerald-500 rounded-full flex items-center justify-center text-white mb-6 shadow-lg shadow-emerald-200">
                 <CheckCircle2 size={32} />
              </div>
              <h3 className="text-xl md:text-2xl font-black text-slate-800 mb-2 uppercase tracking-tight">Saved!</h3>
              <p className="text-slate-400 font-bold text-xs uppercase tracking-[0.2em]">Record updated successfully</p>
           </div>
        </div>,
        document.body
      )}

      <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
        <button 
          onClick={() => navigate('/stats')}
          className="flex items-center gap-2 text-slate-500 hover:text-indigo-600 font-bold transition group bg-white px-4 py-2 rounded-2xl shadow-sm border border-slate-100 w-fit"
        >
          <ArrowLeft size={20} className="group-hover:-translate-x-1 transition-transform" /> 返回
        </button>
        <div className="flex gap-3">
          <button onClick={() => navigate('/stats')} disabled={isSaving || showSuccess} className="flex-1 md:flex-none px-6 py-2.5 bg-white border-2 border-slate-100 text-slate-500 rounded-2xl font-black hover:bg-slate-50 transition text-sm">CANCEL</button>
          <button onClick={handleSave} disabled={isSaving || showSuccess} className="flex-1 md:flex-none items-center justify-center gap-2 px-8 py-2.5 bg-indigo-600 text-white rounded-2xl font-black shadow-xl shadow-indigo-200 hover:bg-indigo-700 transition disabled:opacity-50 text-sm flex"><Save size={18} /> SAVE</button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 md:gap-10">
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-white p-6 md:p-10 rounded-3xl md:rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-lg md:text-xl mb-6 flex items-center gap-3">
              <div className="bg-indigo-100 p-2 rounded-xl text-indigo-600"><Edit3 size={18}/></div> Basic Info
            </h3>
            
            <div className="space-y-6">
              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] mb-2">Session ID</label>
                <div className="bg-slate-50 px-4 py-2 rounded-xl text-slate-500 font-mono text-sm border border-slate-100 shadow-inner w-fit">#{id}</div>
              </div>

              <div>
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] mb-2">Status</label>
                <button 
                  onClick={() => setFormData({...formData, is_completed: !formData.is_completed})}
                  className={`w-full flex items-center justify-between p-4 rounded-2xl border-2 transition-all ${
                    formData.is_completed ? 'bg-emerald-50 border-emerald-500 text-emerald-700 shadow-lg' : 'bg-slate-50 border-slate-200 text-slate-400'
                  }`}
                >
                  <span className="font-black uppercase tracking-widest text-xs">{formData.is_completed ? 'Goal Completed' : 'Interrupted'}</span>
                  {formData.is_completed ? <CheckCircle2 size={20}/> : <X size={20}/>}
                </button>
              </div>

              <div className="relative">
                <label className="block text-[10px] font-black text-slate-400 uppercase tracking-[0.2em] mb-2">Tags & Categories</label>
                <div className="bg-slate-50 p-4 rounded-2xl border-2 border-transparent focus-within:border-indigo-500 focus-within:bg-white transition-all shadow-inner">
                  <div className="flex flex-wrap gap-2 mb-3">
                    {formData.tags.map(tag => (
                      <span key={tag} className={`px-2.5 py-1 rounded-lg text-[10px] font-black shadow-sm flex items-center gap-1.5 border ${getTagStyle(tag)}`}>
                        {tag}
                        <button onClick={() => setFormData({...formData, tags: formData.tags.filter(t => t !== tag)})}><X size={10}/></button>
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
                      className="w-full bg-transparent outline-none text-sm font-bold text-slate-700"
                    />
                  </div>
                </div>

                {showSuggestions && (
                  <div ref={suggestionRef} className="absolute left-0 right-0 top-full mt-2 bg-white/95 backdrop-blur-xl rounded-2xl shadow-2xl border border-slate-100 z-50 overflow-hidden animate-in slide-in-from-top-2">
                    <div className="p-2 space-y-1">
                      {suggestions.map(s => (
                        <button key={s.id} onClick={() => addTag(s.name)} className="w-full flex items-center justify-between px-4 py-2.5 hover:bg-indigo-600 hover:text-white rounded-xl transition-all group">
                          <span className="font-bold text-xs">{s.name}</span>
                          <Plus size={14} className="text-slate-300 group-hover:text-white" />
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="lg:col-span-2 space-y-6 md:space-y-10">
          <div className="bg-white p-6 md:p-10 rounded-3xl md:rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <h3 className="font-black text-slate-800 text-lg md:text-xl mb-4 flex items-center gap-3">
              <div className="bg-indigo-50 p-2 rounded-xl text-indigo-600"><AlignLeft size={18}/></div> Session Summary
            </h3>
            <textarea 
              value={formData.summary}
              onChange={e => setFormData({...formData, summary: e.target.value})}
              rows={4}
              placeholder="What did you achieve during this session?"
              className="w-full bg-slate-50 p-5 md:p-8 rounded-2xl md:rounded-[35px] border-2 border-transparent focus:border-indigo-500 focus:bg-white transition-all font-bold text-slate-700 outline-none leading-relaxed text-sm md:text-base shadow-inner"
            />
          </div>

          <div className="bg-white p-6 md:p-10 rounded-3xl md:rounded-[45px] border border-slate-100 shadow-xl shadow-slate-200/40">
            <div className="flex justify-between items-center mb-8">
               <h3 className="font-black text-slate-800 text-lg md:text-xl flex items-center gap-3">
                <div className="bg-indigo-50 p-2 rounded-xl text-indigo-600"><History size={18}/></div> Event Timeline
               </h3>
               <span className="text-[10px] font-black bg-indigo-50 text-indigo-600 px-3 py-1 rounded-full uppercase tracking-widest hidden sm:block">Interactive</span>
            </div>
            
            <div className="space-y-6 pl-2 md:pl-4">
              {formData.history.map((h, i) => (
                <div key={i} className="flex gap-4 md:gap-8 group relative">
                   <div className="flex flex-col items-center">
                      <div className={`w-3 h-3 md:w-4 md:h-4 rounded-full mt-2 outline outline-4 ${h.state === 'WORK' ? 'bg-indigo-600 outline-indigo-50 shadow-lg' : 'bg-slate-200 outline-slate-50'}`}></div>
                      {i !== formData.history.length - 1 && <div className="flex-1 w-0.5 bg-slate-100 my-2"></div>}
                   </div>
                   
                   <div className="flex-1 bg-slate-50 p-5 md:p-8 rounded-2xl md:rounded-[35px] border border-slate-100 group-hover:border-indigo-200 group-hover:bg-white group-hover:shadow-lg transition-all duration-300">
                      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-4 md:mb-6 gap-2">
                         <div className="flex items-center gap-3">
                            <span className="font-mono text-[10px] font-black text-indigo-400 bg-white px-2 py-1 rounded-lg shadow-sm border border-indigo-50">
                              {new Date(h.start_time).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}
                            </span>
                            <span className={`text-[10px] font-black uppercase tracking-[0.15em] ${h.state === 'WORK' ? 'text-indigo-600' : 'text-slate-400'}`}>
                              {h.state}
                            </span>
                         </div>
                         <div className="bg-white px-3 py-0.5 rounded-full border border-slate-100 shadow-sm">
                           <span className="text-[10px] font-black text-slate-400 italic font-mono">{h.duration ? `${Math.round(h.duration)}m` : 'Live'}</span>
                         </div>
                      </div>
                      
                      <div className="relative">
                        <div className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-300 group-hover:text-indigo-400 transition-colors">
                           <Edit3 size={12}/>
                        </div>
                        <input 
                          type="text" 
                          value={h.note || ''} 
                          onChange={e => {
                            const newHist = [...formData.history];
                            newHist[i] = { ...newHist[i], note: e.target.value };
                            setFormData({ ...formData, history: newHist });
                          }}
                          placeholder="Add a thought..."
                          className="w-full bg-white/50 pl-9 pr-3 py-3 rounded-xl border border-transparent focus:border-indigo-200 focus:bg-white outline-none text-xs md:text-sm font-bold text-slate-600 placeholder:text-slate-300 transition-all shadow-sm"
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
