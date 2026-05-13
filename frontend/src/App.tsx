import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './store/authStore';

import LoginScreen from './views/LoginScreen';
import RegisterScreen from './views/RegisterScreen';
import DashboardLayout from './layouts/DashboardLayout';
import TimerScreen from './views/TimerScreen';
import StatsScreen from './views/StatsScreen';
import HistoryEditScreen from './views/HistoryEditScreen';
import FocusGalaxy from './views/FocusGalaxy';
import DevicesScreen from './views/DevicesScreen';
import ProfileScreen from './views/ProfileScreen';

export default function App() {
  const token = useAuthStore((state) => state.token);
  const isAuthenticated = !!token;

  return (
    <BrowserRouter>
      <Routes>
        {!isAuthenticated ? (
          <>
            <Route path="/register" element={<RegisterScreen />} />
            <Route path="*" element={<LoginScreen />} />
          </>
        ) : (
          <Route path="/" element={<DashboardLayout />}>
            <Route index element={<Navigate to="/timer" replace />} />
            <Route path="timer" element={<TimerScreen />} />
            <Route path="stats" element={<StatsScreen />} />
            <Route path="stats/:id" element={<HistoryEditScreen />} />
            <Route path="galaxy" element={<FocusGalaxy />} />
            <Route path="devices" element={<DevicesScreen />} />
            <Route path="profile" element={<ProfileScreen />} />
            <Route path="*" element={<Navigate to="/timer" replace />} />
          </Route>
        )}
      </Routes>
    </BrowserRouter>
  );
}
