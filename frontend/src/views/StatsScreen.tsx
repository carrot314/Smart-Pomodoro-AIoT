import { useState, useEffect } from 'react';
import { 
  Activity, Flame, Zap, Calendar, ChevronRight, Clock, CheckCircle2, 
  History as HistoryIcon, ChevronLeft, Filter, Layers, MoreHorizontal
} from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { pomodorosApi, type PomodoroRecord, type StreakStats } from '../api/pomodoros';

type DateFilterType = 'today' | 'week' | 'month' | 'all';

export default function StatsScreen() {
  const navigate = useNavigate();
  
  const [streak, setStreak] = useState<StreakStats | null>(null);
  const [history, setHistory] = useState<PomodoroRecord[]>([]);
  const [heatmapData, setHeatmapData] = useState<number[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isListLoading, setIsListLoading] = useState(false);
  
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [dateFilter, setDateFilter] = useState<DateFilterType>('today');
  
  const [hoveredDay, setHoveredDay] = useState<{index: number, mins: number, x: number, y: number} | null>(null);
  
  const now = new Date();
  const [viewDate, setViewDate] = useState({ year: now.getFullYear(), month: now.getMonth() + 1 });

  useEffect(() => {
    fetchStreakData();
  }, []);

  useEffect(() => {
    fetchHistoryList();
  }, [page, dateFilter]);

  useEffect(() => {
    fetchHeatmap();
  }, [viewDate]);

  const fetchStreakData = async () => {
    try {
      setIsLoading(true);
      try { await pomodorosApi.rebuildStats(); } catch(e) { console.warn(e); }
      const streakRes = await pomodorosApi.getStreak();
      setStreak(streakRes);
    } catch (err) {
      console.error('Failed to fetch streak', err);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchHistoryList = async () => {
    setIsListLoading(true);
    try {
      const params: any = { 
        page, 
        page_size: 10,
        ordering: '-id'
      };

      if (dateFilter !== 'all') {
        const date = new Date();
        if (dateFilter === 'week') date.setDate(date.getDate() - 7);
        else if (dateFilter === 'month') date.setMonth(date.getMonth() - 1);
        params.start_time_after = date.toISOString().split('T')[0];
      }

      const res = await pomodorosApi.getHistory(params);
      setHistory(res.results);
      setTotalPages(Math.ceil(res.count / 10));
    } catch (err) {
      console.error('Failed to fetch history', err);
    } finally {
      setIsListLoading(false);
    }
  };

  const fetchHeatmap = async () => {
    try {
      const data = await pomodorosApi.getHeatmap(viewDate.year, viewDate.month);
      setHeatmapData(data);
    } catch (err) {
      console.error('Failed to fetch heatmap', err);
    }
  };

  const handleShowDetail = (id: number) => navigate(`/stats/${id}`);

  const calculateDuration = (start: string, end: string | null) => {
    if (!end) return 0;
    const diff = new Date(end).getTime() - new Date(start).getTime();
    return Math.round(diff / 1000 / 60);
  };

  const getHeatmapColor = (minutes: number) => {
    if (minutes === 0) return 'bg-slate-200/50';
    if (minutes < 25) return 'bg-indigo-200';
    if (minutes < 100) return 'bg-indigo-400';
    if (minutes < 200) return 'bg-indigo-600';
    return 'bg-indigo-800';
  };

  const changeMonth = (offset: number) => {
    let newMonth = viewDate.month + offset;
    let newYear = viewDate.year;
    if (newMonth > 12) { newMonth = 1; newYear++; }
    if (newMonth < 1) { newMonth = 12; newYear--; }
    setViewDate({ year: newYear, month: newMonth });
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

  const getPageNumbers = () => {
    const pages = [];
    if (totalPages <= 7) {
      for (let i = 1; i <= totalPages; i++) pages.push(i);
    } else {
      pages.push(1);
      if (page > 4) pages.push('...');
      const start = Math.max(2, page - 1);
      const end = Math.min(totalPages - 1, page + 1);
      for (let i = start; i <= end; i++) pages.push(i);
      if (page < totalPages - 3) pages.push('...');
      pages.push(totalPages);
    }
    return pages;
  };

  if (isLoading) {
    return <div className="flex items-center justify-center h-64 text-slate-400 font-bold animate-pulse text-lg tracking-widest uppercase">Syncing stats...</div>;
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6 md:space-y-8 pb-20 animate-in fade-in duration-700 p-4 md:p-8 lg:p-10">
      <div className="flex items-center gap-4">
        <div className="bg-indigo-600 p-3 rounded-2xl text-white shadow-lg shadow-indigo-200 shrink-0">
          <Activity size={24} />
        </div>
        <div>
          <h2 className="text-2xl md:text-3xl font-black text-slate-800 tracking-tight">數據統計</h2>
          <p className="text-slate-400 text-[10px] font-bold uppercase tracking-widest">Focus Analysis & History</p>
        </div>
      </div>
      
      {/* 1. 生涯統計卡片 (行動端堆疊) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 md:gap-6">
        <StatsCard 
          icon={<Clock size={20} />} 
          label="總專注時間" 
          value={`${Math.floor((streak?.total_focus_minutes || 0) / 60)}`}
          unit="小時"
          subValue={`共 ${Math.round(streak?.total_focus_minutes || 0)} 分鐘`}
          colorClass="text-blue-600"
          bgClass="bg-blue-100/80 border-blue-200"
          accentBg="bg-blue-600"
          desc="Accumulated effort"
        />
        <StatsCard 
          icon={<Flame size={20} />} 
          label="當前連續天數" 
          value={`${streak?.current_streak || 0}`}
          unit="天"
          subValue="Keep the streak!"
          colorClass="text-orange-600"
          bgClass="bg-orange-100/80 border-orange-200"
          accentBg="bg-orange-600"
          desc="Current momentum"
        />
        <StatsCard 
          icon={<Zap size={20} />} 
          label="最高連續紀錄" 
          value={`${streak?.longest_streak || 0}`}
          unit="天"
          subValue="Personal best"
          colorClass="text-purple-600"
          bgClass="bg-purple-100/80 border-purple-200"
          accentBg="bg-purple-600"
          desc="Personal best"
        />
      </div>

      {/* 2. 月度熱力圖 (行動端捲動) */}
      <div className="bg-white p-6 md:p-10 rounded-[32px] md:rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/50 relative overflow-hidden">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
          <div>
            <h3 className="text-lg md:text-xl font-black text-slate-800 flex items-center gap-2">
              <Calendar size={24} className="text-indigo-600"/> {viewDate.year}年 {viewDate.month}月
            </h3>
            <p className="text-slate-400 text-xs font-bold uppercase mt-1">Activity Heatmap</p>
          </div>
          <div className="flex gap-2 bg-slate-100 p-1.5 rounded-2xl w-full sm:w-auto justify-between sm:justify-start">
            <button onClick={() => changeMonth(-1)} className="p-2 hover:bg-white hover:text-indigo-600 rounded-xl transition-all text-slate-500 shadow-sm"><ChevronLeft size={20}/></button>
            <button onClick={() => setViewDate({ year: now.getFullYear(), month: now.getMonth() + 1 })} className="px-4 text-xs font-black text-slate-600 hover:text-indigo-600 transition-colors uppercase tracking-widest">Today</button>
            <button onClick={() => changeMonth(1)} className="p-2 hover:bg-white hover:text-indigo-600 rounded-xl transition-all text-slate-500 shadow-sm"><ChevronRight size={20}/></button>
          </div>
        </div>
        
        <div className="overflow-x-auto pb-4 -mx-2 px-2 scrollbar-hide">
          <div className="flex flex-wrap gap-2 md:gap-3 justify-start min-w-[300px]">
            {heatmapData.map((mins, i) => {
              const isToday = now.getFullYear() === viewDate.year && 
                              (now.getMonth() + 1) === viewDate.month && 
                              now.getDate() === (i + 1);
              
              return (
                <div 
                  key={i} 
                  onMouseEnter={(e) => {
                    const rect = e.currentTarget.getBoundingClientRect();
                    setHoveredDay({ index: i, mins, x: rect.left + rect.width / 2, y: rect.top - 15 });
                  }}
                  onMouseLeave={() => setHoveredDay(null)}
                  className={`w-8 h-8 sm:w-10 sm:h-10 md:w-12 md:h-12 rounded-xl md:rounded-2xl ${getHeatmapColor(mins)} transition-all duration-300 transform hover:scale-110 hover:shadow-lg cursor-pointer ${
                    isToday ? 'ring-2 md:ring-4 ring-amber-400 shadow-md z-10' : ''
                  }`}
                ></div>
              );
            })}
          </div>
        </div>

        {hoveredDay && (
          <div 
            className="fixed z-[200] pointer-events-none transform -translate-x-1/2 -translate-y-full bg-slate-900/90 backdrop-blur-md text-white px-4 py-2.5 rounded-2xl shadow-2xl border border-white/10 animate-in fade-in zoom-in-95 duration-200"
            style={{ left: hoveredDay.x, top: hoveredDay.y }}
          >
            <p className="text-xs font-black text-indigo-400 uppercase tracking-widest mb-0.5">{viewDate.month}月 {hoveredDay.index + 1}日</p>
            <p className="font-bold text-sm">{Math.round(hoveredDay.mins)} <span className="text-xs font-medium text-slate-300">分鐘專注</span></p>
            <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-full border-[6px] border-transparent border-t-slate-900/90"></div>
          </div>
        )}
      </div>

      {/* 3. 歷史紀錄清單 (行動端優化) */}
      <div className="bg-white rounded-[32px] md:rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/50 overflow-hidden">
        <div className="p-6 md:p-10 border-b border-slate-50 flex flex-col md:flex-row md:justify-between md:items-center gap-6 bg-slate-50/30">
          <div>
            <h3 className="text-lg md:text-xl font-black text-slate-800 flex items-center gap-2">
              <HistoryIcon size={24} className="text-slate-500" /> 專注紀錄清單
            </h3>
            <div className="flex items-center gap-2 mt-1">
               <Layers size={12} className="text-slate-400"/>
               <p className="text-slate-400 text-xs font-black uppercase tracking-widest">History Management</p>
            </div>
          </div>
          
          <div className="flex bg-white p-1 rounded-2xl border border-slate-200 shadow-sm overflow-x-auto w-full md:w-auto">
            {(['today', 'week', 'month', 'all'] as const).map((f) => (
              <button
                key={f}
                onClick={() => { setDateFilter(f); setPage(1); }}
                className={`px-4 py-2 text-xs font-black uppercase tracking-widest transition-all rounded-xl flex-1 md:flex-none ${
                  dateFilter === f ? 'bg-indigo-600 text-white shadow-md' : 'text-slate-400 hover:text-slate-600'
                }`}
              >
                {f}
              </button>
            ))}
          </div>
        </div>

        <div className={`divide-y divide-slate-50 transition-opacity duration-300 ${isListLoading ? 'opacity-40 pointer-events-none' : 'opacity-100'}`}>
          {history.length === 0 ? (
            <div className="p-16 md:p-24 text-center">
               <Filter size={48} className="mx-auto text-slate-100 mb-4" />
               <p className="text-slate-300 font-black uppercase tracking-[0.2em]">No records found</p>
            </div>
          ) : (
            history.map((record) => {
              const duration = record.duration || calculateDuration(record.start_time, record.end_time);
              return (
                <div 
                  key={record.id} 
                  onClick={() => handleShowDetail(record.id)} 
                  className="p-4 md:p-6 px-6 md:px-10 hover:bg-indigo-50/30 flex items-center justify-between transition-all group cursor-pointer"
                >
                  <div className="flex items-center gap-4 md:gap-8">
                    <div className={`w-10 h-10 md:w-14 md:h-14 rounded-xl md:rounded-2xl flex items-center justify-center shrink-0 shadow-sm transition-transform group-hover:scale-110 ${record.is_completed ? 'bg-emerald-100 text-emerald-600' : 'bg-slate-100 text-slate-400'}`}>
                      {record.is_completed ? <CheckCircle2 size={20} className="md:w-7 md:h-7" /> : <Activity size={20} className="md:w-7 md:h-7" />}
                    </div>
                    <div className="flex flex-col">
                      <div className="flex items-center gap-2 md:gap-3">
                        <span className="text-sm md:text-lg font-black text-slate-800 group-hover:text-indigo-600 transition-colors line-clamp-1">
                          Session #{record.id}
                        </span>
                        {record.is_completed && <span className="bg-emerald-500 text-white text-xs font-black px-1.5 py-0.5 rounded uppercase shrink-0">Done</span>}
                      </div>
                      <div className="flex flex-wrap items-center gap-2 md:gap-4 mt-1">
                        <span className="text-xs font-bold text-slate-400 font-mono tracking-tighter uppercase whitespace-nowrap">{new Date(record.start_time).toLocaleDateString()}</span>
                        <span className="hidden sm:block w-1 h-1 bg-slate-300 rounded-full"></span>
                        <span className="text-xs font-black text-indigo-500 whitespace-nowrap">{duration} MINS</span>
                        <div className="hidden sm:flex gap-1.5">
                          {(record.tags as any[]).map((tag: any) => (
                            <span key={tag.id || tag} className={`border text-xs px-2.5 py-0.5 rounded-full font-black uppercase tracking-tighter shadow-sm ${getTagStyle(tag.name || tag)}`}>
                              {tag.name || tag}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="bg-slate-50 p-2 rounded-full text-slate-300 group-hover:bg-indigo-600 group-hover:text-white transition-all">
                     <ChevronRight size={18} />
                  </div>
                </div>
              );
            })
          )}
        </div>

        {totalPages > 1 && (
          <div className="p-8 md:p-10 bg-slate-50/50 border-t border-slate-100 flex flex-col md:flex-row items-center justify-center gap-6">
             <div className="flex items-center gap-3">
                <PaginationButton 
                  disabled={page === 1} 
                  onClick={() => setPage(page - 1)}
                  icon={<ChevronLeft size={20}/>}
                />
                
                <div className="flex items-center gap-2">
                  {getPageNumbers().map((p, idx) => (
                    typeof p === 'number' ? (
                      <button
                        key={idx}
                        onClick={() => setPage(p)}
                        className={`w-10 h-10 md:w-11 md:h-11 rounded-xl font-black text-xs md:text-sm transition-all border-2 ${
                          page === p 
                            ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-200 border-indigo-600' 
                            : 'bg-white text-slate-500 hover:bg-indigo-50 hover:text-indigo-600 border-slate-300 shadow-sm'
                        }`}
                      >
                        {p}
                      </button>
                    ) : (
                      <div key={idx} className="w-8 flex justify-center text-slate-400">
                        <MoreHorizontal size={18} />
                      </div>
                    )
                  ))}
                </div>

                <PaginationButton 
                  disabled={page === totalPages} 
                  onClick={() => setPage(page + 1)}
                  icon={<ChevronRight size={20}/>}
                />
             </div>

             <div className="text-xs font-black text-slate-400 uppercase tracking-[0.2em] bg-white px-4 py-1.5 rounded-full border border-slate-200 shadow-inner">
               Page {page} of {totalPages}
             </div>
          </div>
        )}
      </div>
    </div>
  );
}

function PaginationButton({ disabled, onClick, icon }: any) {
  return (
    <button
      disabled={disabled}
      onClick={onClick}
      className="p-2.5 md:p-3 bg-white border-2 border-slate-300 rounded-xl text-slate-400 hover:text-indigo-600 hover:border-indigo-600 disabled:opacity-20 shadow-sm transition-all active:scale-95 flex items-center justify-center"
    >
      {icon}
    </button>
  );
}

function StatsCard({ icon, label, value, unit, subValue, colorClass, bgClass, accentBg, desc }: any) {
  return (
    <div className={`${bgClass} p-6 md:p-8 rounded-[28px] md:rounded-[35px] border-2 shadow-xl shadow-slate-200/20 flex flex-col gap-4 md:gap-6 relative overflow-hidden transition-transform hover:scale-[1.02] duration-300`}>
      <div className="flex items-center gap-3">
        <div className={`${accentBg} w-10 h-10 rounded-2xl flex items-center justify-center text-white shadow-lg shadow-current/20`}>
          {icon}
        </div>
        <h4 className="font-black text-slate-800 tracking-tight text-sm md:text-lg">{label}</h4>
      </div>
      <div>
        <div className="flex items-baseline gap-1.5">
          <span className={`text-4xl md:text-5xl font-black ${colorClass} tracking-tighter`}>{value}</span>
          <span className="text-xs md:text-sm font-black text-slate-500 uppercase tracking-widest">{unit}</span>
        </div>
        <div className="mt-2 md:mt-4 pt-4 border-t border-black/5 flex flex-col gap-0.5">
           <p className="text-xs font-black text-slate-700 tracking-tight">{subValue}</p>
           <p className="text-[10px] md:text-xs font-bold text-slate-500/80 uppercase tracking-[0.15em]">{desc}</p>
        </div>
      </div>
    </div>
  );
}
