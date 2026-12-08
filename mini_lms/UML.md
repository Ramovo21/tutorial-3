# Tutorial 3 — Thiết kế Online Learning Platform

Các sơ đồ mô tả hệ thống mục tiêu theo trang 238–239 của PDF: FastAPI, PostgreSQL, OAuth 2.0, Stripe, AWS S3, SendGrid. Phạm vi Flask/SQLite chạy được được ghi trong `TUTORIAL_3.md`. Mermaid dùng flowchart biểu diễn Use Case và Component vì không có cú pháp UML native cho hai loại này.

## 1. Use Case

```mermaid
flowchart LR
    Student["Student"]
    Instructor["Instructor"]
    Admin["Admin"]
    Stripe["Stripe - Payment Gateway"]
    S3["AWS S3 - Video Storage"]
    SendGrid["SendGrid - Notification"]
    subgraph LMS["Online Learning Platform"]
        Browse([Browse published courses])
        Enrol([Enrol in course])
        Watch([Watch lecture])
        Submit([Submit quiz answers])
        Progress([Track progress])
        Discuss([Post discussion question])
        Charge([Process payment])
        Notify([Send notification])
        Grade([Auto-grade quiz])
        Update([Update progress])
        Create([Create course])
        Upload([Upload video lecture])
        Publish([Publish or unpublish course])
        AddQuiz([Add quiz to lecture])
        Analytics([View enrolment and completion analytics])
        Users([Manage user accounts])
        Review([Approve or reject course])
        Revenue([Generate revenue report])
    end
    Student --- Browse & Enrol & Watch & Submit & Progress & Discuss
    Instructor --- Create & Upload & Publish & AddQuiz & Analytics
    Admin --- Users & Review & Revenue
    Enrol -->|"«include»"| Charge
    Enrol -->|"«include»"| Notify
    Submit -->|"«include»"| Grade
    Grade -->|"«include»"| Update
    Watch -->|"«include»"| Update
    Charge --- Stripe
    Upload --- S3
    Watch --- S3
    Notify --- SendGrid
```

- Enrol include Process payment: mỗi lần thử đăng ký phải thanh toán.
- Enrol include Send notification: sinh viên được thông báo cả thành công và thất bại; giảng viên nhận thông báo khi thành công.
- Submit include Auto-grade: mọi lượt nộp quiz được chấm tự động để trả kết quả ngay.
- Auto-grade include Update progress: kết quả quiz được dùng cập nhật tiến độ.
- Watch include Update progress: ghi nhận bài giảng đã xem để tính lại tiến độ.

OAuth là điều kiện truy cập xuyên suốt, thể hiện tại Sequence/Component. Thử thanh toán lại là một lần thực hiện Enrol mới.

## 2. Class Diagram — domain

Mỗi lớp domain bắt buộc có ít nhất bốn thuộc tính và hai phương thức. `watched_lecture_ids` và `passed_quiz_ids` là tập hợp để xem/nộp lại không tăng tiến độ hai lần.

