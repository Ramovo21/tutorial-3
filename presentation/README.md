# Bộ thuyết trình Tutorial 3

- **Tutorial_3_LMS.pptx**: 18 slide PowerPoint chỉnh sửa được; lời thoại có trong Notes.
- **Tutorial_3_LMS.pdf**: bản PDF 18 trang để gửi nhóm / dự phòng.
- **Tutorial_3_LMS.html**: trình chiếu offline bằng trình duyệt, không cần cài PowerPoint. Dùng ←/→, F toàn màn hình, N bật/tắt lời thoại.
- **PHAN_CONG_VA_LOI_THOAI.md**: phân công bốn người, thời gian, lời dẫn từng slide, câu chuyển người nói và kịch bản demo.
- **assets/**: ảnh demo chụp với database riêng, dùng khi demo trực tiếp gặp lỗi.
- **slide_overview.png**: ảnh tổng quan 18 slide.
- **test_results.txt**: kết quả chạy 15 test.

## Phân công

| Thành viên | Slide | Nội dung | Thời lượng |
|---|---|---|---|
| Bảo | 1–4 | Mở đầu, yêu cầu, bối cảnh, phân tích code lỗi | 3:15 |
| Bạn | 5–8 | DI, patterns, kiến trúc A/B/C, Component | 3:35 |
| Khánh | 9–12 | Use Case, Class, Sequence, tính nhất quán | 3:20 |
| Thạnh | 13–16 | Clean Code, demo, kiểm thử, kết luận | 3:30 |

Tổng **13:40**, thêm 2–3 phút hỏi đáp. Slide 17–18 là phụ lục. Thứ tự trình bày: **Bảo → Bạn → Khánh → Thạnh**; “Bạn” là người yêu cầu bộ slide.

## Demo

Truy cập http://127.0.0.1:5000. Nếu server chưa chạy, từ thư mục dự án:

```powershell
.\mini_lms\.venv\Scripts\python.exe .\mini_lms\app.py
```

Demo do trợ lý khởi chạy nền có PID ghi trong `mini_lms/runtime/server.pid`. Không chạy thêm server thứ hai nếu cổng 5000 đã hoạt động. Để dừng server nền, xác nhận PID thuộc tiến trình Python đang chạy `app.py` rồi dừng tiến trình đó trong Task Manager.

Thiết kế mục tiêu dùng FastAPI/PostgreSQL/OAuth, Stripe/S3/SendGrid. Demo Flask/SQLite chỉ minh họa đăng ký với thanh toán và thông báo giả lập. Sơ đồ trên slide được rút gọn; bản đầy đủ ở `mini_lms/UML.md`.

## Tái tạo slide

Mã tạo nằm trong `build_slides.py`, `prepare_assets.py`, `render_and_check.py`. Dependencies: `python-pptx`, `pillow`, `playwright`, cùng Flask của demo. Script chụp/xuất PDF dùng Microsoft Edge tại đường dẫn Windows đã cấu hình trong script. Thứ tự: prepare_assets → build_slides → render_and_check. Không cần các thư viện này để mở PPTX/PDF/HTML đã tạo.

Kiểm tra bàn giao: 18 slide PPTX có Notes, 18 trang PDF; HTML điều hướng và bật Notes hoạt động; không có text overflow trong bản HTML. Đã xem ảnh render của toàn bộ slide. Máy không có PowerPoint nên chưa kiểm tra trực tiếp bằng ứng dụng PowerPoint; hãy mở trước buổi trình bày, hoặc dùng PDF/HTML nếu font hiển thị khác.
