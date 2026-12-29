# Chương 15 — Nguồn đối chiếu kỹ thuật và hình ảnh

Tất cả đối chiếu API, giới hạn tần số và hành vi phần cứng bám sát [Development Environment Lock](../development_environment_lock.md): `espressif32@8.0.0`, `arduino-esp32 3.3.12`, `ESP-IDF 5.5.5`.

## Tài liệu kỹ thuật và mã nguồn

1. **Motorola Inc. — M68HC11 Reference Manual (MC68HC11RM/AD) & Lịch sử SPI (1983–1984):** Thiết kế ngoại vi *Serial Peripheral Interface (SPI)* bốn dây (`SCK`, `MOSI`, `MISO`, `SS`) dạng cặp thanh ghi dịch nối vòng từ dòng `MC6805` đến `MC68HC11`.
   - https://en.wikipedia.org/wiki/Serial_Peripheral_Interface
   - https://en.wikipedia.org/wiki/Motorola_68HC11
2. **Board Atlas của Volume I (Chương 02) & Hệ thống bộ nhớ (Chương 04):** Ánh xạ SPI mặc định của bốn board mục tiêu (`Classic: 18/19/23/5`, `S3 DevKit & S3 SuperMini: 12/13/11/10`, `C3 SuperMini: 4/5/6/7`), chân `GPIO5` strapping trên Classic, `GPIO35–37` Octal PSRAM trên S3 N16R8, giao nhau `GPIO5/6` trên C3 khi dùng chung I²C, và ranh giới `SPI0`/`SPI1` cho Flash/PSRAM.
   - [ESP32_Chapter_02/chapter_02.md](../ESP32_Chapter_02/chapter_02.md)
   - [ESP32_Chapter_04/chapter_04.md](../ESP32_Chapter_04/chapter_04.md)
3. **Arduino-ESP32 `3.3.12` — `libraries/SPI/src/SPI.h` & `SPI.cpp`:** Chữ ký lớp `SPISettings` và `SPIClass` (`bool begin()`, `end()`, `beginTransaction()`, `endTransaction()`, `transfer()`, `transfer16()`, `transfer32()`, `transferBytes()`, `writeBytes()`, `setHwCs()`), đối tượng mặc định `SPI(VSPI)` trên Classic và `SPI(FSPI)` trên S3/C3, hành vi gọi `begin()` lần 2 (`if (_spi) return true`), bẫy ghi đè mảng của `transfer(void*, uint32_t)`, mutex `paramLock`, và xác nhận không có API SPI Slave trong `SPIClass`.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/SPI/src/SPI.h
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/SPI/src/SPI.cpp
4. **Arduino-ESP32 `3.3.12` — `cores/esp32/esp32-hal-spi.h`:** Định nghĩa khác biệt các hằng số `FSPI`/`HSPI`/`VSPI` giữa `CONFIG_IDF_TARGET_ESP32` (`FSPI=1, HSPI=2, VSPI=3`) và các chip S3/C3 (`FSPI=0, HSPI=1`, không có `VSPI`), các hằng `SPI_MODE0..3`, `SPI_MSBFIRST`/`SPI_LSBFIRST`.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-spi.h
5. **Arduino-ESP32 `3.3.12` — `cores/esp32/esp32-hal-spi.c`:** Xác minh toàn bộ chân SPI đi qua GPIO Matrix (`pinMatrixOutAttach`/`pinMatrixInAttach`), truyền blocking theo khối FIFO `64 byte` (`while (spi->dev->cmd.usr)`), mutex `spi->lock`, nguồn clock `APB_CLK = 80 MHz`, tự đảo byte của `spiTransferShortNL`/`spiTransferLongNL`, `tx == NULL` tự nạp `0xFFFFFFFF` trong `spiTransferBytesNL`, và thanh ghi `clkdiv_pre` (`13 bit` trên Classic vs `4 bit` trên S3/C3 → sàn tần số tối thiểu `80 MHz / 1024 = 78 125 Hz`).
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-spi.c
6. **ESP-IDF `v5.5.5` — SoC Capabilities (`soc_caps.h`) cho ESP32, ESP32-S3, ESP32-C3:** Xác nhận `SOC_SPI_PERIPH_NUM` (`3` trên Classic & S3 gồm `SPI1/2/3`, `2` trên C3 chỉ gồm `SPI1/2`), `SOC_SPI_MAXIMUM_BUFFER_SIZE = 64`, `SOC_SPI_MAX_PRE_DIVIDER` (`8192` trên Classic vs `16` trên S3 & C3).
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32/include/soc/soc_caps.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h
7. **ESP-IDF `v5.5.5` — SPI Common, SPI Master & SPI Slave Driver (`driver/spi_common.h`, `driver/spi_slave.h`, `spi_slave.c`, `spi_master.rst`, `spi_slave.rst`):** Xác minh cấu trúc `spi_bus_config_t`, `spi_slave_interface_config_t`, `spi_slave_transaction_t` (`length` tính theo bit), `SPI2_HOST` hợp lệ trên cả Classic/S3/C3, `SPI_DMA_DISABLED` (`max_transfer_sz = 64 byte`), và mục `Known Issues` / `Restrictions` đặc thù cho **ESP32 Classic** (`.. only:: esp32`: Slave DMA lệch nửa chu kỳ `MISO` ở Mode 0/2, trần `< 7,2 MHz` qua GPIO Matrix, DMA ghi đè word 4 byte cuối khi RX không chia hết cho 4, half-duplex Ghi+Đọc không tương thích DMA).
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_spi/include/driver/spi_common.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_spi/include/driver/spi_slave.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_spi/src/gpspi/spi_slave.c
   - https://github.com/espressif/esp-idf/blob/v5.5.5/docs/en/api-reference/peripherals/spi_master.rst
   - https://github.com/espressif/esp-idf/blob/v5.5.5/docs/en/api-reference/peripherals/spi_slave.rst
