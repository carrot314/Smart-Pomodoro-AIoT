import React from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { Clock, BarChart2, MonitorSmartphone, User, LogOut, Lock } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { useTimerStore } from '../store/timerStore';
import { authApi } from '../api/auth';

export default function DashboardLayout() {
  const logout = useAuthStore((state) => state.logout);
  const timerState = useTimerStore((state) => state.status.state);
  const isLocked = timerState !== 'IDLE';
  const location = useLocation();

  const handleLogout = async () => {
    if (isLocked) return;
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
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col justify-between shrink-0 h-full overflow-y-auto">
        <div className="p-4">
          <div className="flex items-center gap-3 font-black text-xl text-slate-800 mb-8 px-2 tracking-tighter">
            <div className="bg-indigo-600 p-1.5 rounded-lg text-white">
              <Clock size={20} />
            </div>
            SmartPomo
          </div>
          <nav className="space-y-1">
            <NavItem to="/timer" icon={<Clock />} label="計時器" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/stats" icon={<BarChart2 />} label="數據分析" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/devices" icon={<MonitorSmartphone />} label="設備管理" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/profile" icon={<User />} label="個人設定" isLocked={isLocked} currentPath={location.pathname} />
          </nav>
        </div>
        <div className="p-4 border-t border-slate-100 bg-slate-50/50">
          <button 
            onClick={handleLogout}
            disabled={isLocked}
            className={`flex items-center gap-3 w-full px-4 py-3 rounded-xl transition font-bold text-sm ${
              isLocked ? 'opacity-30 cursor-not-allowed text-slate-400' : 'text-slate-500 hover:text-red-600 hover:bg-red-50'
            }`}
          >
            <LogOut size={18} /> <span>登出系統</span>
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 h-full overflow-y-auto relative scroll-smooth">
        <div className="p-4 md:p-8 lg:p-10">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

interface NavItemProps {
  to: string;
  icon: React.ReactNode;
  label: string;
  isLocked: boolean;
  currentPath: string;
}

function NavItem({ to, icon, label, isLocked, currentPath }: NavItemProps) {
  // 精確判斷當前項目是否為「目前所在頁面」
  const isCurrentPage = currentPath === to || (to === '/stats' && currentPath.startsWith('/stats'));
  
  // 只有在「被鎖定」且「不是目前所在頁面」時，才真正啟用鎖定狀態
  const showAsLocked = isLocked && !isCurrentPage;

  return (
    <NavLink
      to={showAsLocked ? '#' : to}
      onClick={(e) => { 
        if (showAsLocked) e.preventDefault();
      }}
      className={() => {
        if (isCurrentPage) {
          // 選中樣式 (永遠是藍色)
          return 'flex items-center justify-between w-full px-4 py-3 rounded-xl transition bg-indigo-600 text-white shadow-lg shadow-indigo-200 font-bold';
        }
        
        if (showAsLocked) {
          // 鎖定樣式 (灰色 + 禁用游標)
          return 'flex items-center justify-between w-full px-4 py-3 rounded-xl transition text-slate-300 cursor-not-allowed opacity-50 font-bold';
        }

        // 普通樣式 (預設灰色，懸停變深)
        return 'flex items-center justify-between w-full px-4 py-3 rounded-xl transition text-slate-500 hover:bg-slate-100 hover:text-slate-800 font-bold';
      }}
    >
      <div className="flex items-center gap-3">
        {React.cloneElement(icon as React.ReactElement<any>, { size: 20 })}
        <span className="text-sm">{label}</span>
      </div>
      
      {showAsLocked && (
        <Lock size={14} className="text-slate-300 animate-in fade-in zoom-in duration-300" />
      )}
    </NavLink>
  );
}
