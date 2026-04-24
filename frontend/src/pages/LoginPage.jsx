import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../state/AuthContext.jsx";

function stringifyErrorData(data) {
  if (!data) return "";
  if (typeof data === "string") return data;
  if (Array.isArray(data)) return data.map(stringifyErrorData).join(" ");
  if (typeof data === "object") return Object.values(data).map(stringifyErrorData).join(" ");
  return String(data);
}

function getLoginErrorMessage(error) {
  const source = `${error?.message || ""} ${stringifyErrorData(error?.data)}`.toLowerCase();

  if (
    source.includes("password") ||
    source.includes("密碼") ||
    source.includes("incorrect password") ||
    source.includes("wrong password")
  ) {
    return "帳號密碼輸入錯誤，請確認密碼或使用忘記密碼。";
  }

  if (
    source.includes("not found") ||
    source.includes("does not exist") ||
    source.includes("not registered") ||
    source.includes("no active account") ||
    source.includes("未註冊") ||
    source.includes("不存在") ||
    source.includes("找不到")
  ) {
    return "您尚未註冊，請先建立帳號。";
  }

  if (
    error?.status === 400 ||
    error?.status === 401 ||
    source.includes("unable to log in") ||
    source.includes("provided credentials") ||
    source.includes("credentials")
  ) {
    return "您未註冊或是帳號密碼輸入錯誤。";
  }

  return error?.message || "登入失敗";
}

const USER_ID_RE = /^[a-zA-Z0-9]+$/;

function validateField(name, value) {
  if (name === "user_id") {
    if (!value) return "帳號為必填";
    if (!USER_ID_RE.test(value)) return "帳號只能使用英文字母和數字";
    if (value.length > 20) return "帳號最多 20 個字元";
  }
  if (name === "username") {
    if (!value || !value.trim()) return "顯示名稱為必填";
    if (value.length > 150) return "顯示名稱最多 150 個字元";
  }
  return null;
}

