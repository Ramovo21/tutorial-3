"""Create editable PPTX and an offline HTML deck from the same layout."""
import base64
import html
import json
import math
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.util import Inches, Pt

OUT = Path(__file__).resolve().parent
W, H = 1280, 720
C = {"bg": "0B1324", "panel": "142139", "ink": "F2F6FC", "muted": "A6B6CE", "teal": "48D8BF", "blue": "6DADFF", "amber": "FFD079", "red": "FF8C9B", "line": "304360"}
SLIDES = []
CURRENT = None
SPEAKERS = {1: "Bảo", 2: "Bạn", 3: "Khánh", 4: "Thạnh"}


def personalize(value):
    value = value.replace("Tên TV 1–4 là chỗ giữ để thay tên thật.", "Thứ tự trình bày: Bảo → Bạn → Khánh → Thạnh.")
    value = value.replace("Có thể thay tên TV 1–4 khi chốt danh sách.", "Thứ tự trình bày đã được nhóm chốt.")
    for number, name in SPEAKERS.items():
        for prefix in ("TV", "Thành viên", "thành viên", "Người", "người"):
            value = value.replace(f"{prefix} {number}", name)
    return value


def element(kind, **kwargs):
    CURRENT["elements"].append({"kind": kind, **kwargs})


def text(x, y, w, h, value, size=24, color="ink", bold=False, font="Aptos", align="left"):
    element("text", x=x, y=y, w=w, h=h, value=personalize(value), size=size, color=C.get(color, color), bold=bold, font=font, align=align)


def rect(x, y, w, h, color="panel", stroke=None):
    element("rect", x=x, y=y, w=w, h=h, color=C.get(color, color), stroke=C.get(stroke, stroke))


def line(x1, y1, x2, y2, color="line", arrow=False):
    element("line", x1=x1, y1=y1, x2=x2, y2=y2, color=C.get(color, color), arrow=arrow)


def image(x, y, w, h, name):
    element("image", x=x, y=y, w=w, h=h, path=str(OUT / "assets" / name))


def label(x, y, value, color="teal", width=200):
    text(x, y, width, 26, value, 15, color, True)


def card(x, y, w, h, title, body, accent="teal", size=24):
    rect(x, y, w, h)
    rect(x, y, 4, h, accent)
    text(x+24, y+20, w-48, 44, title, 27, accent, True)
    text(x+24, y+79, w-48, h-94, body, size)


def node(x, y, w, h, title, body="", accent="teal"):
    rect(x, y, w, h, "panel", "line")
    text(x+12, y+12, w-24, 30, title, 22, accent, True, align="center")
    if body:
        text(x+12, y+49, w-24, h-55, body, 19, "ink", align="center")


def new(title, section, speaker, seconds, notes, subtitle=""):
    global CURRENT
    CURRENT = {"title": title, "section": section, "speaker": speaker, "speaker_name": SPEAKERS[speaker], "seconds": seconds, "notes": personalize(notes), "elements": []}
    SLIDES.append(CURRENT)
    label(54, 32, f"TUTORIAL 3  /  {section.upper()}", width=950)
    text(54, 80, 1170, 60, title, 39, bold=True)
    if subtitle:
        text(56, 144, 1160, 46, subtitle, 21, "muted")
    line(54, 666, 1226, 666)
    text(54, 682, 870, 22, "MINI LMS  ·  Thiết kế → mã nguồn → kiểm chứng", 14, "muted")
    text(945, 682, 280, 22, f"TV {speaker}  ·  {len(SLIDES):02d}", 14, "muted", align="right")


new("Thiết kế LMS: từ nguyên tắc đến demo", "Mở đầu", 1, 25,
    "Chào thầy/cô và các bạn. Nhóm trình bày Tutorial 3: Designing a Learning Management System. Mục tiêu là chứng minh sự liên kết giữa nguyên tắc thiết kế, kiến trúc, UML và refactor. Demo đăng ký khóa học là ví dụ chạy được để kiểm chứng một phần thiết kế. Bài gồm bốn người, khoảng 14 phút, chưa tính hỏi đáp.")
label(58, 211, "DESIGNING A LEARNING MANAGEMENT SYSTEM", width=950)
text(54, 264, 760, 140, "Một bài toán.\nBốn góc nhìn thiết kế.", 54, bold=True)
text(58, 436, 710, 75, "SOLID • Kiến trúc • UML • Clean Code\nKèm demo Flask/SQLite và 15 kiểm thử", 26, "muted")
for i, (a,b) in enumerate([("01", "Chẩn đoán"), ("02", "Kiến trúc"), ("03", "Mô hình hóa"), ("04", "Kiểm chứng")]):
    yy = 215 + i*94
    rect(900, yy, 326, 76)
    text(918, yy+17, 55, 40, a, 30, "teal", True)
    text(986, yy+22, 225, 34, b, 25)

new("Tutorial 3 yêu cầu những gì?", "Bốn sản phẩm", 1, 40,
    "Bốn đầu ra của bài là phân tích code lỗi, lựa chọn kiến trúc có lập luận, bốn sơ đồ UML nhất quán và refactor qua hai lượt. Vì vậy chỉ có một web đăng ký khóa học là chưa đủ. Tài liệu TUTORIAL_3.md trình bày bài giải; code và UML cung cấp bằng chứng tương ứng. Phần peer review với nhóm khác vẫn cần thực hiện thật trong lớp.",
    "Trọng tâm là thiết kế có lập luận; ứng dụng chạy được là phần minh họa.")
