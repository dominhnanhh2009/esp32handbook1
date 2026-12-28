# Chương 14 — Nguồn đối chiếu kỹ thuật và hình ảnh

Tất cả đối chiếu API và hành vi driver bám sát [Development Environment Lock](../development_environment_lock.md): `espressif32@8.0.0`, `arduino-esp32 3.3.12`, `ESP-IDF 5.5.5`.

## Tài liệu kỹ thuật và mã nguồn

1. **NXP Semiconductors — UM10204: I²C-bus specification and user manual (Rev. 7.0, 2021):** Lịch sử phát triển tại Philips Semiconductors (1982), chuyển đổi thuật ngữ *Controller/Target*, đặc tả open-drain, dải địa chỉ 7-bit dành riêng (`0x00–0x07`, `0x78–0x7F`), tính toán điện trở pull-up, giới hạn dòng sink `3 mA`, START/STOP, Repeated START, clock stretching và arbitration.
   - https://www.nxp.com/docs/en/user-guide/UM10204.pdf
2. **Arduino-ESP32 `3.3.12` — `libraries/Wire/src/Wire.h`:** Chữ ký lớp `TwoWire`, hằng mặc định `I2C_BUFFER_LENGTH = 128`, khai báo điều kiện `Wire`/`Wire1` theo `SOC_I2C_NUM`, các phương thức `begin()`, `end()`, `setClock()`, `setTimeOut()`, `setBufferSize()`, `beginTransmission()`, `endTransmission()`, `requestFrom()`, `onReceive()`, `onRequest()`, `slaveWrite()`.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/Wire/src/Wire.h
3. **Arduino-ESP32 `3.3.12` — `libraries/Wire/src/Wire.cpp`:** Hành vi thực thi của `beginTransmission()`, `endTransmission()` (mã trả về `0`, `2`, `4`, `5`; cờ `nonStop` khi `sendStop == false`), `requestFrom()` (giới hạn đệm `bufferSize`, kiểm khớp `txAddress`), `_timeOutMillis = 50`, `flush()` chỉ đặt lại chỉ số bộ đệm, và wrapper `onReceiveService`/`onRequestService`.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/Wire/src/Wire.cpp
4. **Arduino-ESP32 `3.3.12` — `cores/esp32/esp32-hal-i2c-ng.c`:** Nhánh Master áp dụng khi `ESP_IDF_VERSION >= 5.4.0` (chính thức dùng trong `ESP-IDF 5.5.5`): sử dụng `driver/i2c_master.h`, `enable_internal_pullup = 1`, `glitch_ignore_cnt = 7`, mặc định `100 000 Hz`, giới hạn `1 000 000 Hz`, kiểm tra `address < 128`, gọi `i2c_master_probe()` khi `size == 0`, `i2c_master_transmit()`, `i2c_master_receive()`, `i2c_master_transmit_receive()`, và quản lý chân qua `periman`.
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-i2c-ng.c
5. **Arduino-ESP32 `3.3.12` — `cores/esp32/esp32-hal-i2c-slave.c`:** Triển khai Target mode: kiểm tra trạng thái chân `i2c_slave_check_line_state()` (từ chối nếu `SDA`/`SCL` đang `LOW`), tạo task nền `i2c_slave_task` (stack `4096`, priority `20`), cơ chế hardware SCL clock stretching (`I2C_STRETCH_CAUSE_MASTER_READ`) trên các chip ngoài Classic (S3, C3…), và nhánh `CONFIG_IDF_TARGET_ESP32` (Classic không có hardware clock stretching ở chế độ Slave → `I2C_SLAVE_EVT_TX` chỉ phát sinh sau `STOP`, cần nạp sẵn bằng `i2cSlaveWrite()`).
   - https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-i2c-slave.c
6. **ESP-IDF `v5.5.5` — I²C Driver Documentation & SoC Capabilities (`soc_caps.h`):** Xác nhận `SOC_I2C_NUM = 2` (ESP32 Classic, ESP32-S3), `SOC_I2C_NUM = 1` (ESP32-C3), và hỗ trợ `SOC_I2C_SUPPORT_SLAVE` trên cả ba họ chip.
   - https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/peripherals/i2c.html
