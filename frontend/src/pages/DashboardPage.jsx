import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { pomodoroApi } from "../services/pomodoroApi.js";

function getTarget() {
  const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
  return Number.isFinite(value) && value > 0 ? value : 8;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const [devices, setDevices] = useState([]);
  const [stats, setStats] = useState({ focusMinutes: 0, completed: 0 });
  const [historyMap, setHistoryMap] = useState({});
  const target = getTarget();
  const progress = Math.min(100, Math.round((stats.completed / target) * 100));

  useEffect(() => {
    async function load() {
      // 1. 載入裝置
      try {
        const data = await deviceApi.list();
        setDevices(normalizeList(data));
      } catch {
        setDevices([]);
      }

      // 2. 載入今日摘要
      try {
        const now = new Date();
        const dateStr = now.toISOString().split("T")[0];
        const summary = await pomodoroApi.getSummary({ start_date: dateStr, end_date: dateStr });
        setStats({
          focusMinutes: Math.round(summary.focus_minutes),
          completed: summary.completed_count
        });
      } catch (error) {
        console.error("Dashboard stats error:", error);
      }

      // 3. 載入近 7 天趨勢 (從本月熱力圖抓)
      try {
        const now = new Date();
        const heatmap = await pomodoroApi.getHeatmap({ year: now.getFullYear(), month: now.getMonth() + 1 });
        const map = {};
        heatmap.forEach((mins, i) => {
          const d = new Date(now.getFullYear(), now.getMonth(), i + 1);
          map[d.toDateString()] = mins;
        });
        
        // 如果月初不夠 7 天，再抓上個月 (簡化處理，目前先抓本月)
        setHistoryMap(map);
      } catch (error) {
        console.error("Dashboard heatmap error:", error);
      }
    }
    
    load();
    // 移除定時刷新，改為只在進入頁面時載入一次
  }, []);

  return (
    <>
      <PageHeader title="儀表板" subtitle="歡迎回來，讓我們開始專注吧！" />

      <section className="stat-cards">
        <div className="card stat-card">
          <div className="card-header">
            <h3>今日專注時間</h3>
            <i className="fa-regular fa-clock icon-green" />
          </div>
          <div className="card-value">{Math.floor(stats.focusMinutes / 60)}h {stats.focusMinutes % 60}m</div>
          <div className="card-footer text-green">今天的節奏正在累積</div>
        </div>

        <div className="card stat-card">
          <div className="card-header">
            <h3>番茄鐘完成進度</h3>
            <span className="dot-indicator green" />
          </div>
          <div className="card-value">{stats.completed}/{target}</div>
          <div className="progress-bar-container">
            <div className="progress-bar" style={{ width: `${progress}%` }} />
          </div>
          <div className="card-footer text-gray">今日目標：{target} 顆番茄鐘</div>
        </div>

        <div className="card stat-card">
          <div className="card-header">
            <h3>連線裝置數</h3>
            <i className="fa-solid fa-microchip icon-blue" />
          </div>
          <div className="card-value">{devices.length}</div>
          <div className="card-footer text-muted">{devices.length ? "已載入裝置列表" : "目前尚無連線裝置"}</div>
        </div>
      </section>

      <section className="chart-section card">
        <div className="chart-header">
          <h3>近 7 天專注趨勢</h3>
          <p>每日專注時間統計</p>
        </div>
        <div className="react-chart-bars">
          {Array.from({ length: 7 }).map((_, index) => {
            const date = new Date();
            date.setDate(date.getDate() - (6 - index));
            const minutes = Math.round(historyMap[date.toDateString()] || 0);
            return (
              <div className="react-chart-bar" key={date.toDateString()}>
                <span style={{ height: `${Math.max(6, Math.min(100, (minutes / 120) * 100))}%` }} title={`${minutes}m`} />
                <small>{date.getMonth() + 1}/{date.getDate()}</small>
              </div>
            );
          })}
        </div>
      </section>

      <div className="action-container">
        <button className="btn-primary" type="button" onClick={() => navigate("/session")}>
          <i className="fa-solid fa-stopwatch" /> 快速開始番茄鐘
        </button>
      </div>
    </>
  );
}
