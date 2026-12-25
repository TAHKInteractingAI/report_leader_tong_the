# SAM Report Bot

Bot tự động tổng hợp dữ liệu báo cáo từ Google Sheets và đăng lên một cuộc hội thoại MS Teams theo lịch trình.

Repository không chứa thông tin tài khoản, phiên đăng nhập, ID bảng dữ liệu hoặc ID cuộc trò chuyện.

## Tính năng

- Đọc dữ liệu báo cáo từ Google Sheets.
- Định dạng và gửi mẫu tổng thể vào MS Teams.
- Hỗ trợ chế độ dry-run để kiểm tra trước khi gửi.
- Chạy thủ công hoặc theo lịch trong GitHub Actions.

## Yêu cầu

- Python 3.12+
- Google Service Account có quyền đọc bảng dữ liệu.
- Phiên đăng nhập hợp lệ của tài khoản bot MS Teams.
- Quyền truy cập cuộc hội thoại đích.

## Cấu hình

Chạy bot bằng GitHub Actions hoặc máy cục bộ. Không commit bất kỳ credential hoặc session nào.

Các secret cần thiết trong **Settings → Secrets and variables → Actions**:

| Tên                  | Mục đích                                            |
| -------------------- | --------------------------------------------------- |
| `GOOGLE_CREDENTIALS` | Nội dung JSON credential của Google Service Account |
| `TEAMS_SESSION`      | Phiên đăng nhập đã mã hóa của tài khoản bot         |
| `SPREADSHEET_ID`     | ID của bảng dữ liệu nguồn                           |

Các biến tùy chọn:

- `TEAMS_CHAT`: tên hoặc thông tin định danh cuộc hội thoại đích.
- `REPORT_SHEET_NAME`: tên tab nguồn.

Trước khi chạy, chia sẻ bảng dữ liệu cho địa chỉ `client_email` trong credential với quyền đọc tối thiểu. Không lưu credential hoặc session trong repository.

## Chạy cục bộ

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python main.py --dry-run
```

Điền giá trị vào `.env` sau khi tạo từ `.env.example`.

## GitHub Actions

1. Nạp toàn bộ secret ở mục **Cấu hình**.
2. Vào **Actions** và chọn workflow của bot.
3. Chạy với chế độ dry-run trước.
4. Chỉ bật chế độ gửi thật sau khi kiểm tra kết quả.

Log và screenshot chụp trong pipeline phải được xem xét trước khi chia sẻ công khai.

## Bảo mật

- Không commit `.env`, file JSON credential, file session hoặc screenshot.
- Không đăng ID bảng dữ liệu, địa chỉ tài khoản bot hoặc thông tin phiên đăng nhập.
- Xoay credential/session ngay nếu có nghi ngờ bị lộ.
- Giữ repository ở chế độ private nếu dữ liệu hoặc quy trình không phù hợp công khai.
