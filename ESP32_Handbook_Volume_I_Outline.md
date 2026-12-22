# ESP32 Handbook — Volume I
## The Minimal API Handbook

**Bản đề cương mới · v1.0 · 12/12/2026**

Phạm vi: cấu trúc phần và chương, kèm một mô tả ngắn để xác định ranh giới của mỗi chương. Đây là mục lục thiết kế mới, không phải bản khôi phục mục lục cũ, không phải dàn ý chi tiết bên trong chương và chưa phải bản thảo sách.

## Định hướng

Volume I giúp người đọc hiểu ESP32, sử dụng được các API nền tảng và tự xây dựng firmware mà không cần phụ thuộc vào thư viện bên ngoài. **Simple API, deep understanding.**

- **Nền tảng:** Arduino-ESP32, C/C++, VS Code + PlatformIO; chọn và khóa một phiên bản framework nhất quán khi biên soạn. Chỉ dùng API ESP-IDF ở mức tối thiểu khi Arduino không đáp ứng chức năng cần thiết; không dạy song song hai hệ API một cách máy móc.
- **Bốn board mục tiêu:** ESP32 Classic (D0WD-V3), ESP32-S3 DevKit N16R8, ESP32-S3 SuperMini N4R2, ESP32-C3 SuperMini. Phân biệt SoC, module, board và board variant; không giả định mọi board cùng họ có pinout giống nhau.
- **Sách giấy độc lập:** in đủ pinout, cấu hình PlatformIO từng board, sơ đồ, code và thông tin cần thiết. Cấu hình board tập trung ở đầu sách, không lặp lại trong các chương. Không phụ thuộc repository, helper tự chế không được cung cấp, hay tài nguyên trực tuyến để thực hiện ví dụ cốt lõi.
- **Phong cách:** áp dụng `book_style_spec_v1.2.md` và chương GPIO Digital đã duyệt làm chuẩn tham chiếu; giải thích qua nhu cầu và cơ chế thực tế, không ép khuôn chương. Chiều sâu của kiến thức không đồng nghĩa với số lượng API.
- **Ranh giới:** dùng các API và thư viện đi kèm framework; thư viện bên thứ ba, driver cho module cụ thể, UI, đồ họa, multimedia và dự án tích hợp module quy mô lớn dành cho Volume II. Volume I vẫn có ví dụ dùng ngoại vi trực tiếp để hiểu và kiểm chứng cơ chế.

---

# Phần I — Meet the ESP32
*Nền tảng phần cứng và môi trường phát triển.*

## Chương 00 — ESP32: từ con chip đến development board
Bản đồ họ ESP32, CPU, bộ nhớ, ngoại vi, radio và GPIO matrix; phân biệt SoC, module và board. Định vị bốn board mục tiêu và những khác biệt ảnh hưởng trực tiếp tới việc lập trình.

## Chương 01 — Nguồn điện, reset và quá trình khởi động
Nguồn 5 V/3,3 V, GND, logic level, EN, bootstrapping, bootloader, reset và brownout; hiểu những điều xảy ra trước khi chương trình bắt đầu chạy và chẩn đoán board không khởi động.

## Chương 02 — Board atlas: pinout và cấu hình bốn board
Hồ sơ riêng từng board với ảnh, pinout vật lý đầy đủ, chức năng chân, chân dành riêng hoặc có hạn chế, Flash/PSRAM, USB, ánh xạ mặc định và `platformio.ini` hoàn chỉnh tương ứng. Đây là nơi tra cứu phần cứng và cấu hình chuẩn cho toàn bộ sách.

## Chương 03 — Từ project trống đến firmware đầu tiên
Tạo project VS Code + PlatformIO từ đầu, chọn cấu hình ở Chương 02, viết chương trình C++ với Arduino, build, upload, Serial Monitor và xử lý các lỗi phát sinh trong quy trình cơ bản. Không yêu cầu clone repository.

