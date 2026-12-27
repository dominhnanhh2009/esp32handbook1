# Chương 13 — UART: giao tiếp nối tiếp không cần clock chung

![Cổng nối tiếp DE-9 với biểu tượng 10101 kinh điển trên khung máy tính](images/13-01-serial-port-de9.jpg)

*Hình 13.1 — Cổng nối tiếp DE-9 trên máy tính để bàn kèm biểu tượng `|O|O|` (10101) đặc trưng của đường truyền nối tiếp từng bit. Ảnh của Duncan Lithgow, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Serial_port.jpg), Public Domain.*

---

## 13.1. Mở chuyện — Tiếp mạch Chương 06: Nói chuyện nối tiếp không cần dây clock

Ở cuối Phần II, ta đã làm chủ cách ESP32 tự cảm nhận và điều khiển thế giới xung quanh qua từng chân riêng lẻ — từ bật tắt mức logic, đo điện áp, phát xung PWM/DAC, giữ nhịp bằng hardware timer cho đến bắt ngắt và cảm ứng chạm. Bắt đầu từ **Phần III (*Wires, Bits & Buses*)**, bài toán đổi sang một câu hỏi lớn hơn: **làm thế nào để hai con chip trao đổi cả một câu chuyện đầy đủ thông tin qua chỉ vài sợi dây đồng?**

Nếu bạn còn nhớ thí nghiệm ở mục `06.8` (Chương 06), ta từng thử nối hai ESP32 bằng hai sợi dây GPIO để gửi bốn bit `1 0 0 1` bằng kỹ thuật *bit-banging*. Thí nghiệm ấy ngay lập tức phơi bày hai điểm yếu chí tử của việc để CPU tự canh bit bằng phần mềm:

1. **Giữa hai bit `0` liền nhau không hề có cạnh tín hiệu nào** để đếm — bên nhận chỉ còn cách nhìn đồng hồ nội bộ để tự chia ô thời gian.
2. **Chỉ cần CPU bận vài chục microgiây, hoặc đồng hồ ở một đầu trôi nhẹ** (như câu chuyện mini UART của Raspberry Pi 3 khi lõi VPU đổi xung nhịp), điểm lấy mẫu sẽ trượt sang ô bit kế tiếp và toàn bộ ký tự biến thành rác.

Để thoát khỏi cảnh CPU phải nín thở đếm từng microgiây, hầu hết vi điều khiển hiện đại tích hợp sẵn một khối ngoại vi phần cứng chuyên gánh trọn công việc đó: **UART** (*Universal Asynchronous Receiver/Transmitter*).

Đúng như tên gọi, UART là giao tiếp nối tiếp **bất đồng bộ** (*asynchronous*) — hai thiết bị **không cần kéo thêm sợi dây clock chung**. Chỉ với hai đường tín hiệu độc lập (`TX` phát, `RX` nhận) nối chéo nhau cùng một dây `GND` chung, hai đầu có thể **vừa gửi vừa nhận cùng lúc (*full-duplex*)**.

Trước khi đi sâu vào UART, hãy đặt nó cạnh hai bus nối tiếp kế tiếp của Phần III để thấy rõ vị trí của từng công nghệ:

| Giao thức | Số dây tín hiệu chính | Dây clock chung? | Chiều truyền | Topology điển hình | Học ở đâu? |
|---|---|---|---|---|---|
| **UART** | 2 (`TX`, `RX`) | Không | **Full-duplex** (2 chiều độc lập) | **1-với-1** (điểm tới điểm) | Chương này |
| **I²C** | 2 (`SDA`, `SCL`) | Có (`SCL`) | Half-duplex (dùng chung `SDA`) | 1 controller – nhiều target (có địa chỉ) | Chương 14 |
| **SPI** | 3 + CS (`MOSI`, `MISO`, `SCK`, `CS`) | Có (`SCK`) | **Full-duplex** (thông thường) | 1 controller – nhiều target (chọn bằng chân `CS`) | Chương 15 |

Phần đầu tiên cần giải mã cho lời hẹn ở Chương 06 rất cụ thể: **không có dây clock chung, làm sao bên nhận biết bit đầu tiên của một ký tự bắt đầu ở chính xác thời điểm nào?**

---

## 13.2. Bên trong một khung truyền UART: Start bit, dữ liệu, Parity, Stop bit và Baud rate

### Tự tái đồng bộ trên từng byte

Mấu chốt của UART nằm ở một quy ước đơn giản nhưng sắc sảo: **khi không truyền gì (*idle*), đường dây luôn giữ ở mức `HIGH` (`1`)**.

Mỗi khi bên phát muốn gửi đi một byte — chẳng hạn ký tự `'A'` (mã ASCII `0x41` = `0100 0001₂`) — khối UART phần cứng không thả thẳng 8 bit dữ liệu lên dây, mà gói chúng trong một **khung truyền (*frame*)** tiêu chuẩn gọi là **`8N1`** (*8 data bits, No parity, 1 stop bit*):

![Khung truyền UART 8N1 gửi ký tự 'A' (0x41) với Start bit, 8 bit dữ liệu LSB trước và Stop bit](images/13-02-uart-frame-8n1.svg)

*Hình 13.2 — Khung truyền UART `8N1` gửi ký tự `'A'` (`0x41`). Cạnh xuống của Start bit đóng vai trò còi báo mốc `t = 0` cho mỗi byte; 8 bit dữ liệu đi theo thứ tự LSB trước (`D0` → `D7`), và Stop bit đưa đường dây về `HIGH`.*

Hãy lần theo đúng 4 thành phần trên Hình 13.2:

1. **Start bit (`0`, kéo xuống `LOW` đúng 1 ô bit):** Vì đường dây lúc rảnh luôn ở `HIGH`, cạnh xuống **`HIGH → LOW`** là tín hiệu không thể nhầm lẫn rằng một byte mới vừa bắt đầu. Ngay tại cạnh xuống này, bộ thu phần cứng **đặt lại bộ đếm thời gian về `0`**, rồi đợi đúng `0,5` ô bit để kiểm tra giữa Start bit, sau đó cứ mỗi `1,0` ô bit lại lấy mẫu đúng tại **chính giữa từng ô bit** (thường thông qua lấy mẫu quá tần số *oversampling* `16×` để chống nhiễu cạnh).
2. **8 bit dữ liệu (`D0` đến `D7`, gửi LSB trước):** Bit có trọng số thấp nhất (**LSB — `D0`**) luôn đi ra dây đầu tiên, còn bit cao nhất (**MSB — `D7`**) đi cuối cùng. Với `'A'` (`0x41` = `0100 0001₂`), chuỗi mức điện áp xuất hiện lần lượt trên dây là `1, 0, 0, 0, 0, 0, 1, 0`.
3. **Parity bit (tùy chọn — trong `8N1` là `N`, không dùng):** Nếu chọn chẵn (`E`, ví dụ `SERIAL_8E1`) hoặc lẻ (`O`, `SERIAL_8O1`), phần cứng chèn thêm 1 bit sao cho tổng số bit `1` là chẵn hoặc lẻ. Parity đơn chỉ phát hiện được lỗi lẻ bit (1, 3 bit bị lật) và dễ lọt khi nhiễu làm lật 2 bit cùng lúc, nên trong thực tế hiện đại đa số thiết bị dùng `8N1` và kiểm lỗi ở tầng gói tin bằng checksum hoặc CRC.
4. **Stop bit (`1`, kéo lên `HIGH` tối thiểu 1 ô bit):** Nhiệm vụ của Stop bit không chỉ là "dấu chấm hết câu". Quan trọng hơn, nó **bắt buộc đường dây quay về `HIGH`** để bảo đảm byte kế tiếp — ngay cả khi được gửi liền tù tì không nghỉ — vẫn có một cạnh xuống `HIGH → LOW` mới để tái đồng bộ. Nếu tại tâm ô Stop bit mà bộ thu vẫn đo thấy `LOW`, phần cứng lập tức ghi nhận **Framing Error** (lỗi khung).

### Baud rate, băng thông thực và ngân sách sai số

**Baud rate** là số ký hiệu (ở UART nhị phân chính là số bit) truyền đi mỗi giây. Với `115 200 baud`, độ rộng mỗi ô bit là:

$$T_{\text{bit}} = \frac{1}{115\,200\text{ bit/s}} \approx 8,68\ \mu\text{s}$$

Vì mỗi byte hữu ích (`8 bit`) trong khung `8N1` luôn phải cõng thêm **2 bit khung** (1 Start + 1 Stop = **20% overhead**), tốc độ truyền dữ liệu ròng tối đa ở `115 200 baud` chỉ là:

$$\frac{115\,200\text{ bit/s}}{10\text{ bit/byte}} = 11\,520\text{ byte/giây} \approx 11,5\text{ byte/ms}$$

Đây là con số cực kỳ hữu ích khi tính độ trễ và kích thước bộ đệm ở mục `13.4`: gửi một chuỗi log `115 ký tự` ở `115 200 baud` sẽ mất đúng **`10 ms`** trên đường dây vật lý!

Và đây cũng là lời giải thích đầy đủ cho câu hỏi ở **Chương 03**: **vì sao hai đầu UART phải đặt khớp baud rate (và `Serial.begin()` phải khớp `monitor_speed`)?**

![So sánh lấy mẫu khi khớp baud và khi lệch baud vượt ngưỡng trong khung 10 bit](images/13-03-baud-drift-sampling.svg)

*Hình 13.3 — Khi hai đồng hồ lệch nhau `+7%`, điểm lấy mẫu trôi dần khỏi tâm ô bit sau mỗi bước và đến bit `D6`, `D7` đã trượt hẳn sang ô bit kế tiếp.*

Bởi vì đồng hồ thu chỉ được tái đồng bộ một lần ở cạnh xuống Start bit, mọi sai số tần số giữa đồng hồ phát và đồng hồ thu sẽ **cộng dồn** qua cả 10 bit. Muốn điểm lấy mẫu tại tâm Stop bit (vị trí `9,5` ô bit tính từ cạnh xuống Start) không trượt quá nửa ô bit (`±0,5` ô bit) sang biên chuyển trạng thái, tổng sai số của cả hai phía không được vượt quá:

$$\frac{0,5}{9,5} \approx \pm 5,2\%$$

Trừ đi độ méo cạnh của đường dây và độ phân giải oversampling, giới hạn an toàn trong thực tế kỹ thuật là **mỗi bên lệch không quá `±2%`**. Đó cũng là lý do **khung UART buộc phải ngắn (chỉ 5–8 bit dữ liệu)** thay vì gửi liền 64 hay 1000 bit không nghỉ: khung càng dài, sai số đồng hồ càng tích lũy lớn đến mức không thể giữ mẫu nằm trong ô bit. Khi bạn cấu hình board chạy `115 200 baud` nhưng mở Serial Monitor ở `9 600 baud`, bộ thu đọc lệch hẳn 12 lần — mọi byte biến thành chuỗi ký tự rác kiểu `⸮x⸮⸮` kèm hàng loạt Framing Error.

