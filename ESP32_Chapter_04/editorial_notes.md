# Chương 04 — Ghi chú biên tập

Bản FINAL nội dung theo cấu trúc 8 mục đã duyệt, dùng `book_style_spec_v1.4.md`. Không sửa các chương trước, spec hay Development Environment Lock.

- Tái cấu trúc: dành riêng mục 04.3 cho SRAM; chuyển ô nhớ, IRAM/DRAM, phân bổ SRAM và bố trí chương trình sang mục này; mục 04.4 tập trung memory mapping, XIP và cache. Đánh số lại bốn hình theo thứ tự mới, giữ nguyên nội dung SVG và code ví dụ.
- Phân biệt DRAM (Data RAM) và DRAM (Dynamic RAM); sơ đồ ô nhớ mô hình chức năng, không phải schematic transistor chi tiết hoặc layout silicon.
- Cache memory dùng tài nguyên SRAM nội; phân biệt cache controller, vùng nhớ cache và RAM cấp phát được. Thêm bản đồ khối SRAM thật của ESP32-S3 và ví dụ phân bổ 96/320 KiB giả định (không phải mặc định core). Không xem SRAM như một partition table Flash.
- 10 SVG mới, một JPEG board thật từ tư liệu tác giả. Ảnh die ngoài có nguồn, credit, license, URL trực tiếp và điểm chèn; chưa tải được do lỗi truy cập. Không nhúng URL trực tiếp vào chương.
- Đã đối chiếu source Arduino-ESP32 3.3.12 và bảng partition đúng tag; chưa build bằng PlatformIO hay chạy trên board. Các kết quả Serial Monitor trong chương là kết quả mong đợi, không phải log đo thật. Không có disclaimer nội bộ trong phần nội dung sách.
- Các hình đã được chuyển thử sang PNG để kiểm tra khả năng render; bản in A6 thực tế chưa được dàn trang/duyệt.