## Chương 04 — Flash, RAM và PSRAM
Firmware được lưu và thực thi ở đâu; bộ nhớ chương trình, RAM nội, Flash, PSRAM, heap và giới hạn cấu hình. Phân biệt dung lượng công bố, dung lượng khả dụng, phân vùng và lỗi nhận diện bộ nhớ.

---

# Phần II — The Core API
*Đọc, ghi, đo lường và điều khiển bằng các hàm nền tảng.*

## Chương 05 — Cuộc đời của một chương trình Arduino
`setup()`, `loop()`, vòng lặp chính, trạng thái và cách chương trình chạy bên trong ESP32. Tổ chức firmware tuần tự, biến trạng thái và các thao tác blocking/non-blocking trước khi tiếp cận FreeRTOS.

## Chương 06 — GPIO Digital: từ mức điện áp đến bit logic
GPIO input/output, push-pull, high-impedance, pull-up/pull-down, open-drain, nút nhấn và logic level. Giữ đúng phạm vi API của chương GPIO Digital mẫu, giải thích cơ chế đủ sâu mà không sa vào driver cấp thấp.

## Chương 07 — ADC: biến điện áp thành con số
Đọc điện áp bằng ADC, độ phân giải, attenuation, vùng đo, nhiễu, hiệu chuẩn và các giới hạn của từng SoC. Đọc đơn, lấy mẫu nhiều lần, lọc nhiễu, đo nhiệt độ và đặt vùng chết cho joystick.

## Chương 7.1 — ADC Continuous · Khi cần ADC tự giữ nhịp
Chương bổ sung về `analogContinuous()` trên hai kênh ADC1. Cấu hình số mẫu mỗi chân và tốc độ chung, đọc kết quả có chờ hoặc không chờ, quản lý bộ đệm, dừng và đổi cấu hình.

## Chương 08 — PWM và LEDC: điều khiển bằng thời gian
Duty cycle, frequency, resolution, `analogWrite()` và API LEDC của ESP32. Điều khiển độ sáng, xung điều khiển, cách các kênh/timer chia sẻ tài nguyên và vì sao PWM không tự nó là điện áp analog thực.

## Chương 09 — DAC: tạo điện áp analog thực
Nguyên lý chuyển số sang điện áp, độ phân giải, ngõ ra DAC tích hợp trên SoC có hỗ trợ và các giới hạn điện của ngõ ra. Đối chiếu trực tiếp với PWM qua lọc RC; không giả định mọi board đều có DAC.

## Chương 10 — Đồng hồ và thời gian: từ `delay()` đến hardware timer
`millis()`, `micros()`, xử lý tràn bộ đếm, lập lịch theo thời gian và hardware timer. Phân biệt delay, polling, đo thời gian và sự kiện định kì; xây dựng timing không chặn vòng lặp.

## Chương 11 — Interrupt: khi phần cứng gọi chương trình
Ngắt GPIO, ngắt timer, cạnh lên/xuống, mức logic, ISR, latency, debounce và giao tiếp an toàn giữa ISR với chương trình chính. Phân biệt interrupt với polling và việc lấy mẫu liên tục.

## Chương 12 — Touch: cảm nhận điện dung bằng ESP32
Nguyên lý cảm biến điện dung tích hợp, điện cực, baseline, nhiễu, ngưỡng và hành vi khi chạm; sử dụng API touch trên SoC có hỗ trợ. Liên hệ với GPIO thông thường mà không biến chương thành giáo trình cảm biến.

---

# Phần III — Wires, Bits & Buses
*Các thiết bị trao đổi dữ liệu như thế nào.*

## Chương 13 — UART: giao tiếp nối tiếp không cần clock chung
Baud rate, khung truyền, TX/RX, Serial và HardwareSerial, bộ đệm, gửi/nhận byte, đóng khung thông điệp và giao tiếp giữa hai ESP32. Phân biệt UART vật lý với cổng Serial qua USB.

