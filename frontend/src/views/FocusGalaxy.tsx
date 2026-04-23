import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import * as d3 from 'd3';
import { 
  RotateCcw, TrendingUp, X, Tag as TagIcon, 
  ChevronRight, MousePointer2, ArrowLeft, Activity
} from 'lucide-react';

/**
 * @spec TagStats
 * 標籤統計數據合約
 */
interface TagCooccurrence {
  tag_id: number;
  tag_name: string;
  count: number;
}

interface TagStats {
  id: number;
  name: string;
  occurrence_count: number;
  completed_count: number;
  top_cooccurrences: TagCooccurrence[];
}

/**
 * 環形成功率圖表組件
 */
function SuccessRateRing({ rate, size = 120 }: { rate: number; size?: number }) {
  const radius = size * 0.4;
  const center = size / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (rate * circumference);

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="transform -rotate-90">
        {/* 背景環 */}
        <circle
          cx={center}
          cy={center}
          r={radius}
          fill="transparent"
          stroke="rgba(255,255,255,0.1)"
          strokeWidth="8"
        />
        {/* 進度環 */}
        <circle
          cx={center}
          cy={center}
          r={radius}
          fill="transparent"
          stroke="currentColor"
          strokeWidth="8"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="transition-all duration-1000 ease-out"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-2xl font-black">{Math.round(rate * 100)}%</span>
        <span className="text-[10px] font-bold opacity-60 uppercase tracking-tighter">完成率</span>
      </div>
    </div>
  );
}

