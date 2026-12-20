# Chương 09 — Nguồn đối chiếu

## Arduino-ESP32 `3.3.12` DAC API

- [Arduino-ESP32 3.3.12, esp32-hal-dac.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-dac.h) và [esp32-hal-dac.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-dac.c):
  - Toàn bộ API nằm trong `#if SOC_DAC_SUPPORTED`; gồm đúng hai hàm công khai `bool dacWrite(uint8_t pin, uint8_t value)` và `bool dacDisable(uint8_t pin)`.
  - Kiểm tra chân hợp lệ (`DAC_CHAN0_GPIO_NUM` / `DAC_CHAN1_GPIO_NUM`, tương ứng `GPIO25` và `GPIO26` trên ESP32 Classic).
  - Quản lý chân qua `periman` (`ESP32_BUS_TYPE_DAC_ONESHOT`): lần gọi `dacWrite()` đầu tiên tự gọi `perimanClearPinBus(pin)`, khởi tạo `dac_oneshot_new_channel()` và ghi mức điện áp qua `dac_oneshot_output_voltage()`.
  - `dacDisable(pin)` chỉ trả `true` khi chân đang gắn `ESP32_BUS_TYPE_DAC_ONESHOT`; trả `false` nếu chân sai hoặc hiện chưa bật DAC.
- [Arduino-ESP32 3.3.12, esp32-hal.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal.h): xác nhận `esp32-hal-dac.h` được nạp tự động qua `#include <Arduino.h>`.
- [Arduino-ESP32 3.3.12, variants/esp32/pins_arduino.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32/pins_arduino.h): hằng `DAC1 = 25`, `DAC2 = 26` cho ESP32 Classic.

## Khả năng phần cứng và driver DAC trên ESP-IDF `5.5.5`

- [ESP-IDF 5.5.5, soc_caps.h của ESP32 Classic](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32/include/soc/soc_caps.h): `SOC_DAC_SUPPORTED = 1`, `SOC_DAC_CHAN_NUM = 2`, `SOC_DAC_RESOLUTION = 8`.
- [ESP-IDF 5.5.5, soc_caps.h của ESP32-S3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h) và [ESP32-C3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h): xác nhận cả hai dòng chip đều không định nghĩa `SOC_DAC_SUPPORTED`.
- [ESP-IDF 5.5.5, esp_driver_dac/dac_oneshot.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_dac/dac_oneshot.c) và [esp_driver_dac/dac_common.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_dac/dac_common.c):
  - `dac_priv_enable_channel()` gọi `gpio_config_as_analog(gpio_num)` (tắt mạch số và pull-up/pull-down) và `dac_ll_power_on(chan_id)`.
  - `dac_priv_disable_channel()` gọi `dac_ll_power_down(chan_id)` tắt nguồn kênh DAC.
  - `dac_oneshot_output_voltage()` cập nhật trực tiếp thanh ghi `dac_ll_update_output_value()` (non-blocking, phần cứng giữ điện áp ổn định cho đến lệnh kế tiếp).
- [ESP-IDF 5.5.5, esp_driver_dac/include/driver/dac_cosine.h](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_dac/include/driver/dac_cosine.h) và [Tài liệu ngoại vi DAC trên ESP-IDF 5.5.5 (ESP32)](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/peripherals/dac.html): công thức $V_{\text{out}} = V_{\text{ref}} \times \text{digi\_val} / 255$ với $V_{\text{ref}}$ gắn `VDD3P3_RTC`, cấu trúc thang điện trở + tầng đệm nội và tồn tại của bộ phát cosin/DMA trong silicon.
- Liên hệ nội bộ sách: [Chương 00](../ESP32_Chapter_00/chapter_00.md) (bảng so sánh ngoại vi Classic/S3/C3), [Board Atlas, Chương 02](../ESP32_Chapter_02/chapter_02.md) (pinout `GPIO25`/`GPIO26`, `ADC2`, ánh xạ mặc định `UART2 TX = 25` và `UART1 RX = 26` trên `3.3.12`, cấu hình `[env:esp32_classic]`), [Chương 05](../ESP32_Chapter_05/chapter_05.md) (lập lịch non-blocking), [Chương 08](../ESP32_Chapter_08/chapter_08.md) (mạch lọc thông thấp RC `10 kΩ / 100 nF` ở Hình 08.13, LEDC `25 kHz / 10 bit` và cụm chân an toàn).

## Ứng dụng và câu chuyện thực tế

- Microchip Technology, *MCP4725 12-Bit Digital-to-Analog Converter with EEPROM Memory in SOT-23-6* datasheet và [Adafruit MCP4725 12-Bit DAC Tutorial](https://learn.adafruit.com/mcp4725-12-bit-dac-tutorial): ví dụ IC DAC ngoài 12-bit giao tiếp I²C có ngõ ra rail-to-rail dùng chung được cho cả bốn board.
- Covox Inc., *Covox Speech Thing* (U.S. Patent `4,812,847`, 1986–1987): bộ chuyển đổi âm thanh số sang tương tự 8-bit dùng thang điện trở R-2R gắn trực tiếp vào 8 chân dữ liệu của cổng máy in song song DB25 (LPT) trên máy tính PC.
- Philips Semiconductors, *TDA1541 Dual 16-bit DAC* (ra mắt 1985, ảnh chụp mẫu sản xuất tuần `8727` năm 1987 trên bo mạch đầu đĩa CD Philips CD472): cột mốc chip DAC 16-bit tách nguồn tham chiếu và nguồn dòng cho âm thanh CD.

## Hình ảnh

Năm ảnh thực tế dưới đây được lưu cục bộ trong `images/` kèm đầy đủ thông tin tác giả và giấy phép ngay trong chú thích hình của bản thảo.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 09.1 | `images/09-01-scope-sine.jpg` | [Sine wave 10 kHz displayed on analog oscilloscope](https://commons.wikimedia.org/wiki/File:Sine_wave_10_kHz_displayed_on_analog_oscilloscope.jpg) | Pittigrilli, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 09.10 | `images/09-10-mcp4725-module.jpg` | [MCP4725 12-Bit DAC Breakout (top angle)](https://learn.adafruit.com/mcp4725-12-bit-dac-tutorial) | Adafruit Learning System, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| 09.11 | `images/09-11-covox-lpt-r2r.jpg` | [8bit DAC for LPT port a.k.a. covox](https://commons.wikimedia.org/wiki/File:8bit_DAC_for_LPT_port_a.k.a._covox.JPG) | Xkucf03, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| 09.12 | `images/09-12-covox-speech-thing.jpg` | [Covox Speech Thing](https://commons.wikimedia.org/wiki/File:Covox_Speech_Thing.jpg) | Clint Basinger, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| 09.13 | `images/09-13-philips-tda1541-pcb.jpg` | [Philips CD472 - main board - Philips TDA1541](https://commons.wikimedia.org/wiki/File:Philips_CD472_-_main_board_-_Philips_TDA1541-9737.jpg) | Raimond Spekking, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

Tám sơ đồ kỹ thuật còn lại (`09-02` đến `09-09`) được dựng mới bằng SVG cho Chương 09 theo bảng màu và quy ước hình ảnh nhất quán với Chương 08.
