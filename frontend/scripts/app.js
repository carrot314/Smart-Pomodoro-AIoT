document.addEventListener('DOMContentLoaded', () => {
    // 1. 初始化 Chart.js 折線圖
    const chartCanvas = document.getElementById('focusChart');
    if (chartCanvas) {
        const ctx = chartCanvas.getContext('2d');
        
        // 設定綠色漸層背景
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(16, 185, 129, 0.3)');   // 頂部帶有淺綠色透明
        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.0)');   // 底部完全透明

        // 產生近 7 天的資料與對應星期
        const dynamicLabels = [];
        const dynamicData = [];
        const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];
        
        for (let i = 6; i >= 0; i--) {
            const d = new Date();
            d.setDate(d.getDate() - i);
            dynamicLabels.push(daysOfWeek[d.getDay()]); // 動態星期
            
            const dateStr = d.toDateString();
            // 從 LocalStorage 讀取當天對應的 focus_history，如果沒有則預設 0
            const seconds = parseInt(localStorage.getItem('focus_history_' + dateStr) || '0');
            dynamicData.push(Math.round(seconds / 60)); // 轉換成分鐘
        }

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: dynamicLabels,
                datasets: [{
                    label: '專注時間 (分鐘)',
                    data: dynamicData,
                    borderColor: '#10b981', // 綠色曲線
                    backgroundColor: gradient, // 區域漸層色
                    borderWidth: 3,
                    pointBackgroundColor: '#10b981',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2,
                    pointRadius: 6,
                    pointHoverRadius: 8,
                    fill: true,
                    tension: 0.4 // 設定為平滑曲線
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false // 根據設計圖隱藏圖例
                    },
                    tooltip: {
                        backgroundColor: '#1f2937',
                        padding: 12,
                        titleFont: { size: 14, family: "'Inter', sans-serif" },
                        bodyFont: { size: 14, family: "'Inter', sans-serif" },
                        displayColors: false,
                        callbacks: {
                            label: function(context) {
                                return context.parsed.y + ' 分鐘';
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        min: 0,
                        suggestedMax: 60,
                        ticks: {
                            stepSize: 10,
                            color: '#9ca3af',
                            font: { family: "'Inter', sans-serif", size: 12 }
                        },
                        border: { display: false },
                        grid: {
                            color: '#f3f4f6', // 很淺的格線
                            drawBorder: false
                        }
                    },
                    x: {
                        ticks: {
                            color: '#9ca3af',
                            font: { family: "'Inter', sans-serif", size: 12 }
                        },
                        border: { display: false },
                        grid: {
                            display: false // 隱藏垂直格線
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index',
                },
            }
        });
    }

    // 2. 互動按鈕：快速開始番茄鐘
    const quickStartBtn = document.getElementById('quickStartBtn');
    if (quickStartBtn) {
        quickStartBtn.addEventListener('click', () => {
            // 微小的點擊震動特效
            quickStartBtn.style.transform = 'scale(0.95)';
            setTimeout(() => {
                quickStartBtn.style.transform = '';
                // 跳轉至番茄鐘
                window.location.href = 'console.html';
            }, 150);
        });
    }
});
