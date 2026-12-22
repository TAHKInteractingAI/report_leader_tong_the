import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import get_hcm_now, TEAMS_CHAT, SPREADSHEET_ID, REPORT_SHEET_NAME
from src.sheets import load_report_content
from src.composer import compose_overall_report
from src.teams import login, open_chat, send_message


def run_report_leader(dry_run: bool = False):
    now_hcm = get_hcm_now()
    print("=" * 70)
    print("🚀 BẮT ĐẦU CHẠY BOT SAM GỬI MẪU TỔNG THỂ")
    print(f" - Giờ Việt Nam (HCM) : {now_hcm.strftime('%Y-%m-%d %H:%M:%S %Z%z')}")
    print(f" - Spreadsheet ID     : {SPREADSHEET_ID}")
    print(f" - Sheet nguồn        : {REPORT_SHEET_NAME}")
    print(f" - Nhóm Teams đích    : {TEAMS_CHAT}")
    print(f" - Chế độ             : {'DRY-RUN (chỉ kiểm tra)' if dry_run else 'GỬI THẬT'}")
    print("=" * 70)

    print(f"\n[Bước 1/3] Đang tải dữ liệu từ sheet '{REPORT_SHEET_NAME}'...")
    rows = load_report_content()
    text_msg = compose_overall_report(rows)
    print(f"📦 Đã đọc {len(text_msg.splitlines())} dòng từ cột A.")

    print("\n[Bước 2/3] Đang đăng nhập MS Teams tài khoản bot SAM...")
    driver = None
    for attempt in range(1, 4):
        print(f"👉 Thử đăng nhập lần {attempt}/3...")
        driver = login()
        if driver:
            break
        time.sleep(3)

    if not driver:
        print("❌ Đăng nhập Teams thất bại sau 3 lần thử!")
        sys.exit(1)

    print("\n[Bước 3/3] Đang mở nhóm GetReport và xử lý tin nhắn...")
    try:
        chat_opened = False
        for attempt in range(1, 4):
            print(f"👉 Thử mở nhóm '{TEAMS_CHAT}' lần {attempt}/3...")
            if open_chat(driver, TEAMS_CHAT):
                chat_opened = True
                break
            time.sleep(3)

        if not chat_opened:
            raise RuntimeError(f"Không thể mở nhóm '{TEAMS_CHAT}' sau 3 lần thử!")

        if not send_message(driver, text_msg, dry_run=dry_run):
            raise RuntimeError("Gửi tin nhắn vào nhóm Teams thất bại!")
    finally:
        try:
            driver.quit()
            print("🔒 Đã đóng trình duyệt Chrome.")
        except Exception:
            pass