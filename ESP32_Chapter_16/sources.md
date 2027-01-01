# Chương 16 — Nguồn đối chiếu kỹ thuật và hình ảnh

Tất cả đối chiếu API, giới hạn phần cứng và hành vi thực thi bám sát [Development Environment Lock](../development_environment_lock.md): `espressif32@8.0.0`, `arduino-esp32 3.3.12`, `ESP-IDF 5.5.5`.

## Tài liệu kỹ thuật và mã nguồn

1. **Philips Semiconductors — *I²S Bus Specification* (February 1986, revised June 1996):** Đặc tả gốc 3 đường tín hiệu (`SCK`, `WS`, `SD`), ba cấu hình hệ thống với vai trò Master chỉ sở hữu `SCK`/`WS` độc lập chiều dữ liệu (Figure 1, gồm cả mô hình 3 thiết bị), độ trễ 1 chu kỳ `SCK` sau cạnh chuyển `WS`, quy ước `WS = 0` kênh Trái / `WS = 1` kênh Phải và truyền `MSB` trước trên đầu đĩa CD (chuỗi `SAA7210P` → `SAA7220P/A` → `TDA1541`).
   - https://en.wikipedia.org/wiki/I%C2%B2S
2. **Arduino-ESP32 `3.3.12` — Tài liệu chính thức I²S (`docs/en/api/i2s.rst`):** Mô tả tổng quan `I2SClass`, các chế độ `I2S_MODE_STD`/`TDM`/`PDM_TX`/`PDM_RX`, vai trò `I2S_ROLE_MASTER`/`I2S_ROLE_SLAVE`, cảnh báo `I2S_DATA_BIT_WIDTH_24BIT` cần `mclk_multiple = 384`, hành vi `slot_mask` và workaround phần mềm cho Mono 8/16-bit trên ESP32 HW v1.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/docs/en/api/i2s.rst
3. **Arduino-ESP32 `3.3.12` — Mã nguồn `libraries/ESP_I2S/src/ESP_I2S.h` & `ESP_I2S.cpp`:** Đối chiếu trực tiếp chữ ký lớp `I2SClass` (bao gồm `bool end()` khác với lỗi ghi `void end()` trong `i2s.rst`), cấu hình DMA mặc định `I2S_DEFAULT_CFG` (`dma_desc_num = 6`, `dma_frame_num = 240`, `auto_clear = true`), chuẩn Philips cố định `I2S_STD_PHILIP_SLOT_DEFAULT_CONFIG`, `mclk_multiple = I2S_MCLK_MULTIPLE_256`, `available()` trả cứng `1920` (`I2S_READ_CHUNK_SIZE`), `peek()` trả `-1`, `write()` trả `0` và `ESP_OK` khi `size < min_size`, `readBytes()` trả `0` khi timeout giữa chừng, và `I2S_RX_TRANSFORM_32_TO_16` (`src[i] >> 16`, cấp phát `3 840 B` heap tạm).
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/ESP_I2S/src/ESP_I2S.h
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/ESP_I2S/src/ESP_I2S.cpp
4. **ESP-IDF `v5.5.5` — SoC Capabilities (`soc_caps.h`) cho ESP32, ESP32-S3 và ESP32-C3:** Xác nhận `SOC_I2S_NUM` (`2` trên Classic & S3, `1` trên C3), `SOC_I2S_HW_VERSION_1` (Classic) vs `SOC_I2S_HW_VERSION_2` (S3 & C3), `SOC_I2S_SUPPORTS_APLL` (Classic), `SOC_I2S_SUPPORTS_TDM` (S3 & C3, không có trên Classic), `SOC_I2S_PDM_MAX_RX_LINES` (`4` trên S3, `1` trên Classic & C3).
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32/include/soc/soc_caps.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h
5. **ESP-IDF `v5.5.5` — I²S Driver & Tài liệu (`i2s_common.h`, `i2s_std.h`, `i2s_types.h`, `docs/en/api-reference/peripherals/i2s.rst`):** Xác nhận cơ chế DMA `i2s_channel_write()` / `i2s_channel_read()`, định dạng Philips / MSB-justified / PCM Short, giới hạn `MCLK` trên ESP32 Classic chỉ dùng `GPIO0`/`GPIO1`/`GPIO3`, chế độ full-duplex dùng chung clock trên HW v1 vs tách độc lập trên HW v2, bảng bố trí dữ liệu RX/TX Mono/Stereo trên từng SoC và quy tắc `mclk_multiple` chia hết cho 3 với `24-bit`.
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_i2s/include/driver/i2s_common.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_i2s/include/driver/i2s_std.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_driver_i2s/include/driver/i2s_types.h
   - https://github.com/espressif/esp-idf/blob/v5.5.5/docs/en/api-reference/peripherals/i2s.rst
