import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { deviceApi } from "../services/deviceApi.js";
import { useLanguage } from "../state/LanguageContext.jsx";

function getTarget() {
  const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
  return Number.isFinite(value) && value > 0 ? value : 8;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const { t } = useLanguage();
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
      <PageHeader title={t("dashboard")} subtitle={t("welcome")} />

      <section className="stat-cards">
        <div className="card stat-card">
          <div className="card-header">
            <h3>{t("todayFocus")}</h3>
            <i className="fa-regular fa-clock icon-green" />
          </div>
          <div className="card-value">{Math.floor(focusMinutes / 60)}h {focusMinutes % 60}m</div>
          <div className="card-footer text-green">{t("todayRhythmAccumulating")}</div>
        </div>

        <div className="card stat-card">
          <div className="card-header">
            <h3>{t("pomodoroProgress")}</h3>
            <span className="dot-indicator green" />
          </div>
          <div className="card-value">{completed}/{target}</div>
          <div className="progress-bar-container">
            <div className="progress-bar" style={{ width: `${progress}%` }} />
          </div>
          <div className="card-footer text-gray">{t("todayTarget")}: {target}</div>
        </div>

        <div className="card stat-card">
          <div className="card-header">
            <h3>{t("connectedDevices")}</h3>
            <i className="fa-solid fa-microchip icon-blue" />
          </div>
          <div className="card-value">{devices.length}</div>
          <div className="card-footer text-muted">{devices.length ? t("deviceListLoaded") : t("noDevices")}</div>
        </div>
      </section>

      <section className="chart-section card">
        <div className="chart-header">
          <h3>{t("recentTrends")}</h3>
          <p>{t("dailyFocusStats")}</p>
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
          <i className="fa-solid fa-stopwatch" /> {t("quickStart")}
        </button>
      </div>
    </>
  );
}
