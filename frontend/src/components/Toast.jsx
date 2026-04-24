import { useState } from "react";

export function useToast() {
  const [toasts, setToasts] = useState([]);

  const show = (msg, type = "info") => {
    const id = Date.now() + Math.random();
    setToasts(prev => [...prev, { id, msg, type }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3500);
  };

  return { toasts, show };
}

const ICONS = {
  success: "fa-solid fa-circle-check",
  error: "fa-solid fa-circle-xmark",
  info: "fa-solid fa-circle-info",
};

export function ToastContainer({ toasts }) {
  if (toasts.length === 0) return null;
  return (
    <div className="toast-container">
      {toasts.map(t => (
        <div key={t.id} className={`toast toast-${t.type}`}>
          <i className={ICONS[t.type] || ICONS.info} />
          <span>{t.msg}</span>
        </div>
      ))}
    </div>
  );
}
