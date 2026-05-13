import React, { useState, useEffect } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import { Clock, BarChart2, MonitorSmartphone, User, LogOut, Lock, Orbit, Menu, X as CloseIcon } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { useTimerStore } from '../store/timerStore';
import { authApi } from '../api/auth';

export default function DashboardLayout() {
  const logout = useAuthStore((state) => state.logout);
  const timerState = useTimerStore((state) => state.status.state);
  const isLocked = timerState !== 'IDLE';
  const location = useLocation();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    setIsMobileMenuOpen(false);
  }, [location.pathname]);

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
    <div className="h-screen md:h-screen w-full flex flex-col md:flex-row overflow-hidden bg-slate-50 font-sans">
      
      {/* 行動端頂部 Header - 改為 Fixed 固定定位，不擠壓內容 */}
      <header className="md:hidden fixed top-0 left-0 right-0 h-16 flex items-center justify-between px-6 bg-white/80 backdrop-blur-md border-b border-slate-200 z-40">
        <div className="flex items-center gap-2 font-black text-xl text-slate-800 tracking-tighter">
          <div className="bg-indigo-600 p-1 rounded-lg text-white">
            <Clock size={18} />
          </div>
          SmartPomo
        </div>
        <button 
          onClick={() => setIsMobileMenuOpen(true)}
          className="p-2 text-slate-500 hover:bg-slate-100 rounded-xl transition-colors"
        >
          <Menu size={24} />
        </button>
      </header>

      {/* Sidebar / Mobile Drawer */}
      <aside className={`
        fixed inset-y-0 right-0 z-[60] w-72 bg-white border-l border-slate-200 flex flex-col justify-between shrink-0 
        transition-transform duration-300 transform shadow-2xl
        md:relative md:border-l-0 md:border-r md:translate-x-0 md:w-64 md:inset-auto md:shadow-none
        ${isMobileMenuOpen ? 'translate-x-0' : 'translate-x-full md:translate-x-0'}
      `}>
        <div className="p-6">
          <div className="flex items-center justify-between md:justify-start gap-3 font-black text-xl text-slate-800 mb-10 tracking-tighter">
            <div className="flex items-center gap-3">
              <div className="bg-indigo-600 p-1.5 rounded-lg text-white">
                <Clock size={20} />
              </div>
              SmartPomo
            </div>
            <button onClick={() => setIsMobileMenuOpen(false)} className="md:hidden p-2 text-slate-400">
               <CloseIcon size={24} />
            </button>
          </div>
          <nav className="space-y-2">
            <NavItem to="/timer" icon={<Clock />} label="計時器" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/stats" icon={<BarChart2 />} label="數據分析" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/galaxy" icon={<Orbit />} label="專注星系" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/devices" icon={<MonitorSmartphone />} label="設備管理" isLocked={isLocked} currentPath={location.pathname} />
            <NavItem to="/profile" icon={<User />} label="個人設定" isLocked={isLocked} currentPath={location.pathname} />
          </nav>
        </div>
        <div className="p-6 border-t border-slate-100 bg-slate-50/50">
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

      {isMobileMenuOpen && (
        <div 
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50 md:hidden"
          onClick={() => setIsMobileMenuOpen(false)}
        />
      )}

      {/* Main Content - 使用 pt-16 在行動端預留 Header 空間 */}
      <main className="flex-1 h-full overflow-y-auto relative scroll-smooth bg-slate-50 pt-16 md:pt-0 flex flex-col">
        {isLocked && (
          <div className="absolute top-4 left-4 z-[20] animate-in slide-in-from-left-4">
             <div className="bg-amber-500 text-white px-3 py-1.5 rounded-lg shadow-lg flex items-center gap-2 text-xs font-black uppercase tracking-widest">
                <Lock size={12} /> Locked
             </div>
          </div>
        )}
        <div className="flex-1 flex flex-col">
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
  const isCurrentPage = currentPath === to || (to === '/stats' && currentPath.startsWith('/stats'));
  const showAsLocked = isLocked && !isCurrentPage;

  return (
    <NavLink
      to={showAsLocked ? '#' : to}
      onClick={(e) => { if (showAsLocked) e.preventDefault(); }}
      className={() => {
        const baseStyle = "flex items-center justify-between w-full px-5 py-3.5 rounded-2xl transition font-bold";
        if (isCurrentPage) {
          return `${baseStyle} bg-indigo-600 text-white shadow-lg shadow-indigo-200`;
        }
        if (showAsLocked) {
          return `${baseStyle} text-slate-300 cursor-not-allowed opacity-50`;
        }
        return `${baseStyle} text-slate-500 hover:bg-slate-100 hover:text-slate-800`;
      }}
    >
      <div className="flex items-center gap-3">
        {React.cloneElement(icon as React.ReactElement<any>, { size: 20 })}
        <span className="text-sm">{label}</span>
      </div>
      {showAsLocked && <Lock size={14} className="text-slate-300" />}
    </NavLink>
  );
}