---

## 13.3. Phần cứng UART trên bốn board ESP32: chip cầu nối USB-UART, `Serial`, `HardwareSerial` và GPIO Matrix

Đến đây, ta giải quyết dứt điểm chuỗi câu hỏi xuyên suốt từ **Chương 00**, **Chương 03**, **Chương 05** và **Chương 09**: chip cầu nối USB-to-UART thực sự làm gì, `monitor_speed` cấu hình cho con chip nào, cái tên `Serial` trỏ đi đâu trên bốn board mục tiêu, và làm sao đổi chân TX/RX bằng code mà không phá hỏng DAC hay cổng USB?

### 1. Chip cầu nối USB-to-UART, `monitor_speed` và `Serial.begin()` — ai chỉnh tốc độ cho bộ UART nào?

Máy tính hiện đại gần như không còn cổng nối tiếp vật lý mà chỉ có **USB**; trong khi **ESP32 Classic** không có bộ điều khiển USB tích hợp. Vì thế, trên mặt PCB của các dev board như **ESP32 Classic 30P** hay **ESP32-S3 DevKit N16R8** (cổng USB bên phải), nhà sản xuất hàn thêm một con **IC cầu nối USB-to-UART** (*USB-to-UART bridge*) — phổ biến nhất là **WCH CH340C/G**, **Silicon Labs CP2102** hoặc **FTDI FT232RL**.

![Cận cảnh hai chip cầu nối USB-to-UART WCH CH340C và Silicon Labs CP2102 trên hai board ESP32 Classic](images/13-04-usb-uart-bridge-chips.jpg)

*Hình 13.4 — Cận cảnh hai chip cầu nối USB-to-UART ngay cạnh cổng USB trên hai board ESP32 Classic của tác giả: **WCH CH340C** dạng 16 chân (trái) và **Silicon Labs CP2102** dạng QFN vuông 28 chân (phải).*

Một con chip cầu nối như CH340C hay CP2102 thực chất chứa **hai vùng phần cứng chuyển đổi qua lại cho nhau**:
- **Đầu USB (phía hướng về máy tính):** giao tiếp USB theo **giao thức riêng của hãng chip (*vendor-specific*)** — không theo chuẩn USB CDC-ACM mặc định. Đó chính là lý do **mỗi khi sang một máy tính mới, bạn thường phải cài đúng driver của hãng cầu nối** (driver WCH cho CH340, driver Silicon Labs cho CP2102, hay FTDI cho FT232RL): driver trên hệ điều hành đóng vai trò phiên dịch, biến cổng COM ảo (`COM3`, `/dev/ttyUSB0`...) và các lệnh cài đặt `baud rate` / `8N1` / `DTR-RTS` từ Serial Monitor thành các gói điều khiển đúng giao thức mà con chip cầu nối hiểu được.
- **Bộ UART nội (phía hướng về ESP32):** là một bộ UART phần cứng thực thụ chạy mức logic `3,3 V`, nối chéo `TX ↔ RX` qua hai mạch đồng siêu ngắn ngay trên PCB tới chân **`UART0`** của ESP32 (đồng thời điều khiển luôn hai đường `DTR`/`RTS` cho mạch tự động nạp firmware đã học ở Chương 01).

Hiểu đúng cấu trúc "hai con chip, hai bộ UART" này sẽ giúp bạn phân biệt rạch ròi ai đang điều khiển cái gì khi mở Serial Monitor:

![So sánh đường USB-to-UART Bridge và Native USB CDC trên bốn board ESP32](images/13-05-bridge-vs-native-usb-uart.svg)

*Hình 13.5 — (A) Trên đường cầu nối bridge, driver CH340/CP2102 trên máy tính gửi lệnh theo giao thức USB riêng của hãng chip xuống **đầu USB** (trái) để cài đặt tốc độ `monitor_speed` cho **UART nội** (phải) của chip cầu nối, còn `Serial.begin()` chỉnh **UART0 của ESP32**; lệch baud xảy ra ngay trên hai mạch đồng `TX/RX` giữa hai chip. (B) Trên đường native USB CDC, giao tiếp dùng chuẩn USB CDC-ACM có sẵn driver trong hệ điều hành, không có cả chip cầu nối lẫn UART0.*

- **Với ESP32 Classic 30P và ESP32-S3 DevKit N16R8 (`-DARDUINO_USB_CDC_ON_BOOT=0`):**
  - `Serial` chính là **`Serial0`** — điều khiển **UART0 nội của ESP32** (`GPIO1/3` trên Classic, `GPIO43/44` trên S3 DevKit).
  - Tham số **`monitor_speed`** trong `platformio.ini` do **máy tính** gửi qua USB xuống để đặt tốc độ cho **bộ UART bên trong chip cầu nối `CH340`/`CP2102`** — máy tính **không** chạm tới thanh ghi của ESP32.
  - Lệnh **`Serial.begin(115200)`** trong firmware đặt tốc độ cho **bộ `UART0` bên trong ESP32**.
  - Vì vậy, nếu `monitor_speed` khác với `Serial.begin()`, **hai bộ UART bị lệch tốc độ với nhau chính là bộ UART của chip cầu nối (`CH340`/`CP2102`) và bộ `UART0` của ESP32** ngay trên cùng một bảng mạch PCB! Chip cầu nối lấy mẫu sai các khung bit từ ESP32 rồi đóng gói đúng đống byte rác đó gửi qua USB lên màn hình máy tính.
- **Với ESP32-S3 SuperMini N4R2 và ESP32-C3 SuperMini (`-DARDUINO_USB_CDC_ON_BOOT=1`, `-DARDUINO_USB_MODE=1`):**
  - `Serial` trỏ sang khối phần cứng **USB Serial/JTAG (`HWCDC`)** tích hợp ngay trong silicon của S3/C3, nối thẳng hai đường vi sai USB `D−/D+` lên máy tính.
  - Đường này **không có chip cầu nối CH340/CP2102 và cũng không đi qua `UART0` của ESP32**. Vì tuân theo chuẩn lớp **USB CDC-ACM** tiêu chuẩn nên Windows 10/11, Linux và macOS tự nhận cổng COM ngay bằng driver có sẵn của hệ điều hành (không cần cài driver hãng rời như CH340/CP2102). Hai bên trao đổi thẳng các gói USB mà không phát khung Start/Stop trên dây UART, nên **việc đổi `monitor_speed` giữa `9600` và `115200` không gây lệch baud hay ra chữ rác** như đường bridge. *(Cơ chế USB Serial/JTAG và USB OTG sẽ được mổ xẻ đầy đủ ở **Chương 17 — USB**.)*
  - Trong khi đó, đối tượng **`Serial0`** vẫn tồn tại độc lập để điều khiển **UART0 vật lý** (`GPIO43/44` trên S3 SuperMini, `GPIO21/20` trên C3 SuperMini) khi bạn muốn dùng thêm cổng UART.

### 2. Tại sao Chương 13 chọn `Serial1` (không dùng `Serial2`) cho thiết bị ngoài?

![Bản đồ UART, đường Serial và cặp chân Serial1 an toàn trên 4 board mục tiêu](images/13-06-boards-uart-map.svg)

*Hình 13.6 — Bản đồ số bộ UART, đường đi của `Serial`, các bẫy chân mặc định trong `arduino-esp32 3.3.12` và cặp chân `Serial1` an toàn thống nhất của Chương 13 trên bốn board mục tiêu.*

Đối chiếu macro phần cứng `SOC_UART_NUM` trong `arduino-esp32 3.3.12`:

- **ESP32 Classic** và **ESP32-S3** có **3 bộ UART vật lý** (`UART0`, `UART1`, `UART2` → có `Serial0`, `Serial1`, `Serial2`).
- **ESP32-C3** chỉ có **2 bộ UART vật lý** (`UART0`, `UART1` → chỉ có `Serial0` và `Serial1`, **không có `Serial2`**; gọi `Serial2` trên C3 sẽ lỗi biên dịch!).

Vì `Serial` đã dành riêng để in thông tin và nhận lệnh từ máy tính, **`Serial1` là cổng UART phần cứng phụ duy nhất có mặt trên cả bốn board mục tiêu**. Chọn `Serial1` làm chiến lược mặc định giúp mã nguồn chuyển qua lại giữa Classic, S3 DevKit, S3 SuperMini và C3 SuperMini mà chỉ cần đổi đúng hai hằng số chân `RX1_PIN` và `TX1_PIN`.

### 3. Định tuyến qua GPIO Matrix và ba bẫy chân mặc định của `3.3.12`

Nhờ **GPIO Matrix** đã học ở Chương 00 (`00.4`), các tín hiệu `TX` và `RX` của bất kỳ bộ UART phần cứng nào trên ESP32 đều có thể định tuyến lại sang gần như mọi GPIO rảnh (chỉ trừ chân *input-only* `GPIO34–39` trên Classic không thể làm `TX`).

Nhưng đừng bao giờ gọi `Serial1.begin(115200)` hay `Serial2.begin(115200)` mà **bỏ trống tham số chân**! Khi bỏ trống, `arduino-esp32 3.3.12` tự nạp bảng chân mặc định của *board variant* (đã liệt kê ở bảng tra cứu UART mục `02.8`, Chương 02) và kéo theo **ba cái bẫy thực tế cực kỳ hay gặp**:

1. **Bẫy Classic đụng DAC (như đã lưu ý ở Chương 09):** Trên `esp32dev`, mặc định `UART1 RX = GPIO26` (`DAC2`) và `UART2 TX = GPIO25` (`DAC1`). Vì `begin()` tự động đăng ký chân qua trình quản lý ngoại vi `periman` (`perimanClearPinBus`), gọi `Serial1.begin(115200)` hoặc `Serial2.begin(115200)` không chỉ định chân sẽ **tước quyền DAC khỏi `GPIO25/26`** — đồng thời cũng **không hề khớp** với cặp chân in nhãn `RX2 = 16 / TX2 = 17` trên board Classic 30P!
2. **Bẫy S3 đụng native USB & pad mặt sau:** Trên `esp32s3`, mặc định `UART2 = GPIO20/19` trùng thẳng hai đường **native USB `D+/D−`** (gọi `Serial2.begin(115200)` thiếu chân sẽ làm rớt kết nối USB ngay lập tức); còn mặc định `UART1 = GPIO16/15` trên S3 SuperMini lại nằm ở các solder pad mặt sau PCB.
3. **Bẫy C3 đụng native USB:** Trên `esp32c3`, mặc định `UART1 = GPIO19/18` trùng thẳng hai đường **native USB `D+/D−`**. Mở `Serial1.begin(115200)` thiếu chân trên C3 SuperMini sẽ ngắt luôn cổng `Serial` đang nối với máy tính!