7. **Board Atlas của Volume I (Chương 02):** Ánh xạ I²C mặc định của bốn board mục tiêu (`Classic: 21/22`, `S3 DevKit: 8/9`, `S3 SuperMini: 8/9`, `C3 SuperMini: 8/9` → khuyến nghị chuyển sang `5/6` để né LED, nút `BOOT` và strapping).
   - [ESP32_Chapter_02/chapter_02.md](../ESP32_Chapter_02/chapter_02.md)
8. **Linux Kernel Mainline — `arch/arm/boot/dts/ti/omap/omap3-n900.dts`:** Mô tả phần cứng chính thức ba bus I²C trên Nokia N900 (`RX-51`, SoC TI OMAP3430): `i2c1` (`2,2 MHz`, `TWL4030/5030` @ `0x48`), `i2c2` (`100 kHz`, 9 IC: `TLV320AIC3x` `0x18`/`0x19`, `TSL2563` `0x29`, `ADP1653` `0x30`, `LP5523` `0x32`, `BQ27200` `0x55`, `TPA6130A2` `0x60`, `Si4713` `0x63`, `BQ24150A` `0x6B`), và `i2c3` (`400 kHz`, `LIS302DL` `0x1D`, camera `Toshiba ET8EK8` `0x3E` với bus dữ liệu ảnh `CCP2`, DAC lấy nét `AD5820` `0x0C`).
   - https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/ti/omap/omap3-n900.dts
9. **Microchip Technology — MCP4725 Datasheet (DS22039D):** Địa chỉ 7-bit `0x60`/`0x61` (theo chân `A0`) và cấu trúc 2 byte *Fast Mode Write Command* (`[C2=0, C1=0, PD1=0, PD0=0, D11..D8]`, `[D7..D0]`).
   - https://ww1.microchip.com/downloads/en/devicedoc/22039d.pdf
10. **MIPI Alliance — MIPI I3C Basic / Specification Overview:** Tốc độ tiêu chuẩn `12,5 MHz`, chuyển chế độ open-drain/push-pull, gán địa chỉ động, In-Band Interrupt (IBI) và tương thích ngược có điều kiện với I²C.
    - https://www.mipi.org/specifications/i3c-sensor-specification

## Nguồn ảnh thực tế và giấy phép

11. **Hình 14.1 (`images/14-01-philips-tv-pcb.jpg`):** *IF Synchro PHILIPS color TV set chassis K12i - PCB.jpg*, tác giả **Mister rf**, Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:IF_Synchro_PHILIPS_color_TV_set_chassis_K12i_-_PCB.jpg
12. **Hình 14.5 (`images/14-05-i2c-scope-decode.jpg`):** *Decodage I²C I2C Lecroy.JPG*, tác giả **LeCroy France**, Wikimedia Commons, giấy phép **CC BY 3.0**.
    - https://commons.wikimedia.org/wiki/File:Decodage_I%C2%B2C_I2C_Lecroy.JPG
13. **Hình 14.21 (`images/14-21-nokia-n900-board.jpg`):** *Nokia N900, type RX-51 - board-7987.jpg*, tác giả **Raimond Spekking**, Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Nokia_N900,_type_RX-51_-_board-7987.jpg
14. **Hình 14.22 (`images/14-22-nokia-n900-camera.jpg`):** *Nokia N900, type RX-51-7979.jpg*, tác giả **Raimond Spekking**, Wikimedia Commons, giấy phép **CC BY-SA 4.0**.
    - https://commons.wikimedia.org/wiki/File:Nokia_N900,_type_RX-51-7979.jpg

## Sơ đồ SVG tự dựng (18 hình)

Toàn bộ 18 sơ đồ kỹ thuật trong `images/` (`14-02`, `14-03`, `14-04`, `14-06`–`14-20`) được dựng mới theo phong cách thống nhất của Volume I và kiểm tra hiển thị trực tiếp qua trình duyệt Microsoft Edge headless.
