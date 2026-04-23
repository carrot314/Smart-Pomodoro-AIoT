import React from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { Clock, BarChart2, MonitorSmartphone, User, LogOut } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { authApi } from '../api/auth';

export default function DashboardLayout() {
  const logout = useAuthStore((state) => state.logout);

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch (err) {
      console.error('Logout error', err);
    } finally {
      logout();
    }
  };

  return (
    <div className="min-h-screen flex flex-col md:flex-row">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-white border-r border-slate-200 flex flex-col justify-between shrink-0">
        <div className="p-4">
          <div className="flex items-center gap-3 font-bold text-xl text-slate-800 mb-8 px-2">
            <Clock className="text-indigo-500" /> SmartPomo
          </div>
          <nav className="space-y-1">
            <NavItem to="/timer" icon={<Clock />} label="計時器" />
            <NavItem to="/stats" icon={<BarChart2 />} label="統計數據" />
            <NavItem to="/devices" icon={<MonitorSmartphone />} label="設備管理" />
            <NavItem to="/profile" icon={<User />} label="個人設定" />
          </nav>
        </div>
        <div className="p-4 border-t border-slate-100">
          <button onClick={handleLogout} className="flex items-center gap-3 w-full px-4 py-2 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition">
            <LogOut size={20} /> <span className="font-medium">登出</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto p-4 md:p-8 relative bg-slate-50">
        <Outlet />
      </main>
    </div>
  );
}

function NavItem({ to, icon, label }: { to: string, icon: React.ReactNode, label: string }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) => `flex items-center gap-3 w-full px-4 py-3 rounded-xl transition ${
        isActive ? 'bg-indigo-50 text-indigo-600 font-semibold' : 'text-slate-500 hover:bg-slate-50 hover:text-slate-800 font-medium'
      }`}
    >
      {React.cloneElement(icon as React.ReactElement<any>, { size: 20 })}
      {label}
    </NavLink>
  );
}
