"""Automated API tests for Project 1 FastAPI Backend."""
import io
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

SAMPLES_DIR = Path(__file__).resolve().parents[2] / "project2_frontend" / "public" / "samples"


def _make_dummy_jpeg_bytes() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (224, 224), color=(180, 140, 100)).save(buf, format="JPEG")
    return buf.getvalue()


def test_health_and_model_info():
    with TestClient(app) as client:
        r_health = client.get("/health")
        assert r_health.status_code == 200
        h = r_health.json()
        assert h["status"] == "ok"
        assert h["model_loaded"] is True

        r_info = client.get("/model-info")
        assert r_info.status_code == 200
        info = r_info.json()
        assert info["num_classes"] == 7
        assert len(info["class_names"]) == 7
        assert info["test_macro_f1"] > 0.5


def test_predict_valid_image():
    sample_path = SAMPLES_DIR / "sample_plastic.jpg"
    img_bytes = sample_path.read_bytes() if sample_path.exists() else _make_dummy_jpeg_bytes()
    with TestClient(app) as client:
        res = client.post(
            "/predict",
            files={"file": ("sample_plastic.jpg", img_bytes, "image/jpeg")},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["predicted_class"] in [
            "biological",
            "cardboard",
            "glass",
            "metal",
            "paper",
            "plastic",
            "trash",
        ]
        assert 0.0 <= body["confidence"] <= 1.0
        assert len(body["probabilities"]) == 7
        assert body["inference_time_ms"] > 0


def test_predict_invalid_file_returns_400():
    with TestClient(app) as client:
        res = client.post(
            "/predict",
            files={"file": ("not_an_image.txt", b"hello world", "text/plain")},
        )
        assert res.status_code == 400


def test_predict_batch():
    img_bytes = _make_dummy_jpeg_bytes()
    with TestClient(app) as client:
        res = client.post(
            "/predict-batch",
            files=[
                ("files", ("a.jpg", img_bytes, "image/jpeg")),
                ("files", ("bad.txt", b"invalid", "text/plain")),
            ],
        )
        assert res.status_code == 200
        body = res.json()
        assert body["total"] == 2
        assert body["succeeded"] == 1
        assert body["failed"] == 1
