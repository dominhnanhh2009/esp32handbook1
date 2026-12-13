# Chapter 01 — Image download manifest

Áp dụng cho `chapter_01.md` v0.2. Tải ảnh gốc vào thư mục `images/` cùng chương. Hai URL chính và hai URL dự phòng đã được mở và đối chiếu hình ảnh trong trình duyệt ngày 13/12/2026. Chưa kiểm tra tải file trực tiếp vào filesystem trong lần lập manifest này.

| ID | Vị trí | File đích | URL chính | URL dự phòng |
|---|---|---|---|---|
| CH01-IMG-01 | 01.1, Hình 01.1 — Development board thật | `images/01-01-devkitc-v4-photo.png` | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/_images/esp32-devkitc-v4-functional-overview.png | https://raw.githubusercontent.com/espressif/esp-dev-kits/master/docs/_static/esp32-devkitc/esp32-devkitc-v4-functional-overview.png |
| CH01-IMG-24 | 01.12, Hình 01.24 — Vị trí C15 trên PCB | `images/01-24-c15-location.png` | https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/_images/esp32-devkitc-v4-c15-location.png | https://raw.githubusercontent.com/espressif/esp-dev-kits/master/docs/_static/esp32-devkitc/esp32-devkitc-v4-c15-location.png |

## Nguồn và nhận diện

Cả hai hình do Espressif cung cấp trong tài liệu ESP32-DevKitC V4, nguồn [9] của chương:

- Trang nguồn: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html
- Mã nguồn tài liệu, chứa tên tài nguyên ảnh: https://raw.githubusercontent.com/espressif/esp-dev-kits/master/docs/en/esp32-devkitc/user_guide.rst
- CH01-IMG-01: ảnh board thật có chú thích bằng tiếng Anh, ESP32-WROOM-32E, các nút BOOT/EN, cổng Micro USB, USB-to-UART và LED báo nguồn.
- CH01-IMG-24: hình PCB layout, không phải ảnh chụp; C15 được tô vàng cạnh nút Boot. Không dùng ảnh board chung chung để thay thế.

## Chỉ dẫn cho Codex

1. Tải từng URL chính; nếu lỗi, dùng URL dự phòng. Kiểm tra file tải về là PNG hợp lệ bằng signature hoặc thư viện ảnh, không phải trang HTML lỗi. Giữ nguyên ảnh gốc.
2. Hình 01.1: thay `![photo board](images/01-01-photo-board.svg)` bằng `![ESP32-DevKitC V4](images/01-01-devkitc-v4-photo.png)`. Chỉ khi tải thành công, đổi chú thích thành:

   *Hình 01.1 — ESP32-DevKitC V4 với module ESP32-WROOM-32E và các linh kiện hỗ trợ cấp nguồn, khởi động và nạp firmware. Ảnh: Espressif.* [9]

   Giữ file SVG cũ làm tài nguyên dự phòng; không xóa SVG.
3. Hình 01.24: thay đúng hai comment `<!-- PHOTO PENDING: ESP32-DevKitC V4, vị trí C15 (nguồn [9]). Xem ghi chú biên tập. -->` và `<!-- Hình 01.24 (ảnh dự kiến): Vị trí linh kiện C15 trên PCB ESP32-DevKitC V4, được Espressif đánh dấu bằng màu vàng. [9] -->` bằng:

   ```markdown
   ![Vị trí C15 trên PCB ESP32-DevKitC V4](images/01-24-c15-location.png)

   *Hình 01.24 — Vị trí linh kiện C15 trên PCB ESP32-DevKitC V4, được Espressif đánh dấu bằng màu vàng. Nguồn: Espressif.* [9]
   ```

4. Giữ nguyên số hình, toàn bộ văn xuôi, bảng, code và các SVG còn lại. Hình 01.28 (auto-reset) đã có SVG; không cần tải ảnh khác. Nếu cần, cập nhật trạng thái ảnh trong `sources.md` và `editorial_notes.md` sau khi đã tải thành công và kiểm tra tham chiếu. Nếu tải thất bại, giữ hình/comment hiện tại và báo URL bị lỗi.
5. Kiểm tra ảnh render offline và ghi nguồn. Kiểm tra điều kiện sử dụng/tái bản ảnh của Espressif trước khi xuất bản; URL công khai không tự động đồng nghĩa với quyền tái bản.
