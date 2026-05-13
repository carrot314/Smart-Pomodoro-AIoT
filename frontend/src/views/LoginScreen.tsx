import { useState } from 'react';
import { Clock, AlertCircle } from 'lucide-react';
import { authApi } from '../api/auth';
import { useAuthStore } from '../store/authStore';
import { Link } from 'react-router-dom';

export default function LoginScreen() {
  const [idOrEmail, setIdOrEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const login = useAuthStore((state) => state.login);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      const data = await authApi.login(idOrEmail, password);
      login(data.token, data.user);
    } catch (err: any) {
      if (err.response && err.response.data) {
        const data = err.response.data;
        if (data.non_field_errors) {
          setError(data.non_field_errors[0]);
        } else if (data.error) {
          setError(data.error);
        } else {
          setError('登入失敗，請檢查帳號密碼。');
        }
      } else {
        setError('網路連線錯誤，請稍後再試。');
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="bg-white p-8 rounded-2xl shadow-xl w-full max-w-md border border-slate-100">
        <div className="flex justify-center mb-6">
          <div className="bg-indigo-100 p-3 rounded-full text-indigo-500">
            <Clock size={32} />
          </div>
        </div>
        <h1 className="text-2xl font-bold text-center text-slate-800 mb-2">Smart Pomodoro</h1>
        <p className="text-center text-slate-500 mb-8">智慧 AI 輔助番茄鐘</p>
        
        {error && (
          <div className="mb-6 bg-red-50 border-l-4 border-red-500 p-4 rounded-r-lg flex items-start gap-3">
            <AlertCircle className="text-red-500 shrink-0" size={20} />
            <p className="text-red-700 text-sm font-medium">{error}</p>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">帳號或 Email</label>
            <input 
              type="text" 
              value={idOrEmail} 
              onChange={(e) => setIdOrEmail(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition" 
              placeholder="請輸入 user_id 或 email"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">密碼</label>
            <input 
              type="password" 
              value={password} 
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none transition" 
              placeholder="請輸入密碼"
              required
            />
          </div>
          <button 
            type="submit" 
            disabled={isLoading}
            className="w-full bg-indigo-500 text-white py-2.5 rounded-lg font-semibold hover:bg-indigo-600 transition shadow-md shadow-indigo-200 disabled:opacity-50 flex justify-center items-center mt-2"
          >
            {isLoading ? '登入中...' : '登入'}
          </button>
        </form>

        <div className="mt-6 text-center text-sm text-slate-500">
          還沒有帳號？{' '}
          <Link to="/register" className="text-indigo-600 hover:text-indigo-700 font-bold">
            前往註冊
          </Link>
        </div>
      </div>
    </div>
  );
}
