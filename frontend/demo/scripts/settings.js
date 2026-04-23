/**
 * settings.js - 管理個人資料與應用程式設定 (靜態 Demo 版)
 */
document.addEventListener('DOMContentLoaded', () => {
    
    // 選取 DOM 元素
    const nameInput = document.getElementById('setting-name');
    const saveProfileBtn = document.getElementById('save-profile-btn');

    // 番茄鐘設定相關元素
    const focusMinutesInput = document.getElementById('setting-focus-minutes');
    const shortBreakInput = document.getElementById('setting-short-break-minutes');
    const longBreakInput = document.getElementById('setting-long-break-minutes');
    const dailyTargetInput = document.getElementById('setting-daily-target');
    const savePomodoroBtn = document.getElementById('save-pomodoro-btn');

    // 外觀設定
    const themeSelect = document.getElementById('theme-select');

    // 1. 初始化：載入靜態資料
    function loadProfile() {
        if (nameInput) nameInput.value = "王小明 (Demo)";
    }

    // 2. 儲存個人資料 (純 Demo 效果)
    saveProfileBtn?.addEventListener('click', () => {
        saveProfileBtn.textContent = '儲存中...';
        setTimeout(() => {
            saveProfileBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
            setTimeout(() => saveProfileBtn.textContent = '儲存個人資料', 1500);
        }, 1000);
    });

    // 3. 番茄鐘設定
    function initPomodoroSettings() {
        if (focusMinutesInput) focusMinutesInput.value = localStorage.getItem('pomodoroWorkMinutes') || '25';
        if (shortBreakInput) shortBreakInput.value = localStorage.getItem('pomodoroShortBreakMinutes') || '5';
        if (longBreakInput) longBreakInput.value = localStorage.getItem('pomodoroLongBreakMinutes') || '15';
        if (dailyTargetInput) dailyTargetInput.value = localStorage.getItem('pomodoroDailyTarget') || '8';
    }

    savePomodoroBtn?.addEventListener('click', () => {
        localStorage.setItem('pomodoroWorkMinutes', focusMinutesInput.value);
        localStorage.setItem('pomodoroShortBreakMinutes', shortBreakInput.value);
        localStorage.setItem('pomodoroLongBreakMinutes', longBreakInput.value);
        localStorage.setItem('pomodoroDailyTarget', dailyTargetInput.value);
        
        savePomodoroBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
        setTimeout(() => savePomodoroBtn.textContent = '儲存設定', 1500);
    });

    // 4. 主題切換
    if (themeSelect) {
        themeSelect.value = localStorage.getItem('appTheme') || 'light';
        themeSelect.addEventListener('change', () => {
            const newTheme = themeSelect.value;
            localStorage.setItem('appTheme', newTheme);
            if (window.syncAppTheme) window.syncAppTheme(newTheme);
        });
    }

    loadProfile();
    initPomodoroSettings();
});
