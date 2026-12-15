# Chương 05 — Nguồn tham khảo và tư liệu ảnh

Đối chiếu theo Development Environment Lock của Volume I: PlatformIO `espressif32@8.0.0`, Arduino-ESP32 3.3.12, ESP-IDF 5.5.5. Các sơ đồ SVG được dựng mới theo phong cách hình của các chương trước.

## Tài liệu kỹ thuật

[1] Espressif Systems, *Application Startup Flow*, ESP-IDF 5.5.5: https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-guides/startup.html . Luồng ROM, bootloader, application startup, scheduler và `main_task` gọi `app_main()`.

[2] Arduino-ESP32 3.3.12, `cores/esp32/main.cpp`: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/main.cpp . Đối chiếu `app_main()`, `initArduino()`, `xTaskCreateUniversal()`, `loopTask()`, `setup()`, `loop()`, `serialEventRun`, watchdog và `yieldIfNecessary` trên cấu hình FreeRTOS một core. Sơ đồ và code minh họa đã lược bỏ các bước phụ.

[3] Arduino-ESP32 3.3.12, `cores/esp32/esp32-hal-misc.c`: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-misc.c . `delay()` dùng `vTaskDelay(ms / portTICK_PERIOD_MS)`; `millis()` chuyển giá trị `esp_timer_get_time()` sang mili giây. Sơ đồ định thời là mô hình minh họa, không phải trace đo thực tế.

[4] Marlin Firmware, *Code Structure*, phần Program and Command Flow, Interrupt Service Routines: https://marlinfw.org/docs/development/code_structure.html . Vai trò của `setup()`, `loop()`, `idle()`, hàng đợi G-code và interrupt động cơ bước.

Nguồn nội bộ sách: Chương 02 (cấu hình board), Chương 03 mục 03.3 (chương trình Hello ESP32 có bộ đếm), đề cương Volume I (tham chiếu Chương 10, 13, 22).

## Ảnh tư liệu đã xác minh, chờ tải tệp gốc

Đã xem cả hai ảnh và xác nhận thông tin giấy phép tại Wikimedia Commons. Tải vào môi trường đóng gói không thành công (lỗi DNS/tải), vì vậy tệp ZIP hiện không chứa hai JPEG. `chapter_05.md` có hai marker HTML không hiển thị, không có liên kết ảnh hỏng. `fetch_photos.py` tải đúng file gốc, kiểm tra SHA-1, tự chèn ảnh cục bộ và credit. Không chỉnh sửa ảnh gốc. Nếu tải thủ công, lưu đúng tên file đích và chạy lại script.

### 05-P01 — Prusa i3, 2013

- Tên ảnh: *Prusa i3 - RepRap 3D printer printing.jpg*.
- Tác giả: John Abella. Ngày chụp: 14/07/2013. Ảnh một chiếc Prusa i3 đang in lọ; mô tả gốc nêu bộ điều khiển Ultimachine Rambo và OctoPrint. Không suy diễn rằng máy trong ảnh đang chạy firmware Marlin.
- Trang nguồn: https://commons.wikimedia.org/wiki/File:Prusa_i3_-_RepRap_3D_printer_printing.jpg
- JPEG gốc: https://upload.wikimedia.org/wikipedia/commons/6/6c/Prusa_i3_-_RepRap_3D_printer_printing.jpg
- Giấy phép CC BY 2.0: https://creativecommons.org/licenses/by/2.0/
- Kích thước 2.448 × 3.264 px; SHA-1 `030844c68b2c895cb348572fe3376f7bfbe81a20`.
- Tên lưu: `images/05-01-prusa-i3.jpg`. Chèn sau đoạn mở đầu thứ hai, marker `PHOTO: 05-P01`, Hình 05.1.

### 05-P02 — RAMPS 1.4 + Arduino Mega 2560

- Tên ảnh: *RampsyArduinoMega.JPG*.
- Tác giả: Adanzinho. Tệp được tải lên Wikimedia Commons ngày 14/02/2013. Ảnh đại diện tổ hợp board điều khiển; không phải ảnh xác nhận firmware đã nạp vào board.
- Trang nguồn: https://commons.wikimedia.org/wiki/File:RampsyArduinoMega.JPG
- JPEG gốc: https://upload.wikimedia.org/wikipedia/commons/7/78/RampsyArduinoMega.JPG
- Giấy phép lựa chọn CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/
- Kích thước 800 × 600 px; SHA-1 `77632da3a0f4d250b6e77b951cfca833847b2f57`.
- Tên lưu: `images/05-07-ramps-mega.jpg`. Chèn ngay đầu mục 05.7, marker `PHOTO: 05-P02`, Hình 05.7.

## Sơ đồ SVG

| Tệp | Nội dung |
|---|---|
| `05-02-arduino-lifecycle.svg` | Vòng đời firmware |
| `05-03-startup-loop-task.svg` | Startup → main_task → loopTask |
| `05-04a-busy-waiting.svg` | Vòng kiểm tra thời gian |
| `05-04b-delay-scheduling.svg` | Running, Blocked, Ready và CPU |
| `05-05-countdown-state-machine.svg` | Hai trạng thái đếm ngược |
| `05-06-superloop.svg` | Các service chạy tuần tự |