## Chương 14 — I²C: nhiều thiết bị trên hai đường tín hiệu
Open-drain, pull-up, SDA/SCL, địa chỉ, half-duplex, START/STOP, ACK/NACK, controller/target và transaction qua `Wire`. Ví dụ giao tiếp trực tiếp và thiết bị giả lập với giao diện thanh ghi hoặc command có đặc tả rõ ràng.

## Chương 15 — SPI: truyền dữ liệu theo nhịp clock
SCK, MOSI, MISO, CS, SPI mode, bit order, frequency, transaction và chia sẻ bus qua `SPI`. Đối chiếu khả năng full-duplex của SPI thông thường với SDA dùng chung hai chiều của I²C; minh họa đọc/ghi thiết bị ở cấp byte.

## Chương 16 — I²S: dòng mẫu số theo thời gian thực
Clock, word select, data, sample rate, bit depth, channel và các định dạng I²S thiết yếu. Truyền/nhận dòng mẫu số qua API sẵn có của framework; chỉ dùng phần âm thanh cần để minh họa ngoại vi, không dạy xử lý audio chuyên sâu.

## Chương 17 — USB: cổng lập trình và giao tiếp native
Phân biệt USB-to-UART bridge, USB Serial/JTAG và USB OTG. Sử dụng khả năng USB phù hợp của Classic, S3 và C3, tập trung vào upload, Serial và giao tiếp native cơ bản; USB class chuyên biệt và ứng dụng HID để Volume II.

---

# Phần IV — Hardware Engines
*Giao việc đo xung và xử lý tín hiệu cho ngoại vi chuyên dụng.*

## Chương 18 — RMT: phát và thu chuỗi xung
Biểu diễn tín hiệu bằng độ dài xung, độ phân giải thời gian, gửi/nhận waveform và cách RMT giảm gánh nặng CPU. Ví dụ tạo và phân tích một giao thức xung đơn giản, không cần thư viện cho module cụ thể.

## Chương 19 — PCNT: đếm xung bằng phần cứng
Đếm sự kiện, cạnh xung, chiều đếm, lọc glitch, giới hạn bộ đếm và đo tần số hoặc encoder. Sử dụng API phù hợp nếu có; chỉ tiếp cận driver cấp thấp tối thiểu cần thiết khi Arduino chưa có lớp API tương ứng.

## Chương 20 — MCPWM: điều khiển xung cho hệ thống công suất
Phân biệt PWM thông thường với yêu cầu điều khiển công suất: đồng bộ xung, cặp tín hiệu, dead time và phản hồi lỗi. Giải thích MCPWM trên SoC hỗ trợ ở mức API tối thiểu; không mở rộng sang thiết kế biến tần hoặc driver động cơ công suất.

## Chương 21 — TWAI/CAN: nhiều thiết bị trên một bus có phân xử
Frame, identifier, arbitration, lỗi truyền, transceiver và điện trở kết thúc bus. Gửi/nhận frame đơn giản trên phần cứng và API hỗ trợ; không dạy toàn bộ CAN stack hoặc các giao thức ứng dụng chuyên ngành.

---

# Phần V — Think Like an Operating System
*FreeRTOS và tư duy lập trình hệ thống.*

## Chương 22 — Task, scheduler và CPU core
Task, priority, ready/running/blocked, scheduler, delay/yield và mô hình single-core/multi-core. Hiểu mối quan hệ giữa Arduino `loop()` với FreeRTOS và khi nào cần tạo task mới.

## Chương 23 — Shared state, mutex và semaphore
Race condition, tài nguyên dùng chung, vùng tới hạn, mutex, semaphore, deadlock và quyền sở hữu dữ liệu. Xây dựng cách chia sẻ tài nguyên an toàn giữa các task và ISR theo đúng ngữ cảnh API.

