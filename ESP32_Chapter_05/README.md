# ESP32 Handbook — Chapter 05

Chép nguyên thư mục `ESP32_Chapter_05/` vào thư mục gốc repository, ngang hàng với `ESP32_Chapter_04/`.

- `chapter_05.md`: nội dung chính, mở bằng VS Code Markdown Preview hoặc trình đọc Markdown hỗ trợ SVG.
- `images/`: 6 sơ đồ SVG mới, đường dẫn tương đối, xem offline.
- `sources.md`: tài liệu kỹ thuật, nguồn ảnh, giấy phép và vị trí chèn.
- `editorial_notes.md`: ghi chú biên tập, không đưa vào sách in.
- `fetch_photos.py`: tiện ích lấy hai ảnh gốc đã chọn và tự chèn vào Markdown.

Hai ảnh tư liệu chưa tải được trong môi trường đóng gói. Để bổ sung từ máy có Internet, mở terminal trong thư mục `ESP32_Chapter_05` và chạy:

```bash
python fetch_photos.py
```

Trên Windows cũng có thể dùng `py -3 fetch_photos.py`. Nếu tải tự động thất bại, mở URL ảnh gốc trong `sources.md`, lưu JPEG theo đúng tên vào `images/` rồi chạy lại script. Script kiểm tra SHA-1 của tệp gốc trước khi chèn ảnh và giữ nguyên nội dung nếu tải thất bại. Sau khi chèn, ảnh và sơ đồ đều hiển thị offline.

Không cần sửa các chương trước, `platformio.ini`, đề cương hay style spec.
