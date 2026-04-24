import { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { getMediaUrl } from "../services/api.js";
import { useAuth } from "../state/AuthContext.jsx";

const navItems = [
  { to: "/dashboard", icon: "fa-border-all", label: "儀表板" },
  { to: "/session", icon: "fa-stopwatch", label: "番茄鐘" },
  { to: "/devices", icon: "fa-microchip", label: "裝置管理" },
  { to: "/history", icon: "fa-chart-line", label: "歷史與統計" },

  { to: "/settings", icon: "fa-gear", label: "個人設定" },
];

function readPomodoroStatus() {
  try {
    const status = JSON.parse(localStorage.getItem("pomodoroStatus") || "null");
    if (status?.text) return status;
  } catch {
    localStorage.removeItem("pomodoroStatus");
  }

  return { text: "待機中", color: "#9ca3af" };
}

export default function AppLayout() {
  const { user, logout } = useAuth();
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
              <img src={getMediaUrl(user.profile_picture)} alt="User Avatar" className="avatar" />
            ) : (
              <div className="avatar avatar-placeholder">
                <i className="fa-regular fa-user" />
              </div>
            )}
            <div className="user-info">
              <p className="user-name">{user?.username || user?.user_id || "使用者"}</p>
              <p className="user-status"><span className="status-dot" style={{ backgroundColor: pomodoroStatus.color }} /> {pomodoroStatus.text}</p>
            </div>
          </div>
        </NavLink>

        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <NavLink key={item.to} to={item.to} className={({ isActive }) => `nav-item${isActive ? " active" : ""}`}>
              <i className={`fa-solid ${item.icon}`} />
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <button className="auth-text-button sidebar-logout" type="button" onClick={handleLogout}>登出</button>
          <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
        </div>
      </aside>

      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}
