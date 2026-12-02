const API_BASE = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

export async function fetchHealth(signal) {
  const res = await fetch(`${API_BASE}/health`, { signal });
  if (!res.ok) {
    throw new Error("Không thể kiểm tra trạng thái máy chủ.");
  }
  return res.json();
}

export async function predictWasteImage(file, { topK = 7, signal } = {}) {
  const formData = new FormData();
  formData.append("file", file);

  let res;
  try {
    res = await fetch(`${API_BASE}/predict?top_k=${topK}`, {
      method: "POST",
      body: formData,
      signal,
    });
  } catch (err) {
    if (err.name === "AbortError") {
      throw err;
    }
    throw new Error("Không thể kết nối máy chủ. Kiểm tra lại Backend.");
  }

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(data?.detail || "Không thể phân loại ảnh này.");
  }
  return data;
}
