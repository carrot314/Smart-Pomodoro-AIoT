import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { pomodoroApi } from "../services/pomodoroApi.js";

function sessionDurationSeconds(session) {
  if (Number.isFinite(Number(session.duration))) return Number(session.duration);
  if (!session.start_time || !session.end_time) return 0;

  const start = new Date(session.start_time).getTime();
  const end = new Date(session.end_time).getTime();
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return 0;

  return Math.round((end - start) / 1000);
}

export default function HistoryPage() {
  const [range, setRange] = useState("month");
  const [sessions, setSessions] = useState([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await pomodoroApi.list();
        setSessions(normalizeList(data));
        setMessage("");
      } catch (error) {
        setSessions([]);
        setMessage(error.message || "目前無法取得番茄鐘歷史紀錄。");
      }
    }
    load();
  }, []);

  const stats = useMemo(() => {
    const today = new Date().toDateString();
    const totalFocusSeconds = sessions.reduce((sum, item) => sum + sessionDurationSeconds(item), 0)
      || Number(localStorage.getItem(`focus_history_${today}`) || localStorage.getItem("totalFocusSeconds") || 0);
    const totalPomodoros = sessions.length || Number(localStorage.getItem("completedPomodoros") || 0);

    return {
      focus: `${Math.floor(totalFocusSeconds / 3600)}h ${Math.floor((totalFocusSeconds % 3600) / 60)}m`,
      pomodoros: totalPomodoros,
      average: totalPomodoros ? `${Math.round(totalFocusSeconds / totalPomodoros / 60)}m` : "0m",
    };
  }, [sessions]);

  return (
    <>
      <PageHeader title="歷史紀錄與統計" subtitle="查看番茄鐘紀錄與專注趨勢" />
      {message && <p className="react-inline-message">{message}</p>}

      <div className="react-range-tabs">
        {["today", "week", "month"].map((item) => (
          <button key={item} className={range === item ? "active" : ""} type="button" onClick={() => setRange(item)}>
            {item === "today" ? "今日" : item === "week" ? "本週" : "本月"}
          </button>
        ))}
      </div>

      <section className="stat-cards">
        <div className="card stat-card"><div className="card-header"><h3>總專注時間</h3><i className="fa-regular fa-clock icon-green" /></div><div className="card-value">{stats.focus}</div></div>
        <div className="card stat-card"><div className="card-header"><h3>完成番茄鐘</h3><span className="dot-indicator green" /></div><div className="card-value">{stats.pomodoros} 個</div></div>
        <div className="card stat-card"><div className="card-header"><h3>平均專注</h3><i className="fa-solid fa-chart-line icon-blue" /></div><div className="card-value">{stats.average}</div></div>
      </section>

      <section className="chart-section card">
        <div className="chart-header">
          <h3>Session 紀錄</h3>
          <p>資料來源：後端 `/pomodoros/`</p>
        </div>
        <div className="react-session-list">
          {sessions.length === 0 && <p className="react-empty-state">目前沒有番茄鐘紀錄</p>}
          {sessions.map((session) => (
            <div className="react-session-item" key={session.id}>
              <strong>{session.summary || "番茄鐘紀錄"}</strong>
              <span>{session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}</span>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
