# KHUNG NỘI DUNG BÁO CÁO ĐỒ ÁN (CHUẨN IN TRẮNG ĐEN)

> **Lưu ý từ giảng viên:**
> - Báo cáo in **trắng đen** — toàn bộ 11 hình biểu đồ trong `project3_notebooks/outputs/figures/` đã được thiết kế chuẩn grayscale + gạch sọc (`hatch`) độ phân giải **300 DPI**; giao diện web là **Light Mode** tương phản cao để chụp màn hình in rõ nét.
> - **Không chép full mã nguồn vào báo cáo** — chỉ sử dụng sơ đồ, bảng thông số, kết quả JSON minh họa và tối đa 3–5 dòng lệnh quan trọng nếu cần.

---

## 1. PHÁT BIỂU BÀI TOÁN

### 1.1 Bối cảnh và tính cấp thiết
- Lượng rác thải sinh hoạt đô thị ngày càng tăng, nhưng việc phân loại rác tại nguồn (hữu cơ, tái chế, rác thải còn lại) vẫn chủ yếu dựa vào thao tác thủ công, tốn thời gian và dễ nhầm lẫn.
- Ứng dụng kỹ thuật **Phân tích nhận dạng mẫu (Pattern Analysis and Recognition)** để tự động nhận dạng loại rác từ hình ảnh giúp hỗ trợ người dùng phân loại chính xác, tăng tỷ lệ tái chế và làm nền tảng cho các hệ thống thùng rác thông minh.

### 1.2 Phát biểu toán học của bài toán nhận dạng mẫu
- **Đầu vào (Pattern / Sample):** Một ảnh màu RGB chứa đối tượng rác thải $I \in \mathbb{R}^{H \times W \times 3}$.
- **Không gian đặc trưng (Feature Space):** Qua bước trích xuất đặc trưng $\phi(\cdot)$, ảnh được biểu diễn thành vector đặc trưng $\mathbf{x} = \phi(I) \in \mathbb{R}^d$.
- **Không gian nhãn (Classes):** Tập gồm $C = 7$ lớp rác thải:
  $$\mathcal{Y} = \{\text{biological}, \text{cardboard}, \text{glass}, \text{metal}, \text{paper}, \text{plastic}, \text{trash}\}$$
- **Mục tiêu:** Xây dựng bộ phân loại $f: \mathbb{R}^d \to \mathcal{Y}$ ước lượng xác suất hậu nghiệm $P(y = c \mid \mathbf{x})$ sao cho tối ưu hóa độ chính xác tổng thể và **Macro F1-score** (đặc biệt trên các lớp thiểu số), đồng thời đảm bảo thời gian suy luận đủ nhanh để triển khai thành ứng dụng web thời gian thực.

### 1.3 Các thách thức chính (liên hệ Chương 1.5 & Chương 2)
1. **Dữ liệu không cân xứng (Class Imbalance):** Lớp nhiều nhất (`glass`: 1.736 ảnh) gấp **3,83 lần** lớp ít nhất (`trash`: 453 ảnh).
2. **Nhiễu trong dữ liệu & độ tương đồng giữa các lớp:** Nền ảnh đa dạng, ánh sáng thay đổi, một số ảnh có viền padding xám, và các cặp vật liệu rất dễ nhầm lẫn như `plastic` ↔ `glass` (cùng trong suốt, phản quang) hay `paper` ↔ `cardboard`.
3. **Kiểm soát Overfitting:** Đảm bảo mô hình tổng quát hóa tốt trên ảnh thực tế thay vì học thuộc tập huấn luyện.

---

## 2. THIẾT KẾ GIẢI PHÁP

### 2.1 Chọn bộ dữ liệu (Dataset)
- **Nguồn:** Kaggle Waste Classification Dataset *(ghi rõ link Kaggle của bạn)*.
- **Quy mô sau kiểm tra làm sạch (Notebook 01):** **8.162 ảnh hợp lệ**, 0 ảnh hỏng, 0 ảnh trùng lặp chính xác (kiểm tra bằng mã băm MD5 để ngăn rò rỉ dữ liệu giữa Train và Test).
- **Bảng thống kê phân chia tập dữ liệu (Stratified Split 70% / 15% / 15%, `random_state = 42`):**