**Quy tắc vàng cho mọi cổng UART phụ trên ESP32:** luôn chỉ định rõ cả bốn tham số khi khởi tạo:

```cpp
// API snippet — định tuyến rõ chân RX/TX qua GPIO Matrix (tránh mọi bẫy chân mặc định)
Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN);
```

Bảng cặp chân `Serial1` an toàn dùng thống nhất cho toàn bộ ví dụ của Chương 13 (tất cả đều nằm trên header mặt trước, không phải strapping pin, không đụng USB, DAC, PSRAM hay `LED_PIN` của các chương trước):

| Board mục tiêu (Chương 02) | `Serial` (về máy tính) | `RX1_PIN` (`Serial1`) | `TX1_PIN` (`Serial1`) | `LED_PIN` (Ví dụ 2) | Ghi chú tránh xung đột |
|---|---|---:|---:|---:|---|
| **ESP32 Classic 30P** | `UART0` (`GPIO1/3`, bridge) | `16` | `17` | `23` | Khớp nhãn `RX2/TX2` trên PCB; né sạch `DAC1/2` (`25/26`) |
| **ESP32-S3 DevKit N16R8** | `UART0` (`GPIO43/44`, bridge) | `1` | `2` | `4` | Đồng nhất với S3 SuperMini; né USB (`19/20`), PSRAM (`35–37`) |
| **ESP32-S3 SuperMini N4R2** | `HWCDC` (native USB) | `1` | `2` | `4` | Trên header mặt trước (khớp ví dụ ở mục `02.6`) |
| **ESP32-C3 SuperMini** | `HWCDC` (native USB) | `5` | `6` | `3` | Trên header; né strapping (`2, 8, 9`), USB (`18/19`), `UART0` (`20/21`) |

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — TRƯỚC KHI NỐI DÂY UART**
>
> 1. **Đúng mức điện áp logic `3,3 V`:** UART trên chân GPIO của ESP32 là **TTL/CMOS `3,3 V`**, không phải **RS-232 (`±12 V`)** và không chịu được tín hiệu `5 V` trực tiếp. Tuyệt đối không nối thẳng cổng DE-9 RS-232 của máy tính hay chân `TX` của board `5 V` (như Arduino Uno) vào chân `RX` ESP32 nếu chưa có IC chuyển đổi (`MAX3232` cho RS-232) hoặc mạch chia áp/chuyển mức logic.
> 2. **Luôn nối chéo `TX ↔ RX` và nối chung `GND`:** Chân `TX` của đầu này đi sang `RX` của đầu kia. **Không nối `TX` với `TX`** — cả hai đều là đầu ra *push-pull*; khi một bên kéo `HIGH` và bên kia kéo `LOW` sẽ gây ngắn mạch trực tiếp giữa hai tầng xuất.
> 3. **Khi nối hai ESP32 ở Ví dụ 2:** Hãy nạp xong firmware cho từng board khi chưa nối dây, tắt nguồn cả hai rồi mới cắm dây `GND` trước, sau đó mới cắm `TX ↔ RX`, cuối cùng mới cấp nguồn — tránh cấp điện ngược qua chân GPIO (xem mục `01.4` và `06.7`).

---

## 13.4. FIFO, Ring Buffer và hành vi thực thi của API

Trong `arduino-esp32 3.3.12`, lớp `HardwareSerial` nằm sẵn trong `#include <Arduino.h>` và bọc trực tiếp trên driver UART của `ESP-IDF 5.5.5`. Khi gọi một hàm `Serial1.write()` hay `Serial1.read()`, câu hỏi quan trọng nhất là: **ngay khi chương trình chạy xuống dòng kế tiếp, công việc nào đã xong và công việc nào vẫn đang diễn ra ở nền?**

![Kiến trúc 2 tầng bộ đệm RX và TX FIFO trong Arduino-ESP32 3.3.12](images/13-07-uart-buffers-flow.svg)

*Hình 13.7 — Đường đi của dữ liệu hai chiều trong `arduino-esp32 3.3.12`. Chiều nhận (RX) có 2 tầng đệm (FIFO `128 byte` + Ring Buffer `256 byte` mặc định); chiều phát (TX) mặc định không mở ring buffer (`_txBufferSize = 0`) mà đẩy thẳng vào Hardware TX FIFO `128 byte`.*

### Chiều nhận (RX): không chặn, nhưng đầy đệm sẽ mất byte âm thầm

Khi từng khung `8N1` chạy vào chân `RX`, bộ UART phần cứng tự giải mã và cất vào **Hardware RX FIFO (`128 byte`)**. Định kỳ (khi FIFO gần đầy hoặc đường dây rảnh), ngắt nội bộ của driver (ISR) tự móc các byte đó đổ lên **RX Ring Buffer trên RAM (`256 byte` mặc định)**. Chương trình của bạn trong `loop()` chỉ cần gọi hai hàm hoàn toàn **non-blocking**:

- `available()` — trả về số byte hiện đang nằm chờ trong RX Ring Buffer (`0` nếu chưa có).
- `read()` — lấy ra 1 byte đầu hàng đợi và **trả về ngay lập tức** (timeout `0`). Kiểu trả về là **`int`**: giá trị `0..255` nếu có dữ liệu, và **`-1`** nếu bộ đệm rỗng.
  - **Bẫy ép kiểu sớm:** Đừng gán thẳng `char c = Serial1.read();` hay `uint8_t b = Serial1.read();` khi chưa kiểm tra `available() > 0` hoặc `raw >= 0` — vì `-1` ép sang `uint8_t` biến thành `0xFF`, lẫn ngay vào dữ liệu hợp lệ!

**Điều gì xảy ra nếu `loop()` không quay lại đọc kịp?**
Ở `115 200 baud` (~`11,5 byte/ms`), RX Ring Buffer `256 byte` mặc định chỉ chứa được khoảng **`22 ms`** dữ liệu gửi dồn dập. Vì UART 2 dây không có dây báo bận (*flow control*), bên phát hoàn toàn không biết ESP32 đã đầy bộ nhớ và vẫn cứ phát tiếp. Lúc RX Ring Buffer chạm trần, **driver tạm ngưng nhận và các byte mới đến bị vứt bỏ âm thầm (*silent drop*)**. Khi `loop()` quay lại gọi `read()`, driver tự mở lại việc hứng byte mới — bạn không cần gọi lệnh reset tay nào — nhưng **một khúc dữ liệu ở giữa đã biến mất không một dòng báo lỗi**, làm vỡ dòng hoặc sai checksum.

Vì thế, với những thiết bị bắn từng đợt (*burst*) dài hơn `256 byte` (như chuỗi GPS NMEA, phản hồi modem AT hay JSON lớn), bạn cần hai việc: giữ `loop()` quay vòng nhanh và nới bộ đệm bằng **`setRxBufferSize(size)` trước khi gọi `begin()`**:

```cpp
// API snippet — nới bộ đệm RX lên 1024 byte (BẮT BUỘC gọi trước begin())
Serial1.setRxBufferSize(1024);
Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN);
```

Đối chiếu `HardwareSerial.cpp` trong `3.3.12`: nếu bạn lỡ gọi `setRxBufferSize()` **sau** `begin()`, hàm sẽ **trả về `0` và bỏ qua yêu cầu** (giữ nguyên `256 byte`). Ngoài ra, cỡ đệm hợp lệ tối thiểu là `129 byte` (`UART_HW_FIFO_LEN + 1`); truyền nhỏ hơn hoặc bằng `128` sẽ tự bị nâng lên `129`.

### Chiều phát (TX): phân biệt "ghi xong vào bộ đệm" với "phát xong thật ra chân `TX`"

Đối chiếu mã nguồn `HardwareSerial.cpp` của `3.3.12`, tham số `_txBufferSize` mặc định bằng **`0`**. Nghĩa là mặc định không có TX Ring Buffer trên RAM; khi bạn gọi `write()`, `print()`, `println()` hay `printf()`, dữ liệu được chép thẳng vào **Hardware TX FIFO (`128 byte`)**. Ở đây cần phân biệt thật rạch ròi hai khái niệm rất dễ trộn lẫn:

- **Ghi vào bộ đệm (`write()` / `print()`):**
  - Nếu số byte bạn ghi **nhỏ hơn hoặc bằng chỗ trống hiện còn trong TX FIFO**, hàm **trả về gần như tức thì** trong khi phần cứng tự phát từng bit ra chân `TX` ở nền.
  - Nếu bạn ghi **nhiều hơn chỗ trống hiện có** (ví dụ in liền một bảng dài `300 byte`), lời gọi `write()`/`print()` sẽ **chặn (*block*) `loop()`** — nhưng lưu ý: nó **chỉ chặn đủ lâu để nạp xong byte cuối cùng vào TX FIFO** (ví dụ với `300 byte`, nó chờ FIFO vơi bớt `172 byte` ≈ `15 ms` ở `115 200 baud` rồi trả về ngay). **Ngay cả khi `write()` đã bị block và vừa trả về xong, 128 byte cuối cùng vẫn đang nằm trong TX FIFO chứ chưa hề phát hết ra chân vật lý `TX`!**
  - Để kiểm tra trước xem còn bao nhiêu chỗ trống trong TX FIFO mà không bị chặn, hãy hỏi **`availableForWrite()`**.
- **Đợi phát thật ra chân vật lý (`flush()`):**
  - **`Serial1.flush()`** chặn vòng lặp cho tới khi phần cứng **đẩy sạch hoàn toàn TX FIFO lẫn thanh ghi dịch và phát xong tận Stop bit cuối cùng ra khỏi chân `TX`** (`uart_ll_is_tx_idle`). Bạn chỉ cần gọi `flush()` khi thực sự phải bảo đảm byte cuối cùng đã rời khỏi dây — ví dụ ngay trước khi gọi `end()`, đổi baud rate hay đưa chip vào chế độ ngủ (Chương 36).
  - **Bẫy hiểu nhầm phổ biến nhất của người mới:** Trong Arduino hiện đại và `arduino-esp32 3.3.12`, **`flush()` chỉ chờ phát xong chiều TX — hoàn toàn KHÔNG xóa bộ đệm nhận RX như cách nhiều người thường hiểu theo nghĩa đen của cái tên này!** Nếu muốn xả sạch byte rác cũ đang đọng trong RX trước khi bắt đầu phiên giao tiếp mới, hãy viết tường minh:

```cpp
// API snippet — xả sạch các byte cũ đang tồn trong RX buffer (không dùng flush())
while (Serial1.available() > 0) {
  Serial1.read();
}
```

### Thứ tự tham số của `begin()` và lựa chọn giữa các hàm `Stream` tiện ích với `LineReader`

Trước khi sang Ví dụ 1, hãy nhớ hai điểm rất dễ mất thời gian khi viết và debug:

