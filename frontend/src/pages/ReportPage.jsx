import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";
import { pomodoroApi } from "../services/pomodoroApi.js";

export default function ReportPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [reportData, setReportData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchReport() {
      let targetId = id;
      
      try {
        setIsLoading(true);
        
        // 如果網址沒有 ID，則抓取最新的一筆紀錄
        if (!targetId) {
          const sessions = await pomodoroApi.list({ limit: 1 });
          // DRF list returns results in different formats based on pagination
          const latestSession = sessions.results ? sessions.results[0] : sessions[0];
          if (latestSession) {
            targetId = latestSession.id;
          } else {
            setError("目前尚無番茄鐘紀錄，無法生成報告。");
            setIsLoading(false);
            return;
          }
        }

        const data = await pomodoroApi.getAiReport(targetId);
        setReportData(data);
      } catch (err) {
        console.error("Failed to fetch AI report:", err);
        setError("無法取得 AI 分析報告，請確認該紀錄是否存在或稍後再試。");
      } finally {
        setIsLoading(false);
      }
    }
    fetchReport();
  }, [id]);

  if (isLoading) {
    return (
      <div className="report-loading">
        <i className="fa-solid fa-circle-notch fa-spin"></i>
        <p>AI 正在分析您的專注數據...</p>
      </div>
    );
  }

  if (error || !reportData) {
    return (
      <div className="report-error-container">
        <div className="card report-error-card">
          <i className="fa-solid fa-triangle-exclamation"></i>
          <h3>載入失敗</h3>
          <p>{error || "查無此報告數據"}</p>
          <button className="btn btn-primary" onClick={() => navigate("/history")}>返回歷史紀錄</button>
        </div>
      </div>
    );
  }

  const { focus_score, stats, recommendation, start_time, end_time } = reportData;

  // 格式化時間
  const formatTime = (isoString) => {
    if (!isoString) return "--:--";
    return new Date(isoString).toLocaleTimeString("zh-TW", { hour: "2-digit", minute: "2-digit" });
  };

  return (
    <div className="report-page-container">
      <PageHeader 
        title="AI 專注分析報告" 
        subtitle={`Session ID: #${id} | ${new Date(start_time).toLocaleDateString("zh-TW")}`} 
      />

      {/* Hero Section: Score */}
      <div className="card mb-24 report-hero">
        <div className="score-circle">
          {focus_score}
          <span className="score-unit">Focus Score</span>
        </div>
        <h3>{focus_score >= 80 ? "卓越的專注表現！" : focus_score >= 60 ? "表現良好，仍可優化" : "建議適度休息"}</h3>
        <p>基於您的生理特徵偵測與行為模式分析得出的綜合評分</p>
      </div>

      {/* Stats Grid */}
      <div className="report-stats-grid mb-24">
        <div className="card report-stat-card">
          <i className="fa-solid fa-bed text-purple"></i>
          <div className="stat-info">
            <h3>睡眠偵測</h3>
            <p className="stat-value">{stats.sleeping} <span className="text-sm">次</span></p>
          </div>
        </div>
        <div className="card report-stat-card">
          <i className="fa-solid fa-face-tired text-orange"></i>
          <div className="stat-info">
            <h3>疲勞預警</h3>
            <p className="stat-value">{stats.yawning} <span className="text-sm">次</span></p>
          </div>
        </div>
        <div className="card report-stat-card">
          <i className="fa-solid fa-person-circle-exclamation text-blue"></i>
          <div className="stat-info">
            <h3>離座/無臉</h3>
            <p className="stat-value">{stats.no_face} <span className="text-sm">次</span></p>
          </div>
        </div>
        <div className="card report-stat-card">
          <i className="fa-solid fa-clock text-green"></i>
          <div className="stat-info">
            <h3>區間時段</h3>
            <p className="stat-value text-sm">{formatTime(start_time)} - {formatTime(end_time)}</p>
          </div>
        </div>
      </div>

      {/* AI Recommendation Section */}
      <div className="card report-suggestion-card mb-24">
        <div className="card-header">
          <h3 className="card-title">
            <i className="fa-solid fa-robot text-purple"></i>
            AI 個人化專業建議
          </h3>
        </div>
        <div className="card-body mt-16">
          <div className="ai-chat-bubble">
            <div className="ai-avatar">
              <i className="fa-solid fa-brain"></i>
            </div>
            <div className="ai-content">
              <p>{recommendation}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="report-actions flex-between">
        <button className="btn btn-secondary" onClick={() => navigate("/history")}>
          <i className="fa-solid fa-arrow-left"></i> 返回紀錄
        </button>
        <button className="btn btn-primary" onClick={() => window.print()}>
          <i className="fa-solid fa-print"></i> 列印報告
        </button>
      </div>
    </div>
  );
}