for x,y,title,body,color in [
    (54,215,"01  Chẩn đoán code","Gắn lỗi với SOLID / Clean Code\nSửa TaskService bằng interface","teal"),
    (654,215,"02  Quyết định kiến trúc","Chọn cho ba tình huống A/B/C\nGiải thích lợi ích và đánh đổi","blue"),
    (54,430,"03  Bốn sơ đồ UML","Use Case • Class\nSequence • Component","amber"),
    (654,430,"04  Refactor hai lượt","Đổi tên → cải thiện cấu trúc\nGiữ nguyên hành vi hàm gốc","teal")]:
    card(x,y,572,192,title,body,color,24)

new("Bối cảnh: nền tảng học trực tuyến", "Kịch bản LMS", 1, 45,
    "Hệ thống có ba tác nhân con người: sinh viên học và đăng ký, giảng viên quản lý khóa học, quản trị viên quản lý tài khoản và phê duyệt. Ba hệ thống ngoài là Stripe, S3 và SendGrid. Thiết kế mục tiêu trong đề dùng FastAPI, PostgreSQL và OAuth 2.0. Bản demo dùng Flask và SQLite để chạy nhanh tại lớp; không tuyên bố đã triển khai các tích hợp thật.",
    "Ba tác nhân con người + ba hệ thống ngoài")
for x,title,body,col in [(54,"Student","Đăng ký và xem bài giảng\nLàm quiz, theo dõi tiến độ\nĐặt câu hỏi","teal"),(454,"Instructor","Tạo / xuất bản khóa học\nUpload video, thêm quiz\nXem thống kê","blue"),(854,"Admin","Quản lý tài khoản\nDuyệt khóa học\nBáo cáo doanh thu","amber")]:
    card(x,211,372,237,title,body,col,23)
for x,title,body in [(54,"Stripe","Thanh toán"),(454,"AWS S3","Lưu trữ video"),(854,"SendGrid","Thông báo")]:
    node(x,479,372,106,title,body)
text(58,610,1160,32,"THIẾT KẾ MỤC TIÊU   FastAPI + PostgreSQL + OAuth 2.0",22,"muted")

new("Chẩn đoán: điều gì khiến code khó đổi?", "Part 1 · Design principles", 1, 85,
    "Ví dụ TaskService của đề tự tạo kết nối PostgreSQL và tự gửi SMTP. Điều đó vi phạm DIP và gom nhiều trách nhiệm theo SRP. Tên process, t, f, uid không nói lên ý định. Hai hàm cùng tên process trong Python làm hàm sau ghi đè hàm trước, không phải overload. SQL dùng f-string tạo nguy cơ injection. Sorting cố định làm khó thêm quy tắc, gợi ý Strategy. Ta không chỉ nói code xấu mà phải chỉ ra vị trí, nguyên tắc và cách sửa. Chuyển lời: sau khi nhận diện vấn đề, thành viên 2 sẽ giải thích cách tách trách nhiệm và chọn kiến trúc.")
rows=[("Tự tạo psycopg2 connection", "DIP", "Inject repository abstraction"),
      ("Tự gửi SMTP trong service", "SRP", "Tách notifier"),
      ("process(t, f, uid)", "Naming", "Đặt tên theo ý định"),
      ("Hai phương thức process", "Ghi đè hàm", "Tách tên / trách nhiệm"),
      ("SQL ghép bằng f-string", "SQL injection", "Bind parameters"),
      ("Sorting cố định theo date", "OCP / Strategy", "Tách quy tắc sắp xếp")]
for i,(a,b,c) in enumerate(rows):
    yy=194+i*72
    rect(54,yy,1172,61)
    text(72,yy+16,450,32,a,22)
    text(540,yy+16,215,32,b,22,"amber",True)
    text(770,yy+16,435,32,c,22,"teal")

new("Refactor TaskService bằng dependency injection", "Part 1 · Giải pháp", 2, 55,
    "Constructor nhận TaskRepository và TaskNotifier thay vì tự tạo database hoặc SMTP. Hàm create_task kiểm tra title, tạo Task, lưu qua repository rồi thông báo qua notifier. Mã này tách chi tiết I/O khỏi nghiệp vụ, giúp dùng mock khi kiểm thử. Đổi database hay email provider không cần sửa logic tạo task. Ví dụ trên slide được rút gọn; file task_service.py có type annotations và các nhánh trả kết quả đầy đủ.",
    "Service biết hợp đồng; adapter quyết định cách lưu và cách gửi.")
rect(54,215,714,371)
text(77,238,670,325,"class TaskService:\n    def __init__(self, repository, notifier):\n        self.repository = repository\n        self.notifier = notifier\n\n    def create_task(...):\n        ...\n        self.repository.create(task)\n        self.notifier.task_created(task)",22,"ink",font="Consolas")
card(801,215,425,173,"DIP","Phụ thuộc interface\nThay implementation dễ dàng","teal",24)
card(801,411,425,175,"SRP","Storage và notification\ncó trách nhiệm riêng","blue",24)
text(58,610,1160,30,"Mã rút gọn để trình bày • Bản đầy đủ: mini_lms/task_service.py",19,"muted")

