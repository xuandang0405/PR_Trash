"""
Model loading and inference service for the Waste Classification FastAPI backend.
Loads the winning PyTorch model exported by Project 3 once during server startup.
"""
from __future__ import annotations

import io
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import torch
import torch.nn as nn
from PIL import Image, ImageOps, UnidentifiedImageError
from torchvision import models, transforms

from .waste_guide import WASTE_GUIDE

DEFAULT_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB


def _build_efficientnet_b0(num_classes: int) -> nn.Module:
    model = models.efficientnet_b0(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(p=0.3, inplace=True),
        nn.Linear(in_features, num_classes),
    )
    return model


class WasteClassifierService:
    """Encapsulates PyTorch checkpoint loading, preprocessing, and inference."""

    def __init__(self, models_dir: Path | None = None) -> None:
        self.models_dir = models_dir or DEFAULT_MODELS_DIR
        self.model: nn.Module | None = None
        self.device: torch.device = self._resolve_device()
        self.class_names: List[str] = []
        self.metadata: Dict[str, Any] = {}
        self.transform: transforms.Compose | None = None
        self.is_loaded: bool = False

    @staticmethod
    def _resolve_device() -> torch.device:
        pref = os.getenv("USE_GPU", "auto").strip().lower()
        if pref == "cpu":
            return torch.device("cpu")
        if pref in ("auto", "cuda", "gpu") and torch.cuda.is_available():
            return torch.device("cuda")
        return torch.device("cpu")

    def load(self) -> None:
        meta_path = self.models_dir / "model_metadata.json"
        if not meta_path.exists():
            raise FileNotFoundError(
                f"Không tìm thấy metadata tại {meta_path}. Hãy chạy Notebook 05 trong Project 3 trước."
            )

        with open(meta_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        ckpt_path = self.models_dir / self.metadata["model_file"]
        if not ckpt_path.exists():
            raise FileNotFoundError(f"Không tìm thấy file trọng số mô hình tại {ckpt_path}.")

        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=True)
        self.class_names = list(ckpt["class_names"])
        img_size = int(ckpt.get("img_size", 224))
        mean = ckpt.get("imagenet_mean", [0.485, 0.456, 0.406])
        std = ckpt.get("imagenet_std", [0.229, 0.224, 0.225])

        arch = ckpt.get("architecture", "efficientnet_b0")
        if arch != "efficientnet_b0":
            raise ValueError(f"Kiến trúc chưa hỗ trợ: {arch}")

        model = _build_efficientnet_b0(len(self.class_names))
        model.load_state_dict(ckpt["state_dict"])
        model.to(self.device)
        model.eval()

        self.model = model
        self.transform = transforms.Compose(
            [
                transforms.Resize(int(round(img_size * 256 / 224))),
                transforms.CenterCrop(img_size),
                transforms.ToTensor(),
                transforms.Normalize(mean, std),
            ]
        )

        # Warmup 1 dummy forward pass so first real request has low latency
        with torch.no_grad():
            dummy = torch.zeros((1, 3, img_size, img_size), device=self.device)
            _ = self.model(dummy)

        self.is_loaded = True

    def validate_and_decode_image(self, raw_bytes: bytes) -> Tuple[Image.Image, int, int]:
        if not raw_bytes:
            raise ValueError("Tệp ảnh rỗng.")
        if len(raw_bytes) > MAX_IMAGE_BYTES:
            raise ValueError(f"Kích thước ảnh vượt quá giới hạn {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")

        try:
            img = Image.open(io.BytesIO(raw_bytes))
            img = ImageOps.exif_transpose(img).convert("RGB")
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Tệp tải lên không phải ảnh hợp lệ (hỗ trợ JPG, PNG, WEBP, BMP).") from exc

        w, h = img.size
        if w < 8 or h < 8:
            raise ValueError("Kích thước ảnh quá nhỏ để nhận dạng.")
        return img, w, h

    def predict_bytes(self, raw_bytes: bytes, filename: str = "upload.jpg", top_k: int = 7) -> Dict[str, Any]:
        if not self.is_loaded or self.model is None or self.transform is None:
            raise RuntimeError("Mô hình chưa được nạp vào bộ nhớ.")

        img, w, h = self.validate_and_decode_image(raw_bytes)
        k = max(1, min(int(top_k), len(self.class_names)))

        t0 = time.perf_counter()
        tensor = self.transform(img).unsqueeze(0).to(self.device)
        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0].detach().cpu().tolist()
        if self.device.type == "cuda":
            torch.cuda.synchronize()
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        ranked = sorted(
            zip(self.class_names, probs),
            key=lambda item: item[1],
            reverse=True,
        )
        top_label, top_score = ranked[0]
        guide = WASTE_GUIDE[top_label]

        return {
            "filename": filename,
            "image_width": w,
            "image_height": h,
            "predicted_class": top_label,
            "predicted_label_vi": guide["label_vi"],
            "confidence": round(float(top_score), 4),
            "bin_category": guide["bin_category"],
            "bin_type_code": guide["bin_type_code"],
            "recyclable": guide["recyclable"],
            "disposal_tip": guide["disposal_tip"],
            "probabilities": [
                {
                    "label": lbl,
                    "label_vi": WASTE_GUIDE[lbl]["label_vi"],
                    "score": round(float(sc), 4),
                }
                for lbl, sc in ranked[:k]
            ],
            "inference_time_ms": round(elapsed_ms, 2),
        }
