# Tutorial 3 — Designing a Learning Management System

Bài thực hành Tutorial 3 gồm phân tích SOLID, lựa chọn kiến trúc, bốn loại UML, refactor hai lượt và demo đăng ký khóa học.

- [Hướng dẫn demo và kiểm thử](mini_lms/README.md)
- [Bài giải Tutorial 3](mini_lms/TUTORIAL_3.md)
- [Sơ đồ UML](mini_lms/UML.md)
- [Bộ slide và hướng dẫn trình bày](presentation/README.md)
- [PowerPoint](presentation/Tutorial_3_LMS.pptx) · [PDF](presentation/Tutorial_3_LMS.pdf)
- [Phân công và lời thoại](presentation/PHAN_CONG_VA_LOI_THOAI.md): Bảo → Bạn → Khánh → Thạnh

## Chạy demo trên Windows

Yêu cầu Python 3.10 trở lên; bộ test đã chạy với Python 3.12.

```powershell
cd mini_lms
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Mở http://127.0.0.1:5000. SQLite database được tạo tự động khi chạy; database và môi trường Python cục bộ không đưa vào Git.

## Kiểm thử

Chạy trong thư mục `mini_lms`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s . -p "test_*.py" -v
```

## Phạm vi

Thiết kế UML mô tả hệ thống mục tiêu FastAPI/PostgreSQL/OAuth 2.0 cùng Stripe, S3 và SendGrid. Demo dùng Flask/SQLite để minh họa đăng ký, thanh toán và thông báo giả lập; chưa triển khai toàn bộ LMS.

Nguồn bài tập: [Tutorial 3 — Agentic Software Engineering](https://book.agentic-swe.dev/tutorial_3.html).