new("Áp dụng nguyên tắc vào demo đăng ký", "Patterns trong code", 2, 45,
    "Trong demo, hàm enroll nhận ba dependency: Repository, Payment và Notifier. Controller chọn ApprovedPayment hoặc DeclinedPayment, hai implementation chung hợp đồng pay. Đây là Strategy kết hợp injection. Repository gom SQL và đóng connection rõ ràng. Notification ghi thông báo giả lập. Khi thêm payment adapter mới, không sửa logic enroll. Hai strategy hiện tại là kịch bản mô phỏng thành công/thất bại, không phải hai cổng thanh toán thật.")
node(450,209,380,98,"enroll(repo, payment, notifier)","Điều phối nghiệp vụ")
for x,title,body,col in [(54,"Repository","SQLiteRepository\nLưu đăng ký + tiến độ 0%","blue"),(454,"Payment","Approved / Declined\nCùng phương thức pay(amount)","teal"),(854,"Notifier","Notification\nGhi thông báo giả lập","amber")]:
    line(640,307,x+186,389,col,True)
    node(x,391,372,136,title,body,col)
text(58,574,1160,58,"SRP: tách trách nhiệm   •   DIP: nhận abstraction\nStrategy: thay cách thanh toán   •   Repository: gom truy cập dữ liệu",25)

new("Kiến trúc phải phù hợp với bối cảnh", "Part 2 · A / B / C", 2, 65,
    "A là nhóm hai người với ba tháng: chọn monolith phân lớp để giảm chi phí triển khai. B có tám nhóm sở hữu các miền độc lập: microservices hỗ trợ phát hành riêng, nhưng cần quản lý hợp đồng và vận hành phân tán. C cần 100 nghìn sự kiện mỗi phút, fan-out email, SMS và audit: event-driven tách producer/consumer, đổi lại phải xử lý trùng lặp và retry. Không có kiến trúc tốt nhất cho mọi trường hợp. LMS của bài chưa có dữ kiện tải hoặc tổ chức như B/C nên chọn layered monolith là hợp lý.",
    "Mỗi lựa chọn cần nêu cả lý do và chi phí.")
card(54,215,372,377,"A  →  Monolith","2 người • MVP 3 tháng\n\nDễ phát triển và deploy\nÍt vận hành\n\nĐổi lại: phát hành chung","teal",23)
card(454,215,372,377,"B  →  Microservices","8 nhóm • miền độc lập\n\nSở hữu và deploy riêng\nMở rộng từng service\n\nĐổi lại: hệ phân tán","blue",23)
card(854,215,372,377,"C  →  Event-driven","100.000 events/phút\n\nBroker + nhiều consumer\nFan-out, scale từng kênh\n\nĐổi lại: retry, trùng event","amber",23)
text(58,615,1160,30,"LMS ban đầu: layered monolith, mở rộng khi có dữ kiện thực tế.",22,"muted")

new("Component: phân lớp và cô lập tích hợp ngoài", "Part 3 · Component", 2, 50,
    "Đây là hình rút gọn của Component diagram. Request được OAuth middleware xác thực trước khi vào controller và service. Service nhận repository hoặc gateway interface; adapter nối PostgreSQL, Stripe, S3 và SendGrid. Mũi tên trên slide biểu diễn luồng gọi; bản UML đầy đủ phân biệt dependency và implementation. Các chức năng quiz, discussion, user, reports vẫn thuộc cùng ứng dụng monolith. Chuyển lời: thành viên 3 sẽ đi từ góc nhìn actor tới domain và luồng đăng ký.",
    "Thiết kế mục tiêu theo đề; các tầng nằm trong một ứng dụng triển khai chung.")
node(54,212,230,89,"Client","HTTP + Bearer token")
node(345,212,300,89,"Auth → Controller","FastAPI / OAuth 2.0")
node(706,212,520,89,"Application services","Enrollment • Course • Quiz • User • Reports")
line(284,255,345,255,"teal",True); line(645,255,706,255,"teal",True)
for x,title,body in [(54,"Repository port","PostgreSQL adapter"),(354,"PaymentGateway","Stripe adapter"),(654,"VideoStorage","S3 adapter"),(954,"NotificationGateway","SendGrid adapter")]:
    line(966,301,x+136,382,"line",True)
    node(x,386,272,106,title,body)
for x,title in [(54,"PostgreSQL"),(354,"Stripe"),(654,"AWS S3"),(954,"SendGrid")]:
    line(x+136,492,x+136,550,"teal",True)
    node(x,551,272,64,title,"","blue")

new("Use Case: ai tương tác với hệ thống?", "Part 3 · Use Case", 3, 45,
    "Use Case tổng hợp các nhóm hành vi và xác định ranh giới LMS. Sinh viên đăng ký, học, làm quiz và thảo luận; giảng viên tạo nội dung; admin quản trị và duyệt khóa học. Enrol include payment và notification vì đều thuộc hợp đồng đăng ký. Auto-grade được include trong Submit quiz. Slide chỉ rút gọn các nhóm use case để dễ nhìn; UML.md có toàn bộ actor, các quan hệ include và lời giải thích.",
    "Bản rút gọn cho thuyết trình • Toàn bộ use case và quan hệ: UML.md")
