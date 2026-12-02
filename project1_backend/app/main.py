"""
Project 1: FastAPI REST API for 7-Class Waste Image Classification.
Follows the lifecycle & dependency pattern from 'Building Data Science Applications with FastAPI'.
"""
from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, File, HTTPException, Query, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware

from .model_service import WasteClassifierService
from .schemas import (
    BatchPredictionItem,
    BatchPredictionResponse,
    ClassGuideItem,
    HealthResponse,
    ModelInfoResponse,
    PredictionResponse,
)
from .waste_guide import WASTE_GUIDE

classifier_service = WasteClassifierService()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    classifier_service.load()
    yield


app = FastAPI(
    title="Waste Recognition API — Phân loại rác thải (7 lớp)",
    description=(
        "REST API triển khai mô hình học máy nhận dạng rác thải (Học phần Phân tích nhận dạng mẫu - 841453). "
        "Nhận đầu vào là ảnh rác và trả về dữ liệu JSON gồm nhãn dự đoán, xác suất phân bố và hướng dẫn phân loại."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["System"])
def root():
    return {
        "service": "Waste Recognition FastAPI Backend",
        "version": "1.0.0",
        "docs_url": "/docs",
        "endpoints": ["GET /health", "GET /model-info", "POST /predict", "POST /predict-batch"],
    }


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(
        status="ok" if classifier_service.is_loaded else "degraded",
        model_loaded=classifier_service.is_loaded,
        device=str(classifier_service.device),
        model_name=classifier_service.metadata.get("model_name", "unknown"),
    )


@app.get("/model-info", response_model=ModelInfoResponse, tags=["Model"])
def get_model_info():
    if not classifier_service.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Mô hình chưa sẵn sàng.",
        )
    meta = classifier_service.metadata
    classes_guide = {
        cname: ClassGuideItem(class_key=cname, **WASTE_GUIDE[cname])
        for cname in classifier_service.class_names
    }
    return ModelInfoResponse(
        model_name=meta["model_name"],
        experiment_selected=meta["experiment_selected"],
        architecture=meta["architecture"],
        model_size_mb=meta["model_size_mb"],
        num_classes=meta["num_classes"],
        class_names=meta["class_names"],
        img_size=meta["img_size"],
        test_accuracy=meta["test_accuracy"],
        test_macro_f1=meta["test_macro_f1"],
        test_macro_precision=meta["test_macro_precision"],
        test_macro_recall=meta["test_macro_recall"],
        avg_inference_ms_cpu=meta.get("avg_inference_ms_cpu"),
        avg_inference_ms_gpu=meta.get("avg_inference_ms_gpu"),
        device_in_use=str(classifier_service.device),
        classes_guide=classes_guide,
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Inference"])
async def predict_waste(
    file: UploadFile = File(..., description="Ảnh rác thải cần phân loại (JPG, PNG, WEBP)"),
    top_k: int = Query(default=7, ge=1, le=7, description="Số lớp xác suất cao nhất cần trả về"),
):
    if not classifier_service.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Mô hình chưa được nạp.",
        )

    raw_bytes = await file.read()
    try:
        result = classifier_service.predict_bytes(
            raw_bytes=raw_bytes,
            filename=file.filename or "upload.jpg",
            top_k=top_k,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return PredictionResponse(**result)


@app.post("/predict-batch", response_model=BatchPredictionResponse, tags=["Inference"])
async def predict_waste_batch(
    files: List[UploadFile] = File(..., description="Danh sách ảnh rác cần phân loại (tối đa 10 ảnh/lần)"),
    top_k: int = Query(default=3, ge=1, le=7),
):
    if not classifier_service.is_loaded:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Mô hình chưa được nạp.",
        )
    if len(files) == 0 or len(files) > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vui lòng gửi từ 1 đến 10 ảnh trong một yêu cầu batch.",
        )

    t0 = time.perf_counter()
    items: List[BatchPredictionItem] = []
    succeeded = 0
    failed = 0

    for f in files:
        fname = f.filename or "unknown.jpg"
        raw_bytes = await f.read()
        try:
            pred = classifier_service.predict_bytes(raw_bytes=raw_bytes, filename=fname, top_k=top_k)
            items.append(BatchPredictionItem(filename=fname, status="ok", prediction=PredictionResponse(**pred)))
            succeeded += 1
        except ValueError as exc:
            items.append(BatchPredictionItem(filename=fname, status="error", error=str(exc)))
            failed += 1

    return BatchPredictionResponse(
        total=len(files),
        succeeded=succeeded,
        failed=failed,
        total_time_ms=round((time.perf_counter() - t0) * 1000.0, 2),
        results=items,
    )
