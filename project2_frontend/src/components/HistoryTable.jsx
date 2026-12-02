import React from "react";
import { CONFIDENCE_THRESHOLD, SHORT_CLASS_LABELS } from "../constants/samples";

function getGroupLabel(result, isUncertain) {
  if (isUncertain) return "Cần kiểm tra";
  if (result.recyclable) return "Tái chế";
  if (result.bin_type_code === "organic") return "Hữu cơ";
  return "Không tái chế";
}

export default function HistoryTable({
  items,
  activeTab,
  onChangeTab,
  onSelectItem,
  onClearHistory,
}) {
  const thresholdPercent = Math.round(CONFIDENCE_THRESHOLD * 100);
  const classifiedItems = items.filter((item) => !item.isUncertain);
  const uncertainItems = items.filter((item) => item.isUncertain);

  const visibleItems =
    activeTab === "uncertain" ? uncertainItems : classifiedItems;

  return (
    <section className="history-section" aria-labelledby="history-heading">
      <div className="history-surface">
        <div className="history-toolbar">
          <div className="history-toolbar-left">
            <h2 id="history-heading" className="history-title">
              Phân loại gần đây
            </h2>

            <div
              className="tab-group"
              role="tablist"
              aria-label="Lọc lịch sử phân loại"
            >
              <button
                type="button"
                role="tab"
                id="tab-classified"
                aria-selected={activeTab === "classified"}
                aria-controls="panel-history-table"
                className={`tab-btn ${
                  activeTab === "classified" ? "tab-btn--active" : ""
                }`}
                onClick={() => onChangeTab("classified")}
              >
                Đã phân loại
                <span className="tab-count">{classifiedItems.length}</span>
              </button>

              <button
                type="button"
                role="tab"
                id="tab-uncertain"
                aria-selected={activeTab === "uncertain"}
                aria-controls="panel-history-table"
                className={`tab-btn ${
                  activeTab === "uncertain" ? "tab-btn--active" : ""
                }`}
                onClick={() => onChangeTab("uncertain")}
              >
                Chưa xác định (&lt; {thresholdPercent}%)
                <span
                  className={`tab-count ${
                    uncertainItems.length > 0 ? "tab-count--warning" : ""
                  }`}
                >
                  {uncertainItems.length}
                </span>
              </button>
            </div>
          </div>

          <button
            type="button"
            className="btn-link"
            disabled={items.length === 0}
            onClick={onClearHistory}
          >
            Xóa lịch sử
          </button>
        </div>

        <div
          id="panel-history-table"
          role="tabpanel"
          aria-labelledby={
            activeTab === "uncertain" ? "tab-uncertain" : "tab-classified"
          }
        >
          {visibleItems.length === 0 ? (
            <div className="table-empty">
              {activeTab === "uncertain"
                ? `Chưa có ảnh nào có độ tin cậy dưới ${thresholdPercent}%.`
                : "Chưa có ảnh nào được phân loại."}
            </div>
          ) : (
            <table className="history-table">
              <thead>
                <tr>
                  <th scope="col">Ảnh</th>
                  <th scope="col">Kết quả</th>
                  <th scope="col">Nhóm</th>
                  <th scope="col" className="col-num">
                    Độ tin cậy
                  </th>
                  <th scope="col" className="col-num">
                    Thời gian
                  </th>
                  <th scope="col" className="col-action">
                    <span className="sr-only">Thao tác</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {visibleItems.map((item) => {
                  const shortLabel =
                    SHORT_CLASS_LABELS[item.result.predicted_class] ||
                    item.result.predicted_label_vi;
                  const pct = (item.result.confidence * 100).toFixed(1);

                  return (
                    <tr key={item.id}>
                      <td data-label="Ảnh">
                        <div className="table-file-cell">
                          <img
                            src={item.thumbUrl}
                            alt={shortLabel}
                            className="table-thumb"
                          />
                          <span
                            className="table-filename"
                            title={item.result.filename}
                          >
                            {item.result.filename}
                          </span>
                        </div>
                      </td>

                      <td data-label="Kết quả">
                        {item.isUncertain ? (
                          <div className="table-result-cell">
                            <span className="table-result-main table-result-main--warning">
                              Chưa xác định
                            </span>
                            <span className="table-result-sub">
                              Gần nhất: {shortLabel}
                            </span>
                          </div>
                        ) : (
                          <div className="table-result-cell">
                            <span className="table-result-main">
                              {shortLabel}
                            </span>
                            <span className="table-result-sub">
                              {item.result.predicted_class}
                            </span>
                          </div>
                        )}
                      </td>

                      <td data-label="Nhóm">
                        <span
                          className={`table-tag ${
                            item.isUncertain ? "table-tag--warning" : ""
                          }`}
                        >
                          {getGroupLabel(item.result, item.isUncertain)}
                        </span>
                      </td>

                      <td data-label="Độ tin cậy" className="col-num">
                        <span
                          className={`table-mono ${
                            item.isUncertain ? "table-mono--warning" : ""
                          }`}
                        >
                          {pct}%
                        </span>
                      </td>

                      <td data-label="Thời gian" className="col-num">
                        <span className="table-mono">{item.createdAt}</span>
                      </td>

                      <td className="col-action">
                        <button
                          type="button"
                          className="table-view-btn"
                          onClick={() => onSelectItem(item)}
                        >
                          Xem
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </section>
  );
}
