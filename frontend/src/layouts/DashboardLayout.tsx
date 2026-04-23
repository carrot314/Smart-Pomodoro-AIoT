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
    <div className="h-screen w-full flex overflow-hidden bg-slate-50 font-sans">
      {/* Sidebar - 固定高度且獨立捲動 */}
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col justify-between shrink-0 h-full overflow-y-auto">
        <div className="p-4">
          <div className="flex items-center gap-3 font-black text-xl text-slate-800 mb-8 px-2 tracking-tighter">
            <div className="bg-indigo-600 p-1.5 rounded-lg text-white">
              <Clock size={20} />
            </div>
            SmartPomo
          </div>
          <nav className="space-y-1">
            <NavItem to="/timer" icon={<Clock />} label="計時器" />
            <NavItem to="/stats" icon={<BarChart2 />} label="數據分析" />
            <NavItem to="/devices" icon={<MonitorSmartphone />} label="設備管理" />
            <NavItem to="/profile" icon={<User />} label="個人設定" />
          </nav>
        </div>
        <div className="p-4 border-t border-slate-100 bg-slate-50/50">
          <button onClick={handleLogout} className="flex items-center gap-3 w-full px-4 py-3 text-slate-500 hover:text-red-600 hover:bg-red-50 rounded-xl transition font-bold text-sm">
            <LogOut size={18} /> <span>登出系統</span>
          </button>
        </div>
      </aside>

      {/* Main Content - 獨立捲動區 */}
      <main className="flex-1 h-full overflow-y-auto relative scroll-smooth">
        <div className="p-4 md:p-8 lg:p-10">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

function NavItem({ to, icon, label }: { to: string, icon: React.ReactNode, label: string }) {
  return (
    <NavLink
      to={to}
      className={({ isActive }) => {
        // 特別處理：如果是在 /stats/ 開頭的頁面，也讓數據分析保持選中
        const isStatsActive = to === '/stats' && window.location.pathname.startsWith('/stats');
        const active = isActive || isStatsActive;
        
        return `flex items-center gap-3 w-full px-4 py-3 rounded-xl transition ${
          active 
            ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-200 font-bold' 
            : 'text-slate-500 hover:bg-slate-100 hover:text-slate-800 font-bold'
        }`;
      }}
    >
      {React.cloneElement(icon as React.ReactElement<any>, { size: 20 })}
      <span className="text-sm">{label}</span>
    </NavLink>
  );
}
