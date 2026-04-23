import { useEffect, useState } from "react";
import PageHeader from "../components/PageHeader.jsx";
import { fileApi } from "../services/fileApi.js";
import { userApi } from "../services/userApi.js";
import { useAuth } from "../state/AuthContext.jsx";
import { useLanguage } from "../state/LanguageContext.jsx";

export default function SettingsPage() {
  const { user, setUser, logout } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const [profile, setProfile] = useState(() => ({
    username: user?.username || "",
    email: user?.email || "",
    avatar: user?.profile_picture || "",
  }));
  const [isProfileLoading, setIsProfileLoading] = useState(Boolean(user?.user_id));
  const [avatarFile, setAvatarFile] = useState(null);
  const [message, setMessage] = useState("");
  const [settings, setSettings] = useState(() => ({
    focus: localStorage.getItem("pomodoroWorkMinutes") || "25",
    shortBreak: localStorage.getItem("pomodoroShortBreakMinutes") || "5",
    longBreak: localStorage.getItem("pomodoroLongBreakMinutes") || "15",
    dailyTarget: localStorage.getItem("pomodoroDailyTarget") || "8",
    theme: localStorage.getItem("appTheme") || "light",
  }));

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
          avatar: data.profile_picture || "",
        });
      } catch (error) {
        setMessage(error.message || t("profileLoadError"));
      } finally {
        setIsProfileLoading(false);
      }
    }
    loadProfile();
  }, [setUser, user?.user_id]);

  function handleAvatarChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    setAvatarFile(file);
    setProfile((current) => ({ ...current, avatar: URL.createObjectURL(file) }));
  }

  async function saveProfile() {
    if (!user?.user_id) return;
    try {
      let avatarId = null;
      if (avatarFile) {
        const upload = await fileApi.uploadImages(avatarFile);
        avatarId = upload?.images_pk?.[0] || null;
      }

      const payload = {
        username: profile.username,
        email: profile.email,
      };
      if (avatarId) payload.profile_picture_id = avatarId;

      const updated = await userApi.update(user.user_id, payload);
      setUser(updated);
      localStorage.setItem("smartPomodoroUser", JSON.stringify(updated));
      setMessage(t("save"));
    } catch (error) {
      setMessage(error.message || t("saveError"));
    }
  }

  function savePomodoroSettings() {
    localStorage.setItem("pomodoroWorkMinutes", settings.focus);
    localStorage.setItem("pomodoroShortBreakMinutes", settings.shortBreak);
    localStorage.setItem("pomodoroLongBreakMinutes", settings.longBreak);
    localStorage.setItem("pomodoroDailyTarget", settings.dailyTarget);
    localStorage.setItem("appTheme", settings.theme);
    localStorage.setItem("pomodoroSettingsUpdatedAt", Date.now().toString());
    setMessage(t("save"));
  }

  async function deleteAccount() {
    if (!user?.user_id || !window.confirm(t("confirmDeleteAccount"))) return;
    try {
      await userApi.delete(user.user_id);
      await logout();
      window.location.href = "/login";
    } catch (error) {
      setMessage(error.message || t("deleteAccountError"));
    }
  }

  return (
    <>
      <PageHeader title={t("settings")} subtitle={t("historySubtitle")} />
      {message && <p className="react-inline-message">{message}</p>}

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-regular fa-user" /> {t("profile")}</h3>
        {isProfileLoading ? (
          <p className="settings-hint">{t("loading")}</p>
        ) : (
          <>
            <div className="settings-profile-row">
              {profile.avatar ? (
                <img src={profile.avatar} alt="User Avatar" className="settings-avatar" />
              ) : (
                <div className="settings-avatar settings-avatar-placeholder">
                  <i className="fa-regular fa-user" />
                </div>
              )}
              <div className="settings-profile-actions">
                <label className="settings-btn-outline">
                  {t("changeAvatar")}
                  <input type="file" accept="image/png, image/jpeg" hidden onChange={handleAvatarChange} />
                </label>
                <p className="settings-hint">{t("avatarHint")}</p>
              </div>
            </div>
            <div className="settings-form-row">
              <div className="form-group flex-1">
                <label>{t("displayName")}</label>
                <input className="settings-input" value={profile.username} onChange={(event) => setProfile({ ...profile, username: event.target.value })} />
              </div>
              <div className="form-group flex-1">
                <label>{t("email")}</label>
                <input className="settings-input" type="email" value={profile.email} onChange={(event) => setProfile({ ...profile, email: event.target.value })} />
              </div>
            </div>
            <button className="settings-btn-save" type="button" onClick={saveProfile}>{t("save")}</button>
          </>
        )}
      </div>

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-regular fa-clock" /> {t("pomodoroSettings")}</h3>
        <div className="settings-form-row pt-16">
          <div className="form-group flex-1"><label>{t("focusTime")}</label><input className="settings-input" type="number" min="1" value={settings.focus} onChange={(event) => setSettings({ ...settings, focus: event.target.value })} /></div>
          <div className="form-group flex-1"><label>{t("shortBreak")}</label><input className="settings-input" type="number" min="1" value={settings.shortBreak} onChange={(event) => setSettings({ ...settings, shortBreak: event.target.value })} /></div>
          <div className="form-group flex-1"><label>{t("longBreak")}</label><input className="settings-input" type="number" min="1" value={settings.longBreak} onChange={(event) => setSettings({ ...settings, longBreak: event.target.value })} /></div>
        </div>
        <div className="form-group react-narrow-field"><label>{t("dailyTarget")}</label><input className="settings-input" type="number" min="1" value={settings.dailyTarget} onChange={(event) => setSettings({ ...settings, dailyTarget: event.target.value })} /></div>
        <button className="settings-btn-save mt-24" type="button" onClick={savePomodoroSettings}>{t("save")}</button>
      </div>

      <div className="card settings-card mb-24">
        <h3 className="settings-card-title"><i className="fa-solid fa-palette" style={{ color: "#6b7280", marginRight: "8px" }} /> {t("appearance")}</h3>
        <div className="form-group mt-16 mb-16">
          <label>{t("theme")}</label>
          <select 
            className="settings-input" 
            value={settings.theme} 
            onChange={(event) => {
              const newTheme = event.target.value;
              setSettings({ ...settings, theme: newTheme });
              localStorage.setItem("appTheme", newTheme);
              if (newTheme === "dark") document.body.classList.add("dark-theme");
              else if (newTheme === "light") document.body.classList.remove("dark-theme");
              else document.body.classList.toggle("dark-theme", window.matchMedia("(prefers-color-scheme: dark)").matches);
            }}
          >
            <option value="light">{t("lightMode")}</option>
            <option value="dark">{t("darkMode")}</option>
            <option value="auto">{t("autoMode")}</option>
          </select>
        </div>
        <div className="form-group">
          <label>{t("language")}</label>
          <select 
            className="settings-input" 
            value={lang} 
            onChange={(e) => setLang(e.target.value)}
          >
            <option value="zh">繁體中文</option>
            <option value="en">English</option>
          </select>
        </div>
      </div>

      <div className="card settings-card mb-32">
        <h3 className="settings-card-title"><i className="fa-solid fa-lock" /> {t("deleteAccount")}</h3>
        <button className="settings-btn-action action-danger mt-8" type="button" onClick={deleteAccount}>{t("deleteAccount")}</button>
      </div>
    </>
  );
}
