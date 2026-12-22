# Chương 7.1 — Nguồn đối chiếu

## Môi trường và mạch hai núm xoay

- [Khóa môi trường Volume I](../development_environment_lock.md) và [Board Atlas, 02.4–02.7](../ESP32_Chapter_02/chapter_02.md). Dùng bốn cấu hình PlatformIO của tập I. Các cặp GPIO A và GPIO B lần lượt là GPIO34/35 trên Classic, GPIO4/5 trên cả hai board S3 và GPIO0/1 trên C3.
- [Chương 07, mục 07.4–07.5 và 07.7](../ESP32_Chapter_07/chapter_07.md) và [lưu ý về đầu vào ADC khi khởi động ESP32-S3](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html#adc). Hai biến trở dùng chung Vs sau công tắc trên hai board S3. Giữ cả hai con chạy gần GND khi khởi động, giả thiết người dùng chủ động cấp nguồn và reset.

## Arduino-ESP32 3.3.12 và ESP-IDF 5.5.5

- [Tài liệu ADC của Arduino](https://github.com/espressif/arduino-esp32/blob/3.3.12/docs/en/api/adc.rst) và [khai báo hàm và kiểu dữ liệu](https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-adc.h). Đối chiếu cấu trúc `adc_continuous_result_t` và các tham số của `analogContinuous()`.
- [Ví dụ Continuous của Espressif](https://github.com/espressif/arduino-esp32/blob/3.3.12/libraries/ESP32/examples/AnalogReadContinuous/AnalogReadContinuous.ino) và [mã nguồn continuous của core](https://github.com/espressif/arduino-esp32/blob/3.3.12/cores/esp32/esp32-hal-adc.c#L384-L762). Kiểm tra ADC1, thang mặc định, callback tùy chọn, kích thước frame, bộ đệm hai frame, phép chia nguyên theo kênh, đổi mã trung bình sang mV và quyền sở hữu mảng kết quả. Khi cấu hình còn tồn tại, core từ chối khởi tạo lại. Core nhân `conversions_per_pin` với số chân khi tính kích thước frame và chuyển nguyên `sampling_freq_hz` cho driver.
- ESP-IDF 5.5.5, [đưa dữ liệu vào bộ đệm](https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_adc/adc_continuous.c#L73-L119), [khởi động, dừng và lấy dữ liệu](https://github.com/espressif/esp-idf/blob/v5.5.5/components/esp_adc/adc_continuous.c#L232-L377). Driver đổi thời gian chờ tính bằng ms sang tick của hệ điều hành. Arduino trả trạng thái bool nên không thể dùng riêng false để phân biệt hết thời gian với mọi lỗi khác.
- Giới hạn tần số và số byte kết quả của [Classic](https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32/include/soc/soc_caps.h), [S3](https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32s3/include/soc/soc_caps.h) và [C3](https://github.com/espressif/esp-idf/blob/v5.5.5/components/soc/esp32c3/include/soc/soc_caps.h). Yêu cầu 20 kHz nằm trong giới hạn cả ba. Với hai chân và 128 lượt mỗi chân, một frame chiếm 512 byte trên Classic, 1024 byte trên S3 và C3. Ở Hình 7.1.2–7.1.3, 20 000 lượt/s chia đều cho hai kênh. Một frame mất 12,8 ms theo tốc độ danh định, tương đương 78,125 frame/s. Gọi lúc 3,2 ms thì còn 9,6 ms mới đủ một frame.

## Hình ảnh

Ba SVG trong [images](images) được dựng riêng cho sách. Hình 7.1.1 nối mảng chân với hai kênh ADC1 trên Classic và các phần tử kết quả. Hình 7.1.2 dùng đúng cấu hình của chương trình ở 7.1.3. Hình 7.1.3 so sánh hai lần gọi riêng khi bộ đệm còn trống. Các mốc thời gian là giá trị danh định, đã lược thời gian xử lý sau khi có dữ liệu.
