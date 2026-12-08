# Phân công và lời thoại — Tutorial 3

16 slide chính + 2 slide phụ lục; khoảng 13 phút 40 giây, thêm 2–3 phút hỏi đáp. Thứ tự trình bày: Bảo → Bạn → Khánh → Thạnh.

| Người | Slide | Thời gian | Trọng tâm | Chuẩn bị trước buổi nói |
|---|---|---|---|---|
| Bảo | 1–4 | 3:15 | Mở đầu, yêu cầu, bối cảnh, phân tích lỗi | Đọc Part 1; dẫn nhóm và giữ giờ |
| Bạn | 5–8 | 3:35 | DI, patterns, kiến trúc, Component | Đọc task_service.py và services.py; hỗ trợ kỹ thuật |
| Khánh | 9–12 | 3:20 | Use Case, Class, Sequence, consistency | Đọc UML.md; giải thích multiplicity và hai nhánh thanh toán |
| Thạnh | 13–16 | 3:30 | Refactor, demo, tests, kết luận | Đọc clean_code.py; tập thao tác demo; mở sẵn web |

## Chuẩn bị và mở bài

- Mở `Tutorial_3_LMS.pptx` bằng PowerPoint; bật Presenter View để xem lời thoại trong Notes.
- Nếu không có PowerPoint, mở `Tutorial_3_LMS.html`: phím ←/→ đổi slide, F toàn màn hình, N hiện lời thoại. Khi chiếu lớp, tắt lời thoại.
- PDF dùng làm bản dự phòng, không chứa Notes.
- Mở http://127.0.0.1:5000 trước buổi nói. Demo Flask đang chạy nền tại thời điểm bàn giao; nếu khởi động lại máy, chạy `mini_lms/.venv/Scripts/python.exe mini_lms/app.py` từ thư mục dự án.
- Không đọc nguyên văn tất cả chữ trên slide. Dùng lời thoại dưới đây để tập, điều chỉnh theo cách nói của từng người.

## Kịch bản live demo (Thạnh, tối đa 90 giây)

1. Ghi nhận số dòng đăng ký hiện tại; tên sinh viên `Demo Nhom 4`, khóa Software Engineering.
2. Chọn Thất bại → bấm đăng ký một lần → chỉ ra thông báo sinh viên và số dòng không tăng.
3. Chọn Thành công → bấm một lần → chỉ ra dòng mới, progress 0%, thông báo cho sinh viên và Giảng viên An.
4. Quay lại slide 15. Không refresh trang POST vì demo chưa chống đăng ký lặp.
5. Nếu máy lỗi, dùng `assets/demo_failure.png`, `assets/demo_success.png`, `assets/demo_progress.png`; nói rõ đây là ảnh chụp kiểm thử dự phòng.

Lưu ý khi trả lời: thanh toán/email đều giả lập; video/quiz/admin thuộc thiết kế mục tiêu, chưa được triển khai trong demo.

## Lời thoại theo slide

### Slide 01 — Thiết kế LMS: từ nguyên tắc đến demo

**Bảo · 25 giây**

Chào thầy/cô và các bạn. Nhóm trình bày Tutorial 3: Designing a Learning Management System. Mục tiêu là chứng minh sự liên kết giữa nguyên tắc thiết kế, kiến trúc, UML và refactor. Demo đăng ký khóa học là ví dụ chạy được để kiểm chứng một phần thiết kế. Bài gồm bốn người, khoảng 14 phút, chưa tính hỏi đáp.

### Slide 02 — Tutorial 3 yêu cầu những gì?

**Bảo · 40 giây**

Bốn đầu ra của bài là phân tích code lỗi, lựa chọn kiến trúc có lập luận, bốn sơ đồ UML nhất quán và refactor qua hai lượt. Vì vậy chỉ có một web đăng ký khóa học là chưa đủ. Tài liệu TUTORIAL_3.md trình bày bài giải; code và UML cung cấp bằng chứng tương ứng. Phần peer review với nhóm khác vẫn cần thực hiện thật trong lớp.

