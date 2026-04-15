/**
 * settings.js - 管理個人資料與應用程式設定
 * 已對接後端 API: /accounts/users/<id>/, /filesmanage/images/
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // 選取 DOM 元素
    const avatarPreviewElement = document.getElementById('setting-avatar-preview');
    const nameInput = document.getElementById('setting-name');
    const emailInput = document.getElementById('setting-email');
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

    // 保存當前被選取的圖片 File 或已上傳的 ID
    let selectedAvatarFile = null;
    let currentUser = null;

    // 1. 初始化：載入使用者資料
    async function loadUserProfile() {
        const userJson = localStorage.getItem('smartPomodoroUser');
        if (!userJson) return;

        currentUser = JSON.parse(userJson);
        const userId = currentUser.user_id;

        try {
            // 從後端拉取最新資料
            const data = await window.apiFetch(`/accounts/users/${userId}/`);
            if (data) {
                currentUser = data;
                localStorage.setItem('smartPomodoroUser', JSON.stringify(data));
                
                // 渲染 UI
                if (nameInput) nameInput.value = data.username || "";
                if (emailInput) emailInput.value = data.email || "";
                if (avatarPreviewElement && data.profile_picture) {
                    avatarPreviewElement.src = data.profile_picture;
                }
            }
        } catch (e) {
            console.error("載入使用者個人資料失敗", e);
        }
    }

    // 2. 處理圖片預覽
    avatarUploadBtn?.addEventListener('click', () => avatarFileInput?.click());

    avatarFileInput?.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            if (!file.type.match('image.*')) {
                alert('請上傳圖片格式！');
                return;
            }
            selectedAvatarFile = file;
            const reader = new FileReader();
            reader.onload = (event) => {
                if (avatarPreviewElement) avatarPreviewElement.src = event.target.result;
            };
            reader.readAsDataURL(file);
        }
    });

    // 3. 儲存個人資料 (包含頭像上傳)
    saveProfileBtn?.addEventListener('click', async () => {
        const newName = nameInput.value.trim();
        const newEmail = emailInput?.value.trim() || '';
        if (!newName) {
            alert('名稱不能為空！');
            return;
        }

        saveProfileBtn.disabled = true;
        const originalText = saveProfileBtn.textContent;
        saveProfileBtn.textContent = '儲存中...';

        try {
            let avatarId = null;

            // 如果有選取新圖片，先上傳
            if (selectedAvatarFile) {
                const formData = new FormData();
                formData.append('files', selectedAvatarFile);
                formData.append('purpose', 'USER_PROFILE');

                const uploadResult = await window.apiFetch('/filesmanage/images/', {
                    method: 'POST',
                    body: formData
                });

                if (uploadResult && uploadResult.images_pk && uploadResult.images_pk.length > 0) {
                    avatarId = uploadResult.images_pk[0];
                }
            }

            // 更新使用者資訊
            const updateBody = { username: newName, email: newEmail };
            if (avatarId) {
                updateBody.profile_picture_id = avatarId;
            }

            const updatedUser = await window.apiFetch(`/accounts/users/${currentUser.user_id}/`, {
                method: 'PUT',
                body: JSON.stringify(updateBody)
            });

            if (updatedUser) {
                localStorage.setItem('smartPomodoroUser', JSON.stringify(updatedUser));
                localStorage.setItem('smartPomodoroName', updatedUser.username);
                localStorage.setItem('smartPomodoroAvatar', updatedUser.profile_picture);
                
                saveProfileBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
                saveProfileBtn.style.backgroundColor = '#047857';
                
                setTimeout(() => {
                    saveProfileBtn.textContent = originalText;
                    saveProfileBtn.style.backgroundColor = '';
                    location.reload(); // 重新整理以反映側邊欄變更
                }, 1000);
            }
        } catch (e) {
            alert('儲存失敗: ' + e.message);
            saveProfileBtn.textContent = originalText;
        } finally {
            saveProfileBtn.disabled = false;
        }
    });

    // 4. 番茄鐘設定 (目前仍以 localStorage 為主，未來可接 /accounts/users/ 擴增欄位)
    function initPomodoroSettings() {
        if (focusMinutesInput) {
            const savedFocus = parseInt(localStorage.getItem('pomodoroWorkMinutes') || '25');
            focusMinutesInput.value = savedFocus;
        }
        if (shortBreakInput) {
            const savedShort = parseInt(localStorage.getItem('pomodoroShortBreakMinutes') || '5');
            shortBreakInput.value = savedShort;
        }
        if (longBreakInput) {
            const savedLong = parseInt(localStorage.getItem('pomodoroLongBreakMinutes') || '15');
            longBreakInput.value = savedLong;
        }
        if (dailyTargetInput) {
            const savedTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');
            dailyTargetInput.value = savedTarget;
        }
    }

    savePomodoroBtn?.addEventListener('click', () => {
        const focusVal = parseInt(focusMinutesInput.value || '0');
        const shortVal = parseInt(shortBreakInput.value || '0');
        const longVal = parseInt(longBreakInput.value || '0');
        const targetVal = parseInt(dailyTargetInput.value || '0');

        if (isNaN(focusVal) || focusVal <= 0 || isNaN(shortVal) || shortVal <= 0) {
            alert('請輸入有效的分鐘數。');
            return;
        }

        localStorage.setItem('pomodoroWorkMinutes', focusVal.toString());
        localStorage.setItem('pomodoroShortBreakMinutes', shortVal.toString());
        localStorage.setItem('pomodoroLongBreakMinutes', longVal.toString());
        localStorage.setItem('pomodoroDailyTarget', targetVal.toString());
        localStorage.setItem('pomodoroSettingsUpdatedAt', Date.now().toString());

        savePomodoroBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
        savePomodoroBtn.style.backgroundColor = '#047857';
        setTimeout(() => {
            savePomodoroBtn.textContent = '儲存設定';
            savePomodoroBtn.style.backgroundColor = '';
        }, 1500);
    });

    // 5. 主題切換
    if (themeSelect) {
        themeSelect.value = localStorage.getItem('appTheme') || 'light';
        themeSelect.addEventListener('change', () => {
            const newTheme = themeSelect.value;
            localStorage.setItem('appTheme', newTheme);
            if (window.syncAppTheme) window.syncAppTheme(newTheme);
        });
    }

    // 啟動
    loadUserProfile();
    initPomodoroSettings();
});
