"""
Mapping of the 7 waste classes to Vietnamese names, disposal bin categories,
and practical sorting/recycling instructions.
"""
from typing import Dict, TypedDict


class WasteGuideInfo(TypedDict):
    label_en: str
    label_vi: str
    bin_category: str
    bin_type_code: str
    recyclable: bool
    disposal_tip: str


WASTE_GUIDE: Dict[str, WasteGuideInfo] = {
    "biological": {
        "label_en": "Biological Waste",
        "label_vi": "Rác hữu cơ",
        "bin_category": "Thùng rác hữu cơ (Thực phẩm / Phân hủy sinh học)",
        "bin_type_code": "organic",
        "recyclable": False,
        "disposal_tip": "Để ráo nước, tách bỏ túi nilon trước khi bỏ vào thùng rác hữu cơ hoặc ủ làm phân compost.",
    },
    "cardboard": {
        "label_en": "Cardboard",
        "label_vi": "Bìa carton",
        "bin_category": "Thùng rác tái chế (Giấy & Carton)",
        "bin_type_code": "recyclable",
        "recyclable": True,
        "disposal_tip": "Gỡ băng keo, gấp phẳng thùng carton và giữ khô ráo trước khi thu gom tái chế.",
    },
    "glass": {
        "label_en": "Glass",
        "label_vi": "Thủy tinh",
        "bin_category": "Thùng rác tái chế (Thủy tinh)",
        "bin_type_code": "recyclable",
        "recyclable": True,
        "disposal_tip": "Rửa sơ chai lọ thủy tinh, tháo nắp kim loại/nhựa; bọc kín nếu thủy tinh bị vỡ để đảm bảo an toàn.",
    },
    "metal": {
        "label_en": "Metal",
        "label_vi": "Kim loại",
        "bin_category": "Thùng rác tái chế (Kim loại)",
        "bin_type_code": "recyclable",
        "recyclable": True,
        "disposal_tip": "Đổ sạch chất lỏng, tráng sơ và bóp dẹp lon nhôm/hộp thiếc trước khi bỏ vào thùng tái chế.",
    },
    "paper": {
        "label_en": "Paper",
        "label_vi": "Giấy",
        "bin_category": "Thùng rác tái chế (Giấy & Carton)",
        "bin_type_code": "recyclable",
        "recyclable": True,
        "disposal_tip": "Giữ giấy khô, sạch (không dính dầu mỡ hoặc thức ăn) và xếp gọn để tái chế hiệu quả.",
    },
    "plastic": {
        "label_en": "Plastic",
        "label_vi": "Nhựa",
        "bin_category": "Thùng rác tái chế (Nhựa)",
        "bin_type_code": "recyclable",
        "recyclable": True,
        "disposal_tip": "Đổ sạch bên trong, rửa sơ và bóp dẹp chai/hộp nhựa để giảm thể tích trước khi bỏ vào thùng tái chế.",
    },
    "trash": {
        "label_en": "General Trash",
        "label_vi": "Rác thải khác (Không tái chế)",
        "bin_category": "Thùng rác thải còn lại (Rác sinh hoạt)",
        "bin_type_code": "residual",
        "recyclable": False,
        "disposal_tip": "Bỏ vào thùng rác sinh hoạt thông thường; tránh trộn lẫn vào nhóm rác tái chế hoặc rác hữu cơ.",
    },
}