### Slide 03 — Bối cảnh: nền tảng học trực tuyến

**Bảo · 45 giây**

Hệ thống có ba tác nhân con người: sinh viên học và đăng ký, giảng viên quản lý khóa học, quản trị viên quản lý tài khoản và phê duyệt. Ba hệ thống ngoài là Stripe, S3 và SendGrid. Thiết kế mục tiêu trong đề dùng FastAPI, PostgreSQL và OAuth 2.0. Bản demo dùng Flask và SQLite để chạy nhanh tại lớp; không tuyên bố đã triển khai các tích hợp thật.

### Slide 04 — Chẩn đoán: điều gì khiến code khó đổi?

**Bảo · 85 giây**

Ví dụ TaskService của đề tự tạo kết nối PostgreSQL và tự gửi SMTP. Điều đó vi phạm DIP và gom nhiều trách nhiệm theo SRP. Tên process, t, f, uid không nói lên ý định. Hai hàm cùng tên process trong Python làm hàm sau ghi đè hàm trước, không phải overload. SQL dùng f-string tạo nguy cơ injection. Sorting cố định làm khó thêm quy tắc, gợi ý Strategy. Ta không chỉ nói code xấu mà phải chỉ ra vị trí, nguyên tắc và cách sửa. Chuyển lời: sau khi nhận diện vấn đề, Bạn sẽ giải thích cách tách trách nhiệm và chọn kiến trúc.

### Slide 05 — Refactor TaskService bằng dependency injection

**Bạn · 55 giây**

Constructor nhận TaskRepository và TaskNotifier thay vì tự tạo database hoặc SMTP. Hàm create_task kiểm tra title, tạo Task, lưu qua repository rồi thông báo qua notifier. Mã này tách chi tiết I/O khỏi nghiệp vụ, giúp dùng mock khi kiểm thử. Đổi database hay email provider không cần sửa logic tạo task. Ví dụ trên slide được rút gọn; file task_service.py có type annotations và các nhánh trả kết quả đầy đủ.

### Slide 06 — Áp dụng nguyên tắc vào demo đăng ký

**Bạn · 45 giây**

Trong demo, hàm enroll nhận ba dependency: Repository, Payment và Notifier. Controller chọn ApprovedPayment hoặc DeclinedPayment, hai implementation chung hợp đồng pay. Đây là Strategy kết hợp injection. Repository gom SQL và đóng connection rõ ràng. Notification ghi thông báo giả lập. Khi thêm payment adapter mới, không sửa logic enroll. Hai strategy hiện tại là kịch bản mô phỏng thành công/thất bại, không phải hai cổng thanh toán thật.

### Slide 07 — Kiến trúc phải phù hợp với bối cảnh

**Bạn · 65 giây**

A là nhóm hai người với ba tháng: chọn monolith phân lớp để giảm chi phí triển khai. B có tám nhóm sở hữu các miền độc lập: microservices hỗ trợ phát hành riêng, nhưng cần quản lý hợp đồng và vận hành phân tán. C cần 100 nghìn sự kiện mỗi phút, fan-out email, SMS và audit: event-driven tách producer/consumer, đổi lại phải xử lý trùng lặp và retry. Không có kiến trúc tốt nhất cho mọi trường hợp. LMS của bài chưa có dữ kiện tải hoặc tổ chức như B/C nên chọn layered monolith là hợp lý.

### Slide 08 — Component: phân lớp và cô lập tích hợp ngoài

**Bạn · 50 giây**

Đây là hình rút gọn của Component diagram. Request được OAuth middleware xác thực trước khi vào controller và service. Service nhận repository hoặc gateway interface; adapter nối PostgreSQL, Stripe, S3 và SendGrid. Mũi tên trên slide biểu diễn luồng gọi; bản UML đầy đủ phân biệt dependency và implementation. Các chức năng quiz, discussion, user, reports vẫn thuộc cùng ứng dụng monolith. Chuyển lời: Khánh sẽ đi từ góc nhìn actor tới domain và luồng đăng ký.

