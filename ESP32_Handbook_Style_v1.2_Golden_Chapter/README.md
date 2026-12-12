# ESP32 Handbook — gói đặc tả và chương mẫu

- `book_style_spec_v1.2.md`: bản đặc tả v1.1 được cập nhật theo phản hồi của tác giả về phạm vi Arduino-ESP32, cấu hình board tập trung và chương mẫu GPIO Digital.
- `golden_chapter_gpio_digital.md`: nội dung chương đã được tác giả đọc thử, giữ nguyên lời văn và code, ngoại trừ việc thay phần lặp `platformio.ini` bằng tham chiếu tới phần đầu sách. Chuẩn hóa Markdown và chuyển sáu sơ đồ SVG đã có thành ảnh cục bộ.
- `assets/gpio-digital/`: sáu sơ đồ SVG từ bản thử (hình 2, 7, 9, 10, 11, 17). Chúng được lưu với kích thước rõ ràng, font sans-serif hệ thống và nền trắng để xem độc lập, không cần Internet.

Giữ nguyên đường dẫn tương đối giữa các file Markdown và thư mục `assets`. Giải nén cả gói, mở file `.md` bằng Markdown Preview trong VS Code hoặc trình xem hỗ trợ SVG. Nếu chỉ sao chép riêng file `.md`, các ảnh tham chiếu sẽ không đi kèm.

## Trạng thái kiểm định

Chương mẫu được lựa chọn để tham chiếu **giọng văn và chiều sâu nội dung**, chưa phải bản sẵn sàng xuất bản. Hình 1, 3, 4, 5, 6, 8, 12, 13, 14, 15, 16 và 18 trong bản thử chỉ có chú thích, chưa có file hình. Các vị trí này được giữ bằng HTML comment và chú thích, không tạo ảnh mới thay thế. Code chưa được biên dịch/nạp trên ESP32, thông số chân chưa được rà soát lại theo datasheet, và bố cục in chưa được kiểm định. Đặc tả v1.2 không áp đặt cấu trúc chương GPIO cho mọi chương.