rect(299,213,628,397,"bg","line")
label(324,229,"ONLINE LEARNING PLATFORM",width=560)
for y,title,body,col in [(284,"Học & đăng ký","Browse • Enrol • Watch • Quiz • Discussion","teal"),(391,"Quản lý nội dung","Create • Upload • Publish • Analytics","blue"),(498,"Quản trị nền tảng","Manage users • Review • Revenue report","amber")]:
    node(324,y,578,91,title,body,col)
for y,title,col in [(304,"Student","teal"),(411,"Instructor","blue"),(518,"Admin","amber")]:
    node(54,y,203,65,title,"",col); line(257,y+32,324,y+32,col,True)
for y,title,body in [(274,"Stripe","Process payment"),(391,"S3","Upload / Watch"),(508,"SendGrid","Send notification")]:
    node(974,y,252,93,title,body)
    line(927,y+46,974,y+46,"teal",True)
text(320,622,880,27,"Enrol «include» Payment / Notification; Submit «include» Grade",19,"muted")

new("Class: mô hình miền phải phản ánh hành vi", "Part 3 · Class", 3, 50,
    "Các lớp cốt lõi là Student, Instructor, Admin, Course, Lecture, Quiz, Enrolment và Payment. Course sở hữu lecture; lecture sở hữu quiz. Student có nhiều enrolment và mỗi enrolment thuộc một course. Payment ghi từng lần thử, vì thế payment thất bại vẫn tồn tại mà không cần enrolment active. Bản đầy đủ có ít nhất bốn thuộc tính và hai phương thức mỗi lớp bắt buộc. Đây là đồ thị khái niệm rút gọn, không thay thế class diagram đầy đủ.",
    "Tám lớp cốt lõi • Thuộc tính, phương thức và multiplicity đầy đủ nằm trong UML.md")
node(54,222,230,97,"Instructor","Tạo khóa học","blue")
node(354,222,230,97,"Course","Nội dung và giá")
node(674,222,230,97,"Lecture","Video và thứ tự")
node(994,222,230,97,"Quiz","Câu hỏi và điểm")
line(284,270,354,270,"blue",True); line(584,270,674,270,"teal",True); line(904,270,994,270,"teal",True)
text(584,230,90,27,"1 : N",17,"muted",align="center"); text(904,230,90,27,"1 : N",17,"muted",align="center")
node(54,441,230,97,"Student","Đăng ký / học")
node(354,441,230,97,"Enrolment","Trạng thái + tiến độ")
node(674,441,230,97,"Payment","Kết quả mỗi lần thử","amber")
node(994,441,230,97,"Admin","Duyệt / quản lý","blue")
line(284,489,354,489,"teal",True); line(469,319,469,441,"teal",True); line(584,489,674,489,"amber",True)
text(587,542,420,55,"Chỉ payment thành công\nmới gắn với Enrolment",20,"muted")
text(58,590,510,42,"Progress ban đầu = 0%; cập nhật sau học / quiz.",21)

new("Sequence: xử lý cả thành công lẫn thất bại", "Part 3 · Sequence", 3, 60,
    "Luồng bắt đầu từ request có token. Sau xác thực, service lấy giá khóa học và gọi payment gateway. Thành công thì ghi payment và enrolment trong transaction, khởi tạo progress 0 rồi thông báo cho sinh viên và giảng viên. Thất bại thì chỉ ghi lần thanh toán thất bại trong thiết kế mục tiêu, không tạo enrolment active và báo sinh viên. Hai nhánh đều phải có thông báo. Demo nhỏ chỉ lưu đăng ký thành công, chưa lưu lịch sử payment. Nếu bị hỏi lỗi DB sau charge, transaction DB không thể hoàn tác Stripe; triển khai thật cần reconciliation hoặc refund.",
    "Luồng rút gọn từ Sequence diagram đầy đủ")
for x,title,body in [(54,"1  Request","Student gửi yêu cầu"),(354,"2  Auth","Xác thực OAuth"),(654,"3  Service","Lấy khóa học / giá"),(954,"4  Payment","Charge qua Stripe")]:
    node(x,215,272,103,title,body)
    if x<954: line(x+272,267,x+300,267,"teal",True)
line(1090,318,1090,357,"teal",True)
card(54,376,572,223,"SUCCESS","Lưu Payment + Enrolment\nKhởi tạo progress = 0%\nThông báo Student + Instructor","teal",26)
card(654,376,572,223,"FAILURE","Ghi nhận payment thất bại*\nKhông tạo enrolment active\nThông báo Student","red",26)
text(58,622,1160,27,"* Thiết kế mục tiêu. Demo SQLite chưa lưu lịch sử payment.",19,"muted")

new("Bốn sơ đồ phải kể cùng một câu chuyện", "Kiểm tra nhất quán", 3, 45,
    "Use Case trả lời ai làm gì; Class xác định dữ liệu và trách nhiệm; Sequence mô tả thứ tự gọi; Component đặt các trách nhiệm vào tầng và adapter. Khi đối chiếu, participant trong sequence phải tìm được trong class view, và dependency phải được thể hiện trong component. Phải phân biệt thiết kế đầy đủ với demo giới hạn. Thiếu auth trong demo không được trình bày như đã triển khai OAuth. Chuyển lời: thành viên 4 sẽ trình bày refactor giữ nguyên hành vi, chạy demo và báo cáo kiểm thử.")
