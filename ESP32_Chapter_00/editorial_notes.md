# Chương 00 — Ghi chú biên tập v1.0

- Nội dung v0.1 đã được tác giả phản hồi tích cực; bản này đóng gói sau phản hồi ngày 12/12/2026.
- Bỏ mục 00.7 cũ về PlatformIO/Arduino-ESP32 và hệ thống lớp phần mềm. Mục tổng kết trở thành 00.7. Giữ khái niệm board variant, không đi vào cấu hình toolchain. Đổi ví dụ UART dùng API thành mô tả định tuyến để không phải giới thiệu framework trước thời điểm thích hợp.
- **Quyết định phạm vi:** Chương 00 và 01 tập trung vào phần cứng; đến đầu Chương 02 (nơi lần đầu có cấu hình board và `platformio.ini`), giới thiệu PlatformIO, nền tảng ESP32, Arduino-ESP32 và khóa phiên bản platform/framework/toolchain phù hợp. Chương 03 hướng dẫn tạo project, build và upload dựa trên cấu hình đã khóa. Chưa chọn số phiên bản ở Chương 00. Đây là cách triển khai phản hồi của tác giả, không sửa tệp đề cương gốc.
- Vẽ lại các mô hình ASCII thành 13 SVG; hình được đánh số theo thứ tự mới. Hình board là hình khái niệm không theo tỉ lệ, không dùng để tra pin. Loại bỏ các comment trao đổi với tác giả khỏi văn bản chính.
- Kiểm tra lại tên chip, revision, cấu hình N16R8 và FH4R2, số core, USB, DAC/BLE. Điều chỉnh cách mô tả compiler và FreeRTOS để không khẳng định tuyệt đối. Tài liệu kỹ thuật được dẫn trong `sources.md`.
- Giới hạn: không tải được ảnh raster từ mạng; chưa chốt ảnh board thật, chưa kiểm tra kích thước chữ khi bình trang sách khổ in thực tế. Đã render 13 SVG để kiểm tra sơ đồ; không có chương trình hoàn chỉnh cần biên dịch trong chương. Không coi bản này là bản in cuối cùng cho đến khi hoàn tất ảnh và dàn trang.
