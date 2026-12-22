# report_leader_tong_the

Python 3.12 và GitHub Actions. Đọc lại cột A của tab tổng thể trong Report Leader mỗi lần chạy. Dòng đầu phải là TỔNG THỂ: và phải có nội dung phía dưới. Giữ dòng trống ở giữa, bỏ khoảng trắng hai đầu từng ô. Không ghép tab template hay report. Chỉ để nội dung được phép gửi vào cột A.

## Đưa lên GitHub

Giải nén, mở PowerShell trong thư mục có main.py. Cần Git và GitHub CLI đã đăng nhập với quyền tạo repo và ghi workflow. Thay chủ repo nếu tài khoản triển khai khác.

    gh auth login
    git init -b main
    git add .
    git commit -m "Schedule SAM daily overall template for GetReport"
    gh repo create TAHKInteractingAI/sam-report-tong-the --private --source=. --remote=origin --push

## Settings → Secrets and variables → Actions → New repository secret

- GOOGLE_CREDENTIALS — JSON service account của dự án đã bật Google Sheets API. Chia sẻ Report Leader quyền Viewer cho client_email.
- SPREADSHEET_ID — chuỗi giữa /d/ và /edit của đúng file có tab tổng thể.
- TEAMS_CHAT_URL — mở nhóm GetReport trên Teams Web và sao chép URL từ thanh địa chỉ. Cần dạng https://teams.microsoft.com/v2/#/chat/19:...@thread.v2 hoặc tương đương có ID nhóm trong path hoặc fragment. Không dùng link mời. Xác minh nhóm và ID trước khi cấu hình.
- TEAMS_SESSION — dùng phiên tài khoản SAM do quản trị viên cấp theo quy trình bot hiện tại. Mã yêu cầu Playwright storage_state JSON (cookies, origins) nén zlib rồi base64. Xác nhận định dạng và tài khoản trước khi dùng. Cần cấp lại khi hết hạn. Không đưa phiên vào chat, log hoặc Git. Secret của repo cũ không tự chuyển sang repo mới.

## Kiểm tra và vận hành

1. Actions → SAM GetReport → Run workflow, để trống ô gửi thật. Chạy test rồi kiểm tra đọc Sheet, URL, tiêu đề và ô nhập mà không gõ tin. Kiểm tra quyền của SAM thủ công trước lần gửi đầu.
2. Lịch tự chạy trên nhánh mặc định khi Actions được bật và workflow đã push. Cron 10 3 \* \* \* theo UTC tương ứng 10h10 Việt Nam cả tuần. Job có thể trễ. Nếu cần chờ nghiệm thu, tạm Disable workflow trước khi cấu hình đủ secret. Đánh dấu gửi thật khi chạy tay sẽ tạo thêm tin.
3. Nếu job lỗi sau Enter, kiểm tra nhóm trước khi chạy lại. Không tự gửi lại. Kiểm tra tin hiện trong giao diện không đảm bảo máy chủ đã giao tin. Phiên hết hạn, thay đổi URL, tiêu đề hay selector Teams có thể làm job dừng. Cần đối chiếu giao diện thực tế tại hàm deliver. Chỉ dùng phiên SAM được phép tự động hóa.
4. Test cục bộ trong môi trường ảo bằng các lệnh sau. Bài test Chromium chặn mạng và dùng HTML giả lập.

   python -m pip install -r requirements.txt
   python -m playwright install chromium
   python -m unittest -v

Tham khảo README https://github.com/TAHKInteractingAI/report_leader_tts_post và https://github.com/TAHKInteractingAI/report_leader. Mã viết riêng, chưa xác nhận tương thích phiên thực tế.
