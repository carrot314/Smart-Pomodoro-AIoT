document.addEventListener('DOMContentLoaded', () => {

    // 0) Top Stats（依今日/本週/本月，00:00 / 週一 / 1號 歸零後重算）
    const totalFocusEl = document.getElementById('history-total-focus');
    const totalPomodorosEl = document.getElementById('history-total-pomodoros');
    const averageFocusEl = document.getElementById('history-average-focus');
    const streakDaysEl = document.getElementById('history-streak-days');

    const btnToday = document.getElementById('history-range-today');
    const btnWeek = document.getElementById('history-range-week');
    const btnMonth = document.getElementById('history-range-month');

    const RANGE_KEYS = {
        today: 'today',
        week: 'week',
        month: 'month'
    };

    function setActiveRange(range) {
        const map = { today: btnToday, week: btnWeek, month: btnMonth };
        Object.keys(map).forEach((k) => {
            const el = map[k];
            if (!el) return;
            if (k === range) el.classList.add('active');
            else el.classList.remove('active');
        });
    }

    function getWeekStart(date) {
        const d = new Date(date);
        d.setHours(0, 0, 0, 0);
        const day = d.getDay(); // 0=週日,1=週一,...,6=週六
        const diff = (day === 0 ? -6 : 1 - day); // 回推到週一
        d.setDate(d.getDate() + diff);
        return d;
    }

    function getRangeDates(range) {
        const now = new Date();
        const end = new Date(now);
        end.setHours(0, 0, 0, 0);

        let start;
        if (range === RANGE_KEYS.today) {
            start = new Date(end);
        } else if (range === RANGE_KEYS.week) {
            start = getWeekStart(now);
        } else {
            start = new Date(now.getFullYear(), now.getMonth(), 1);
            start.setHours(0, 0, 0, 0);
        }

        const dates = [];
        for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
            // push 一個新物件，避免引用同一個 Date 造成問題
            dates.push(new Date(d));
        }
        return dates;
    }

    function formatHM(seconds) {
        const s = Math.max(0, Math.floor(seconds));
        const h = Math.floor(s / 3600);
        const m = Math.floor((s % 3600) / 60);
        return `${h}h ${m}m`;
    }

    function formatAverageSeconds(totalSeconds, usedDays) {
        if (!usedDays || usedDays <= 0) return '0h/天';
        const avgSeconds = totalSeconds / usedDays;
        const avgHours = avgSeconds / 3600;
        if (avgHours >= 1) return `${avgHours.toFixed(1)}h/天`;
        // 小於 1 小時，改用分鐘展示
        const avgMinutes = Math.round(avgHours * 60);
        return `${avgMinutes}m/天`;
    }

    function renderTopStats(range) {
        const dates = getRangeDates(range);

        let totalSeconds = 0;
        let totalPomodoros = 0;
        let usedDays = 0;

        const daySnapshots = dates.map((d) => {
            const dayKey = d.toDateString(); // 對應 timer.js 使用的字串格式
            const focusSeconds = parseInt(localStorage.getItem('focus_history_' + dayKey) || '0');
            const pomodoroCount = parseInt(localStorage.getItem('pomodoroCompleteHistory_' + dayKey) || '0');

            if (focusSeconds > 0) usedDays++;
            totalSeconds += focusSeconds;
            totalPomodoros += pomodoroCount;

            return { dayKey, focusSeconds };
        });

        // 連續天數：從今天往前數（遇到第一個未使用的天數就停止），並限制在所選範圍內
        let streak = 0;
        for (let i = daySnapshots.length - 1; i >= 0; i--) {
            if (daySnapshots[i].focusSeconds > 0) streak++;
            else break;
        }

        if (totalFocusEl) totalFocusEl.textContent = formatHM(totalSeconds);
        if (totalPomodorosEl) totalPomodorosEl.textContent = `${totalPomodoros} 個`;
        if (averageFocusEl) averageFocusEl.textContent = formatAverageSeconds(totalSeconds, usedDays);
        if (streakDaysEl) streakDaysEl.innerHTML = `<span class="text-green">${streak} 天</span> 🔥`;
    }

    let currentRange = localStorage.getItem('historyRange') || RANGE_KEYS.month;
    setActiveRange(currentRange);
    renderTopStats(currentRange);

    if (btnToday) {
        btnToday.addEventListener('click', () => {
            currentRange = RANGE_KEYS.today;
            localStorage.setItem('historyRange', currentRange);
            setActiveRange(RANGE_KEYS.today);
            renderTopStats(currentRange);
        });
    }
    if (btnWeek) {
        btnWeek.addEventListener('click', () => {
            currentRange = RANGE_KEYS.week;
            localStorage.setItem('historyRange', currentRange);
            setActiveRange(RANGE_KEYS.week);
            renderTopStats(currentRange);
        });
    }
    if (btnMonth) {
        btnMonth.addEventListener('click', () => {
            currentRange = RANGE_KEYS.month;
            localStorage.setItem('historyRange', currentRange);
            setActiveRange(RANGE_KEYS.month);
            renderTopStats(currentRange);
        });
    }

    // 若你在另一個分頁（console.html）跑番茄鐘，這裡會收到 localStorage 的事件並即時重算/更新圖表
    window.addEventListener('storage', (event) => {
        if (!event || !event.key) return;
        if (event.key.startsWith('pomodoroCompleteHistory_') || 
            event.key.startsWith('focus_history_') || 
            event.key.startsWith('focus_distribution_')) {
            renderTopStats(currentRange);
            if (typeof renderBarChart === 'function') renderBarChart();
            if (typeof renderRadarChart === 'function') renderRadarChart();
        }
    });

    // 1. 生成熱力圖 (Heatmap)
    const heatmapContainer = document.getElementById('heatmapContainer');
    if (heatmapContainer) {
        const weeks = 40; // 模擬足夠多的週數以填滿版面
        const days = 7;
        // GitHub 風格漸層色
        const colors = ['#ebedf0', '#c6e48b', '#7bc96f', '#239a3b', '#196127'];

        for (let w = 0; w < weeks; w++) {
            const col = document.createElement('div');
            col.className = 'heatmap-col';
            
            for (let d = 0; d < days; d++) {
                const cell = document.createElement('div');
                cell.className = 'heatmap-cell';
                
                // --- 修改這裡：從讀取隨機值改為讀取真實 localStorage 資料 ---
                const fakeDate = new Date();
                fakeDate.setDate(fakeDate.getDate() - ((weeks - w - 1) * 7 + (7 - d)));
                const dateKey = fakeDate.toDateString(); // 與 timer.js 存檔格式一致
                const isoDate = fakeDate.toISOString().split('T')[0];
                
                const focusSeconds = parseInt(localStorage.getItem('focus_history_' + dateKey) || '0');
                const focusMinutes = Math.floor(focusSeconds / 60);

                // 根據專注分鐘數決定顏色深度 (每 30 分鐘一級，最高 4 級)
                let intensity = 0;
                if (focusMinutes > 120) intensity = 4;
                else if (focusMinutes > 90) intensity = 3;
                else if (focusMinutes > 60) intensity = 2;
                else if (focusMinutes > 0) intensity = 1;

                cell.style.backgroundColor = colors[intensity];
                cell.title = `${isoDate} : 專注 ${focusMinutes} 分鐘`;
                
                col.appendChild(cell);
            }
            heatmapContainer.appendChild(col);
        }
    }

    // 2. 本週專注時段分佈 (Bar Chart)
    const barCtx = document.getElementById('timeDistributionChart');
    let barChartInstance = null;

    function renderBarChart() {
        if (!barCtx) return;
        const startOfWeekDate = getWeekStart(new Date());
        const weekStartStr = startOfWeekDate.toDateString();
        const distKey = 'focus_distribution_' + weekStartStr;
        let distDataSecs = JSON.parse(localStorage.getItem(distKey) || '[0,0,0,0,0,0,0]');
        
        // --- 相容舊資料邏輯 ---
        // 檢查如果沒有時段分佈，但有舊的日統計資料，我們將它自動放進常見的下午或晚上時段
        const totalDistSecs = distDataSecs.reduce((a, b) => a + b, 0);
        
        let oldWeekSecs = 0;
        for (let i = 0; i < 7; i++) {
            const tempDate = new Date(startOfWeekDate);
            tempDate.setDate(tempDate.getDate() + i);
            oldWeekSecs += parseInt(localStorage.getItem('focus_history_' + tempDate.toDateString()) || '0');
        }
        
        // 如果舊的每日加總秒數「大於」時段分佈的總秒數，代表有尚未被分類的舊資料
        if (oldWeekSecs > totalDistSecs) {
            const diffSecs = oldWeekSecs - totalDistSecs;
            // 將多出來的舊資料打散分配至 09-12(2), 14-18(4), 18-21(5), 21-24(6)
            const slots = [2, 4, 5, 6];
            const avg = Math.floor(diffSecs / slots.length);
            slots.forEach(s => distDataSecs[s] += avg);
            // 若除不盡，將剩餘時間全放在晚上
            distDataSecs[6] += (diffSecs - avg * slots.length);
            localStorage.setItem(distKey, JSON.stringify(distDataSecs));
        }

        const distDataMins = distDataSecs.map(sec => Number((sec / 60).toFixed(1)));

        if (barChartInstance) {
            barChartInstance.data.datasets[0].data = distDataMins;
            barChartInstance.update();
        } else {
            barChartInstance = new Chart(barCtx.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: ['00-06', '06-09', '09-12', '12-14', '14-18', '18-21', '21-24'],
                    datasets: [{
                        label: '專注時間 (分鐘)',
                        data: distDataMins,
                        backgroundColor: '#10b981', // 官方綠色
                        borderRadius: 4, 
                        barThickness: 65 // 卡片中寬厚的長條設定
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
                            titleFont: { family: "'Inter', sans-serif" },
                            bodyFont: { family: "'Inter', sans-serif" },
                            displayColors: false,
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            max: 200,
                            ticks: {
                                stepSize: 50,
                                color: '#9ca3af',
                                font: { family: "'Inter', sans-serif", size: 13 }
                            },
                            border: { display: false },
                            grid: {
                                color: '#e5e7eb',
                                drawBorder: false,
                                borderDash: [5, 5] // 若您喜歡虛線也可以，此處用極淡實線
                            }
                        },
                        x: {
                            ticks: {
                                color: '#9ca3af',
                                font: { family: "'Inter', sans-serif", size: 13 }
                            },
                            border: { display: false },
                            grid: { display: false }
                        }
                    }
                }
            });
        }
    }
    renderBarChart();

    // 3. 每週專注力分析 (Radar Chart)
    const radarCtx = document.getElementById('efficiencyRadarChart');
    let radarChartInstance = null;

    function renderRadarChart() {
        if (!radarCtx) return;
        const startOfThisWeek = getWeekStart(new Date());
        const radarData = [];
        for (let i = 0; i < 7; i++) {
            const tempDate = new Date(startOfThisWeek);
            tempDate.setDate(tempDate.getDate() + i);
            const dateStr = tempDate.toDateString();
            const focusSecs = parseInt(localStorage.getItem('focus_history_' + dateStr) || '0');
            radarData.push(Number((focusSecs / 60).toFixed(1)));
        }

        if (radarChartInstance) {
            radarChartInstance.data.datasets[0].data = radarData;
            radarChartInstance.update();
        } else {
            radarChartInstance = new Chart(radarCtx.getContext('2d'), {
                type: 'radar',
                data: {
                    labels: ['週一', '週二', '週三', '週四', '週五', '週六', '週日'],
                    datasets: [{
                        label: '專注時間 (分鐘)',
                        data: radarData,
                        backgroundColor: 'rgba(16, 185, 129, 0.5)',
                        borderColor: '#059669',
                        borderWidth: 2,
                        pointBackgroundColor: '#10b981',
                        pointBorderColor: '#fff',
                        pointHoverBackgroundColor: '#fff',
                        pointHoverBorderColor: '#10b981',
                        pointRadius: 3
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: '#1f2937',
                            bodyFont: { family: "'Inter', sans-serif" },
                            displayColors: false
                        }
                    },
                    scales: {
                        r: {
                            min: 0,
                            ticks: {
                                color: '#9ca3af',
                                backdropColor: 'transparent',
                                font: { family: "'Inter', sans-serif", size: 10 }
                            },
                            grid: {
                                color: '#e5e7eb'
                            },
                            angleLines: {
                                color: '#e5e7eb'
                            },
                            pointLabels: {
                                color: '#6b7280',
                                font: { family: "'Inter', sans-serif", size: 13, weight: '500' }
                            }
                        }
                    }
                }
            });
        }
    }
    renderRadarChart();
});
