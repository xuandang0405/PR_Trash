import React from "react";

export default function HeaderBar({ connectionState, onRetry }) {
  const isOnline = connectionState === "online";
  const isOffline = connectionState === "offline";

  const statusText = isOnline
    ? "Sẵn sàng"
    : isOffline
    ? "Mất kết nối"
    : "Đang kiểm tra";

  const statusClass = isOnline
    ? "status-indicator status-indicator--online"
    : isOffline
    ? "status-indicator status-indicator--offline"
    : "status-indicator";

  return (
    <header className="top-bar">
      <div className="top-bar-inner">
        <h1 className="page-title">Nhận dạng và phân loại rác thải</h1>

        <div className="status-group" aria-live="polite">
          <span className={statusClass}>
            <span className="status-dot" aria-hidden="true" />
            {statusText}
          </span>
          {isOffline && (
            <button type="button" className="btn-link" onClick={onRetry}>
              Thử lại
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
