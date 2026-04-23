document.addEventListener('DOMContentLoaded', () => {
    Chart.defaults.font.family = "'Inter', sans-serif";

    // 1. 多維度專注力分析 (Radar) Purple theme
    const multiRadarCtx = document.getElementById('multiRadarChart');
    if (multiRadarCtx) {
        new Chart(multiRadarCtx.getContext('2d'), {
            type: 'radar',
            data: {
                labels: ['專注力', '效率', '持續力', '休息品質', '時間管理'],
                datasets: [{
                    data: [0, 0, 0, 0, 0],
                    backgroundColor: 'rgba(168, 85, 247, 0.4)', // Purple trans
                    borderColor: '#a855f7',
                    borderWidth: 2,
                    pointBackgroundColor: '#a855f7',
                    pointBorderColor: '#fff',
                    pointRadius: 3
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    r: {
                        min: 0, max: 100,
                        ticks: { stepSize: 25, display: false },
                        grid: { color: '#e5e7eb' },
                        angleLines: { color: '#e5e7eb' },
                        pointLabels: { color: '#6b7280', font: { size: 13, weight: '500' } }
                    }
                }
            }
        });
    }

    // 2. 姿勢評分追蹤 (Line Chart) Blue
    const postureCtx = document.getElementById('postureChart');
    if (postureCtx) {
        new Chart(postureCtx.getContext('2d'), {
            type: 'line',
            data: {
                labels: ['09:00', '10:00', '11:00', '12:00', '14:00', '15:00', '16:00', '17:00'],
                datasets: [{
                    data: [0, 0, 0, 0, 0, 0, 0, 0],
                    borderColor: '#3b82f6', // blue
                    backgroundColor: '#3b82f6',
                    borderWidth: 2,
                    tension: 0.3, // slight curve
                    pointRadius: 4,
                    pointBackgroundColor: '#3b82f6',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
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
                        displayColors: false
                    }
                },
                scales: {
                    y: {
                        min: 0, max: 100,
                        ticks: { stepSize: 25, color: '#9ca3af' },
                        grid: { color: '#f3f4f6', borderDash: [5,5], drawBorder: false },
                        border: { display: false }
                    },
                    x: {
                        ticks: { color: '#9ca3af' },
                        grid: { display: false },
                        border: { display: false }
                    }
                }
            }
        });
    }

    // 3. 疲勞度偵測 (Area Chart) Orange Gradient
    const fatigueCtx = document.getElementById('fatigueChart');
    if (fatigueCtx) {
        let ctx = fatigueCtx.getContext('2d');
        let gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, 'rgba(249, 115, 22, 0.5)'); // orange
        gradient.addColorStop(1, 'rgba(249, 115, 22, 0.05)');

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['09:00', '10:00', '11:00', '12:00', '14:00', '15:00', '16:00', '17:00'],
                datasets: [{
                    data: [0, 0, 0, 0, 0, 0, 0, 0],
                    borderColor: '#f97316',
                    backgroundColor: gradient,
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4, // smooth area
                    pointRadius: 0, // hide points
                    pointHoverRadius: 6 // show on hover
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
                        displayColors: false
                    }
                },
                scales: {
                    y: {
                        min: 0, max: 80,
                        ticks: { stepSize: 20, color: '#9ca3af' },
                        grid: { color: '#f3f4f6', borderDash: [5,5], drawBorder: false },
                        border: { display: false }
                    },
                    x: {
                        ticks: { color: '#9ca3af' },
                        grid: { display: false },
                        border: { display: false }
                    }
                }
            }
        });
    }
});
