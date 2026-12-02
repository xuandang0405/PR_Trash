import React, { useEffect, useRef, useState } from "react";
import HeaderBar from "./components/HeaderBar";
import HistoryTable from "./components/HistoryTable";
import ImageInputPanel from "./components/ImageInputPanel";
import ResultPanel from "./components/ResultPanel";
import {
  CONFIDENCE_THRESHOLD,
  HISTORY_LIMIT,
  validateImageFile,
} from "./constants/samples";
import { fetchHealth, predictWasteImage } from "./services/wasteApi";

function formatTimeNow() {
  return new Date().toLocaleTimeString("vi-VN", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

export default function App() {
  const [connectionState, setConnectionState] = useState("checking");
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [activeSampleKey, setActiveSampleKey] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [historyTab, setHistoryTab] = useState("classified");

  const predictAbortRef = useRef(null);
  const blobUrlsRef = useRef([]);

  const checkBackendHealth = async (signal) => {
    setConnectionState("checking");
    try {
      const health = await fetchHealth(signal);
      setConnectionState(
        health?.status === "ok" && health?.model_loaded ? "online" : "offline"
      );
    } catch (err) {
      if (err.name !== "AbortError") {
        setConnectionState("offline");
      }
    }
  };

  useEffect(() => {
    const controller = new AbortController();
    checkBackendHealth(controller.signal);

    return () => {
      controller.abort();
      if (predictAbortRef.current) {
        predictAbortRef.current.abort();
      }
      blobUrlsRef.current.forEach((url) => URL.revokeObjectURL(url));
      blobUrlsRef.current = [];
    };
  }, []);

  const cancelOngoingPrediction = () => {
    if (predictAbortRef.current) {
      predictAbortRef.current.abort();
      predictAbortRef.current = null;
    }
  };

  const runPrediction = async (fileToRun, thumbUrl, sampleKey = null) => {
    const validationError = validateImageFile(fileToRun);
    if (validationError) {
      setError(validationError);
      return;
    }

    cancelOngoingPrediction();
    const controller = new AbortController();
    predictAbortRef.current = controller;

    setLoading(true);
    setError("");

    try {
      const data = await predictWasteImage(fileToRun, {
        topK: 7,
        signal: controller.signal,
      });
      const isUncertain = data.confidence < CONFIDENCE_THRESHOLD;

      setResult(data);
      setConnectionState("online");
      setHistoryTab(isUncertain ? "uncertain" : "classified");
      setHistory((prev) => [
        {
          id: `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          file: fileToRun,
          thumbUrl,
          sampleKey,
          result: data,
          isUncertain,
          createdAt: formatTimeNow(),
        },
        ...prev.slice(0, HISTORY_LIMIT - 1),
      ]);
    } catch (err) {
      if (err.name !== "AbortError") {
        setError(err.message);
      }
    } finally {
      if (predictAbortRef.current === controller) {
        predictAbortRef.current = null;
        setLoading(false);
      }
    }
  };

  const handleSelectFile = (file, autoPredict = false) => {
    const validationError = validateImageFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    cancelOngoingPrediction();
    const url = URL.createObjectURL(file);
    blobUrlsRef.current.push(url);

    setError("");
    setSelectedFile(file);
    setPreviewUrl(url);
    setActiveSampleKey(null);
    setResult(null);

    if (autoPredict) {
      runPrediction(file, url, null);
    }
  };

  const handleSelectSample = async (sample) => {
    cancelOngoingPrediction();
    setError("");
    setActiveSampleKey(sample.key);
    setPreviewUrl(sample.file);
    setResult(null);

    try {
      const res = await fetch(sample.file);
      if (!res.ok) {
        throw new Error("Không tải được ảnh mẫu.");
      }
      const blob = await res.blob();
      const file = new File([blob], `sample_${sample.key}.jpg`, {
        type: blob.type || "image/jpeg",
      });
      setSelectedFile(file);
      await runPrediction(file, sample.file, sample.key);
    } catch (err) {
      setError(err.message || "Không tải được ảnh mẫu.");
    }
  };

  const handleClear = () => {
    cancelOngoingPrediction();
    setLoading(false);
    setSelectedFile(null);
    setPreviewUrl("");
    setActiveSampleKey(null);
    setResult(null);
    setError("");
  };

  const handleSelectHistory = (item) => {
    cancelOngoingPrediction();
    setLoading(false);
    setError("");
    setSelectedFile(item.file);
    setPreviewUrl(item.thumbUrl);
    setActiveSampleKey(item.sampleKey);
    setResult(item.result);
  };

  const handleClearHistory = () => {
    setHistory([]);
    setHistoryTab("classified");
  };

  return (
    <div className="page-layout">
      <HeaderBar
        connectionState={connectionState}
        onRetry={() => checkBackendHealth()}
      />

      <main className="workspace-container">
        <div className="workspace-surface">
          <ImageInputPanel
            selectedFile={selectedFile}
            previewUrl={previewUrl}
            activeSampleKey={activeSampleKey}
            loading={loading}
            onSelectFile={handleSelectFile}
            onSelectSample={handleSelectSample}
            onPredict={() => runPrediction(selectedFile, previewUrl, activeSampleKey)}
            onClear={handleClear}
            onCameraError={(msg) => setError(msg)}
          />

          <ResultPanel result={result} loading={loading} error={error} />
        </div>

        <HistoryTable
          items={history}
          activeTab={historyTab}
          onChangeTab={setHistoryTab}
          onSelectItem={handleSelectHistory}
          onClearHistory={handleClearHistory}
        />
      </main>

      <footer className="page-footer">Nhóm 3 - Phân tích và nhận dạng mẫu</footer>
    </div>
  );
}
