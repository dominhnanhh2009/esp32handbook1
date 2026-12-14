# CHƯƠNG 03
# Từ project trống đến firmware đầu tiên

*Hello, ESP32!*

---

Ở Chương 02, chúng ta đã chọn môi trường phát triển và có cấu hình riêng cho từng development board. Bây giờ là lúc sử dụng chúng.

Chương trình đầu tiên sẽ không cần LED, nút nhấn hay bất kỳ linh kiện nào bên ngoài. Chỉ cần một ESP32, một cáp USB có khả năng truyền dữ liệu và một máy tính.

## 03.1. Tạo project

Cài đặt Visual Studio Code và extension **PlatformIO IDE** của PlatformIO trong mục Extensions. PlatformIO Core được cài kèm extension, không cần cài riêng. [1]

Tạo thư mục `FirstESP32`, mở thư mục ấy trong VS Code, rồi tạo hai tệp `platformio.ini` và `src/main.cpp`. Với ví dụ này, chúng ta chỉ cần hai tệp đó.

Nếu muốn sử dụng trình tạo project, mở PlatformIO Home, chọn **New Project**, chọn board tương ứng và framework Arduino.

![Cấu trúc project PlatformIO](images/03-01-project.svg)

*Hình 03.1 — Hai tệp cần thiết cho chương trình đầu tiên, các thư mục hỗ trợ và thư mục do PlatformIO tự tạo.*

`platformio.ini` mô tả môi trường dùng để xây dựng firmware; mã nguồn ứng dụng nằm trong `src/`. Các thư mục `include/`, `lib/` và `test/` chưa cần sử dụng ở đây. Thư mục `.pio/` chứa dữ liệu làm việc do PlatformIO quản lý, trong đó có kết quả build; không chỉnh sửa thủ công các tệp trong thư mục này. [2]

## 03.2. Chọn môi trường cho board

Chép cấu hình `platformio.ini` đầy đủ từ mục tương ứng trong Chương 02. Chỉ cần một `[env:...]` dành cho board đang dùng; nếu đã sử dụng Project Wizard, thay toàn bộ nội dung mặc định:

| Board | Cấu hình tại | Environment |
|---|---|---|
| ESP32 Classic 30P | 02.4 | `esp32_classic` |
| ESP32-S3 DevKit N16R8 | 02.5 | `esp32_s3_n16r8` |
| ESP32-S3 SuperMini N4R2 | 02.6 | `esp32_s3_supermini` |
| ESP32-C3 SuperMini | 02.7 | `esp32_c3_supermini` |

Giữ nguyên phiên bản đã chọn cho Volume I:

```ini
platform = espressif32@8.0.0
```

Cũng cần giữ các thiết lập Flash, PSRAM và USB dành riêng cho board, nếu có. Tên board trong Project Wizard chưa chắc đã mô tả đầy đủ phần cứng thực tế.

Ở lần build đầu tiên, PlatformIO sẽ tải những thành phần còn thiếu của môi trường đã chọn. Cần kết nối Internet trong quá trình này. Những lần build sau có thể tái sử dụng các thành phần đã được cài đặt. [3]

## 03.3. Hello, ESP32!

Mở `src/main.cpp` và thay nội dung bằng chương trình sau:

```cpp
#include <Arduino.h>

uint32_t count = 0;

void setup() {
    Serial.begin(115200);
}

void loop() {
    Serial.print("Hello, ESP32! #");
    Serial.println(count++);
    delay(1000);
}
```

Trong Arduino, `setup()` được gọi một lần khi chương trình bắt đầu sau khi hệ thống đã khởi tạo. `loop()` được gọi lặp lại. Cơ chế thực thi hai hàm này sẽ được tìm hiểu ở Chương 05.

Ở đây, `Serial.begin(115200)` chuẩn bị giao tiếp Serial. Chương trình gửi một dòng văn bản kèm bộ đếm, sau đó chờ 1.000 ms trước khi lặp lại. Số đếm tăng dần giúp chúng ta nhận biết chương trình vẫn đang chạy, thay vì chỉ nhìn thấy một thông báo cũ trên màn hình.

Chương trình này sử dụng được với cả bốn cấu hình của Chương 02 mà không cần thay đổi mã nguồn. Chúng ta chưa phải quan tâm đến chân LED hay loại LED được lắp trên board.

## 03.4. Build, Upload và Serial Monitor

![Quy trình build, upload và quan sát firmware](images/03-02-workflow.svg)

*Hình 03.2 — Build và Upload đưa chương trình đến ESP32; Serial Monitor cho phép quan sát dữ liệu từ chương trình đang chạy. Đây là sơ đồ luồng thao tác, không phải sơ đồ nối dây USB.*

### Build

Chọn **Build** trên thanh công cụ PlatformIO (biểu tượng dấu tích). Nếu thành công, terminal sẽ báo `SUCCESS`. Không cần kết nối ESP32 để thực hiện bước này: firmware được xây dựng trên máy tính.

### Upload

