from typing import List, Any
from .utils import clean_text


def compose_overall_report(rows: List[List[Any]]) -> str:
    """
    Đọc toàn bộ dãy cột A của tab 'tổng thể' (tự động lấy mọi nội dung mới được thêm).
    Giữ dòng trống ở giữa nếu có, loại bỏ dòng trống thừa ở đầu/cuối.
    """
    lines = [clean_text(row[0]) if row else "" for row in rows]
    text = "\n".join(lines).strip()
    if not text:
        raise ValueError("Cột A của tab 'tổng thể' đang trống, không có nội dung để gửi.")
    return text