import { useState } from "react";

export function TagEditModal({ currentTags = [], onSave, onCancel }) {
  const [value, setValue] = useState(
    Array.isArray(currentTags)
      ? currentTags.map(t => (typeof t === "object" ? t.name : t)).join(", ")
      : ""
  );

  return (
    <div className="modal-overlay" onClick={onCancel}>
      <div className="custom-modal animate-pop" onClick={e => e.stopPropagation()}>
        <div className="modal-icon"><i className="fa-solid fa-tag" /></div>
        <h3>編輯標籤</h3>
        <p>以逗號分隔多個標籤，留空表示清除標籤</p>
        <input
          className="settings-input"
          style={{ width: "100%", marginBottom: "16px", boxSizing: "border-box" }}
          value={value}
          onChange={e => setValue(e.target.value)}
          onKeyDown={e => e.key === "Enter" && onSave(value)}
          autoFocus
          placeholder="例如：工作, 學習, 閱讀"
        />
        <div className="modal-actions">
          <button className="btn-cancel" onClick={onCancel}>取消</button>
          <button className="btn-confirm" onClick={() => onSave(value)}>儲存</button>
        </div>
      </div>
    </div>
  );
}
