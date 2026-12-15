# Chương 05 — Ghi chú biên tập

Bản FINAL nội dung theo tám mục đã duyệt, sử dụng `book_style_spec_v1.4.md`. Giữ mạch dẫn dắt máy in 3D → vòng đời → blocking/non-blocking → state machine → superloop → Marlin. Thay phần chuyển sang Chương 06 bằng đoạn tác giả đã duyệt, không dẫn trước tình huống ngắn mạch GPIO.

- Đối chiếu Chương 03 để trích lại đúng chương trình Hello ESP32 với biến `count`, thay vì bản Hello rút gọn trong v0.1. Không sửa bất kỳ chương nào trước đó.
- Rà soát nhỏ: nêu tên `main_task`, cơ chế yield định kỳ trên cấu hình một core, điều kiện delay ít nhất một tick; sửa "ba đoạn mã" thành bốn và làm rõ thao tác gửi lệnh hủy đủ sớm. Giữ nguyên hai ví dụ đếm ngược và phạm vi API.
- Hình được đánh số theo quy ước các chương cũ (05.1, 05.2...), tách Hình 05.4 thành hai phần a/b để làm rõ busy waiting và `delay()`. 6 SVG dựng mới, đã render PNG để kiểm tra hình, đường nối, nhãn và khả năng đọc; chưa dàn trang/duyệt bản in A6 thực tế.
- Đã xem hai ảnh Wikimedia Commons, đối chiếu tác giả và license, thử tải trực tiếp bằng hai phương thức nhưng không thành công. Không đưa ảnh giả hoặc URL render từ xa vào Markdown. Hai vị trí chèn được đánh dấu như Chương 00; `fetch_photos.py` tự tải, kiểm tra file và chèn credit khi có mạng. Hình 05.1 và 05.7 được giữ số cho hai ảnh này. Chưa có JPEG trong gói hiện tại.
- Đã đối chiếu mã nguồn Arduino-ESP32 3.3.12, ESP-IDF 5.5.5 và tài liệu Marlin. Biên dịch thử ba chương trình hoàn chỉnh bằng g++ trên máy host với `Arduino.h` giả lập; hai kịch bản có/không có lệnh hủy của cả phiên bản blocking và non-blocking đều đúng kết quả dự kiến. Đây chỉ là kiểm tra cú pháp và luồng logic, không phải build firmware PlatformIO, kiểm tra định thời, UART/USB thực hay chạy trên board. Không đưa disclaimer nội bộ vào nội dung chính.
- Không cập nhật Environment Lock, outline, các chương khác hay `.git`. Gói chỉ chứa thư mục Chương 05.