### Slide 09 — Use Case: ai tương tác với hệ thống?

**Khánh · 45 giây**

Use Case tổng hợp các nhóm hành vi và xác định ranh giới LMS. Sinh viên đăng ký, học, làm quiz và thảo luận; giảng viên tạo nội dung; admin quản trị và duyệt khóa học. Enrol include payment và notification vì đều thuộc hợp đồng đăng ký. Auto-grade được include trong Submit quiz. Slide chỉ rút gọn các nhóm use case để dễ nhìn; UML.md có toàn bộ actor, các quan hệ include và lời giải thích.

### Slide 10 — Class: mô hình miền phải phản ánh hành vi

**Khánh · 50 giây**

Các lớp cốt lõi là Student, Instructor, Admin, Course, Lecture, Quiz, Enrolment và Payment. Course sở hữu lecture; lecture sở hữu quiz. Student có nhiều enrolment và mỗi enrolment thuộc một course. Payment ghi từng lần thử, vì thế payment thất bại vẫn tồn tại mà không cần enrolment active. Bản đầy đủ có ít nhất bốn thuộc tính và hai phương thức mỗi lớp bắt buộc. Đây là đồ thị khái niệm rút gọn, không thay thế class diagram đầy đủ.

### Slide 11 — Sequence: xử lý cả thành công lẫn thất bại

**Khánh · 60 giây**

Luồng bắt đầu từ request có token. Sau xác thực, service lấy giá khóa học và gọi payment gateway. Thành công thì ghi payment và enrolment trong transaction, khởi tạo progress 0 rồi thông báo cho sinh viên và giảng viên. Thất bại thì chỉ ghi lần thanh toán thất bại trong thiết kế mục tiêu, không tạo enrolment active và báo sinh viên. Hai nhánh đều phải có thông báo. Demo nhỏ chỉ lưu đăng ký thành công, chưa lưu lịch sử payment. Nếu bị hỏi lỗi DB sau charge, transaction DB không thể hoàn tác Stripe; triển khai thật cần reconciliation hoặc refund.

### Slide 12 — Bốn sơ đồ phải kể cùng một câu chuyện

**Khánh · 45 giây**

Use Case trả lời ai làm gì; Class xác định dữ liệu và trách nhiệm; Sequence mô tả thứ tự gọi; Component đặt các trách nhiệm vào tầng và adapter. Khi đối chiếu, participant trong sequence phải tìm được trong class view, và dependency phải được thể hiện trong component. Phải phân biệt thiết kế đầy đủ với demo giới hạn. Thiếu auth trong demo không được trình bày như đã triển khai OAuth. Chuyển lời: Thạnh sẽ trình bày refactor giữ nguyên hành vi, chạy demo và báo cáo kiểm thử.

### Slide 13 — Clean Code: đổi cách viết, giữ kết quả

**Thạnh · 60 giây**

Hàm gốc proc dùng tên khó hiểu. Round 1 chỉ đổi tên, thêm type annotations và một comment giải thích ý nghĩa cờ; không đổi logic. Round 2 tách is_active và dùng list comprehension để giảm lồng if. Điều kiện đúng là active và cờ bật hoặc deadline nhỏ hơn bằng cutoff. Không được đổi dấu theo trực giác. Test so sánh hai phiên bản với hàm gốc, gồm danh sách rỗng, deadline trước đúng sau mốc, hai giá trị cờ, bản ghi trùng và thứ tự đầu vào.

### Slide 14 — Live demo: một lần thất bại, một lần thành công

**Thạnh · 90 giây**

