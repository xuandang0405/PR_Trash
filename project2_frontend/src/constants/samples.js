export const MAX_IMAGE_SIZE_MB = 10;
export const MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024;
export const CONFIDENCE_THRESHOLD = 0.7;
export const HISTORY_LIMIT = 20;

export const SHORT_CLASS_LABELS = {
  biological: "Rác hữu cơ",
  cardboard: "Bìa carton",
  glass: "Thủy tinh",
  metal: "Kim loại",
  paper: "Giấy",
  plastic: "Nhựa",
  trash: "Rác thải khác",
};

export const SAMPLE_ITEMS = [
  { key: "biological", labelVi: "Hữu cơ", file: "/samples/sample_biological.jpg" },
  { key: "cardboard", labelVi: "Carton", file: "/samples/sample_cardboard.jpg" },
  { key: "glass", labelVi: "Thủy tinh", file: "/samples/sample_glass.jpg" },
  { key: "metal", labelVi: "Kim loại", file: "/samples/sample_metal.jpg" },
  { key: "paper", labelVi: "Giấy", file: "/samples/sample_paper.jpg" },
  { key: "plastic", labelVi: "Nhựa", file: "/samples/sample_plastic.jpg" },
  { key: "trash", labelVi: "Rác khác", file: "/samples/sample_trash.jpg" },
];

export function validateImageFile(file) {
  if (!file) {
    return "Chưa chọn ảnh.";
  }
  if (file.type && !file.type.startsWith("image/")) {
    return "Định dạng không hợp lệ. Chọn tệp JPG, PNG hoặc WEBP.";
  }
  if (file.size === 0) {
    return "Tệp ảnh rỗng.";
  }
  if (file.size > MAX_IMAGE_SIZE_BYTES) {
    return `Ảnh vượt quá ${MAX_IMAGE_SIZE_MB} MB.`;
  }
  return null;
}
