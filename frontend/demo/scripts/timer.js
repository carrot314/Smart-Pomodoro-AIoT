/**
 * timer.js - 番茄鐘計時邏輯 (靜態 Demo 版)
 */
document.addEventListener('DOMContentLoaded', () => {
    let WORK_TIME = 25 * 60;
    let BREAK_TIME = 5 * 60;
    let LONG_BREAK_TIME = 15 * 60;
    let DAILY_TARGET = 8;

    function loadDurationsFromSettings() {
        const savedWorkMinutes = parseInt(localStorage.getItem('pomodoroWorkMinutes') || '25');
        const savedBreakMinutes = parseInt(localStorage.getItem('pomodoroShortBreakMinutes') || '5');
        const savedLongBreakMinutes = parseInt(localStorage.getItem('pomodoroLongBreakMinutes') || '15');
        const savedDailyTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');

        WORK_TIME = savedWorkMinutes * 60;
        BREAK_TIME = savedBreakMinutes * 60;
        LONG_BREAK_TIME = savedLongBreakMinutes * 60;
        DAILY_TARGET = savedDailyTarget;
        
        updateTimerUI();
    }

    // 模擬裝置連線狀態
    function updateDeviceStatuses() {
        const pomodoroBadge = document.getElementById(`pomodoros-online-status`);
        const pomodoroDetail = document.getElementById(`pomodoros-online-detail`);
        if (pomodoroBadge && pomodoroDetail) {
            pomodoroBadge.textContent = '已連線';
            pomodoroBadge.className = 'badge badge-green';
            pomodoroDetail.textContent = `工作桌 ESP32 番茄鐘 (ID: ESP32-9A4B)`;
        }

        const camBadge = document.getElementById(`cam-online-status`);
        const camDetail = document.getElementById(`cam-online-detail`);
        if (camBadge && camDetail) {
            camBadge.textContent = '已連線';
            camBadge.className = 'badge badge-green';
            camDetail.textContent = `AI Vision 攝影機 (ID: CAM-7F22)`;
        }
    }

    function updateTimerUI() {
        const infoText = document.getElementById('timer-info-text');
        if (infoText) {
            const workMin = Math.floor(WORK_TIME / 60);
            const breakMin = Math.floor(BREAK_TIME / 60);
            const longBreakMin = Math.floor(LONG_BREAK_TIME / 60);
            infoText.textContent = `專注 ${workMin}m | 休息 ${breakMin}m | 長休 ${longBreakMin}m`;
        }
    }

    loadDurationsFromSettings();
    updateDeviceStatuses();

    let isRunning = false;
    let timerInterval = null;
    let isWorkMode = true;
    let timeLeft = WORK_TIME;

    const timeDisplay = document.getElementById('timeDisplay');
    const modeDisplay = document.getElementById('modeDisplay');
    const mainActionBtn = document.getElementById('mainActionBtn');
    const playBtn = document.getElementById('playBtn');
    const resetBtn = document.getElementById('resetBtn');

    const circle = document.querySelector('.progress-ring__circle');
    const radius = circle.r.baseVal.value;
    const circumference = radius * 2 * Math.PI;
    circle.style.strokeDasharray = `${circumference} ${circumference}`;
    circle.style.strokeDashoffset = 0;

    function setProgress(percent) {
        const offset = circumference - percent / 100 * circumference;
        circle.style.strokeDashoffset = offset;
    }

    function updateDisplay() {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;
        if (timeDisplay) timeDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        let totalTime = isWorkMode ? WORK_TIME : BREAK_TIME;
        let percent = (timeLeft / totalTime) * 100;
        setProgress(percent);
    }

    function toggleTimer() {
        if (isRunning) {
            clearInterval(timerInterval);
            if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '繼續專注' : '繼續休息';
            if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
        } else {
            timerInterval = setInterval(() => {
                if (timeLeft > 0) {
                    timeLeft--;
                    updateDisplay();
                } else {
                    clearInterval(timerInterval);
                    isWorkMode = !isWorkMode;
                    timeLeft = isWorkMode ? WORK_TIME : BREAK_TIME;
                    if (modeDisplay) modeDisplay.textContent = isWorkMode ? '專注模式' : '休息模式';
                    updateDisplay();
                    isRunning = false;
                    if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
                    if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
                    alert(isWorkMode ? '休息結束！' : '專注完成！');
                }
            }, 1000);
            if (mainActionBtn) mainActionBtn.textContent = '暫停';
            if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-pause"></i>';
        }
        isRunning = !isRunning;
    }

    if (mainActionBtn) mainActionBtn.addEventListener('click', toggleTimer);
    if (playBtn) playBtn.addEventListener('click', toggleTimer);
    if (resetBtn) resetBtn.addEventListener('click', () => {
        clearInterval(timerInterval);
        isRunning = false;
        timeLeft = isWorkMode ? WORK_TIME : BREAK_TIME;
        updateDisplay();
        if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
        if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
    });

    updateDisplay();
});
