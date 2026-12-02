# Đồ án Nhận dạng & Phân loại Rác thải (7 lớp)

- **Học phần:** Phân tích nhận dạng mẫu (`841453`) — Khoa Công nghệ Thông tin, Trường Đại học Sài Gòn
- **Bài toán:** Phân loại ảnh rác thải vào 7 lớp (`biological`, `cardboard`, `glass`, `metal`, `paper`, `plastic`, `trash`) và đề xuất thùng rác / hướng dẫn xử lý.

---

## 1. Cấu trúc 3 Project nộp bài

```text
TrashPR/
├── project1_backend/          # Project 1: FastAPI REST API (Backend - No UI)
│   ├── app/
│   │   ├── main.py            # Khởi tạo FastAPI, lifespan, CORS & các REST endpoints
│   │   ├── model_service.py   # Load model EfficientNet-B0, tiền xử lý ảnh & suy luận
│   │   ├── schemas.py         # Pydantic schemas cho Input/Output JSON
│   │   └── waste_guide.py     # Bảng ánh xạ 7 lớp -> nhóm thùng rác & hướng dẫn tái chế
│   ├── models/                # Trọng số mô hình đã huấn luyện (~15.61 MB) + metadata
│   ├── tests/test_api.py      # Bộ kiểm thử tự động API bằng pytest
│   └── requirements.txt
├── project2_frontend/         # Project 2: React + Vite (Node.js) Demo kiểu Hugging Face Space
│   ├── public/samples/        # 7 ảnh mẫu kiểm thử nhanh (1 ảnh/lớp)
│   ├── src/                   # Giao diện Light Mode (dễ chụp đưa vào báo cáo in trắng đen)
│   └── package.json
├── project3_notebooks/        # Project 3: Jupyter Notebooks xây dựng & thử nghiệm mô hình
│   ├── pr_utils.py            # Hằng số lớp, tính chỉ số đánh giá & vẽ biểu đồ chuẩn in trắng đen
│   ├── 01_eda_and_preprocess.ipynb
│   ├── 02_exp1_classical_pr.ipynb
│   ├── 03_exp2_deep_features_ml.ipynb
│   ├── 04_exp3_finetune_cnn.ipynb
│   ├── 05_compare_and_export.ipynb
│   ├── outputs/               # Biểu đồ (300 DPI), file kết quả JSON, splits.csv
│   └── requirements.txt
├── report/
│   └── KHUNG_BAO_CAO_WORD.md  # Dàn ý & toàn bộ số liệu/bảng biểu sẵn sàng dán vào báo cáo Word
├── start_backend.ps1          # Script chạy nhanh Project 1 (Windows PowerShell)
├── start_frontend.ps1         # Script chạy nhanh Project 2 (Windows PowerShell)
└── README.md
```

---

## 2. Bộ dữ liệu (Dataset > 20 MB)

- Tổng dung lượng bộ dữ liệu gốc là **256,79 MB** (**8.162 ảnh**, 7 lớp: `biological` 699, `cardboard` 1.411, `glass` 1.736, `metal` 930, `paper` 1.336, `plastic` 1.597, `trash` 453).
- Vì dung lượng vượt quá **20 MB** theo quy định nộp bài, thư mục `data/` **không** được nén kèm trong file `.zip`.
- **Đường dẫn Kaggle Dataset:** `<DÁN_LINK_KAGGLE_CỦA_BẠN_VÀO_ĐÂY>`
- Nếu muốn chạy lại toàn bộ 5 notebook trong `project3_notebooks/`, tải dataset từ link Kaggle trên và giải nén vào thư mục `data/` với cấu trúc:
  `data/<tên_lớp>/images/*.jpg` (với 7 tên lớp: `biological`, `cardboard`, `glass`, `metal`, `paper`, `plastic`, `trash`).

---

## 3. Tóm tắt kết quả 3 thử nghiệm (Tập Test cố định = 1.225 ảnh)

| Thử nghiệm | Mô tả phương pháp | Accuracy | Macro Precision | Macro Recall | Macro F1 | Latency CPU | Kích thước |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **TN 1** | Đặc trưng thủ công (HSV+HOG+LBP, 1.846d) + PCA (504d) + SVM-RBF (`balanced`) | 65,71% | 66,14% | 63,51% | 64,15% | 7,78 ms | 15,33 MB |
| **TN 2** | Deep Features (ResNet50 đóng băng, 2.048d) + PCA (1.302d) + SVM-RBF (`balanced`) | 93,06% | 92,91% | 93,03% | 92,91% | 52,11 ms | 127,58 MB |
| **TN 3 (Chọn)** | **Fine-tuned EfficientNet-B0** (Data Augmentation + Class Weights + Label Smoothing) | **94,61%** | **94,74%** | **94,86%** | **94,78%** | **28,89 ms** *(10,74 ms GPU)* | **15,61 MB** |

---

## 4. Hướng dẫn cài đặt & chạy sản phẩm

### Yêu cầu môi trường
- Python 3.10–3.12 (khuyến nghị Python 3.12)
- Node.js 18+ (khuyến nghị 20/24 LTS)

### Bước 1: Tạo môi trường ảo `.venv` và cài thư viện Python (nếu chưa có)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r project1_backend/requirements.txt
# (Tùy chọn nếu muốn chạy lại Jupyter Notebooks ở Project 3)
pip install -r project3_notebooks/requirements.txt
```

### Bước 2: Chạy Project 1 — FastAPI Backend (cổng `8000`)
```powershell
cd project1_backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- Swagger UI (tài liệu & test API trực tiếp): `http://127.0.0.1:8000/docs`
- Các endpoint chính:
  - `GET /health` — Kiểm tra trạng thái server và model
  - `GET /model-info` — Thông tin kiến trúc, 7 lớp và chỉ số kiểm thử
  - `POST /predict` — Gửi 1 ảnh rác (`multipart/form-data`, trường `file`) → trả JSON kết quả phân loại
  - `POST /predict-batch` — Gửi tối đa 10 ảnh rác cùng lúc → trả JSON danh sách kết quả
- Chạy kiểm thử tự động Backend:
  ```powershell
  cd project1_backend
  ..\.venv\Scripts\python.exe -m pytest -v tests/test_api.py
  ```

### Bước 3: Chạy Project 2 — React Frontend (cổng `5173`)
Mở terminal thứ hai:
```powershell
cd project2_frontend
npm install
npm run dev
```
Truy cập ứng dụng demo tại: `http://127.0.0.1:5173`

*(Mẹo nhanh trên Windows: chỉ cần **nhấp đúp [run.bat](run.bat)** ở thư mục gốc để tự động khởi động cả Backend + Frontend và mở trình duyệt, hoặc chạy riêng `.\start_backend.ps1` và `.\start_frontend.ps1`).*

---

## 5. Checklist trước khi nén nộp `MSSV1_MSSV2_....zip`

- [ ] Đã dán **link Kaggle Dataset** thật vào mục 2 của `README.md` và Mục 2 báo cáo Word.
- [ ] Đã bỏ các thư mục nặng trước khi nén: `data/`, `.venv/`, `project2_frontend/node_modules/`, `project2_frontend/dist/`, `__pycache__/`, `project3_notebooks/outputs/models/exp2_best_classifier.joblib` (chỉ cần giữ mô hình triển khai `project1_backend/models/waste_classifier_efficientnet_b0.pth` ~15,6 MB!).
- [ ] Đã đưa file Word báo cáo (`*.docx`) vào gói nộp.
- [ ] Đổi tên file nén đúng quy cách `MSSV1_MSSV2_....zip`.