export default function FocusGalaxy() {
  const navigate = useNavigate();
  const [data, setData] = useState<TagStats[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [selectedTag, setSelectedTag] = useState<TagStats | null>(null);
  
  const svgRef = useRef<SVGSVGElement>(null);
  const gRef = useRef<SVGGElement>(null);
  const zoomRef = useRef<any>(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setIsLoading(true);
      const res = await (await import('../api/axios')).default.get('/pomodoros/tags/stats/');
      setData(res.data);
    } catch (err) {
      console.error('無法獲取標籤統計數據', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (!data.length || !svgRef.current) return;

    const width = svgRef.current.clientWidth;
    const height = svgRef.current.clientHeight;

    d3.select(gRef.current).selectAll("*").remove();

    const svg = d3.select(svgRef.current as any);
    const container = d3.select(gRef.current);

    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 8])
      .on("zoom", (event) => {
        container.attr("transform", event.transform);
      });
    
    zoomRef.current = zoom;
    svg.call(zoom);

    const nodes = data.map(d => ({ ...d }));
    const links: any[] = [];
    
    data.forEach(source => {
      source.top_cooccurrences.forEach(target => {
        if (target.count > 0 && source.id < target.tag_id) {
          links.push({
            source: source.id,
            target: target.tag_id,
            value: target.count
          });
        }
      });
    });

    const simulation = d3.forceSimulation(nodes as any)
      .force("link", d3.forceLink(links).id((d: any) => d.id).distance(280))
      .force("charge", d3.forceManyBody().strength(-1500))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius((d: any) => Math.sqrt(d.occurrence_count) * 15 + 40));

    const link = container.append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", (d: any) => {
        // 四擋位顏色邏輯
        if (d.value > 10) return "#818cf8"; // Indigo 400
        if (d.value > 5) return "#6366f1";  // Indigo 500
        if (d.value > 2) return "#4f46e5";  // Indigo 600
        return "#3730a3"; // Indigo 800
      })
      .attr("stroke-opacity", (d: any) => d.value > 1 ? 0.4 : 0.1)
      .attr("stroke-width", d => Math.sqrt(d.value) * 2);

    const node = container.append("g")
      .selectAll("g")
      .data(nodes)
      .join("g")
      .attr("class", "node-group")
      .style("cursor", "pointer")
      .call(d3.drag<any, any>()
        .on("start", (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart();
          d.fx = d.x; d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x; d.fy = event.y;
        })
        .on("end", (event, d) => {
          if (!event.active) simulation.alphaTarget(0);
          d.fx = null; d.fy = null;
        }) as any);

    node.append("circle")
      .attr("r", d => Math.sqrt(d.occurrence_count) * 15 + 10)
      .attr("fill", d => getTagHexColor(d.completed_count / d.occurrence_count))
      .attr("stroke", "rgba(255,255,255,0.15)")
      .attr("stroke-width", 2)
      .attr("class", "transition-all duration-500 hover:stroke-white hover:stroke-4");

    node.append("text")
      .text(d => d.name)
      .attr("text-anchor", "middle")
      .attr("dy", ".35em")
      .attr("fill", "#fff")
      .attr("class", "font-black pointer-events-none")
      .style("font-size", d => {
        const radius = Math.sqrt(d.occurrence_count) * 15 + 10;
        return Math.min(radius * 0.45, 18 / (d.name.length * 0.1)) + "px";
      });

    node.on("click", (event, d: any) => {
      event.stopPropagation();
      handleFocusNode(d);
    });

    simulation.on("tick", () => {
      link.attr("x1", (d: any) => d.source.x).attr("y1", (d: any) => d.source.y)
          .attr("x2", (d: any) => d.target.x).attr("y2", (d: any) => d.target.y);
      node.attr("transform", (d: any) => `translate(${d.x},${d.y})`);
    });

    return () => { simulation.stop(); };
  }, [data]);

  const getTagHexColor = (rate: number) => {
    if (rate >= 0.8) return "#10b981"; // Emerald
    if (rate >= 0.5) return "#6366f1"; // Indigo
    return "#f59e0b"; // Amber
  };

  const handleFocusNode = (tag: any) => {
    if (svgRef.current && zoomRef.current) {
      const width = svgRef.current.clientWidth;
      const height = svgRef.current.clientHeight;
      const transform = d3.zoomIdentity.translate(width / 2, height / 2).scale(3).translate(-tag.x, -tag.y);

      d3.select(svgRef.current)
        .transition()
        .duration(1000)
        .ease(d3.easeExpInOut)
        .call(zoomRef.current.transform, transform);
    }
    setTimeout(() => setSelectedTag(tag), 300);
  };

  const handleResetZoom = () => {
    setSelectedTag(null);
    if (zoomRef.current && svgRef.current) {
      d3.select(svgRef.current)
        .transition()
        .duration(1000)
        .ease(d3.easeExpInOut)
        .call(zoomRef.current.transform, d3.zoomIdentity);
    }
  };

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-white font-black bg-slate-950 gap-6">
        <div className="w-16 h-16 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
        <div className="animate-pulse tracking-[0.4em] uppercase text-sm">星系生成中...</div>
      </div>
    );
  }

  const successRate = selectedTag ? selectedTag.completed_count / selectedTag.occurrence_count : 0;
  const tagColor = selectedTag ? getTagHexColor(successRate) : '#6366f1';

  return (
    <div className="h-[calc(100vh-6rem)] w-full relative bg-slate-950 rounded-[45px] overflow-hidden shadow-2xl border border-white/5 font-sans group">
      {/* 畫布 */}
      <svg 
        ref={svgRef} 
        className={`w-full h-full cursor-move transition-all duration-1000 ${selectedTag ? 'blur-3xl opacity-30 scale-110' : 'blur-0'}`}
        onContextMenu={(e) => e.preventDefault()}
      >
        <g ref={gRef}></g>
      </svg>

      {/* 導航 HUD / 返回按鈕 */}
      <div className="absolute top-10 left-10 transition-all duration-700 z-[60]">
        {selectedTag ? (
          <button 
            onClick={handleResetZoom}
            className="p-4 bg-white/10 hover:bg-white/20 backdrop-blur-md text-white rounded-2xl border border-white/10 transition-all active:scale-95 flex items-center gap-2 font-black text-xs tracking-widest shadow-2xl group pointer-events-auto animate-in slide-in-from-left-4 duration-500"
          >
            <ArrowLeft size={18} className="group-hover:-translate-x-1 transition-transform"/> 返回星系
          </button>
        ) : (
          <div className="pointer-events-none">
            <h2 className="text-3xl font-black text-white flex items-center gap-4 tracking-tighter">
              <div className="bg-indigo-600 p-2.5 rounded-2xl shadow-2xl shadow-indigo-500/40"><TrendingUp size={28} /></div>
              專注星系
            </h2>
            <p className="text-slate-500 text-[11px] font-black uppercase tracking-[0.5em] mt-3 ml-1">空間標籤探索器</p>
          </div>
        )}
      </div>

      <div className={`absolute bottom-10 right-10 transition-all duration-700 ${selectedTag ? 'opacity-0 translate-y-10' : 'opacity-100'}`}>
        <button 
          onClick={handleResetZoom} 
          className="p-5 bg-white/5 backdrop-blur-xl text-white rounded-3xl hover:bg-white/10 border border-white/10 shadow-2xl transition-all active:scale-90"
        >
          <RotateCcw size={24} />
        </button>
      </div>

      {/* 星球詳情 HUD (取代 Portal) */}
      <div 
        className={`absolute inset-0 z-50 flex items-center justify-center pointer-events-none transition-all duration-700 ${selectedTag ? 'opacity-100 scale-100' : 'opacity-0 scale-95'}`}
      >
        {selectedTag && (
          <div className="w-full max-w-4xl p-8 pointer-events-auto flex flex-col md:flex-row gap-8 items-center">
            
            {/* 左側：星球視覺與核心指標 */}
            <div className="flex-shrink-0 relative">
              <div 
                className="w-64 h-64 md:w-80 md:h-80 rounded-full shadow-[0_0_100px_-20px_rgba(0,0,0,0.5)] flex items-center justify-center relative overflow-hidden transition-colors duration-1000"
                style={{ backgroundColor: tagColor }}
              >
                {/* 內部光暈 */}
                <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_30%,#ffffff_30%,transparent_70%)] opacity-20"></div>
                <div className="absolute inset-0 bg-[conic-gradient(from_0deg,transparent,rgba(255,255,255,0.1),transparent)] animate-[spin_10s_linear_infinite]"></div>
                
                <SuccessRateRing rate={successRate} size={200} />
              </div>
            </div>

            {/* 右側：數據面板 (Ink 風格) */}
            <div className="flex-1 bg-white/5 backdrop-blur-2xl border border-white/10 rounded-[40px] p-10 text-white shadow-3xl">
              <div className="flex items-start justify-between mb-8">
                <div>
                  <div className="flex items-center gap-2 text-indigo-400 mb-2">
                    <TagIcon size={14}/>
                    <span className="text-[10px] font-black uppercase tracking-[0.3em]">活動標籤實體</span>
                  </div>
                  <h3 className="text-5xl font-black tracking-tighter">{selectedTag.name}</h3>
                </div>
                <div className="bg-white/10 px-4 py-2 rounded-xl border border-white/5 flex flex-col items-end">
                   <span className="text-[9px] font-black opacity-40 uppercase">識別碼</span>
                   <span className="text-xs font-mono font-bold">#{selectedTag.id.toString().padStart(4, '0')}</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-6 mb-10">
                <div className="bg-black/20 p-6 rounded-3xl border border-white/5">
                  <div className="text-[10px] font-black opacity-40 uppercase tracking-widest mb-2 flex items-center gap-2">
                    <Activity size={12}/> 累計專注次數
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-4xl font-black">{selectedTag.occurrence_count}</span>
                    <span className="text-xs font-bold opacity-40">次</span>
                  </div>
                </div>
                <div className="bg-black/20 p-6 rounded-3xl border border-white/5">
                  <div className="text-[10px] font-black opacity-40 uppercase tracking-widest mb-2 flex items-center gap-2">
                    <TrendingUp size={12}/> 成功達成目標
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-4xl font-black">{selectedTag.completed_count}</span>
                    <span className="text-xs font-bold opacity-40">次</span>
                  </div>
                </div>
              </div>

              {/* 共現關聯 */}
              <div>
                <p className="text-[10px] font-black opacity-40 uppercase tracking-[0.2em] mb-4">標籤共現關聯 (同步能量)</p>
                <div className="flex flex-wrap gap-2">
                  {selectedTag.top_cooccurrences.length > 0 ? (
                    selectedTag.top_cooccurrences.slice(0, 5).map(co => (
                      <div key={co.tag_id} className="bg-white/5 hover:bg-white/10 px-4 py-2 rounded-xl border border-white/5 flex items-center gap-3 transition-colors group/item cursor-default">
                         <span className="font-bold text-sm text-white/80 group-hover/item:text-white">{co.tag_name}</span>
                         <span className="text-[10px] font-black bg-indigo-500/20 text-indigo-300 px-2 py-0.5 rounded-lg border border-indigo-500/20">{co.count}</span>
                      </div>
                    ))
                  ) : (
                    <span className="text-xs opacity-30 italic">尚無關聯數據</span>
                  )}
                </div>
              </div>
            </div>

          </div>
        )}
      </div>

      {/* 底部指導文字 */}
      <div className={`absolute bottom-10 left-10 text-white/20 text-[10px] font-black uppercase tracking-[0.4em] flex items-center gap-3 transition-opacity duration-700 ${selectedTag ? 'opacity-0' : 'opacity-100'}`}>
         <MousePointer2 size={12}/> 導航標籤星系 • 點擊星球以進入內部
      </div>
    </div>
  );
}
