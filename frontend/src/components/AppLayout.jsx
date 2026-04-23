import { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../state/AuthContext.jsx";
import { useLanguage } from "../state/LanguageContext.jsx";

const navItems = [
  { to: "/dashboard", icon: "fa-border-all", key: "dashboard" },
  { to: "/session", icon: "fa-stopwatch", key: "pomodoro" },
  { to: "/devices", icon: "fa-microchip", key: "devices" },
  { to: "/history", icon: "fa-chart-line", key: "history" },
  { to: "/settings", icon: "fa-gear", key: "settings" },
];

function readPomodoroStatus() {
  try {
    const status = JSON.parse(localStorage.getItem("pomodoroStatus") || "null");
    if (status?.text) return status;
  } catch {
    localStorage.removeItem("pomodoroStatus");
  }

  return { text: "idleStatus", isKey: true, color: "#9ca3af" };
}

export default function AppLayout() {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();
  const [pomodoroStatus, setPomodoroStatus] = useState(readPomodoroStatus);

  useEffect(() => {
    function syncPomodoroStatus(event) {
      if (event?.detail?.text) {
        setPomodoroStatus(event.detail);
        return;
      }
      setPomodoroStatus(readPomodoroStatus());
    }

    window.addEventListener("pomodoro-status-change", syncPomodoroStatus);
    window.addEventListener("storage", syncPomodoroStatus);
    window.addEventListener("focus", syncPomodoroStatus);

    return () => {
      window.removeEventListener("pomodoro-status-change", syncPomodoroStatus);
      window.removeEventListener("storage", syncPomodoroStatus);
      window.removeEventListener("focus", syncPomodoroStatus);
    };
  }, []);

  async function handleLogout() {
    await logout();
    navigate("/login");
  }

  return (
    <div className="app-wrapper">
      <aside className="sidebar">
        <div className="sidebar-header">
          <div className="logo-icon"><i className="fa-solid fa-stopwatch" /></div>
          <div className="logo-text">
            <h1>Smart Pomodoro</h1>
            <p>AIoT Dashboard</p>
          </div>
        </div>

        <NavLink to="/settings" className="user-profile-link">
          <div className="user-profile">
            {user?.profile_picture ? (
              <img src={user.profile_picture} alt="User Avatar" className="avatar" />
            ) : (
              <div className="avatar avatar-placeholder">
                <i className="fa-regular fa-user" />
              </div>
            )}
            <div className="user-info">
              <p className="user-name">{user?.username || user?.user_id || "User"}</p>
              <p className="user-status"><span className="status-dot" style={{ backgroundColor: pomodoroStatus.color }} /> {pomodoroStatus.text}</p>
            </div>
          </div>
        </NavLink>

        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}>
              <i className={`fa-solid ${item.icon}`} />
              <span>{t(item.key)}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button className="auth-text-button sidebar-logout" type="button" onClick={handleLogout}>{t("logout")}</button>
          <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
        </div>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
