import { useEffect, useMemo, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  RadarChart, Radar, PolarGrid, PolarAngleAxis,
} from "recharts";

import PageHeader from "../components/PageHeader.jsx";
import { ConfirmModal } from "../components/ConfirmModal.jsx";
import { TagEditModal } from "../components/TagEditModal.jsx";
import { ToastContainer, useToast } from "../components/Toast.jsx";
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

function formatHM(seconds) {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return `${h}h ${m}m`;
}

function getWeekStart(date) {
  const d = new Date(date);
  d.setHours(0, 0, 0, 0);
  const day = d.getDay();
  d.setDate(d.getDate() + (day === 0 ? -6 : 1 - day));
  return d;
}

function getRangeBounds(range) {
  const now = new Date();
  const end = new Date(now);
  end.setHours(23, 59, 59, 999);
  let start;
  if (range === "today") {
    start = new Date(now);
    start.setHours(0, 0, 0, 0);
  } else if (range === "week") {
    start = getWeekStart(now);
  } else {
    start = new Date(now.getFullYear(), now.getMonth(), 1);
    start.setHours(0, 0, 0, 0);
  }
  return { start, end };
}

const HEATMAP_COLORS = ["#ebedf0", "#c6e48b", "#7bc96f", "#239a3b", "#196127"];