1. **Thứ tự chân trong `begin()` là `(rxPin, txPin)` — `RX` đứng trước `TX`!** Trong khi bảng thông số và sơ đồ lại thường viết quen miệng là `TX / RX`. Lỡ đảo ngược `begin(115200, SERIAL_8N1, TX_PIN, RX_PIN)` sẽ khiến hai đầu nối thành `TX ↔ TX` và `RX ↔ RX` — im lặng tuyệt đối dù dây cắm ngoài đã đúng!
2. **Khi nào dùng hàm tiện ích sẵn có (`readStringUntil()`, `parseInt()`), khi nào dùng `LineReader`?**

Lớp `Stream` của Arduino có sẵn vài hàm tiện ích như `Serial1.readStringUntil('\n')` hay `Serial1.parseInt()`. Ưu điểm rõ ràng của chúng là **gọn 1 dòng, gõ ra dùng ngay** — hoàn toàn chấp nhận được cho một chương trình thử nhanh đơn nhiệm không cần làm việc gì khác song song. Tuy nhiên, trong firmware thực thụ có nhiều công việc chạy chung trong `loop()`, chúng mang theo hai đánh đổi đáng kể:

```cpp
// Counterexample — gọn cho bản thử nhanh đơn nhiệm, nhưng có rủi ro trong firmware chạy liên tục:
// 1) Mặc định Stream::setTimeout() là 1000 ms: nếu thiếu '\n' hoặc tuột dây giữa chừng,
//    hàm sẽ ĐÓNG BĂNG toàn bộ loop() trọn 1 giây (nút nhấn, cảm biến, đèn đều khựng).
// 2) Mỗi lần gọi đều cấp phát động đối tượng String trên bộ nhớ heap (dễ gây phân mảnh khi chạy dài ngày).
String cmd = Serial1.readStringUntil('\n');
```

Vì vậy, xuyên suốt cuốn sách ta ưu tiên cách làm vừa **ít API phải nhớ hơn** (chỉ dùng đúng `available()` + `read()`), vừa **không đụng tới heap** và **không bao giờ chặn `loop()`**: tự gói một `struct LineReader` khoảng 25 dòng dùng mảng tĩnh `char[]` ngay trong Ví dụ 1 dưới đây (có sẵn bản chép nhanh ở mục `13.9`).

---

## 13.5. Ví dụ 1 (1 board — Loopback): Tự kiểm chứng `Serial1` và bộ đọc dòng không chặn `LineReader`

Trước khi nối hai ESP32 với nhau (khi lỗi có thể nằm ở board A, board B, dây nối hay chênh lệch baud), một kỹ sư nhúng luôn làm một phép thử đơn giản chỉ cần **1 board và đúng 1 sợi dây jumper**: **Loopback** — nối thẳng chân `TX1` quay ngược về chân `RX1` trên chính board đó.

![Sơ đồ mạch Loopback 1 dây và cơ chế chống tràn dòng của LineReader](images/13-08-loopback-and-linereader.svg)

*Hình 13.8 — (A) Đấu tắt 1 dây `TX1 → RX1` để tự kiểm chứng định tuyến GPIO Matrix trên một board; (B) Cơ chế gom byte không chặn, bỏ `\r` và nuốt phần dư chống vỡ dòng kế tiếp của `LineReader`.*

### Thiết lập phần cứng và mục tiêu

- **Mạch:** Cắm 1 dây jumper nối **`TX1` sang `RX1`** của đúng board bạn đang dùng theo bảng ở mục `13.3` (Classic: `GPIO17 → GPIO16`; S3 DevKit / S3 SuperMini: `GPIO2 → GPIO1`; C3 SuperMini: `GPIO6 → GPIO5`).
- **Môi trường:** Dùng đúng `platformio.ini` của board tương ứng ở Chương 02 (`monitor_speed = 115200`). Trong Serial Monitor, gửi dòng kết thúc bằng `Newline` (`\n`) hoặc `Both NL & CR` (`\r\n`).
- **Mục tiêu:** Mọi dòng bạn gõ từ máy tính vào `Serial` sẽ được ESP32 phát ra chân `TX1` của `Serial1`, chạy qua sợi dây jumper quay lại chân `RX1`, được gom lại không chặn bằng `LineReader` rồi in trả lên Serial Monitor kèm chiều dài và trạng thái.

```cpp
// Complete example — Ví dụ 1: Loopback 1 board & bộ đọc dòng không chặn LineReader
// Dùng cấu hình platformio.ini của đúng board ở Chương 02 (monitor_speed = 115200).
#include <Arduino.h>
#include <cstddef>
#include <cstdint>
#include <cstring>

// ---- Chọn đúng 1 bộ chân Serial1 theo board của bạn (đối chiếu mục 13.3) ----
constexpr int RX1_PIN = 16;  // Classic: 16 | S3 DevKit & S3 Mini: 1 | C3 Mini: 5
constexpr int TX1_PIN = 17;  // Classic: 17 | S3 DevKit & S3 Mini: 2 | C3 Mini: 6

constexpr unsigned long UART_BAUD = 115200;

// Reusable snippet: bộ đọc dòng non-blocking, buffer tĩnh, tự bỏ '\r', chống tràn dòng.
// Hoạt động với cả HardwareSerial (Serial0/1/2) lẫn native USB HWCDC (Serial) qua lớp Stream.
template <size_t CAP>
struct LineReader {
  char buf[CAP] = {};
  size_t len = 0;
  bool overflow = false;

  // Trả về true khi gom xong 1 dòng hợp lệ (khác rỗng) kết thúc bằng '\n'.
  // Nếu dòng vượt quá CAP - 1 ký tự, nuốt trọn phần dư tới '\n' rồi báo *dropped = true.
  bool poll(Stream &port, bool *dropped = nullptr) {
    if (dropped != nullptr) {
      *dropped = false;
    }

    while (port.available() > 0) {
      int raw = port.read();
      if (raw < 0) {
        break;
      }
      char c = static_cast<char>(raw);
      if (c == '\r') {
        continue;  // Bỏ qua '\r' để xử lý đồng nhất cả "\r\n" lẫn "\n"
      }

      if (c == '\n') {
        if (overflow) {
          overflow = false;
          len = 0;
          if (dropped != nullptr) {
            *dropped = true;
          }
          return false;  // Hủy dòng tràn, trả sạch cho dòng kế tiếp
        }
        if (len == 0) {
          continue;  // Bỏ qua dòng trống
        }
        buf[len] = '\0';
        len = 0;
        return true;
      }

      if (overflow) {
        continue;  // Đang xả phần dư của dòng quá dài
      }
      if (len + 1 < CAP) {
        buf[len++] = c;
      } else {
        overflow = true;  // Chạm sức chứa buf[CAP - 1]
      }
    }
    return false;
  }
};

LineReader<64> pcReader;
LineReader<64> uartReader;

void setup() {
  Serial.begin(115200);
  delay(300);

  // Định tuyến rõ RX/TX qua GPIO Matrix (thứ tự luôn là RX trước, TX sau!)
  Serial1.begin(UART_BAUD, SERIAL_8N1, RX1_PIN, TX1_PIN);

  // Xả byte rác có thể xuất hiện lúc chân vừa chuyển chế độ
  while (Serial1.available() > 0) {
    Serial1.read();
  }

  Serial.println();
  Serial.printf("UART1 loopback san sang (RX=%d, TX=%d, %lu baud 8N1).\n",
                RX1_PIN, TX1_PIN, UART_BAUD);
  Serial.println("Go mot dong bat ky (toi da 63 ky tu) roi nhan Enter:");
}

void loop() {
  // 1. Đọc dòng từ máy tính (Serial) → đẩy sang chân TX1 của Serial1
  bool pcDropped = false;
  if (pcReader.poll(Serial, &pcDropped)) {
    Serial.printf("[PC -> TX1] \"%s\" (%u byte)\n",
                  pcReader.buf, static_cast<unsigned>(strlen(pcReader.buf)));
    Serial1.print(pcReader.buf);
    Serial1.write('\n');
  } else if (pcDropped) {
    Serial.println("[PC] Dong qua dai (> 63 ky tu) — da bo an toan.");
  }

  // 2. Hút dòng quay về qua chân RX1 của Serial1 → in đối chứng lên Serial
  bool uartDropped = false;
  if (uartReader.poll(Serial1, &uartDropped)) {
    Serial.printf("[RX1 -> PC] \"%s\" (%u byte) [OK]\n",
                  uartReader.buf, static_cast<unsigned>(strlen(uartReader.buf)));
  } else if (uartDropped) {
    Serial.println("[RX1] Dong nhan bi tran bo dem LineReader.");
  }
}
```

### Kết quả mong đợi và điểm đáng chú ý trong `LineReader`

Khi gõ `Hello ESP32` rồi nhấn Enter trên Serial Monitor, bạn sẽ thấy:

```text
UART1 loopback san sang (RX=16, TX=17, 115200 baud 8N1).
Go mot dong bat ky (toi da 63 ky tu) roi nhan Enter:
[PC -> TX1] "Hello ESP32" (11 byte)
[RX1 -> PC] "Hello ESP32" (11 byte) [OK]
```

Hãy thử hai phép kiểm chứng nhỏ ngay trên mạch:
- **Rút dây jumper nối `TX1 → RX1`:** Bạn vẫn thấy dòng `[PC -> TX1]`, nhưng `[RX1 -> PC]` biến mất hoàn toàn — chứng tỏ dữ liệu thực sự đi ra dây vật lý chứ không đi vòng trong bộ nhớ.
- **Gõ thử một chuỗi dài hơn 63 ký tự, rồi gõ ngay `PING` ở dòng sau:** Bạn sẽ thấy thông báo `[PC] Dong qua dai`, và dòng `PING` kế tiếp vẫn hiện chuẩn xác — không bị phần đuôi thừa của dòng trước cắt ngang biến thành lệnh lạ.

Điểm mạnh của `LineReader<CAP>` là nó nhận tham số `Stream &port` (lớp cha chung của cả `HardwareSerial` lẫn `HWCDC` trên S3/C3 SuperMini), nên **cùng một `struct`** đọc mượt cả cổng console máy tính lẫn cổng `Serial1` mà không động tới heap hay làm chậm `loop()`.

---

## 13.6. Từ dòng byte đến thông điệp: Giao thức đóng khung

Khối UART phần cứng chỉ giao cho bạn một **dòng byte liên tục (*byte stream*)** — byte trước nối đuôi byte sau không hề có ranh giới gói tin. Nếu chỉ gửi thẳng chữ `LED 1` rồi `PING`, bên nhận nhìn vào dòng byte `4C 45 44 20 31 50 49 4E 47` sẽ không biết đâu là hết lệnh thứ nhất và đâu là đầu lệnh thứ hai. (Ta sẽ gặp lại chính bản chất *byte stream* này khi lập trình TCP ở Chương 27–29.)

