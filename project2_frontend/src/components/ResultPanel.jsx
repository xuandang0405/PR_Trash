import React from "react";
import { CONFIDENCE_THRESHOLD, SHORT_CLASS_LABELS } from "../constants/samples";

export default function ResultPanel({ result, loading, error }) {
  const isUncertain = Boolean(result && result.confidence < CONFIDENCE_THRESHOLD);
  const thresholdPercent = Math.round(CONFIDENCE_THRESHOLD * 100);

  const disposalModifier = isUncertain
    ? "disposal-guide--organic"
    : result?.bin_type_code === "recyclable"
    ? "disposal-guide--recyclable"
    : result?.bin_type_code === "organic"
    ? "disposal-guide--organic"
    : "";

  const statusTagText = isUncertain
    ? "Chưa xác định"
    : result?.recyclable
    ? "Tái chế"
    : result?.bin_type_code === "organic"
    ? "Hữu cơ"
    : "Không tái chế";

  const topShortLabel = result
    ? SHORT_CLASS_LABELS[result.predicted_class] || result.predicted_label_vi
    : "";

  return (
    <section
      className="workspace-column"
      aria-labelledby="result-heading"
      aria-live="polite"
    >
      <h2 id="result-heading" className="section-heading">
        <span>Kết quả</span>
        {result && !loading && (
          <span className="section-meta">{result.inference_time_ms} ms</span>
        )}
      </h2>

      {error && (
        <div role="alert" className="alert-error">
          {error}
        </div>
      )}

      {loading ? (
        <div className="skeleton-stack" aria-label="Đang phân loại ảnh">
          <div className="skeleton-line skeleton-line--lg" />
          <div className="skeleton-line skeleton-line--box" />
          <div className="skeleton-line" />
          <div className="skeleton-line" />
          <div className="skeleton-line" />
          <div className="skeleton-line" />
        </div>
      ) : !result ? (
        <div className="empty-state">
          Chọn ảnh hoặc một mẫu bên trái để phân loại.
        </div>
      ) : (
        <div>
          <div className="result-summary">
            <div className="result-headline">
              <div className="result-class-group">
                <p className="result-label-vi">
                  {isUncertain ? "Chưa xác định" : topShortLabel}
                </p>
                <span className="result-label-en">
                  {isUncertain ? `gần nhất: ${topShortLabel}` : result.predicted_class}
                </span>
              </div>
              <span
                className={`result-confidence ${
                  isUncertain ? "result-confidence--low" : ""
                }`}
              >
                {(result.confidence * 100).toFixed(1)}%
              </span>
            </div>

            <div className={`disposal-guide ${disposalModifier}`}>
              <div className="disposal-header">
                <span className="disposal-status">{statusTagText}</span>
                <span className="disposal-bin">
                  {isUncertain
                    ? `Độ tin cậy dưới ${thresholdPercent}%`
                    : result.bin_category}
                </span>
              </div>
              <p className="disposal-tip">
                {isUncertain
                  ? "Đã lưu vào mục Chưa xác định. Kiểm tra thủ công hoặc chụp ảnh rõ hơn."
                  : result.disposal_tip}
              </p>
            </div>
          </div>

          <div className="prob-section">
            <ul className="prob-list" aria-label="Phân bố xác suất theo lớp">
              {result.probabilities.map((item, idx) => {
                const pct = item.score * 100;
                const displayLabel = SHORT_CLASS_LABELS[item.label] || item.label_vi;
                return (
                  <li
                    key={item.label}
                    className={`prob-row ${idx === 0 ? "prob-row--top" : ""}`}
                  >
                    <span className="prob-label" title={item.label_vi}>
                      {displayLabel}
                    </span>
                    <div
                      className="prob-track"
                      role="meter"
                      aria-label={displayLabel}
                      aria-valuemin={0}
                      aria-valuemax={100}
                      aria-valuenow={Number(pct.toFixed(1))}
                    >
                      <div
                        className="prob-fill"
                        style={{ width: `${Math.max(pct, 0.5)}%` }}
                      />
                    </div>
                    <span className="prob-score">{pct.toFixed(1)}%</span>
                  </li>
                );
              })}
            </ul>
          </div>

          <details className="json-block">
            <summary>Dữ liệu JSON</summary>
            <pre className="json-pre">{JSON.stringify(result, null, 2)}</pre>
          </details>
        </div>
      )}
    </section>
  );
}
