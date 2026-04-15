/**
 * app.js - 儀表板資料驅動與圖表渲染
 */
document.addEventListener('DOMContentLoaded', async () => {
    
    // 1. 取得 API 資料並計算 7 天趨勢
    async function getFocusHistory() {
        if (!window.apiFetch) return new Array(7).fill(0);

        try {
            // 獲取最近的 pomodoros 紀錄
            const data = await window.apiFetch('/pomodoros/');
            const sessions = data.results || data || [];
            
            // 建立日期索引的統計
            const stats = {};
            sessions.forEach(session => {
                // 假設 session 有 start_time 或 created_at 欄位 (ISO 格式)
                // 以及 duration (秒數)
                const date = new Date(session.start_time || session.created_at).toDateString();
                const duration = session.duration || 0;
                stats[date] = (stats[date] || 0) + duration;
            });

            // 產生最近 7 天的數據 (單位：分鐘)
            const dynamicData = [];
            const dynamicLabels = [];
            const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];

            for (let i = 6; i >= 0; i--) {
                const d = new Date();
                d.setDate(d.getDate() - i);
                const dateStr = d.toDateString();
                dynamicLabels.push(daysOfWeek[d.getDay()]);
                const seconds = stats[dateStr] || parseInt(localStorage.getItem('focus_history_' + dateStr) || '0');
                dynamicData.push(Math.round(seconds / 60));
            }
            return { labels: dynamicLabels, data: dynamicData };
        } catch (e) {
            console.warn("無法從後端獲取專注紀錄，使用本地快取資料", e);
            // Fallback to local
            const dynamicLabels = [];
            const dynamicData = [];
            const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];
            for (let i = 6; i >= 0; i--) {
                const d = new Date();
                d.setDate(d.getDate() - i);
                dynamicLabels.push(daysOfWeek[d.getDay()]);
                const seconds = parseInt(localStorage.getItem('focus_history_' + d.toDateString()) || '0');
                dynamicData.push(Math.round(seconds / 60));
            }
            return { labels: dynamicLabels, data: dynamicData };
        }
    }

    // 2. 初始化 Chart.js 折線圖
    const chartCanvas = document.getElementById('focusChart');
    if (chartCanvas) {
        const { labels, data: dynamicData } = await getFocusHistory();
        const ctx = chartCanvas.getContext('2d');
        
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(16, 185, 129, 0.3)');
        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.0)');

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: '專注時間 (分鐘)',
                    data: dynamicData,
                    borderColor: '#10b981',
                    backgroundColor: gradient,
                    borderWidth: 3,
                    pointBackgroundColor: '#10b981',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 6,
                    pointHoverRadius: 8,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#1f2937',
                        padding: 12,
                        callbacks: {
                            label: (context) => context.parsed.y + ' 分鐘'
                        }
                    }
                },
                scales: {
                    y: {
                        min: 0,
                        ticks: { color: '#9ca3af' },
                        grid: { color: '#f3f4f6' }
                    },
                    x: {
                        ticks: { color: '#9ca3af' },
                        grid: { display: false }
                    }
                }
            }
        });
    }

    // 3. 互動按鈕：快速開始番茄鐘
    const quickStartBtn = document.getElementById('quickStartBtn');
    if (quickStartBtn) {
        quickStartBtn.addEventListener('click', () => {
            quickStartBtn.style.transform = 'scale(0.95)';
            setTimeout(() => {
                quickStartBtn.style.transform = '';
                window.location.href = 'console.html';
            }, 150);
        });
    }
});
