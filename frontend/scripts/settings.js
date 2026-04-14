document.addEventListener('DOMContentLoaded', () => {
    
    // 選取 DOM 元素
    const avatarPreviewElement = document.getElementById('setting-avatar-preview');
    const nameInput = document.getElementById('setting-name');
    const saveProfileBtn = document.getElementById('save-profile-btn');
    const avatarUploadBtn = document.getElementById('avatar-upload-btn');
    const avatarFileInput = document.getElementById('avatar-file-input');

    // 番茄鐘設定相關元素
    const focusMinutesInput = document.getElementById('setting-focus-minutes');
    const shortBreakInput = document.getElementById('setting-short-break-minutes');
    const longBreakInput = document.getElementById('setting-long-break-minutes');
    const dailyTargetInput = document.getElementById('setting-daily-target');
    const savePomodoroBtn = document.getElementById('save-pomodoro-btn');

    // 外觀設定
    const themeSelect = document.getElementById('theme-select');

    // 選取側邊欄需要關聯變動的元素
    const sidebarAvatar = document.querySelector('.sidebar .avatar');
    const sidebarName = document.querySelector('.sidebar .user-name');

    // 保存當前被選取的圖片 Data URL
    let currentAvatarDataUrl = null;

    // 觸發隱藏的檔案上傳
    avatarUploadBtn.addEventListener('click', () => {
        avatarFileInput.click();
    });

    // 讀取圖片並預覽
    avatarFileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            // 檢查檔案類型
            if (!file.type.match('image.*')) {
                alert('請上傳 JPG 或 PNG 圖片格式！');
                return;
            }

            const reader = new FileReader();
            reader.onload = (event) => {
                currentAvatarDataUrl = event.target.result;
                // 即刻預覽於設定頁面
                avatarPreviewElement.src = currentAvatarDataUrl;
            };
            reader.readAsDataURL(file);
        }
    });

    // 初始化：從 localStorage 載入已儲存的番茄鐘設定
    if (focusMinutesInput) {
        const savedFocus = parseInt(localStorage.getItem('pomodoroWorkMinutes') || '25');
        focusMinutesInput.value = isNaN(savedFocus) || savedFocus <= 0 ? 25 : savedFocus;
    }
    if (shortBreakInput) {
        const savedShort = parseInt(localStorage.getItem('pomodoroShortBreakMinutes') || '5');
        shortBreakInput.value = isNaN(savedShort) || savedShort <= 0 ? 5 : savedShort;
    }
    if (longBreakInput) {
        const savedLong = parseInt(localStorage.getItem('pomodoroLongBreakMinutes') || '15');
        longBreakInput.value = isNaN(savedLong) || savedLong <= 0 ? 15 : savedLong;
    }
    if (dailyTargetInput) {
        const savedTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');
        dailyTargetInput.value = isNaN(savedTarget) || savedTarget <= 0 ? 8 : savedTarget;
    }
    if (themeSelect) {
        themeSelect.value = localStorage.getItem('appTheme') || 'light';
    }

    // 點擊「儲存變更」時，連動更新左側菜單列
    saveProfileBtn.addEventListener('click', () => {
        const newName = nameInput.value.trim();
        
        if (!newName) {
            alert('名稱不能為空！');
            return;
        }

        // 把設定的新值賦予側邊欄（選單）
        sidebarName.textContent = newName;
        localStorage.setItem('smartPomodoroName', newName); // 寫入快取
        
        if (currentAvatarDataUrl) {
            sidebarAvatar.src = currentAvatarDataUrl;
            localStorage.setItem('smartPomodoroAvatar', currentAvatarDataUrl); // 寫入快取
        }

        // 按鈕視覺動畫回饋
        const originalText = saveProfileBtn.textContent;
        const originalBg = saveProfileBtn.style.backgroundColor;
        
        saveProfileBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
        saveProfileBtn.style.backgroundColor = '#047857'; // 變成稍深的成功綠色
        
        setTimeout(() => {
            saveProfileBtn.textContent = originalText;
            saveProfileBtn.style.backgroundColor = originalBg;
        }, 2000);
    });

    // 儲存番茄鐘設定（專注 / 休息時間 & 每日目標）
    if (savePomodoroBtn) {
        savePomodoroBtn.addEventListener('click', () => {
            const focusVal = parseInt(focusMinutesInput.value || '0');
            const shortVal = parseInt(shortBreakInput.value || '0');
            const longVal = parseInt(longBreakInput.value || '0');
            const targetVal = parseInt(dailyTargetInput.value || '0');

            if (isNaN(focusVal) || focusVal <= 0 ||
                isNaN(shortVal) || shortVal <= 0 ||
                isNaN(longVal) || longVal <= 0 ||
                isNaN(targetVal) || targetVal <= 0) {
                alert('請輸入大於 0 的分鐘數與每日目標。');
                return;
            }

            localStorage.setItem('pomodoroWorkMinutes', focusVal.toString());
            localStorage.setItem('pomodoroShortBreakMinutes', shortVal.toString());
            localStorage.setItem('pomodoroLongBreakMinutes', longVal.toString());
            localStorage.setItem('pomodoroDailyTarget', targetVal.toString());
            // 用時間戳強制觸發其他分頁（例如 console.html）即時更新
            const updatedAt = Date.now().toString();
            localStorage.setItem('pomodoroSettingsUpdatedAt', updatedAt);

            // 以 BroadcastChannel 主動通知其他分頁（file:// 環境下比 storage event 更可靠）
            try {
                const channel = new BroadcastChannel('smart-pomodoro-settings');
                channel.postMessage({
                    type: 'pomodoro-settings-updated',
                    updatedAt,
                    workMinutes: focusVal,
                    shortBreakMinutes: shortVal,
                    longBreakMinutes: longVal,
                    dailyTarget: targetVal,
                });
                channel.close();
            } catch (e) {
                // ignore: 某些瀏覽器或環境可能不支援 BroadcastChannel
            }

            const originalText = savePomodoroBtn.textContent;
            const originalBg = savePomodoroBtn.style.backgroundColor;

            savePomodoroBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
            savePomodoroBtn.style.backgroundColor = '#047857';

            setTimeout(() => {
                savePomodoroBtn.textContent = originalText;
                savePomodoroBtn.style.backgroundColor = originalBg;
            }, 2000);
        });
    }

    // 主題切換監聽
    if (themeSelect) {
        themeSelect.addEventListener('change', () => {
            const newTheme = themeSelect.value;
            localStorage.setItem('appTheme', newTheme);
            
            // 立即觸發本頁主題切換 (global.js 已經暴露了 syncAppTheme)
            if (window.syncAppTheme) {
                window.syncAppTheme(newTheme);
            }
        });
    }

});
