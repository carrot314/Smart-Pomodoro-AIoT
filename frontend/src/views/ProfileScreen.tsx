import { useState, useEffect, useRef } from 'react';
import { User as UserIcon, Shield, Mail, Edit3, Trash2, Check, X, AlertCircle, Camera } from 'lucide-react';
import { useAuthStore } from '../store/authStore';
import { usersApi, type User } from '../api/users';
import { filesApi } from '../api/files';
import { API_BASE_URL } from '../config';

export default function ProfileScreen() {
  const authUser = useAuthStore((state) => state.user);
  const logout = useAuthStore((state) => state.logout);
  const [profile, setProfile] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const [isEditing, setIsEditing] = useState(false);
  const [editForm, setEditForm] = useState({ username: '', email: '', password: '' });
  const [isSaving, setIsSaving] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (authUser?.user_id) {
      fetchProfile();
    }
  }, [authUser]);

  const fetchProfile = async () => {
    try {
      setIsLoading(true);
      const data = await usersApi.getUser(authUser!.user_id);
      setProfile(data);
      setEditForm({ username: data.username, email: data.email, password: '' });
    } catch (err: any) {
      setError('無法載入個人資料，請稍後再試。');
    } finally {
      setIsLoading(false);
    }
  };

  const handleAvatarClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0 || !profile) return;
    
    setIsUploading(true);
    setError(null);
    try {
      // 1. Upload image
      const uploadRes = await filesApi.uploadImages(files, 'USER_PROFILE');
      const imagePk = uploadRes.images_pk[0];
      
      // 2. Update user profile picture
      const updatedProfile = await usersApi.updateUser(profile.user_id, {
        username: profile.username,
        email: profile.email,
        profile_picture_id: imagePk
      });
      
      setProfile(updatedProfile);
    } catch (err: any) {
      setError('上傳頭像失敗，請重試');
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleSaveProfile = async () => {
    if (!profile) return;
    setIsSaving(true);
    setError(null);
    try {
      const updateData: any = { 
        username: editForm.username, 
        email: editForm.email,
        user_id: profile.user_id 
      };
      if (editForm.password) {
        updateData.password = editForm.password;
      }
      
      const updatedProfile = await usersApi.updateUser(profile.user_id, updateData);
      setProfile(updatedProfile);
      setIsEditing(false);
      setEditForm({ ...editForm, password: '' }); // Clear password field
    } catch (err: any) {
      if (err.response?.data) {
        const data = err.response.data;
        const msg = Object.values(data).flat().join(', ');
        setError(msg || '儲存失敗');
      } else {
        setError('儲存失敗，請重試');
      }
    } finally {
      setIsSaving(false);
    }
  };

  const handleDeleteAccount = async () => {
    if (!profile) return;
    const confirmDelete = window.confirm('確定要刪除/註銷帳號嗎？此操作無法還原。');
    if (!confirmDelete) return;

    try {
      await usersApi.deleteUser(profile.user_id);
      alert('帳號已成功註銷。');
      logout();
    } catch (err: any) {
      alert('刪除失敗，請稍後再試。');
    }
  };

  const getImageUrl = (url: string | null) => {
    if (!url) return null;
    if (url.startsWith('http')) return url;
    const path = url.startsWith('/') ? url : `/${url}`;
    return `${API_BASE_URL}${path}`;
  };

  if (isLoading) {
    return <div className="flex justify-center items-center h-64 text-slate-500">載入中...</div>;
  }

  if (!profile) {
    return <div className="text-center text-red-500 mt-10">{error || '找不到用戶資料'}</div>;
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6 p-4 md:p-8 lg:p-10">
      <h2 className="text-2xl font-bold text-slate-800">個人設定</h2>
      
      {error && !isEditing && (
        <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded-r-lg flex items-start gap-3">
          <AlertCircle className="text-red-500 shrink-0" size={20} />
          <p className="text-red-700 text-sm font-medium">{error}</p>
        </div>
      )}

      {/* 用戶資料卡片 */}
      <div className="bg-white p-6 md:p-8 rounded-2xl border border-slate-100 shadow-sm flex flex-col md:flex-row items-center md:items-start gap-6 relative">
        {!isEditing && (
          <button 
            onClick={() => setIsEditing(true)}
            className="absolute top-4 right-4 text-slate-400 hover:text-indigo-600 transition flex items-center gap-1 text-sm font-medium bg-slate-50 px-3 py-1.5 rounded-lg"
          >
            <Edit3 size={16} /> 編輯
          </button>
        )}
        
        <div 
          className="w-24 h-24 rounded-full bg-slate-100 border-4 border-white shadow-md flex items-center justify-center text-slate-400 overflow-hidden shrink-0 relative group cursor-pointer"
          onClick={handleAvatarClick}
        >
          {isUploading ? (
            <span className="text-xs font-bold text-slate-500 animate-pulse">上傳中...</span>
          ) : (
            <>
              {profile.profile_picture ? (
                <img src={getImageUrl(profile.profile_picture) || ''} alt="avatar" className="w-full h-full object-cover group-hover:opacity-50 transition" />
              ) : (
                <UserIcon size={48} className="group-hover:opacity-50 transition" />
              )}
              <div className="absolute inset-0 flex items-center justify-center bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity">
                <Camera size={24} className="text-white" />
              </div>
            </>
          )}
          <input 
            type="file" 
            ref={fileInputRef} 
            className="hidden" 
            accept="image/*" 
            onChange={handleFileChange} 
            disabled={isUploading}
          />
        </div>
        
        <div className="flex-1 text-center md:text-left w-full">
          {isEditing ? (
            <div className="space-y-4 max-w-md w-full">
              {error && <div className="text-red-500 text-sm mb-2">{error}</div>}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">顯示名稱</label>
                <input 
                  type="text" 
                  value={editForm.username} 
                  onChange={e => setEditForm({...editForm, username: e.target.value})}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" 
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
                <input 
                  type="email" 
                  value={editForm.email} 
                  onChange={e => setEditForm({...editForm, email: e.target.value})}
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" 
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">更新密碼 (不修改請留空)</label>
                <input 
                  type="password" 
                  value={editForm.password} 
                  onChange={e => setEditForm({...editForm, password: e.target.value})}
                  placeholder="輸入新密碼"
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none" 
                />
              </div>
              <div className="flex gap-2 pt-2">
                <button 
                  onClick={handleSaveProfile} 
                  disabled={isSaving}
                  className="flex items-center justify-center gap-1 flex-1 bg-indigo-600 text-white py-2 rounded-lg font-medium hover:bg-indigo-700 transition disabled:opacity-50"
                >
                  <Check size={16} /> {isSaving ? '儲存中...' : '儲存'}
                </button>
                <button 
                  onClick={() => { setIsEditing(false); setError(null); setEditForm({ username: profile.username, email: profile.email, password: ''}); }} 
                  disabled={isSaving}
                  className="flex items-center justify-center gap-1 flex-1 bg-slate-100 text-slate-700 py-2 rounded-lg font-medium hover:bg-slate-200 transition"
                >
                  <X size={16} /> 取消
                </button>
              </div>
            </div>
          ) : (
            <>
              <h3 className="text-xl font-bold text-slate-800 flex items-center justify-center md:justify-start gap-2">
                {profile.username}
                {profile.is_staff && (
                  <span className="bg-indigo-100 text-indigo-600 text-xs px-2 py-0.5 rounded-full flex items-center gap-1 font-bold">
                    <Shield size={12} /> 管理員
                  </span>
                )}
              </h3>
              
              <div className="mt-4 space-y-2 text-slate-600">
                <div className="flex items-center justify-center md:justify-start gap-2">
                  <UserIcon size={16} className="text-slate-400" />
                  <span className="text-sm font-mono">{profile.user_id}</span>
                </div>
                <div className="flex items-center justify-center md:justify-start gap-2">
                  <Mail size={16} className="text-slate-400" />
                  <span className="text-sm">{profile.email}</span>
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* 系統偏好設定 & 危險操作區 */}
      <div className="bg-white rounded-2xl border border-slate-100 shadow-sm overflow-hidden">
        <div className="p-4 px-6 border-b border-slate-100 bg-slate-50/50">
          <h3 className="font-bold text-slate-800">帳號安全與偏好設定</h3>
        </div>
        <div className="p-6 space-y-6">
          <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-4">
            <div>
              <p className="font-bold text-slate-800">預設番茄鐘時長</p>
              <p className="text-sm text-slate-500 mt-1">每次專注學習的時間 (分鐘)</p>
            </div>
            <input type="number" defaultValue="25" className="w-full md:w-24 px-3 py-2 border border-slate-300 rounded-lg text-center outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 font-bold text-slate-700 transition" />
          </div>
          <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-4">
            <div>
              <p className="font-bold text-slate-800">預設短休息時長</p>
              <p className="text-sm text-slate-500 mt-1">每輪結束後的休息時間 (分鐘)</p>
            </div>
            <input type="number" defaultValue="5" className="w-full md:w-24 px-3 py-2 border border-slate-300 rounded-lg text-center outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 font-bold text-slate-700 transition" />
          </div>
          
          <div className="flex flex-col md:flex-row md:justify-between md:items-center gap-4 pt-6 border-t border-slate-100">
            <div>
              <p className="font-bold text-red-600">註銷帳號</p>
              <p className="text-sm text-slate-500 mt-1">永久刪除您的帳號及其所有相關紀錄，此操作無法復原。</p>
            </div>
            <button 
              onClick={handleDeleteAccount}
              className="px-6 py-2 bg-red-50 border border-red-200 text-red-600 rounded-lg text-sm font-bold hover:bg-red-100 shadow-sm transition w-full md:w-auto flex items-center justify-center gap-2"
            >
              <Trash2 size={16} /> 刪除帳號
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
