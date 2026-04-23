// global.js - 靜態 Demo 版 (隔離 API)
document.addEventListener('DOMContentLoaded', () => {
    
    // --- 0. 靜態模擬 API (隔離後端) ---
    window.apiFetch = async (url, options = {}) => {
        console.log(`[Demo API Mock] Request to: ${url}`);
        
        // 模擬延遲
        await new Promise(resolve => setTimeout(resolve, 300));

        if (url.includes('/pomodoros/')) {
            // 生成隨機歷史數據
            const results = [];
            const now = new Date();
            for (let i = 0; i < 30; i++) {
                const d = new Date();
                d.setDate(now.getDate() - i);
                const count = Math.floor(Math.random() * 5) + 1;
                for (let j = 0; j < count; j++) {
                    const st = new Date(d);
                    st.setHours(9 + Math.floor(Math.random() * 12), Math.floor(Math.random() * 60));
                    results.push({
                        start_time: st.toISOString(),
                        duration: 25 * 60
                    });
                }
            }
            return results;
        }

        if (url.includes('/devices/broadcast/')) {
            return { is_broadcasting: localStorage.getItem('demo_broadcasting') === 'true' };
        }

        if (url.includes('/devices/')) {
            return [{
                id: "ESP32-9A4B",
                device_name: "工作桌 ESP32 番茄鐘",
                device_type: "ESP32 Pomodoro",
                is_online: true,
                is_active: true
            }];
        }

        return {};
    };

    // --- 1. 主題切換邏輯 ---
    function applyTheme(mode) {
        const body = document.body;
        let resolvedTheme = mode;
        if (mode === 'auto') {
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            if (prefersDark) {
                resolvedTheme = 'dark';
            } else {
                const now = new Date();
                const hours = now.getHours();
                resolvedTheme = (hours < 6 || hours >= 18) ? 'dark' : 'light';
            }
        }
        
        if (resolvedTheme === 'dark') {
            body.classList.add('dark-theme');
        } else {
            body.classList.remove('dark-theme');
        }
    }
    window.syncAppTheme = applyTheme;

    function initTheme() {
        const savedTheme = localStorage.getItem('appTheme') || 'light';
        applyTheme(savedTheme);
    }
    initTheme();

    // --- 2. 側邊欄資料同步 (使用靜態資料) ---
    function syncSidebar() {
        const sidebarName = document.querySelector('.sidebar .user-name');
        const sidebarAvatar = document.querySelector('.sidebar .avatar');
        const sidebarStatus = document.querySelector('.sidebar .user-status');

        if (sidebarName) sidebarName.textContent = "王小明 (Demo)";
        if (sidebarAvatar) sidebarAvatar.src = "https://i.pravatar.cc/150?img=47";
        
        const savedStatusText = localStorage.getItem('pomodoroStatusText') || '休息模式中';
        const savedStatusColor = localStorage.getItem('pomodoroStatusColor') || '#9ca3af';
        if (sidebarStatus) {
            sidebarStatus.innerHTML = `<span class="status-dot" style="background-color: ${savedStatusColor}"></span> ${savedStatusText}`;
        }
    }

    // --- 3. 數據同步 ---
    function syncDashboardStats() {
        const dashboardTodayTime = document.getElementById('dashboard-today-time');
        const dashboardPomodoroCount = document.getElementById('dashboard-pomodoro-count');
        const dashboardPomodoroBar = document.getElementById('dashboard-pomodoro-bar');
        const dashboardDeviceCount = document.getElementById('dashboard-device-count');

        if (dashboardTodayTime) dashboardTodayTime.textContent = "4h 25m";
        if (dashboardPomodoroCount) dashboardPomodoroCount.textContent = "5/8";
        if (dashboardPomodoroBar) dashboardPomodoroBar.style.width = "62.5%";
        if (dashboardDeviceCount) dashboardDeviceCount.textContent = "1";
    }

    syncSidebar();
    syncDashboardStats();

    // 監聽本地儲存變更 (主題等)
    window.addEventListener('storage', (event) => {
        if (event.key === 'appTheme') {
            applyTheme(localStorage.getItem('appTheme') || 'light');
        }
    });
});