```mermaid
classDiagram
    class Student {
        +UUID id
        +str name
        +str email
        +str preferred_language
        +enrol(course_id) Enrolment
        +submit_quiz(quiz_id, answers) float
        +watch_lecture(lecture_id) void
        +post_question(course_id, body) void
    }
    class Instructor {
        +UUID id
        +str name
        +str email
        +str bio
        +create_course(title) Course
        +upload_lecture(course_id, video) Lecture
        +publish_course(course_id) void
        +view_analytics(course_id) dict
    }
    class Admin {
        +UUID id
        +str name
        +str email
        +str department
        +manage_user(user_id, changes) void
        +review_course(course_id, approved) void
        +generate_revenue_report(period) dict
    }
    class Course {
        +UUID id
        +str title
        +int price_minor_units
        +str review_status
        +bool is_published
        +publish() void
        +unpublish() void
        +add_lecture(lecture) void
    }
    class Lecture {
        +UUID id
        +str title
        +str video_object_key
        +int order_index
        +int duration_seconds
        +get_video_url() str
        +mark_watched(student_id) void
    }
    class Quiz {
        +UUID id
        +str title
        +float pass_mark
        +float max_score
        +grade(answers) float
        +add_question(question) void
    }
    class Enrolment {
        +UUID id
        +datetime enrolled_at
        +str status
        +float progress_percent
        +set watched_lecture_ids
        +set passed_quiz_ids
        +cancel() void
        +update_progress(course) float
        +is_completed() bool
    }
    class Payment {
        +UUID id
        +int amount_minor_units
        +str currency
        +str status
        +str gateway_reference
        +datetime attempted_at
        +is_successful() bool
        +get_receipt() dict
    }
    class DiscussionPost {
        +UUID id
        +str body
        +datetime created_at
        +datetime edited_at
        +edit(body) void
        +remove() void
    }
    Instructor "1" --> "0..*" Course : creates
    Admin "0..1" --> "0..*" Course : reviews
    Admin "0..*" --> "0..*" Student : manages
    Admin "0..*" --> "0..*" Instructor : manages
    Course "1" *-- "0..*" Lecture : owns
    Lecture "1" *-- "0..*" Quiz : owns
    Student "1" --> "0..*" Enrolment : has
    Course "1" --> "0..*" Enrolment : receives
    Student "1" --> "0..*" Payment : attempts
    Course "1" --> "0..*" Payment : priced_for
    Enrolment "0..1" --> "1" Payment : successful_charge
    Course "1" *-- "0..*" DiscussionPost : contains
    Student "1" --> "0..*" DiscussionPost : authors
```

Course có thể chưa có lecture khi còn draft nên dùng `0..*`. Payment lưu mỗi lần thử: thất bại tồn tại độc lập; thành công gắn một Enrolment. Không dùng composition Enrolment–Payment vì cần giữ lịch sử thanh toán khi đăng ký bị hủy. Không thêm aggregation/inheritance khi miền không cần chúng.

Quy tắc tiến độ: `100 * (số lecture đã xem + số quiz đã pass) / (tổng lecture + tổng quiz)`; mẫu số 0 cho kết quả 0. Enrolment mới có hai tập rỗng và tiến độ 0. Chỉ ghi nhận nội dung thuộc khóa học đã đăng ký.

### Class Diagram — application và adapters

Đây là phần tiếp của cùng mô hình class, bổ sung participant trong Sequence và dependency trong Component. Các interface/support classes khai báo hợp đồng, không phải tám domain classes bắt buộc ở trên.

```mermaid
classDiagram
    class AuthMiddleware {
        +validate_token(token) Student
    }
    class EnrollmentController {
        +enrol(request) Response
    }
    class EnrollmentService {
        +enrol(student_id, course_id) Enrolment
    }
    class CourseService {
        +get_published(course_id) Course
        +upload_lecture(course_id, file) Lecture
    }
    class PaymentService {
        +charge(student_id, amount) Payment
    }
    class NotificationService {
        +notify(recipient, message) void
    }
    class EnrollmentRepository {
        <<interface>>
        +record_success(payment, enrolment) void
        +record_failure(payment) void
    }
    class PostgresEnrollmentRepository {
        +record_success(payment, enrolment) void
        +record_failure(payment) void
    }
    class PaymentGateway {
        <<interface>>
        +charge(student_id, amount) Payment
    }
    class StripeAdapter {
        +charge(student_id, amount) Payment
    }
    class NotificationGateway {
        <<interface>>
        +send(recipient, message) void
    }
    class SendGridAdapter {
        +send(recipient, message) void
    }
    class VideoStorage {
        <<interface>>
        +upload(file) str
        +signed_url(key) str
    }
    class S3Adapter {
        +upload(file) str
        +signed_url(key) str
    }
    class Stripe {
        <<external>>
    }
    class SendGrid {
        <<external>>
    }
    class S3 {
        <<external>>
    }
    AuthMiddleware ..> Student : authenticated identity
    AuthMiddleware ..> EnrollmentController
    EnrollmentController ..> EnrollmentService
    EnrollmentService ..> CourseService
    EnrollmentService ..> PaymentService
    EnrollmentService ..> NotificationService
    EnrollmentService ..> EnrollmentRepository
    EnrollmentService ..> Enrolment : creates
    EnrollmentService ..> Payment : records
    CourseService ..> Course
    CourseService ..> VideoStorage
    PaymentService ..> PaymentGateway
    NotificationService ..> NotificationGateway
    EnrollmentRepository <|.. PostgresEnrollmentRepository
    PaymentGateway <|.. StripeAdapter
    NotificationGateway <|.. SendGridAdapter
    VideoStorage <|.. S3Adapter
    StripeAdapter ..> Stripe
    SendGridAdapter ..> SendGrid
    S3Adapter ..> S3
```

