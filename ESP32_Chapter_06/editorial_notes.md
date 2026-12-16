# Chương 06 — Ghi chú biên tập

Bản FINAL nội dung được tác giả duyệt ngày 16/12/2026 theo [Book Style Specification v1.5](../book_style_spec_v1.5.md). Chương có mười mục. Giữ nguyên các mục 06.1–06.4 và bốn chương trình hoàn chỉnh của bản đầu. Phần tra cứu nhanh tập trung vào `pinMode()`, `digitalWrite()` và `digitalRead()`. Mục 06.5 chỉ dẫn sang ngắt ở Chương 11.

Mục 06.6 phân biệt xung đột điện với tính đúng đắn của dữ liệu. Dành phần tổ chức bus cho các chương giao tiếp. Mục 06.7 đặt cảnh báo trước sơ đồ, phân biệt vai trò đầu vào và đầu ra, thêm bốn sơ đồ cấp nguồn và trình tự tránh cấp điện ngược. A1 và A2 là hai phương án thực hành chính. Khả năng cấp điện từ 5V của A sang B phụ thuộc thiết kế cụ thể, chưa xác nhận cho từng board của tác giả.

Mục 06.8 dùng chuỗi bit 1 0 0 1 để dẫn sang bit-banging và câu chuyện mini UART trên Raspberry Pi 3. Mục 06.9 trở lại nút BOOT. Mục 06.10 kết chương bằng câu hỏi về đo nhiệt độ, nối sang ADC.

Đã thay ba board của bản mẫu bằng bốn board trong Board Atlas. Bỏ nhận định GPIO46 trên S3 chỉ hỗ trợ input sau khi đối chiếu mục 02.5 và mã nguồn ESP-IDF 5.5.5. Ví dụ chuyển board dùng chân riêng cho từng phía của kết nối.

Đã kiểm tra Markdown, liên kết cục bộ, số hình, 20 SVG và sáu ảnh chụp. Chưa duyệt bản in. Nguồn ảnh và tài liệu kỹ thuật nằm trong [sources.md](sources.md).

Đã đối chiếu bốn chương trình với bản đầu và chạy lại kiểm tra C++ trên máy tính với Arduino giả lập. Các kịch bản gồm nhấp nháy LED, dội nút, giữ nút, khởi động khi nút đang nhấn, bộ đếm thời gian quay vòng, giao dịch bình thường, ngắt từng dây, giữ REQ và hủy tác vụ khi quá hạn. Lượt build PlatformIO ở bản đầu dừng khi đang tải toolchain. Chưa xác nhận build firmware hoặc chạy trên board thật.