for x,title,body,col in [(54,"Use Case","Actor + mục tiêu","teal"),(354,"Class","Dữ liệu + trách nhiệm","blue"),(654,"Sequence","Thứ tự tương tác","amber"),(954,"Component","Tầng + dependency","teal")]:
    node(x,219,272,114,title,body,col)
card(54,375,572,236,"Thiết kế mục tiêu","FastAPI / PostgreSQL / OAuth\nStripe / S3 / SendGrid\nĐủ miền học tập và quản trị","blue",25)
card(654,375,572,236,"Demo chạy được","Flask / SQLite\nThanh toán và thông báo giả lập\nĐăng ký + progress ban đầu","teal",25)

new("Clean Code: đổi cách viết, giữ kết quả", "Part 4 · Hai lượt refactor", 4, 60,
    "Hàm gốc proc dùng tên khó hiểu. Round 1 chỉ đổi tên, thêm type annotations và một comment giải thích ý nghĩa cờ; không đổi logic. Round 2 tách is_active và dùng list comprehension để giảm lồng if. Điều kiện đúng là active và cờ bật hoặc deadline nhỏ hơn bằng cutoff. Không được đổi dấu theo trực giác. Test so sánh hai phiên bản với hàm gốc, gồm danh sách rỗng, deadline trước đúng sau mốc, hai giá trị cờ, bản ghi trùng và thứ tự đầu vào.")
card(54,207,372,170,"Round 1","Đặt tên rõ nghĩa\nThêm type annotations","blue",25)
card(54,400,372,182,"Round 2","Tách is_active\nGiảm điều kiện lồng nhau","teal",25)
rect(454,207,772,375)
text(479,231,724,325,"return [\n    enrollment\n    for enrollment in enrollments\n    if is_active(enrollment)\n    and (include_future_deadlines\n         or enrollment[3] <= cutoff)\n]",25,font="Consolas")
text(58,612,1160,35,"Bất biến: giữ phần tử, thứ tự, bản ghi trùng; không sửa đầu vào.",24,"amber")

new("Live demo: một lần thất bại, một lần thành công", "Demo · 90 giây", 4, 90,
    "Chuyển sang trình duyệt tại http://127.0.0.1:5000. Dùng tên Demo Nhom 4 và chọn Software Engineering. Ghi nhận số dòng hiện có. Lần một chọn Thất bại: không tăng số dòng, có thông báo sinh viên. Lần hai chọn Thành công: thêm một dòng progress 0%, có thông báo cho sinh viên và Giảng viên An. Chỉ nhấn một lần, không refresh POST vì demo chưa chống đăng ký trùng. Quay lại slide. Nếu web không chạy, dùng ba ảnh trong thư mục assets và nói rõ đó là ảnh chụp kiểm thử, không giả vờ thao tác trực tiếp.",
    "http://127.0.0.1:5000  •  Dùng tên “Demo Nhom 4” để dễ nhận diện")
image(54,207,590,420,"demo_success.png")
card(678,207,548,181,"01  Chọn Thất bại","Không thêm đăng ký\nCó thông báo cho sinh viên","red",26)
card(678,412,548,215,"02  Chọn Thành công","Thêm đăng ký, progress 0%\nThông báo sinh viên + giảng viên\nKhông gửi email / charge thật","teal",24)

new("Kiểm chứng bằng 15 test đang chạy thành công", "Validation", 4, 40,
    "Bộ test đã chạy thực tế bằng unittest. Sáu test service kiểm tra hai kết quả thanh toán, thứ tự gọi, lỗi lưu dữ liệu, migration và SQL parameters. Bốn test web kiểm tra giao diện, nhập liệu và HTML escaping. Năm test còn lại kiểm tra TaskService và tính tương đương hai lượt refactor. Lỗi SQLite cũ là context manager quản lý transaction nhưng không tự đóng connection; dùng closing để tránh khóa file trên Windows. Test pass chứng minh các hành vi đã kiểm tra, không có nghĩa đã hoàn thành một LMS production.")
text(58,213,330,153,"15 / 15",92,"teal",True)
text(64,382,350,70,"Kiểm thử thành công\nDatabase tạm, dữ liệu tách biệt",24,"muted")
for yy,title,body in [(211,"06  Service / SQLite","Payment • notification • migration • SQL"),(348,"04  HTTP / giao diện","Form hợp lệ/sai • retry • HTML escaping"),(485,"05  Tutorial exercises","TaskService injection • refactor tương đương")]:
    node(455,yy,771,109,title,body)
text(58,606,355,42,"Bằng chứng: test_results.txt",20,"muted")

new("Kết luận: thiết kế phải kiểm chứng được", "Tổng kết & hỏi đáp", 4, 20,
    "Ba điểm kết luận là: tách trách nhiệm giúp thay đổi ít ảnh hưởng; lựa chọn kiến trúc cần bối cảnh và đánh đổi; sơ đồ, code và test phải thống nhất. Nhóm đã cung cấp đủ bốn phần của Tutorial 3 và demo đăng ký chạy được. Các tích hợp thật cùng quiz, video, quản trị vẫn là phạm vi thiết kế. Cảm ơn thầy/cô và các bạn; nhóm xin nhận câu hỏi.")