8. **Microchip Technology — MCP4921/MCP4922 Datasheet (DS22248A):** DAC 12-bit SPI, khung ghi 16-bit `[0, BUF, /GA, /SHDN, D11..D0]` (`0x3000 | code12` cho unbuffered, gain `1×`, active), hỗ trợ `SPI_MODE0` và `SPI_MODE3`, tối đa `20 MHz`, chốt ngõ ra khi kéo `/LDAC = GND` và `CS↑`.
   - https://ww1.microchip.com/downloads/en/devicedoc/22248a.pdf
9. **SD Association — Physical Layer Simplified Specification (SPI Mode):** Lịch sử liên minh SanDisk/Panasonic/Toshiba (1999), cơ chế khởi động vào chế độ SPI 4 dây bằng kéo `CS = LOW` + gửi lệnh `CMD0` (`0x40 0x00 0x00 0x00 0x00 0x95`), và yêu cầu xung clock bổ sung sau khi nhả `CS` để thả `MISO` về `Hi-Z`.
   - https://www.sdcard.org/downloads/pls/
10. **Paul Stoffregen (PJRC) — *Better SPI Bus Design in 3 Steps*:** Ba nguyên tắc thực chiến khi thiết kế bus SPI dùng chung: điện trở pull-up `10 kΩ` trên mọi chân `CS` lúc khởi động, kiểm chứng trạng thái tri-state (`Hi-Z`) của `MISO` (điển hình lỗi `Wiznet W5100` và giải pháp buffer 3 trạng thái `74AHC125`), và bảo vệ giao dịch bằng `SPI.beginTransaction()`.
    - https://www.pjrc.com/better-spi-bus-design-in-3-steps/
11. **Ghi nhận thực tế cộng đồng nhúng & ESP32 về chia sẻ bus SPI:** Lỗi hàn chết chân `/OE` (pin 13) của IC `74LVC125A` trên bo microSD `Catalex / HW-125`, lỗi `SDO/MISO` không nhả `Hi-Z` của nhiều module màn hình `ILI9488`, và khuyến nghị tách bus riêng hoặc rút dây `MISO` trên ESP32.
    - https://github.com/Bodmer/TFT_eSPI/discussions

## Nguồn ảnh thực tế và giấy phép

12. **Hình 15.1 (`images/15-01-motorola-68hc11.jpg`):** *MC68HC11 microcontroller.jpg*, người tải lên **Dodo** trên Wikimedia Commons, giấy phép **CC BY-SA 3.0**.
    - https://commons.wikimedia.org/wiki/File:MC68HC11_microcontroller.jpg
13. **Hình 15.15 (`images/15-15-sandisk-sd-card.jpg`):** *SanDisk SD Card 8GB.jpg*, tác giả **Asim18** trên Wikimedia Commons, giấy phép **CC BY-SA 3.0**.
    - https://commons.wikimedia.org/wiki/File:SanDisk_SD_Card_8GB.jpg
14. **Hình 15.16 (`images/15-16-winbond-spi-flash-mobo.jpg`):** *Asus P8H61-MX USB3 - Winbond 25Q64FVAIG-7662.jpg*, tác giả **Raimond Spekking** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Asus_P8H61-MX_USB3_-_Winbond_25Q64FVAIG-7662.jpg
15. **Hình 15.17 (`images/15-17-esp-wroom32-inside-flash.jpg`):** *Espressif ESP-WROOM-32 Wi-Fi & Bluetooth Module.jpg*, tác giả **Brian Krent** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Espressif_ESP-WROOM-32_Wi-Fi_%26_Bluetooth_Module.jpg

## Sơ đồ SVG tự dựng (13 hình)

Toàn bộ 13 sơ đồ kỹ thuật trong `images/` (`15-02` đến `15-14`) được dựng mới theo phong cách thống nhất của Volume I và đã kiểm tra hiển thị trực tiếp từng tệp qua trình duyệt Microsoft Edge headless.
