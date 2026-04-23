import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../state/AuthContext.jsx";
import { useLanguage } from "../state/LanguageContext.jsx";

function stringifyErrorData(data) {
  if (!data) return "";
  if (typeof data === "string") return data;
  if (Array.isArray(data)) return data.map(stringifyErrorData).join(" ");
  if (typeof data === "object") return Object.values(data).map(stringifyErrorData).join(" ");
  return String(data);
}

function getLoginErrorMessage(error, t) {
  const source = `${error?.message || ""} ${stringifyErrorData(error?.data)}`.toLowerCase();

  if (
    source.includes("password") ||
    source.includes("密碼") ||
    source.includes("incorrect password") ||
    source.includes("wrong password")
  ) {
    return t("authErrorPassword");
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
    return t("authErrorUnregistered");
  }

  if (
    error?.status === 400 ||
    error?.status === 401 ||
    source.includes("unable to log in") ||
    source.includes("provided credentials") ||
    source.includes("credentials")
  ) {
    return t("authErrorDefault");
  }

  return error?.message || t("loginFailed");
}

export default function LoginPage({ initialPanel = "login" }) {
  const navigate = useNavigate();
  const { isAuthenticated, login, register } = useAuth();
  const { t } = useLanguage();
  const [panel, setPanel] = useState(initialPanel);
  const [message, setMessage] = useState("");
  const [isError, setIsError] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setPanel(initialPanel);
  }, [initialPanel]);

  useEffect(() => {
    setMessage("");
    setIsError(false);
    setLoading(false);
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
    showMessage(t("loggingIn"));
    try {
      await login({
        username: form.get("id_or_email"),
        password: form.get("password"),
      });
      showMessage(t("loginSuccess"));
      navigate("/dashboard");
    } catch (error) {
      showMessage(getLoginErrorMessage(error, t), true);
    } finally {
      setLoading(false);
    }
  }

  async function handleRegister(event) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setLoading(true);
    setIsError(false);
    showMessage(t("creatingAccount"));
    try {
      await register({
        user_id: form.get("user_id"),
        username: form.get("username"),
        email: form.get("email"),
        password: form.get("password"),
      });
      showMessage(t("registerSuccess"));
      navigate("/dashboard");
    } catch (error) {
      showMessage(error.message || t("registerFailed"), true);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="auth-page">
      <section className="auth-intro">
        <div className="logo-icon auth-logo"><i className="fa-solid fa-stopwatch" /></div>
        <p className="auth-kicker">Smart Pomodoro AIoT</p>
        <h1>{t("startRhythm")}</h1>
        <p>{t("loginSubtitle")}</p>
      </section>

      <section className="auth-forms" aria-label="Auth Forms">
        {panel === "login" && (
          <form className="auth-form auth-login-card" onSubmit={handleLogin}>
            <div className="auth-form-header">
              <h2>{t("login")}</h2>
              <p>{t("loginSub")}</p>
            </div>
            <label>
              {t("accountOrEmail")}
              <input type="text" name="id_or_email" placeholder={t("accountOrEmailPlaceholder")} required />
            </label>
            <label>
              {t("password")}
              <input type="password" name="password" placeholder={t("passwordPlaceholder")} autoComplete="current-password" required />
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("register")}>{t("register")}</button>
              <button className="auth-text-button" type="button" onClick={() => switchPanel("forgot")}>{t("forgotPassword")}</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit" disabled={loading}>{t("login")}</button>
          </form>
        )}

        {panel === "register" && (
          <form className="auth-form auth-login-card" onSubmit={handleRegister}>
            <div className="auth-form-header">
              <h2>{t("register")}</h2>
              <p>{t("registerSub")}</p>
            </div>
            <label>
              {t("userId")}
              <input type="text" name="user_id" placeholder={t("userIdPlaceholder")} pattern="[a-zA-Z0-9]+" maxLength="20" required />
            </label>
            <label>
              {t("displayName")}
              <input type="text" name="username" placeholder={t("displayNamePlaceholder")} autoComplete="name" required />
            </label>
            <label>
              Email
              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
            </label>
            <label>
              {t("password")}
              <input type="password" name="password" placeholder={t("passwordMinLength")} autoComplete="new-password" minLength="8" required />
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>{t("backToLogin")}</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit" disabled={loading}>{t("createAccount")}</button>
          </form>
        )}

        {panel === "forgot" && (
          <form className="auth-form auth-login-card" onSubmit={(event) => {
            event.preventDefault();
            setIsError(false);
            showMessage(t("forgotPasswordNotImplemented"), true);
          }}>
            <div className="auth-form-header">
              <h2>{t("forgotPassword")}</h2>
              <p>{t("forgotPasswordSub")}</p>
            </div>
            <label>
              Email
              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
            </label>
            <div className="auth-secondary-actions">
              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>{t("backToLogin")}</button>
            </div>
            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
            <button className="btn-primary auth-submit" type="submit">{t("sendResetLink")}</button>
          </form>
        )}
      </section>
    </main>
  );
}
