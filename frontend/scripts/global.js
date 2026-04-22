// global.js - 處理跨頁面共用的全域狀態邏輯（如：使用者資料持久化、主題切換）
document.addEventListener('DOMContentLoaded', () => {
    /* 
    const token = localStorage.getItem('smartPomodoroToken');
    if (!token) {
        localStorage.removeItem('smartPomodoroUser');
        localStorage.removeItem('smartPomodoroTokenExpiry');
        localStorage.removeItem('smartPomodoroName');
        localStorage.removeItem('smartPomodoroAvatar');
        window.location.replace('/login');
        return;
    }
    */

    // --- 主題切換邏輯 ---
    function applyTheme(mode) {
        const body = document.body;
        
        // 判定最終應顯示的主題 (light/dark)
        let resolvedTheme = mode;
        
        if (mode === 'auto') {
            // 1. 優先判斷瀏覽器/系統偏好
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            if (prefersDark) {
                resolvedTheme = 'dark';
            } else {
                // 2. 瀏覽器無偏好或為淺色時，判斷時間 (06:00 - 18:00 為淺色)
                const now = new Date();
                const hours = now.getHours();
                if (hours < 6 || hours >= 18) {
                    resolvedTheme = 'dark';
                } else {
                    resolvedTheme = 'light';
                }
            }
        }
        
        if (resolvedTheme === 'dark') {
            body.classList.add('dark-theme');
        } else {
            body.classList.remove('dark-theme');
        }
        
        console.log(`[Theme] Applied ${resolvedTheme} mode (Selection: ${mode})`);
    }

    // 暴露給全域，方便 settings.js 即時呼叫
    window.syncAppTheme = applyTheme;

    function initTheme() {
        const savedTheme = localStorage.getItem('appTheme') || 'light';
        applyTheme(savedTheme);
        
        // 如果是跟隨系統，則設置定時器每分鐘檢查一次，並監聽瀏覽器主題變更
        if (savedTheme === 'auto') {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
                if (localStorage.getItem('appTheme') === 'auto') applyTheme('auto');
            });
        }
    }

    // 初始化主題
    initTheme();

    // 每分鐘檢查一次（針對跟隨系統模式的時間切換）
    setInterval(() => {
        const currentMode = localStorage.getItem('appTheme') || 'light';
        if (currentMode === 'auto') {
            applyTheme('auto');
        }
    }, 60000);

    // --- 其他全域邏輯 ---
    // 0. 檢查 Token 是否過期 (由 api.js 提供)
    if (typeof window.checkTokenExpiry === 'function') {
        window.checkTokenExpiry();
    }

    // 1. 從瀏覽器本機儲存 (LocalStorage) 讀取資料
    // 優先使用後端回傳的 smartPomodoroUser
    const savedUserJson = localStorage.getItem('smartPomodoroUser');
    let userData = {};
    if (savedUserJson) {
        try {
            userData = JSON.parse(savedUserJson);
        } catch (e) {
            console.error("解析使用者資料失敗", e);
        }
    }

    const savedName = userData.username || "";
    const savedAvatar = userData.profile_picture || "";

    // 2. 尋找側邊選單的元素
    const sidebarName = document.querySelector('.sidebar .user-name');
    const sidebarAvatar = document.querySelector('.sidebar .avatar');
    const sidebarStatus = document.querySelector('.sidebar .user-status');

    // 3. 若有存檔紀錄，則覆蓋設計稿預設值
    if (savedName && sidebarName) {
        sidebarName.textContent = savedName;
    }
    if (savedAvatar && sidebarAvatar) {
        sidebarAvatar.src = savedAvatar;
    }

    // 3.5 同步專注狀態 (預設休息模式)
    const savedStatusText = localStorage.getItem('pomodoroStatusText') || '休息模式中';
    const savedStatusColor = localStorage.getItem('pomodoroStatusColor') || '#9ca3af';
    if (sidebarStatus) {
        sidebarStatus.innerHTML = `<span class="status-dot" style="background-color: ${savedStatusColor}"></span> ${savedStatusText}`;
    }

    // 3.8 同步儀表板數據的函式
    function syncDashboardStats() {
        const dashboardTodayTime = document.getElementById('dashboard-today-time');
        const dashboardPomodoroCount = document.getElementById('dashboard-pomodoro-count');
        const dashboardPomodoroBar = document.getElementById('dashboard-pomodoro-bar');

        const todayStr = new Date().toDateString();

        // 處理今日專注時間
        if (dashboardTodayTime) {
            const savedDate = localStorage.getItem('totalFocusDate');
            if (savedDate !== todayStr) {
                localStorage.setItem('totalFocusSeconds', '0');
                localStorage.setItem('totalFocusDate', todayStr);
            }
            let totalSeconds = parseInt(localStorage.getItem('totalFocusSeconds') || '0');
            let hours = Math.floor(totalSeconds / 3600);
            let minutes = Math.floor((totalSeconds % 3600) / 60);
            dashboardTodayTime.textContent = `${hours}h ${minutes}m`;
        }

        // 處理番茄鐘進度
        if (dashboardPomodoroCount && dashboardPomodoroBar) {
            const savedCountDate = localStorage.getItem('pomodoroCountDate');
            if (savedCountDate !== todayStr) {
                localStorage.setItem('completedPomodoros', '0');
                localStorage.setItem('pomodoroCountDate', todayStr);
            }
            let count = parseInt(localStorage.getItem('completedPomodoros') || '0');
            const savedTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');
            let target = isNaN(savedTarget) || savedTarget <= 0 ? 8 : savedTarget;
            
            dashboardPomodoroCount.textContent = `${count}/${target}`;
            let percent = (count / target) * 100;
            if (percent > 100) percent = 100;
            dashboardPomodoroBar.style.width = `${percent}%`;

            // 同步小字部分的目標數
            const dashboardTargetText = document.getElementById('dashboard-target-text');
            if (dashboardTargetText) {
                dashboardTargetText.textContent = `今日目標：${target} 顆番茄鐘`;
            }
        }
    }

    // 初始化執行一次
    syncDashboardStats();

    // 4. 如果目前人在設定頁面 (settings.html)，連帶把右側表單的預設值也刷新
    if (window.location.pathname.includes('settings.html')) {
        const settingNameInput = document.getElementById('setting-name');
        const settingAvatarPreview = document.getElementById('setting-avatar-preview');
        
        if (savedName && settingNameInput) {
            settingNameInput.value = savedName;
        }
        if (savedAvatar && settingAvatarPreview) {
            settingAvatarPreview.src = savedAvatar;
        }
    }
    
    // 5. 跨頁面狀態同步監聽
    window.addEventListener('storage', (event) => {
        if (!event || !event.key) return;
        // 如果是設定更新、頭像更新或名稱更新，儀表板都需要同步
        const themeToSync = localStorage.getItem('appTheme') || 'light';
        if (event.key === 'appTheme') {
            applyTheme(themeToSync);
        }
        
        const keysToSync = ['pomodoroDailyTarget', 'smartPomodoroUser', 'totalFocusSeconds', 'completedPomodoros'];
        if (keysToSync.includes(event.key)) {
            location.reload(); // 儀表板通常涉及多個元素，重新整理是最穩健的同步方式
        }
    });

    try {
        const channel = new BroadcastChannel('smart-pomodoro-settings');
        channel.addEventListener('message', (event) => {
            const msg = event && event.data;
            if (!msg) return;
            if (msg.type === 'pomodoro-settings-updated') {
                syncDashboardStats(); // 靜態更新數據
            }
        });
    } catch (e) {
        // ignore
    }
});