Trên tầng UART, **không có một chuẩn đóng gói chung bắt buộc nào** — mỗi hãng sản xuất thiết bị hoặc chính người viết firmware tự quy định một **giao thức riêng (*custom protocol*)** nằm bên trên dòng byte. Trong thực tế kỹ thuật, các giao thức riêng ấy thường rơi vào một trong hai phong cách:

![UART chỉ chuyển dòng byte thô: so sánh khung văn bản và khung nhị phân](images/13-09-byte-stream-vs-framing.svg)

*Hình 13.9 — Bản chất byte stream của UART (với `LED 1*5C\n`, hai ký tự `'5'` và `'C'` đi trên dây dưới dạng hai byte ASCII `0x35` và `0x43`) và hai phong cách đóng khung phổ biến: văn bản phân tách theo dòng (kiểu lệnh AT, GPS NMEA) và gói nhị phân có byte mở đầu + độ dài + checksum.*

1. **Khung văn bản theo dòng (*Text / Line-based*):** Mỗi thông điệp là một chuỗi ký tự ASCII kết thúc bằng `\n` (hoặc `\r\n`), có thể đính thêm mã kiểm lỗi dạng `*XX` ngay trước `\n`. Đây là phong cách của tập lệnh **AT** (modem 4G/SIM, module Bluetooth) và câu **NMEA** của module GPS (`$GPGGA,...*47\r\n`). Ưu điểm lớn nhất là **con người đọc và gõ thử trực tiếp được trên Serial Monitor** — cực kỳ sướng khi debug.
2. **Khung nhị phân (*Binary packet*):** Dùng khi cần tiết kiệm băng thông hoặc truyền thẳng số liệu thô (`float`, mảng mẫu) mà không muốn đổi ra chữ ASCII (cảm biến bụi PM2.5, cảm biến CO₂, LiDAR, Modbus RTU). Mỗi hãng tự quy ước thứ tự byte trong datasheet — thường gồm byte mở đầu (*header/sync*, ví dụ `0xAA`), độ dài (`LEN`), mã lệnh (`CMD`), dữ liệu thô (`PAYLOAD`) và mã kiểm lỗi (`Checksum`/`CRC`).

Dù là văn bản hay nhị phân, bất kỳ giao thức đáng tin cậy nào chạy trên UART đều dựa trên đúng **ba trụ cột**:

- **Ranh giới thông điệp (*Framing*):** Ký tự kết thúc `\n` (văn bản) hoặc cặp `Start byte + Length` (nhị phân).
- **Kiểm tra toàn vẹn (*Checksum / CRC*):** Vì UART `8N1` không tự phát hiện bit bị nhiễu trên dây, gắn thêm một mã kiểm tra giúp bên nhận từ chối ngay lệnh bị méo trước khi bật nhầm rơ-le hay đổi sai trạng thái.
- **Giới hạn thời gian chờ (*Timeout*):** Bên gửi không bao giờ chờ phản hồi vô hạn; nếu dây đứt hoặc thiết bị kia tắt nguồn, firmware phải tự phát hiện quá hạn bằng `millis()` để xử lý lỗi mà không treo vòng lặp.

Ở Ví dụ 2 dưới đây, ta chọn **khung văn bản theo dòng kèm checksum XOR 8-bit (`*XX\n`)** để bạn có thể dùng lại trọn vẹn `LineReader` từ mục `13.5` và quan sát trực tiếp toàn bộ quá trình trao đổi trên Serial Monitor.

---

## 13.7. Ví dụ 2 (2 board ESP32 giao tiếp thật): Nâng cấp DTM-01 thành trạm lệnh UART có Checksum và Timeout

Đây là đoạn nối trực tiếp lời hẹn ở cuối mục `06.8` (Chương 06): thay vì hai dây `REQ`/`ACK` chỉ biết báo "làm đi" và "xong rồi", ta giữ đúng hai sợi dây tín hiệu (nay là `TX ↔ RX` và `RX ↔ TX`, kèm `GND` chung) để hai ESP32 trao đổi các câu lệnh có tham số, nhận lại dữ liệu trạng thái và tự bảo vệ trước nhiễu lẫn đứt dây.

### Đặc tả giao thức nhỏ của Ví dụ 2

Mọi gói tin theo cả hai chiều đều có dạng:

```text
<NỘI_DUNG>*<XX>\n
```

Trong đó `<XX>` là **2 chữ số thập lục phân (hex viết hoa)** của phép **XOR lần lượt mọi byte** trong `<NỘI_DUNG>` (từ ký tự đầu tới ngay trước dấu `*`). Ví dụ: với `"LED 1"`, `0x4C ^ 0x45 ^ 0x44 ^ 0x20 ^ 0x31 = 0x5C`, nên khung truyền thực tế là `LED 1*5C\n`.

Tập lệnh giữa **ESP32 A (Controller)** và **ESP32 B (Target)**:

| Lệnh gửi từ A → B | Phản hồi từ B → A | Ý nghĩa |
|---|---|---|
| `PING` | `PONG` | Kiểm tra đường truyền và trạng thái sống của B |
| `LED 1` / `LED 0` | `OK LED=1` / `OK LED=0` | Bật hoặc tắt LED gắn trên ESP32 B |
| `STAT` | `OK LED=<0\|1> UP=<ms>` | Đọc trạng thái LED và thời gian chạy `millis()` của B |
| *(Gói sai checksum)* | `ERR BAD_CHK` | B từ chối thực thi lệnh bị lỗi truyền |
| *(Lệnh không hợp lệ)* | `ERR UNKNOWN` | B báo không hiểu lệnh |

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — TRƯỚC KHI NỐI HAI BOARD ESP32**
>
> 1. **Nạp xong chương trình riêng cho từng board trước khi nối dây `TX`/`RX`** (để chắc chắn không có chân nào cấu hình nhầm thành hai đầu ra *push-pull* đấu trực tiếp vào nhau).
> 2. **Trình tự đấu mạch:** Ngắt nguồn cả hai board → nối dây **`GND ↔ GND`** trước → nối chéo **`TX1 (A) → RX1 (B)`** và **`RX1 (A) ← TX1 (B)`** → lắp mạch LED + điện trở `330 Ω` trên ESP32 B → cắm nguồn USB cho cả hai board (xem lại các phương án cấp nguồn an toàn tại mục `06.7`).
> 3. **Hai board không cần cùng loại:** Bạn hoàn toàn có thể ghép ví dụ một **ESP32 Classic** làm A với một **ESP32-C3 SuperMini** làm B — chỉ cần điền đúng cặp `(RX1_PIN, TX1_PIN, LED_PIN)` của từng board theo mục `13.3`.

![Sơ đồ nối chéo 3 dây UART giữa ESP32 A và ESP32 B kèm LED trên B](images/13-10-two-esp32-uart-wiring.svg)

*Hình 13.10 — Sơ đồ nối dây Ví dụ 2. ESP32 A nối máy tính qua USB để nhận lệnh từ người đọc; hai board giao tiếp qua `Serial1` bằng ba dây `TX1 ↔ RX1`, `RX1 ↔ TX1`, `GND ↔ GND`.*

![Biểu đồ trình tự 3 kịch bản giữa ESP32 A và ESP32 B](images/13-11-example2-sequence.svg)

*Hình 13.11 — Diễn tiến 3 kịch bản trong Ví dụ 2: (1) lệnh hợp lệ trả kết quả trong vài mili giây, (2) gói sai checksum bị B từ chối an toàn, và (3) đứt dây/B tắt nguồn được A phát hiện bằng timeout `500 ms` không chặn `loop()`.*

### Chương trình cho ESP32 B (Target — nhận lệnh, kiểm checksum, điều khiển LED)

```cpp
// Complete example — Ví dụ 2 (ESP32 B · Target)
// Dùng cấu hình platformio.ini của đúng board ở Chương 02.
#include <Arduino.h>
#include <cctype>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

// ---- Chọn đúng chân của board B theo mục 13.3 ----
constexpr int RX1_PIN = 1;   // Classic: 16 | S3 DevKit & S3 Mini: 1 | C3 Mini: 5
constexpr int TX1_PIN = 2;   // Classic: 17 | S3 DevKit & S3 Mini: 2 | C3 Mini: 6
constexpr int LED_PIN = 4;   // Classic: 23 | S3 DevKit & S3 Mini: 4 | C3 Mini: 3

constexpr unsigned long UART_BAUD = 115200;

template <size_t CAP>
struct LineReader {
  char buf[CAP] = {};
  size_t len = 0;
  bool overflow = false;

  bool poll(Stream &port, bool *dropped = nullptr) {
    if (dropped != nullptr) {
      *dropped = false;
    }
    while (port.available() > 0) {
      int raw = port.read();
      if (raw < 0) {
        break;
      }
      char c = static_cast<char>(raw);
      if (c == '\r') {
        continue;
      }
      if (c == '\n') {
        if (overflow) {
          overflow = false;
          len = 0;
          if (dropped != nullptr) {
            *dropped = true;
          }
          return false;
        }
        if (len == 0) {
          continue;
        }
        buf[len] = '\0';
        len = 0;
        return true;
      }
      if (overflow) {
        continue;
      }
      if (len + 1 < CAP) {
        buf[len++] = c;
      } else {
        overflow = true;
      }
    }
    return false;
  }
};

uint8_t xorChecksum(const char *data, size_t n) {
  uint8_t ck = 0;
  for (size_t i = 0; i < n; ++i) {
    ck ^= static_cast<uint8_t>(data[i]);
  }
  return ck;
}

void sendFrame(HardwareSerial &port, const char *payload) {
  uint8_t ck = xorChecksum(payload, strlen(payload));
  port.printf("%s*%02X\n", payload, static_cast<unsigned>(ck));
}

// Kiểm tra hậu tố "*XX". Nếu khớp XOR, cắt bỏ "*XX" ngay trên chuỗi line và trả true.
bool verifyAndStripFrame(char *line) {
  char *star = strrchr(line, '*');
  if (star == nullptr || star == line || strlen(star + 1) != 2) {
    return false;
  }
  if (!isxdigit(static_cast<unsigned char>(star[1])) ||
      !isxdigit(static_cast<unsigned char>(star[2]))) {
    return false;
  }
  unsigned long expected = strtoul(star + 1, nullptr, 16);
  uint8_t actual = xorChecksum(line, static_cast<size_t>(star - line));
  if (actual != static_cast<uint8_t>(expected)) {
    return false;
  }
  *star = '\0';
  return true;
}

LineReader<96> rxReader;
bool ledState = false;

void handleCommand(const char *cmd) {
  if (strcmp(cmd, "PING") == 0) {
    sendFrame(Serial1, "PONG");
    return;
  }
  if (strcmp(cmd, "LED 1") == 0) {
    ledState = true;
    digitalWrite(LED_PIN, HIGH);
    sendFrame(Serial1, "OK LED=1");
    return;
  }
  if (strcmp(cmd, "LED 0") == 0) {
    ledState = false;
    digitalWrite(LED_PIN, LOW);
    sendFrame(Serial1, "OK LED=0");
    return;
  }
  if (strcmp(cmd, "STAT") == 0) {
    char reply[64];
    snprintf(reply, sizeof(reply), "OK LED=%d UP=%lu",
             ledState ? 1 : 0, static_cast<unsigned long>(millis()));
    sendFrame(Serial1, reply);
    return;
  }
  sendFrame(Serial1, "ERR UNKNOWN");
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  Serial1.begin(UART_BAUD, SERIAL_8N1, RX1_PIN, TX1_PIN);
  while (Serial1.available() > 0) {
    Serial1.read();
  }
}

void loop() {
  bool dropped = false;
  if (rxReader.poll(Serial1, &dropped)) {
    if (verifyAndStripFrame(rxReader.buf)) {
      handleCommand(rxReader.buf);
    } else {
      sendFrame(Serial1, "ERR BAD_CHK");
    }
  } else if (dropped) {
    sendFrame(Serial1, "ERR OVERFLOW");
  }
}
```

