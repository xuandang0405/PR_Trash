"""
Shared utilities for Project 3 (Pattern Analysis & Recognition - Waste Classification).
Provides deterministic constants, metrics computation, and black-and-white print-ready plotting.
"""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any, Dict, List, Sequence

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

# Deterministic class order (alphabetical, matches folder names in d:/TrashPR/data)
CLASS_NAMES: List[str] = [
    "biological",
    "cardboard",
    "glass",
    "metal",
    "paper",
    "plastic",
    "trash",
]

CLASS_LABELS_VI: Dict[str, str] = {
    "biological": "Hữu cơ",
    "cardboard": "Bìa carton",
    "glass": "Thủy tinh",
    "metal": "Kim loại",
    "paper": "Giấy",
    "plastic": "Nhựa",
    "trash": "Rác khác",
}

CLASS_TO_IDX: Dict[str, int] = {name: i for i, name in enumerate(CLASS_NAMES)}
IDX_TO_CLASS: Dict[int, str] = {i: name for i, name in enumerate(CLASS_NAMES)}

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
FIGURES_DIR = OUTPUT_DIR / "figures"
MODELS_DIR = OUTPUT_DIR / "models"
METRICS_DIR = OUTPUT_DIR / "metrics"
SPLITS_CSV = OUTPUT_DIR / "splits.csv"


def ensure_dirs() -> None:
    for d in (OUTPUT_DIR, FIGURES_DIR, MODELS_DIR, METRICS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def seed_everything(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
            torch.backends.cudnn.deterministic = True
            torch.backends.cudnn.benchmark = False
    except ImportError:
        pass


def configure_bw_matplotlib() -> None:
    """Configure matplotlib for crisp, black-and-white print-friendly figures."""
    plt.rcParams.update(
        {
            "figure.dpi": 130,
            "savefig.dpi": 300,
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.edgecolor": "black",
            "axes.linewidth": 0.9,
            "axes.grid": True,
            "grid.color": "#BDBDBD",
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "legend.frameon": True,
            "legend.edgecolor": "black",
            "legend.facecolor": "white",
        }
    )


def evaluate_predictions(
    y_true: Sequence[int],
    y_pred: Sequence[int],
    class_names: Sequence[str] = CLASS_NAMES,
) -> Dict[str, Any]:
    """Compute standard Pattern Recognition evaluation metrics."""
    y_true_arr = np.asarray(y_true)
    y_pred_arr = np.asarray(y_pred)
    labels = list(range(len(class_names)))

    acc = float(accuracy_score(y_true_arr, y_pred_arr))
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true_arr, y_pred_arr, labels=labels, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true_arr, y_pred_arr, labels=labels, average="weighted", zero_division=0
    )
    per_p, per_r, per_f1, per_sup = precision_recall_fscore_support(
        y_true_arr, y_pred_arr, labels=labels, average=None, zero_division=0
    )
    cm = confusion_matrix(y_true_arr, y_pred_arr, labels=labels)

    per_class: Dict[str, Dict[str, Any]] = {}
    for idx, cname in enumerate(class_names):
        per_class[cname] = {
            "precision": round(float(per_p[idx]), 4),
            "recall": round(float(per_r[idx]), 4),
            "f1": round(float(per_f1[idx]), 4),
            "support": int(per_sup[idx]),
        }

    return {
        "accuracy": round(acc, 4),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "macro_f1": round(float(macro_f1), 4),
        "weighted_precision": round(float(weighted_p), 4),
        "weighted_recall": round(float(weighted_r), 4),
        "weighted_f1": round(float(weighted_f1), 4),
        "per_class": per_class,
        "confusion_matrix": cm.tolist(),
        "classification_report": classification_report(
            y_true_arr,
            y_pred_arr,
            labels=labels,
            target_names=list(class_names),
            digits=4,
            zero_division=0,
        ),
    }


def plot_confusion_matrix_bw(
    cm: np.ndarray | List[List[int]],
    class_names: Sequence[str] = CLASS_NAMES,
    title: str = "Ma trận nhầm lẫn (Confusion Matrix)",
    save_path: Path | None = None,
) -> plt.Figure:
    """Plot a grayscale confusion matrix with counts and row-normalized percentages."""
    configure_bw_matplotlib()
    cm_arr = np.asarray(cm, dtype=int)
    row_sums = cm_arr.sum(axis=1, keepdims=True)
    cm_pct = np.divide(cm_arr, np.maximum(row_sums, 1)) * 100.0

    fig, ax = plt.subplots(figsize=(8.2, 6.8))
    im = ax.imshow(cm_pct, interpolation="nearest", cmap="Greys", vmin=0, vmax=100)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Tỷ lệ nhận dạng theo hàng (%)", fontsize=9)

    ax.set(
        xticks=np.arange(len(class_names)),
        yticks=np.arange(len(class_names)),
        xticklabels=class_names,
        yticklabels=class_names,
        title=title,
        ylabel="Nhãn thực tế (True Label)",
        xlabel="Nhãn dự đoán (Predicted Label)",
    )
    ax.grid(False)
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")

    for i in range(cm_arr.shape[0]):
        for j in range(cm_arr.shape[1]):
            pct = cm_pct[i, j]
            count = cm_arr[i, j]
            text_color = "white" if pct >= 52.0 else "black"
            ax.text(
                j,
                i,
                f"{count}\n({pct:.1f}%)",
                ha="center",
                va="center",
                color=text_color,
                fontsize=8.5,
                fontweight="bold" if i == j else "normal",
            )

    fig.tight_layout()
    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, bbox_inches="tight", dpi=300)
    return fig


def save_json(data: Dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(path: Path) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
