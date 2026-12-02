"""Pydantic schemas for Waste Classification REST API."""
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    model_loaded: bool = Field(..., examples=[True])
    device: str = Field(..., examples=["cpu"])
    model_name: str = Field(..., examples=["EfficientNet-B0 (Fine-tuned)"])


class ClassGuideItem(BaseModel):
    class_key: str
    label_en: str
    label_vi: str
    bin_category: str
    bin_type_code: str
    recyclable: bool
    disposal_tip: str


class ModelInfoResponse(BaseModel):
    model_name: str
    experiment_selected: str
    architecture: str
    model_size_mb: float
    num_classes: int
    class_names: List[str]
    img_size: int
    test_accuracy: float
    test_macro_f1: float
    test_macro_precision: float
    test_macro_recall: float
    avg_inference_ms_cpu: Optional[float] = None
    avg_inference_ms_gpu: Optional[float] = None
    device_in_use: str
    classes_guide: Dict[str, ClassGuideItem]


class ClassProbability(BaseModel):
    label: str = Field(..., description="Tên lớp chuẩn (tiếng Anh)")
    label_vi: str = Field(..., description="Tên lớp tiếng Việt")
    score: float = Field(..., ge=0.0, le=1.0, description="Xác suất dự đoán (0-1)")


class PredictionResponse(BaseModel):
    filename: str
    image_width: int
    image_height: int
    predicted_class: str
    predicted_label_vi: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    bin_category: str
    bin_type_code: str
    recyclable: bool
    disposal_tip: str
    probabilities: List[ClassProbability]
    inference_time_ms: float


class BatchPredictionItem(BaseModel):
    filename: str
    status: str
    prediction: Optional[PredictionResponse] = None
    error: Optional[str] = None


class BatchPredictionResponse(BaseModel):
    total: int
    succeeded: int
    failed: int
    total_time_ms: float
    results: List[BatchPredictionItem]
