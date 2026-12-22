# Report Leader - Tổng Thể (GetReport)

Tự động đọc cột A của tab **`tổng thể`** trong Google Sheets **Report Leader** và gửi vào nhóm **`GetReport`** trên MS Teams (`teams.live.com/v2/`) qua tài khoản **Bot SAM** lúc **10:10 sáng hằng ngày (giờ Việt Nam - Asia/Ho_Chi_Minh)**.

## GitHub Actions Secrets

Vào **Settings → Secrets and variables → Actions → New repository secret**:

- `GOOGLE_CREDENTIALS`: Toàn bộ nội dung JSON của Service Account (nhớ share file `Report Leader` quyền **Viewer** cho `client_email` và bật **Google Sheets API**).
- `TEAMS_SESSION`: Chuỗi session nén `zlib` + `base64` của Bot SAM (`teams_session.txt`).
- `SPREADSHEET_ID`: `1ix1D8qMD6DYTsCWtxevoUfBde8FP2vx_UF_bmKzFBng` (hoặc dùng mặc định).

_(Không cần `TEAMS_CHAT_URL` vì bot tự điều hướng vào nhóm `GetReport` trên `teams.live.com/v2/`)._

## Đưa lên GitHub & Chạy thử

```bash
git init -b main
git status
git add .
git commit -m "Setup SAM Bot overall report for GetReport at 10:10 AM"
gh repo create TAHKInteractingAI/sam-report-tong-the --private --source=. --remote=origin --push
```

Sau khi nạp đủ Secrets:

1. Vào Actions → SAM Bot - GetReport Tổng Thể → Run workflow (để trống ô Gửi thật vào nhóm GetReport) để test dry-run + tải artifact teams-screenshots xem ảnh chụp màn hình.
2. Khi dry-run chạy xanh, chọn tích Gửi thật vào nhóm GetReport để kiểm tra tin nhắn lên nhóm GetReport.

---

### Việc cần làm ngay bây giờ (vì gần 10h10 sáng rồi)

1. Thay các file trên vào thư mục `sam-report-tong-the/`, **đưa `GOOGLE_CREDENTIALS.json` và `teams_session.txt` ra ngoài thư mục**.
2. Kiểm tra `git status` chắc chắn không còn file bí mật nào → push lên repo `TAHKInteractingAI/sam-report-tong-the`.
3. Nạp 3 secret (`GOOGLE_CREDENTIALS`, `TEAMS_SESSION`, `SPREADSHEET_ID`) và share quyền **Viewer** file `Report Leader` cho `sam-report-bot@banded-coder-516503-g3.iam.gserviceaccount.com`.
4. Chạy **Run workflow** ở chế độ dry-run trước, xem artifact `teams-screenshots` thấy mở đúng nhóm `GetReport` là xong!
