# Development Environment Lock — Volume I

```yaml
edition: Volume I
freeze_date: 2026-12-13
platform: espressif32@8.0.0
framework: arduino
arduino_core: 3.3.12
underlying_esp_idf: 5.5.5
```

Dùng các phiên bản này làm chuẩn khi biên soạn và đối chiếu API cho toàn bộ Volume I. Chương 02 là nơi chứa các cấu hình `platformio.ini` đầy đủ cho bốn board tham chiếu. Các chương sau chỉ dẫn về hồ sơ board tương ứng, không tự nâng phiên bản hoặc sao chép lại cấu hình nếu không cần thiết.

Nguồn cố định:

- https://github.com/platformio/platform-espressif32/tree/v8.0.0
- https://raw.githubusercontent.com/platformio/platform-espressif32/v8.0.0/platform.json
- https://github.com/espressif/arduino-esp32/tree/3.3.12
- https://github.com/espressif/esp-idf/tree/v5.5.5
