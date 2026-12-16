# Chương 06 — Nguồn đối chiếu

## GPIO và phần cứng

- [Arduino-ESP32 3.3.12, esp32-hal-gpio.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-gpio.h) và [esp32-hal-gpio.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-gpio.c) cho các hằng chế độ, cấu hình điện trở kéo, đọc và ghi GPIO, đăng ký và gỡ ngắt. Xem thêm [tài liệu GPIO của Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/gpio.html).
- [ESP-IDF 5.5.5, ESP32 Classic](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/peripherals/gpio.html) cho nhóm GPIO34–39, IO MUX và GPIO Matrix.
- [ESP-IDF 5.5.5, tập chân hợp lệ của ESP32-S3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h) và [bảng GPIO của S3](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/gpio.html). Hai mặt nạ `SOC_GPIO_VALID_GPIO_MASK` và `SOC_GPIO_VALID_OUTPUT_GPIO_MASK` trùng nhau trên S3. GPIO22–25 không thuộc tập chân hợp lệ.
- [ESP32-C3, USB Serial/JTAG](https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32c3/api-guides/usb-serial-jtag-console.html) cho GPIO18 và GPIO19.
- Simon Monk, [Arduino Lesson 2. LEDs](https://learn.adafruit.com/adafruit-arduino-lesson-2-leds/leds), Adafruit. Phân biệt hai chân LED và vai trò của điện trở nối tiếp.
- [Board Atlas, mục 02.4–02.7](../ESP32_Chapter_02/chapter_02.md) cho các chân thực tế trên header và cấu hình Serial. [Chương 01](../ESP32_Chapter_01/chapter_01.md) cho GND, điện áp logic và BOOT. [Chương 05](../ESP32_Chapter_05/chapter_05.md) cho cách tính thời gian và state machine.

## Tầng xuất và cấp nguồn

- Texas Instruments, [A Basic Guide to I²C, Hình 2-4](https://www.ti.com/lit/an/sbaa565/sbaa565.pdf#page=6). Đối chiếu đường đi của dòng điện khi hai đầu ra push-pull phát hai mức đối nghịch và khi dùng open-drain.
- Espressif, [ESP32-DevKitC V4, Power Supply Options](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html#power-supply-options) và [ESP32-S3-DevKitC-1 v1.1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html). Các giới hạn cấp nguồn áp dụng cho từng thiết kế. Không suy ra khả năng cấp điện ra ở chân 5V của board 30P hoặc SuperMini từ tên chân hay từ board chính thức.
- [Espressif, thiết kế nguồn ESP32](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html#power-supply) và [USB-IF, Peripheral Power Consumption](https://compliance.usb.org/index.asp?Format=Standard&UpdateFile=Policies). Phân biệt khả năng cấp dòng của cổng USB, tải trên board và yêu cầu nguồn của chip.
- Texas Instruments, [SSZTBV4](https://www.ti.com/document-viewer/lit/html/SSZTBV4) và [TLV752, mục 8.1.5 Reverse Current](https://www.ti.com/lit/ds/symlink/tlv752.pdf#page=18). Ví dụ về cấp nguồn ngoài ý muốn qua chân tín hiệu và dòng ngược trên IC ổn áp. TLV752 chỉ minh họa cơ chế, không phải nhận dạng IC trên các board trong sách.

## Bit-banging và UART

- Microchip, [AN2658, mục 3.2 Bit Banging](https://onlinedocs.microchip.com/oxy/GUID-CF2C0DBC-087A-4CE7-B9C1-5E08A928CFD9-en-US-6/GUID-52ED8983-65D6-4CC9-8A08-F6384F009DDB.html) và [Start Detection and Data Sampling](https://onlinedocs.microchip.com/oxy/GUID-EDB1839B-8CB3-4792-92DA-B3964E0885C3-en-US-5/GUID-B7E95CAB-3E52-4AFF-83E3-B9072066347E.html). Các mốc 100 µs và 80 µs của Hình 06.18 do chương này chọn để minh họa cách lấy mẫu một chuỗi bit.
- Espressif, [Serial Connection](https://docs.espressif.com/projects/esptool/en/latest/esp32/esptool/serial-connection.html). Chiều TX và RX, GND và mức logic UART.
- Raspberry Pi, [Mini UART and core frequency](https://www.raspberrypi.com/documentation/computers/configuration.html#mini-uart-and-core-frequency). Đối chiếu vai trò của PL011, mini UART, Bluetooth và GPIO14/15 trên Raspberry Pi 3, cùng quan hệ giữa clock lõi VPU và baud rate.

## Hình ảnh

Ba ảnh Wikimedia Commons đầu tiên dùng tệp gốc. Hình 06.19 dùng [bản rộng 1280 px do Wikimedia cung cấp](https://upload.wikimedia.org/wikipedia/commons/thumb/7/74/Raspberry_Pi_3_B+.jpg/1280px-Raspberry_Pi_3_B+.jpg). Thông tin tác giả và giấy phép cũng xuất hiện ngay dưới ảnh trong bản thảo.

| Hình | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|
| 06.1 | [RepRap Opto Endstop v2.1](https://commons.wikimedia.org/wiki/File:RepRap_Opto_Endstop_v2.1.jpg) | ッ Zach Hoeken ッ, [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 06.4a | [Tactile switches on a printed circuit board-9708](https://commons.wikimedia.org/wiki/File:Tactile_switches_on_a_printed_circuit_board-9708.jpg) | © Raimond Spekking / [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (via Wikimedia Commons) |
| 06.11a | [Switch bounce](https://commons.wikimedia.org/wiki/File:Switch_bounce.JPG) | Tomoldbury, tác giả đưa vào phạm vi công cộng |
| 06.19 | [Raspberry Pi 3 B+](https://commons.wikimedia.org/wiki/File:Raspberry_Pi_3_B%2B.jpg) | Apefred, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

Hình 06.6 và 06.20 dùng lại ảnh của tác giả từ [Hình 02.20](../ESP32_Chapter_02/images/02-20-comparison.jpg) và [Hình 02.7](../ESP32_Chapter_02/images/02-07-classic.jpg).

Sáu hình 06.2, 06.7, 06.9, 06.10, 06.11b và 06.17 dựa trên [bộ SVG của Golden Chapter](../ESP32_Handbook_Style_v1.2_Golden_Chapter/assets/gpio-digital/), có điều chỉnh hiển thị. Mười bốn sơ đồ còn lại được dựng cho Chương 06. DTM-01 là mô hình giả định của chương mẫu.