Service nhận interface qua dependency injection; composition root gắn implementation. Dependency không gắn multiplicity vì không biểu diễn số lượng domain objects.

## 3. Sequence — Enrol in Course

```mermaid
sequenceDiagram
    actor Student
    participant Auth as AuthMiddleware
    participant API as EnrollmentController
    participant Enrol as EnrollmentService
    participant Course as CourseService
    participant Pay as PaymentService
    participant Gateway as StripeAdapter
    participant Stripe
    participant Repo as PostgresEnrollmentRepository
    participant Notify as NotificationService
    participant Mail as SendGridAdapter
    participant SendGrid
    Student->>Auth: POST /courses/{id}/enrol + Bearer token
    Auth->>Auth: validate_token(token)
    alt Token invalid
        Auth-->>Student: 401 Unauthorized
    else Token valid
        Auth->>API: enrol(request with student identity)
        API->>Enrol: enrol(student_id, course_id)
        Enrol->>Course: get_published(course_id)
        Course-->>Enrol: Course(price, instructor)
        Enrol->>Pay: charge(student_id, price)
        Pay->>Gateway: charge(student_id, price)
        Gateway->>Stripe: Charge request
        Stripe-->>Gateway: Charge outcome and reference
        Gateway-->>Pay: Payment
        Pay-->>Enrol: Payment
        alt Payment successful
            Enrol->>Enrol: Create active Enrolment with progress 0
            Enrol->>Repo: record_success(payment, enrolment)
            Note over Repo: One PostgreSQL transaction stores payment and enrolment, including progress
            Repo-->>Enrol: Committed
            Enrol->>Notify: notify(student, confirmation)
            Notify->>Mail: send(student, confirmation)
            Mail->>SendGrid: Send student confirmation
            SendGrid-->>Mail: Accepted
            Enrol->>Notify: notify(instructor, new enrolment)
            Notify->>Mail: send(instructor, new enrolment)
            Mail->>SendGrid: Send instructor notification
            SendGrid-->>Mail: Accepted
            Enrol-->>API: Enrolment
            API-->>Student: 201 Created
        else Payment declined
            Enrol->>Repo: record_failure(payment)
            Repo-->>Enrol: Failed attempt saved, no active enrolment
            Enrol->>Notify: notify(student, payment failed and enrolment cancelled)
            Notify->>Mail: send(student, failure)
            Mail->>SendGrid: Send failure notification
            SendGrid-->>Mail: Accepted
            Enrol-->>API: Payment declined
            API-->>Student: 402 Payment Required
        end
    end
```

`PostgresEnrollmentRepository` thực thi `EnrollmentRepository`; adapter che chi tiết dịch vụ ngoài. S3 chỉ tham gia upload/xem video. Sequence mô tả hai kết quả thanh toán; lỗi mạng/gửi mail sau commit cần retry/outbox khi triển khai thật. Nếu lưu DB thất bại sau charge, cần reconciliation/refund; transaction DB không rollback được Stripe. Các tình huống mở rộng này chưa được triển khai trong demo.

## 4. Component — layered monolith

