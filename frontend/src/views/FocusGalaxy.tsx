import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import * as d3 from 'd3';
import { 
  RotateCcw, TrendingUp, Zap, X, Tag as TagIcon, 
  Target, History, ChevronRight, MousePointer2, ArrowLeft
} from 'lucide-react';
import { createPortal } from 'react-dom';

interface TagStats {
  id: number;
  name: string;
  occurrence_count: number;
  completed_count: number;
  top_cooccurrences: { tag_id: number; tag_name: string; count: number }[];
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
      console.error('Failed to fetch tag stats', err);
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
      .attr("stroke", "#4f46e5")
      .attr("stroke-opacity", 0.15)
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
    setTimeout(() => setSelectedTag(tag), 200);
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
    return <div className="flex items-center justify-center h-full text-slate-500 font-black animate-pulse tracking-[0.4em] uppercase bg-slate-950">Generating Galaxy...</div>;
  }

  return (
    <div className="h-[calc(100vh-6rem)] w-full relative bg-slate-950 rounded-[45px] overflow-hidden shadow-2xl border border-white/5 font-sans">
      <svg 
        ref={svgRef} 
        className={`w-full h-full cursor-move transition-all duration-1000 ${selectedTag ? 'blur-2xl opacity-20 scale-125' : 'blur-0'}`}
        onContextMenu={(e) => e.preventDefault()}
      >
        <g ref={gRef}></g>
      </svg>

      {/* 頂部與重置按鈕 (選中時消失) */}
      <div className={`absolute top-10 left-10 transition-all duration-700 ${selectedTag ? 'opacity-0 -translate-y-10' : 'opacity-100'}`}>
        <h2 className="text-3xl font-black text-white flex items-center gap-4 tracking-tighter">
          <div className="bg-indigo-600 p-2.5 rounded-2xl shadow-2xl shadow-indigo-500/40"><TrendingUp size={28} /></div>
          Focus Galaxy
        </h2>
        <p className="text-slate-500 text-[11px] font-black uppercase tracking-[0.5em] mt-3 ml-1">Spatial Tag Explorer</p>
      </div>

      <div className={`absolute bottom-10 right-10 transition-all duration-700 ${selectedTag ? 'opacity-0 translate-y-10' : 'opacity-100'}`}>
        <button onClick={handleResetZoom} className="p-5 bg-white/5 backdrop-blur-xl text-white rounded-3xl hover:bg-white/10 border border-white/10 shadow-2xl"><RotateCcw size={24} /></button>
      </div>

      {/* 「星球內部」儀表板 (Planet Core UI) */}
      {selectedTag && createPortal(
        <div className="fixed inset-0 z-[500] flex items-center justify-center p-4 pointer-events-none">
          {/* 背景點擊退出 */}
          <div className="absolute inset-0 pointer-events-auto bg-black/40 backdrop-blur-sm" onClick={handleResetZoom}></div>
          
          {/* 星球實體元件 - 自適應寬高 */}
          <div 
            className="relative w-full max-w-3xl max-h-[90vh] md:aspect-square pointer-events-auto animate-in zoom-in-75 fade-in duration-700 ease-out overflow-y-auto md:overflow-hidden rounded-[40px] md:rounded-full shadow-[0_50px_100px_-20px_rgba(0,0,0,0.5)] border border-white/20"
          >
            {/* 星球發光底色 (與標籤色一致) */}
            <div 
               className="relative min-h-full w-full transition-colors duration-1000"
               style={{ backgroundColor: getTagHexColor(selectedTag.completed_count / selectedTag.occurrence_count) }}
            >
               {/* 內部流動紋理效果 */}
               <div className="absolute inset-0 opacity-20 bg-[radial-gradient(circle_at_30%_30%,#ffffff_0%,transparent_70%)]"></div>
               
               <div className="relative h-full w-full flex flex-col items-center justify-center p-12 text-white text-center">
                  
                  {/* 頂部標籤名 */}
                  <div className="mb-8">
                     <div className="bg-white/20 backdrop-blur-md px-6 py-2 rounded-full inline-flex items-center gap-2 mb-4 border border-white/10">
                        <TagIcon size={16}/>
                        <span className="text-xs font-black uppercase tracking-widest">Active Entity</span>
                     </div>
                     <h3 className="text-6xl md:text-7xl font-black tracking-tighter drop-shadow-2xl">{selectedTag.name}</h3>
                  </div>

                  {/* 核心環形數據 */}
                  <div className="grid grid-cols-2 gap-12 w-full max-w-md">
                     <div className="flex flex-col items-center">
                        <div className="text-[10px] font-black text-white/60 uppercase tracking-[0.2em] mb-2">Total Impact</div>
                        <div className="flex items-baseline gap-1">
                           <span className="text-5xl font-black leading-none">{selectedTag.occurrence_count}</span>
                           <span className="text-xs font-bold opacity-70">times</span>
                        </div>
                     </div>
                     <div className="flex flex-col items-center">
                        <div className="text-[10px] font-black text-white/60 uppercase tracking-[0.2em] mb-2">Success Rate</div>
                        <div className="flex items-baseline gap-1">
                           <span className="text-5xl font-black leading-none">{Math.round((selectedTag.completed_count / selectedTag.occurrence_count) * 100)}%</span>
                        </div>
                        {/* 迷你進度條 */}
                        <div className="w-24 h-1.5 bg-black/20 rounded-full mt-4 overflow-hidden">
                           <div className="h-full bg-white rounded-full" style={{ width: `${(selectedTag.completed_count / selectedTag.occurrence_count) * 100}%` }}></div>
                        </div>
                     </div>
                  </div>

                  {/* 共現關聯 (漂浮在內部的感覺) */}
                  <div className="mt-12 w-full">
                     <p className="text-[10px] font-black text-white/50 uppercase tracking-[0.3em] mb-6">Cosmic Synchronicity</p>
                     <div className="flex flex-wrap justify-center gap-3">
                        {selectedTag.top_cooccurrences.slice(0, 5).map(co => (
                          <div key={co.tag_id} className="bg-white/10 backdrop-blur-md px-4 py-2 rounded-2xl border border-white/10 flex items-center gap-3 hover:bg-white/20 transition-all">
                             <span className="font-bold text-sm">{co.tag_name}</span>
                             <span className="text-[10px] font-black bg-black/20 px-2 py-0.5 rounded-lg">{co.count}</span>
                          </div>
                        ))}
                     </div>
                  </div>

                  {/* 跳轉按鈕 */}
                  <div className="mt-12 flex gap-4">
                     <button 
                        onClick={handleResetZoom}
                        className="p-4 bg-white text-slate-900 rounded-2xl font-black text-xs tracking-widest flex items-center gap-2 hover:bg-slate-100 transition-all active:scale-95 shadow-xl"
                     >
                        <ArrowLeft size={16}/> BACK
                     </button>
                     <button 
                        onClick={() => navigate('/stats')}
                        className="p-4 bg-black/30 backdrop-blur-md text-white border border-white/20 rounded-2xl font-black text-xs tracking-widest flex items-center gap-2 hover:bg-black/50 transition-all active:scale-95"
                     >
                        EXPLORE SESSIONS <ChevronRight size={16}/>
                     </button>
                  </div>

               </div>
            </div>

            {/* 右上角關閉按鈕 */}
            <button 
               onClick={handleResetZoom}
               className="absolute top-8 right-8 p-4 bg-white/10 text-white rounded-full hover:bg-white/20 transition-all border border-white/10 backdrop-blur-md"
            >
               <X size={24}/>
            </button>
          </div>
        </div>,
        document.body
      )}

      {/* 底部指導 */}
      <div className={`absolute bottom-10 left-10 text-white/20 text-[10px] font-black uppercase tracking-[0.4em] flex items-center gap-3 transition-opacity duration-700 ${selectedTag ? 'opacity-0' : 'opacity-100'}`}>
         <MousePointer2 size={12}/> Navigate the Tag Galaxy • Click Nodes to Descend
      </div>
    </div>
  );
}
