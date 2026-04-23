import { useState, useEffect } from 'react';
import { Activity, Flame, Zap, Calendar, ChevronRight, Clock, CheckCircle2, History as HistoryIcon, ChevronLeft } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { pomodorosApi, type PomodoroRecord, type StreakStats } from '../api/pomodoros';

export default function StatsScreen() {
  const navigate = useNavigate();
  const [streak, setStreak] = useState<StreakStats | null>(null);
  const [history, setHistory] = useState<PomodoroRecord[]>([]);
  const [heatmapData, setHeatmapData] = useState<number[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  
  const [hoveredDay, setHoveredDay] = useState<{index: number, mins: number, x: number, y: number} | null>(null);
  
  const now = new Date();
  const [viewDate, setViewDate] = useState({ year: now.getFullYear(), month: now.getMonth() + 1 });

  useEffect(() => {
    fetchInitialData();
  }, []);

  useEffect(() => {
    fetchHeatmap();
  }, [viewDate]);

  const fetchInitialData = async () => {
    try {
      setIsLoading(true);
      const [streakRes, historyRes] = await Promise.all([
        pomodorosApi.getStreak(),
        pomodorosApi.getHistory({ page_size: 10 })
      ]);
      setStreak(streakRes);
      setHistory(historyRes.results);
    } catch (err) {
      console.error('Failed to fetch stats data', err);
    } finally {
      setIsLoading(false);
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

  const handleShowDetail = (id: number) => {
    navigate(`/stats/${id}`);
  };

  const calculateDuration = (start: string, end: string | null) => {
    if (!end) return 0;
    const diff = new Date(end).getTime() - new Date(start).getTime();
    return Math.round(diff / 1000 / 60);
  };

  const getHeatmapColor = (minutes: number) => {
    if (minutes === 0) return 'bg-slate-200/50';
    if (minutes < 25) return 'bg-indigo-200';
    if (minutes < 100) return 'bg-indigo-300';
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

  if (isLoading) {
    return <div className="flex items-center justify-center h-64 text-slate-400 font-bold animate-pulse text-lg tracking-widest uppercase">Syncing stats...</div>;
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8 pb-12 animate-in fade-in duration-700">
      <div className="flex items-center gap-4">
        <div className="bg-indigo-600 p-3 rounded-2xl text-white shadow-lg shadow-indigo-200">
          <Activity size={28} />
        </div>
        <div>
          <h2 className="text-3xl font-black text-slate-800 tracking-tight">數據統計</h2>
          <p className="text-slate-400 text-xs font-bold uppercase tracking-widest">Focus Analysis & History</p>
        </div>
      </div>
      
      {/* 1. 生涯統計卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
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
          subValue="All-time high"
          colorClass="text-purple-600"
          bgClass="bg-purple-100/80 border-purple-200"
          accentBg="bg-purple-600"
          desc="Personal best"
        />
      </div>

      {/* 2. 月度熱力圖 */}
      <div className="bg-white p-10 rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/50 relative">
        <div className="flex justify-between items-center mb-10">
          <div>
            <h3 className="text-xl font-black text-slate-800 flex items-center gap-2">
              <Calendar size={24} className="text-indigo-600"/> {viewDate.year}年 {viewDate.month}月
            </h3>
            <p className="text-slate-400 text-xs font-bold uppercase mt-1">Activity Heatmap</p>
          </div>
          <div className="flex gap-2 bg-slate-100 p-1.5 rounded-2xl">
            <button onClick={() => changeMonth(-1)} className="p-2 hover:bg-white hover:text-indigo-600 rounded-xl transition-all text-slate-500 shadow-sm hover:shadow-md"><ChevronLeft size={20}/></button>
            <button onClick={() => setViewDate({ year: now.getFullYear(), month: now.getMonth() + 1 })} className="px-4 text-xs font-black text-slate-600 hover:text-indigo-600 transition-colors uppercase tracking-widest">Today</button>
            <button onClick={() => changeMonth(1)} className="p-2 hover:bg-white hover:text-indigo-600 rounded-xl transition-all text-slate-500 shadow-sm hover:shadow-md"><ChevronRight size={20}/></button>
          </div>
        </div>
        
        <div className="flex flex-wrap gap-3 justify-center md:justify-start">
          {heatmapData.map((mins, i) => (
            <div 
              key={i} 
              onMouseEnter={(e) => {
                const rect = e.currentTarget.getBoundingClientRect();
                setHoveredDay({ index: i, mins, x: rect.left + rect.width / 2, y: rect.top - 15 });
              }}
              onMouseLeave={() => setHoveredDay(null)}
              className={`w-10 h-10 md:w-12 md:h-12 rounded-2xl ${getHeatmapColor(mins)} transition-all duration-300 transform hover:scale-110 hover:shadow-lg cursor-pointer`}
            ></div>
          ))}
        </div>

        {/* Custom Tooltip */}
        {hoveredDay && (
          <div 
            className="fixed z-[200] pointer-events-none transform -translate-x-1/2 -translate-y-full bg-slate-900/90 backdrop-blur-md text-white px-4 py-2.5 rounded-2xl shadow-2xl border border-white/10 animate-in fade-in zoom-in-95 duration-200"
            style={{ left: hoveredDay.x, top: hoveredDay.y }}
          >
            <p className="text-[10px] font-black text-indigo-400 uppercase tracking-widest mb-0.5">{viewDate.month}月 {hoveredDay.index + 1}日</p>
            <p className="font-bold text-sm">{Math.round(hoveredDay.mins)} <span className="text-xs font-medium text-slate-300">分鐘專注</span></p>
            <div className="absolute bottom-0 left-1/2 -translate-x-1/2 translate-y-full border-[6px] border-transparent border-t-slate-900/90"></div>
          </div>
        )}

        <div className="flex justify-end items-center gap-4 text-[10px] font-black text-slate-400 mt-12 uppercase tracking-widest">
          <span>Less</span>
          {[0, 25, 100, 200, 300].map(m => (
            <div key={m} className={`w-4 h-4 rounded-lg shadow-inner ${getHeatmapColor(m)}`}></div>
          ))}
          <span>More</span>
        </div>
      </div>

      {/* 3. 歷史紀錄清單 */}
      <div className="bg-white rounded-[40px] border border-slate-100 shadow-xl shadow-slate-200/50 overflow-hidden">
        <div className="p-10 border-b border-slate-50 flex justify-between items-center bg-slate-50/30">
          <div>
            <h3 className="text-xl font-black text-slate-800 flex items-center gap-2">
              <HistoryIcon size={24} className="text-slate-500" /> 最近專注紀錄
            </h3>
            <p className="text-slate-400 text-xs font-bold uppercase mt-1">Focus Session History</p>
          </div>
          <span className="text-[10px] font-black bg-white px-4 py-1.5 rounded-full border border-slate-100 text-slate-500 tracking-widest shadow-sm">RECENT 10</span>
        </div>
        <div className="divide-y divide-slate-50">
          {history.length === 0 ? (
            <div className="p-20 text-center text-slate-300 font-black uppercase tracking-[0.2em]">No records found</div>
          ) : (
            history.map((record) => {
              const duration = record.duration || calculateDuration(record.start_time, record.end_time);
              return (
                <div 
                  key={record.id} 
                  onClick={() => handleShowDetail(record.id)} 
                  className="p-6 px-10 hover:bg-indigo-50/30 flex items-center justify-between transition-all group cursor-pointer"
                >
                  <div className="flex items-center gap-8">
                    <div className={`w-14 h-14 rounded-2xl flex items-center justify-center shrink-0 shadow-sm transition-transform group-hover:scale-110 ${record.is_completed ? 'bg-emerald-100 text-emerald-600' : 'bg-slate-100 text-slate-400'}`}>
                      {record.is_completed ? <CheckCircle2 size={28} /> : <Activity size={28} />}
                    </div>
                    <div className="flex flex-col">
                      <span className="text-lg font-black text-slate-800 group-hover:text-indigo-600 transition-colors">
                        專注時段 #{record.id}
                      </span>
                      <div className="flex items-center gap-4 mt-1.5">
                        <span className="text-xs font-bold text-slate-400 font-mono tracking-tighter uppercase">{new Date(record.start_time).toLocaleString()}</span>
                        <span className="w-1 h-1 bg-slate-300 rounded-full"></span>
                        <span className="text-xs font-black text-indigo-500">{duration} MINS</span>
                        <div className="flex gap-1.5">
                          {(record.tags as any[]).map((tag: any) => (
                            <span key={tag.id || tag} className="bg-white border border-slate-200 text-slate-500 text-[9px] px-2.5 py-0.5 rounded-full font-black uppercase tracking-tighter">
                              {tag.name || tag}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="bg-slate-50 p-2 rounded-full text-slate-300 group-hover:bg-indigo-600 group-hover:text-white transition-all">
                     <ChevronRight size={20} />
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}

function StatsCard({ icon, label, value, unit, subValue, colorClass, bgClass, accentBg, desc }: any) {
  return (
    <div className={`${bgClass} p-8 rounded-[35px] border-2 shadow-xl shadow-slate-200/20 flex flex-col gap-6 relative overflow-hidden transition-transform hover:scale-[1.02] duration-300`}>
      <div className="flex items-center gap-3">
        <div className={`${accentBg} w-10 h-10 rounded-2xl flex items-center justify-center text-white shadow-lg shadow-current/20`}>
          {icon}
        </div>
        <h4 className="font-black text-slate-800 tracking-tight text-lg">{label}</h4>
      </div>
      <div>
        <div className="flex items-baseline gap-1.5">
          <span className={`text-5xl font-black ${colorClass} tracking-tighter`}>{value}</span>
          <span className="text-sm font-black text-slate-500 uppercase tracking-widest">{unit}</span>
        </div>
        <div className="mt-4 pt-4 border-t border-black/5 flex flex-col gap-0.5">
           <p className="text-xs font-black text-slate-700 tracking-tight">{subValue}</p>
           <p className="text-[10px] font-bold text-slate-500/80 uppercase tracking-[0.15em]">{desc}</p>
        </div>
      </div>
    </div>
  );
}