| Lớp (Class) | Tên tiếng Việt | Tổng số ảnh | Tỷ lệ (%) | Train (70%) | Validation (15%) | Test (15%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `biological` | Hữu cơ | 699 | 8,56% | 489 | 105 | 105 |
| `cardboard` | Bìa carton | 1.411 | 17,29% | 988 | 211 | 212 |
| `glass` | Thủy tinh | 1.736 | 21,27% | 1.215 | 260 | 261 |
| `metal` | Kim loại | 930 | 11,39% | 651 | 140 | 139 |
| `paper` | Giấy | 1.336 | 16,37% | 935 | 201 | 200 |
| `plastic` | Nhựa | 1.597 | 19,57% | 1.118 | 239 | 240 |
| `trash` | Rác thải khác | 453 | 5,55% | 317 | 68 | 68 |
| **Tổng cộng** | **7 lớp** | **8.162** | **100%** | **5.713** | **1.224** | **1.225** |

- **Hình chèn vào báo cáo:**
  - *Hình 2.1:* `project3_notebooks/outputs/figures/fig01_class_distribution.png` (Phân bố 7 lớp).
  - *Hình 2.2:* `project3_notebooks/outputs/figures/fig02_sample_images.png` (Ảnh mẫu đại diện 7 lớp).

### 2.2 Thiết kế xây dựng mô hình (3 thử nghiệm tiến hóa)
Pipeline nhận dạng mẫu được thiết kế theo tiến trình 3 thử nghiệm kế thừa nhau, bám sát đề cương môn học:
1. **Thử nghiệm 1 (Baseline — Đặc trưng thủ công + Bộ phân loại cổ điển):** Trích xuất đặc trưng màu sắc (`HSV Histogram + RGB Moments`), hình dạng (`HOG`), kết cấu (`LBP`) → `StandardScaler` + **PCA (95% phương sai)** → so sánh các bộ phân loại thuộc nhóm khoảng cách (**k-NN Euclidean/Cosine**), thống kê (**Gaussian Naive Bayes, LDA**) và biên cực đại (**SVM-RBF `balanced`**).
2. **Thử nghiệm 2 (Cải tiến trích xuất đặc trưng — Deep Features + Bộ phân loại cổ điển):** Giữ nguyên nhóm bộ phân loại cổ điển (k-NN, LDA, Logistic Regression, SVM-RBF) nhưng thay đặc trưng thủ công bằng vector đặc trưng 2.048 chiều trích xuất từ mạng tiền huấn luyện **ResNet50 (đóng băng)** + chuẩn hóa L2 + `StandardScaler` + **PCA (95% phương sai)** để kiểm chứng tầm quan trọng của bước biểu diễn đặc trưng.
3. **Thử nghiệm 3 (Tinh chỉnh End-to-End — Fine-tuned EfficientNet-B0):** Tinh chỉnh toàn mạng kiến trúc gọn nhẹ **EfficientNet-B0 (~15,6 MB)** theo chiến lược 2 giai đoạn kết hợp **Data Augmentation**, **Class-Weighted Cross-Entropy + Label Smoothing (0,05)**, **Dropout (0,3)** và **Early Stopping** nhằm vừa nâng độ chính xác vừa tối ưu kích thước/tốc độ cho triển khai Web API.

- **Tiêu chí đánh giá:** Sử dụng chung một tập Test độc lập (1.225 ảnh) với các độ đo: **Accuracy, Macro Precision, Macro Recall, Macro F1-score** (trọng tâm do mất cân bằng lớp), **Ma trận nhầm lẫn (Confusion Matrix)**, **Thời gian suy luận (ms/ảnh)** và **Kích thước mô hình (MB)**.

### 2.3 Công nghệ sử dụng (Kiến trúc hệ thống)
- **Xây dựng mô hình (Project 3):** Python 3.12, Jupyter Notebook, PyTorch 2.6 (CUDA 12.4 trên GPU RTX 3050), Torchvision, Scikit-learn, Scikit-image, Pillow, Matplotlib.
- **Triển khai REST API (Project 1 - Backend):** FastAPI, Uvicorn, Pydantic v2, mô hình nạp một lần qua cơ chế `lifespan`, hỗ trợ CORS và tài liệu tương tác Swagger UI (`/docs`).
- **Ứng dụng Demo (Project 2 - Frontend):** React 18, Vite (Node.js), giao diện 2 cột kiểu Hugging Face Spaces (kéo-thả ảnh, chụp Webcam, 7 ảnh mẫu 1-click, biểu đồ xác suất Top-7, hướng dẫn phân loại thùng rác).
- *(Nên vẽ 1 sơ đồ khối đơn giản trong Word/Draw.io: `Người dùng (Browser)` ↔ `Project 2: React + Vite (:5173)` — HTTP JSON / FormData → `Project 1: FastAPI (:8000)` → `Model EfficientNet-B0 (.pth)`).*

---

## 3. KẾT QUẢ CÁC THỬ NGHIỆM XÂY DỰNG MÔ HÌNH

### 3.1 Thử nghiệm 1: Đặc trưng thủ công (HSV + HOG + LBP) + PCA + Bộ phân loại cổ điển
- **Các bước chính:** Resize ảnh `96×96` (màu) & `64×64` (xám) → trích xuất vector **1.846 chiều** (54 màu + 1.764 HOG + 28 LBP) → `StandardScaler` → **PCA giữ 95% phương sai còn 504 chiều** (*chèn `fig03_exp1_pca_variance.png`*).
- **Kết quả chọn bộ phân loại trên tập Validation (1.224 ảnh):**

| Bộ phân loại | Val Accuracy | Val Macro Precision | Val Macro Recall | Val Macro F1 | Thời gian train (s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Gaussian Naive Bayes | 42,57% | 45,22% | 40,98% | 41,16% | 0,02 |
| k-NN (k=5, Euclidean) | 54,25% | 53,34% | 52,43% | 52,51% | 0,01 |
| LDA (Phân phối chuẩn) | 58,50% | 56,30% | 56,33% | 56,23% | 0,35 |
| k-NN (k=7, Cosine) | 58,66% | 57,14% | 57,12% | 56,93% | 0,00 |
| SVM-RBF (C=1, balanced) | 62,34% | 61,77% | 62,05% | 61,38% | 21,04 |
| **SVM-RBF (C=5, balanced)** | **65,93%** | **66,27%** | **63,86%** | **64,46%** | 25,07 |

- **Kết quả trên tập Test (SVM-RBF C=5, balanced):** Accuracy **65,71%**, Macro F1 **64,15%**, thời gian suy luận **7,78 ms/ảnh (CPU)**, kích thước **15,33 MB**.
- **Nhận xét:** Khoảng cách Cosine vượt trội Euclidean cho k-NN trong không gian nhiều chiều; tuy nhiên đặc trưng thủ công còn hạn chế mạnh ở các lớp khó như `trash` (F1 51,85%) và `metal` (F1 54,12%), dễ nhầm `glass` ↔ `plastic` (*chèn `fig04_exp1_confusion_matrix.png`*).

### 3.2 Thử nghiệm 2: Trích xuất đặc trưng sâu (ResNet50 đóng băng) + PCA + Bộ phân loại cổ điển
- **Các bước chính:** Chuẩn hóa ảnh theo ImageNet → trích xuất vector **2.048 chiều** bằng **ResNet50 (IMAGENET1K_V2)** đóng băng → L2 Normalization → `StandardScaler` → **PCA giữ 95% phương sai còn 1.302 chiều** (*chèn `fig05_exp2_pca_variance.png`*).
- **Kết quả chọn bộ phân loại trên tập Validation (1.224 ảnh):**

| Bộ phân loại | Val Accuracy | Val Macro Precision | Val Macro Recall | Val Macro F1 | Thời gian train (s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| k-NN (k=9, Cosine) | 90,03% | 89,01% | 89,87% | 89,36% | 0,01 |
| LDA (Phân phối chuẩn) | 91,42% | 90,75% | 90,51% | 90,54% | 1,21 |
| Logistic Regression (C=0,5, balanced) | 91,42% | 90,85% | 90,95% | 90,86% | 0,36 |
| SVM-RBF (C=2, balanced) | 91,83% | 90,85% | 90,94% | 90,79% | 39,67 |
| **SVM-RBF (C=5, balanced)** | **91,91%** | **91,07%** | **90,99%** | **90,91%** | 40,02 |

- **Kết quả trên tập Test (ResNet50 + SVM-RBF C=5, balanced):** Accuracy **93,06%**, Macro F1 **92,91%** (tăng **+28,76%** so với TN1), suy luận **52,11 ms/ảnh (CPU)** / **21,21 ms (GPU)**, tổng kích thước triển khai **127,58 MB** (*chèn `fig06_exp2_confusion_matrix.png`*).
- **Nhận xét:** Chất lượng trích xuất đặc trưng là yếu tố quyết định — ngay cả k-NN Cosine cũng đạt tới 89,36% Val Macro F1. Tuy vậy, mô hình nặng (~127,6 MB) và độ trễ CPU cao (52 ms), chưa tối ưu để đóng gói triển khai web.

### 3.3 Thử nghiệm 3: Fine-tuning End-to-End EfficientNet-B0
- **Các bước chính:**
  - Data Augmentation (`RandomResizedCrop 224`, `RandomHorizontalFlip`, `RandomRotation ±15°`, `ColorJitter`).
  - Hàm mất mát `CrossEntropyLoss` kết hợp **trọng số lớp căn bậc hai nghịch đảo tần suất** và `label_smoothing = 0,05`.
  - Huấn luyện 2 giai đoạn bằng Mixed Precision FP16 trên GPU RTX 3050: Giai đoạn 1 (3 epochs, warmup lớp phân loại, `lr = 1e-3`) → Giai đoạn 2 (mở băng toàn mạng, backbone `lr = 1,5e-4`, head `lr = 5e-4`, `CosineAnnealingLR`, `Dropout 0,3`, `Weight Decay 1e-4`, Early Stopping `patience = 4`). Dừng tối ưu sau 14 epochs (13,76 phút), đạt Best Val Macro F1 **92,78%** (*chèn `fig07_exp3_learning_curves.png`*).
- **Kết quả trên tập Test (1.225 ảnh):** Accuracy **94,61%**, Macro Precision **94,74%**, Macro Recall **94,86%**, **Macro F1 94,78%**, suy luận **28,89 ms/ảnh (CPU)** / **10,74 ms (GPU)**, kích thước chỉ **15,61 MB** (*chèn `fig08_exp3_confusion_matrix.png`*).

### 3.4 Đánh giá tổng hợp 3 thử nghiệm và lựa chọn mô hình làm sản phẩm
- *Chèn `fig09_comparison_overall.png` và `fig10_comparison_per_class_f1.png`.*

| Tiêu chí (Tập Test = 1.225 ảnh) | TN1: Handcrafted + SVM | TN2: ResNet50 + SVM | TN3: Fine-tuned EfficientNet-B0 |
| :--- | :---: | :---: | :---: |
| Accuracy | 65,71% | 93,06% | **94,61%** |
| Macro Precision | 66,14% | 92,91% | **94,74%** |
| Macro Recall | 63,51% | 93,03% | **94,86%** |
| **Macro F1-score** | 64,15% | 92,91% | **94,78%** |
| F1 lớp thiểu số (`trash`, 68 mẫu) | 51,85% | 91,60% | **92,65%** |
| Thời gian suy luận 1 ảnh (CPU) | **7,78 ms** | 52,11 ms | 28,89 ms *(10,74 ms GPU)* |
| Dung lượng mô hình triển khai | **15,33 MB** | 127,58 MB | **15,61 MB** |

- **Kết luận lựa chọn mô hình:** Chọn mô hình của **Thử nghiệm 3 (Fine-tuned EfficientNet-B0)** để triển khai vào Project 1 (FastAPI) vì đồng thời đạt **độ chính xác và Macro F1 cao nhất (94,78%)**, cải thiện đồng đều trên cả lớp thiểu số `trash` (92,65%), **nhẹ hơn 8,2 lần** (15,61 MB so với 127,58 MB) và **nhanh hơn 1,8 lần trên CPU** so với Thử nghiệm 2.
- **Phân tích lỗi tiêu biểu (chèn `fig11_error_analysis.png`):** Trong 66 ca đoán sai / 1.225 ảnh (5,39%), phần lớn bắt nguồn từ ảnh chứa nhiều vật liệu hỗn hợp cùng lúc (ví dụ chai sữa nhựa đặt cạnh hộp sữa carton, hũ thủy tinh chụp cận cảnh nắp kim loại lớn) hoặc nhựa tối màu trong suốt giống thủy tinh.

---

## 4. KẾT QUẢ CỦA SẢN PHẨM

### 4.1 Các REST API Endpoint (Project 1 — FastAPI)
*Chụp màn hình Swagger UI tại `http://127.0.0.1:8000/docs` chèn vào báo cáo.*

| Method | Endpoint | Đầu vào (Input) | Đầu ra (Output JSON) | Chức năng |
| :---: | :--- | :--- | :--- | :--- |
| `GET` | `/health` | Không | `{status, model_loaded, device, model_name}` | Kiểm tra trạng thái sống của server và mô hình |
| `GET` | `/model-info` | Không | Thông tin kiến trúc, 7 lớp, chỉ số Test Accuracy/F1 | Cung cấp metadata cho Frontend |
| `POST` | `/predict` | `file` (ảnh JPG/PNG/WEBP), `top_k` (1–7) | `predicted_class`, `confidence`, `bin_category`, `disposal_tip`, `probabilities[]`, `inference_time_ms` | Phân loại 1 ảnh rác |
| `POST` | `/predict-batch` | `files[]` (tối đa 10 ảnh) | Tổng số ảnh thành công/lỗi + mảng kết quả từng ảnh | Phân loại hàng loạt |

### 4.2 Màn hình ứng dụng Web Demo (Project 2 — React + Node.js)
*Chụp 2–3 màn hình ứng dụng tại `http://127.0.0.1:5173` (đã thiết kế nền sáng Light Mode in trắng đen rõ chữ):*
1. Màn hình chính trước khi dự đoán (hiển thị trạng thái API sẵn sàng, vùng kéo thả ảnh, nút Webcam và thanh 7 ảnh mẫu).
2. Màn hình kết quả sau khi bấm chọn 1 ảnh mẫu (ví dụ `Nhựa` hoặc `Hữu cơ`) hiển thị tên lớp, độ tin cậy %, hộp hướng dẫn phân loại thùng rác, thanh xác suất 7 lớp và phần mở rộng xem JSON gốc từ API.

---

## 5. HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN

### 5.1 Hạn chế
1. **Bài toán phân loại đơn nhãn (Single-label Classification):** Mỗi ảnh chỉ gán 1 nhãn rác duy nhất, nên khi ảnh thực tế chứa đồng thời nhiều món rác khác loại (như ca lỗi chai nhựa đặt cạnh hộp carton trong Hình 11), mô hình buộc phải chọn 1 lớp nổi trội hơn.
2. **Mất cân bằng và đặc thù dữ liệu:** Lớp `trash` chỉ có 453 ảnh gốc và đa dạng chủng loại; nhiều ảnh trong bộ dữ liệu Kaggle có sẵn viền letterbox xám hoặc ánh sáng phòng chụp khác với rác thực tế tại Việt Nam.
3. **Nhạy cảm với vật liệu khó phân biệt bằng thị giác thuần túy:** Chai nhựa tối màu/trong suốt và chai thủy tinh, hoặc nắp kim loại lớn trên hũ thủy tinh vẫn còn một tỷ lệ nhỏ nhầm lẫn.

### 5.2 Hướng phát triển
1. **Mở rộng sang Phát hiện đa đối tượng (Object Detection):** Tận dụng chính bộ nhãn bounding box (`labels/*.txt`) sẵn có trong dataset để huấn luyện **YOLOv8 / YOLOv11**, cho phép khoanh vùng và đếm nhiều vật thể rác khác nhau trong cùng một khung hình.
2. **Bổ sung dữ liệu thực tế tại Việt Nam:** Thu thập thêm ảnh rác thải đặc trưng trong nước (hộp xốp, ly trà sữa, vỏ lon bia/nước ngọt nội địa, túi nilon) và áp dụng học tăng cường dữ liệu theo điều kiện thiếu sáng.
3. **Đóng gói & triển khai thực tế:** Tối ưu hóa mô hình sang định dạng **ONNX Runtime / TensorRT**, đóng gói hệ thống bằng **Docker Compose** (FastAPI + Nginx/React) hoặc nhúng lên thiết bị biên (**Raspberry Pi / Jetson Nano**) tích hợp cảm biến cho mô hình thùng rác phân loại tự động.