### Chương trình cho ESP32 A (Controller — đóng gói, gửi lệnh, chờ phản hồi có timeout)

```cpp
// Complete example — Ví dụ 2 (ESP32 A · Controller)
// Mở Serial Monitor của ESP32 A ở 115200 baud (Line ending: Newline hoặc Both NL & CR).
#include <Arduino.h>
#include <cctype>
#include <cstddef>
#include <cstdint>
#include <cstdlib>
#include <cstring>

// ---- Chọn đúng chân của board A theo mục 13.3 ----
constexpr int RX1_PIN = 16;  // Classic: 16 | S3 DevKit & S3 Mini: 1 | C3 Mini: 5
constexpr int TX1_PIN = 17;  // Classic: 17 | S3 DevKit & S3 Mini: 2 | C3 Mini: 6

constexpr unsigned long UART_BAUD = 115200;
constexpr uint32_t REPLY_TIMEOUT_MS = 500;

template <size_t CAP>
struct LineReader {
  char buf[CAP] = {};
  size_t len = 0;
  bool overflow = false;

  bool poll(Stream &port, bool *dropped = nullptr) {
    if (dropped != nullptr) {
      *dropped = false;
    }
    while (port.available() > 0) {
      int raw = port.read();
      if (raw < 0) {
        break;
      }
      char c = static_cast<char>(raw);
      if (c == '\r') {
        continue;
      }
      if (c == '\n') {
        if (overflow) {
          overflow = false;
          len = 0;
          if (dropped != nullptr) {
            *dropped = true;
          }
          return false;
        }
        if (len == 0) {
          continue;
        }
        buf[len] = '\0';
        len = 0;
        return true;
      }
      if (overflow) {
        continue;
      }
      if (len + 1 < CAP) {
        buf[len++] = c;
      } else {
        overflow = true;
      }
    }
    return false;
  }
};

uint8_t xorChecksum(const char *data, size_t n) {
  uint8_t ck = 0;
  for (size_t i = 0; i < n; ++i) {
    ck ^= static_cast<uint8_t>(data[i]);
  }
  return ck;
}

void sendFrame(HardwareSerial &port, const char *payload) {
  uint8_t ck = xorChecksum(payload, strlen(payload));
  port.printf("%s*%02X\n", payload, static_cast<unsigned>(ck));
}

bool verifyAndStripFrame(char *line) {
  char *star = strrchr(line, '*');
  if (star == nullptr || star == line || strlen(star + 1) != 2) {
    return false;
  }
  if (!isxdigit(static_cast<unsigned char>(star[1])) ||
      !isxdigit(static_cast<unsigned char>(star[2]))) {
    return false;
  }
  unsigned long expected = strtoul(star + 1, nullptr, 16);
  uint8_t actual = xorChecksum(line, static_cast<size_t>(star - line));
  if (actual != static_cast<uint8_t>(expected)) {
    return false;
  }
  *star = '\0';
  return true;
}

LineReader<96> pcReader;
LineReader<96> uartReader;

bool waitingReply = false;
uint32_t sentAtMs = 0;

void setup() {
  Serial.begin(115200);
  delay(300);

  Serial1.begin(UART_BAUD, SERIAL_8N1, RX1_PIN, TX1_PIN);
  while (Serial1.available() > 0) {
    Serial1.read();
  }

  Serial.println();
  Serial.printf("ESP32 A Controller san sang (Serial1 RX=%d, TX=%d, %lu baud).\n",
                RX1_PIN, TX1_PIN, UART_BAUD);
  Serial.println("Cac lenh: PING | LED 1 | LED 0 | STAT | RAW <khung_tho>");
}

void loop() {
  // 1. Nhận lệnh người đọc gõ từ Serial Monitor
  bool pcDropped = false;
  if (pcReader.poll(Serial, &pcDropped)) {
    if (waitingReply) {
      Serial.println("[A] Dang cho phan hoi lenh truoc, vui long doi...");
    } else if (strncmp(pcReader.buf, "RAW ", 4) == 0) {
      // Cho phép gửi khung thô để tự thử nghiệm kịch bản sai checksum (ví dụ: RAW LED 1*FF)
      const char *rawFrame = pcReader.buf + 4;
      Serial.printf("[A -> B RAW] %s\n", rawFrame);
      Serial1.print(rawFrame);
      Serial1.write('\n');
      waitingReply = true;
      sentAtMs = millis();
    } else {
      uint8_t ck = xorChecksum(pcReader.buf, strlen(pcReader.buf));
      Serial.printf("[A -> B] %s*%02X\n", pcReader.buf, static_cast<unsigned>(ck));
      sendFrame(Serial1, pcReader.buf);
      waitingReply = true;
      sentAtMs = millis();
    }
  } else if (pcDropped) {
    Serial.println("[A] Lenh qua dai (> 95 ky tu).");
  }

  // 2. Nhận phản hồi từ ESP32 B (luôn non-blocking)
  bool uartDropped = false;
  if (uartReader.poll(Serial1, &uartDropped)) {
    if (verifyAndStripFrame(uartReader.buf)) {
      uint32_t rttMs = waitingReply ? (millis() - sentAtMs) : 0;
      Serial.printf("[B -> A] %s  (RTT ~%lu ms)\n",
                    uartReader.buf, static_cast<unsigned long>(rttMs));
    } else {
      Serial.printf("[B -> A] PHAN HOI LOI CHECKSUM: \"%s\"\n", uartReader.buf);
    }
    waitingReply = false;
  } else if (uartDropped) {
    Serial.println("[B -> A] Phan hoi qua dai bi tran LineReader.");
    waitingReply = false;
  }

  // 3. Kiểm tra quá hạn không chặn bằng phép trừ unsigned (Chương 10)
  if (waitingReply && (millis() - sentAtMs >= REPLY_TIMEOUT_MS)) {
    Serial.printf("[A] TIMEOUT sau %lu ms — khong nhan duoc phan hoi tu B!\n",
                  static_cast<unsigned long>(REPLY_TIMEOUT_MS));
    waitingReply = false;
  }
}
```

### Kết quả mong đợi và bảng thử nghiệm phá lỗi

Mở Serial Monitor của ESP32 A ở `115 200 baud` và gõ lần lượt các lệnh:

```text
ESP32 A Controller san sang (Serial1 RX=16, TX=17, 115200 baud).
Cac lenh: PING | LED 1 | LED 0 | STAT | RAW <khung_tho>
[A -> B] PING*10
[B -> A] PONG  (RTT ~1 ms)
[A -> B] LED 1*5C
[B -> A] OK LED=1  (RTT ~2 ms)
[A -> B] STAT*12
[B -> A] OK LED=1 UP=18420  (RTT ~2 ms)
```

Bây giờ hãy chủ động thử các tình huống lỗi để thấy từng lớp bảo vệ hoạt động:

| Thao tác thử lỗi | Kết quả quan sát trên Serial Monitor của A | Lớp bảo vệ vừa phát huy tác dụng |
|---|---|---|
| Gõ `RAW LED 1*FF` (cố tình làm sai checksum) | `[B -> A] ERR BAD_CHK`, **LED trên B không đổi trạng thái** | Kiểm toàn vẹn XOR phát hiện gói méo |
| Gõ `HELLO` (lệnh không nằm trong đặc tả) | `[B -> A] ERR UNKNOWN` | Tầng phân tích lệnh báo lỗi rõ ràng |
| Rút dây `TX1(A) → RX1(B)` rồi gõ `PING` | `[A] TIMEOUT sau 500 ms`, sau đó gõ lệnh mới vẫn chạy bình thường | Bộ hẹn giờ `millis()` không chặn `loop()` |
| Cắm lại dây lệnh, rút dây `TX1(B) → RX1(A)` rồi gõ `LED 1` | **LED trên B vẫn sáng**, nhưng A báo `TIMEOUT sau 500 ms` | Giống nhận xét ở DTM-01 (`06.7`): mất phản hồi không đồng nghĩa lệnh chưa chạy |
| Đổi `UART_BAUD` của B sang `9600` (lệch với A `115200`) | A báo `TIMEOUT` hoặc nhận khung rác báo `PHAN HOI LOI CHECKSUM` | Sai số baud vượt xa ngưỡng `±5%` (Hình `13.3`) |

---

## 13.8. Chuyện thật — Từ Teletype Model 33 (1963) đến cổng Serial Console cứu hộ hệ thống

![Máy điện báo Teletype Model 33 ASR với cuộn giấy in, băng đục lỗ và bàn phím có hai phím riêng LINE FEED và RETURN](images/13-12-teletype-asr33.jpg)

*Hình 13.12 — Máy điện báo **Teletype Model 33 ASR** (ra mắt năm 1963). Hãy nhìn sát mép phải bàn phím: hai phím **`LINE FEED`** và **`RETURN`** nằm tách biệt nhau — di sản trực tiếp tạo nên cặp ký tự `\r\n` trong `Serial.println()` ngày nay. Ảnh của TedColes, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Teletype_33_ASR.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Mỗi khi bạn gõ `Serial.begin(115200)` hay thấy hàm `LineReader` phải xử lý cặp ký tự `\r\n`, bạn đang chạm tay trực tiếp vào một di sản cơ khí từ năm **1963**: chiếc máy điện báo **Teletype Model 33 ASR** (*Automatic Send-Receive*).

ASR-33 là một trong những thiết bị đầu cuối đầu tiên dùng chuẩn mã 7-bit **ASCII** để nói chuyện với máy tính mini (như DEC PDP-8 và PDP-11) trên một cặp dây điện báo bất đồng bộ — không hề có dây clock chung. Tốc độ in tối đa của đầu gõ cơ khí là **10 ký tự mỗi giây**; mỗi ký tự cần 1 Start bit + 8 bit dữ liệu/parity + **2 Stop bit** (tổng 11 bit), nên tốc độ truyền của ASR-33 là **`110 baud`**. (Cần tới 2 Stop bit là để bánh răng ly hợp cơ khí bên trong kịp dừng hẳn trước khi ký tự tiếp theo kéo cần gõ!)

