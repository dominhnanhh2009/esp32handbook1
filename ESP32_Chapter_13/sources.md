# Chương 13 — Nguồn đối chiếu

## Arduino-ESP32 `3.3.12` HardwareSerial & UART HAL

- [Arduino-ESP32 3.3.12, HardwareSerial.h](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HardwareSerial.h) và [HardwareSerial.cpp](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HardwareSerial.cpp):
  - Khởi tạo mặc định trong constructor `HardwareSerial::HardwareSerial(uint8_t uart_nr)`: `_rxBufferSize(256)`, `_txBufferSize(0)`.
  - Khai báo đối tượng toàn cục theo `SOC_UART_NUM`: `Serial0` luôn có; `Serial1` khi `SOC_UART_NUM > 1` (cả 4 board); `Serial2` khi `SOC_UART_NUM > 2` (chỉ Classic và S3, **không có trên ESP32-C3**).
  - Chữ ký `void HardwareSerial::begin(unsigned long baud, uint32_t config, int8_t rxPin, int8_t txPin, bool invert, unsigned long timeout_ms, uint8_t rxfifo_full_thrhd)` (thứ tự tham số `rxPin` trước `txPin`).
  - Ràng buộc `setRxBufferSize(size_t new_size)` và `setTxBufferSize(size_t new_size)`: trả `0` và bỏ qua nếu `_uart != NULL` (gọi sau `begin()`); cỡ đệm tối thiểu phải lớn hơn `UART_HW_FIFO_LEN` (`128 + 1 = 129 byte`).
  - Hành vi đọc không chặn của `HardwareSerial::read()`: gọi `uartReadBytes(_uart, &c, 1, 0)` (timeout `0`), trả `int` (`0..255` hoặc `-1` khi rỗng). Ngược lại, `readBytes()` (và các hàm `Stream` như `readString()`/`readStringUntil()`) dùng `getTimeout()` (`1000 ms` mặc định).
  - Hành vi `flush()`: gọi `uartFlush(_uart)` → `uartFlushTxOnly(_uart, true)` (chỉ chờ TX phát xong, không xóa RX).
- [Arduino-ESP32 3.3.12, esp32-hal-uart.c](https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-uart.c):
  - `uartBegin()` gọi `uart_driver_install(uart_nr, rx_buffer_size, tx_buffer_size, 20, &(uart->uart_event_queue), 0)` và quản lý chân qua `periman` (`perimanClearPinBus()` rồi `perimanSetPinBus()` với `ESP32_BUS_TYPE_UART_RX` / `ESP32_BUS_TYPE_UART_TX`), tự gỡ ngoại vi cũ như DAC nếu trùng chân mặc định.
  - `uartAvailableForWrite()` trả số byte trống trong Hardware TX FIFO (`uart_ll_get_txfifo_len`) khi `_txBufferSize == 0`, hoặc số byte trống trong TX ring buffer khi đã mở `setTxBufferSize()`.
  - `uartFlushTxOnly(uart, true)` đợi `while (!uart_ll_is_tx_idle(...))` tới khi bit Stop cuối cùng rời chân `TX`.
