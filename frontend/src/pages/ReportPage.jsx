import PageHeader from "../components/PageHeader.jsx";

export default function ReportPage() {
  return (
    <>
      <PageHeader title="AI 分析報告" subtitle="等待後端 AI 報告 API 完成後串接" />
      <div className="card mb-24 report-hero">
        <h3>尚無可用報告</h3>
        <p>目前後端尚未提供 <code>/pomodoros/&lt;id&gt;/report/</code> 或分析生成端點，前端先保留報告版型。</p>
      </div>

      <div className="report-stats-grid mb-24">
        <div className="card report-stat-card"><h3>專注分數</h3><p>0</p></div>
        <div className="card report-stat-card"><h3>疲勞事件</h3><p>0</p></div>
        <div className="card report-stat-card"><h3>姿勢提醒</h3><p>0</p></div>
      </div>

      <div className="card report-summary">
        <h3>建議</h3>
        <p>完成後端 AI 報告 API 後，這裡會顯示當次 Session 的疲勞事件與個人化建議。</p>
      </div>
    </>
  );
}
