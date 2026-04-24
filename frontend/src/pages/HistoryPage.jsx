import { useEffect, useMemo, useState } from "react";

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

export default function HistoryPage() {
  const [sessions, setSessions] = useState([]);
  const [allSessions, setAllSessions] = useState([]);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [editTagTarget, setEditTagTarget] = useState(null);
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
    let currentPage = 1;
    let hasNext = true;
    while (hasNext) {
      const res = await pomodoroApi.list({ page: currentPage });
      all = all.concat(normalizeList(res));
      hasNext = !!(res && res.next);
      currentPage++;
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

  const stats = useMemo(() => {
    const totalFocusSeconds = allSessions.reduce((sum, item) => sum + sessionDurationSeconds(item), 0);
    const totalPomodoros = allSessions.length;
    return {
      focus: `${Math.floor(totalFocusSeconds / 3600)}h ${Math.floor((totalFocusSeconds % 3600) / 60)}m`,
      pomodoros: totalPomodoros,
      average: totalPomodoros ? `${Math.round(totalFocusSeconds / totalPomodoros / 60)}m` : "0m",
    };
  }, [allSessions]);

  const heatmapData = useMemo(() => {
    const days = {};
    allSessions.forEach(session => {
      if (!session.start_time) return;
      const dateStr = new Date(session.start_time).toDateString();
      days[dateStr] = (days[dateStr] || 0) + 1;
    });
    const result = [];
    for (let i = 29; i >= 0; i--) {
      const d = new Date();
      d.setDate(d.getDate() - i);
      const count = days[d.toDateString()] || 0;
      result.push({ date: d, count });
    }
    return result;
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

      <PageHeader title="歷史紀錄與統計" subtitle="查看番茄鐘紀錄與專注趨勢" />

      <section className="stat-cards">
        <div className="card stat-card">
          <div className="card-header"><h3>總專注時間</h3><i className="fa-regular fa-clock icon-green" /></div>
          <div className="card-value">{stats.focus}</div>
        </div>
        <div className="card stat-card">
          <div className="card-header"><h3>完成番茄鐘</h3><span className="dot-indicator green" /></div>
          <div className="card-value">{stats.pomodoros} 個</div>
        </div>
        <div className="card stat-card">
          <div className="card-header"><h3>平均專注</h3><i className="fa-solid fa-chart-line icon-blue" /></div>
          <div className="card-value">{stats.average}</div>
        </div>
      </section>

      <section className="card" style={{ marginBottom: "1.5rem" }}>
        <div className="card-header"><h3>近 30 天專注熱力圖</h3></div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "4px", marginTop: "1rem" }}>
          {heatmapData.map((d, i) => (
            <div
              key={i}
              title={`${d.date.toLocaleDateString()}: ${d.count} 個`}
              style={{
                width: "16px", height: "16px", borderRadius: "4px",
                backgroundColor: d.count === 0 ? "#ebedf0" : d.count < 3 ? "#9be9a8" : d.count < 6 ? "#40c463" : d.count < 9 ? "#30a14e" : "#216e39"
              }}
            />
          ))}
        </div>
      </section>

      <section className="chart-section card">
        <div className="chart-header">
          <h3>Session 紀錄</h3>
          <p>資料來源：後端 <code>/pomodoros/</code></p>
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
