"""Build the waste-recognition project report from the checked-in project artifacts."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(r"D:\TrashPR")
REPORT = ROOT / "report"
FIG = ROOT / "project3_notebooks" / "outputs" / "figures"
MET = ROOT / "project3_notebooks" / "outputs" / "metrics"
LOGO = ROOT / "project3_notebooks" / "report_assets" / "IM14.jpg"
OUT = REPORT / "Bao_cao_do_an_nhan_dien_rac_thai.docx"
PAGE_MAP = REPORT / "page_map.json"

eda = json.loads((MET / "eda_summary.json").read_text(encoding="utf-8"))
exp1 = json.loads((MET / "exp1_results.json").read_text(encoding="utf-8"))
exp2 = json.loads((MET / "exp2_results.json").read_text(encoding="utf-8"))
exp3 = json.loads((MET / "exp3_results.json").read_text(encoding="utf-8"))
comparison = json.loads((MET / "comparison_summary.json").read_text(encoding="utf-8"))
page_map = json.loads(PAGE_MAP.read_text(encoding="utf-8")) if PAGE_MAP.exists() else {}

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.3)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(2.8)
sec.right_margin = Cm(2.0)
sec.header_distance = Cm(1.0)
sec.footer_distance = Cm(1.0)
sec.different_first_page_header_footer = True

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.font.color.rgb = RGBColor(0, 0, 0)
normal.paragraph_format.line_spacing = 1.25
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.first_line_indent = Cm(0.55)
for name, size, before, after in [("Title", 18, 0, 8), ("Heading 1", 15, 14, 8), ("Heading 2", 13, 10, 5), ("Heading 3", 12, 8, 4)]:
    st = doc.styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.first_line_indent = Cm(0)
for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.paragraph_format.first_line_indent = Cm(0)
run = footer.add_run()
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), "PAGE")
run._r.addnext(fld)

figures: list[str] = []
tables: list[str] = []
chapters: list[str] = []
current_chapter = 0


def add_para(text: str, *, bold_lead: str | None = None, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if bold_lead and text.startswith(bold_lead):
        p.add_run(bold_lead).bold = True
        p.add_run(text[len(bold_lead):])
    else:
        p.add_run(text)
    return p


def add_bullet(text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(text)
    return p


def add_heading(text: str, level=1):
    p = doc.add_paragraph(text, style=f"Heading {level}")
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def add_part(number: str, title: str):
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Cm(8)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(f"PHẦN {number}\n{title.upper()}")
    r.bold = True
    r.font.size = Pt(20)
    doc.add_page_break()


def add_chapter(number: int, title: str):
    global current_chapter
    current_chapter = number
    key = f"Chương {number}: {title.upper()}"
    chapters.append(key)
    add_heading(key, 1)


def sub(number: str, title: str):
    add_heading(f"{current_chapter}.{number} {title}", 2)


def set_cell_text(cell, text: str, bold=False):
    cell.text = str(text)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for p in cell.paragraphs:
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            r.font.bold = bold


def add_table(caption: str, headers: list[str], rows: list[list[str]], widths=None):
    label = f"Bảng {current_chapter}.{1 + sum(x.startswith(f'Bảng {current_chapter}.') for x in tables)}: {caption}" if current_chapter else f"Bảng {len(tables)+1}: {caption}"
    tables.append(label)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.add_run(label).bold = True
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    if widths:
        for c, w in zip(t.rows[0].cells, widths):
            c.width = Cm(w)
    for i, h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i], h, True)
        tcPr = t.rows[0].cells[i]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:fill"), "E6E6E6")
        tcPr.append(shd)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            set_cell_text(cells[i], str(val))
    trPr = t.rows[0]._tr.get_or_add_trPr()
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    trPr.append(repeat)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def add_figure(filename: str, caption: str, width_cm=14.8):
    label = f"Hình {current_chapter}.{1 + sum(x.startswith(f'Hình {current_chapter}.') for x in figures)}: {caption}"
    figures.append(label)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / filename if (FIG / filename).exists() else REPORT / "screenshots" / filename), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_after = Pt(10)
    r = cap.add_run(label)
    r.italic = True
    r.font.size = Pt(10)


def front_heading(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(16)


# Cover: a bordered cell preserves the double-frame visual of the supplied PDF.
cover = doc.add_table(rows=1, cols=1)
cover.alignment = WD_TABLE_ALIGNMENT.CENTER
cover.autofit = False
cell = cover.cell(0, 0)
cell.width = Cm(16.2)
tcPr = cell._tc.get_or_add_tcPr()
borders = OxmlElement("w:tcBorders")
for edge in ["top", "left", "bottom", "right"]:
    e = OxmlElement(f"w:{edge}")
    e.set(qn("w:val"), "double")
    e.set(qn("w:sz"), "16")
    e.set(qn("w:color"), "000000")
    borders.append(e)
tcPr.append(borders)

def cover_line(text="", size=12, bold=False, space=0, image=None):
    p = cell.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(space)
    p.paragraph_format.space_after = Pt(0)
    if image:
        p.add_run().add_picture(str(image), width=Cm(4.0))
    else:
        r = p.add_run(text)
        r.bold = bold
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
    return p

cell.paragraphs[0].text = ""
cover_line("ỦY BAN NHÂN DÂN THÀNH PHỐ HỒ CHÍ MINH", 11, True, 14)
cover_line("TRƯỜNG ĐẠI HỌC SÀI GÒN", 11, True, 2)
cover_line("KHOA CÔNG NGHỆ THÔNG TIN", 11, True, 2)
cover_line(image=LOGO, space=18)
cover_line("BÁO CÁO CUỐI KỲ", 17, True, 17)
cover_line("HỌC PHẦN: CÁC CÔNG NGHỆ LẬP TRÌNH HIỆN ĐẠI", 13, True, 10)
cover_line("ĐỀ TÀI: XÂY DỰNG HỆ THỐNG NHẬN DIỆN VÀ PHÂN LOẠI RÁC THẢI TỪ ẢNH", 13, True, 13)
cover_line("Nhóm lớp: 01                 Nhóm báo cáo: 03", 11, True, 12)
cover_line("Nhóm thực hiện", 12, True, 12)
for student in ["3123410065 - Phạm Minh Dương", "3123410072 - Phạm Tấn Đạt", "3123410426 - Đỗ Quốc Việt", "3123410077 - Nguyễn Xuân Đăng"]:
    cover_line(student, 11, False, 3)
cover_line("GVHD: Nguyễn Thanh Phước", 12, False, 18)
cover_line("TP. HỒ CHÍ MINH, NĂM 2026", 12, True, 28)
doc.add_page_break()

front_heading("NHẬN XÉT CỦA GIẢNG VIÊN")
for _ in range(20):
    p = doc.add_paragraph("....................................................................................................................")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(3)
doc.add_page_break()

front_heading("MỤC LỤC")
intro_keys = ["LỜI MỞ ĐẦU", "PHẦN I. TỔNG QUAN VÀ CƠ SỞ LÝ THUYẾT", "PHẦN II. PHÂN TÍCH DỮ LIỆU VÀ THIẾT KẾ", "PHẦN III. XÂY DỰNG MÔ HÌNH", "PHẦN IV. TÍCH HỢP HỆ THỐNG", "PHẦN V. KIỂM THỬ, ĐÁNH GIÁ VÀ PHÁT TRIỂN", "TÀI LIỆU THAM KHẢO", "PHỤ LỤC"]
chapter_titles = [
    "Chương 1: BÀI TOÁN NHẬN DIỆN RÁC THẢI",
    "Chương 2: CƠ SỞ NHẬN DẠNG MẪU VÀ HỌC SÂU",
    "Chương 3: BỘ DỮ LIỆU VÀ TIỀN XỬ LÝ",
    "Chương 4: KIẾN TRÚC VÀ MÔI TRƯỜNG DỰ ÁN",
    "Chương 5: ĐẶC TRƯNG THỦ CÔNG VÀ PHÂN LOẠI CỔ ĐIỂN",
    "Chương 6: ĐẶC TRƯNG SÂU RESNET50",
    "Chương 7: TINH CHỈNH EFFICIENTNET-B0",
    "Chương 8: PHƯƠNG PHÁP ĐÁNH GIÁ MÔ HÌNH",
    "Chương 9: ĐÓNG GÓI VÀ SUY LUẬN MÔ HÌNH",
    "Chương 10: DỊCH VỤ REST API VỚI FASTAPI",
    "Chương 11: GIAO DIỆN WEB VỚI REACT",
    "Chương 12: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG",
    "Chương 13: KẾT QUẢ THỬ NGHIỆM VÀ KIỂM THỬ",
    "Chương 14: ĐÁNH GIÁ, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN",
]
for title in intro_keys[:1] + [intro_keys[1]] + chapter_titles[:2] + [intro_keys[2]] + chapter_titles[2:4] + [intro_keys[3]] + chapter_titles[4:8] + [intro_keys[4]] + chapter_titles[8:12] + [intro_keys[5]] + chapter_titles[12:] + intro_keys[-2:]:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(2)
    if title.startswith("PHẦN"):
        p.add_run(title).bold = True
    else:
        p.add_run(title)
    p.add_run("  . . . . . . . . . .  " + str(page_map.get(title, "—")))
doc.add_page_break()

front_heading("DANH SÁCH HÌNH VẼ")
figure_index = [
    ("3.1 Phân bố dữ liệu theo bảy lớp", 11), ("3.2 Ảnh mẫu đại diện", 12),
    ("5.1 Phương sai tích lũy PCA - đặc trưng thủ công", 15), ("5.2 Ma trận nhầm lẫn - thử nghiệm 1", 16),
    ("6.1 Phương sai tích lũy PCA - ResNet50", 17), ("6.2 Ma trận nhầm lẫn - thử nghiệm 2", 17),
    ("7.1 Đường cong huấn luyện EfficientNet-B0", 18), ("7.2 Ma trận nhầm lẫn - thử nghiệm 3", 19),
    ("10.1 Swagger UI của API", 23), ("11.1 Giao diện ứng dụng web", 24),
    ("13.1 So sánh hiệu năng ba thử nghiệm", 27), ("13.2 So sánh F1 theo từng lớp", 28),
    ("13.3 Một số mẫu dự đoán sai", 28),
]
for title, pg in figure_index:
    p = doc.add_paragraph(f"Hình {title}  . . . . . . . . . .  {pg}")
    p.paragraph_format.first_line_indent = Cm(0)
doc.add_page_break()
front_heading("DANH SÁCH BẢNG")
for title, pg in [
    ("3.1 Số lượng ảnh theo lớp và tập dữ liệu", 11), ("4.1 Vai trò các công nghệ", 12),
    ("7.1 Cấu hình huấn luyện EfficientNet-B0", 17), ("8.1 Các phép đo đánh giá", 19),
    ("10.1 Các endpoint chính", 22), ("13.1 Kết quả ba thử nghiệm", 27),
    ("13.2 F1 theo từng lớp", 27), ("13.3 Kịch bản kiểm thử API", 29),
]:
    p = doc.add_paragraph(f"Bảng {title}  . . . . . . . . . .  {pg}")
    p.paragraph_format.first_line_indent = Cm(0)
doc.add_page_break()

front_heading("LỜI MỞ ĐẦU")
add_heading("1. Lý do chọn đề tài", 2)
add_para("Phân loại rác tại nguồn cần nhận biết vật liệu và nhóm xử lý phù hợp. Với một ảnh chụp, người dùng thường gặp khó khăn khi phân biệt vật liệu có bề ngoài tương tự, chẳng hạn chai nhựa và chai thủy tinh. Đồ án sử dụng nhận dạng ảnh để hỗ trợ bước nhận biết ban đầu và trả về gợi ý phân loại. Hệ thống chỉ hỗ trợ quyết định; hướng dẫn xử lý cuối cùng vẫn phụ thuộc quy định thu gom tại địa phương.")
add_heading("2. Mục tiêu và phạm vi", 2)
add_para("Mục tiêu là xây dựng bộ phân loại ảnh rác thải bảy lớp, so sánh ba phương án biểu diễn và phân loại, rồi tích hợp mô hình được chọn vào API và giao diện web. Phạm vi thực nghiệm là phân loại một nhãn cho mỗi ảnh; dữ liệu được chia cố định thành train, validation và test. Báo cáo trình bày rõ dữ liệu, kiến trúc, quy trình huấn luyện, chỉ số định lượng, kiểm thử ứng dụng và giới hạn của hệ thống.")
add_heading("3. Phương pháp thực hiện", 2)
for x in ["Khảo sát dữ liệu, kiểm tra ảnh lỗi và ảnh trùng byte; thống kê độ lệch số mẫu giữa các lớp.", "Tạo ba tập dữ liệu phân tầng và dùng cùng một tập test cho mọi thử nghiệm.", "Thiết kế lần lượt phương án đặc trưng thủ công, đặc trưng CNN đóng băng và tinh chỉnh CNN toàn mạng.", "Lựa chọn cấu hình theo Macro F1 trên validation, sau đó đánh giá trên test; phân tích lỗi và tích hợp thành ứng dụng."]:
    add_bullet(x)
add_heading("4. Cấu trúc báo cáo", 2)
add_para("Báo cáo gồm năm phần, tương ứng với tổng quan, phân tích dữ liệu và thiết kế, xây dựng mô hình, tích hợp hệ thống, cuối cùng là kiểm thử và đánh giá. Các hình, bảng và phụ lục cung cấp minh chứng trực tiếp từ mã nguồn và tệp kết quả của dự án.")

add_part("I", "Tổng quan và cơ sở lý thuyết")
add_chapter(1, "Bài toán nhận diện rác thải")
sub("1", "Bối cảnh và yêu cầu")
add_para("Đầu vào là ảnh RGB của một vật thể rác. Đầu ra là một trong bảy nhãn: biological, cardboard, glass, metal, paper, plastic hoặc trash. Ứng dụng trả thêm độ tin cậy tương đối của mô hình, các xác suất theo lớp và gợi ý loại thùng rác. Khác với bài toán phát hiện vật thể, phiên bản hiện tại không xác định vị trí từng món trong ảnh.")
sub("2", "Phát biểu bài toán")
add_para("Ký hiệu ảnh đầu vào là I, phép biểu diễn đặc trưng là φ(I) và bộ phân loại là f. Bài toán học ánh xạ f(φ(I)) tới tập bảy nhãn. Với mạng CNN tinh chỉnh toàn mạng, φ và f được tối ưu cùng nhau; với hai thử nghiệm đầu, đặc trưng được tạo trước rồi bộ phân loại cổ điển học trên vector đó.")
sub("3", "Tiêu chí hoàn thành")
add_para("Chất lượng được đánh giá bằng Accuracy, Macro Precision, Macro Recall, Macro F1 và ma trận nhầm lẫn trên test độc lập. Macro F1 là thước đo chính vì số ảnh theo lớp không đều. Kích thước tệp mô hình và độ trễ suy luận được dùng để cân nhắc khả năng tích hợp vào ứng dụng web.")
sub("4", "Giới hạn của bài toán")
add_para("Một ảnh có thể chứa nhiều vật liệu, nhưng dữ liệu huấn luyện chỉ gán một nhãn. Do đó, hệ thống sẽ chọn lớp nổi bật nhất ngay cả khi ảnh có nhiều món rác. Xác suất softmax cũng không tự bảo đảm hiệu chuẩn xác suất; con số độ tin cậy cần được diễn giải thận trọng khi vật thể lạ hoặc ảnh không rõ.")

add_chapter(2, "Cơ sở nhận dạng mẫu và học sâu")
sub("1", "Biểu diễn đặc trưng")
add_para("Histogram màu HSV mô tả phân bố màu, HOG mô tả cấu trúc cạnh theo hướng, còn LBP tóm tắt mẫu kết cấu cục bộ. Các vector được nối lại thành một biểu diễn chung. Đặc trưng sâu do CNN tạo có khả năng kết hợp thông tin màu, cạnh và hình dạng ở nhiều mức trừu tượng, nên thường phù hợp hơn với nền ảnh và góc chụp đa dạng.")
sub("2", "Chuẩn hóa và PCA")
add_para("StandardScaler chuẩn hóa từng chiều bằng trung bình và độ lệch chuẩn của train. PCA tìm các trục trực giao giữ phần lớn biến thiên của dữ liệu. Trong đồ án, số thành phần được chọn tự động để giữ 95% phương sai; scaler và PCA chỉ học trên train nhằm ngăn rò rỉ thông tin từ validation hoặc test.")
sub("3", "Các bộ phân loại")
add_para("k-NN quyết định nhãn dựa trên các điểm gần nhất; Gaussian Naive Bayes mô hình hóa phân phối từng đặc trưng với giả định độc lập có điều kiện; LDA tìm ranh giới tuyến tính theo mô hình phân phối chuẩn; Logistic Regression học xác suất phân loại; SVM-RBF tạo ranh giới phi tuyến. Tham số class_weight='balanced' điều chỉnh chi phí lỗi theo tần suất lớp.")
sub("4", "Học chuyển giao")
add_para("ResNet50 và EfficientNet-B0 được khởi tạo bằng trọng số ImageNet. Ở thử nghiệm 2, ResNet50 được đóng băng và chỉ đóng vai trò trích xuất vector. Ở thử nghiệm 3, EfficientNet-B0 được thay lớp cuối và tinh chỉnh trên dữ liệu rác thải. Cách này tận dụng biểu diễn hình ảnh có sẵn nhưng vẫn cho phép mô hình thích nghi với bảy lớp của đồ án.")

add_part("II", "Phân tích dữ liệu và thiết kế")
add_chapter(3, "Bộ dữ liệu và tiền xử lý")
sub("1", "Kiểm tra dữ liệu")
add_para("Notebook EDA quét các định dạng ảnh thông dụng, mở và kiểm tra tính hợp lệ, ghi kích thước, chế độ màu và mã MD5. Kết quả lưu trong eda_summary.json cho thấy 8.162 ảnh hợp lệ, không phát hiện ảnh hỏng hoặc trùng byte chính xác. Kiểm tra MD5 chỉ phát hiện bản sao byte; ảnh gần giống sau cắt, nén hoặc đổi kích thước vẫn có thể tồn tại.")
rows=[]
splits={"biological":(489,105,105),"cardboard":(988,211,212),"glass":(1215,260,261),"metal":(651,140,139),"paper":(935,201,200),"plastic":(1118,239,240),"trash":(317,68,68)}
vn={"biological":"Hữu cơ","cardboard":"Bìa carton","glass":"Thủy tinh","metal":"Kim loại","paper":"Giấy","plastic":"Nhựa","trash":"Rác khác"}
for key,(tr,va,te) in splits.items(): rows.append([f"{key} ({vn[key]})",str(tr+va+te),str(tr),str(va),str(te)])
rows.append(["Tổng","8.162","5.713","1.224","1.225"])
add_table("Số lượng ảnh theo lớp và tập dữ liệu",["Lớp","Tổng","Train","Val","Test"],rows)
add_figure("fig01_class_distribution.png","Phân bố dữ liệu theo bảy lớp",14.5)
sub("2", "Mất cân bằng và chia tập")
add_para("Lớp glass có 1.736 ảnh, trong khi trash chỉ có 453 ảnh; tỷ lệ lớn nhất/nhỏ nhất là 3,83. Dữ liệu được chia phân tầng theo tỷ lệ xấp xỉ 70% train, 15% validation và 15% test bằng random_state=42. Một tệp splits.csv cố định được dùng xuyên suốt ba thử nghiệm, nhờ đó các chỉ số test có cùng cơ sở so sánh.")
add_figure("fig02_sample_images.png","Ảnh mẫu đại diện của bảy lớp",15.1)
sub("3", "Chuẩn hóa ảnh")
add_para("Ở hai thử nghiệm CNN, ảnh được chuyển RGB và chuẩn hóa theo thống kê ImageNet. Khi huấn luyện EfficientNet-B0, ảnh train được cắt ngẫu nhiên, lật ngang, xoay nhẹ và thay đổi màu; validation và test chỉ resize, cắt giữa và chuẩn hóa. Quy trình đánh giá không dùng phép tăng cường ngẫu nhiên để bảo đảm tính ổn định.")

add_chapter(4, "Kiến trúc và môi trường dự án")
sub("1", "Cấu trúc ba thành phần")
add_para("Dự án chia thành project3_notebooks để chuẩn bị dữ liệu và huấn luyện, project1_backend để cung cấp REST API, và project2_frontend để trình bày giao diện. Kết quả huấn luyện được xuất thành checkpoint .pth và metadata JSON; backend đọc checkpoint một lần khi khởi động, sau đó frontend gửi ảnh bằng HTTP multipart/form-data.")
add_table("Vai trò các công nghệ trong hệ thống",["Thành phần","Công nghệ","Vai trò"],[
    ["Thử nghiệm","Python, Jupyter, PyTorch, scikit-learn","EDA, đặc trưng, huấn luyện và đánh giá"],
    ["Backend","FastAPI, Pydantic, Uvicorn","Nhận ảnh, kiểm tra dữ liệu, suy luận và trả JSON"],
    ["Frontend","React, Vite","Tải ảnh, webcam, hiển thị kết quả"],
    ["Đầu ra","PNG, JSON, joblib, .pth","Biểu đồ, chỉ số và mô hình đã học"],
])
sub("2", "Luồng xử lý tổng quan")
add_para("Người dùng chọn ảnh hoặc chụp webcam trên giao diện. Frontend gửi ảnh tới POST /predict. Backend kiểm tra tệp, chuyển ảnh sang RGB, resize và chuẩn hóa giống lúc đánh giá, rồi chạy EfficientNet-B0. Kết quả softmax được sắp theo điểm, ánh xạ nhãn sang tiếng Việt và hướng dẫn phân loại, cuối cùng gửi về frontend để hiển thị.")
sub("3", "Khả năng tái lập")
add_para("Các notebook dùng seed 42, giữ bảng chia tập cố định, lưu số liệu ở dạng JSON và hình ở độ phân giải 300 DPI. Phiên bản thư viện được ràng buộc theo mức tối thiểu trong requirements.txt. Để tái lập chính xác độ trễ hoặc quá trình huấn luyện, cần ghi thêm phiên bản hệ điều hành, thiết bị, driver và các phiên bản gói thực tế tại thời điểm chạy.")

add_part("III", "Xây dựng mô hình")
add_chapter(5, "Đặc trưng thủ công và phân loại cổ điển")
sub("1", "Vector đặc trưng")
add_para("Mỗi ảnh được resize 96×96 để lấy histogram HSV 16 bins cho ba kênh và sáu moment RGB; đồng thời chuyển ảnh xám 64×64 để tính HOG 1.764 chiều và LBP hai tỷ lệ 28 chiều. Vector nối có 1.846 chiều. HOG nhấn mạnh đường biên, LBP nhấn mạnh kết cấu, còn màu hỗ trợ tách các nhóm vật liệu có màu đặc trưng.")
sub("2", "Tiền xử lý và chọn mô hình")
add_para("StandardScaler học trên train; PCA giữ 95% phương sai và giảm còn 504 chiều. Sáu ứng viên được huấn luyện trên train, dự đoán trên validation và xếp theo Macro F1. SVM-RBF với C=5 và class_weight='balanced' đạt Val Macro F1 cao nhất, 0,6446 trong kết quả JSON hiện có.")
add_figure("fig03_exp1_pca_variance.png","Phương sai tích lũy PCA của đặc trưng thủ công",13.4)
sub("3", "Kết quả và nhận xét")
add_para("Trên 1.225 ảnh test, cấu hình được chọn đạt Accuracy 0,6571 và Macro F1 0,6415. F1 của lớp trash là 0,5185 và metal là 0,5412. Điều này cho thấy đặc trưng thủ công là mốc nền dễ giải thích nhưng chưa mô tả tốt sự biến thiên của ảnh thực tế.")
add_figure("fig04_exp1_confusion_matrix.png","Ma trận nhầm lẫn của thử nghiệm 1",12.7)

add_chapter(6, "Đặc trưng sâu ResNet50")
sub("1", "Trích xuất đặc trưng")
add_para("ResNet50 sử dụng trọng số IMAGENET1K_V2; lớp phân loại cuối được thay bằng Identity và toàn bộ backbone đóng băng. Mỗi ảnh tạo vector 2.048 chiều. Sau chuẩn hóa L2, StandardScaler và PCA giữ 95% phương sai, vector còn 1.302 chiều.")
add_figure("fig05_exp2_pca_variance.png","Phương sai tích lũy PCA của đặc trưng ResNet50",13.4)
sub("2", "Bộ phân loại và kết quả")
add_para("Notebook so sánh k-NN Cosine, LDA, Logistic Regression và hai SVM-RBF. SVM-RBF C=5 cho Val Macro F1 cao nhất là 0,9091. Trên test, phương án ResNet50 + SVM đạt Accuracy 0,9306 và Macro F1 0,9291, tăng 0,2876 điểm Macro F1 so với thử nghiệm 1. Đổi từ đặc trưng thủ công sang đặc trưng CNN tạo ra phần lớn mức cải thiện.")
add_para("Tệp triển khai của phương án này khoảng 127,58 MB, bao gồm backbone và bộ phân loại; độ trễ CPU đo trong notebook là 51,41 ms/ảnh. Số đo này chỉ phản ánh phép đo cục bộ với mẫu ảnh được chọn, không phải bảo đảm hiệu năng trong mọi môi trường.")
add_figure("fig06_exp2_confusion_matrix.png","Ma trận nhầm lẫn của thử nghiệm 2",12.7)

add_chapter(7, "Tinh chỉnh EfficientNet-B0")
sub("1", "Thiết kế mô hình")
add_para("EfficientNet-B0 được khởi tạo từ trọng số ImageNet, thay lớp phân loại cuối bằng Dropout 0,3 và Linear 1.280→7. Ảnh train dùng RandomResizedCrop 224, lật ngang, xoay tối đa 15 độ và ColorJitter. Trọng số lớp tính từ train theo căn bậc hai của nghịch đảo tần suất, giúp lớp ít ảnh có ảnh hưởng lớn hơn nhưng giảm nguy cơ khuếch đại nhiễu nhãn.")
add_table("Cấu hình huấn luyện EfficientNet-B0",["Thông số","Giá trị","Ý nghĩa"],[
    ["Warmup","3 epoch; lr=1e-3","Chỉ học lớp phân loại mới"],
    ["Fine-tune","Tối đa 12 epoch","Mở băng toàn bộ backbone"],
    ["Learning rate","Backbone 1,5e-4; head 5e-4","Học chậm hơn ở tầng đã tiền huấn luyện"],
    ["Loss","Cross-Entropy có trọng số; smoothing 0,05","Giảm tác động mất cân bằng và dự đoán quá tự tin"],
    ["Regularization","Dropout 0,3; weight decay 1e-4","Giảm học thuộc train"],
    ["Dừng sớm","Patience 4 theo Val Macro F1","Khôi phục checkpoint tốt nhất"],
])
sub("2", "Quy trình hai giai đoạn")
add_para("Giai đoạn đầu đóng băng phần trích xuất và huấn luyện lớp cuối. Sau ba epoch, toàn bộ mạng được mở băng; AdamW dùng learning rate phân tầng, còn CosineAnnealingLR giảm learning rate theo lịch. Khi có GPU, mã dùng mixed precision qua autocast và GradScaler. Checkpoint tốt nhất được chọn bằng Val Macro F1, không phải epoch cuối.")
add_figure("fig07_exp3_learning_curves.png","Đường cong loss và Macro F1 trong 14 epoch",15)
sub("3", "Kết quả")
add_para("Quá trình thực tế chạy 14 epoch trong 13,76 phút; Val Macro F1 cao nhất là 0,9278 ở epoch 10. Checkpoint khôi phục đạt Accuracy 0,9461 và Macro F1 0,9478 trên test. Kích thước tệp là 15,61 MB, độ trễ trung bình là 28,89 ms/ảnh trên CPU và 10,74 ms/ảnh trên GPU trong phép đo của notebook.")
add_figure("fig08_exp3_confusion_matrix.png","Ma trận nhầm lẫn của thử nghiệm 3",12.7)

add_chapter(8, "Phương pháp đánh giá mô hình")
sub("1", "Tập đánh giá và chỉ số")
add_para("Validation dùng để chọn siêu tham số, cấu hình và checkpoint; test được dùng để báo cáo kết quả cuối của từng thử nghiệm. Accuracy là tỷ lệ dự đoán đúng. Precision của một lớp phản ánh mức đúng trong các dự đoán mang tên lớp đó; Recall phản ánh số mẫu thực của lớp được tìm ra. F1 là trung bình điều hòa của Precision và Recall. Macro F1 lấy trung bình F1 trên bảy lớp với trọng số bằng nhau.")
add_table("Các phép đo dùng trong đánh giá",["Độ đo","Ý nghĩa","Vai trò"],[
    ["Accuracy","Số dự đoán đúng / tổng số mẫu","Hiệu quả tổng thể"],
    ["Macro Precision","Trung bình Precision từng lớp","Kiểm tra dự đoán sai dương"],
    ["Macro Recall","Trung bình Recall từng lớp","Kiểm tra mẫu bị bỏ sót"],
    ["Macro F1","Trung bình F1 từng lớp","Tiêu chí chọn mô hình"],
    ["Ma trận nhầm lẫn","Đếm cặp nhãn thật - nhãn dự đoán","Phân tích lỗi"],
])
sub("2", "Đọc ma trận nhầm lẫn")
add_para("Các ma trận nhầm lẫn trong báo cáo đặt nhãn thật ở hàng và nhãn dự đoán ở cột. Ô chéo chính là số dự đoán đúng; ô ngoài đường chéo cho biết cặp lớp bị nhầm. Hình hiển thị cả số lượng và tỷ lệ chuẩn hóa theo hàng, vì vậy cần đọc đồng thời số mẫu và phần trăm, nhất là với lớp trash có ít mẫu.")
sub("3", "Độ trễ và kích thước")
add_para("Thời gian suy luận được đo trên một tập con ảnh test, bao gồm mở ảnh, biến đổi đầu vào và dự đoán. Kích thước là kích thước tệp mô hình hoặc bộ mô hình được lưu. Hai chỉ số này phụ thuộc phần cứng, phiên bản thư viện và cách khởi tạo; chúng hỗ trợ so sánh trong cùng môi trường thực nghiệm, không thay thế kiểm thử tải hệ thống.")

add_part("IV", "Tích hợp hệ thống")
add_chapter(9, "Đóng gói và suy luận mô hình")
sub("1", "Checkpoint và metadata")
add_para("Notebook 05 chọn EfficientNet-B0 và sao chép checkpoint sang project1_backend/models/waste_classifier_efficientnet_b0.pth. Metadata JSON lưu kiến trúc, tên bảy lớp, cỡ ảnh 224, các chỉ số test, kích thước mô hình và thời gian suy luận. Checkpoint chứa state_dict trên CPU nên backend có thể nạp trên máy không có GPU.")
sub("2", "Quy trình suy luận")
add_para("WasteClassifierService đọc checkpoint, tạo EfficientNet-B0 với bảy đầu ra, nạp trọng số và gọi eval(). Ảnh tải lên được kiểm tra dung lượng tối đa 10 MB, giải mã, sửa hướng EXIF, chuyển RGB và loại ảnh có chiều nhỏ hơn 8 pixel. Sau resize 256, CenterCrop 224 và chuẩn hóa, mô hình trả logits; softmax tạo điểm cho bảy lớp.")
sub("3", "Ánh xạ hướng dẫn phân loại")
add_para("Nhãn mô hình được nối với bảng hướng dẫn trong waste_guide.py để trả tên tiếng Việt, nhóm thùng rác và gợi ý xử lý. Quy tắc này là lớp nghiệp vụ tách khỏi mô hình: khi quy định phân loại thay đổi, có thể điều chỉnh bảng hướng dẫn mà không cần huấn luyện lại CNN. Hướng dẫn cần được rà soát với chính sách thu gom tại nơi triển khai.")

add_chapter(10, "Dịch vụ REST API với FastAPI")
sub("1", "Khởi tạo dịch vụ")
add_para("FastAPI dùng lifespan để nạp mô hình đúng một lần khi ứng dụng khởi động. Middleware CORS cho phép các địa chỉ frontend chạy cục bộ. Pydantic định nghĩa cấu trúc phản hồi, giúp hợp đồng dữ liệu của API rõ ràng và được thể hiện trong Swagger UI tại /docs.")
add_table("Các endpoint chính",["Phương thức","Đường dẫn","Chức năng"],[
    ["GET","/health","Báo trạng thái ứng dụng và mô hình"],
    ["GET","/model-info","Trả metadata và hướng dẫn cho bảy lớp"],
    ["POST","/predict","Nhận một ảnh, trả lớp dự đoán và xác suất"],
    ["POST","/predict-batch","Xử lý tối đa 10 ảnh trong một yêu cầu"],
])
sub("2", "Kiểm tra dữ liệu đầu vào và lỗi")
add_para("Endpoint /predict nhận file và top_k từ 1 đến 7. Nếu mô hình chưa sẵn sàng, API trả 503; ảnh rỗng, quá lớn hoặc không giải mã được trả 400. /predict-batch chặn yêu cầu trên 10 tệp và trả trạng thái thành công hoặc lỗi cho từng ảnh, không để một ảnh hỏng làm mất toàn bộ kết quả hợp lệ.")
add_figure("fastapi_swagger_docs.png","Swagger UI của dịch vụ FastAPI",12.3)

add_chapter(11, "Giao diện web với React")
sub("1", "Các chức năng")
add_para("Giao diện React hiển thị trạng thái API, cho phép kéo thả hoặc chọn ảnh, truy cập webcam, thử nhanh bảy ảnh mẫu và xem các dự đoán gần đây. Sau khi nhận JSON, trang hiển thị tên lớp tiếng Việt, độ tin cậy, hướng dẫn bỏ rác, biểu đồ điểm của bảy lớp và phản hồi JSON gốc.")
sub("2", "Quản lý trạng thái")
add_para("React lưu ảnh được chọn, đường dẫn xem trước, trạng thái đang xử lý, thông báo lỗi và kết quả dự đoán bằng state. Khi người dùng chọn ảnh mới, kết quả cũ được xóa để tránh gắn nhầm dự đoán với ảnh mới. Webcam được dừng khi đóng giao diện hoặc chuyển thao tác, giúp giải phóng camera.")
sub("3", "Giao tiếp với backend")
add_para("Frontend gửi FormData tới API và đọc kết quả JSON. Việc hiển thị lỗi kết nối, lỗi tệp và trạng thái loading giúp người dùng biết vì sao chưa có kết quả. Giao diện và API được tách riêng, do đó có thể triển khai trên hai máy hoặc cổng khác nhau khi cấu hình địa chỉ API và CORS phù hợp.")
add_figure("web_ui_demo.png","Giao diện web nhận diện rác thải",12.3)

add_chapter(12, "Phân tích và thiết kế hệ thống")
sub("1", "Yêu cầu chức năng")
for x in ["Người dùng tải ảnh hoặc chụp ảnh và nhận nhãn dự đoán trong bảy lớp.", "Người dùng xem điểm theo lớp và gợi ý thùng rác cho nhãn được chọn.", "Người dùng thử ảnh mẫu và xem lịch sử dự đoán gần đây trong phiên giao diện.", "Máy khách có thể gửi nhiều ảnh qua API batch và nhận kết quả từng ảnh."]:
    add_bullet(x)
sub("2", "Yêu cầu phi chức năng")
add_para("Dịch vụ phải từ chối ảnh không hợp lệ, kiểm soát dung lượng đầu vào, báo trạng thái mô hình và giữ cùng quy trình tiền xử lý khi huấn luyện và khi suy luận. Giao diện cần thể hiện lỗi rõ ràng. Kết quả thử nghiệm là chỉ báo chất lượng trên bộ dữ liệu hiện có; trước khi dùng trong môi trường thực tế cần kiểm thử thêm với ảnh điện thoại và ánh sáng địa phương.")
sub("3", "Ranh giới trách nhiệm")
add_para("Notebook chịu trách nhiệm học và chọn mô hình; backend chịu trách nhiệm nạp mô hình, kiểm tra tệp và trả dữ liệu dự đoán; frontend chịu trách nhiệm tương tác và trình bày. Không có cơ sở dữ liệu người dùng trong phiên bản hiện tại. Lịch sử trên trang là state tạm thời và biến mất khi tải lại trang.")
sub("4", "Luồng lỗi")
add_para("Nếu backend không khởi động được do thiếu checkpoint, /health không thể báo sẵn sàng. Nếu ảnh tải lên lỗi, backend trả HTTP 400 và frontend hiển thị thông báo. Nếu người dùng từ chối quyền webcam, giao diện vẫn cho phép tải ảnh từ máy. Các tình huống này được xử lý ở ranh giới tương ứng thay vì để lỗi lan tới bước dự đoán.")

add_part("V", "Kiểm thử, đánh giá và phát triển")
add_chapter(13, "Kết quả thử nghiệm và kiểm thử")
sub("1", "So sánh định lượng")
rows=[]
for i,e in enumerate([exp1,exp2,exp3],1):
    m=e["test_metrics"]
    rows.append([f"TN{i}",f"{m['accuracy']*100:.2f}%",f"{m['macro_f1']*100:.2f}%",f"{e['inference_time_ms_cpu']:.2f}",f"{e['model_size_mb']:.2f}"])
add_table("Kết quả ba thử nghiệm trên cùng tập test 1.225 ảnh",["Thử nghiệm","Accuracy","Macro F1","CPU ms/ảnh","MB"],rows)
add_para("EfficientNet-B0 có Macro F1 cao nhất, 94,78%, cao hơn ResNet50 + SVM 1,87 điểm phần trăm và cao hơn đặc trưng thủ công + SVM 30,63 điểm phần trăm. Tệp mô hình 15,61 MB gần bằng thử nghiệm 1 và nhỏ hơn khoảng 8,17 lần so với thử nghiệm 2. Vì vậy, thử nghiệm 3 được chọn để tích hợp vào ứng dụng.")
add_figure("fig09_comparison_overall.png","So sánh bốn chỉ số tổng thể của ba thử nghiệm",14.5)
sub("2", "Chất lượng theo lớp")
rows=[]
for row in comparison["per_class_f1"]:
    rows.append([row["Lớp"],str(row["Support (Test)"]),f"{row['TN1 F1']*100:.2f}%",f"{row['TN2 F1']*100:.2f}%",f"{row['TN3 F1']*100:.2f}%"])
add_table("F1 theo từng lớp trên tập test",["Lớp","Số mẫu","TN1","TN2","TN3"],rows)
add_para("Lớp trash có 68 ảnh test; F1 tăng từ 51,85% ở phương án thủ công lên 92,65% ở EfficientNet-B0. Mức cải thiện xuất hiện ở cả bảy lớp, nhưng số mẫu test của từng lớp không giống nhau. Vì vậy nên xem F1 theo lớp cùng số mẫu support và ma trận nhầm lẫn.")
add_figure("fig10_comparison_per_class_f1.png","F1 theo bảy lớp của ba thử nghiệm",15)
sub("3", "Phân tích lỗi")
add_para("EfficientNet-B0 dự đoán sai 66 trong 1.225 ảnh test, tương ứng 5,39%. Notebook chọn tối đa tám ảnh sai có điểm softmax cao nhất để xem xét. Các trường hợp này gợi ý rủi ro khi ảnh chứa nhiều vật liệu, vật thể bị che khuất hoặc bề mặt phản quang. Phân tích ảnh minh họa giúp nêu giả thuyết lỗi, nhưng chưa chứng minh nguyên nhân cho toàn bộ 66 trường hợp.")
add_figure("fig11_error_analysis.png","Một số mẫu dự đoán sai có độ tin cậy cao",15)
sub("4", "Kiểm thử API")
add_para("Bộ test_api.py chứa bốn kịch bản: kiểm tra health và model-info, gửi ảnh hợp lệ tới /predict, gửi tệp không phải ảnh để nhận 400, và gửi batch gồm một ảnh hợp lệ cùng một tệp lỗi. Khi chạy pytest trong môi trường dự án ngày 02/12/2026, cả 4 test đều đạt. Các test xác nhận cấu trúc và trạng thái phản hồi cơ bản; chúng chưa phải kiểm thử tải, kiểm thử an ninh hoặc kiểm thử độ chính xác với ảnh mới ngoài dataset.")
add_table("Kịch bản kiểm thử tự động trong mã nguồn",["Kịch bản","Điều kiện cần kiểm tra"],[
    ["/health và /model-info","HTTP 200, mô hình đã nạp, đủ 7 lớp"],
    ["/predict ảnh hợp lệ","Có nhãn, 7 xác suất, độ trễ dương"],
    ["/predict tệp sai","HTTP 400"],
    ["/predict-batch hỗn hợp","Tổng 2, thành công 1, lỗi 1"],
])

add_chapter(14, "Đánh giá, hạn chế và hướng phát triển")
sub("1", "Kết quả đạt được")
add_para("Đồ án tạo được quy trình từ kiểm tra dữ liệu, chia tập, so sánh ba hướng mô hình tới đóng gói một checkpoint và kết nối API với giao diện. Kết quả test của mô hình được chọn là Accuracy 94,61% và Macro F1 94,78% trên 1.225 ảnh. Đây là kết quả nội bộ trên bộ dữ liệu đã chia, chưa phải ước lượng hiệu năng cho mọi loại rác và điều kiện chụp thực tế.")
sub("2", "Hạn chế")
for x in ["Phân loại một nhãn cho toàn ảnh nên không tách được nhiều món rác trong cùng khung hình.", "Kiểm tra trùng lặp dựa trên MD5 chỉ phát hiện ảnh giống byte; chưa đánh giá ảnh gần trùng.", "Bộ dữ liệu có mất cân bằng và chưa có tập đánh giá độc lập được chụp tại địa phương.", "Điểm softmax chưa được hiệu chuẩn hoặc thiết kế ngưỡng từ chối cho ảnh ngoài bảy lớp.", "Thời gian suy luận đo trên tập con ảnh cục bộ; chưa kiểm tra tải đồng thời của API."]:
    add_bullet(x)
sub("3", "Hướng phát triển")
add_para("Bước tiếp theo là thu thêm ảnh thực tế theo điều kiện ánh sáng, nền và thiết bị khác nhau; kiểm tra gần trùng giữa các tập; và đánh giá trên một bộ dữ liệu ngoài quá trình chọn mô hình. Nếu cần xử lý ảnh có nhiều vật thể, có thể chuyển sang phát hiện đối tượng và phân loại từng vùng. Về sản phẩm, nên bổ sung giám sát lỗi, kiểm thử tải, ngưỡng từ chối ảnh lạ và hiệu chuẩn xác suất trước khi triển khai rộng.")
sub("4", "Bài học và công bố hỗ trợ AI")
add_para("So sánh ba thử nghiệm cho thấy chất lượng biểu diễn ảnh ảnh hưởng mạnh tới kết quả phân loại. Việc cố định tập test và chọn mô hình theo validation giúp kết quả có thể đối chiếu. Báo cáo này được biên soạn với sự hỗ trợ của công cụ AI; số liệu định lượng, tên tệp và luồng triển khai đã được đối chiếu với notebook, JSON kết quả và mã nguồn hiện có. Nhóm thực hiện cần rà soát lại nội dung và chịu trách nhiệm về bản nộp cuối.")

doc.add_page_break()
front_heading("TÀI LIỆU THAM KHẢO")
refs=[
    "[1] Mã nguồn và kết quả nội bộ dự án TrashPR: năm notebook, pr_utils.py, outputs/metrics/*.json, project1_backend và project2_frontend (truy cập tại thư mục dự án, 02/12/2026).",
    "[2] scikit-learn, StandardScaler và PCA, https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html ; https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.PCA.html (truy cập 02/12/2026).",
    "[3] PyTorch/Torchvision, ResNet50 và EfficientNet-B0 model documentation, https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet50.html ; https://docs.pytorch.org/vision/main/models/generated/torchvision.models.efficientnet_b0.html (truy cập 02/12/2026).",
    "[4] M. Tan và Q. V. Le, EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks, 2019, https://arxiv.org/abs/1905.11946.",
    "[5] FastAPI, First Steps và API documentation, https://fastapi.tiangolo.com/tutorial/first-steps/ (truy cập 02/12/2026).",
]
for ref in refs: add_para(ref, indent=False)

doc.add_page_break()
front_heading("PHỤ LỤC")
add_heading("Phụ lục A. Cấu trúc mã nguồn", 2)
for x in ["project3_notebooks/01_eda_and_preprocess.ipynb: kiểm tra dữ liệu và tạo splits.csv.", "project3_notebooks/02_exp1_classical_pr.ipynb: đặc trưng HSV, HOG, LBP và mô hình cổ điển.", "project3_notebooks/03_exp2_deep_features_ml.ipynb: ResNet50 đóng băng và bộ phân loại cổ điển.", "project3_notebooks/04_exp3_finetune_cnn.ipynb: huấn luyện EfficientNet-B0.", "project3_notebooks/05_compare_and_export.ipynb: tổng hợp số liệu, phân tích lỗi và xuất mô hình.", "project1_backend/app/: API, dịch vụ mô hình, schema và hướng dẫn phân loại.", "project2_frontend/src/: giao diện React và mã gọi API."]:
    add_bullet(x)
add_heading("Phụ lục B. Các tệp minh chứng", 2)
for x in ["outputs/splits.csv: bảng chia train/val/test cố định.", "outputs/metrics/eda_summary.json: thống kê dữ liệu.", "outputs/metrics/exp1_results.json, exp2_results.json, exp3_results.json: chỉ số theo thử nghiệm.", "outputs/metrics/comparison_summary.json: bảng so sánh và mô hình được chọn.", "outputs/figures/fig01 đến fig11: biểu đồ và hình phân tích lỗi.", "project1_backend/models/waste_classifier_efficientnet_b0.pth: checkpoint triển khai."]:
    add_bullet(x)
add_heading("Phụ lục C. Hướng dẫn chạy và kiểm tra", 2)
add_para("Theo README.md của dự án, khởi động backend bằng start_backend.ps1 hoặc chạy Uvicorn trong thư mục project1_backend; khởi động frontend bằng start_frontend.ps1 hoặc lệnh Vite trong project2_frontend. Sau khi ứng dụng chạy, mở /docs của backend để xem hợp đồng API và mở giao diện frontend để gửi ảnh mẫu. Môi trường cần cài đúng gói trong hai tệp requirements.txt và package.json tương ứng.")
add_heading("Phụ lục D. Phạm vi minh chứng", 2)
add_para("Kết quả định lượng trong báo cáo lấy từ các JSON đã lưu. Ảnh giao diện và Swagger là ảnh chụp sẵn trong thư mục report/screenshots. Báo cáo không đưa ra nguồn Kaggle cụ thể vì mã nguồn và tài liệu hiện có chưa lưu URL gốc của bộ dữ liệu; khi nộp chính thức, nhóm nên bổ sung nguồn dữ liệu do nhóm đã tải và điều kiện sử dụng tương ứng.")

doc.core_properties.title = "Báo cáo đồ án nhận diện và phân loại rác thải từ ảnh"
doc.core_properties.subject = "Báo cáo cuối kỳ - Các công nghệ lập trình hiện đại"
doc.core_properties.author = "Nhóm báo cáo 03"
doc.save(OUT)
print(OUT)
