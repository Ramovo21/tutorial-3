# Tutorial 3 — Bài thực hành thiết kế LMS

Nguồn đối chiếu: *Agentic Software Engineering: A Practical Guide for the AI-Native Engineer*, Tutorial 3, trang 235–241 của bản PDF 353 trang có sẵn trong Downloads (bản in ghi 06/05/2026). [Bản web của chương](https://book.agentic-swe.dev/tutorial_3.html).

Đây là bài giải kèm demo minh họa. `UML.md` mô tả **hệ thống mục tiêu của đề**: FastAPI, PostgreSQL, OAuth 2.0, Stripe, S3 và SendGrid. Web Flask/SQLite chỉ chạy lát cắt đăng ký khóa học bằng dịch vụ giả lập. Các chức năng còn lại được thiết kế trong UML, chưa được triển khai trong demo. Tutorial yêu cầu sản phẩm thiết kế và refactor, không yêu cầu triển khai đầy đủ hệ thống mục tiêu.

## Part 1 — Chẩn đoán thiết kế và refactor

### 1.1. Đánh dấu các vấn đề trong `TaskService` của đề

Vị trí dưới đây được nhận diện theo đoạn mã, tránh nhầm số dòng giữa bản PDF và web.

| Vị trí trong mã gốc | Vấn đề | Cách giải quyết |
|---|---|---|
| `__init__` tự mở kết nối `psycopg2` | DIP: service phụ thuộc trực tiếp vào chi tiết PostgreSQL; cấu hình bị viết cố định | Inject `TaskRepository` qua constructor; adapter sở hữu connection và cấu hình |
| `process(self, t, f, uid)` | Tên không bộc lộ ý nghĩa, thiếu type annotations | Đổi thành `create_task(title, include_user_tasks, user_id)` |
| `t == "" or t == None` | Dùng phép bằng thay vì `is None`; validation lẫn với I/O | Dùng guard clause trước khi tạo task; không thực hiện I/O khi tên không hợp lệ |
| Hai câu SQL dùng f-string | SQL injection khi title/user chứa dữ liệu điều khiển SQL | Đưa SQL vào repository adapter và bind parameters, không ghép chuỗi |
| Tạo SMTP và gửi mail trong service | SRP: lưu dữ liệu và chi tiết giao tiếp email cùng một lớp | Inject `TaskNotifier`; adapter phụ trách SMTP/SendGrid |
| `if f == True`, `if reverse == True` | So sánh boolean thừa, giảm khả năng đọc | Dùng điều kiện boolean trực tiếp |
| Hai phương thức cùng tên `process` | Python ghi đè phương thức thứ nhất; không phải overload theo số tham số | Tách `create_task` và chức năng sắp xếp thành tên riêng |
| Sorting bị cố định theo `date` | OCP/Strategy: thêm cách sắp xếp phải sửa nhánh trong service | Nếu cần nhiều thứ tự, inject sort key/strategy; không trộn sorting với tạo task |
| Connection/cursor/SMTP không được đóng rõ ràng | Rò rỉ tài nguyên, khó xử lý lỗi | Adapter quản lý vòng đời tài nguyên bằng context manager/`finally` |
| Trả `None`, dictionary hoặc danh sách | Hợp đồng kết quả không rõ | Khai báo union chính xác; bản mở rộng có thể dùng result object thống nhất |

`task_service.py` thực hiện phần sửa constructor và phương thức tạo task theo đề: chỉ nhận abstract interfaces, có type annotations, tách lưu trữ và thông báo. `Task` là đối tượng dữ liệu có tên trường rõ ràng. Trường hợp tên rỗng vẫn trả `None`; trả một task hoặc danh sách theo cờ. Việc thay dictionary bằng dataclass là thay đổi API có chủ ý trong Part 1, không phải bài giữ nguyên hành vi của Part 4.

Repository thực tế phải bind SQL parameters. Ví dụ SQLite trong `services.py` dùng `VALUES (?, ?, 0)` và truyền tuple dữ liệu riêng. Khi dùng PostgreSQL, adapter dùng placeholder phù hợp driver; service không tự xây SQL.

### 1.2. Liên hệ với demo LMS

- SRP: controller đọc form; `enroll` điều phối nghiệp vụ; repository lưu dữ liệu; notifier ghi thông báo giả lập.
- DIP: `enroll` nhận `Repository`, `Payment`, `Notifier`, không tự tạo các implementation.
- Strategy/OCP: controller chọn `ApprovedPayment` hoặc `DeclinedPayment`, cùng hợp đồng `pay(amount)`. Thêm adapter khác không cần sửa `enroll`.
- Repository: SQL nằm trong `SQLiteRepository`. `closing(connection)` đóng connection sau transaction, khắc phục lỗi khóa file trên Windows.
- `before.py` là ví dụ bổ sung của LMS để so sánh trước/sau; không thay thế việc phân tích `TaskService` của đề.

## Part 2 — Quyết định kiến trúc

### A — Nhóm hai người, MVP ba tháng: monolith có phân lớp

Một ứng dụng triển khai chung giúp nhóm nhỏ tập trung tính năng và kiểm thử, phù hợp nguyên tắc “Monolith First” ở mục 3.4.5. Chia controller/service/repository bên trong vẫn giữ ranh giới trách nhiệm, trong khi microservices làm phát sinh vận hành, network và deployment quá sức nhóm.

### B — Doanh nghiệp, tám nhóm sở hữu tám miền: microservices

Mỗi nhóm sở hữu một service và dữ liệu của miền mình để triển khai độc lập, phù hợp ưu điểm tổ chức và triển khai ở mục 3.4.4. Đổi lại cần observability, quản lý hợp đồng API và nhất quán phân tán; layered monolith chỉ thuyết phục hơn nếu các miền thực tế còn gắn chặt và chưa cần phát hành độc lập.

### C — 100.000 sự kiện/phút, email/SMS/audit: event-driven

Broker tách producer khỏi các consumer, cho phép fan-out và mở rộng từng kênh thông báo theo mục 3.4.3. Đổi lại phải xử lý retry, trùng sự kiện, dead-letter queue và eventual consistency; gọi đồng bộ nối tiếp dễ tạo nghẽn và lan truyền lỗi.

### Áp dụng vào kịch bản LMS

Chọn layered monolith cho thiết kế LMS ban đầu: chưa có dữ kiện yêu cầu tám nhóm hay tải như C, nên tránh giả định cần hệ phân tán. Component diagram thể hiện FastAPI/auth/router → application services → repository/PostgreSQL; Stripe, S3, SendGrid đi qua các adapter. Đây là lựa chọn riêng cho LMS, không có nghĩa cả A/B/C dùng chung kiến trúc.

## Part 3 — Bốn UML và kiểm tra nhất quán

Xem `UML.md`: Use Case, Class, Sequence và Component. Activity diagram không thay thế Component diagram. Các quan hệ include được giải thích ngay sau Use Case; Class có đủ tám lớp bắt buộc, ít nhất bốn thuộc tính và hai phương thức mỗi lớp; Sequence có cả hai kết quả thanh toán; Component thể hiện auth và ba dịch vụ ngoài.

Các quyết định thống nhất:

| Vấn đề của bản demo cũ | Cách giải quyết trong thiết kế |
|---|---|
| Chỉ có Student | Use Case bổ sung Instructor, Admin và Stripe/S3/SendGrid |
| Class chỉ mô tả interface | Bổ sung domain model và các service/interface dùng trong Sequence |
| Sequence gọi thẳng payment từ Flask | Thiết kế dùng AuthMiddleware → EnrollmentController → EnrollmentService |
| Chưa có progress | Thành công tạo Enrolment với `progress_percent = 0` trong transaction |
| Chỉ thông báo thành công cho sinh viên | Thành công thông báo Student và Instructor; thất bại thông báo Student |
| Thiếu trạng thái payment khi retry | Mỗi lần thử có Payment riêng; chỉ lần thành công mới gắn Enrolment |
| Không có Component | Bổ sung các tầng, adapters và ba external services |
| Dễ hiểu nhầm Flask là kiến trúc đề | Bảng ánh xạ dưới đây phân biệt thiết kế mục tiêu và demo chạy được |

| Thiết kế mục tiêu | Minh họa chạy trong demo |
|---|---|
| FastAPI/OAuth/REST controller | Flask HTML form, không triển khai đăng nhập |
| EnrollmentService | Hàm `enroll` |
| PaymentService/Stripe adapter | Hai strategy thanh toán giả lập |
| NotificationService/SendGrid adapter | Danh sách thông báo giả lập trong kết quả POST |
| EnrollmentRepository/PostgreSQL | SQLite, chỉ lưu tên, khóa học, tiến độ ban đầu |
| Course/Lecture/Quiz và S3 | Danh sách khóa học tĩnh; chưa có upload/xem video/quiz |
| Instructor/Admin, discussion, analytics/report | Chỉ có trong thiết kế UML |

Giới hạn demo: chưa chống đăng ký lặp, chưa lưu lịch sử payment, chưa có progress thực tế từ bài học/quiz, chưa có retry thông báo bền vững. Chọn mock không có nghĩa đã tích hợp Stripe hay gửi mail thật.

## Part 4 — Hai lượt Clean Code refactor

Xem `clean_code.py` theo thứ tự `proc` → `filter_visible_enrollments_round1` → `filter_visible_enrollments`.

1. **Round 1:** chỉ đổi tên biến/hàm, thêm type annotations và comment giải thích vì sao cờ chỉ bỏ điều kiện deadline. Vẫn giữ vòng lặp, thứ tự kiểm tra và logic `status == 1` cùng `deadline <= cutoff`.
2. **Round 2:** dùng `is_active` và list comprehension để giảm lồng điều kiện. Giữ nguyên thứ tự phần tử, giữ bản ghi trùng và không sửa danh sách đầu vào.

Quy ước kiểu cho bài này: deadline và cutoff là `datetime` cùng loại timezone; tuple vẫn có bốn trường `(id, course_id, status, deadline)`. “Visible” ở đây là đúng quy tắc của hàm gốc: chỉ active, và khi cờ false thì deadline phải nhỏ hơn hoặc bằng cutoff; không tự đổi dấu thành `>=` theo trực giác.

Kiểm thử so sánh cả hai bản refactor với hàm gốc trên danh sách rỗng, các status khác nhau, deadline trước/đúng/sau cutoff, hai giá trị cờ, bản ghi trùng và thứ tự đầu vào.

## Cross-review để thực hiện trong lớp

Phần trao đổi với nhóm khác cần người học thực hiện thật; tài liệu này không giả định đã có peer review.

- Part 1: người đọc kiểm tra constructor chỉ nhận interface, storage và notification tách nhau.
- Part 2: trình bày lựa chọn A/B/C; ghi lựa chọn khác và trade-off cụ thể ở mục 3.4.
- Part 3: kiểm tra participant Sequence có trong Class và các dependency có trong Component.
- Part 4: che phần thân hàm, nhờ bạn đoán hành vi từ signature, rồi ghi tên nào gây hiểu nhầm.

| Người review / ngày | Nhận xét thực tế | Thay đổi sau review |
|---|---|---|
| Chưa thực hiện | Điền sau khi trao đổi trong lớp | Điền thay đổi đã thống nhất |
