# Chương 08 — Nguồn đối chiếu

## Arduino-ESP32 LEDC và `analogWrite()`

- [Arduino-ESP32 3.3.12, esp32-hal-ledc.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-ledc.h) và [esp32-hal-ledc.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-ledc.c) cho chữ ký hàm và hành vi thực thi thực tế của `ledcAttach()`, `ledcAttachChannel()`, `ledcWrite()`, `ledcRead()`, `ledcReadFreq()`, `ledcChangeFrequency()`, `ledcDetach()`, `ledcWriteTone()`, `analogWrite()`, `analogWriteFrequency()` và `analogWriteResolution()`.
  - Cơ chế tìm timer khớp `(freq, resolution)` trong cùng nhóm tốc độ (`find_matching_timer`) trước khi cấp timer trống (`find_free_timer`), và việc `ledcChangeFrequency()` cập nhật trực tiếp `bus->timer_num` ảnh hưởng mọi kênh dùng chung timer.
  - Quy tắc xử lý `duty >= (1 << resolution) - 1` (với `resolution >= 2`) thành `2^resolution` trong `ledcWrite()` để đạt 100% thực sự, khiến `ledcRead()` trả về `2^resolution`.
  - Ràng buộc `if (!ledcRead(pin)) return 0;` trong `ledcReadFreq()`, khiến hàm trả về `0` khi `duty == 0`.
  - Chọn clock mặc định: `LEDC_USE_XTAL_CLK` (`40 MHz`) khi có `SOC_LEDC_SUPPORT_XTAL_CLOCK` (ESP32-S3, ESP32-C3) và `LEDC_AUTO_CLK` trên ESP32 Classic.
  - Hành vi `ledcWriteTone()` ép timer sang `10 bit` tại tần số mới và ghi `0x1FF`, yêu cầu chân đã `ledcAttach()` trước.
- [Tài liệu LEDC của Arduino-ESP32](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/ledc.html) cho hướng dẫn chuyển từ API v2 (`ledcSetup`/`ledcAttachPin`) sang API v3 xoay quanh số chân GPIO.

## Khả năng phần cứng LEDC và GPIO trên ESP-IDF 5.5.5

- [ESP-IDF 5.5.5, soc_caps.h của ESP32 Classic](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32/include/soc/soc_caps.h): `SOC_LEDC_SUPPORT_HS_MODE = 1`, `SOC_LEDC_TIMER_NUM = 4` (mỗi nhóm → tổng 8), `SOC_LEDC_CHANNEL_NUM = 8` (mỗi nhóm → tổng 16), `SOC_LEDC_TIMER_BIT_WIDTH = 20`, `SOC_LEDC_SUPPORT_APB_CLOCK = 1`.
- [ESP-IDF 5.5.5, soc_caps.h của ESP32-S3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h): không có HS mode, `SOC_LEDC_TIMER_NUM = 4`, `SOC_LEDC_CHANNEL_NUM = 8`, `SOC_LEDC_TIMER_BIT_WIDTH = 14`, `SOC_LEDC_SUPPORT_XTAL_CLOCK = 1`.
- [ESP-IDF 5.5.5, soc_caps.h của ESP32-C3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h): không có HS mode, `SOC_LEDC_TIMER_NUM = 4`, `SOC_LEDC_CHANNEL_NUM = 6`, `SOC_LEDC_TIMER_BIT_WIDTH = 14`, `SOC_LEDC_SUPPORT_XTAL_CLOCK = 1`.
- [ESP-IDF 5.5.5, esp_driver_ledc/src/ledc.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_ledc/src/ledc.c): kiểm chứng `ledc_bind_channel_timer()` (chuyển liên kết channel sang timer khác mà không tháo chân khỏi GPIO Matrix) và `ledc_timer_config()` (gọi `ledc_timer_rst()` khi cấu hình lại timer).
- Tài liệu ngoại vi LEDC trên ESP-IDF 5.5.5 cho [ESP32](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/peripherals/ledc.html), [ESP32-S3](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-reference/peripherals/ledc.html) và [ESP32-C3](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32c3/api-reference/peripherals/ledc.html): quan hệ $f_{\text{PWM}} \times 2^N \le f_{\text{clk}}$, mô hình Timer → Channel và giới hạn phần cứng từng dòng chip.
- Liên hệ nội bộ sách: [Chương 01](../ESP32_Chapter_01/chapter_01.md) (nguồn, GND, brownout và strapping pin), [Board Atlas, mục 02.4–02.7](../ESP32_Chapter_02/chapter_02.md) (pinout và cấu hình PlatformIO bốn board), [Chương 05](../ESP32_Chapter_05/chapter_05.md) (định thời non-blocking bằng `millis()`), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (tầng xuất GPIO, open-drain và cụm chân an toàn dùng chung).

## Ứng dụng thực tế: LED gamma, RC servo và quạt PWM 4 dây

- Phillip Burgess, [LED Tricks: Gamma Correction](https://learn.adafruit.com/led-tricks-gamma-correction), Adafruit Learning System: cảm nhận độ sáng phi tuyến của thị giác người và vai trò của bù gamma cùng độ phân giải trên 8 bit ở vùng tối.
- Intel Corporation, *4-Wire Pulse Width Modulation (PWM) Controlled Fans Specification*, Revision 1.3 (September 2005): tần số mục tiêu `25 kHz` (dải chấp nhận `21–28 kHz`), tín hiệu điều khiển kiểu open-drain/open-collector, điện áp kéo lên hở mạch tối đa `5,25 V` (khuyến nghị `3,3 V` cho thiết kế mới) và trạng thái an toàn quay `100%` khi hở dây PWM.
- Tiêu chuẩn xung điều khiển RC servo phổ biến (`50 Hz` / chu kỳ `20 ms`, độ rộng xung chuẩn `1 000–2 000 µs` quanh tâm `1 500 µs`) và lý do tách nguồn `5 V` ngoài kèm `GND` chung.

## Hình ảnh

Ba ảnh raster dưới đây được lưu cục bộ trong thư mục `images/` kèm thông tin tác giả và giấy phép ngay trong chú thích hình của bản thảo.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 08.1 | `images/08-01-scope-square.jpg` | [Triangular wave and square wave on oscilloscope screen (cropped)](https://commons.wikimedia.org/wiki/File:Triangular_wave_and_square_wave_on_oscilloscope_screen_(cropped).jpg) | Xato, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 08.8 | `images/08-08-servo-photo.jpg` | [Servomotor 01](https://commons.wikimedia.org/wiki/File:Servomotor_01.jpg) | José Luis Gálvez (Digigalos), [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/) |
| 08.15 | `images/08-15-cpu-fan-4pin.jpg` | [S76-tech-docs thelio-mira-r1.0 cpu-fan-connectors](https://commons.wikimedia.org/wiki/File:S76-tech-docs_thelio-mira-r1.0_cpu-fan-connectors.jpg) | System76, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

Mười hai sơ đồ kỹ thuật còn lại (`08-02` đến `08-07`, `08-09` đến `08-14`) được dựng mới bằng SVG cho Chương 08 theo bảng màu và quy ước hình ảnh nhất quán với Chương 06.
