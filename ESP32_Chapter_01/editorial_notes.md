# Chương 01 — Ghi chú biên tập v0.2

Bản sửa theo phản hồi đã xác nhận ngày 13/12/2026. Tệp chính: `chapter_01.md`; giải nén cả gói để Markdown tham chiếu được thư mục `images/`.

## Phạm vi chỉnh sửa đã duyệt

| Mục | Thay đổi |
|---|---|
| 01.2 | Cắt phân tích LDO, hồi tiếp, công suất nhiệt và dropout. Giữ tên IC, chức năng ổn áp, cảnh báo cấp VIN; giữ các cách cấp nguồn. |
| 01.4 | Rút gọn level shifting; bỏ cầu chia áp chi tiết, công thức và ví dụ. Giữ back-powering. |
| 01.5 | Bỏ công thức và ví dụ sụt áp, giữ mô hình Rs và tải thay đổi. Rút gọn tụ decoupling, giữ đồ thị sụt áp ngắn, bố trí tụ khác điện dung và phần brownout. |
| 01.6 | Gộp mạch nút reset, RC và voltage supervisor thành đoạn điều khiển EN. Giữ waveform; dùng 50 µs theo tài liệu hãng (không phải độ trễ cố định). Giữ đoạn reset không giống ngắt nguồn. |
| 01.7 | Rút gọn bảng strapping và điện trở kéo; bỏ phép chia áp và mục điện áp bộ nhớ riêng. Giữ ví dụ dùng nút, setup/hold time. |
| 01.10 | Giữ khối auto-reset và phân biệt native USB. Chuyển đoạn nối trực tiếp, hai transistor, bảng chân trị, tụ EN xuống phần Đọc thêm sau Tổng kết; nhấn mạnh schematic Classic DevKitC V4. |

Các mục 01.1, 01.3, 01.8, 01.9, 01.11–01.14 không chỉnh sửa nội dung văn xuôi. Các thay đổi kỹ thuật đóng gói gồm: chuẩn hóa tham chiếu nguồn dạng [n], vẽ lại hình, đổi số hình theo thứ tự đọc, cập nhật chú thích đầu chương để không giả nhận ảnh chụp, giữ vị trí ảnh C15 trong comment. Ghi chú biên tập xen kẽ của v0.1 không đưa vào văn bản sách.

## Đối chiếu nội dung

`review_diff.txt` là diff của bản văn v0.1 tái lập từ chat (không có file v0.1 nguyên bản) và bản v0.2, trước bước thay hình và đánh lại số hình. Các vị trí `@@...@@` là marker hình. Các đoạn ngoài phạm vi phản hồi đã được so sánh với bản v0.1 tái lập bằng chương trình; không có tuyên bố đối chiếu byte-for-byte với một file gốc chưa tồn tại. Nội dung phần Đọc thêm được di chuyển nguyên khối, chỉ thêm đoạn xác định phạm vi Classic và bridge USB-to-UART.

## Kiểm tra tài nguyên

- 44 SVG thực tế đã được tạo và render kiểm tra; đường dẫn đều tương đối, không có hình nhúng URL ngoài. Gồm 29 hình có số đã dựng và 15 sơ đồ bổ trợ không đánh số. Hình 01.24 là vị trí dành cho ảnh C15, chưa dựng/nhúng; chú thích được giữ trong comment. Số hình được giữ chỗ để thuận tiện bổ sung sau này.
- Đối chiếu nguồn Espressif về 50 µs, 3 ms, boot mode, DTR/RTS và schematic DevKitC V4. Phần mở rộng là ví dụ Classic, không khẳng định mạch transistor chỉ tồn tại trên Classic.
- Chưa lấy được file ảnh raster từ Internet (lỗi truy cập mạng của môi trường đóng gói). Hình đầu chương dùng SVG minh họa khái niệm; ảnh C15 còn thiếu. Nguồn và vị trí ảnh được ghi tại `sources.md`. Không coi đây là bản hoàn chỉnh tài nguyên ảnh xuất bản.
- Chưa thử nghiệm trực tiếp trên các board vật lý, chưa dàn trang hoặc kiểm tra cỡ chữ ở khổ in A6/A4. Không có API lập trình hoặc chương trình cần biên dịch trong chương. PlatformIO vẫn chưa được giới thiệu theo quyết định ở Chương 00.

## Quyết định rút ra cho các chương sau (chưa sửa book style spec)

Đi sâu ở mức giúp người đọc hiểu cách sử dụng ESP32 và nhận biết nguyên nhân lỗi. Không dạy thiết kế mạch analog hoặc chèn công thức vật lí chỉ vì gặp linh kiện; ưu tiên sơ đồ, waveform và tác động quan sát được. Giải thích kỹ hơn có thể chuyển vào phần Đọc thêm nếu thật sự hữu ích. Không biến nguyên tắc này thành lệnh cấm công thức ở các chương sau: ADC, PWM, timing và những bài toán thực hành có thể cần công thức trực tiếp phục vụ API.
