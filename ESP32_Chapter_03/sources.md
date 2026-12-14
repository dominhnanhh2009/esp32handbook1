# Chapter 03 — Sources

Mốc tham chiếu: 14/12/2026. Các cấu hình board và phiên bản môi trường giữ nguyên theo Chapter 02 và Development Environment Lock của Volume I.

1. PlatformIO IDE for VS Code — installation, project wizard, toolbar and terminal: https://docs.platformio.org/en/latest/integration/ide/vscode.html
2. PlatformIO project structure and build directory: https://docs.platformio.org/en/stable/userguide/project/cmd_init.html ; https://docs.platformio.org/en/stable/projectconf/sections/platformio/options/directory/build_dir.html
3. PlatformIO Espressif32 v8.0.0 release (Arduino 3.3.12 / ESP-IDF 5.5.5): https://github.com/platformio/platform-espressif32/releases/tag/v8.0.0 ; https://docs.platformio.org/en/stable/userguide/cmd_run.html
4. Arduino-ESP32 3.3.12, Serial and USB HWCDC interface: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HardwareSerial.h ; https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HWCDC.h ; https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/HWCDC.cpp ; https://docs.espressif.com/projects/arduino-esp32/en/latest/tutorials/cdc_dfu_flash.html
5. PlatformIO port configuration and detection: https://docs.platformio.org/en/latest/projectconf/sections/env/options/upload/upload_port.html ; https://docs.platformio.org/en/latest/projectconf/sections/env/options/monitor/monitor_port.html

6. PlatformIO CLI: https://docs.platformio.org/en/stable/userguide/cmd_run.html ; https://docs.piolabs.com/reference/cli/pio-device/monitor

7. PlatformIO monitor initial RTS/DTR states and CLI: https://docs.piolabs.com/reference/platformio-ini/env/monitor-rts ; https://docs.piolabs.com/reference/platformio-ini/env/monitor-dtr ; https://docs.piolabs.com/reference/cli/pio-device/monitor ; pySerial port-open behavior and possible control-line glitches: https://pyserial.readthedocs.io/en/latest/pyserial_api.html#serial.Serial.open ; Espressif esptool automatic bootloader: https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html

## Hình ảnh

- `images/03-01-project.svg`: sơ đồ gốc về cấu trúc project PlatformIO; thể hiện thư mục tối thiểu và các thư mục hỗ trợ.
- `images/03-02-workflow.svg`: sơ đồ gốc về luồng Build, Upload và Serial Monitor. Không phải ảnh giao diện hoặc sơ đồ nối dây điện.