- [ESP-IDF 5.5.5, UART Driver (`uart.c`)](https://github.com/espressif/esp-idf/tree/v5.5.5/components/esp_driver_uart):
  - Kiến trúc Hardware RX/TX FIFO (`UART_HW_FIFO_LEN = 128` trên ESP32, ESP32-S3, ESP32-C3) kết hợp FreeRTOS RX Ring Buffer. Khi `xRingbufferSendFromISR()` trả `pdFALSE` do RX Ring Buffer đầy, ISR tạm tắt ngắt RX và phát sự kiện `UART_BUFFER_FULL`; các byte mới đến vượt FIFO phần cứng bị loại bỏ âm thầm (*silent drop*) ở tầng phần cứng/driver mà `read()` không trả mã lỗi.
- Liên hệ nội bộ sách: [Chương 00](../ESP32_Chapter_00/chapter_00.md) (`00.4` định tuyến UART qua GPIO Matrix), [Chương 01](../ESP32_Chapter_01/chapter_01.md) (ROM bootloader log qua UART & strapping pin), [Chương 02](../ESP32_Chapter_02/chapter_02.md) (bảng chân UART mặc định `3.3.12`, `ARDUINO_USB_CDC_ON_BOOT`/`ARDUINO_USB_MODE`, hồ sơ `platformio.ini` 4 board), [Chương 03](../ESP32_Chapter_03/chapter_03.md) (`monitor_speed` và Serial Monitor), [Chương 05](../ESP32_Chapter_05/chapter_05.md) (`Serial` trong vòng lặp non-blocking), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (`06.7` cấp nguồn an toàn 2 board & DTM-01; `06.8` bit-banging 2 ESP32 và câu chuyện mini UART Raspberry Pi 3), [Chương 09](../ESP32_Chapter_09/chapter_09.md) (xung đột chân mặc định `UART1/UART2` với `DAC1/DAC2` trên Classic), [Chương 10](../ESP32_Chapter_10/chapter_10.md) (phép trừ `millis()` không dấu chống tràn 32-bit).

## Câu chuyện kỹ thuật và bối cảnh lịch sử

- **Teletype Model 33 ASR** (Teletype Corporation, ra mắt năm 1963): thiết bị đầu cuối ASCII 7-bit kinh điển dùng truyền bất đồng bộ 110 baud (`1 Start + 8 Data/Parity + 2 Stop = 11 bit/ký tự`, 10 ký tự/giây), bàn phím có hai phím cơ khí riêng `RETURN` (`\r`, `0x0D`) và `LINE FEED` (`\n`, `0x0A`) — nguồn gốc trực tiếp của chuẩn xuống dòng `\r\n` và dãy baud chia từ thạch anh `1,8432 MHz` (`115 200` baud).
- **Cổng Serial Console và chuẩn lớp vật lý RS-232 / RS-485:** vai trò cổng console nối tiếp trên router/switch/máy chủ (cáp DE-9 sang RJ-45) như kênh chẩn đoán tối giản độc lập hệ điều hành và mạng; mở rộng cự ly từ UART TTL `3,3 V` sang RS-232 (`MAX3232`) và cặp vi sai RS-485 (`MAX485`/`SP3485`).

## Hình ảnh

Bốn ảnh thực tế (gồm 1 ảnh chụp board thật của tác giả và 3 ảnh giấy phép mở từ Wikimedia Commons) dưới đây được lưu cục bộ trong `images/` và đã kiểm tra hiển thị trực tiếp bằng mắt trước khi đưa vào bản thảo, kèm đầy đủ tác giả và giấy phép ngay trong chú thích hình.

| Hình | Tệp cục bộ | Tác phẩm và nguồn | Tác giả và giấy phép |
|---|---|---|---|
| 13.1 | `images/13-01-serial-port-de9.jpg` | [Serial port.jpg](https://commons.wikimedia.org/wiki/File:Serial_port.jpg) | Duncan Lithgow, Public Domain |
| 13.4 | `images/13-04-usb-uart-bridge-chips.jpg` | Ảnh cận cảnh chip cầu nối `WCH CH340C` và `SiLabs CP2102` cắt từ ảnh board thật ở Chương 02 (`02-07-classic.jpg`) | Ảnh của tác giả |
| 13.12 | `images/13-12-teletype-asr33.jpg` | [Teletype 33 ASR.jpg](https://commons.wikimedia.org/wiki/File:Teletype_33_ASR.jpg) | TedColes, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 13.13 | `images/13-13-cisco-console-cable.jpg` | [CiscoConsoleCable.jpg](https://commons.wikimedia.org/wiki/File:CiscoConsoleCable.jpg) | Pries, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

Chín sơ đồ kỹ thuật còn lại (`13-02`, `13-03`, `13-05` đến `13-11`) được dựng mới bằng SVG cho Chương 13 theo cùng hệ màu, tỷ lệ và quy ước hình ảnh nhất quán với Chương 08–12.
