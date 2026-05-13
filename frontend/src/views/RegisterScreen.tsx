import { useState } from 'react';
import { Clock, AlertCircle } from 'lucide-react';
import { usersApi } from '../api/users';
import { useAuthStore } from '../store/authStore';
import { useNavigate, Link } from 'react-router-dom';

export default function RegisterScreen() {
  const [form, setForm] = useState({
    user_id: '',
    username: '',
    email: '',
    password: ''
  });
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const login = useAuthStore((state) => state.login);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      // API registers the user
      await usersApi.register(form);
      alert('註冊成功！將為您自動登入...');
      // After registration, usually we just log them in, or redirect to login.
      // But we need the token to log in. Register doesn't return token according to spec (it returns User).
      // So we have to call login manually right after.
      const authApi = (await import('../api/auth')).authApi;
      const data = await authApi.login(form.user_id, form.password);
      login(data.token, data.user);
      navigate('/');
    } catch (err: any) {
      if (err.response && err.response.data) {
        const data = err.response.data;
        const msg = Object.values(data).flat().join(', ');
        setError(msg || '註冊失敗，請檢查資料格式。');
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
          <div className="bg-emerald-100 p-3 rounded-full text-emerald-500">
            <Clock size={32} />
          </div>
        </div>
        <h1 className="text-2xl font-bold text-center text-slate-800 mb-2">Smart Pomodoro</h1>
        <p className="text-center text-slate-500 mb-8">註冊新帳號</p>
        
        {error && (
          <div className="mb-6 bg-red-50 border-l-4 border-red-500 p-4 rounded-r-lg flex items-start gap-3">
            <AlertCircle className="text-red-500 shrink-0" size={20} />
            <p className="text-red-700 text-sm font-medium">{error}</p>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">帳號 ID</label>
            <input 
              type="text" 
              value={form.user_id} 
              onChange={(e) => setForm({...form, user_id: e.target.value})}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition" 
              placeholder="限英數字，例如: user123"
              pattern="^[a-zA-Z0-9]+$"
              title="只能使用英文字母和數字"
              maxLength={20}
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">顯示名稱</label>
            <input 
              type="text" 
              value={form.username} 
              onChange={(e) => setForm({...form, username: e.target.value})}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition" 
              placeholder="支援多語言，例如: 張三"
              maxLength={150}
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
            <input 
              type="email" 
              value={form.email} 
              onChange={(e) => setForm({...form, email: e.target.value})}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition" 
              placeholder="請輸入聯絡信箱"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">密碼</label>
            <input 
              type="password" 
              value={form.password} 
              onChange={(e) => setForm({...form, password: e.target.value})}
              className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500 outline-none transition" 
              placeholder="請輸入密碼"
              required
            />
          </div>
          <button 
            type="submit" 
            disabled={isLoading}
            className="w-full bg-emerald-500 text-white py-2.5 rounded-lg font-semibold hover:bg-emerald-600 transition shadow-md shadow-emerald-200 disabled:opacity-50 flex justify-center items-center mt-2"
          >
            {isLoading ? '註冊中...' : '註冊帳號'}
          </button>
        </form>

        <div className="mt-6 text-center text-sm text-slate-500">
          已經有帳號了？{' '}
          <Link to="/login" className="text-emerald-600 hover:text-emerald-700 font-bold">
            前往登入
          </Link>
        </div>
      </div>
    </div>
  );
}