Kết nối ESP32 với máy tính. Nếu sử dụng ESP32-S3 DevKit N16R8 theo cấu hình tại mục 02.5, hãy chọn cổng USB-to-UART.

Chọn **Upload** (biểu tượng mũi tên sang phải). PlatformIO sẽ build nếu cần, nạp firmware vào Flash rồi thông thường khởi động lại ESP32. [1]

Nếu board vẫn ở Download Mode sau khi nạp, nhả BOOT và nhấn RESET (EN) để chương trình bắt đầu chạy.

### Serial Monitor

Chọn **Serial Monitor** trên thanh công cụ PlatformIO. Với các cấu hình tại Chương 02, tốc độ monitor đã được đặt thành `115200`.

Hai thiết lập `monitor_rts = 0` và `monitor_dtr = 0` yêu cầu Serial Monitor đặt RTS và DTR về trạng thái không kích hoạt khi mở cổng, nhằm hạn chế việc ESP32 bị reset ngoài ý muốn (xem mục 01.10). Chúng không vô hiệu hóa cơ chế auto-reset khi Upload. Tùy hệ điều hành và driver, board vẫn có thể reset khi mở cổng. [7]

Terminal có thể hiển thị thông báo `forcing DTR inactive` và `forcing RTS inactive`. Đây là thông báo của PlatformIO, không phải dữ liệu do chương trình gửi. Nếu board vừa khởi động lại, chúng ta cũng có thể nhìn thấy các thông báo khởi động đã đề cập ở Chương 01.

Kết quả do chương trình gửi có dạng:

```text
Hello, ESP32! #0
Hello, ESP32! #1
Hello, ESP32! #2
Hello, ESP32! #3
...
```

Giá trị đầu tiên quan sát được có thể là 0 hoặc lớn hơn. Nếu board không reset khi mở monitor, bộ đếm vẫn tiếp tục tăng từ trạng thái trước đó; ngay cả khi board reset, monitor cũng có thể bỏ lỡ một vài dòng đầu.

Với các board sử dụng UART, giá trị trong `Serial.begin()` cần khớp với `monitor_speed` trong `platformio.ini`. Chúng ta sẽ tìm hiểu tốc độ truyền và sự khác biệt giữa UART với native USB ở Chương 13 và Chương 17. [4]

Thử nhấn RESET và quan sát bộ đếm bắt đầu lại. Nếu kết nối native USB bị ngắt khi reset, mở lại monitor nếu cần và chọn cổng mới nếu tên cổng thay đổi.

### Cùng công việc, nhưng từ terminal

Trong PlatformIO IDE Terminal, tại thư mục gốc của project, có thể sử dụng các lệnh sau thay cho nút trên giao diện:

| Lệnh | Công việc |
|---|---|
| `pio run` | Build |
| `pio run -t upload` | Build nếu cần và nạp |
| `pio device monitor` | Mở Serial Monitor |
| `pio device list` | Liệt kê cổng serial |

Nhấn `Ctrl+C` để thoát Serial Monitor. [6]

## 03.5. Khi các bước không diễn ra như dự kiến

Nếu có nhiều cổng serial, hãy dùng `pio device list` trước và sau khi cắm board để xác định cổng tương ứng. Thông thường PlatformIO có thể tự phát hiện cổng; khi cần chỉ định thủ công, thêm hai dòng sau vào `[env:...]` đang dùng:

```ini
upload_port = COM7
monitor_port = COM7
```

`COM7` chỉ là ví dụ trên Windows. Thay bằng tên cổng thực tế; trên Linux, tên cổng có thể là `/dev/ttyUSB0` hoặc `/dev/ttyACM0`. Hai thiết lập có thể khác nhau nếu sử dụng hai đường giao tiếp riêng. [5]

| Hiện tượng | Kiểm tra trước tiên |
|---|---|
| Build thất bại khi tải package | Kết nối mạng, phiên bản platform và thông báo lỗi cài đặt. |
| Không thấy cổng serial | Cáp USB có dây dữ liệu, cổng USB, driver; xem mục 01.13. |
| Cổng đang bận | Đóng Serial Monitor hoặc ứng dụng đang giữ cổng rồi thử lại. |
| `Failed to connect` | Kiểm tra cổng nạp và đưa board vào Download Mode theo mục 01.9. |
| Upload thành công nhưng không có chữ | Kiểm tra cổng monitor, cấu hình USB CDC và reset board nếu cần. |
| Ký tự sai khi dùng UART | Kiểm tra baud rate của Serial Monitor. |

---

Đến đây, cùng một project có thể được dùng để thực hiện những ví dụ tiếp theo. Khi chuyển sang một board khác, chúng ta thay cấu hình theo Chương 02 và build lại, thay vì sử dụng firmware đã biên dịch cho board cũ.

ESP32 đã bắt đầu chạy chương trình của chúng ta. Nhưng chương trình ấy nằm ở đâu khi board mất điện? Khi chạy, phần nào ở Flash, phần nào ở RAM? Và PSRAM đóng vai trò gì?

**Chương 04 — Flash, RAM và PSRAM.**
