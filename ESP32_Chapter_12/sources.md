# Chương 12 — Nguồn đối chiếu

## Arduino-ESP32 `3.3.12` Capacitive Touch API (NG Driver)

- [Arduino-ESP32 3.3.12, esp32-hal-touch.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-touch.h) và [esp32-hal-touch-ng.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-touch-ng.h):
  - Rẽ nhánh điều kiện phiên bản ESP-IDF: trên toolchain đã khóa (`ESP-IDF 5.5.5 >= 5.5.0`), toàn bộ dòng chip có `SOC_TOUCH_SENSOR_SUPPORTED` (cả ESP32 Classic v1 và ESP32-S3 v2) đều biên dịch qua **`esp32-hal-touch-ng.h`** (không còn dùng driver legacy `esp32-hal-touch.h`).
  - Thống nhất `typedef uint32_t touch_value_t;` cho mọi SoC hỗ trợ.
  - Khai báo bộ API công khai (có sẵn qua `#include <Arduino.h>`): `touchRead()`, `touchSetDefaultThreshold()`, `touchAttachInterrupt()`, `touchAttachInterruptArg()`, `touchDetachInterrupt()`, `touchInterruptGetLastStatus()`, `touchSetTiming()`, `touchSetConfig()` (chữ ký riêng theo `SOC_TOUCH_SENSOR_VERSION`), `touchInterruptSetThresholdDirection()` (riêng Classic `VERSION == 1`), và `touchSleepWakeUpEnable()` (dẫn sang Chương 36).
- [Arduino-ESP32 3.3.12, esp32-hal-touch-ng.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-touch-ng.c):
  - Thông số mặc định: Classic `_duration_ms = 5.0f`, `_volt_low = 0.5 V`, `_volt_high = 1.7 V`, `_intr_trig_mode = TOUCH_INTR_TRIG_ON_BELOW_THRESH`; ESP32-S3 `_chg_times = 500`, `_volt_low = 0.5 V`, `_volt_high = 2.2 V`; `s_thresh2bm_ratio = 0.015f` (`1,5%`).
  - Quản lý chân qua `periman`: `__touchRead()` và `__touchConfigInterrupt()` gọi `perimanClearPinBus()` rồi gán `ESP32_BUS_TYPE_TOUCH` kèm hàm dọn dẹp `touchDetachBus()` (tự gỡ kênh Touch nếu người dùng gọi lại `pinMode()` trên cùng chân).
  - Vòng đời khởi tạo lười (`__touchInit()` → `__touchChannelInit(pad)` → `touchBenchmarkThreshold(pad)`): cài bộ lọc mặc định `TOUCH_SENSOR_DEFAULT_FILTER_CONFIG()`, chạy 3 lượt `touch_sensor_trigger_oneshot_scanning(..., 2000)` để lấy mức nền `benchmark`, tính sẵn ngưỡng mặc định (`benchmark * (1 - ratio)` trên Classic; `benchmark * ratio` trên S3), rồi gọi `touch_sensor_start_continuous_scanning()`.
  - Các lần gọi `touchRead()` sau đó đọc thẳng dữ liệu đã lọc mượt `TOUCH_CHAN_DATA_TYPE_SMOOTH` qua `touch_channel_read_data()`.
  - Ngữ nghĩa tham số `threshold` trong `__touchConfigInterrupt()`: khi `threshold == 0` giữ nguyên ngưỡng tự động tính theo `s_thresh2bm_ratio`; khi `threshold != 0` gán trực tiếp vào `abs_active_thresh` (tuyệt đối) trên Classic v1 và `active_thresh` (độ tăng tương đối trên benchmark) trên S3 v2.
  - Callback `__touchOnActiveISR()` và `__touchOnInactiveISR()` đặt `ARDUINO_ISR_ATTR`, cập nhật `lastStatusIsPressed` (`true`/`false`), rồi gọi callback người dùng dựa trên cờ riêng `callWithArgs`. Riêng hàm công khai `touchInterruptGetLastStatus()` không gắn `IRAM_ATTR` (do đó ví dụ trong sách gọi nó ở `loop()` sau khi ISR dựng cờ).
  - Ràng buộc thứ tự khởi tạo: `touchSetTiming()` và `touchSetConfig()` kiểm tra `if (initialized) return;` (bỏ qua nếu gọi sau lần dùng Touch đầu tiên).
- [Arduino-ESP32 3.3.12, variants/esp32/pins_arduino.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32/pins_arduino.h) và [variants/esp32s3/pins_arduino.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/variants/esp32s3/pins_arduino.h):
  - Đối chiếu ánh xạ hằng số `T0–T9` trên ESP32 Classic (`T0=4, T1=0, T2=2, T3=15, T4=13, T5=12, T6=14, T7=27, T8=33, T9=32`) và `T1–T14` trên ESP32-S3 (`T1=1` đến `T14=14`).

## Hành vi driver tầng dưới trên ESP-IDF `5.5.5`