Chuyển sang trình duyệt tại http://127.0.0.1:5000. Dùng tên Demo Nhom 4 và chọn Software Engineering. Ghi nhận số dòng hiện có. Lần một chọn Thất bại: không tăng số dòng, có thông báo sinh viên. Lần hai chọn Thành công: thêm một dòng progress 0%, có thông báo cho sinh viên và Giảng viên An. Chỉ nhấn một lần, không refresh POST vì demo chưa chống đăng ký trùng. Quay lại slide. Nếu web không chạy, dùng ba ảnh trong thư mục assets và nói rõ đó là ảnh chụp kiểm thử, không giả vờ thao tác trực tiếp.

### Slide 15 — Kiểm chứng bằng 15 test đang chạy thành công

**Thạnh · 40 giây**

Bộ test đã chạy thực tế bằng unittest. Sáu test service kiểm tra hai kết quả thanh toán, thứ tự gọi, lỗi lưu dữ liệu, migration và SQL parameters. Bốn test web kiểm tra giao diện, nhập liệu và HTML escaping. Năm test còn lại kiểm tra TaskService và tính tương đương hai lượt refactor. Lỗi SQLite cũ là context manager quản lý transaction nhưng không tự đóng connection; dùng closing để tránh khóa file trên Windows. Test pass chứng minh các hành vi đã kiểm tra, không có nghĩa đã hoàn thành một LMS production.

### Slide 16 — Kết luận: thiết kế phải kiểm chứng được

**Thạnh · 20 giây**

Ba điểm kết luận là: tách trách nhiệm giúp thay đổi ít ảnh hưởng; lựa chọn kiến trúc cần bối cảnh và đánh đổi; sơ đồ, code và test phải thống nhất. Nhóm đã cung cấp đủ bốn phần của Tutorial 3 và demo đăng ký chạy được. Các tích hợp thật cùng quiz, video, quản trị vẫn là phạm vi thiết kế. Cảm ơn thầy/cô và các bạn; nhóm xin nhận câu hỏi.

### Slide 17 — Phân công cho 4 thành viên

**Bảo · 0 giây**

Slide phụ lục để nhóm tập dượt. Bảo mở đầu và phân tích lỗi. Bạn giải thích giải pháp và kiến trúc. Khánh phụ trách UML. Thạnh trình bày clean code, demo và test. Bạn hỗ trợ kỹ thuật nếu demo gặp vấn đề; Bảo theo dõi thời gian. Thứ tự trình bày đã được nhóm chốt.

### Slide 18 — Câu hỏi thường gặp & nguồn đối chiếu

**Bảo · 0 giây**

Nguồn chính là Tutorial 3 của sách Agentic Software Engineering, trang 235–241 trong bản PDF 353 trang. Mã nguồn local gồm task_service.py, clean_code.py, services.py và UML.md. Khi được hỏi vì sao demo không dùng FastAPI, trả lời đó là lát cắt minh họa bổ sung; kiến trúc mục tiêu vẫn theo đề. Không tuyên bố đã có peer review hoặc tích hợp Stripe thật. Nếu hỏi lỗi DB sau charge, nêu transaction DB không hoàn tác hệ thống thanh toán, cần reconciliation/refund.

## Trách nhiệm hỏi đáp

- Bảo: các vi phạm SRP/DIP, tên biến và trùng phương thức.
- Bạn: vì sao chọn monolith/microservices/event-driven; vì sao mock là Strategy.
- Khánh: domain relationships, hai nhánh payment, auth và ranh giới hệ thống.
- Thạnh: giữ nguyên hành vi refactor, phạm vi test và giới hạn demo.

## Nguồn

Tutorial 3, PDF trang 235–241/353; https://book.agentic-swe.dev/tutorial_3.html. Mã nguồn và tài liệu trong `mini_lms/`. Sơ đồ trên slide là bản rút gọn để trình bày; `UML.md` chứa đặc tả đầy đủ. Peer review với nhóm khác chưa được thực hiện thay cho người học.
