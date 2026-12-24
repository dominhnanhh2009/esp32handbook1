# Chương 10 — Nguồn đối chiếu

## Arduino-ESP32 `3.3.12` Timing & Hardware Timer API

- [Arduino-ESP32 3.3.12, esp32-hal.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal.h):
  - Khai báo `unsigned long micros()`, `unsigned long millis()`, `void delay(uint32_t)`, `void delayMicroseconds(uint32_t us)` và nạp sẵn `#include "esp32-hal-timer.h"` qua `#include <Arduino.h>`.
- [Arduino-ESP32 3.3.12, esp32-hal-misc.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-misc.c):
  - `micros()` trả về `(unsigned long)(esp_timer_get_time())` (cắt về 32-bit `unsigned long` → tràn sau `~71,58 phút`).
  - `millis()` trả về `(unsigned long)(esp_timer_get_time() / 1000ULL)` (tràn sau `~49,71 ngày`).
  - `delay(uint32_t ms)` gọi `vTaskDelay(ms / portTICK_PERIOD_MS)` (nhường CPU theo tick FreeRTOS `1 ms`).
  - `delayMicroseconds(uint32_t us)` thực hiện vòng lặp bận `while ((uint64_t)esp_timer_get_time() < e) { NOP(); }` (không nhường CPU, không tắt ngắt; trả về ngay nếu `us == 0`).
- [Arduino-ESP32 3.3.12, esp32-hal-timer.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-timer.h) và [esp32-hal-timer.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-timer.c):
  - Toàn bộ API nằm trong `#if SOC_GPTIMER_SUPPORTED` và bọc trên `driver/gptimer.h` của ESP-IDF `5.5.5`.
  - `timerBegin(uint32_t frequency)` duyệt `SOC_GPTIMER_CLKS`, tính `divider = counter_src_hz / frequency` với điều kiện `2 <= divider <= 65536`; nếu không tìm được nguồn phù hợp hoặc hết timer thì trả `NULL`. Khi tạo thành công, hàm tự gọi `gptimer_enable()` và `gptimer_start()` (timer tự chạy ngay).
  - `timerStop()` dừng đếm (`gptimer_stop`); `timerStart()` chạy tiếp (`gptimer_start`); `timerRestart()` chỉ gọi `gptimer_set_raw_count(handle, 0)` (không tự khởi động lại timer đang dừng); `timerWrite(timer, val)` gọi `gptimer_set_raw_count(handle, val)`.
  - `timerRead()` gọi `gptimer_get_raw_count()`; `timerReadMicros()` = `timer_val * 1000000 / frequency`; `timerReadMillis()` = `timer_val * 1000 / frequency`; `timerReadSeconds()` = `(double)timer_val / frequency`; `timerGetFrequency()` gọi `gptimer_get_resolution()`.
  - `timerEnd(timer)` dừng nếu đang chạy, gọi `gptimer_disable()`, `gptimer_del_timer()` và `free(timer)`.
  - Nhóm hàm gắn ngắt (`timerAttachInterrupt()`, `timerAttachInterruptArg()`, `timerDetachInterrupt()`, `timerAlarm()`) được chuyển sang đối chiếu đầy đủ ở Chương 11.

## Khả năng phần cứng GPTimer trên ESP-IDF `5.5.5`

