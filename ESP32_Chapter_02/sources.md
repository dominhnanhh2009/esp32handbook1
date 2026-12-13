# Chapter 02 — Sources

Mốc tham chiếu: 13/12/2026. Các mã [n] trong chương trỏ tới danh mục này. Các nguồn framework và manifest được cố định theo tag của môi trường Volume I.

1. PlatformIO, Development Platforms và Project Configuration. https://docs.platformio.org/en/latest/platforms/index.html ; https://docs.platformio.org/en/latest/projectconf.html
2. Espressif, Migration Guide from 2.x to 3.0 — các thay đổi LEDC. https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/2.x_to_3.0.html
3. Espressif, Arduino-ESP32 3.3.12, nền ESP-IDF 5.5.5. https://github.com/espressif/arduino-esp32/releases/tag/3.3.12
4. Espressif, Arduino-ESP32 4.0.0; Migration Guide 3.x to 4.0. https://github.com/espressif/arduino-esp32/releases/tag/4.0.0 ; https://docs.espressif.com/projects/arduino-esp32/en/latest/migration_guides/3.x_to_4.0.html
5. PlatformIO Espressif32 8.0.0, release và package manifest. https://github.com/platformio/platform-espressif32/releases/tag/v8.0.0 ; https://raw.githubusercontent.com/platformio/platform-espressif32/v8.0.0/platform.json
6. Pyworld, ví dụ nguồn bán board ESP32 tại Việt Nam. https://pyworld.vn/san-pham/esp32/ (chỉ dùng để tham chiếu sự hiện diện của biến thể thương mại, không làm chuẩn thông số SoC).
7. Espressif, ESP32 Series Datasheet. https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf
8. Arduino-ESP32 3.3.12, variant `esp32`. https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32/pins_arduino.h
9. Arduino-ESP32 3.3.12, HardwareSerial.h — UART mặc định và ánh xạ Serial/Serial0/HWCDCSerial/USBSerial. https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HardwareSerial.h
10. PlatformIO Espressif32 8.0.0, board `esp32dev`. https://raw.githubusercontent.com/platformio/platform-espressif32/v8.0.0/boards/esp32dev.json
11. profharris, tài liệu YD-ESP32-S3 N16R8/N8R2; board, USB, jumper. https://github.com/profharris/YD-ESP32-S3_ESP32-S3-WROOM-1_Dev
12. Espressif, ESP32-S3 Series Datasheet và Hardware Design Guidelines. https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf ; https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html
13. Arduino-ESP32 3.3.12, variant `esp32s3`. https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32s3/pins_arduino.h
14. ESP-IDF 5.5.5, ESP32-S3 SoC capabilities. https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h
15. PlatformIO Espressif32 8.0.0, board `esp32-s3-devkitc-1`. https://raw.githubusercontent.com/platformio/platform-espressif32/v8.0.0/boards/esp32-s3-devkitc-1.json
16. sivar2311, ESP32 PlatformIO Flash and PSRAM configurations. https://github.com/sivar2311/ESP32-PlatformIO-Flash-and-PSRAM-configurations
17. Arduino-ESP32 3.3.12, bảng phân vùng tích hợp. https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/tools/partitions/default_16MB.csv ; https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/tools/partitions/default.csv
18. DeepBlue Embedded, ESP32-S3 Super Mini Pinout, Datasheet, Schematic. https://deepbluembedded.com/esp32-s3-super-mini-pinout-datasheet-schematic/
19. Chiptron, ESP32-S3 SuperMini Pinout. https://chiptron.eu/pinouts/esp32-s3-super-mini-pinout/
20. Espressif, ESP32-C3 Series Datasheet; ChipXatech, ESP32-C3 SuperMini. https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf ; https://github.com/chipxatech/esp32-c3-suppermini/blob/main/README.md
21. Arduino-ESP32 3.3.12, variant `esp32c3`. https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32c3/pins_arduino.h
22. Espressif, ESP-IDF 5.5, ADC Oneshot Mode Driver for ESP32-C3. https://docs.espressif.com/projects/esp-idf/en/v5.5/esp32c3/api-reference/peripherals/adc_oneshot.html
23. PlatformIO Espressif32 8.0.0, board `esp32-c3-devkitm-1`. https://raw.githubusercontent.com/platformio/platform-espressif32/v8.0.0/boards/esp32-c3-devkitm-1.json

## Hình ảnh

Ảnh chụp: tác giả; các ảnh xuất từ `authors_boards/` trong ZIP do tác giả cung cấp, cùng ảnh mặt sau gửi ngày 13/12/2026. Ảnh được xoay, cắt và ghép để thuận tiện đọc; không thay đổi các chi tiết PCB.

| File trong images/ | Ảnh gốc |
|---|---|
| 02-01-boards.jpg | 20261212_221444.jpg |
| 02-07-classic.jpg | 20261213_120438.jpg; 20261213_120453.jpg |
| 02-10-s3-devkit.jpg | 20261213_120545.jpg; 20261213_120602.jpg; 20261213_120633.jpg |
| 02-11-usb-photo.jpg | 20261213_120545.jpg |
| 02-14-s3-mini.jpg | 20261213_120734.jpg |
| 02-16-s3-mini-back.jpg | 20261213_150640.webp |
| 02-17-c3-mini.jpg | 20261213_120753.jpg |
| 02-20-comparison.jpg | 20261212_221359.jpg |

Các SVG là sơ đồ nguyên bản được dựng cho chương, sử dụng ảnh board, bảng pinout, datasheet và tài liệu nguồn nêu trên. Không có hình ảnh liên kết từ Internet trong Markdown chính.
