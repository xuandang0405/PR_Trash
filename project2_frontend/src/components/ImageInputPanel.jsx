import React, { useEffect, useRef, useState } from "react";
import { MAX_IMAGE_SIZE_MB, SAMPLE_ITEMS } from "../constants/samples";

export default function ImageInputPanel({
  selectedFile,
  previewUrl,
  activeSampleKey,
  loading,
  onSelectFile,
  onSelectSample,
  onPredict,
  onClear,
  onCameraError,
}) {
  const [isDragging, setIsDragging] = useState(false);
  const [cameraOpen, setCameraOpen] = useState(false);

  const fileInputRef = useRef(null);
  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    setCameraOpen(false);
  };

  useEffect(() => {
    if (cameraOpen && videoRef.current && streamRef.current) {
      videoRef.current.srcObject = streamRef.current;
    }
  }, [cameraOpen]);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
    };
  }, []);

  const handleOpenCamera = async () => {
    if (!navigator.mediaDevices?.getUserMedia) {
      onCameraError("Trình duyệt không hỗ trợ camera.");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "environment" },
        audio: false,
      });
      streamRef.current = stream;
      setCameraOpen(true);
    } catch {
      onCameraError("Không truy cập được camera. Kiểm tra quyền trình duyệt.");
    }
  };

  const handleCapture = () => {
    const video = videoRef.current;
    if (!video) return;
    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const file = new File([blob], `camera_${Date.now()}.jpg`, {
          type: "image/jpeg",
        });
        stopCamera();
        onSelectFile(file, true);
      },
      "image/jpeg",
      0.92
    );
  };

  const triggerFilePicker = () => {
    fileInputRef.current?.click();
  };

  const handleDropzoneKeyDown = (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      triggerFilePicker();
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) onSelectFile(file, false);
  };

  const handleClearClick = () => {
    stopCamera();
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
    onClear();
  };

  return (
    <section className="workspace-column workspace-column--input" aria-labelledby="input-heading">
      <h2 id="input-heading" className="section-heading">
        Ảnh đầu vào
      </h2>

      {cameraOpen ? (
        <div className="camera-box">
          <video ref={videoRef} autoPlay playsInline muted className="camera-video" />
          <div className="action-bar">
            <button type="button" className="btn btn-primary" onClick={handleCapture}>
              Chụp và phân loại
            </button>
            <button type="button" className="btn btn-secondary" onClick={stopCamera}>
              Đóng camera
            </button>
          </div>
        </div>
      ) : (
        <>
          <div
            role="button"
            tabIndex={0}
            aria-label="Chọn hoặc kéo thả ảnh rác thải"
            className={`dropzone ${isDragging ? "dropzone--active" : ""}`}
            onClick={triggerFilePicker}
            onKeyDown={handleDropzoneKeyDown}
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              hidden
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) onSelectFile(file, false);
              }}
            />

            {previewUrl ? (
              <div className="preview-frame">
                <img src={previewUrl} alt="Ảnh đã chọn để phân loại" className="preview-image" />
                {selectedFile && (
                  <span className="preview-caption">
                    {selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)
                  </span>
                )}
              </div>
            ) : (
              <div>
                <svg
                  className="dropzone-icon"
                  width="28"
                  height="28"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  aria-hidden="true"
                >
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="17 8 12 3 7 8" />
                  <line x1="12" y1="3" x2="12" y2="15" />
                </svg>
                <p className="dropzone-title">Chọn ảnh hoặc kéo thả vào đây</p>
                <p className="dropzone-hint">JPG, PNG, WEBP (tối đa {MAX_IMAGE_SIZE_MB} MB)</p>
              </div>
            )}
          </div>

          <div className="action-bar">
            <button
              type="button"
              className="btn btn-primary"
              disabled={!selectedFile || loading}
              onClick={onPredict}
            >
              {loading ? "Đang xử lý..." : "Phân loại"}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={loading}
              onClick={handleOpenCamera}
            >
              Camera
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={!selectedFile && !previewUrl}
              onClick={handleClearClick}
            >
              Xóa
            </button>
          </div>
        </>
      )}

      <div className="samples-block">
        <p className="samples-label">Ảnh mẫu</p>
        <div className="samples-grid">
          {SAMPLE_ITEMS.map((item) => (
            <button
              key={item.key}
              type="button"
              disabled={loading}
              className={`sample-tile ${
                activeSampleKey === item.key ? "sample-tile--selected" : ""
              }`}
              onClick={() => {
                stopCamera();
                onSelectSample(item);
              }}
            >
              <img src={item.file} alt={`Mẫu ${item.labelVi}`} />
              <span>{item.labelVi}</span>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}