```mermaid
flowchart TB
    Client["Web / Mobile Client"]
    subgraph Application["LMS - one deployable application"]
        subgraph API["API layer - FastAPI"]
            Auth["AuthMiddleware - OAuth 2.0"]
            Router["REST router / EnrollmentController"]
        end
        subgraph Services["Application service layer"]
            Enrol["EnrollmentService"]
            Course["CourseService"]
            Quiz["QuizService"]
            Progress["ProgressService"]
            Discussion["DiscussionService"]
            User["UserService"]
            Reports["Analytics / Revenue service"]
            Pay["PaymentService"]
            Notify["NotificationService"]
        end
        subgraph Ports["Abstract interfaces"]
            EnrollmentRepo["EnrollmentRepository"]
            DomainRepo["Course / Quiz / User / Discussion repositories"]
            PayPort["PaymentGateway"]
            MailPort["NotificationGateway"]
            VideoPort["VideoStorage"]
        end
        subgraph Adapters["Infrastructure adapters"]
            PgEnrol["PostgresEnrollmentRepository"]
            PgDomain["PostgreSQL domain repositories"]
            StripeAdapter["StripeAdapter"]
            MailAdapter["SendGridAdapter"]
            S3Adapter["S3Adapter"]
        end
    end
    DB[("PostgreSQL")]
    Stripe["External: Stripe"]
    S3["External: AWS S3"]
    SendGrid["External: SendGrid"]
    Client -->|HTTPS + Bearer token| Auth
    Auth -->|Validated identity| Router
    Router --> Enrol & Course & Quiz & Progress & Discussion & User & Reports
    Enrol --> Course & Pay & Notify & EnrollmentRepo
    Quiz --> Progress
    Course --> Progress & DomainRepo & VideoPort
    Quiz & Progress & Discussion & User & Reports --> DomainRepo
    Pay --> PayPort
    Notify --> MailPort
    PgEnrol -. implements .-> EnrollmentRepo
    PgDomain -. implements .-> DomainRepo
    StripeAdapter -. implements .-> PayPort
    MailAdapter -. implements .-> MailPort
    S3Adapter -. implements .-> VideoPort
    PgEnrol & PgDomain --> DB
    StripeAdapter --> Stripe
    S3Adapter --> S3
    MailAdapter --> SendGrid
```

Nét liền từ service đến port là dependency; nét đứt từ adapter đến port là implementation. Composition root inject adapter tương ứng. Auth đứng trước router/service; endpoint LMS đi qua xác thực. S3 cung cấp URL ký sau khi kiểm tra quyền.

Các service khác ánh xạ domain tương ứng: CourseService → Course/Lecture, QuizService → Quiz, ProgressService → Enrolment, UserService → Student/Instructor/Admin, DiscussionService → DiscussionPost, Reports → Course/Enrolment/Payment. Component tổng hợp các service này; Class tập trung domain và participant của luồng đăng ký.

## 5. Kiểm tra nhất quán

| Nội dung | Use Case | Class | Sequence / Component |
|---|---|---|---|
| Người dùng | Ba human actors | Student, Instructor, Admin | Xác thực identity; thông báo giảng viên; admin qua User/Course/Reports |
| Thanh toán | Enrol include Charge; Stripe | Payment, PaymentService, gateway/adapter | Gọi Stripe, xử lý hai kết quả |
| Thông báo | Enrol include Notify; SendGrid | NotificationService, gateway/adapter | Thành công hai người nhận; thất bại sinh viên |
| Tiến độ | Watch/Grade include Update | Enrolment và hai tập ID | Khởi tạo 0; ProgressService cập nhật sau học/quiz |
| Video | Upload, Watch, S3 | Lecture, VideoStorage, S3Adapter | CourseService nối S3; không cần S3 trong luồng đăng ký |
| Persistence | Không phải actor nghiệp vụ | Repository interface và adapter | Adapter ghi PostgreSQL; auth không truy cập nghiệp vụ trực tiếp |

Self-review đã đối chiếu participant và dependency ở trên. Peer review với nhóm khác cần thực hiện theo bảng cuối `TUTORIAL_3.md`.