export default function HistoryPage() {
  const [sessions, setSessions] = useState([]);
  const [allSessions, setAllSessions] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [editTagTarget, setEditTagTarget] = useState(null);
  const [range, setRange] = useState("month");
  const { toasts, show: showToast } = useToast();

  const loadCurrentPage = async () => {
    setIsLoading(true);
    try {
      const pageData = await pomodoroApi.list({ page });
      setSessions(normalizeList(pageData));
      setTotalPages(pageData?.count ? Math.ceil(pageData.count / 10) : 1);
    } catch (error) {
      showToast(error.message || "目前無法取得番茄鐘歷史紀錄。", "error");
      setSessions([]);
    } finally {
      setIsLoading(false);
    }
  };

  const loadAllSessions = async () => {
    let all = [];
    let p = 1;
    let hasNext = true;
    while (hasNext) {
      const res = await pomodoroApi.list({ page: p });
      all = all.concat(normalizeList(res));
      hasNext = !!(res && res.next);
      p++;
    }
    setAllSessions(all);
  };

  useEffect(() => {
    loadCurrentPage();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [page]);

  useEffect(() => {
    loadAllSessions().catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const confirmDelete = async () => {
    const id = deleteTarget;
    setDeleteTarget(null);
    try {
      await pomodoroApi.delete(id);
      showToast("紀錄已刪除", "success");
      loadCurrentPage();
      loadAllSessions().catch(() => {});
    } catch (e) {
      showToast("刪除失敗：" + (e.message || "未知錯誤"), "error");
    }
  };

  const confirmEditTag = async (newTagValue) => {
    const { id } = editTagTarget;
    setEditTagTarget(null);
    const tagsArray = newTagValue.split(",").map(t => t.trim()).filter(Boolean);
    try {
      await pomodoroApi.patch(id, { tags: tagsArray });
      showToast("標籤已更新", "success");
      loadCurrentPage();
      loadAllSessions().catch(() => {});
    } catch (e) {
      showToast("編輯失敗：" + (e.message || "未知錯誤"), "error");
    }
  };

  const statsByDate = useMemo(() => {
    const map = {};
    allSessions.forEach(s => {
      if (!s.start_time) return;
      const key = new Date(s.start_time).toDateString();
      if (!map[key]) map[key] = { seconds: 0, count: 0 };
      map[key].seconds += sessionDurationSeconds(s);
      map[key].count += 1;
    });
    return map;
  }, [allSessions]);

  const stats = useMemo(() => {
    const { start, end } = getRangeBounds(range);
    let totalSeconds = 0;
    let totalPomodoros = 0;
    let usedDays = 0;
    for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
      const key = d.toDateString();
      const stat = statsByDate[key] || { seconds: 0, count: 0 };
      if (stat.seconds > 0) usedDays++;
      totalSeconds += stat.seconds;
      totalPomodoros += stat.count;
    }
    let streak = 0;
    const check = new Date();
    check.setHours(0, 0, 0, 0);
    while (statsByDate[check.toDateString()]?.seconds > 0) {
      streak++;
      check.setDate(check.getDate() - 1);
    }
    return {
      focus: formatHM(totalSeconds),
      pomodoros: totalPomodoros,
      average: usedDays > 0 ? formatHM(Math.round(totalSeconds / usedDays)) + "/天" : "0h 0m/天",
      streak,
    };
  }, [statsByDate, range]);

  const heatmapCols = useMemo(() => {
    const WEEKS = 52;
    const cols = [];
    for (let w = 0; w < WEEKS; w++) {
      const cells = [];
      for (let d = 0; d < 7; d++) {
        const target = new Date();
        target.setDate(target.getDate() - ((WEEKS - w - 1) * 7 + (6 - d)));
        const key = target.toDateString();
        const minutes = Math.floor((statsByDate[key]?.seconds || 0) / 60);
        let intensity = 0;
        if (minutes > 120) intensity = 4;
        else if (minutes > 60) intensity = 3;
        else if (minutes > 30) intensity = 2;
        else if (minutes > 0) intensity = 1;
        cells.push({ color: HEATMAP_COLORS[intensity], title: `${target.toLocaleDateString()}: ${minutes}m` });
      }
      cols.push(cells);
    }
    return cols;
  }, [statsByDate]);

  const barData = useMemo(() => {
    const labels = ["00-06", "06-09", "09-12", "12-14", "14-18", "18-21", "21-24"];
    const sums = new Array(7).fill(0);
    allSessions.forEach(s => {
      if (!s.start_time) return;
      const hour = new Date(s.start_time).getHours();
      const dur = Math.round(sessionDurationSeconds(s) / 60);
      if (hour < 6) sums[0] += dur;
      else if (hour < 9) sums[1] += dur;
      else if (hour < 12) sums[2] += dur;
      else if (hour < 14) sums[3] += dur;
      else if (hour < 18) sums[4] += dur;
      else if (hour < 21) sums[5] += dur;
      else sums[6] += dur;
    });
    return labels.map((name, i) => ({ name, 分鐘: sums[i] }));
  }, [allSessions]);

  const radarData = useMemo(() => {
    const dayNames = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"];
    const counts = new Array(7).fill(0);
    allSessions.forEach(s => {
      if (!s.start_time) return;
      const idx = (new Date(s.start_time).getDay() + 6) % 7;
      counts[idx]++;
    });
    const max = Math.max(...counts, 1);
    return dayNames.map((subject, i) => ({ subject, 效率: Math.round(counts[i] / max * 100) }));
  }, [allSessions]);

  return (
    <>
      <ToastContainer toasts={toasts} />

      {deleteTarget && (
        <ConfirmModal
          title="確認刪除"
          body="確定要刪除這筆番茄鐘紀錄嗎？此操作無法復原。"
          confirmLabel="刪除"
          danger
          onConfirm={confirmDelete}
          onCancel={() => setDeleteTarget(null)}
        />
      )}

      {editTagTarget && (
        <TagEditModal
          currentTags={editTagTarget.tags}
          onSave={confirmEditTag}
          onCancel={() => setEditTagTarget(null)}
        />
      )}

      <PageHeader title="歷史與統計" subtitle="追蹤您的專注歷程與習慣" />

      <div className="history-range-toggle mb-24">
        {[["today", "今日"], ["week", "本週"], ["month", "本月"]].map(([key, label]) => (
          <button
            key={key}
            className={`range-btn${range === key ? " active" : ""}`}
            onClick={() => setRange(key)}
          >
            {label}
          </button>
        ))}
      </div>

      <section className="history-stats">
        <div className="card stat-card-simple">
          <p>總專注時間</p>
          <h3>{stats.focus}</h3>
        </div>
        <div className="card stat-card-simple">
          <p>完成番茄鐘</p>
          <h3>{stats.pomodoros} 個</h3>
        </div>
        <div className="card stat-card-simple">
          <p>平均專注時間</p>
          <h3>{stats.average}</h3>
        </div>
        <div className="card stat-card-simple">
          <p>連續天數</p>
          <h3><span className="text-green">{stats.streak} 天</span> 🔥</h3>
        </div>
      </section>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>年度專注力熱力圖</h3>
            <p>過去 52 週的每日專注分布</p>
          </div>
          <i className="fa-regular fa-calendar text-gray" />
        </div>
        <div className="heatmap-container">
          {heatmapCols.map((cells, wi) => (
            <div key={wi} className="heatmap-col">
              {cells.map((cell, di) => (
                <div
                  key={di}
                  className="heatmap-cell"
                  style={{ backgroundColor: cell.color }}
                  title={cell.title}
                />
              ))}
            </div>
          ))}
        </div>
        <div className="heatmap-legend mt-3">
          <span>少</span>
          {HEATMAP_COLORS.map(c => (
            <div key={c} className="legend-color" style={{ backgroundColor: c }} />
          ))}
          <span>多</span>
        </div>
      </div>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>專注時段分佈</h3>
            <p>按時段統計（分鐘）</p>
          </div>
        </div>
        <div className="chart-wrapper pb-4">
          <ResponsiveContainer width="99%" height="100%">
            <BarChart data={barData} margin={{ top: 4, right: 8, left: -16, bottom: 0 }}>
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip formatter={(v) => [`${v} 分鐘`, "專注時長"]} />
              <Bar dataKey="分鐘" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card mb-24">
        <div className="card-header-flex">
          <div>
            <h3>每週專注力分析</h3>
            <p>各天效率評分</p>
          </div>
        </div>
        <div className="chart-wrapper radar-wrapper">
          <ResponsiveContainer width="99%" height="100%">
            <RadarChart data={radarData} margin={{ top: 8, right: 32, bottom: 8, left: 32 }}>
              <PolarGrid gridType="polygon" stroke="rgba(0,0,0,0.06)" />
              <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12 }} />
              <Radar
                dataKey="效率"
                stroke="#10b981"
                fill="#10b981"
                fillOpacity={0.2}
                dot={{ fill: "#10b981", r: 3 }}
              />
              <Tooltip formatter={(v) => [`${v}`, "效率分"]} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <section className="card">
        <div className="card-header-flex">
          <div>
            <h3>Session 紀錄</h3>
            <p>資料來源：後端 /pomodoros/</p>
          </div>
        </div>
        <div className="react-session-list">
          {isLoading && <p className="react-empty-state">載入中...</p>}
          {!isLoading && sessions.length === 0 && (
            <p className="react-empty-state">目前沒有番茄鐘紀錄</p>
          )}
          {sessions.map((session) => (
            <div className="react-session-item" key={session.id}>
              <div style={{ flex: 1 }}>
                <strong>{session.summary || "番茄鐘紀錄"}</strong>
                <span style={{ marginLeft: "10px", fontSize: "0.9em", color: "#888" }}>
                  {session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}
                </span>
                <div style={{ fontSize: "0.85em", color: "#666", marginTop: "4px" }}>
                  標籤：{(session.tags && session.tags.length > 0)
                    ? session.tags.map(t => typeof t === "object" ? t.name : t).join(", ")
                    : "無"}
                </div>
              </div>
              <div style={{ display: "flex", gap: "8px", flexShrink: 0 }}>
                <button
                  className="btn-secondary"
                  onClick={() => setEditTagTarget({ id: session.id, tags: session.tags || [] })}
                >
                  <i className="fa-solid fa-tag" /> 編輯標籤
                </button>
                <button
                  className="btn-danger-outline"
                  onClick={() => setDeleteTarget(session.id)}
                >
                  <i className="fa-solid fa-trash" /> 刪除
                </button>
              </div>
            </div>
          ))}
        </div>

        {totalPages > 1 && (
          <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: "10px", marginTop: "1.5rem" }}>
            <button className="btn-secondary" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>上一頁</button>
            <span style={{ color: "#666" }}>{page} / {totalPages}</span>
            <button className="btn-secondary" disabled={page >= totalPages} onClick={() => setPage(p => p + 1)}>下一頁</button>
          </div>
        )}
      </section>
    </>
  );
}
