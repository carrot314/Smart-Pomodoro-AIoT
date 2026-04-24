import { useEffect, useRef, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { ToastContainer, useToast } from "../components/Toast.jsx";
import { getMediaUrl } from "../services/api.js";
import { fileApi } from "../services/fileApi.js";
import { pomodoroApi } from "../services/pomodoroApi.js";
import { userApi } from "../services/userApi.js";
import { useAuth } from "../state/AuthContext.jsx";
import { useTimer } from "../state/TimerContext.jsx";
import { applyTheme } from "../utils/theme.js";

export default function SettingsPage() {
  const { user, setUser, logout } = useAuth();
  const { loadSettings } = useTimer();
  const [profile, setProfile] = useState(() => ({
    username: user?.username || "",
    email: user?.email || "",
    avatar: getMediaUrl(user?.profile_picture) || "",
  }));
  const [isProfileLoading, setIsProfileLoading] = useState(Boolean(user?.user_id));
  const [avatarFile, setAvatarFile] = useState(null);
  const fileInputRef = useRef(null);
  const { show: showToast } = useToast();
  const [settings, setSettings] = useState(() => ({
    focus: localStorage.getItem("pomodoroWorkMinutes") || "25",
    shortBreak: localStorage.getItem("pomodoroShortBreakMinutes") || "5",
    longBreak: localStorage.getItem("pomodoroLongBreakMinutes") || "15",
    dailyTarget: localStorage.getItem("pomodoroDailyTarget") || "8",
    theme: localStorage.getItem("appTheme") || "light",
  }));
  const [isRebuilding, setIsRebuilding] = useState(false);

  useEffect(() => {
    async function loadProfile() {
      if (!user?.user_id) {
        setIsProfileLoading(false);
        return;
      }
      setIsProfileLoading(true);
      try {
        const data = await userApi.get(user.user_id);
        setUser(data);
        localStorage.setItem("smartPomodoroUser", JSON.stringify(data));
        setProfile({
          username: data.username || "",
          email: data.email || "",
          avatar: getMediaUrl(data.profile_picture) || "",
        });
      } catch (error) {
        showToast(error.message || "個人資料載入失敗", "error");
      } finally {
        setIsProfileLoading(false);
      }
    }
    loadProfile();
  }, [setUser, user?.user_id]);

  function handleAvatarChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    const checkUrl = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      URL.revokeObjectURL(checkUrl);
      if (img.width > 400 || img.height > 400) {
        showToast(`圖片尺寸 ${img.width}×${img.height}px 超過限制（最大 400×400px），請重新選擇。`, "error");
        if (fileInputRef.current) fileInputRef.current.value = "";
        return;
      }
      setAvatarFile(file);
      setProfile((current) => ({ ...current, avatar: URL.createObjectURL(file) }));
    };
    img.onerror = () => {
      URL.revokeObjectURL(checkUrl);
      showToast("圖片載入失敗，請選擇有效的圖片檔案。", "error");
      if (fileInputRef.current) fileInputRef.current.value = "";
    };
    img.src = checkUrl;
  }

  async function saveProfile() {
    if (!user?.user_id) return;

    if (!profile.username || !profile.username.trim()) {
      showToast("顯示名稱為必填", "error");
      return;
    }
    if (profile.username.length > 150) {
      showToast("顯示名稱最多 150 個字元", "error");
      return;
    }

    try {
      let avatarId = null;
      if (avatarFile) {
        const upload = await fileApi.uploadImages(avatarFile);
        avatarId = upload?.images_pk?.[0] || null;
      }

      const payload = {
        user_id: user.user_id,
        username: profile.username,
        email: profile.email,
      };
      if (avatarId) payload.profile_picture_id = avatarId;

      const updated = await userApi.update(user.user_id, payload);
      setUser(updated);
      localStorage.setItem("smartPomodoroUser", JSON.stringify(updated));
      showToast("個人資料已更新", "success");
    } catch (error) {
      showToast(error.message || "儲存失敗", "error");
    }
  }

  const handleThemeChange = (newTheme) => {
    setSettings((curr) => ({ ...curr, theme: newTheme }));
    applyTheme(newTheme);
    localStorage.setItem("appTheme", newTheme); // 立即存檔，防止重整後跳掉
  };

  function savePomodoroSettings() {
    localStorage.setItem("pomodoroWorkMinutes", settings.focus);
    localStorage.setItem("pomodoroShortBreakMinutes", settings.shortBreak);
    localStorage.setItem("pomodoroLongBreakMinutes", settings.longBreak);
    localStorage.setItem("pomodoroDailyTarget", settings.dailyTarget);
    localStorage.setItem("appTheme", settings.theme);
    localStorage.setItem("pomodoroSettingsUpdatedAt", Date.now().toString());
    
    // 同步到全域計時器設定
    loadSettings();
    showToast("番茄鐘設定已儲存", "success");
  }

  async function deleteAccount() {
    if (!user?.user_id || !window.confirm("確定要刪除帳號？")) return;
    try {
      await userApi.delete(user.user_id);
      await logout();
      window.location.href = "/login";
    } catch (error) {
      showToast(error.message || "刪除帳號失敗", "error");
    }
  }

  async function handleRebuildStats() {
    if (isRebuilding) return;
    if (!window.confirm("這將會根據您所有的歷史紀錄重新計算專注分鐘與連續天數，是否繼續？")) return;

    setIsRebuilding(true);
    try {
      const result = await pomodoroApi.rebuildStats();
      const count = result?.scanned_count ?? result?.count ?? 0;
      showToast(`統計數據已更新！共掃描了 ${count} 筆紀錄。`, "success");
    } catch (error) {
      showToast(error.message || "統計重算失敗", "error");
    } finally {
      setIsRebuilding(false);
    }
  }

  return (
    <>
      <PageHeader title="個人設定" subtitle="管理您的帳號與偏好設定" />

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-regular fa-user" /> 個人資料</h3>
        {isProfileLoading ? (
          <p className="settings-hint">個人資料載入中...</p>
        ) : (
          <>
            <div className="settings-profile-row">
              {profile.avatar ? (
                <img
                  src={profile.avatar}
                  alt="User Avatar"
                  className="settings-avatar"
                  title="點擊更換頭像"
                  style={{ cursor: "pointer" }}
                  onClick={() => fileInputRef.current?.click()}
                />
              ) : (
                <div
                  className="settings-avatar settings-avatar-placeholder"
                  title="點擊更換頭像"
                  style={{ cursor: "pointer" }}
                  onClick={() => fileInputRef.current?.click()}
                >
                  <i className="fa-regular fa-user" />
                </div>
              )}
              <div className="settings-profile-actions">
                <label className="settings-btn-outline">
                  更換頭像
                  <input ref={fileInputRef} type="file" accept="image/png, image/jpeg" hidden onChange={handleAvatarChange} />
                </label>
                <p className="settings-hint">支援 JPG、PNG 格式，建議尺寸 400x400px</p>
              </div>
            </div>
            <div className="settings-form-row">
              <div className="form-group flex-1">
                <label>顯示名稱</label>
                <input className="settings-input" value={profile.username} onChange={(event) => setProfile({ ...profile, username: event.target.value })} />
              </div>
              <div className="form-group flex-1">
                <label>電子郵件</label>
                <input className="settings-input" type="email" value={profile.email} onChange={(event) => setProfile({ ...profile, email: event.target.value })} />
              </div>
            </div>
            <button className="settings-btn-save" type="button" onClick={saveProfile}>儲存變更</button>
          </>
        )}
      </div>

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-regular fa-clock" /> 番茄鐘設定</h3>
        <div className="settings-form-row pt-16">
          <div className="form-group flex-1"><label>專注時間</label><input className="settings-input" type="number" min="1" value={settings.focus} onChange={(event) => setSettings({ ...settings, focus: event.target.value })} /></div>
          <div className="form-group flex-1"><label>短休息</label><input className="settings-input" type="number" min="1" value={settings.shortBreak} onChange={(event) => setSettings({ ...settings, shortBreak: event.target.value })} /></div>
          <div className="form-group flex-1"><label>長休息</label><input className="settings-input" type="number" min="1" value={settings.longBreak} onChange={(event) => setSettings({ ...settings, longBreak: event.target.value })} /></div>
        </div>
        <div className="form-group react-narrow-field"><label>每日目標</label><input className="settings-input" type="number" min="1" value={settings.dailyTarget} onChange={(event) => setSettings({ ...settings, dailyTarget: event.target.value })} /></div>
        <button className="settings-btn-save mt-24" type="button" onClick={savePomodoroSettings}>儲存番茄鐘設定</button>
      </div>

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-solid fa-palette" /> 外觀設定</h3>
        <div className="form-group">
          <label>主題模式</label>
          <select 
            className="settings-input" 
            value={settings.theme} 
            onChange={(event) => handleThemeChange(event.target.value)}
          >
            <option value="light">淺色</option>
            <option value="dark">深色</option>
          </select>
        </div>
      </div>

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-solid fa-database" /> 數據管理</h3>
        <p className="settings-hint mb-16">如果您的連續天數或總時間顯示異常，可以使用此功能嘗試修正。</p>
        <button 
          className="settings-btn-action" 
          type="button" 
          onClick={handleRebuildStats}
          disabled={isRebuilding}
        >
          {isRebuilding ? "正在重算..." : "重新計算生涯統計"}
        </button>
      </div>

      <div className="card settings-card mb-32">
        <h3 className="settings-card-title"><i className="fa-solid fa-lock" /> 隱私與安全</h3>
        <button className="settings-btn-action action-danger mt-8" type="button" onClick={deleteAccount}>刪除帳號</button>
      </div>
    </>
  );
}