Từ gốc điện báo và modem thập niên 1960–1980, khi các hãng chuẩn hóa bộ chia tần số từ bộ dao động thạch anh `1,8432 MHz` ($1\,843\,200 \div 16 = 115\,200$), dãy baud quen thuộc ra đời theo đúng các ước số nguyên: `300`, `1200`, `2400`, `4800`, `9600`, `19200`, `38400`, `57600` và **`115 200 baud`** — con số mặc định trên chiếc ESP32 đặt trên bàn bạn hôm nay.

Và nguồn gốc của **`\r\n`** còn thú vị hơn: trên ASR-33, cơ cấu đưa đầu in chạy từ lề phải về lề trái (**Carriage Return — `\r`, `0x0D`**) và cơ cấu xoay trục cuốn giấy lên một dòng (**Line Feed — `\n`, `0x0A`**) là **hai động cơ cơ khí riêng biệt** ứng với hai phím bấm riêng trên Hình 13.12. Gửi `\r` trước cho đầu in có đủ thời gian chạy về đầu dòng trong lúc trục giấy kịp nhích lên bằng `\n` — nếu chỉ gửi `\n`, chữ tiếp theo sẽ in thẳng xuống giữa trang giấy! Hơn sáu mươi năm sau, không còn đầu in cơ khí nào nữa, nhưng `Serial.println()` của Arduino vẫn trung thành phát ra `\r\n`.

![Cáp Serial Console xanh lam DE-9 sang RJ-45 dùng quản trị thiết bị mạng](images/13-13-cisco-console-cable.jpg)

*Hình 13.13 — Cáp **Serial Console** (DE-9 sang RJ-45) màu xanh lam quen thuộc của kỹ sư mạng. Khi Wi-Fi, Ethernet và cả hệ điều hành đều tê liệt, hai sợi dây UART vẫn là cánh cửa cứu hộ cuối cùng. Ảnh của Pries, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:CiscoConsoleCable.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Tại sao một giao thức hơn nửa thế kỷ tuổi không những không bị khai tử mà còn xuất hiện trên **mọi** router mạng, switch trung tâm dữ liệu, máy chủ Linux và bo mạch nhúng? Câu trả lời nằm ở **tính tối giản tuyệt đối**: UART không cần driver mạng, không cần địa chỉ IP, không cần ngăn xếp USB phức tạp hay bộ cấp phát bộ nhớ động. Ngay từ vài dòng code đầu tiên của ROM bootloader (Chương 01), con chip đã có thể phun dòng log chẩn đoán ra chân `TX` — biến UART thành **"ống nghe bác sĩ"** cuối cùng khi mọi giao diện khác đều im lặng.

> **Mở rộng khi cần đi dây xa hơn vài mét:** Tín hiệu UART TTL `3,3 V` trên chân GPIO của ESP32 chỉ ổn định trong cự ly ngắn (vài chục centimet tới ~1–2 m trong môi trường ít nhiễu). Khi cần kéo dây dài hơn, người ta **giữ nguyên khối UART và bộ API `HardwareSerial` của ESP32**, chỉ gắn thêm chip chuyển đổi lớp điện áp vật lý bên ngoài:
> - **RS-232** (qua IC như `MAX3232`): nâng mức lên khoảng `±5 V` đến `±12 V` (đầu nối DE-9 ở Hình 13.1), kéo xa được ~15 m.
> - **RS-485** (qua IC như `MAX485` / `SP3485`): chuyển sang cặp dây vi sai (*differential pair*) `A/B`, chống nhiễu công nghiệp cực tốt, kéo xa hàng trăm mét tới ~1,2 km và cho phép nhiều thiết bị chia sẻ cùng một cặp dây (phổ biến với Modbus RTU).

---

## 13.9. Tổng kết và tra cứu nhanh

### 1. Quy trình chuẩn 3 bước, kiến thức cốt lõi & bảng chân 4 board

**Quy trình chuẩn 3 bước khi dùng cổng UART phụ (`Serial1`):**
1. **Nới bộ đệm RX (tùy chọn — chỉ khi nhận burst > 256 byte):** gọi `Serial1.setRxBufferSize(1024)` **trước** `begin()`.
2. **Khởi tạo kèm định tuyến rõ chân (bắt buộc):** gọi `Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN)` (nhớ **`RX` trước, `TX` sau**) rồi xả rác RX cũ bằng vòng `while (Serial1.available() > 0) Serial1.read();`.
3. **Giao tiếp non-blocking trong `loop()`:** gom dòng bằng `LineReader::poll()` (dựa trên `available()` + `read()`), gửi bằng `print()`/`printf()`/`write()`, dùng `millis()` kiểm timeout, và gọi `Serial1.end()` khi muốn trả chân lại cho `periman`.

**Kiến thức cốt lõi cần nhớ:**
- **Khung `8N1`:** 10 bit/byte (`1 Start LOW` + `8 Data LSB trước` + `1 Stop HIGH`). Tốc độ dữ liệu ròng tối đa = $\text{baud} / 10$ (ở `115 200 baud` ≈ `11 520 B/s` ≈ `11,5 B/ms`). Sai số baud giữa hai đầu phải nằm trong `~±5%` (mỗi bên `≤ ±2%`).
- **`Serial` vs `HardwareSerial`:** Classic & S3 DevKit (`CDC_ON_BOOT=0`) dùng `Serial = Serial0` qua chip cầu nối USB-UART (`CH340`/`CP2102`) — `monitor_speed` chỉnh UART của chip cầu nối còn `Serial.begin()` chỉnh `UART0` của ESP32, nên hai số này phải khớp nhau. S3 SuperMini & C3 SuperMini (`CDC_ON_BOOT=1`) dùng `Serial = HWCDC` native USB — không có chip cầu nối lẫn không qua `UART0` (chi tiết ở Chương 17).
- **Chọn `Serial1` cho cả 4 board:** ESP32-C3 chỉ có `SOC_UART_NUM = 2` (`Serial0`, `Serial1` — không có `Serial2`). **Luôn truyền rõ `(rxPin, txPin)`** để tránh bẫy chân mặc định `3.3.12` (Classic đụng DAC `25/26`, S3/C3 đụng native USB `19/20` & `18/19`).
- **Bộ đệm & bản chất byte stream:** RX mặc định `256 byte` (~`22 ms` @ `115 200`); đầy sẽ **vứt bỏ âm thầm (*silent drop*)** mà `read()` không báo lỗi. TX mặc định `_txBufferSize = 0` (đẩy thẳng vào Hardware TX FIFO `128 byte`): `write()` bị block chỉ đợi **nạp hết vào FIFO**, còn `flush()` mới đợi **phát xong thật ra chân `TX`** (và không xóa RX như cách nhiều người hiểu tên hàm). UART không có ranh giới gói tin — ứng dụng phải tự quy ước giao thức đóng khung + checksum + timeout.
- **An toàn điện:** Logic `3,3 V` (cấm nối thẳng RS-232 hay TX `5 V`), nối chéo `TX ↔ RX` + chung `GND`, **cấm nối `TX ↔ TX`**.

| Board mục tiêu (Chương 02) | `SOC_UART_NUM` | `Serial` (PC Console) | Chân `Serial1` an toàn (`RX / TX`) | `LED_PIN` | Chân mặc định `3.3.12` cần né |
|---|---:|---|---:|---:|---|
| **ESP32 Classic 30P** | 3 | `UART0` (`1/3`, bridge) | **`16 / 17`** | `23` | `UART1 RX=26`, `UART2 TX=25` (đụng DAC!) |
| **ESP32-S3 DevKit N16R8** | 3 | `UART0` (`43/44`, bridge) | **`1 / 2`** | `4` | `UART2 = 20/19` (đụng native USB!) |
| **ESP32-S3 SuperMini N4R2** | 3 | `HWCDC` (native USB) | **`1 / 2`** | `4` | `UART1` ở pad sau; `UART2` đụng USB |
| **ESP32-C3 SuperMini** | **2** *(không `Serial2`)* | `HWCDC` (native USB) | **`5 / 6`** | `3` | `UART1 = 19/18` (đụng native USB!) |

### 2. Bảng tra cứu API lõi (`HardwareSerial`, `arduino-esp32 3.3.12`, `#include <Arduino.h>`)

| API | Công dụng & giá trị trả về | Chặn (*blocking*) hay không? | Ràng buộc dễ gây lỗi âm thầm & cách tránh |
|---|---|---|---|
| `begin(baud, config, rxPin, txPin)` | Khởi tạo UART, cài driver và định tuyến chân qua GPIO Matrix (`config` mặc định `SERIAL_8N1`). Trả `void`. | Trả sau khi xong cài đặt | **Hai bẫy lớn:** (1) Thứ tự là **`rxPin` trước, `txPin` sau** (dễ đảo nhầm); (2) Bỏ trống chân sẽ nạp mặc định `3.3.12` làm **hỏng DAC trên Classic** hoặc **rớt USB trên S3/C3**. |
| `end()` | Dừng driver UART và trả các chân `RX`/`TX` về trạng thái tự do qua `periman`. Trả `void`. | Chờ TX xả xong rồi dừng | Nếu muốn chắc chắn byte cuối đã ra hết dây trước khi đổi chế độ, nên gọi `flush()` trước `end()`. |
| `available()` | Trả về `int`: số byte hiện đang nằm chờ trong RX Ring Buffer. | **Non-blocking** | Không báo lỗi nếu trước đó buffer đã từng đầy và rớt byte; cần giữ `loop()` quay vòng nhanh để hút dữ liệu liên tục. |
| `read()` | Lấy 1 byte đầu RX buffer. Trả `int`: `0..255` hoặc **`-1`** nếu rỗng. | **Non-blocking** (timeout `0`) | **Bẫy ép kiểu sớm:** Luôn kiểm tra `available() > 0` hoặc `int raw = read(); if (raw >= 0)` trước khi ép sang `char`/`uint8_t`, tránh `-1` biến thành `0xFF`. |
| `write(b)` / `write(buf, n)` | Ghi byte thô vào TX FIFO. Trả `size_t` (số byte đã ghi). | **Trả ngay** nếu vừa chỗ trống TX FIFO (`128 B`); **chặn** chỉ để chờ **nạp hết vào FIFO** | Phân biệt nạp vào đệm với phát ra chân: kể cả khi bị block rồi trả về, các byte cuối vẫn đang nằm trong TX FIFO chưa rời chân `TX`. |
| `print()` / `println()` / `printf()` | Ghi chuỗi văn bản / số định dạng vào TX FIFO (`println` tự nối `\r\n`). Trả `size_t`. | Giống `write()` | In quá nhiều byte liên tục ở baud thấp sẽ làm `loop()` bị chặn chờ nạp vào TX FIFO. Với `printf`, ép kiểu `(unsigned long)` khớp `%lu` để an toàn cả Xtensa và RISC-V. |
| `availableForWrite()` | Trả `int`: số byte còn trống trong TX FIFO (`0..128` mặc định). | **Non-blocking** | Dùng để kiểm tra trước khi `write()`/`print()` nếu firmware tuyệt đối không được phép bị block khi ghi khối lớn. |
| `flush()` | Đợi phần cứng đẩy sạch TX FIFO và phát xong tận Stop bit cuối ra chân vật lý `TX`. Trả `void`. | **Blocking** cho tới khi chân `TX` rảnh hẳn | **Bẫy hiểu nhầm kinh điển:** `flush()` **KHÔNG xóa bộ đệm nhận RX như cách mọi người thường hiểu theo cái tên của nó!** Muốn xả RX, dùng vòng `while (port.available() > 0) port.read();`. |
| `setRxBufferSize(size)` *(tùy chọn — mở rộng đệm)* | Đổi cỡ RX Ring Buffer (mặc định `256 B`). Trả `size_t`: cỡ thực tế được áp dụng, hoặc **`0`** nếu thất bại. | Non-blocking | **Bắt buộc gọi TRƯỚC `begin()`!** Gọi sau `begin()` sẽ bị bỏ qua và trả `0`. Giá trị hợp lệ tối thiểu là `129` (`FIFO 128 + 1`). Chỉ cần gọi khi thiết bị gửi burst > `256 B`. |