for yy,n,title,body in [(216,"01","Tách trách nhiệm","Interface làm rõ ranh giới giữa nghiệp vụ và I/O."),(354,"02","Chọn theo bối cảnh","Kiến trúc có lý do, có chi phí và có giới hạn."),(492,"03","Giữ sự nhất quán","UML giải thích code; test kiểm chứng hành vi.")]:
    rect(54,yy,1172,113)
    text(75,yy+24,80,60,n,42,"teal",True)
    text(180,yy+15,1010,43,title,29,bold=True)
    text(180,yy+63,1010,39,body,24,"muted")

new("Phân công cho 4 thành viên", "Phụ lục · Không tính giờ nói", 1, 0,
    "Slide phụ lục để nhóm tập dượt. Thành viên 1 mở đầu và phân tích lỗi. Thành viên 2 giải thích giải pháp và kiến trúc. Thành viên 3 phụ trách UML. Thành viên 4 trình bày clean code, demo và test. Người 2 hỗ trợ kỹ thuật nếu demo gặp vấn đề; người 1 theo dõi thời gian. Có thể thay tên TV 1–4 khi chốt danh sách.")
rows=[("TV 1","1–4","3 phút 15 giây","Mở đầu, bối cảnh, chẩn đoán code"),("TV 2","5–8","3 phút 35 giây","DI / patterns, kiến trúc, Component"),("TV 3","9–12","3 phút 20 giây","Use Case, Class, Sequence, nhất quán"),("TV 4","13–16","3 phút 30 giây","Clean Code, live demo, test, kết luận")]
for i,(a,b,c,d) in enumerate(rows):
    yy=216+i*91
    rect(54,yy,1172,76)
    text(75,yy+23,102,33,a,25,"teal",True)
    text(182,yy+23,135,33,"Slide "+b,23)
    text(345,yy+23,242,33,c,23,"amber")
    text(607,yy+23,595,33,d,23)
text(58,611,1160,31,"Tổng 13 phút 40 giây + 2–3 phút hỏi đáp • Mỗi người chuẩn bị 1 câu trả lời.",23,"muted")

new("Câu hỏi thường gặp & nguồn đối chiếu", "Phụ lục · Q&A", 1, 0,
    "Nguồn chính là Tutorial 3 của sách Agentic Software Engineering, trang 235–241 trong bản PDF 353 trang. Mã nguồn local gồm task_service.py, clean_code.py, services.py và UML.md. Khi được hỏi vì sao demo không dùng FastAPI, trả lời đó là lát cắt minh họa bổ sung; kiến trúc mục tiêu vẫn theo đề. Không tuyên bố đã có peer review hoặc tích hợp Stripe thật. Nếu hỏi lỗi DB sau charge, nêu transaction DB không hoàn tác hệ thống thanh toán, cần reconciliation/refund.")
for yy,q,a in [(205,"Vì sao Flask thay vì FastAPI?","Flask là demo nhỏ; UML mô tả hệ thống mục tiêu đúng đề."),(316,"Test pass có nghĩa LMS hoàn chỉnh?","Chỉ xác nhận hành vi đã kiểm tra; video/quiz/admin chưa triển khai."),(427,"Thanh toán thật nhưng lưu DB lỗi thì sao?","Cần reconciliation / refund; transaction DB không rollback Stripe.")]:
    text(57,yy,1160,37,q,27,"teal",True)
    text(57,yy+47,1160,40,a,23)
rect(54,552,1172,89)
text(74,566,1130,61,"Nguồn: Tutorial 3, PDF trang 235–241/353\nhttps://book.agentic-swe.dev/tutorial_3.html  •  TUTORIAL_3.md / UML.md / mã nguồn demo",19,"muted")


def rgb(value):
    return RGBColor.from_string(value)


def save_pptx():
    prs = Presentation()
    prs.slide_width = Inches(W/96)
    prs.slide_height = Inches(H/96)
    prs.core_properties.title = "Tutorial 3 — Designing a Learning Management System"
    prs.core_properties.subject = "SOLID, architecture, UML, clean code and local demo"
    prs.core_properties.author = "Bảo, Bạn, Khánh, Thạnh"
    from pptx.enum.text import PP_ALIGN
    for data in SLIDES:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(C["bg"])
        for e in data["elements"]:
            kind = e["kind"]
            if kind == "text":
                shape = slide.shapes.add_textbox(*[Inches(e[k]/96) for k in ("x","y","w","h")])
                frame = shape.text_frame
                frame.clear()
                frame.word_wrap = True
                frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
                for i, value in enumerate(e["value"].split("\n")):
                    p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
                    p.text = value
                    p.font.name = e["font"]
                    p.font.size = Pt(e["size"]*.75)
                    p.font.bold = e["bold"]
                    p.font.color.rgb = rgb(e["color"])
                    p.space_after = Pt(e["size"]*.11)
                    p.alignment = PP_ALIGN.CENTER if e["align"] == "center" else PP_ALIGN.RIGHT if e["align"] == "right" else PP_ALIGN.LEFT
            elif kind == "rect":
                shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,*[Inches(e[k]/96) for k in ("x","y","w","h")])
                shape.fill.solid(); shape.fill.fore_color.rgb = rgb(e["color"])
                if e["stroke"]:
                    shape.line.color.rgb = rgb(e["stroke"])
                else:
                    shape.line.fill.background()
            elif kind == "line":
                shape = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,*[Inches(e[k]/96) for k in ("x1","y1","x2","y2")])
                shape.line.color.rgb = rgb(e["color"])
                shape.line.width = Pt(1.4)
                if e["arrow"]:
                    from pptx.oxml.xmlchemy import OxmlElement
                    end = OxmlElement('a:tailEnd'); end.set('type','triangle')
                    shape.line._get_or_add_ln().append(end)
            elif kind == "image":
                from PIL import Image
                with Image.open(e["path"]) as im:
                    iw,ih=im.size
                scale=min(e["w"]/iw,e["h"]/ih)
                width,height=iw*scale,ih*scale
                slide.shapes.add_picture(e["path"],Inches((e["x"]+(e["w"]-width)/2)/96),Inches(e["y"]/96),width=Inches(width/96),height=Inches(height/96))
        slide.notes_slide.notes_text_frame.text = f"{data['speaker_name']} | {data['seconds']} giây\n\n{data['notes']}"
    prs.save(OUT / "Tutorial_3_LMS.pptx")


