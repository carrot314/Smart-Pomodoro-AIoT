import { useState } from 'react';
import { Activity, Flame, Zap, Calendar, ChevronRight, X } from 'lucide-react';
import { MOCK_STATS, MOCK_RECORDS } from '../mockData';

export default function StatsScreen() {
  const [selectedRecord, setSelectedRecord] = useState<any>(null);

  const generateHeatmap = () => {
    const days = [];
    for (let i = 0; i < 35; i++) {
      const val = Math.floor(Math.random() * 4);
      days.push(val);
    }
    return days;
  };

  const getHeatmapColor = (val: number) => {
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
          <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2"><Calendar size={20} className="text-slate-400"/> 近期活躍度 (模擬)</h3>
          <select className="bg-slate-50 border border-slate-200 text-sm rounded-lg px-3 py-1.5 outline-none font-medium text-slate-700">
            <option>2026年 4月</option>
            <option>2026年 3月</option>
          </select>
        </div>
        <div className="flex flex-wrap gap-2 justify-center pb-4">
          {generateHeatmap().map((val, i) => (
            <div key={i} className={`w-6 h-6 md:w-8 md:h-8 rounded-md ${getHeatmapColor(val)} cursor-pointer hover:ring-2 hover:ring-slate-300 transition`} title={`4月${i+1}日`}></div>
          ))}
        </div>
        <div className="flex justify-end items-center gap-2 text-xs text-slate-500 mt-2 font-medium">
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
        <div className="p-6 border-b border-slate-100 flex justify-between items-center">
          <h3 className="text-lg font-bold text-slate-800">最近紀錄</h3>
          <button className="text-sm text-indigo-600 font-medium hover:text-indigo-700">查看全部</button>
        </div>
        <div className="divide-y divide-slate-100">
          {MOCK_RECORDS.map((record, i) => (
            <div key={i} onClick={() => setSelectedRecord(record)} className="p-4 px-6 hover:bg-slate-50 flex items-center justify-between transition cursor-pointer">
              <div className="flex flex-col">
                <span className="font-bold text-slate-800">{record.title}</span>
                <span className="text-sm text-slate-500 mt-1 flex items-center gap-2">
                  <span>{record.date}</span>
                  <span className="w-1 h-1 bg-slate-300 rounded-full hidden md:block"></span>
                  <span className="gap-1 hidden md:flex">
                    {record.tags.map(tag => (
                      <span key={tag} className="bg-slate-100 text-slate-600 text-xs px-2 py-0.5 rounded-md font-medium">{tag}</span>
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

function RecordDetailModal({ record, onClose }: { record: any, onClose: () => void }) {
  return (
    <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 flex items-center justify-center p-4 animate-in fade-in">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden flex flex-col">
        <div className="flex justify-between items-center p-4 border-b border-slate-100">
          <h3 className="font-bold text-lg text-slate-800">專注紀錄詳情</h3>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600 rounded-full p-1 hover:bg-slate-100"><X size={20}/></button>
        </div>
        <div className="p-6">
          <div className="mb-6">
            <h4 className="text-2xl font-bold text-slate-800 mb-1">{record.title}</h4>
            <p className="text-slate-500 font-medium">{record.date}</p>
          </div>
          
          <div className="space-y-4">
            <div className="flex justify-between items-center bg-slate-50 p-3 rounded-xl border border-slate-200 shadow-sm">
              <span className="text-slate-600 font-bold">總專注時長</span>
              <span className="text-indigo-600 font-black text-xl">{record.duration} <span className="text-sm font-medium">分鐘</span></span>
            </div>
            
            <div>
              <p className="text-sm font-bold text-slate-700 mb-2">標籤</p>
              <div className="flex gap-2 flex-wrap">
                {record.tags.map((tag: string) => (
                  <span key={tag} className="bg-indigo-50 border border-indigo-100 text-indigo-600 text-sm px-3 py-1 rounded-md font-medium">{tag}</span>
                ))}
              </div>
            </div>

            <div>
              <p className="text-sm font-bold text-slate-700 mb-2">備註</p>
              <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 text-slate-600 text-sm min-h-[80px] shadow-inner">
                {record.note || '無備註內容'}
              </div>
            </div>
          </div>
        </div>
        <div className="p-4 border-t border-slate-100 flex justify-end gap-2 bg-slate-50/50">
          <button onClick={onClose} className="px-4 py-2 bg-white border border-slate-200 text-slate-700 rounded-lg font-medium hover:bg-slate-50 transition">關閉</button>
          <button className="px-4 py-2 bg-indigo-500 text-white rounded-lg font-medium hover:bg-indigo-600 shadow-sm transition">編輯筆記</button>
        </div>
      </div>
    </div>
  );
}
