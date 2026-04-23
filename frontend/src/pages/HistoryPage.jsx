import { ArcElement, BarElement, CategoryScale, Chart as ChartJS, Filler, Legend, LinearScale, LineElement, PointElement, RadialLinearScale, Title, Tooltip } from "chart.js";
import { useEffect, useMemo, useState } from "react";
import { Bar, Radar } from "react-chartjs-2";
import PageHeader from "../components/PageHeader.jsx";
import { normalizeList } from "../services/api.js";
import { pomodoroApi } from "../services/pomodoroApi.js";
import { useLanguage } from "../state/LanguageContext.jsx";

ChartJS.register(CategoryScale, LinearScale, RadialLinearScale, PointElement, LineElement, Filler, BarElement, Title, Tooltip, Legend, ArcElement);

function sessionDurationSeconds(session) {
  if (Number.isFinite(Number(session.duration))) return Number(session.duration);
  if (!session.start_time || !session.end_time) return 0;
  const start = new Date(session.start_time).getTime();
  const end = new Date(session.end_time).getTime();
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return 0;
  return Math.round((end - start) / 1000);
}

function FocusHeatmap({ sessions }) {
  const { t } = useLanguage();
  const weeks = 20;
  const colors = ["#ebedf0", "#c6e48b", "#7bc96f", "#239a3b", "#196127"];

  const statsByDate = useMemo(() => {
    const map = {};
    sessions.forEach((s) => {
      const date = new Date(s.start_time).toDateString();
      map[date] = (map[date] || 0) + sessionDurationSeconds(s);
    });
    return map;
  }, [sessions]);

  const columns = useMemo(() => {
    const cols = [];
    const today = new Date();
    for (let w = 0; w < weeks; w++) {
      const days = [];
      for (let d = 0; d < 7; d++) {
        const targetDate = new Date(today);
        targetDate.setDate(today.getDate() - ((weeks - 1 - w) * 7 + (6 - d)));
        const dayKey = targetDate.toDateString();
        const seconds = statsByDate[dayKey] || 0;
        const minutes = Math.floor(seconds / 60);

        let intensity = 0;
        if (minutes > 120) intensity = 4;
        else if (minutes > 60) intensity = 3;
        else if (minutes > 30) intensity = 2;
        else if (minutes > 0) intensity = 1;

        days.push({
          date: targetDate.toLocaleDateString(),
          minutes,
          color: colors[intensity],
        });
      }
      cols.push(days);
    }
    return cols;
  }, [statsByDate]);

  return (
    <div className="heatmap-container">
      {columns.map((col, i) => (
        <div key={i} className="heatmap-col">
          {col.map((day, j) => (
            <div key={j} className="heatmap-cell" title={`${day.date} : ${t("focus")} ${day.minutes} ${t("minute")}`} style={{ backgroundColor: day.color }} />
          ))}
        </div>
      ))}
    </div>
  );
}

