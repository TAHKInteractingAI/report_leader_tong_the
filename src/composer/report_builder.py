from typing import List, Any
from .utils import clean_text


def compose_overall_report(rows: List[List[Any]]) -> str:
    """
    Đọc cột A của tab 'tổng thể', kiểm tra tiêu đề A1 là 'TỔNG THỂ:'
    và có nội dung phía dưới. Giữ dòng trống ở giữa nếu có.
    """
    lines = [clean_text(row[0]) if row else "" for row in rows]
    text = "\n".join(lines).strip()
    split_lines = text.splitlines() if text else []
    if (
        not split_lines
        or split_lines[0].casefold() != "tổng thể:"
        or not any(line.strip() for line in split_lines[1:])
    ):
        raise ValueError("Kiểm tra lại tab 'tổng thể' và tiêu đề ô A1 ('TỔNG THỂ:').")
    return text