- [ESP-IDF 5.5.5, hw_ver1/include/driver/touch_version_types.h](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_touch_sens/hw_ver1/include/driver/touch_version_types.h) và [hw_ver1/touch_version_specific.c](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_touch_sens/hw_ver1/touch_version_specific.c):
  - `TOUCH_SENSOR_DEFAULT_FILTER_CONFIG()` trên Classic chạy `esp_timer` (`ESP_TIMER_TASK`) mỗi `interval_ms = 10 ms`, áp dụng bộ lọc IIR phần mềm `s_touch_default_sw_iir_filter` (`prev - (prev >> 2) + (curr >> 2)`).
  - Xác nhận cơ chế phát hiện chuyển cạnh trạng thái `is_active` trong `touch_priv_execute_sw_filter()`: chỉ gọi `on_active` khi `!is_active && is_active_now` và gọi `on_inactive` khi `is_active && !is_active_now` (không spam liên tục khi giữ ngón tay).
- [ESP-IDF 5.5.5, hw_ver2/include/driver/touch_version_types.h](https://raw.githubusercontent.com/espressif/esp-idf/v5.5.5/components/esp_driver_touch_sens/hw_ver2/include/driver/touch_version_types.h):
  - Đối chiếu mô hình đếm nhịp clock cho số lần nạp cố định (`charge_times`), cùng cấu hình lọc mặc định `TOUCH_SENSOR_DEFAULT_FILTER_CONFIG()` trên ESP32-S3: bộ lọc tự bám trôi benchmark phần cứng (`TOUCH_BM_IIR_FILTER_4`, `jitter_step = 4`, `denoise_lvl = 1`), lọc mượt `TOUCH_SMOOTH_IIR_FILTER_2`, `active_hysteresis = 2` và `debounce_cnt = 2` — đối chiếu trực tiếp rủi ro drift của ngắt trên Classic v1 (ngưỡng tuyệt đối tĩnh, không có tự bám benchmark) với S3 v2.
- Liên hệ nội bộ sách: [Chương 01](../ESP32_Chapter_01/chapter_01.md) (strapping pin lúc boot), [Chương 02](../ESP32_Chapter_02/chapter_02.md) (pinout vật lý, `platformio.ini` và bảng chân Touch của 4 board), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (GPIO digital, nút cơ và `LED_PIN`), [Chương 07](../ESP32_Chapter_07/chapter_07.md) (drift của joystick ở `07.7`; `GroupMv`, `readGroup()`, `Mean4`, `pastMark()` ở `07.8`), [Chương 09](../ESP32_Chapter_09/chapter_09.md) (`periman` và xử lý SoC không có ngoại vi), [Chương 10](../ESP32_Chapter_10/chapter_10.md) (lập lịch `millis()` không chặn), [Chương 11](../ESP32_Chapter_11/chapter_11.md) (5 quy tắc ISR, `IRAM_ATTR`, `portMUX_TYPE`, chiến lược `*Arg`).

## Câu chuyện kỹ thuật và bối cảnh lịch sử

- Léon Theremin (Lev Termen) và nhạc cụ điện tử **Theremin** (*etherphone*, 1920): phát triển từ nghiên cứu đo hằng số điện môi khí bằng mạch dao động cao tần tại Petrograd, tận dụng điện dung cơ thể người (vài picofarad) ghép vào ăng-ten kim loại để thay đổi cao độ và âm lượng không cần tiếp xúc; trưng bày và biểu diễn rộng rãi tại Mỹ cuối thập niên 1920.
- Apple **iPod Click Wheel** (ra mắt trên iPod mini tháng 1/2004 và iPod thế hệ 4 tháng 7/2004): chuyển từ bánh xe cơ học (iPod 1G, 2001) sang vòng cảm ứng điện dung phẳng phát triển cùng Synaptics, kết hợp mảng điện cực đồng định vị góc trượt ngón tay cái với 5 công tắc cơ bấm nhẹ bên dưới.

## Hình ảnh

Ba ảnh thực tế giấy phép mở dưới đây được lưu cục bộ trong `images/` và đã kiểm tra hiển thị trực tiếp bằng mắt trước khi đưa vào bản thảo, kèm đầy đủ tác giả và giấy phép ngay trong chú thích hình.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 12.1 | `images/12-01-ipod-clickwheels.jpg` | [Apple iPod 5G-nano 2G-mini 2G.jpg](https://commons.wikimedia.org/wiki/File:Apple_iPod_5G-nano_2G-mini_2G.jpg) | Victor Sween (Flickr), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| 12.10 | `images/12-10-leon-theremin-1928.jpg` | [Leon Theremin and his etherphone.jpg](https://commons.wikimedia.org/wiki/File:Leon_Theremin_and_his_etherphone.jpg) | The New York Times (tháng 1/1928, bản in halftone báo giấy), Public Domain |
| 12.11 | `images/12-11-etherwave-theremin.jpg` | [Etherwave Theremin Kit.jpg](https://commons.wikimedia.org/wiki/File:Etherwave_Theremin_Kit.jpg) | Hutschi, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |

Tám sơ đồ kỹ thuật còn lại (`12-02` đến `12-09`) được dựng mới bằng SVG cho Chương 12 theo cùng hệ màu, tỷ lệ và quy ước hình ảnh nhất quán với Chương 08–11.
