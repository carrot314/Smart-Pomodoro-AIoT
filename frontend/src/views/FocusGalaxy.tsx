import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import * as d3 from 'd3';
import { 
  RotateCcw, TrendingUp, Tag as TagIcon, 
  MousePointer2, ArrowLeft, Activity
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
function SuccessRateRing({ rate }: { rate: number }) {
  const radius = 40;
  const center = 50;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (rate * circumference);

  return (
    <div className="relative text-white w-full h-full max-w-[80%] max-h-[80%] aspect-square flex items-center justify-center">
      <svg viewBox="0 0 100 100" className="absolute inset-0 w-full h-full transform -rotate-90 drop-shadow-md">
        {/* 背景環 */}
        <circle
          cx={center}
          cy={center}
          r={radius}
          fill="transparent"
          stroke="rgba(0,0,0,0.15)"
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
      <div className="relative z-10 flex flex-col items-center justify-center">
        <span className="text-3xl md:text-5xl font-black drop-shadow-lg leading-none mb-1">{Math.round(rate * 100)}%</span>
        <span className="text-xs font-bold opacity-90 uppercase tracking-widest drop-shadow-md">完成率</span>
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
        // 僅保留關聯度 >= 5 的強連線
        if (target.count >= 5 && source.id < target.tag_id) {
          links.push({
            source: source.id,
            target: target.tag_id,
            value: target.count
          });
        }
      });
    });

    const isMobile = width < 768;
    const nodeBaseR = isMobile ? 12 : 18;
    const nodeGrowth = isMobile ? 6 : 10;
    const getRadius = (count: number) => Math.sqrt(count) * nodeGrowth + nodeBaseR;

    const simulation = d3.forceSimulation(nodes as any)
      .force("link", d3.forceLink(links).id((d: any) => d.id).distance(isMobile ? 80 : 150))
      .force("charge", d3.forceManyBody().strength(isMobile ? -200 : -600))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius((d: any) => getRadius(d.occurrence_count) + (isMobile ? 5 : 10)))
      // 加入向心力，確保沒有連線的孤立「星團」也會被拉向中心，避免漂走
      .force("x", d3.forceX(width / 2).strength(isMobile ? 0.08 : 0.05))
      .force("y", d3.forceY(height / 2).strength(isMobile ? 0.08 : 0.05));

    // 加入金色光暈濾鏡定義
    const defs = svg.append("defs");
    const filter = defs.append("filter")
      .attr("id", "gold-glow")
      .attr("x", "-50%")
      .attr("y", "-50%")
      .attr("width", "200%")
      .attr("height", "200%");
    
    filter.append("feGaussianBlur")
      .attr("stdDeviation", "2.5")
      .attr("result", "coloredBlur");
    
    const feMerge = filter.append("feMerge");
    feMerge.append("feMergeNode").attr("in", "coloredBlur");
    feMerge.append("feMergeNode").attr("in", "SourceGraphic");

    const link = container.append("g")
      .selectAll("line")
      .data(links)
      .join("line")
      .attr("stroke", (d: any) => {
        // 嚴格五擋位多彩邏輯
        if (d.value >= 20) return "#f59e0b"; // 擋位 1: 琥珀金 (金色光暈)
        if (d.value >= 16) return "#10b981"; // 擋位 2: 翡翠綠
        if (d.value >= 12) return "#8b5cf6"; // 擋位 3: 紫羅蘭
        if (d.value >= 8)  return "#3b82f6"; // 擋位 4: 寶石藍
        return "#94a3b8"; // 擋位 5: 板岩灰
      })
      .attr("filter", (d: any) => d.value >= 20 ? "url(#gold-glow)" : null)
      .attr("stroke-opacity", (d: any) => d.value >= 20 ? 0.9 : 0.6)
      .attr("stroke-width", (d: any) => {
        // 線寬從 1px 到 4px 精確映射
        const width = ((d.value - 5) / (20 - 5)) * (4 - 1) + 1;
        return Math.min(Math.max(width, 1), 4);
      });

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
      .attr("r", d => getRadius(d.occurrence_count))
      .attr("fill", d => getTagHexColor(d.completed_count / d.occurrence_count))
      .attr("stroke", "rgba(0,0,0,0.1)")
      .attr("stroke-width", 2)
      .attr("class", "transition-all duration-500 hover:stroke-slate-800 hover:stroke-4 shadow-sm");

    node.append("text")
      .text(d => d.name)
      .attr("text-anchor", "middle")
      .attr("dy", ".35em")
      .attr("fill", "#1e293b")
      .attr("class", "font-black pointer-events-none")
      .style("font-size", d => {
        const radius = getRadius(d.occurrence_count);
        const dynamicSize = Math.min(radius * 0.45, 18 / (d.name.length * 0.1));
        return Math.max(12, dynamicSize) + "px"; // 保底 12px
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
      <div className="flex flex-col items-center justify-center h-full text-slate-800 font-black bg-slate-50 gap-6 rounded-[40px] border border-slate-100 shadow-sm">
        <div className="w-16 h-16 border-4 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
        <div className="animate-pulse tracking-[0.4em] uppercase text-sm text-slate-500">星系生成中...</div>
      </div>
    );
  }

  const successRate = selectedTag ? selectedTag.completed_count / selectedTag.occurrence_count : 0;
  const tagColor = selectedTag ? getTagHexColor(successRate) : '#6366f1';

  return (
    <div className="h-[calc(100vh-6rem)] w-full relative bg-slate-50 rounded-[45px] overflow-hidden shadow-inner border border-slate-200 font-sans group">
      {/* 畫布 */}
      <svg 
        ref={svgRef} 
        className={`w-full h-full cursor-move transition-all duration-1000 ${selectedTag ? 'blur-xl opacity-40 scale-110' : 'blur-0'}`}
        onContextMenu={(e) => e.preventDefault()}
      >
        <g ref={gRef}></g>
      </svg>

      {/* 導航 HUD / 返回按鈕 */}
      <div className="absolute top-6 left-6 md:top-10 md:left-10 transition-all duration-700 z-30">
        {selectedTag ? (
          <button 
            onClick={handleResetZoom}
            className="p-3 md:p-4 bg-white hover:bg-slate-50 text-slate-700 rounded-2xl border border-slate-200 transition-all active:scale-95 flex items-center gap-2 font-black text-xs tracking-widest shadow-xl group pointer-events-auto animate-in slide-in-from-left-4 duration-500"
          >
            <ArrowLeft size={18} className="group-hover:-translate-x-1 transition-transform"/> 返回星系
          </button>
        ) : (
          <div className="pointer-events-none">
            <h2 className="text-2xl md:text-3xl font-black text-slate-800 flex items-center gap-3 md:gap-4 tracking-tighter">
              <div className="bg-indigo-600 p-2 md:p-2.5 rounded-2xl shadow-lg shadow-indigo-500/40 text-white"><TrendingUp size={24} className="md:w-7 md:h-7" /></div>
              專注星系
            </h2>
            <p className="text-slate-500 text-xs font-black uppercase tracking-[0.5em] mt-2 md:mt-3 ml-1">空間標籤探索器</p>
          </div>
        )}
      </div>

      <div className={`absolute bottom-6 right-6 md:bottom-10 md:right-10 transition-all duration-700 z-30 ${selectedTag ? 'opacity-0 translate-y-10' : 'opacity-100'}`}>
        <button 
          onClick={handleResetZoom} 
          className="p-4 md:p-5 bg-white text-slate-600 rounded-3xl hover:bg-slate-50 hover:text-indigo-600 border border-slate-200 shadow-xl transition-all active:scale-90"
        >
          <RotateCcw size={24} />
        </button>
      </div>

      {/* 星球詳情 HUD (取代 Portal) */}
      <div 
        className={`absolute inset-0 z-20 flex items-center justify-center pointer-events-none transition-all duration-700 ${selectedTag ? 'opacity-100 scale-100' : 'opacity-0 scale-95'}`}
      >
        {selectedTag && (
          <div className="w-full max-w-4xl p-4 md:p-8 pointer-events-auto flex flex-col md:flex-row gap-0 md:gap-8 items-center justify-center h-full overflow-y-auto md:overflow-visible pb-24 md:pb-8">
            
            {/* 左側：星球視覺與核心指標 */}
            <div className="flex-shrink-0 relative z-10 translate-y-12 md:translate-y-0">
              <div 
                className="w-56 h-56 md:w-80 md:h-80 rounded-full shadow-[0_20px_60px_-15px_rgba(0,0,0,0.3)] flex items-center justify-center relative overflow-hidden transition-colors duration-1000 border-4 border-white"
                style={{ backgroundColor: tagColor }}
              >
                {/* 內部光暈 */}
                <div className="absolute inset-0 bg-[radial-gradient(circle_at_30%_30%,rgba(255,255,255,0.6)_10%,transparent_70%)] opacity-50"></div>
                <div className="absolute inset-0 bg-[conic-gradient(from_0deg,transparent,rgba(255,255,255,0.3),transparent)] animate-[spin_10s_linear_infinite]"></div>
                
                <SuccessRateRing rate={successRate} />
              </div>
            </div>

            {/* 右側：數據面板 (Ink 風格) */}
            <div className="flex-1 bg-white/90 backdrop-blur-2xl border border-slate-200 rounded-[32px] md:rounded-[40px] p-6 md:p-10 text-slate-800 shadow-2xl shadow-slate-200/50 relative z-20 -mt-24 md:mt-0 w-full">
              <div className="flex items-start justify-between mb-6 md:mb-8 pt-8 md:pt-0">
                <div>
                  <h3 className="text-4xl md:text-5xl font-black tracking-tighter">{selectedTag.name}</h3>
                </div>
                <div className="bg-slate-50 px-4 py-2 rounded-xl border border-slate-100 flex flex-col items-end shadow-sm">
                   <span className="text-xs font-black text-slate-400 uppercase">識別碼</span>
                   <span className="text-xs font-mono font-bold text-slate-600">#{selectedTag.id.toString().padStart(4, '0')}</span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-6 mb-10">
                <div className="bg-slate-50 p-6 rounded-3xl border border-slate-100 shadow-sm">
                  <div className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2 flex items-center gap-2">
                    <Activity size={12}/> 累計專注次數
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-4xl font-black">{selectedTag.occurrence_count}</span>
                    <span className="text-xs font-bold text-slate-400">次</span>
                  </div>
                </div>
                <div className="bg-slate-50 p-6 rounded-3xl border border-slate-100 shadow-sm">
                  <div className="text-xs font-black text-slate-400 uppercase tracking-widest mb-2 flex items-center gap-2">
                    <TrendingUp size={12}/> 成功達成目標
                  </div>
                  <div className="flex items-baseline gap-2">
                    <span className="text-4xl font-black">{selectedTag.completed_count}</span>
                    <span className="text-xs font-bold text-slate-400">次</span>
                  </div>
                </div>
              </div>

              {/* 共現關聯 */}
              <div>
                <p className="text-xs font-black text-slate-400 uppercase tracking-[0.2em] mb-4">標籤共現關聯 (同步能量)</p>
                <div className="flex flex-wrap gap-2">
                  {selectedTag.top_cooccurrences.length > 0 ? (
                    selectedTag.top_cooccurrences.slice(0, 5).map(co => (
                      <div key={co.tag_id} className="bg-slate-50 hover:bg-slate-100 px-4 py-2 rounded-xl border border-slate-100 flex items-center gap-3 transition-colors group/item cursor-default shadow-sm">
                         <span className="font-bold text-sm text-slate-600 group-hover/item:text-slate-800">{co.tag_name}</span>
                         <span className="text-xs font-black bg-indigo-100 text-indigo-600 px-2 py-0.5 rounded-lg border border-indigo-200">{co.count}</span>
                      </div>
                    ))
                  ) : (
                    <span className="text-xs text-slate-400 italic">尚無關聯數據</span>
                  )}
                </div>
              </div>
            </div>

          </div>
        )}
      </div>

      {/* 底部指導文字 */}
      <div className={`absolute bottom-10 left-10 text-slate-400 text-xs font-black uppercase tracking-[0.4em] flex items-center gap-3 transition-opacity duration-700 ${selectedTag ? 'opacity-0' : 'opacity-100'}`}>
         <MousePointer2 size={12}/> 導航標籤星系 • 點擊星球以進入內部
      </div>
    </div>
  );
}
