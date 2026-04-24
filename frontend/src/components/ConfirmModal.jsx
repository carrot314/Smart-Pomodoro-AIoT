export function ConfirmModal({ title, body, confirmLabel = "確認", danger = false, onConfirm, onCancel }) {
  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="custom-modal animate-pop" onClick={e => e.stopPropagation()}>
        <div className="modal-icon">
          <i className={danger ? "fa-solid fa-triangle-exclamation" : "fa-solid fa-circle-question"} style={{ color: danger ? "#dc2626" : undefined }} />
        </div>
        <h3>{title}</h3>
        <p>{body}</p>
        <div className="modal-actions">
          <button className="btn-cancel" onClick={onCancel}>取消</button>
          <button
            className="btn-confirm"
            style={danger ? { background: "#dc2626" } : undefined}
            onClick={onConfirm}
          >
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
}
