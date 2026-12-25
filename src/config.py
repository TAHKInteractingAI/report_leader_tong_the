import os
import datetime

try:
    import pytz
    LOCAL_TZ = pytz.timezone("Asia/Ho_Chi_Minh")
except ImportError:
    LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=7))

try:
    from dotenv import load_dotenv, find_dotenv
    load_dotenv(find_dotenv())
except ImportError:
    pass


def get_hcm_now() -> datetime.datetime:
    """Trả về thời gian hiện tại theo múi giờ Hồ Chí Minh (UTC+7)."""
    return datetime.datetime.now(datetime.timezone.utc).astimezone(LOCAL_TZ)


TEAMS_EMAIL = os.getenv("TEAMS_EMAIL")
TEAMS_PASSWORD = os.getenv("TEAMS_PASSWORD")
TEAMS_CHAT = os.getenv("TEAMS_CHAT") or "iX000s iSSale Tổng Thể BASE.NỆN50k*iCrazyMởRộng"

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
REPORT_SHEET_NAME = os.getenv("REPORT_SHEET_NAME", "tổng thể")

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
]