- [ESP-IDF 5.5.5, soc_caps.h của ESP32 Classic](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32/include/soc/soc_caps.h) và [clk_tree_defs.h (ESP32)](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32/include/soc/clk_tree_defs.h): `SOC_TIMER_GROUPS = 2`, `SOC_TIMER_GROUP_TIMERS_PER_GROUP = 2`, `SOC_TIMER_GROUP_TOTAL_TIMERS = 4`, `SOC_TIMER_GROUP_COUNTER_BIT_WIDTH = 64`, `SOC_GPTIMER_CLKS = {SOC_MOD_CLK_APB}` (`80 MHz` → dải `timerBegin()` từ `~1 221 Hz` đến `40 MHz`).
- [ESP-IDF 5.5.5, soc_caps.h của ESP32-S3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h) và [clk_tree_defs.h (ESP32-S3)](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32s3/include/soc/clk_tree_defs.h): `SOC_TIMER_GROUPS = 2`, `SOC_TIMER_GROUP_TIMERS_PER_GROUP = 2`, `SOC_TIMER_GROUP_TOTAL_TIMERS = 4`, `SOC_TIMER_GROUP_COUNTER_BIT_WIDTH = 54`, `SOC_GPTIMER_CLKS = {SOC_MOD_CLK_APB, SOC_MOD_CLK_XTAL}` (`80 MHz` / `40 MHz` → dải `timerBegin()` từ `~611 Hz` đến `40 MHz`).
- [ESP-IDF 5.5.5, soc_caps.h của ESP32-C3](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h) và [clk_tree_defs.h (ESP32-C3)](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/soc/esp32c3/include/soc/clk_tree_defs.h): `SOC_TIMER_GROUPS = 2`, `SOC_TIMER_GROUP_TIMERS_PER_GROUP = 1`, `SOC_TIMER_GROUP_TOTAL_TIMERS = 2`, `SOC_TIMER_GROUP_COUNTER_BIT_WIDTH = 54`, `SOC_GPTIMER_CLKS = {SOC_MOD_CLK_APB, SOC_MOD_CLK_XTAL}` (`80 MHz` / `40 MHz`).
- Liên hệ nội bộ sách: [Board Atlas, Chương 02](../ESP32_Chapter_02/chapter_02.md) (cấu hình 4 môi trường `platformio.ini` và cụm chân an toàn), [Chương 05](../ESP32_Chapter_05/chapter_05.md) (nhập môn `delay()` và `millis()`), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (mạch LED + nút nhấn `INPUT_PULLUP`, debounce và cụm chân `23/18`, `4/5`, `3/10`), [Chương 09](../ESP32_Chapter_09/chapter_09.md) (bảng `SINE_LUT[32]` và giới hạn jitter khi lập lịch trong `loop()`).

## Câu chuyện kỹ thuật thực tế

- Cục Hàng không Liên bang Hoa Kỳ (FAA), *Airworthiness Directive 2015-09-07* (hiệu lực 01/05/2015, Docket No. FAA-2015-1280) và chỉ thị thay thế *AD 2018-20-15* (hiệu lực 20/11/2018): lỗi tràn bộ đếm số nguyên 32-bit có dấu (`int32_t`, bước `10 ms` → `~248,55 ngày`) trên bốn bộ điều khiển máy phát điện (GCU) của máy bay Boeing 787 Dreamliner, yêu cầu khởi động lại hệ thống điện ít nhất mỗi 120 ngày trước khi bản vá phần mềm được triển khai bắt buộc.
- Sự cố tràn bộ đếm `GetTickCount()` 32-bit mili-giây sau `49,7 ngày` ($2^{32}\text{ ms}$) trên Windows 95/98 (Microsoft Knowledge Base Q216641).

## Hình ảnh

Hai ảnh thực tế dưới đây được lưu cục bộ trong `images/` kèm đầy đủ tác giả và giấy phép ngay trong chú thích hình của bản thảo.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 10.1 | `images/10-01-stopwatch.jpg` | [Stopwatch, 1810201155, ako](https://commons.wikimedia.org/wiki/File:Stopwatch,_1810201155,_ako.jpg) | Ansgar Koreng, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 10.10 | `images/10-10-boeing-787.jpg` | [Boeing 787 Dreamliner](https://commons.wikimedia.org/wiki/File:Boeing_787_Dreamliner.jpg) | Adrian, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |

Tám sơ đồ kỹ thuật còn lại (`10-02` đến `10-09`) được dựng mới bằng SVG cho Chương 10 theo bảng màu, bố cục và quy ước hình ảnh nhất quán với Chương 08 và Chương 09.
