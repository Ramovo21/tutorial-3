# Mini LMS — Tutorial 3

Bài giải và demo cho **Tutorial 3: Designing a Learning Management System**. Đã đối chiếu bản PDF trong Downloads, trang 235–241/353, và [chương trên website sách](https://book.agentic-swe.dev/tutorial_3.html).

## Nội dung để đọc / trình bày

| Yêu cầu | Tệp |
|---|---|
| Part 1: phân tích lỗi và sửa `TaskService` | [TUTORIAL_3.md](TUTORIAL_3.md), [task_service.py](task_service.py) |
| Part 2: kiến trúc cho A/B/C và lựa chọn cho LMS | [TUTORIAL_3.md](TUTORIAL_3.md) |
| Part 3: Use Case, Class, Sequence, Component và kiểm tra nhất quán | [UML.md](UML.md) |
| Part 4: hàm gốc và hai lượt refactor | [clean_code.py](clean_code.py) |
| Demo bổ sung: đăng ký, payment Strategy, Repository, thông báo | [app.py](app.py), [services.py](services.py) |
| So sánh SOLID trước/sau cho demo | [before.py](before.py), [services.py](services.py) |

UML mô tả **hệ thống mục tiêu FastAPI/PostgreSQL/OAuth 2.0** và các dịch vụ ngoài. Demo chạy bằng **Flask/SQLite**, chỉ minh họa đăng ký khóa học; thanh toán/thông báo đều giả lập. Upload video, quiz, quản trị và báo cáo có trong thiết kế nhưng chưa triển khai. Không cần tài khoản Stripe/S3/SendGrid để chạy bài.

## Chạy trên Windows

Mở PowerShell trong thư mục `Mini_LMS_Demo`, rồi:

```powershell
cd mini_lms
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Nếu đã có `.venv`, bỏ qua bước tạo môi trường. Mở **http://127.0.0.1:5000**. Dừng bằng Ctrl+C. Database luôn nằm cạnh `app.py`, không phụ thuộc thư mục gọi lệnh. Database phiên bản cũ được bổ sung cột tiến độ và giữ các đăng ký hiện có khi khởi động.

## Kịch bản demo 5–7 phút

1. Đọc phần chẩn đoán `TaskService` trong `TUTORIAL_3.md`, chỉ ra constructor inject hai interface trong `task_service.py`.
2. Trình bày lựa chọn kiến trúc A/B/C và bốn sơ đồ trong `UML.md` bằng trình xem Markdown hỗ trợ Mermaid.
3. Mở web, chọn thanh toán **Thất bại**: có thông báo cho sinh viên, không thêm dòng đăng ký.
4. Chọn **Thành công**: thêm dòng tiến độ **0%**, hiển thị hai thông báo cho sinh viên và giảng viên. Đây là thông báo giả lập của lần gửi form, không phải email thật.
5. Mở `services.py`: thay strategy không phải sửa `enroll`; SQL nằm trong repository; connection được đóng rõ ràng.
6. Mở `clean_code.py`: so sánh hàm gốc, Round 1 đổi tên, Round 2 giảm lồng điều kiện; chạy test dưới đây.

Demo chưa chống đăng ký trùng; gửi lại form thành công tạo thêm dòng. Tiến độ chỉ khởi tạo 0%, chưa có bài học/quiz để cập nhật. Peer review trong lớp cần được thực hiện và ghi lại thật theo phần cuối `TUTORIAL_3.md`.

## Kiểm thử

Chạy trong `mini_lms`:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s . -p "test_*.py" -v
```

Test dùng database tạm, không sửa `lms.db` của demo. Bao gồm thanh toán hai nhánh, người nhận thông báo, tiến độ ban đầu, thứ tự xử lý, migration dữ liệu cũ, SQL parameters, HTTP form hợp lệ/không hợp lệ, HTML escaping, dependency injection của TaskService và giữ nguyên hành vi qua hai lượt refactor.