def save_html():
    chunks=[]
    for i,data in enumerate(SLIDES):
        parts=[]
        for e in data["elements"]:
            kind=e["kind"]
            if kind in ("text","rect","image"):
                style=f"left:{e['x']}px;top:{e['y']}px;width:{e['w']}px;height:{e['h']}px;"
            if kind == "text":
                style+=f"font-size:{e['size']}px;color:#{e['color']};font-weight:{700 if e['bold'] else 400};font-family:'{e['font']}',Arial,sans-serif;text-align:{e['align']};"
                parts.append(f'<div class="txt" style="{style}">{html.escape(e["value"])}</div>')
            elif kind == "rect":
                style+=f"background:#{e['color']};"+(f"border:1px solid #{e['stroke']};" if e['stroke'] else '')
                parts.append(f'<div class="rect" style="{style}"></div>')
            elif kind == "line":
                marker='marker-end="url(#arrow'+str(i)+')"' if e['arrow'] else ''
                parts.append(f'<svg class="lines" viewBox="0 0 1280 720"><defs><marker id="arrow{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#{e["color"]}"/></marker></defs><line x1="{e["x1"]}" y1="{e["y1"]}" x2="{e["x2"]}" y2="{e["y2"]}" stroke="#{e["color"]}" stroke-width="2" {marker}/></svg>')
            elif kind == "image":
                encoded=base64.b64encode(Path(e['path']).read_bytes()).decode()
                parts.append(f'<img alt="Ảnh chụp demo" style="{style}object-fit:contain;object-position:top;" src="data:image/png;base64,{encoded}">')
        chunks.append(f'<section class="slide" data-index="{i}" aria-label="{html.escape(data["title"])}">'+''.join(parts)+'</section>')
    notes=json.dumps([f"{s['speaker_name']} · {s['seconds']} giây\n\n{s['notes']}" for s in SLIDES],ensure_ascii=False)
    page='''<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Tutorial 3 — LMS</title><style>
    *{box-sizing:border-box}body{margin:0;background:#050a12;color:white;font-family:Arial,sans-serif}.slide{position:relative;width:1280px;height:720px;background:#0B1324;overflow:hidden;display:none;transform-origin:top left}.slide.active{display:block}.txt,.rect,img{position:absolute}.txt{line-height:1.19;white-space:pre-wrap;overflow:visible}.lines{position:absolute;inset:0;width:1280px;height:720px;pointer-events:none}#stage{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%)}#controls{position:fixed;bottom:10px;left:50%;transform:translateX(-50%);display:flex;gap:10px;background:#142139;padding:8px 12px;border-radius:10px;z-index:5;font-size:13px}button{background:#263d5b;color:white;border:0;padding:6px 12px;border-radius:5px;cursor:pointer}#notes{display:none;position:fixed;bottom:55px;right:20px;width:560px;max-height:300px;overflow:auto;white-space:pre-wrap;background:#f2f6fc;color:#0b1324;padding:20px;z-index:6;line-height:1.5;box-shadow:0 4px 30px #0008}body.capture #controls{display:none}@media print{@page{size:13.333333in 7.5in;margin:0}body{background:white}#stage{position:static;transform:none;width:auto!important;height:auto!important}.slide{display:block!important;transform:none!important;break-after:page;page-break-after:always}.slide:last-child{break-after:auto;page-break-after:auto}#controls,#notes{display:none!important}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
    </style></head><body><main id="stage">'''+''.join(chunks)+'''</main><div id="controls"><button id="prev">←</button><span id="counter"></span><button id="next">→</button><button id="toggle">N · Lời thoại</button><button id="full">F · Toàn màn hình</button></div><aside id="notes"></aside><script>
    const notes='''+notes+''';let index=0;const slides=[...document.querySelectorAll('.slide')];const stage=document.getElementById('stage');function resize(){const scale=Math.min(innerWidth/1280,innerHeight/720);stage.style.width=(1280*scale)+'px';stage.style.height=(720*scale)+'px';slides.forEach(s=>s.style.transform='scale('+scale+')')};function show(i){index=Math.max(0,Math.min(slides.length-1,i));slides.forEach((s,j)=>s.classList.toggle('active',j===index));document.getElementById('counter').textContent=(index+1)+' / '+slides.length;document.getElementById('notes').textContent=notes[index];location.hash='slide-'+(index+1)};window.showSlide=show;function toggle(){const n=document.getElementById('notes');n.style.display=n.style.display==='block'?'none':'block'};document.getElementById('prev').onclick=()=>show(index-1);document.getElementById('next').onclick=()=>show(index+1);document.getElementById('toggle').onclick=toggle;document.getElementById('full').onclick=()=>document.documentElement.requestFullscreen();document.addEventListener('keydown',e=>{if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(index+1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(index-1)}if(e.key.toLowerCase()==='n')toggle();if(e.key.toLowerCase()==='f')document.documentElement.requestFullscreen();if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1)});addEventListener('resize',resize);resize();show(Number(location.hash.replace('#slide-','')||1)-1);
    </script></body></html>'''
    (OUT / "Tutorial_3_LMS.html").write_text(page,encoding='utf-8')


