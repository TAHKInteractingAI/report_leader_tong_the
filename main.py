"""
Entrypoint chạy bot SAM gửi mẫu báo cáo tổng thể lên nhóm GetReport (MS Teams).
"""
import argparse
import gc
from src.reporter import run_report_leader

# Vô hiệu hóa garbage collection tự động để tránh conflict với undetected_chromedriver
gc.disable()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="SAM Bot gửi mẫu Tổng thể lên GetReport")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Kiểm tra đọc Sheet, đăng nhập Teams và mở nhóm GetReport nhưng không gửi tin.",
    )
    args = parser.parse_args()
    run_report_leader(dry_run=args.dry_run)