## Chương 24 — Queue, notification và event-driven firmware
Truyền dữ liệu, tín hiệu và sự kiện giữa các task; queue, task notification, event group và backpressure ở mức cần dùng. Chuyển từ vòng lặp thăm dò sang firmware phản ứng theo sự kiện.

## Chương 25 — Stack, heap và vòng đời của task
Stack riêng từng task, heap dùng chung, cấp phát bộ nhớ, vòng đời dữ liệu, fragmentation, ưu tiên và lỗi cạn tài nguyên. Đo stack/heap, phân tích tác động của chạy nhiều task và tránh giả định mọi ESP32 đều có hai core.

---

# Phần VI — From Radio to Network
*Kết nối không dây và lập trình mạng có thể chuyển giao giữa các nền tảng.*

## Chương 26 — Wi-Fi: từ sóng vô tuyến đến địa chỉ IP
Station, Access Point, kết nối/mất kết nối, DHCP, IP, subnet, gateway và DNS ở mức cần cho firmware. Dùng Wi-Fi API để kết nối mạng, tạo AP và phục hồi kết nối theo sự kiện.

## Chương 27 — TCP và UDP qua Arduino Network API
Client/server, endpoint, port, stream và datagram; khác biệt về ranh giới thông điệp, độ tin cậy và cách xử lý dữ liệu. Viết chương trình TCP/UDP trực tiếp bằng API mạng của Arduino trước khi xuống socket cấp hệ thống.

## Chương 28 — BSD sockets: một mô hình, ba nền tảng
`socket`, `bind`, `listen`, `accept`, `connect`, `send`/`recv`, `sendto`/`recvfrom` và đóng socket. Ánh xạ cùng mô hình tư duy sang Winsock2 (Windows), POSIX sockets (Linux) và lwIP sockets (ESP32), nêu rõ các khác biệt có ý nghĩa.

## Chương 29 — Non-blocking sockets và nhiều kết nối đồng thời
Blocking/non-blocking, timeout, partial read/write, `select()`, xử lý nhiều client và vòng đời socket. Tổ chức giao thức ứng dụng đơn giản trên stream/datagram mà không giả định mỗi lần nhận tương ứng một thông điệp.

## Chương 30 — HTTP, TLS và kết nối tới dịch vụ mạng
Từ TCP stream đến HTTP request/response, header, body, HTTP client và kết nối TLS qua API có sẵn. Hiểu chứng chỉ, kiểm tra máy chủ, thời gian hệ thống và timeout ở mức đủ để xây dựng client an toàn; không triển khai web UI phức tạp.

## Chương 31 — ESP-NOW: giao tiếp trực tiếp giữa các ESP32
Peer, MAC address, kênh vô tuyến, gửi/nhận gói dữ liệu, callback, giới hạn payload và đồng tồn tại với Wi-Fi. Thực hiện trao đổi dữ liệu đơn giản giữa hai board, xử lý mất gói ở tầng ứng dụng khi cần.

## Chương 32 — Bluetooth Classic: một đường Serial không dây
Khác biệt giữa Bluetooth Classic và BLE; discovery, pairing, kết nối và SPP/Bluetooth Serial trên ESP32 Classic. Giao tiếp dữ liệu như một stream và nêu rõ giới hạn hỗ trợ của các SoC mục tiêu.

## Chương 33 — BLE: quảng bá, kết nối và GATT
Advertising, scanning, central/peripheral, GATT client/server, service, characteristic, read/write, notification và indication. Thiết kế một dịch vụ BLE tối thiểu với đặc tả dữ liệu riêng; không đi sâu các profile ứng dụng chuyên biệt.

---

# Phần VII — Firmware That Survives
*Biến chương trình chạy được thành firmware đáng tin cậy.*