def save_guide():
    parts=["# Phân công và lời thoại — Tutorial 3\n", "16 slide chính + 2 slide phụ lục; khoảng 13 phút 40 giây, thêm 2–3 phút hỏi đáp. Tên TV 1–4 là chỗ giữ để thay tên thật.\n",
    "| Người | Slide | Thời gian | Trọng tâm | Chuẩn bị trước buổi nói |\n|---|---|---|---|---|\n| TV 1 | 1–4 | 3:15 | Mở đầu, yêu cầu, bối cảnh, phân tích lỗi | Đọc Part 1; dẫn nhóm và giữ giờ |\n| TV 2 | 5–8 | 3:35 | DI, patterns, kiến trúc, Component | Đọc task_service.py và services.py; hỗ trợ kỹ thuật |\n| TV 3 | 9–12 | 3:20 | Use Case, Class, Sequence, consistency | Đọc UML.md; giải thích multiplicity và hai nhánh thanh toán |\n| TV 4 | 13–16 | 3:30 | Refactor, demo, tests, kết luận | Đọc clean_code.py; tập thao tác demo; mở sẵn web |\n",
    "## Chuẩn bị và mở bài\n\n- Mở `Tutorial_3_LMS.pptx` bằng PowerPoint; bật Presenter View để xem lời thoại trong Notes.\n- Nếu không có PowerPoint, mở `Tutorial_3_LMS.html`: phím ←/→ đổi slide, F toàn màn hình, N hiện lời thoại. Khi chiếu lớp, tắt lời thoại.\n- PDF dùng làm bản dự phòng, không chứa Notes.\n- Mở http://127.0.0.1:5000 trước buổi nói. Demo Flask đang chạy nền tại thời điểm bàn giao; nếu khởi động lại máy, chạy `mini_lms/.venv/Scripts/python.exe mini_lms/app.py` từ thư mục dự án.\n- Không đọc nguyên văn tất cả chữ trên slide. Dùng lời thoại dưới đây để tập, điều chỉnh theo cách nói của từng người.\n",
    "## Kịch bản live demo (TV 4, tối đa 90 giây)\n\n1. Ghi nhận số dòng đăng ký hiện tại; tên sinh viên `Demo Nhom 4`, khóa Software Engineering.\n2. Chọn Thất bại → bấm đăng ký một lần → chỉ ra thông báo sinh viên và số dòng không tăng.\n3. Chọn Thành công → bấm một lần → chỉ ra dòng mới, progress 0%, thông báo cho sinh viên và Giảng viên An.\n4. Quay lại slide 15. Không refresh trang POST vì demo chưa chống đăng ký lặp.\n5. Nếu máy lỗi, dùng `assets/demo_failure.png`, `assets/demo_success.png`, `assets/demo_progress.png`; nói rõ đây là ảnh chụp kiểm thử dự phòng.\n\nLưu ý khi trả lời: thanh toán/email đều giả lập; video/quiz/admin thuộc thiết kế mục tiêu, chưa được triển khai trong demo.\n",
    "## Lời thoại theo slide\n"]
    for i,s in enumerate(SLIDES,1):
        parts.append(f"### Slide {i:02d} — {s['title']}\n\n**TV {s['speaker']} · {s['seconds']} giây**\n\n{s['notes']}\n")
    parts.append("## Trách nhiệm hỏi đáp\n\n- TV 1: các vi phạm SRP/DIP, tên biến và trùng phương thức.\n- TV 2: vì sao chọn monolith/microservices/event-driven; vì sao mock là Strategy.\n- TV 3: domain relationships, hai nhánh payment, auth và ranh giới hệ thống.\n- TV 4: giữ nguyên hành vi refactor, phạm vi test và giới hạn demo.\n\n## Nguồn\n\nTutorial 3, PDF trang 235–241/353; https://book.agentic-swe.dev/tutorial_3.html. Mã nguồn và tài liệu trong `mini_lms/`. Sơ đồ trên slide là bản rút gọn để trình bày; `UML.md` chứa đặc tả đầy đủ. Peer review với nhóm khác chưa được thực hiện thay cho người học.\n")
    (OUT / "PHAN_CONG_VA_LOI_THOAI.md").write_text(personalize('\n'.join(parts)),encoding='utf-8')


if __name__ == "__main__":
    assert json.loads((OUT / "validation.json").read_text())['tests_passed'] == 15
    save_pptx(); save_html(); save_guide()
    (OUT / "slides_manifest.json").write_text(json.dumps([{k:v for k,v in s.items() if k!='elements'} for s in SLIDES],ensure_ascii=False,indent=2),encoding='utf-8')
    print(f"Created {len(SLIDES)} slides, PPTX + HTML + speaking guide.")