> **Ghi chú mở rộng (ngoài bảng lõi):** `setTxBufferSize(size)` mở thêm TX Ring Buffer trên RAM (cũng phải gọi trước `begin()`, tối thiểu `129 B`). Nhóm callback `onReceive()` / `onReceiveError()` chạy trên một FreeRTOS event task riêng nên sẽ phù hợp hơn sau khi bạn học mô hình đa tác vụ ở Phần V (Chương 22–24). Các hàm tiện ích của `Stream` (`readString()`, `readStringUntil()`, `parseInt()`) gọn cho script thử nhanh đơn nhiệm, nhưng trong firmware thực thụ nên dùng `LineReader` để tránh chặn `loop()` tới `1000 ms` và tránh cấp phát `String` trên heap.

### 3. Khung chép nhanh `LineReader` & bảng tra cứu snippet theo nhu cầu

Khung tự chứa dưới đây đọc dòng văn bản không chặn cho cả `Serial` (PC) lẫn `Serial1`/`Serial2`, tự bỏ `\r` và chống vỡ dòng kế khi gặp dòng quá dài (~25 dòng, chép trực tiếp ở đầu tệp):

```cpp
// Reusable snippet — Bộ đọc dòng không chặn (buffer tĩnh, xử lý \r\n, chống tràn)
#include <Arduino.h>
#include <cstddef>

template <size_t CAP>
struct LineReader {
  char buf[CAP] = {};
  size_t len = 0;
  bool overflow = false;

  bool poll(Stream &port, bool *dropped = nullptr) {
    if (dropped != nullptr) *dropped = false;
    while (port.available() > 0) {
      int raw = port.read();
      if (raw < 0) break;
      char c = static_cast<char>(raw);
      if (c == '\r') continue;
      if (c == '\n') {
        if (overflow) {
          overflow = false; len = 0;
          if (dropped != nullptr) *dropped = true;
          return false;
        }
        if (len == 0) continue;
        buf[len] = '\0'; len = 0;
        return true;
      }
      if (overflow) continue;
      if (len + 1 < CAP) buf[len++] = c;
      else overflow = true;
    }
    return false;
  }
};
```

Cách gọi tối giản trong chương trình:

```cpp
// API snippet — đọc dòng từ Serial1 không chặn loop()
LineReader<96> reader;

// Trong setup():
Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN);

// Trong loop():
bool dropped = false;
if (reader.poll(Serial1, &dropped)) {
  Serial.printf("Nhan: %s\n", reader.buf);
} else if (dropped) {
  Serial.println("Dong qua dai, da bo qua.");
}
```

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| **Đọc dòng lệnh từ `Serial` hoặc `Serial1` không chặn `loop()`** | `struct LineReader<CAP>` | Dùng buffer tĩnh, không dùng `String`/heap, tự bỏ `\r`, chống tràn dòng. | `13.9 · Mục 3` *(ngay phía trên)* |
| Khởi tạo `Serial1` an toàn, đổi chân qua GPIO Matrix | `Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN)` | Nhớ `RX` trước `TX`; chọn đúng chân theo bảng 4 board ở `13.9 · Mục 1`. | `13.3` hoặc `13.5` |
| Nới bộ đệm nhận khi thiết bị gửi burst > `256 byte` | `Serial1.setRxBufferSize(1024)` trước `begin()` | Phải đặt trước `begin()`; giá trị tối thiểu `129`. | `13.4` |
| Xả sạch byte rác đang tồn trong RX buffer | `while (Serial1.available() > 0) Serial1.read();` | Không dùng `flush()` (vì `flush()` chỉ chờ TX). | `13.4` |
| Kiểm chứng nhanh 1 board xem dây, chân và baud đã đúng chưa | Mạch Loopback 1 dây `TX1 → RX1` | Gõ từ Serial Monitor thấy vọng lại qua `Serial1`. | `13.5 · Ví dụ 1` |
| Đóng gói khung văn bản kèm checksum XOR `*XX` và kiểm tra khi nhận | `xorChecksum()`, `sendFrame()`, `verifyAndStripFrame()` | Tự phát hiện gói bị méo trên dây, cắt sạch `*XX` tại chỗ. | `13.7 · Ví dụ 2` |
| Gửi lệnh sang ESP32 thứ hai và phát hiện đứt dây không treo `loop()` | Controller A + Target B + timeout `millis()` `500 ms` | Có đủ code cả 2 board + lệnh `RAW` tự thử lỗi checksum. | `13.7 · Ví dụ 2` |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân phổ biến | Cách khắc phục |
|---|---|---|
| Serial Monitor in toàn ký tự rác kiểu `⸮x⸮⸮` | Lệch tốc độ giữa UART nội của chip cầu nối (`monitor_speed`) với `UART0` của ESP32 (`Serial.begin()`) trên board dùng bridge, hoặc hai board ESP32 đặt khác baud. | Đặt khớp cùng tốc độ (ví dụ `115 200`) và cùng khung `SERIAL_8N1` ở cả hai đầu. |
| Nạp code xong nhưng Serial Monitor trắng trơn không hiện gì | Cắm nhầm cổng USB trên S3 DevKit, hoặc sai cờ `ARDUINO_USB_CDC_ON_BOOT` so với cổng đang cắm. | Đối chiếu đúng hồ sơ `platformio.ini` và sơ đồ cổng USB ở Chương 02 (`02.5`–`02.7`). |
| Vừa mở `Serial1`/`Serial2` trên S3 hoặc C3 thì rớt luôn cổng USB của board | Gọi `begin(115200)` thiếu tham số chân khiến `3.3.12` chiếm chân mặc định trùng native USB (`GPIO19/20` trên S3, `GPIO18/19` trên C3). | Luôn truyền rõ cặp chân an toàn: `Serial1.begin(115200, SERIAL_8N1, RX1_PIN, TX1_PIN)`. |
| Bật `Serial1`/`Serial2` trên Classic làm tín hiệu DAC ở `GPIO25/26` biến mất | Mặc định `3.3.12` gán `UART1 RX = 26` và `UART2 TX = 25`; `periman` tự gỡ DAC khi `begin()` thiếu chân. | Chỉ định chân riêng (ví dụ `RX=16, TX=17`) để nhường trọn `GPIO25/26` cho DAC. |
| Hai ESP32 nối đủ dây nhưng im lặng hoàn toàn ở cả hai chiều | Đấu nhầm `TX ↔ TX` thay vì nối chéo `TX ↔ RX`, quên nối chung **`GND`**, hoặc đảo ngược thứ tự `(txPin, rxPin)` trong `begin()`. | Tắt nguồn, kiểm lại `TX1(A) → RX1(B)`, `RX1(A) ← TX1(B)`, nối chung `GND` và kiểm thứ tự `(rxPin, txPin)`. |
| Chuỗi dài thỉnh thoảng bị khuyết một khúc ở giữa dù không có thông báo lỗi | Tràn RX Ring Buffer `256 byte` (~`22 ms` @ `115 200`) do `loop()` bị chặn hoặc thiết bị gửi burst lớn → *silent drop*. | Bỏ `delay()` dài trong `loop()`, gọi `LineReader::poll()` thường xuyên và tăng `setRxBufferSize(1024)` **trước** `begin()`. |
| Gọi `Serial1.flush()` xong mà `Serial1.read()` vẫn ra dữ liệu cũ | Hiểu nhầm `flush()` xóa RX; thực tế `flush()` chỉ chờ TX phát xong. | Thay bằng vòng `while (Serial1.available() > 0) Serial1.read();`. |
| Nút nhấn / LED giật cục, bị khựng đúng 1 giây mỗi khi đầu kia im lặng | Dùng hàm blocking `readString()` / `readStringUntil()` / `parseInt()` có timeout mặc định `1000 ms`. | Chuyển sang `LineReader` non-blocking dùng `available()` + `read()` + kiểm timeout bằng `millis()`. |
| Biên dịch báo `'Serial2' was not declared in this scope` | Đang build cho **ESP32-C3** (chỉ có 2 bộ UART: `Serial0` và `Serial1`). | Dùng `Serial1` kèm truyền rõ cặp chân để chạy đồng nhất trên cả 4 board. |

---

UART giải quyết cực kỳ gọn gàng bài toán kết nối **một-với-một** không cần dây clock chung. Nhưng hãy hình dung bước kế tiếp trên chính mạch điện của bạn: ngoài một cảm biến nhiệt độ, giờ bạn muốn gắn thêm cảm biến áp suất, một màn hình OLED nhỏ, một chip đồng hồ thời gian thực và một bộ DAC rời như MCP4725 ở Chương 09. Nếu mỗi thiết bị lại đòi riêng một cặp `TX/RX` và một bộ UART phần cứng, hai đến ba bộ UART của ESP32 sẽ cạn sạch ngay lập tức.

Làm thế nào để **hàng chục thiết bị cùng chia sẻ đúng hai sợi dây** mà không dẫm chân lên nhau? Chúng ta cần một **bus có địa chỉ** — và quay lại cơ chế *open-drain* từ Chương 06 để trả lời câu hỏi ai được quyền nói vào lúc nào.

**Chương 14 — I²C: nhiều thiết bị trên hai đường tín hiệu.**
