# Phân Tích API Hủy Đơn Hàng & Kiến Trúc Global Exception Handler

Tài liệu này trình bày giải pháp thiết kế API Contract (Unified Envelope) để đồng bộ hóa cấu trúc dữ liệu trả về cho Frontend, kết hợp cơ chế kiểm soát ngoại lệ tập trung (Global Exception Handling) trong FastAPI.

## Phần 1: Luồng Dữ Liệu (Data Flow)

Để giải quyết triệt để vấn đề cấu trúc phản hồi không đồng nhất (khi thì trả về data thành công, khi thì trả về lỗi mặc định của FastAPI), hệ thống áp dụng luồng xử lý dữ liệu qua **Global Handler** như sau:

1. **Client gửi Request**: Frontend gọi API `DELETE /orders/{order_id}`.
2. **FastAPI tiếp nhận và Routing**: Request được đưa vào logic xử lý nghiệp vụ.
3. **Phân nhánh xử lý (Business Logic)**:
   - **Trường hợp Thành công (Success)**: API tìm thấy đơn hàng, cập nhật trạng thái thành `CANCELLED` (Soft Delete). Dữ liệu sau đó được format qua một hàm chuẩn hóa để đóng gói thành cấu trúc 6 trường trước khi trả về.
   - **Trường hợp Lỗi (Error/Exception)**: Quá trình xử lý bị gián đoạn do lỗi (VD: sai ID, sai trạng thái, hoặc lỗi hệ thống). Hệ thống lập tức văng ra một ngoại lệ (Exception) thay vì dùng `return`.
4. **Global Exception Handler can thiệp**: Thay vì để FastAPI trả về lỗi mặc định, các decorator `@app.exception_handler` sẽ "bắt" (catch) các ngoại lệ này ở tầng cao nhất.
5. **Đóng gói chuẩn hóa (Unified Envelope)**:
   Bất kể là lỗi gì, Global Handler sẽ bóc tách thông tin và nhét vào đúng khuôn mẫu 6 trường JSON bắt buộc:
   - `statusCode`: Mã HTTP (200, 400, 404, 500...).
   - `message`: Thông báo thân thiện cho user ("Hủy thành công", "Không tìm thấy đơn hàng"...).
   - `data`: Chứa payload nếu thành công, `null` nếu có lỗi.
   - `error`: Chi tiết lỗi dành cho developer (sẽ ẩn đi nếu là lỗi server 500 để bảo mật).
   - `timestamp`: Thời gian xảy ra giao dịch/lỗi để dễ dàng tra cứu log.
   - `path`: URL endpoint bị lỗi, giúp Frontend định vị nguồn gốc.
6. **Response**: Trả về cho UI một file JSON luôn có cấu trúc dự đoán được, giúp UI dễ dàng viết logic `if/else` để hiển thị.
