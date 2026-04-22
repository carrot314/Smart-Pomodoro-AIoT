import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";

function getTarget() {
  const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
  return Number.isFinite(value) && value > 0 ? value : 8;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const [devices, setDevices] = useState([]);
  const [focusMinutes, setFocusMinutes] = useState(0);
  const completed = Number(localStorage.getItem("completedPomodoros") || 0);
  const target = getTarget();
  const progress = Math.min(100, Math.round((completed / target) * 100));

  useEffect(() => {
    async function load() {
      try {
        const data = await deviceApi.list();
        setDevices(normalizeList(data));
      } catch {
        setDevices([]);
      }

      const todayKey = new Date().toDateString();
      const seconds = Number(localStorage.getItem(`focus_history_${todayKey}`) || localStorage.getItem("totalFocusSeconds") || 0);
      setFocusMinutes(Math.round(seconds / 60));
    }
    
    load();
    const timerId = window.setInterval(load, 3000);
    return () => window.clearInterval(timerId);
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
          <div className="card-value">{Math.floor(focusMinutes / 60)}h {focusMinutes % 60}m</div>
          <div className="card-footer text-green">今天的節奏正在累積</div>
        </div>

        <div className="card stat-card">
          <div className="card-header">
            <h3>番茄鐘完成進度</h3>
            <span className="dot-indicator green" />
          </div>
          <div className="card-value">{completed}/{target}</div>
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
            const seconds = Number(localStorage.getItem(`focus_history_${date.toDateString()}`) || 0);
            const minutes = Math.round(seconds / 60);
            return (
              <div className="react-chart-bar" key={date.toDateString()}>
                <span style={{ height: `${Math.max(6, Math.min(100, minutes))}%` }} />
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