## Chương 34 — Lưu trạng thái: Preferences và bộ nhớ không mất điện
NVS, Preferences, key/value, tính bền vững của dữ liệu, ghi Flash có chủ đích và giới hạn số lần ghi. Giới thiệu filesystem nội bộ bằng API có sẵn khi cần lưu dữ liệu dạng tệp; không đi sâu module lưu trữ ngoài.

## Chương 35 — Partition và cập nhật firmware
Bố cục vùng Flash, firmware image, partition table, dung lượng ứng dụng và quy trình cập nhật OTA. Giải thích các điều kiện an toàn, lỗi cập nhật và khôi phục, dùng cấu hình sẵn có thay vì tạo pipeline phức tạp.

## Chương 36 — Sleep, wake-up và quản lý năng lượng
Active, modem sleep, light sleep, deep sleep, nguồn wake-up và trạng thái được giữ lại. Đo/ước lượng mức tiêu thụ, phân biệt công suất chip với công suất cả dev board, và thiết kế chu kỳ hoạt động–ngủ.

## Chương 37 — Debugging: từ Serial log đến crash dump
Log, reset reason, watchdog, exception, backtrace, monitor filter, JTAG và profiling ở mức thiết thực. Lần theo lỗi phần cứng, cấu hình, bộ nhớ, timing hoặc concurrency bằng dấu hiệu quan sát được thay vì đoán mò.

## Chương 38 — Một firmware hoàn chỉnh: nối các mảnh lại với nhau
Ví dụ tích hợp các API đã học trong một hệ thống vừa sức: đo đầu vào, xử lý theo sự kiện, chia sẻ dữ liệu, điều khiển đầu ra, giao tiếp mạng và phục hồi lỗi. Tập trung vào kiến trúc, vòng đời tài nguyên và khả năng bảo trì; không đòi hỏi thư viện bên thứ ba hoặc repo đi kèm.

---

# Phụ lục

## Phụ lục A — API reference
Chỉ mục tra cứu các API đã xuất hiện trong sách: chữ ký cần thiết, chức năng, giá trị trả về, điều kiện sử dụng và số chương tương ứng.

## Phụ lục B — Capability matrix và bản đồ chân tra nhanh
Ma trận ngoại vi theo ESP32 Classic/S3/C3 và bảng đối chiếu nhanh bốn board. Dẫn chiếu hồ sơ và pinout đầy đủ tại Chương 02 thay vì in lại toàn bộ cấu hình.

## Phụ lục C — Những pattern C/C++ và FreeRTOS dùng lại
Các snippet ngắn, tự chứa, có thể đọc và chép trực tiếp: xử lý thời gian tràn, state machine, framing dữ liệu, ring buffer, đồng bộ và kiểm tra lỗi.

## Phụ lục D — Troubleshooting reference
Tra cứu theo triệu chứng: không nạp được firmware, reset lặp, sai pin, sai logic level, ADC bất thường, bus không phản hồi, hết bộ nhớ, lỗi kết nối và watchdog.

## Phụ lục E — Thuật ngữ, phiên bản và nguồn tham khảo
Thuật ngữ kỹ thuật, định danh framework/toolchain đã khóa, tài liệu chính thức và nguồn cho những ví dụ hoặc câu chuyện thực tế. Không đưa báo cáo build, quy trình AI hay disclaimer nội bộ vào sách.

# Chỉ mục kỹ thuật (Index)
Tra cứu theo tên API, keyword, giao thức, ngoại vi, lỗi, board và chủ đề; có số trang ở bản in cuối cùng.

---

**Quy mô đề xuất:** 7 phần, 39 chương (00–38), 5 phụ lục (A–E), chỉ mục kỹ thuật. Các chương ngoại vi nâng cao không có Arduino API phù hợp có phạm vi chủ đích hẹp; kiểm tra khả năng SoC và API của phiên bản đã khóa trước khi viết. Không chia thêm mục con ở giai đoạn này. Số chương không phải một giới hạn bắt buộc cho các lần chỉnh cấu trúc tiếp theo.
