# Chương 7.1 — Ghi chú biên tập

Chương bổ sung của [Chương 07](../ESP32_Chapter_07/chapter_07.md), chuyên về ADC Continuous của Arduino-ESP32. Bản đầu theo đặc tả v1.6. Tài liệu đối chiếu hiện tại gồm [đặc tả v1.7](../book_style_spec_v1.7.md), [đề cương Volume I](../ESP32_Handbook_Volume_I_Outline.md) và [khóa môi trường](../development_environment_lock.md). Các chương tiếp theo giữ nguyên số thứ tự.

## Phạm vi

| Mục | Điểm cần giữ |
|---|---|
| 7.1.1 | Có thể mở thẳng chương này để đấu hai biến trở và chọn GPIO. Nhắc lại công tắc cho hai board S3 ngay trước lúc nối dây. Bảng tham số đi sát sơ đồ. Phân biệt 128 mẫu mỗi chân với 20 000 lượt/s tổng. |
| 7.1.2 | Mỗi frame gồm 128 cặp lấy mẫu lần lượt. So sánh hai lần chạy riêng với timeout 0 và 20 ms. Giới hạn của trung bình được minh họa độc lập ở Hình 07.42 của chương chính. |
| 7.1.3 | Chương trình hoàn chỉnh, gọi đọc trước khi hạn chế nhịp in. Dùng hai kênh ADC1 trên cả bốn cấu hình của Chương 02. |
| 7.1.4 | Phân biệt tạm dừng và giải phóng cấu hình khi cần khởi tạo lại. |
| 7.1.5 | Ba biến thể đều áp dụng trực tiếp cho chương trình gốc ở 7.1.3. |
| 7.1.6 | Tra cứu hàm, thời gian chờ, trạng thái trả về và cách kiểm tra khi kết quả bất thường. |

## Bản thảo và tài nguyên

[Bản thảo](chapter_07_1.md) dùng ba [SVG](images) và năm khối C++ gồm một trích đoạn khai báo, một chương trình độc lập và ba đoạn thay thế. Nguồn kỹ thuật và giả thiết thời gian ở [sources.md](sources.md).
