# Chương 11 — Nguồn đối chiếu

## Arduino-ESP32 `3.3.12` GPIO Interrupt & Hardware Timer Interrupt API

- [Arduino-ESP32 3.3.12, Arduino.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/Arduino.h):
  - Khai báo hằng chế độ ngắt `RISING` (`0x01`), `FALLING` (`0x02`), `CHANGE` (`0x03`), `ONLOW` (`0x04`), `ONHIGH` (`0x05`), `ONLOW_WE` (`0x0C`), `ONHIGH_WE` (`0x0D`), `NOT_AN_INTERRUPT` (`-1`).
  - Định nghĩa `EXTERNAL_NUM_INTERRUPTS = NUM_DIGITAL_PINS = SOC_GPIO_PIN_COUNT` và `digitalPinToInterrupt(p)` trả về chính `p` nếu hợp lệ, `-1` nếu sai.
  - Định nghĩa `noInterrupts()` → `portDISABLE_INTERRUPTS()` và `interrupts()` → `portENABLE_INTERRUPTS()` kèm chú thích cảnh báo FreeRTOS Watchdog Timeout.
- [Arduino-ESP32 3.3.12, esp32-hal.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal.h) và [Kconfig.projbuild](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/Kconfig.projbuild):
  - Mặc định `CONFIG_ARDUINO_ISR_IRAM = n` (nên `ARDUINO_ISR_ATTR` rỗng và `ARDUINO_ISR_FLAG = 0` ở cấu hình mặc định).
  - Nạp sẵn `freertos/FreeRTOS.h` (cung cấp `portMUX_TYPE`, `portMUX_INITIALIZER_UNLOCKED`, `portENTER_CRITICAL`, `portEXIT_CRITICAL`, `portENTER_CRITICAL_ISR`, `portEXIT_CRITICAL_ISR`), `esp32-hal-gpio.h` và `esp32-hal-timer.h` thông qua `#include <Arduino.h>`.
- [Arduino-ESP32 3.3.12, esp32-hal-gpio.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-gpio.h) và [esp32-hal-gpio.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-gpio.c):
  - Khai báo `attachInterrupt()`, `attachInterruptArg()`, `detachInterrupt()`, `enableInterrupt()`, `disableInterrupt()`.
  - `__attachInterruptFunctionalArg()` khởi tạo `gpio_install_isr_service()`, đặt `gpio_set_intr_type()`, bật `gpio_wakeup_enable()` nếu bit `0x8` được đặt (`ONLOW_WE`/`ONHIGH_WE`), đăng ký `gpio_isr_handler_add()` và tự gọi `gpio_hal_input_enable()` (nhưng không bật điện trở pull-up/pull-down).
  - `__onPinInterrupt()` kiểm tra `if (isr->arg)` trước khi gọi `((voidFuncPtrArg)isr->fn)(isr->arg)`; truyền `arg == NULL` sẽ gọi theo chữ ký không tham số `isr->fn()`.
  - `enableInterrupt(pin)` gọi `gpio_intr_enable()`, `disableInterrupt(pin)` gọi `gpio_intr_disable()`.
  - `__pinMode()` giữ lại `int_type` đã cấu hình trước đó, nhưng cấu hình `pinMode()` trước `attachInterrupt()` vẫn là thứ tự chuẩn để tránh ngắt giả khi chân còn Hi-Z.
- [Arduino-ESP32 3.3.12, esp32-hal-timer.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-timer.h) và [esp32-hal-timer.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-timer.c):
  - Khai báo `timerAttachInterrupt()`, `timerAttachInterruptArg()`, `timerDetachInterrupt()`, `timerAlarm()`.
  - `timerFnWrapper()` được gắn cứng `IRAM_ATTR` và kiểm tra `if (isr->arg)` tương tự GPIO.
  - `timerAlarm(timer, alarm_value, autoreload, reload_count)` truyền thẳng `alarm_value` → `alarm_count`, `reload_count` → `reload_count`, `autoreload` → `flags.auto_reload_on_alarm` vào `gptimer_set_alarm_action()`.
  - `timerAttachInterruptFunctionalArg()` tự tạm dừng, tắt, gọi `gptimer_register_event_callbacks()`, bật lại và chạy tiếp nếu `timer_started == true`.
  - `timerDetachInterrupt()` gọi `gptimer_set_alarm_action(handle, NULL)` và xóa `fn`/`arg` nhưng không dừng counter và không gọi `gptimer_del_timer()`.
- [Arduino-ESP32 3.3.12, esp32-hal-misc.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-misc.c):
  - `micros()` và `millis()` gọi `esp_timer_get_time()`; `delay()` gọi `vTaskDelay()` (cấm trong ISR).
- [Arduino-ESP32 3.3.12, esp32-hal-dac.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-dac.c):
  - `__dacWrite()` không gắn thuộc tính IRAM và gọi `perimanGetPinBus()` / `dac_oneshot_new_channel()` → không an toàn để gọi trực tiếp trong ISR.
- [Arduino-ESP32 3.3.12, FunctionalInterrupt.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/FunctionalInterrupt.h) và [FunctionalInterrupt.cpp](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/FunctionalInterrupt.cpp):
  - Overload `std::function` cấp phát động `new InterruptArgStructure{intRoutine}` trên heap → chỉ ghi chú ngắn lý do không chọn làm mặc định.
- [Arduino-ESP32 3.3.12, docs/en/api/timer.rst](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/docs/en/api/timer.rst):
  - Đã đối chiếu phát hiện điểm mô tả không khớp giữa `timer.rst` (ghi nhầm `reload_count` là *"number of autoreloads"*) với mã nguồn thực thi thực tế trong `esp32-hal-timer.c` và `ESP-IDF 5.5.5` `gptimer.c`.

