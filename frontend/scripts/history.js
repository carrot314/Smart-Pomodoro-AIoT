/**
 * history.js - 處理歷史紀錄統計與圖表
 * 已對接後端 API: /pomodoros/
 */

document.addEventListener('DOMContentLoaded', async () => {

    const totalFocusEl = document.getElementById('history-total-focus');
    const totalPomodorosEl = document.getElementById('history-total-pomodoros');
    const averageFocusEl = document.getElementById('history-average-focus');
    const streakDaysEl = document.getElementById('history-streak-days');

    const btnToday = document.getElementById('history-range-today');
    const btnWeek = document.getElementById('history-range-week');
    const btnMonth = document.getElementById('history-range-month');

    let sessions = [];
    let statsByDate = {}; // { "toDateString": { seconds, count } }

    const RANGE_KEYS = {
        today: 'today',
        week: 'week',
        month: 'month'
    };

    // 1. 獲取資料
    async function fetchData() {
        if (!window.apiFetch) return;
        try {
            const data = await window.apiFetch('/pomodoros/');
            sessions = data.results || data || [];
            
            // 重置統計
            statsByDate = {};
            sessions.forEach(s => {
                const date = new Date(s.start_time || s.created_at).toDateString();
                const duration = s.duration || 0;
                if (!statsByDate[date]) statsByDate[date] = { seconds: 0, count: 0 };
                statsByDate[date].seconds += duration;
                statsByDate[date].count += 1; // 假設每筆紀錄為一個番茄鐘
            });
        } catch (e) {
            console.warn("獲取歷史紀錄失敗，生成模擬數據", e);
            sessions = [];
            statsByDate = {};
            const now = new Date();
            for (let i = 0; i < 90; i++) {
                const d = new Date();
                d.setDate(now.getDate() - i);
                const dayKey = d.toDateString();
                const count = Math.floor(Math.random() * 5) + 1;
                const seconds = count * 25 * 60;
                statsByDate[dayKey] = { seconds, count };
                for (let j = 0; j < count; j++) {
                    const sessionTime = new Date(d);
                    sessionTime.setHours(9 + Math.floor(Math.random() * 12), Math.floor(Math.random() * 60));
                    sessions.push({
                        start_time: sessionTime.toISOString(),
                        duration: 25 * 60
                    });
                }
            }
        }
    }

    function setActiveRange(range) {
        const map = { today: btnToday, week: btnWeek, month: btnMonth };
        Object.keys(map).forEach((k) => {
            const el = map[k];
            if (!el) return;
            el.classList.toggle('active', k === range);
        });
    }

    function getWeekStart(date) {
        const d = new Date(date);
        d.setHours(0, 0, 0, 0);
        const day = d.getDay();
        const diff = (day === 0 ? -6 : 1 - day);
        d.setDate(d.getDate() + diff);
        return d;
    }

    function getRangeDates(range) {
        const now = new Date();
        const end = new Date(now);
        end.setHours(23, 59, 59, 999);

        let start;
        if (range === RANGE_KEYS.today) {
            start = new Date(now);
            start.setHours(0, 0, 0, 0);
        } else if (range === RANGE_KEYS.week) {
            start = getWeekStart(now);
        } else {
            start = new Date(now.getFullYear(), now.getMonth(), 1);
            start.setHours(0, 0, 0, 0);
        }

        const dates = [];
        for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
            dates.push(new Date(d));
        }
        return dates;
    }

    function formatHM(seconds) {
        const h = Math.floor(seconds / 3600);
        const m = Math.floor((seconds % 3600) / 60);
        return `${h}h ${m}m`;
    }

    function renderTopStats(range) {
        const dates = getRangeDates(range);

        let totalSeconds = 0;
        let totalPomodoros = 0;
        let usedDays = 0;

        const daySnapshots = dates.map((d) => {
            const dayKey = d.toDateString();
            const stat = statsByDate[dayKey] || {
                seconds: parseInt(localStorage.getItem('focus_history_' + dayKey) || '0'),
                count: parseInt(localStorage.getItem('pomodoroCompleteHistory_' + dayKey) || '0')
            };

            if (stat.seconds > 0) usedDays++;
            totalSeconds += stat.seconds;
            totalPomodoros += stat.count;

            return { dayKey, seconds: stat.seconds };
        });

        // 連續天數 (從最末端往前找)
        let streak = 0;
        const allDates = Object.keys(statsByDate).sort((a, b) => new Date(b) - new Date(a));
        const todayStr = new Date().toDateString();
        const yesterdayStr = new Date(Date.now() - 86400000).toDateString();
        
        let checkDate = (statsByDate[todayStr]?.seconds > 0) ? new Date() : (statsByDate[yesterdayStr]?.seconds > 0 ? new Date(Date.now() - 86400000) : null);
        
        if (checkDate) {
            while (statsByDate[checkDate.toDateString()]?.seconds > 0) {
                streak++;
                checkDate.setDate(checkDate.getDate() - 1);
            }
        }

        if (totalFocusEl) totalFocusEl.textContent = formatHM(totalSeconds);
        if (totalPomodorosEl) totalPomodorosEl.textContent = `${totalPomodoros} 個`;
        if (averageFocusEl) {
            const avg = usedDays > 0 ? totalSeconds / usedDays : 0;
            averageFocusEl.textContent = formatHM(avg) + '/天';
        }
        if (streakDaysEl) streakDaysEl.innerHTML = `<span class="text-green">${streak} 天</span> 🔥`;
    }

    // 2. 熱力圖與圖表
    function renderCharts() {
        // 熱力圖
        const heatmapContainer = document.getElementById('heatmapContainer');
        if (heatmapContainer) {
            heatmapContainer.innerHTML = '';
            const weeks = 40;
            const colors = ['#ebedf0', '#c6e48b', '#7bc96f', '#239a3b', '#196127'];

            for (let w = 0; w < weeks; w++) {
                const col = document.createElement('div');
                col.className = 'heatmap-col';
                for (let d = 0; d < 7; d++) {
                    const cell = document.createElement('div');
                    cell.className = 'heatmap-cell';
                    const targetDate = new Date();
                    targetDate.setDate(targetDate.getDate() - ((weeks - w - 1) * 7 + (6 - d)));
                    const dayKey = targetDate.toDateString();
                    const stat = statsByDate[dayKey] || { seconds: 0 };
                    const minutes = Math.floor(stat.seconds / 60);

                    let intensity = 0;
                    if (minutes > 120) intensity = 4;
                    else if (minutes > 60) intensity = 3;
                    else if (minutes > 30) intensity = 2;
                    else if (minutes > 0) intensity = 1;

                    cell.style.backgroundColor = colors[intensity];
                    cell.title = `${targetDate.toLocaleDateString()}: ${minutes}m`;
                    col.appendChild(cell);
                }
                heatmapContainer.appendChild(col);
            }
        }

        // 時段分佈
        const barCtx = document.getElementById('timeDistributionChart');
        if (barCtx) {
            const hourlyStats = new Array(7).fill(0); // 00-06, 06-09, 09-12, 12-14, 14-18, 18-21, 21-24
            sessions.forEach(s => {
                const hour = new Date(s.start_time || s.created_at).getHours();
                const dur = Math.round((s.duration || 0) / 60);
                if (hour < 6) hourlyStats[0] += dur;
                else if (hour < 9) hourlyStats[1] += dur;
                else if (hour < 12) hourlyStats[2] += dur;
                else if (hour < 14) hourlyStats[3] += dur;
                else if (hour < 18) hourlyStats[4] += dur;
                else if (hour < 21) hourlyStats[5] += dur;
                else hourlyStats[6] += dur;
            });

            new Chart(barCtx, {
                type: 'bar',
                data: {
                    labels: ['00-06', '06-09', '09-12', '12-14', '14-18', '18-21', '21-24'],
                    datasets: [{ label: '分鐘', data: hourlyStats, backgroundColor: '#10b981' }]
                },
                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
            });
        }
    }

    // 啟動
    await fetchData();
    const currentRange = localStorage.getItem('historyRange') || RANGE_KEYS.month;
    setActiveRange(currentRange);
    renderTopStats(currentRange);
    renderCharts();

    // 事件監聽
    [btnToday, btnWeek, btnMonth].forEach(btn => {
        if (btn) {
            btn.addEventListener('click', (e) => {
                const range = e.currentTarget.id.replace('history-range-', '');
                localStorage.setItem('historyRange', range);
                setActiveRange(range);
                renderTopStats(range);
            });
        }
    });
});
