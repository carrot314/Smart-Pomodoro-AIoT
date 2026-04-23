/**
 * app.js - 儀表板資料驅動與圖表渲染 (靜態 Demo 版)
 */
document.addEventListener('DOMContentLoaded', async () => {
    
    // 1. 生成模擬數據
    function getMockFocusHistory() {
        const dynamicLabels = [];
        const dynamicData = [];
        const mockValues = [120, 150, 90, 210, 180, 240, 265];
        const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];
        
        for (let i = 6; i >= 0; i--) {
            const d = new Date();
            d.setDate(d.getDate() - i);
            dynamicLabels.push(daysOfWeek[d.getDay()]);
            dynamicData.push(mockValues[6 - i]);
        }
        return { labels: dynamicLabels, data: dynamicData };
    }

    // 2. 初始化 Chart.js 折線圖
    const chartCanvas = document.getElementById('focusChart');
    if (chartCanvas) {
        const { labels, data: dynamicData } = getMockFocusHistory();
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