export default function HistoryPage() {
  const { lang, t } = useLanguage();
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
        setMessage(error.message || "Currently unable to retrieve history.");
      }
    }
    load();
  }, []);

  const stats = useMemo(() => {
    const totalFocusSeconds = sessions.reduce((sum, item) => sum + sessionDurationSeconds(item), 0);
    const totalPomodoros = sessions.length;

    const dates = [...new Set(sessions.map(s => new Date(s.start_time).toDateString()))];
    let streak = 0;
    if (dates.length > 0) {
      const today = new Date().toDateString();
      const yesterday = new Date(Date.now() - 86400000).toDateString();
      let checkDate = dates.includes(today) ? new Date() : (dates.includes(yesterday) ? new Date(Date.now() - 86400000) : null);
      
      if (checkDate) {
        while (dates.includes(checkDate.toDateString())) {
          streak++;
          checkDate.setDate(checkDate.getDate() - 1);
        }
      }
    }

    return {
      focus: `${Math.floor(totalFocusSeconds / 3600)}h ${Math.floor((totalFocusSeconds % 3600) / 60)}m`,
      pomodoros: totalPomodoros,
      average: totalPomodoros ? `${Math.round(totalFocusSeconds / totalPomodoros / 60)}m` : "0m",
      streak,
    };
  }, [sessions]);

  const chartData = useMemo(() => {
    const hourlyStats = new Array(7).fill(0);
    sessions.forEach(s => {
      const hour = new Date(s.start_time).getHours();
      const dur = Math.round(sessionDurationSeconds(s) / 60);
      if (hour < 6) hourlyStats[0] += dur;
      else if (hour < 9) hourlyStats[1] += dur;
      else if (hour < 12) hourlyStats[2] += dur;
      else if (hour < 14) hourlyStats[3] += dur;
      else if (hour < 18) hourlyStats[4] += dur;
      else if (hour < 21) hourlyStats[5] += dur;
      else hourlyStats[6] += dur;
    });

    return {
      labels: ["00-06", "06-09", "09-12", "12-14", "14-18", "18-21", "21-24"],
      datasets: [{
        label: "min",
        data: hourlyStats,
        backgroundColor: "#10b981",
        borderRadius: 4,
      }]
    };
  }, [sessions]);

  const radarData = useMemo(() => {
    return {
      labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
      datasets: [{
        label: "Efficiency",
        data: new Array(7).fill(0),
        backgroundColor: "rgba(16, 185, 129, 0.2)",
        borderColor: "#10b981",
        pointBackgroundColor: "#10b981",
      }]
    };
  }, []);

  return (
    <>
      <PageHeader title={t("historyTitle")} subtitle={t("historySubtitle")} />
      {message && <p className="react-inline-message">{message}</p>}

      <div className="react-range-tabs">
        {["today", "week", "month"].map((item) => (
          <button key={item} className={range === item ? "active" : ""} type="button" onClick={() => setRange(item)}>
            {item === "today" ? t("today") : item === "week" ? t("thisWeek") : t("thisMonth")}
          </button>
        ))}
      </div>

      <section className="history-stats">
        <div className="card stat-card-simple"><p>{t("totalFocus")}</p><h3>{stats.focus}</h3></div>
        <div className="card stat-card-simple"><p>{t("pomodoro")}</p><h3>{stats.pomodoros}</h3></div>
        <div className="card stat-card-simple"><p>Average</p><h3>{stats.average}</h3></div>
        <div className="card stat-card-simple">
          <p>{t("streakDays")}</p>
          <h3 id="history-streak-days"><span className="text-green">{stats.streak} {t("days")}</span> 🔥</h3>
        </div>
      </section>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>{t("heatmap")}</h3>
            <p>Last 20 Weeks</p>
          </div>
          <i className="fa-regular fa-calendar text-gray" />
        </div>
        <FocusHeatmap sessions={sessions} />
      </div>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>{t("timeDistribution")}</h3>
            <p>By time period (min)</p>
          </div>
        </div>
        <div className="chart-wrapper pb-4" style={{ height: "300px" }}>
          <Bar 
            data={chartData} 
            options={{ 
              responsive: true, 
              maintainAspectRatio: false, 
              plugins: { legend: { display: false } },
              scales: { y: { beginAtZero: true } }
            }} 
          />
        </div>
      </div>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>{t("efficiencyAnalysis")}</h3>
            <p>Daily Rating</p>
          </div>
        </div>
        <div className="chart-wrapper radar-wrapper" style={{ height: "380px" }}>
          <Radar 
            data={radarData} 
            options={{ 
              responsive: true, 
              maintainAspectRatio: false,
              scales: { r: { angleLines: { display: true }, suggestMin: 0, suggestMax: 100 } }
            }} 
          />
        </div>
      </div>

      <section className="chart-section card">
        <div className="chart-header"><h3>{t("historyList")}</h3></div>
        <div className="react-session-list">
          {sessions.length === 0 && <p className="react-empty-state">No records found</p>}
          {sessions.map((session) => {
            const durationArr = sessionDurationSeconds(session);
            const hours = Math.floor(durationArr / 3600);
            const minutes = Math.floor((durationArr % 3600) / 60);
            const seconds = durationArr % 60;
            return (
              <div className="react-session-item" key={session.id}>
                <div className="session-main-info">
                  <span className={`status-badge ${session.is_completed ? "completed" : "interrupted"}`}>{session.is_completed ? t("completed") : t("interrupted")}</span>
                  <strong>{session.summary || t("pomodoroFocus")}</strong>
                </div>
                <div className="session-time-info">
                  <div className="session-duration">{hours > 0 && `${hours}h `}{minutes}m {seconds}s</div>
                  <div className="session-timestamp">{session.start_time ? new Date(session.start_time).toLocaleString(lang === "en" ? "en-US" : "zh-TW", { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : t("unknownTime")}</div>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </>
  );
}