6. **TDK InvenSense — INMP441 Datasheet (Omnidirectional Microphone with Bottom Port and I²S Digital Output):** Điện áp hoạt động `1,8–3,3 V` (tối đa tuyệt đối `3,6 V`), chuẩn I²S Philips 24-bit bù hai căn trái trong khe 32-bit, chân `L/R` chọn khe Trái (`GND`) hoặc Phải (`VDD`).
   - https://invensense.tdk.com/products/digital/inmp441/
7. **Analog Devices (Maxim) — MAX98357A Datasheet & Texas Instruments — PCM5102A Datasheet:** Bộ khuếch đại lớp D I²S (`MAX98357A`, `2,5–5,5 V`, ngõ ra cầu H BTL, không cần `MCLK`) và DAC stereo I²S (`PCM5102A`, PLL nội tự sinh `MCLK` khi nối `SCK → GND`).
   - https://www.analog.com/en/products/max98357a.html
   - https://www.ti.com/product/PCM5102A
8. **Liên hệ nội bộ Volume I:** [Chương 02](../ESP32_Chapter_02/chapter_02.md) (pinout, `platformio.ini`, chân input-only `34–39`, strapping, Octal PSRAM `35–37`, header S3 SuperMini & C3 SuperMini), [Chương 04](../ESP32_Chapter_04/chapter_04.md) (PSRAM và DMA descriptor trong SRAM nội), [Chương 06](../ESP32_Chapter_06/chapter_06.md) (ngắn mạch hai đầu ra push-pull, chân thả nổi), [Chương 09](../ESP32_Chapter_09/chapter_09.md) (giới hạn jitter của `dacWrite()`, bảng tra `SINE_LUT[32]`, chip `Philips TDA1541`), [Chương 10](../ESP32_Chapter_10/chapter_10.md) (benchmark `sinf()` vs bảng tra), [Chương 11](../ESP32_Chapter_11/chapter_11.md) (ranh giới Interrupt vs DMA), [Chương 14](../ESP32_Chapter_14/chapter_14.md) (kiến trúc I²C điều khiển + bus dữ liệu chính trên Nokia N900 với `TI TLV320AIC3x`), [Chương 15](../ESP32_Chapter_15/chapter_15.md) (bàn giao từ bus gói lệnh sang dòng mẫu thời gian thực).
9. **Cirrus Logic (Wolfson Microelectronics) — WM1811 / WM8994 Audio Hub Codec:** Kiến trúc audio hub tích hợp đa kênh DAC/ADC điều khiển qua I²C và truyền dòng âm thanh số qua I²S/PCM/TDM trên thiết bị di động.
   - https://www.cirrus.com/products/wm1811/

## Nguồn ảnh thực tế và giấy phép

10. **Hình 16.1 (`images/16-01-philips-cd472-player.jpg`):** *Philips CD472-8028.jpg*, tác giả **Raimond Spekking** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Philips_CD472-8028.jpg
11. **Hình 16.19 (`images/16-19-philips-cd472-mainboard-i2s.jpg`):** *Philips CD472 - main board-8122.jpg*, tác giả **Raimond Spekking** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Philips_CD472_-_main_board-8122.jpg
12. **Hình 16.20 (`images/16-20-wolfson-wm1811-audio-codec.jpg`):** *Samsung Galaxy Tab 2 10.1 - Wolfson WM1811AE-3962.jpg*, tác giả **Raimond Spekking** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_Tab_2_10.1_-_Wolfson_WM1811AE-3962.jpg
13. **Hình 16.21 (`images/16-21-echo-dot-mems-mic-board.jpg`):** *Amazon Echo Dot (RS03QR) - LED and microphone board - detail-1138.jpg*, tác giả **Raimond Spekking** trên Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Amazon_Echo_Dot_(RS03QR)_-_LED_and_microphone_board_-_detail-1138.jpg

## Hình minh họa SVG dựng mới

17 sơ đồ SVG (`16-02` đến `16-18`) trong thư mục `images/` được dựng riêng cho Chương 16, thống nhất bảng màu kỹ thuật và kích thước chuẩn `760 px`, đã render kiểm tra hiển thị từng tệp qua Microsoft Edge headless (`--headless=new`).
