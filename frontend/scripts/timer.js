document.addEventListener('DOMContentLoaded', () => {
    // 從個人設定載入番茄鐘時間（分鐘），沒有設定時使用預設值 25 / 5
    let WORK_TIME = 25 * 60;
    let BREAK_TIME = 5 * 60;
    let LONG_BREAK_TIME = 15 * 60;
    let DAILY_TARGET = 8;

    function loadDurationsFromSettings() {
        const savedWorkMinutes = parseInt(localStorage.getItem('pomodoroWorkMinutes') || '25');
        const savedBreakMinutes = parseInt(localStorage.getItem('pomodoroShortBreakMinutes') || '5');
        const savedLongBreakMinutes = parseInt(localStorage.getItem('pomodoroLongBreakMinutes') || '15');
        const savedDailyTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');

        WORK_TIME = (isNaN(savedWorkMinutes) || savedWorkMinutes <= 0 ? 25 : savedWorkMinutes) * 60;
        BREAK_TIME = (isNaN(savedBreakMinutes) || savedBreakMinutes <= 0 ? 5 : savedBreakMinutes) * 60;
        LONG_BREAK_TIME = (isNaN(savedLongBreakMinutes) || savedLongBreakMinutes <= 0 ? 15 : savedLongBreakMinutes) * 60;
        DAILY_TARGET = isNaN(savedDailyTarget) || savedDailyTarget <= 0 ? 8 : savedDailyTarget;
        
        updateTimerUI();
    }

    async function updateDeviceStatuses() {
        if (!window.apiFetch) return;

        try {
            const devices = await window.apiFetch('/devices/');
            const camera = (devices.results || devices).find(d => d.device_type === 'camera');
            const pomodoro = (devices.results || devices).find(d => d.device_type === 'pomodoro');

            const updateUI = (type, device) => {
                const badge = document.getElementById(`${type}-online-status`);
                const detail = document.getElementById(`${type}-online-detail`);
                if (badge && detail) {
                    if (device && (device.is_online ?? device.is_active)) {
                        badge.textContent = '已連線';
                        badge.className = 'badge badge-green';
                        detail.textContent = `${device.device_name} (ID: ${device.id})`;
                    } else {
                        badge.textContent = '未連線';
                        badge.className = 'badge badge-gray';
                        detail.textContent = device ? `${device.device_name} (離線)` : '找不到對應裝置';
                    }
                }
            };

            updateUI('camera', camera);
            updateUI('pomodoros', pomodoro);
        } catch (e) {
            console.warn("無法獲取裝置連線狀態", e);
        }
    }

    function updateTimerUI() {
        const infoText = document.getElementById('timer-info-text');
        if (infoText) {
            // 直接從 localStorage 讀取最新值，避免變更延遲
            const workMin = Math.floor(WORK_TIME / 60);
            const breakMin = Math.floor(BREAK_TIME / 60);
            const longBreakMin = Math.floor(LONG_BREAK_TIME / 60);
            infoText.textContent = `專注 ${workMin}m | 休息 ${breakMin}m | 長休 ${longBreakMin}m`;
            console.log(`Updated Timer UI: Focus ${workMin}, Break ${breakMin}, LongBreak ${longBreakMin}, Target ${DAILY_TARGET}`);
        }
    }

    loadDurationsFromSettings();
    updateDeviceStatuses();
    setInterval(updateDeviceStatuses, 10000); 

    let isRunning = false;
    let timerInterval = null;
    
    // 自 SessionStorage 讀取先前用過的設定分鐘數，用來比對是否需要重置
    const syncedWorkMinutes = sessionStorage.getItem('syncedWorkMinutes');
    const syncedBreakMinutes = sessionStorage.getItem('syncedBreakMinutes');
    const currentWorkMinutes = localStorage.getItem('pomodoroWorkMinutes') || '25';
    const currentBreakMinutes = localStorage.getItem('pomodoroShortBreakMinutes') || '5';

    // 如果發現 sessionStorage 裡的設定跟最新 localStorage 不符，代表使用者在別處改過時間，需強制重置
    const needsReset = (syncedWorkMinutes !== currentWorkMinutes) || (syncedBreakMinutes !== currentBreakMinutes);

    let isWorkMode = sessionStorage.getItem('pomodoroIsWorkMode') !== 'false';
    let savedTimeLeft = sessionStorage.getItem('pomodoroTimeLeft');
    
    // 如果需要重置，則忽略舊的 savedTimeLeft，改用新的 WORK_TIME
    let timeLeft;
    if (needsReset) {
        isWorkMode = true; // 重置時強制回到專注模式
        timeLeft = WORK_TIME;
        sessionStorage.removeItem('pomodoroTimeLeft'); // 清除舊的殘留進度
    } else {
        timeLeft = savedTimeLeft !== null ? parseInt(savedTimeLeft) : (isWorkMode ? WORK_TIME : BREAK_TIME);
    }

    const timeDisplay = document.getElementById('timeDisplay');
    const modeDisplay = document.getElementById('modeDisplay');
    const mainActionBtn = document.getElementById('mainActionBtn');
    const playBtn = document.getElementById('playBtn');
    const resetBtn = document.getElementById('resetBtn');

    // console.html 的「完成」統計（若不是在 console.html 頁面，這些元素會是 null）
    const elToday = document.getElementById('console-today-complete');
    const elWeek = document.getElementById('console-week-complete');
    const elMonth = document.getElementById('console-month-complete');
    const elConcentrationValue = document.getElementById('concentration-value');
    const elConcentrationBar = document.getElementById('concentration-bar');

    function syncConcentrationUI(value = 0) {
        if (elConcentrationValue) elConcentrationValue.textContent = `${value}%`;
        if (elConcentrationBar) elConcentrationBar.style.width = `${value}%`;
    }

    function syncConsoleStats() {
        if (elToday) elToday.textContent = localStorage.getItem('completedPomodoros') || '0';
        if (elWeek) elWeek.textContent = localStorage.getItem('completedPomodorosWeek') || '0';
        if (elMonth) elMonth.textContent = localStorage.getItem('completedPomodorosMonth') || '0';
    }
    
    // SVG Circle
    const circle = document.querySelector('.progress-ring__circle');
    const radius = circle.r.baseVal.value;
    const circumference = radius * 2 * Math.PI;
    
    circle.style.strokeDasharray = `${circumference} ${circumference}`;
    circle.style.strokeDashoffset = 0;

    // 側邊欄狀態同步函數
    function updateSidebarStatus(isFocusing) {
        const text = isFocusing ? '專注模式中' : '休息模式中';
        const color = isFocusing ? '#10b981' : '#9ca3af';
        localStorage.setItem('pomodoroStatusText', text);
        localStorage.setItem('pomodoroStatusColor', color);
        const sidebarStatus = document.querySelector('.sidebar .user-status');
        if (sidebarStatus) {
            sidebarStatus.innerHTML = `<span class="status-dot" style="background-color: ${color}"></span> ${text}`;
        }
    }

    // 取得本週（以週一為起點）的 key，供本週完成數歸零與累加使用
    function getWeekKey(date = new Date()) {
        const d = new Date(date);
        const day = d.getDay(); // 0=週日,1=週一,...,6=週六
        const diff = (day === 0 ? -6 : 1 - day); // 調整到本週週一
        d.setDate(d.getDate() + diff);
        return d.toDateString(); // 當週週一的字串
    }

    // 取得本月 key（YYYY-MM），供本月完成數歸零與累加使用
    function getMonthKey(date = new Date()) {
        const y = date.getFullYear();
        const m = (date.getMonth() + 1).toString().padStart(2, '0');
        return `${y}-${m}`;
    }

    function setProgress(percent) {
        const offset = circumference - percent / 100 * circumference;
        circle.style.strokeDashoffset = offset;
    }

    // 儲存狀態進 SessionStorage
    function saveTimerState() {
        sessionStorage.setItem('pomodoroTimeLeft', timeLeft.toString());
        sessionStorage.setItem('pomodoroIsWorkMode', isWorkMode.toString());
        // 同步存入目前使用的分鐘設定，以便下次載入時比對
        sessionStorage.setItem('syncedWorkMinutes', (WORK_TIME / 60).toString());
        sessionStorage.setItem('syncedBreakMinutes', (BREAK_TIME / 60).toString());
    }

    function updateDisplay() {
        saveTimerState(); // 更新畫面時順便寫入快取
        
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        timeDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        let totalTime = isWorkMode ? WORK_TIME : (modeDisplay.textContent === '長休息模式' ? LONG_BREAK_TIME : BREAK_TIME);
        let percent = (timeLeft / totalTime) * 100;
        setProgress(percent);
    }

    function toggleTimer() {
        if (isRunning) {
            clearInterval(timerInterval);
            mainActionBtn.textContent = isWorkMode ? '繼續專注' : '繼續休息';
            mainActionBtn.style.backgroundColor = '#f59e0b'; // Amber color for pause
            playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
            updateSidebarStatus(false);
        } else {
            updateSidebarStatus(isWorkMode);
            timerInterval = setInterval(() => {
                if (timeLeft > 0) {
                    timeLeft--;
                    updateDisplay();
                    
                    // 如果為專注模式，則每秒把時間累加至快取中
                    if (isWorkMode) {
                        // 檢查跨日清零邏輯
                        const todayStr = new Date().toDateString();
                        const savedDate = localStorage.getItem('totalFocusDate');
                        let total = parseInt(localStorage.getItem('totalFocusSeconds') || '0');
                        
                        if (savedDate !== todayStr) {
                            total = 0;
                            localStorage.setItem('totalFocusDate', todayStr);
                        }
                        
                        total++;
                        localStorage.setItem('totalFocusSeconds', total);
                        // 存入當天專屬的歷史紀錄，供 7 天趨勢圖讀取
                        localStorage.setItem('focus_history_' + todayStr, total);
                    }
                } else {
                    // 如果剛結束的是專注模式，完成數加 1（今日 / 本週 / 本月）
                    if (isWorkMode) {
                        // 1) 檢查並確保統計數據在正確日期 (防止跨日未重置就累加)
                        checkAndResetStats();

                        const now = new Date();
                        const todayKey = now.toDateString();
                        const weekKey = getWeekKey(now);
                        const monthKey = getMonthKey(now);

                        // 2) 累加數值
                        let dayCount = parseInt(localStorage.getItem('completedPomodoros') || '0') + 1;
                        let weekCount = parseInt(localStorage.getItem('completedPomodorosWeek') || '0') + 1;
                        let monthCount = parseInt(localStorage.getItem('completedPomodorosMonth') || '0') + 1;

                        localStorage.setItem('completedPomodoros', dayCount.toString());
                        localStorage.setItem('completedPomodorosWeek', weekCount.toString());
                        localStorage.setItem('completedPomodorosMonth', monthCount.toString());

                        // 記錄詳細歷史供歷史頁面
                        const completionHistoryKey = 'pomodoroCompleteHistory_' + todayKey;
                        let completionHistoryCount = parseInt(localStorage.getItem(completionHistoryKey) || '0') + 1;
                        localStorage.setItem(completionHistoryKey, completionHistoryCount.toString());

                        // 立即更新頁面顯示
                        syncConsoleStats();
                    }

                    // 切換模式 (專注完成 <-> 休息完成)
                    clearInterval(timerInterval);
                    isWorkMode = !isWorkMode;
                    
                    if (isWorkMode) {
                        timeLeft = WORK_TIME;
                        modeDisplay.textContent = '專注模式';
                    } else {
                        // 剛結束專注，進入休息模式：判斷是否達標以啟動「長休息」
                        const dayCount = parseInt(localStorage.getItem('completedPomodoros') || '0');
                        if (dayCount >= DAILY_TARGET) {
                            timeLeft = LONG_BREAK_TIME;
                            modeDisplay.textContent = '長休息模式';
                            console.log(`Daily goal reached (${dayCount}/${DAILY_TARGET}), switching to Long Break.`);
                        } else {
                            timeLeft = BREAK_TIME;
                            modeDisplay.textContent = '休息模式';
                        }
                    }
                    
                    updateDisplay();
                    mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
                    isRunning = false;
                    playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
                    mainActionBtn.style.backgroundColor = '';
                    
                    updateSidebarStatus(false);
                    const finishMsg = isWorkMode ? '休息結束！開始專注！' : (modeDisplay.textContent === '長休息模式' ? '恭喜達成今日目標！享受長休息吧！' : '專注完成！休息一下！');
                    alert(finishMsg);
                }
            }, 1000);
            mainActionBtn.textContent = '暫停';
            mainActionBtn.style.backgroundColor = '#ef4444'; // Red color for stop/pause
            playBtn.innerHTML = '<i class="fa-solid fa-pause"></i>';
        }
        isRunning = !isRunning;
    }

    function resetTimer() {
        // 如果在重置前正在計時且為專注模式，確保當下進度已存檔（記錄倒數時間）
        if (isRunning && isWorkMode) {
            const todayStr = new Date().toDateString();
            let total = parseInt(localStorage.getItem('totalFocusSeconds') || '0');
            // 這裡不增加 total，因為 setInterval 已經在每秒增加它了
            // 但如果需要更精確的「中斷點」記錄，未來可以在此擴充
            localStorage.setItem('totalFocusSeconds', total.toString());
            localStorage.setItem('focus_history_' + todayStr, total.toString());
        }

        clearInterval(timerInterval);
        isRunning = false;
        
        // 強制回到起始專注狀態
        sessionStorage.removeItem('pomodoroTimeLeft');
        sessionStorage.removeItem('pomodoroIsWorkMode');
        
        isWorkMode = true; 
        timeLeft = WORK_TIME;
        
        // 確保 UI 即時回應為 100% 進度與正確文字
        if (circle) circle.style.strokeDashoffset = 0; 
        updateDisplay();
        updateTimerUI();
        
        if (mainActionBtn) {
            mainActionBtn.textContent = '開始專注';
            mainActionBtn.style.backgroundColor = ''; // 回復 CSS 預設的綠色
        }
        if (modeDisplay) {
            modeDisplay.textContent = '專注模式';
        }
        if (playBtn) {
            playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
        }
        updateSidebarStatus(false);
    }

    // Event Listeners
    if (mainActionBtn) mainActionBtn.addEventListener('click', toggleTimer);
    if (playBtn) playBtn.addEventListener('click', toggleTimer);
    if (resetBtn) resetBtn.addEventListener('click', () => {
        // 重置動畫
        resetBtn.style.transform = 'rotate(360deg)';
        resetBtn.style.transition = 'transform 0.5s ease-in-out';
        setTimeout(() => {
            resetBtn.style.transform = '';
            resetBtn.style.transition = '';
        }, 500);
        resetTimer();
    });

    function checkAndResetStats() {
        const now = new Date();
        const todayKey = now.toDateString();
        const weekKey = getWeekKey(now);
        const monthKey = getMonthKey(now);

        // 今日
        if (localStorage.getItem('pomodoroCountDate') !== todayKey) {
            localStorage.setItem('pomodoroCountDate', todayKey);
            localStorage.setItem('completedPomodoros', '0');
        }

        // 本週
        if (localStorage.getItem('pomodoroWeekKey') !== weekKey) {
            localStorage.setItem('pomodoroWeekKey', weekKey);
            localStorage.setItem('completedPomodorosWeek', '0');
        }

        // 本月
        if (localStorage.getItem('pomodoroMonthKey') !== monthKey) {
            localStorage.setItem('pomodoroMonthKey', monthKey);
            localStorage.setItem('completedPomodorosMonth', '0');
        }
        
        syncConsoleStats();
    }

    // 初始化與定期檢查是否跨期
    checkAndResetStats();
    setInterval(checkAndResetStats, 60000); // 每分鐘檢查一次，確保掛機跨日也能重置

    // 初始化顯示
    updateDisplay();

    // 同步番茄鐘頁面的「今日 / 本週 / 本月完成」統計顯示
    syncConsoleStats();
    
    // 初始化專注度 UI 為 0%
    syncConcentrationUI(0);
    
    // 如果時間已經有被扣減過（非完整區間時間），代表它目前處於中途暫停狀態
    const currentTotalTime = isWorkMode ? WORK_TIME : BREAK_TIME;
    if (timeLeft < currentTotalTime && timeLeft > 0) {
        mainActionBtn.textContent = isWorkMode ? '繼續專注' : '繼續休息';
        mainActionBtn.style.backgroundColor = '#f59e0b';
        modeDisplay.textContent = isWorkMode ? '專注模式' : '休息模式';
    } else {
        mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
        modeDisplay.textContent = isWorkMode ? '專注模式' : '休息模式';
    }
    
    // 預設進入此頁面時計時器為停止狀態
    updateSidebarStatus(false);

    function applyUpdatedPomodoroSettings() {
        console.log('Detected settings update, resetting timer to new durations...');
        loadDurationsFromSettings();
        resetTimer();
    }

    // 監聽設定頁存檔後的 localStorage 更新：跨分頁時觸發
    window.addEventListener('storage', (event) => {
        if (!event || !event.key) return;
        const keysToWatch = new Set([
            'pomodoroWorkMinutes',
            'pomodoroShortBreakMinutes',
            'pomodoroLongBreakMinutes',
            'pomodoroDailyTarget',
            'pomodoroSettingsUpdatedAt',
        ]);

        if (!keysToWatch.has(event.key)) return;
        applyUpdatedPomodoroSettings();
    });

    // BroadcastChannel：file:// 情境下更可靠的跨頁即時通知
    try {
        const channel = new BroadcastChannel('smart-pomodoro-settings');
        channel.addEventListener('message', (event) => {
            const msg = event && event.data;
            if (!msg || msg.type !== 'pomodoro-settings-updated') return;
            applyUpdatedPomodoroSettings();
        });
    } catch (e) {
        // ignore
    }

    // Fallback：輪詢檢查設定是否更新（確保一定會同步到）
    let lastSettingsUpdatedAt = localStorage.getItem('pomodoroSettingsUpdatedAt') || '';
    setInterval(() => {
        const current = localStorage.getItem('pomodoroSettingsUpdatedAt') || '';
        if (current && current !== lastSettingsUpdatedAt) {
            lastSettingsUpdatedAt = current;
            applyUpdatedPomodoroSettings();
        }
    }, 500);
});
