# Chapter 01 — Image download manifest

Hai tệp PNG gốc của Espressif đã được nhúng vào `chapter_01.md`. Hình 01.1 là ảnh board, Hình 01.24 là bản vẽ PCB.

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

## Tài nguyên đi kèm

Giữ `images/01-01-photo-board.svg` làm hình dự phòng. Giấy phép và nguồn của hai hình PNG được ghi tại `sources.md`.
