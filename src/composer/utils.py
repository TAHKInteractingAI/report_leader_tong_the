from typing import Any


def clean_text(val: Any) -> str:
    if val is None:
        return ""
    return str(val).replace("\xa0", " ").strip()