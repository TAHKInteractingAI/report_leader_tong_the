import os
import json
from typing import List, Any, Optional
import gspread
from google.auth import default
from google.oauth2.service_account import Credentials
from .config import (
    SCOPES,
    SPREADSHEET_ID,
    REPORT_SHEET_NAME,
)


def get_gspread_client(credentials_path="service_account.json") -> gspread.Client:
    env_cred = (
        os.getenv("GOOGLE_CREDENTIALS")
        or os.getenv("GCP_SA_KEY")
        or os.getenv("GCP_CREDENTIALS_JSON")
    )
    if env_cred:
        clean_cred = env_cred.strip()
        if clean_cred.startswith("{"):
            info = json.loads(clean_cred)
            creds = Credentials.from_service_account_info(info, scopes=SCOPES)
            print("✅ Đã nạp Google credentials từ biến môi trường.")
            return gspread.authorize(creds)
        if os.path.exists(clean_cred):
            creds = Credentials.from_service_account_file(clean_cred, scopes=SCOPES)
            print(f"✅ Đã nạp Google credentials từ file: {clean_cred}")
            return gspread.authorize(creds)

    possible_paths = [
        credentials_path,
        "service_account.json",
        "gcp-credentials.json",
        "credentials.json",
        os.path.join(os.path.dirname(__file__), "..", credentials_path),
    ]
    for path in possible_paths:
        if path and os.path.exists(path):
            creds = Credentials.from_service_account_file(path, scopes=SCOPES)
            print(f"✅ Đã nạp Google credentials từ file: {path}")
            return gspread.authorize(creds)

    try:
        creds, _ = default()
        return gspread.authorize(creds)
    except Exception as e:
        raise FileNotFoundError(
            "Không thể kết nối Google Sheets API. Vui lòng thiết lập GOOGLE_CREDENTIALS."
        ) from e


def fetch_sheet_rows(
    spreadsheet: gspread.Spreadsheet, sheet_name: str
) -> List[List[Any]]:
    worksheet = None
    for ws in spreadsheet.worksheets():
        if ws.title.strip().lower() == sheet_name.strip().lower():
            worksheet = ws
            break

    if not worksheet:
        raise ValueError(
            f"Không tìm thấy sheet '{sheet_name}'. Các sheet hiện có: {[w.title for w in spreadsheet.worksheets()]}"
        )

    rows = worksheet.get_all_values()
    print(f"✅ Đã tải {len(rows)} dòng từ sheet '{worksheet.title}'")
    return rows


def load_report_content(spreadsheet_id: Optional[str] = None) -> List[List[Any]]:
    sheet_id = (spreadsheet_id or SPREADSHEET_ID or "").strip()
    if not sheet_id:
        raise ValueError(
            "Không tìm thấy SPREADSHEET_ID. Vui lòng cấu hình secret hoặc biến môi trường."
        )
    client = get_gspread_client()
    spreadsheet = client.open_by_key(sheet_id)
    print("✅ Đã mở bảng tính nguồn.")
    return fetch_sheet_rows(spreadsheet, REPORT_SHEET_NAME)