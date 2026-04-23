/**
 * report.js - AI 分析報告 (靜態 Demo 版)
 */
document.addEventListener('DOMContentLoaded', () => {
    
    // 初始化所有圖表與數據
    function initMockReport() {
        // 1. Hero Score
        const heroScore = document.querySelector('.score-circle');
        const heroTitle = document.querySelector('.report-hero h3');
        const heroDesc = document.querySelector('.report-hero p');
        
        if (heroScore) heroScore.childNodes[0].textContent = "88";
        if (heroTitle) heroTitle.textContent = "表現優秀！";
        if (heroDesc) heroDesc.textContent = "本週專注效率穩定提升，平均專注時長增加了 12%";

        // 2. Stats Grid
        const stats = document.querySelectorAll('.report-stats-grid .card h3');
        const subTexts = document.querySelectorAll('.report-stats-grid .card .text-xs');
        
        if (stats[0]) stats[0].textContent = "92%";
        if (subTexts[0]) subTexts[0].textContent = "↑ 5% vs 上週";
        
        if (stats[1]) stats[1].textContent = "15%";
        if (subTexts[1]) subTexts[1].textContent = "↓ 3% vs 上週";
        
        if (stats[2]) stats[2].textContent = "85/100";
        if (subTexts[2]) subTexts[2].textContent = "姿勢評分優良";
        
        if (stats[3]) stats[3].textContent = "78/100";
        if (subTexts[3]) subTexts[3].textContent = "休息品質穩定";

        // 3. Bars Section
        const fills = document.querySelectorAll('.report-bar-fill');
        const vals = document.querySelectorAll('.bar-val');
        const percentages = [92, 85, 78, 82, 88];
        
        fills.forEach((f, i) => {
            if (percentages[i]) f.style.width = percentages[i] + '%';
        });
        vals.forEach((v, i) => {
            if (percentages[i]) v.textContent = percentages[i] + '/100';
        });

        // 4. Summary
        const summaryH2 = document.querySelectorAll('.report-summary h2');
        if (summaryH2[0]) summaryH2[0].textContent = "124";
        if (summaryH2[1]) summaryH2[1].textContent = "85%";
        if (summaryH2[2]) summaryH2[2].textContent = "12%";

        // 5. Charts (Radar, Posture, Fatigue)
        initCharts();
    }

    function initCharts() {
        // Radar Chart
        const radarCtx = document.getElementById('multiRadarChart');
        if (radarCtx) {
            new Chart(radarCtx, {
                type: 'radar',
                data: {
                    labels: ['專注力', '效率', '持續力', '休息品質', '時間管理'],
                    datasets: [{
                        label: '個人表現',
                        data: [92, 85, 78, 82, 88],
                        backgroundColor: 'rgba(168, 85, 247, 0.2)',
                        borderColor: '#a855f7',
                        pointBackgroundColor: '#a855f7'
                    }]
                },
                options: {
                    scales: { r: { min: 0, max: 100 } },
                    plugins: { legend: { display: false } }
                }
            });
        }

        // Posture Chart
        const postureCtx = document.getElementById('postureChart');
        if (postureCtx) {
            new Chart(postureCtx, {
                type: 'line',
                data: {
                    labels: ['09:00', '11:00', '13:00', '15:00', '17:00'],
                    datasets: [{
                        label: '姿勢評分',
                        data: [90, 88, 75, 82, 85],
                        borderColor: '#3b82f6',
                        tension: 0.4
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });
        }

        // Fatigue Chart
        const fatigueCtx = document.getElementById('fatigueChart');
        if (fatigueCtx) {
            new Chart(fatigueCtx, {
                type: 'line',
                data: {
                    labels: ['09:00', '11:00', '13:00', '15:00', '17:00'],
                    datasets: [{
                        label: '疲勞指數',
                        data: [10, 25, 40, 65, 45],
                        borderColor: '#ea580c',
                        tension: 0.4
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });
        }
    }

    initMockReport();
});