export default function LoginPage({ initialPanel = "login" }) {
  const navigate = useNavigate();
  const { isAuthenticated, login, register } = useAuth();
  const [panel, setPanel] = useState(initialPanel);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [loading, setLoading] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({});
  const [showPassword, setShowPassword] = useState(false);

  useEffect(() => {
    setPanel(initialPanel);
  }, [initialPanel]);

  useEffect(() => {
    setMessage("");
    setIsError(false);
    setLoading(false);
    setFieldErrors({});
    setShowPassword(false);
  }, [panel]);

  useEffect(() => {
    if (isAuthenticated) navigate("/dashboard", { replace: true });
  }, [isAuthenticated, navigate]);

  function showMessage(text, error = false) {
    setMessage(text);
    setIsError(error);
  }

  function switchPanel(nextPanel) {
    setPanel(nextPanel);
    setMessage("");
    setIsError(false);
    setLoading(false);
  }

  async function handleLogin(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setLoading(true);
    setIsError(false);
    showMessage("登入中...");
    try {
      await login({
        id_or_email: form.get("id_or_email"),
        password: form.get("password"),
      });
      showMessage("登入成功，正在前往儀表板。");
      navigate("/dashboard");
    } catch (error) {
      showMessage(getLoginErrorMessage(error), true);
    } finally {
      setLoading(false);
    }
  }

  function handleRegisterBlur(event) {
    const { name, value } = event.target;
    const err = validateField(name, value);
    if (err) setFieldErrors(prev => ({ ...prev, [name]: err }));
  }

  function handleRegisterChange(event) {
    const { name } = event.target;
    if (fieldErrors[name]) setFieldErrors(prev => ({ ...prev, [name]: null }));
  }

  async function handleRegister(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const userId = form.get("user_id");
    const username = form.get("username");

    const errs = {};
    const e1 = validateField("user_id", userId);
    const e2 = validateField("username", username);
    if (e1) errs.user_id = e1;
    if (e2) errs.username = e2;
    if (Object.keys(errs).length > 0) {
      setFieldErrors(errs);
      return;
    }

    setLoading(true);
    setIsError(false);
    showMessage("建立帳號中...");
    try {
      await register({ user_id: userId, username, email: form.get("email"), password: form.get("password") });
      showMessage("註冊成功，正在前往儀表板。");
      navigate("/dashboard");
    } catch (error) {
      showMessage(error.message || "註冊失敗", true);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-intro">
        <div className="logo-icon auth-logo"><i className="fa-solid fa-stopwatch" /></div>
        <p className="auth-kicker">Smart Pomodoro AIoT</p>
        <h1>開始今天的專注節奏</h1>
        <p>登入後同步番茄鐘、IoT 裝置與專注紀錄。</p>
      </section>

      <section className="auth-forms" aria-label="登入與註冊">
        {panel === "login" && (
          <form className="auth-form auth-login-card" onSubmit={handleLogin}>
            <div className="auth-form-header">
              <h2>登入</h2>
              <p>使用既有帳號回到工作台。</p>
            </div>
            <label>
              帳號 或 Email
              <input type="text" name="id_or_email" placeholder="帳號 或 name@example.com" required />
            </label>
            <label>
              密碼
              <div className="password-wrapper">
                <input type={showPassword ? "text" : "password"} name="password" placeholder="輸入密碼" autoComplete="current-password" required />
                <button type="button" className="password-toggle" onClick={() => setShowPassword(v => !v)} aria-label={showPassword ? "隱藏密碼" : "顯示密碼"}>
                  <i className={`fa-regular ${showPassword ? "fa-eye-slash" : "fa-eye"}`} />
                </button>
              </div>
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("register")}>註冊</button>
              <button className="auth-text-button" type="button" onClick={() => switchPanel("forgot")}>忘記密碼？</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit" disabled={loading}>登入</button>
          </form>
        )}

        {panel === "register" && (
          <form className="auth-form auth-login-card" onSubmit={handleRegister}>
            <div className="auth-form-header">
              <h2>註冊</h2>
              <p>建立帳號後開始管理專注資料。</p>
            </div>
            <label>
              帳號 (User ID)
              <input
                type="text"
                name="user_id"
                placeholder="僅限英數，如 john123"
                maxLength="20"
                required
                onBlur={handleRegisterBlur}
                onChange={handleRegisterChange}
              />
              {fieldErrors.user_id && <span className="field-error">{fieldErrors.user_id}</span>}
            </label>
            <label>
              顯示名稱
              <input
                type="text"
                name="username"
                placeholder="請輸入顯示名稱"
                autoComplete="name"
                maxLength="150"
                required
                onBlur={handleRegisterBlur}
                onChange={handleRegisterChange}
              />
              {fieldErrors.username && <span className="field-error">{fieldErrors.username}</span>}
            </label>
            <label>
              Email
              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
            </label>
            <label>
              密碼
              <div className="password-wrapper">
                <input type={showPassword ? "text" : "password"} name="password" placeholder="至少 8 個字元" autoComplete="new-password" minLength="8" required />
                <button type="button" className="password-toggle" onClick={() => setShowPassword(v => !v)} aria-label={showPassword ? "隱藏密碼" : "顯示密碼"}>
                  <i className={`fa-regular ${showPassword ? "fa-eye-slash" : "fa-eye"}`} />
                </button>
              </div>
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit" disabled={loading}>建立帳號</button>
          </form>
        )}

        {panel === "forgot" && (
          <form className="auth-form auth-login-card" onSubmit={(event) => {
            event.preventDefault();
            setIsError(false);
            showMessage("後端目前尚未提供忘記密碼 API，暫時無法送出。", true);
          }}>
            <div className="auth-form-header">
              <h2>忘記密碼</h2>
              <p>輸入註冊 Email，系統會寄送重設密碼連結。</p>
            </div>
            <label>
              Email
              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit">寄送重設連結</button>
          </form>
        )}
      </section>
    </main>
  );
}