## Hành vi driver tầng dưới trên ESP-IDF `5.5.5`

- [ESP-IDF 5.5.5, gpio.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_gpio/src/gpio.c):
  - `gpio_intr_service()` và `gpio_isr_loop()` đặt trong `IRAM_ATTR`; ngắt cạnh xóa cờ trạng thái trước khi vào ISR (`isr_clr_on_entry_mask`), ngắt mức xóa cờ lúc thoát nhưng sẽ bắn lại ngay nếu mức chưa đổi.
  - `gpio_install_isr_service()` gắn dịch vụ ngắt vào lõi đang gọi (`esp_intr_get_cpu()`).
  - `gpio_intr_disable()` chỉ gọi `gpio_hal_intr_disable()` (gọi được trong ISR), trong khi `gpio_intr_enable()` khóa `gpio_spinlock` (nên chỉ gọi ngoài ISR).
  - `gpio_wakeup_enable()` chỉ chấp nhận chế độ theo mức (`GPIO_INTR_LOW_LEVEL`, `GPIO_INTR_HIGH_LEVEL`).
- [ESP-IDF 5.5.5, gptimer.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_gptimer/src/gptimer.c):
  - `gptimer_set_alarm_action()` kiểm tra `!config->flags.auto_reload_on_alarm || config->alarm_count != config->reload_count`, trả `ESP_ERR_INVALID_ARG` nếu vi phạm; ghi trực tiếp `reload_count` qua `timer_ll_set_reload_value()`.
  - `gptimer_start()` bật đồng bộ cả `alarm_en` và bộ đếm (`timer_ll_enable_alarm` + `timer_ll_enable_counter`) khi timer đang ở trạng thái `GPTIMER_FSM_ENABLE` — bảo chứng cho chuỗi khởi tạo 5 bước (`Begin → Stop → Write(0) → Attach → Alarm → Start`).
  - `gptimer_default_isr()` xóa cờ ngắt, tự bật lại alarm nếu `auto_reload_on_alarm == true` (với one-shot `autoreload = false`, phần cứng tự tắt alarm sau 1 lần bắn).
- Liên hệ nội bộ sách: [Chương 02](../ESP32_Chapter_02/chapter_02.md) (pinout, `platformio.ini` và cụm chân an toàn 4 board), [Chương 04](../ESP32_Chapter_04/chapter_04.md) (Flash Cache vs IRAM), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (mạch LED + nút nhấn `INPUT_PULLUP`, chân input-only `34–39`), [Chương 07.1](../ESP32_Chapter_07_1/chapter_07_1.md) (ADC Continuous/DMA), [Chương 09](../ESP32_Chapter_09/chapter_09.md) (giới hạn jitter khi phát sóng), [Chương 10](../ESP32_Chapter_10/chapter_10.md) (`OneShotTimer`, 10 hàm `hw_timer_t` và ghi chú bàn giao Chương 11).

## Câu chuyện kỹ thuật và bối cảnh lịch sử

- Lịch sử ngắt I/O phần cứng trên UNIVAC 1103A (*UNIVAC Scientific*, 1956): yêu cầu thu nhận dữ liệu hầm gió thời gian thực của NACA Lewis Flight Propulsion Laboratory (tiền thân NASA) dẫn tới cơ chế ngắt phần cứng đầu tiên cắt ngang CPU thay cho polling thuần túy; và tư liệu kỹ thuật *A Third Survey of Domestic Electronic Digital Computing Systems* (Martin H. Weik, U.S. Army Ballistic Research Laboratory Report No. 1115, 1961).
- NASA Apollo 11 Mission Report & MIT Instrumentation Laboratory / Don Eyles, *"Tales from the Lunar Module Guidance Computer"* (2004): phân tích kỹ thuật sự cố báo động `1202` và `1201` (*Executive Overflow*) ngày 20/07/1969 trên Apollo Guidance Computer (AGC) do công tắc *rendezvous radar* ở chế độ `SLEW` gây ~12 800 yêu cầu *cycle-stealing* mỗi giây (~15% năng lực CPU) và cơ chế *bailout restart* ưu tiên phần mềm do nhóm Margaret Hamilton thiết kế.

## Hình ảnh

Ba ảnh thực tế dưới đây được lưu cục bộ trong `images/` và đã kiểm tra hiển thị trực tiếp trước khi đưa vào bản thảo, kèm đầy đủ tác giả và giấy phép ngay trong chú thích hình.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 11.1 | `images/11-01-microswitch.jpg` | [Microswitch.jpg](https://commons.wikimedia.org/wiki/File:Microswitch.jpg) | Benjamin D. Esham (bdesham), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 11.11 | `images/11-11-univac-1103.jpg` | [UNIVAC-1103-BRL61-0905.jpg](https://commons.wikimedia.org/wiki/File:UNIVAC-1103-BRL61-0905.jpg) | U.S. Army Ballistic Research Laboratory (1961), Public Domain |
| 11.14 | `images/11-14-apollo-agc-dsky.jpg` | [Agc view.jpg](https://commons.wikimedia.org/wiki/File:Agc_view.jpg) | NASA (ảnh tư liệu lịch sử), Public Domain |

Mười một sơ đồ kỹ thuật còn lại (`11-02` đến `11-10`, `11-12` và `11-13`) được dựng mới bằng SVG cho Chương 11 theo cùng hệ màu, tỷ lệ và quy ước hình ảnh nhất quán với Chương 08–10.
