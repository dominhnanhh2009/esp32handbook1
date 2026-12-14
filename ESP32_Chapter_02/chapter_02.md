# CHƯƠNG 02
# Board Atlas — Pinout và cấu hình bốn board

*Know Your Hardware, Know Your Environment*

---

## 02.1. Từ development board đến Development Environment

![Các development board ESP32 của tác giả](images/02-01-boards.jpg)

*Hình 02.1 — Các development board ESP32 của tác giả.*

Ở hai chương trước, chúng ta đã tìm hiểu những thành phần bên trong ESP32, cách chúng được đưa lên một development board và những gì xảy ra kể từ khi board được cấp nguồn.

Đến đây, chúng ta đã có phần cứng.

Nhưng ESP32 không thể trực tiếp hiểu một đoạn chương trình C++ như:

```cpp
digitalWrite(4, HIGH);
```

CPU bên trong ESP32 chỉ thực thi những lệnh máy thuộc kiến trúc tập lệnh của nó.

Để biến một chương trình mà con người có thể đọc thành một chương trình mà ESP32 có thể thực thi, chúng ta cần một tập hợp các công cụ phần mềm.

Tập hợp ấy tạo thành **Development Environment — môi trường phát triển**, gọi tắt là DE trong cuốn sách này.

### Những thành phần của môi trường phát triển

Hãy quan sát sơ đồ sau:

![Kiến trúc DE](images/02-02-de.svg)

*Hình 02.2 — PlatformIO điều phối các thành phần của môi trường phát triển.*

Bên cạnh các tầng phần mềm trên còn có compiler, linker và các công cụ tạo firmware, nạp firmware, giao tiếp với development board.

Mỗi thành phần đảm nhận một công việc khác nhau.

### Visual Studio Code

**Visual Studio Code**, thường được gọi là VS Code, là nơi chúng ta viết và chỉnh sửa chương trình.

Nó cung cấp trình soạn thảo code, tìm kiếm, điều hướng giữa các tệp, gợi ý cú pháp và nhiều công cụ hỗ trợ quá trình lập trình.

Tuy nhiên, bản thân VS Code không phải là compiler dành cho ESP32.

Nếu chỉ cài VS Code, chúng ta chưa có đủ công cụ cần thiết để xây dựng firmware.

### PlatformIO

PlatformIO đảm nhận phần lớn công việc tổ chức môi trường phát triển.

Thay vì phải tự tải compiler, tìm framework, thiết lập đường dẫn thư viện, viết lệnh build và gọi công cụ nạp firmware, chúng ta mô tả môi trường cần sử dụng bằng một tệp cấu hình.

PlatformIO sẽ điều phối các công cụ tương ứng.

Điều đặc biệt hữu ích là PlatformIO không chỉ dành cho ESP32. Nó hỗ trợ nhiều họ vi điều khiển và nhiều framework khác nhau.

### Espressif32

Trong hệ sinh thái PlatformIO, các họ phần cứng được hỗ trợ thông qua những **development platform**.

Development platform mà chúng ta sử dụng có tên:

```ini
platform = espressif32
```

Platform này cung cấp hoặc quản lý các thành phần cần thiết để xây dựng firmware cho các chip ESP32, bao gồm cấu hình board, toolchain, framework và công cụ nạp chương trình. [1]

### Arduino-ESP32

Arduino-ESP32 là framework do Espressif phát triển để cung cấp môi trường lập trình Arduino trên các chip ESP32.

Những hàm quen thuộc như:

```cpp
pinMode()
digitalWrite()
digitalRead()
delay()
millis()
```

được cung cấp thông qua framework này.

Arduino-ESP32 cũng cung cấp nhiều API và thư viện dành riêng cho các khả năng của ESP32, chẳng hạn Wi-Fi, Bluetooth, PWM, timer và các ngoại vi giao tiếp.

Đây sẽ là framework chính của Volume I.

### ESP-IDF

ESP-IDF là framework phát triển chính thức của Espressif dành cho các dòng chip ESP32.

Nó cung cấp các driver, thành phần hệ thống, giao tiếp mạng, quản lý bộ nhớ và nhiều cơ chế phần mềm mà Arduino-ESP32 sử dụng.

Có thể hình dung Arduino-ESP32 như một lớp giao diện thuận tiện được xây dựng trên nền tảng ESP-IDF.

Chẳng hạn, khi gọi một hàm Arduino để cấu hình GPIO, công việc cuối cùng vẫn là thay đổi trạng thái cấu hình của phần cứng bên trong ESP32. Framework giúp chúng ta thực hiện công việc ấy mà không cần trực tiếp thao tác với từng thanh ghi.

Điều đó không có nghĩa là những gì nằm bên dưới Arduino không quan trọng.

Ngược lại, hiểu phần cứng và cơ chế bên dưới là một trong những mục tiêu chính của cuốn sách này.

### Compiler và toolchain

ESP32 Classic và ESP32-S3 sử dụng kiến trúc Xtensa, trong khi ESP32-C3 sử dụng kiến trúc RISC-V.

Chúng không thực thi cùng một loại mã máy.

Vì vậy, mặc dù một chương trình C++ có thể được viết giống nhau cho cả ba họ chip, quá trình biên dịch sẽ sử dụng toolchain tương ứng với kiến trúc của chip mục tiêu.

![Hai toolchain](images/02-03-toolchains.svg)

*Hình 02.3 — Cùng mã nguồn C++ được xây dựng thành firmware riêng cho các SoC mục tiêu.*

Trong quá trình xây dựng chương trình, compiler dịch mã nguồn thành mã máy và các object file. Linker kết hợp chương trình của chúng ta với những thành phần cần thiết của framework, tạo ra chương trình có thể được xử lý thành firmware để nạp vào Flash.

PlatformIO giúp thực hiện toàn bộ chuỗi công việc đó.

Chúng ta không cần tự lựa chọn compiler mỗi lần chuyển từ ESP32-S3 sang ESP32-C3. Việc lựa chọn phần cứng trong cấu hình project sẽ cung cấp thông tin cần thiết cho hệ thống build.

### Một tệp nhỏ mô tả cả môi trường

Trong một project PlatformIO, môi trường phát triển được mô tả bằng tệp:

```text
platformio.ini
```

Một cấu hình đơn giản có thể trông như sau:

```ini
[env:classic]
platform = espressif32
board = esp32dev
framework = arduino
```

Ba dòng cấu hình chính trả lời ba câu hỏi khác nhau:

| Thành phần | Câu hỏi |
|---|---|
| `platform` | Chúng ta sử dụng nền tảng phát triển nào? |
| `board` | Chúng ta đang xây dựng firmware cho phần cứng nào? |
| `framework` | Chúng ta sử dụng hệ API và môi trường lập trình nào? |

PlatformIO đọc các thông tin này để thiết lập quá trình xây dựng firmware. [1]

Nhưng cấu hình trên vẫn còn thiếu một thông tin quan trọng.

**Phiên bản.**

---

## 02.2. Vì sao cuốn sách chọn môi trường phát triển này?

### Arduino IDE hay PlatformIO?

Arduino IDE là một môi trường phát triển thuận tiện để bắt đầu lập trình vi điều khiển.

Với một chương trình nhỏ, quá trình làm việc thường rất đơn giản: chọn board, chọn cổng giao tiếp, viết chương trình rồi nhấn nút Upload.

PlatformIO không loại bỏ sự đơn giản ấy, nhưng tổ chức project theo một cách khác.

Thông tin về board, framework và các thiết lập build được lưu trong một tệp văn bản cùng với chương trình.

Điều này đặc biệt hữu ích khi chúng ta làm việc với nhiều loại board.

Hãy tưởng tượng một chương trình cần được chạy trên cả ESP32 Classic, ESP32-S3 và ESP32-C3.

Thay vì phải ghi nhớ những lựa chọn đã thực hiện trong giao diện của một phần mềm, chúng ta có thể mô tả từng môi trường bằng cấu hình cụ thể.

Bản thân tệp cấu hình cũng trở thành một phần của project.

Đối với một cuốn sách kỹ thuật, đây là một ưu điểm lớn: cấu hình có thể được in trên giấy cùng với chương trình.

Độc giả không phải đoán xem tác giả đã chọn những tùy chọn nào trong một menu từ nhiều năm trước.

### Arduino-ESP32 hay ESP-IDF?

Nếu ESP-IDF là framework chính thức dành cho ESP32, tại sao chúng ta không sử dụng nó trực tiếp?

Hãy xem xét việc tạo một tín hiệu PWM.

Arduino-ESP32 cung cấp các hàm giúp thiết lập và điều khiển tín hiệu PWM mà không cần độc giả tự quản lý toàn bộ cấu trúc driver bên dưới.

Điều đó cho phép chúng ta dành nhiều thời gian hơn để tìm hiểu những câu hỏi thực sự quan trọng:

Tần số PWM ảnh hưởng như thế nào đến độ phân giải? Tại sao nhiều đầu ra PWM có thể phải chia sẻ tài nguyên phần cứng? Vì sao một tín hiệu PWM không phải là điện áp analog thực sự?

Sử dụng một API đơn giản không ngăn cản chúng ta tìm hiểu những cơ chế phức tạp.

Đây chính là triết lý của Volume I:

> **Simple API, deep understanding.**

Trong những trường hợp Arduino-ESP32 không cung cấp chức năng cần thiết, cuốn sách có thể sử dụng một số API từ ESP-IDF hoặc các thành phần hệ thống đi kèm.

Tuy nhiên, chúng ta sẽ không học hai hệ API song song chỉ để thực hiện cùng một công việc.

### Một vấn đề của những cuốn sách lập trình

Phần cứng có thể tồn tại trong nhiều năm mà không thay đổi.

Phần mềm thì không.

Một chiếc ESP32 được mua hôm nay có thể vẫn thực hiện chính xác những lệnh máy mà nó thực hiện sau mười năm. Nhưng framework được sử dụng để viết chương trình cho nó có thể đã trải qua nhiều lần thay đổi.

Hãy lấy một ví dụ từ lịch sử phát triển của Arduino-ESP32.

Trong thế hệ 2.x, một cách thiết lập PWM bằng ngoại vi LEDC là:

```cpp
ledcSetup(0, 1000, 8);
ledcAttachPin(4, 0);
ledcWrite(0, 128);
```

Khi Arduino-ESP32 chuyển sang thế hệ 3.x, API LEDC được thiết kế lại.

Đoạn chương trình tương ứng trở thành:

```cpp
ledcAttach(4, 1000, 8);
ledcWrite(4, 128);
```

Ngoài việc giảm số thao tác, API mới còn thay đổi cách tham chiếu từ channel sang GPIO trong những hàm này. [2]

Cả hai đoạn chương trình đều hướng tới việc tạo ra một tín hiệu PWM tương tự.

Phần cứng thực hiện PWM vẫn tồn tại trên chip.

Nhưng cách chúng ta yêu cầu phần cứng thực hiện công việc đã thay đổi.

Một chương trình đúng ở thời điểm được viết có thể trở thành một chương trình không biên dịch được nếu sử dụng framework thuộc thế hệ khác.

### Bối cảnh tại thời điểm biên soạn

Vào ngày 13 tháng 12 năm 2026, Arduino-ESP32 đã trải qua ba thế hệ API đáng chú ý đối với phạm vi cuốn sách.

![Các thế hệ Arduino-ESP32](images/02-04-api-timeline.svg)

*Hình 02.4 — Các thế hệ Arduino-ESP32 và phiên bản được lựa chọn cho Volume I.* [2, 3, 4]

| Thế hệ | Nền ESP-IDF | Đặc điểm |
|---|---|---|
| Arduino-ESP32 2.x | 4.4 | Nhiều ví dụ và tài liệu cũ |
| Arduino-ESP32 3.x | 5.x | Nhiều API được thiết kế lại |
| Arduino-ESP32 4.0 | 6.1 | Tiếp tục thay đổi API và các thành phần hệ thống |

Arduino-ESP32 3.3.12 được phát hành vào ngày 18 tháng 9 năm 2026, dựa trên ESP-IDF 5.5.5.

Ngày 19 tháng 10 năm 2026, PlatformIO phát hành development platform Espressif32 8.0.0, cung cấp Arduino-ESP32 thuộc phiên bản tương ứng.

Ngày 19 tháng 11 năm 2026, Arduino-ESP32 4.0.0 được phát hành, mở đầu một thế hệ API mới. [3, 4, 5]

Arduino-ESP32 4.0 mang đến nhiều thay đổi, trong đó có những thay đổi đáng kể đối với Bluetooth và BLE.

Tại thời điểm này, chúng ta đứng trước một lựa chọn: sử dụng thế hệ mới nhất, hay sử dụng một phiên bản đã trải qua nhiều lần hoàn thiện của thế hệ trước?

Cuốn sách lựa chọn phương án thứ hai.

Arduino-ESP32 3.3.12 đủ hiện đại để tiếp cận các API thế hệ 3.x, đồng thời tránh việc phải xây dựng toàn bộ nội dung trên phiên bản đầu tiên của một thế hệ API vừa xuất hiện.

Với một dự án phần mềm, chúng ta có thể quyết định nâng cấp framework khi có những tính năng mới.

Với một cuốn sách in, chúng ta cần một môi trường tham chiếu nhất quán hơn.

Một chương trình ở Chương 08 không nên sử dụng một thế hệ API, trong khi chương trình ở Chương 33 lại sử dụng một thế hệ khác chỉ vì framework đã được cập nhật trong khoảng thời gian biên soạn hai chương.

### Development Environment Lock

**ESP32 Handbook — Volume I sử dụng môi trường phát triển được xác định như sau:**

```yaml
edition: Volume I
freeze_date: 2026-12-13
platform: espressif32@8.0.0
framework: arduino
arduino_core: 3.3.12
underlying_esp_idf: 5.5.5
```

Trong các project của cuốn sách, phiên bản development platform được chỉ định trực tiếp:

```ini
platform = espressif32@8.0.0
framework = arduino
```

PlatformIO sử dụng thông tin phiên bản này để lựa chọn development platform và các package phụ thuộc tương ứng. [5]

Các thành phần như VS Code có thể được cập nhật mà không nhất thiết phải thay đổi phiên bản framework dùng để xây dựng firmware.

Điều quan trọng nhất là duy trì một hệ API và cấu hình phần cứng thống nhất trong toàn bộ cuốn sách.

Chúng ta không lựa chọn môi trường này vì nó sẽ mãi mãi là phiên bản mới nhất.

Chúng ta lựa chọn nó để những kiến thức, cấu hình và chương trình ở tất cả các chương có thể hoạt động cùng nhau.

---

## 02.3. Cách đọc Board Atlas

Một trong những tài liệu hữu ích nhất khi làm việc với vi điều khiển là **pinout**.

Pinout cho biết vị trí của các chân trên một thiết bị và những chức năng mà các chân đó có thể đảm nhận.

Tuy nhiên, trên ESP32, một sơ đồ pinout không chỉ đơn giản là một bảng tên chân.

### Ba cách gọi một chân

Hãy lấy một chân trên ESP32 Classic làm ví dụ.

Trên PCB, nó có thể được in với ký hiệu:

```text
D21
```

Trong tài liệu kỹ thuật, chân này được gọi là:

```text
GPIO21
```

Trong framework Arduino-ESP32, nó còn có thể được tham chiếu bằng tên:

```cpp
SDA
```

Với cấu hình board Classic được sử dụng trong cuốn sách, `SDA` có giá trị bằng 21.

Ba cách gọi trên có thể cùng chỉ tới một chân vật lý.

Nhưng chúng biểu diễn ba loại thông tin khác nhau:

| Tên gọi | Ý nghĩa |
|---|---|
| `D21` | Ký hiệu in trên PCB |
| `GPIO21` | Số GPIO của SoC |
| `SDA` | Tên chức năng mặc định do framework định nghĩa |

Tên `SDA` không có nghĩa GPIO21 chỉ có thể được sử dụng cho I²C.

Chúng ta vẫn có thể sử dụng GPIO21 như một chân digital thông thường, hoặc ánh xạ nó tới những chức năng khác được phần cứng hỗ trợ.

![Ba cách gọi một chân](images/02-05-pin-names.svg)

*Hình 02.5 — Ba lớp thông tin về cùng một chân: silkscreen, GPIO và tên mặc định trong Arduino.*

### Một chân có thể có nhiều chức năng

Như đã tìm hiểu ở Chương 00, GPIO matrix cho phép nhiều tín hiệu ngoại vi bên trong ESP32 được ánh xạ tới những GPIO khác nhau.

Chẳng hạn, thay vì sử dụng chân I²C mặc định của ESP32 Classic, chúng ta có thể lựa chọn một cặp chân thích hợp khác.

Nhưng không phải mọi chức năng đều có thể được di chuyển tự do.

ADC, DAC và cảm biến điện dung sử dụng những mạch điện được kết nối với các pad phần cứng cụ thể.

Ngoài ra, một số GPIO có thể đã được sử dụng bởi bộ nhớ Flash, PSRAM, cổng USB hoặc những linh kiện được tích hợp ngay trên board.

Vì thế, khi lựa chọn một GPIO, chúng ta cần trả lời ba câu hỏi:

1. GPIO đó có tồn tại trên SoC không?
2. GPIO đó có được đưa ra ngoài development board không?
3. GPIO đó có đang thực hiện một chức năng quan trọng khác không?

Chỉ biết câu trả lời cho câu hỏi đầu tiên là chưa đủ.

### Hệ thống ký hiệu của Board Atlas

Các sơ đồ trong chương sử dụng một hệ thống ký hiệu thống nhất.

| Ký hiệu | Chức năng |
|---|---|
| `GPIO` | Chân digital |
| `ADC1`, `ADC2` | Đầu vào bộ chuyển đổi analog–digital |
| `DAC` | Đầu ra analog |
| `TOUCH` | Cảm biến điện dung |
| `RTC` | Chân thuộc hệ thống RTC GPIO |
| `BOOT` | Chân hoặc nút liên quan đến khởi động |
| `STRAP` | Strapping pin |
| `IN` | Chỉ hỗ trợ digital input |
| `USB` | Đường tín hiệu USB |
| `MEM` | Chân đang được sử dụng cho bộ nhớ |
| `PWR` | Chân nguồn |
| `GND` | Ground |

![Legend pinout](images/02-06-legend.svg)

*Hình 02.6 — Hệ thống ký hiệu trên các sơ đồ pinout.*

Những chức năng có thể được ánh xạ tương đối linh hoạt qua GPIO matrix, chẳng hạn PWM hoặc các tín hiệu UART, sẽ không được lặp lại bên cạnh mọi chân có khả năng sử dụng chúng.

Nếu làm như vậy, phần lớn sơ đồ sẽ nhanh chóng biến thành một bức tường chữ.

Thay vào đó, chúng ta biểu diễn các chức năng phần cứng cố định, những kết nối trên PCB và các ánh xạ mặc định quan trọng.

Mọi sơ đồ mặt trước trong chương đều sử dụng cùng một hướng quan sát:

```text
        Anten
          ▲

      ┌────────┐
      │        │
      │  ESP32 │
      │        │
      └────────┘

          ▼
       Cổng USB
```

Khi quan sát mặt sau của board, hai hàng chân sẽ đổi vị trí trái–phải nếu giữ nguyên hướng USB. Sơ đồ mặt sau sẽ được đánh dấu riêng; ở Hình 02.16, cổng USB được đặt phía trên để thuận tiện đọc ký hiệu PCB.

---

## 02.4. ESP32 Classic — Development Board 30P

*The original ESP32 experience*

![Hai ESP32 Classic](images/02-07-classic.jpg)

*Hình 02.7 — Hai ESP32 Classic 30P của tác giả: CH340C USB Type-C và CP2102 Micro-USB.*

ESP32 Classic là một trong những dòng ESP32 quen thuộc nhất với cộng đồng điện tử.

Kiểu development board 30 chân thường được bán dưới những tên như ESP32 DevKit V1, ESP32-WROOM-32 Development Board hoặc đơn giản là ESP32 30P.

Tại Việt Nam, có thể tìm thấy nhiều biến thể sử dụng USB Type-C hoặc Micro-USB, với các chip USB-to-UART khác nhau. [6]

Đây cũng là board duy nhất trong bốn dòng được lựa chọn hỗ trợ cả Bluetooth Classic và DAC tích hợp.

### Nhận diện board

Hai biến thể trong hình có bố trí chân tương đương nhưng sử dụng các linh kiện giao tiếp USB khác nhau.

| Đặc điểm | Biến thể 1 | Biến thể 2 |
|---|---|---|
| Cổng USB | Type-C | Micro-USB |
| USB-to-UART | CH340C | CP2102 |
| Số chân header | 30 | 30 |
| Nút khởi động | BOOT | BOOT |
| Nút reset | EN | EN |

CH340C và CP2102 đều thực hiện việc chuyển đổi dữ liệu giữa USB của máy tính và UART của ESP32.

Chúng không phải là CPU chạy chương trình của chúng ta.

Do đó, việc thay đổi CH340C thành CP2102 không làm thay đổi kiến trúc CPU, số lượng ngoại vi hoặc hệ API của ESP32.

### Thông số kỹ thuật

| Thành phần | Thông số |
|---|---|
| SoC mục tiêu | ESP32-D0WD-V3 |
| CPU | Dual-core Xtensa LX6 |
| Tần số CPU tối đa | 240 MHz |
| SRAM nội | 520 KB |
| Flash mục tiêu | 4 MB |
| PSRAM | Không sử dụng |
| Wi-Fi | 2,4 GHz, 802.11 b/g/n |
| Bluetooth | Classic và LE |
| Mức logic | 3,3 V |
| Số chân header | 30 |
| Số GPIO trên header | 25 |

### Pinout vật lý

![Pinout Classic 30P](images/02-08-classic-pinout.svg)

*Hình 02.8 — Pinout ESP32 Classic 30P; mặt linh kiện, USB ở dưới.* [7, 8, 9]

Bảng sau biểu diễn hai hàng chân theo thứ tự từ trên xuống, khi nhìn vào mặt linh kiện và đặt cổng USB ở phía dưới.

| Hàng trái | Hàng phải |
|---|---|
| EN | GPIO23 |
| GPIO36 — VP | GPIO22 |
| GPIO39 — VN | GPIO1 — TX0 |
| GPIO34 | GPIO3 — RX0 |
| GPIO35 | GPIO21 |
| GPIO32 | GPIO19 |
| GPIO33 | GPIO18 |
| GPIO25 | GPIO5 |
| GPIO26 | GPIO17 |
| GPIO27 | GPIO16 |
| GPIO14 | GPIO4 |
| GPIO12 | GPIO2 |
| GPIO13 | GPIO15 |
| GND | GND |
| VIN | 3V3 |

Trên một số PCB, GPIO17 và GPIO16 được in lần lượt dưới dạng `TX2` và `RX2`.

Điều này sẽ dẫn đến một điểm thú vị khi chúng ta tìm hiểu ánh xạ UART mặc định.

### Các chân analog và cảm biến điện dung

| Chức năng | GPIO |
|---|---|
| ADC1 | 32, 33, 34, 35, 36, 39 |
| ADC2 | 2, 4, 12, 13, 14, 15, 25, 26, 27 |
| DAC | 25, 26 |
| TOUCH | 2, 4, 12, 13, 14, 15, 27, 32, 33 |

Bảng chỉ liệt kê các GPIO được đưa ra header của board 30P này.

ESP32 còn có những kênh analog trên các GPIO không xuất hiện trong bảng pinout.

### Những chân chỉ có khả năng input

GPIO34, GPIO35, GPIO36 và GPIO39 là những chân **input-only**.

Chúng có thể được sử dụng để đọc tín hiệu digital hoặc analog nhưng không thể chủ động tạo tín hiệu digital đầu ra.

Chúng cũng không có điện trở pull-up và pull-down nội như nhiều GPIO khác.

![GPIO input-only](images/02-09-input-only.svg)

*Hình 02.9 — GPIO hai chiều và GPIO input-only, biểu diễn ở mức chức năng.*

Đây là những chân rất hữu ích khi kết nối biến trở, cảm biến analog hoặc những tín hiệu chỉ cần đọc.

Nhưng nếu muốn điều khiển một LED, chúng ta cần chọn GPIO khác.

### Strapping pin

Các strapping pin của ESP32 Classic bao gồm GPIO0, GPIO2, GPIO5, GPIO12 và GPIO15.

Trong số đó, GPIO0 thường được kết nối với nút BOOT thay vì được đưa ra header trên kiểu board 30P này.

GPIO12 cần được đặc biệt chú ý vì trạng thái của nó trong quá trình khởi động có thể ảnh hưởng tới lựa chọn điện áp nguồn dành cho giao tiếp Flash, tùy cấu hình của module và eFuse.

Các chân strapping không phải là những GPIO bị cấm sử dụng.

Chúng chỉ cần được sử dụng theo cách không làm thay đổi điều kiện khởi động cần thiết.

### ADC2 và Wi-Fi

ESP32 Classic có hai bộ ADC.

Tuy nhiên, ADC2 chia sẻ tài nguyên với hệ thống Wi-Fi. Việc sử dụng ADC2 có thể gặp hạn chế khi Wi-Fi đang hoạt động.

Khi cần đọc tín hiệu analog trong một chương trình sử dụng Wi-Fi, ADC1 thường là lựa chọn thuận tiện hơn.

Chúng ta sẽ tìm hiểu sâu hơn về vấn đề này tại Chương 07.

### Ánh xạ ngoại vi mặc định

Với Arduino-ESP32 3.3.12 và board variant `esp32`, các chân giao tiếp mặc định bao gồm:

| Ngoại vi | Tín hiệu | GPIO |
|---|---|---:|
| UART0 | TX | 1 |
| | RX | 3 |
| UART1 | TX | 27 |
| | RX | 26 |
| UART2 | TX | 25 |
| | RX | 4 |
| I²C | SDA | 21 |
| | SCL | 22 |
| SPI | MOSI | 23 |
| | MISO | 19 |
| | SCK | 18 |
| | SS | 5 |

**Một chi tiết đáng chú ý:**

Trên nhiều ESP32 Classic 30P, nhà sản xuất in `TX2` tại GPIO17 và `RX2` tại GPIO16.

Nhưng Arduino-ESP32 3.3.12 sử dụng GPIO25 và GPIO4 làm ánh xạ mặc định của UART2.

Chữ in trên PCB không tự thay đổi khi framework được cập nhật.

Nếu muốn sử dụng UART2 trên cặp chân mang nhãn `TX2` và `RX2` của board, chúng ta có thể chỉ định GPIO một cách rõ ràng:

```cpp
Serial2.begin(115200, SERIAL_8N1, 16, 17);
```

Trong ví dụ này, GPIO16 là RX và GPIO17 là TX.

Đây là một ví dụ thực tế cho thấy tên chức năng in trên PCB và ánh xạ mặc định của framework không nhất thiết phải giống nhau. [8, 9]

### Cấu hình PlatformIO

```ini
[env:esp32_classic]
platform = espressif32@8.0.0
board = esp32dev
framework = arduino

monitor_speed = 115200
monitor_rts = 0
monitor_dtr = 0
```

Cấu hình `esp32dev` sử dụng board variant `esp32`, tần số CPU 240 MHz và dung lượng Flash mặc định 4 MB. [10]

Cả hai biến thể CH340C và CP2102 có thể sử dụng cùng cấu hình này.

Sự khác biệt về chip USB-to-UART chủ yếu ảnh hưởng đến cách máy tính giao tiếp với board, bao gồm driver USB tương ứng.

---

## 02.5. ESP32-S3 DevKit N16R8 — Development Board 44P

*More memory, more connections*

![Các ESP32-S3 DevKit N16R8](images/02-10-s3-devkit.jpg)

*Hình 02.10 — ESP32-S3 DevKit N16R8 của tác giả, với các biến thể module và anten.*

Nếu ESP32 Classic đại diện cho trải nghiệm ESP32 truyền thống, ESP32-S3 DevKit N16R8 là board hướng tới những chương trình cần nhiều tài nguyên hơn.

Điểm dễ nhận biết nhất của board này là kích thước lớn, hai hàng chân dài và hai cổng USB Type-C.

Nhưng điểm đáng giá nhất của nó có thể không nhìn thấy từ bên ngoài.

Đó là 8 MB PSRAM.

### Nhận diện board

Board mục tiêu có kiểu thiết kế tương đồng với dòng YD-ESP32-S3 của VCC-GND Studio.

Những đặc điểm nhận diện bao gồm hai hàng header 22 chân, hai cổng USB Type-C, LED RGB, các LED trạng thái và những solder jumper mang nhãn `RGB` và `IN-OUT`. [11]

Kiểu board N16R8 hai cổng USB cũng xuất hiện tại nhiều nhà phân phối linh kiện ở Việt Nam.

### Thông số kỹ thuật

| Thành phần | Thông số |
|---|---|
| SoC | ESP32-S3 |
| CPU | Dual-core Xtensa LX7 |
| Tần số CPU tối đa | 240 MHz |
| SRAM nội | 512 KB |
| Flash | 16 MB |
| Flash interface mục tiêu | Quad SPI |
| PSRAM | 8 MB |
| PSRAM interface mục tiêu | Octal SPI |
| Wi-Fi | 2,4 GHz, 802.11 b/g/n |
| Bluetooth | LE |
| USB | USB OTG và USB Serial/JTAG |
| Số chân header | 44 |
| Số vị trí GPIO trên header | 36 |

### Hai cổng USB

![Hai cổng USB](images/02-11-usb-photo.jpg)

*Hình 02.11a — Hai cổng USB Type-C trên board S3 DevKit.*

![Hai đường USB](images/02-11-usb-paths.svg)

*Hình 02.11b — Hai cổng USB có hai đường giao tiếp khác nhau.*

Trên kiểu PCB đang xét, khi đặt anten hướng lên trên:

- Cổng USB bên trái kết nối với ngoại vi USB tích hợp trong ESP32-S3.
- Cổng USB bên phải kết nối với chip USB-to-UART.

Cổng USB-to-UART cung cấp một đường giao tiếp nối tiếp quen thuộc, tương tự cách ESP32 Classic giao tiếp với máy tính.

Cổng native USB cho phép ESP32-S3 giao tiếp trực tiếp bằng phần cứng USB tích hợp của nó.

Native USB có thể phục vụ những chức năng khác nhau tùy cách cấu hình firmware, chẳng hạn giao tiếp USB Serial/JTAG hoặc sử dụng ngoại vi USB OTG.

Một cổng USB Type-C không tự xác định chức năng mà firmware đang sử dụng.

### LED và solder jumper

Trên PCB có một LED RGB địa chỉ hóa, cùng các LED trạng thái liên quan đến nguồn và giao tiếp nối tiếp.

LED RGB thường được điều khiển qua GPIO48 trên kiểu board này.

Nó không hoạt động giống một LED đơn sắc được nối trực tiếp với GPIO. Để lựa chọn màu sắc, firmware cần tạo ra tín hiệu dữ liệu theo giao thức của LED.

Bên cạnh đó, board còn có các solder jumper.

| Jumper | Vai trò trên thiết kế tham chiếu |
|---|---|
| `RGB` | Liên quan tới kết nối điều khiển LED RGB |
| `IN-OUT` | Thay đổi đường kết nối nguồn giữa USB và chân 5V |
| `USB-OTG` | Có thể liên kết các đường VBUS của hai cổng USB |

Không cần thay đổi các jumper này để bắt đầu lập trình ESP32-S3.

Đặc biệt, jumper liên quan tới nguồn không nên được nối tắt chỉ vì tên của nó xuất hiện trên PCB. Cách thiết kế đường nguồn có thể khác nhau giữa những phiên bản board. [11]

### Pinout vật lý

![Pinout S3 DevKit N16R8](images/02-12-s3-devkit-pinout.svg)

*Hình 02.12 — Pinout ESP32-S3 DevKit N16R8 44P.* [11, 12, 13]

| Hàng trái | Hàng phải |
|---|---|
| 3V3 | GND |
| 3V3 | GPIO43 — TX |
| RST | GPIO44 — RX |
| GPIO4 | GPIO1 |
| GPIO5 | GPIO2 |
| GPIO6 | GPIO42 |
| GPIO7 | GPIO41 |
| GPIO15 | GPIO40 |
| GPIO16 | GPIO39 |
| GPIO17 | GPIO38 |
| GPIO18 | GPIO37 |
| GPIO8 | GPIO36 |
| GPIO3 | GPIO35 |
| GPIO46 | GPIO0 |
| GPIO9 | GPIO45 |
| GPIO10 | GPIO48 |
| GPIO11 | GPIO47 |
| GPIO12 | GPIO21 |
| GPIO13 | GPIO20 |
| GPIO14 | GPIO19 |
| 5V | GND |
| GND | GND |

### Các chân analog

| Chức năng | GPIO |
|---|---|
| ADC1 | 1–10 |
| ADC2 | 11–20 |
| TOUCH | 1–14 |
| RTC GPIO | 0–21 |
| DAC | Không có |

GPIO19 và GPIO20 đồng thời là các đường dữ liệu của native USB.

Nếu đang sử dụng native USB, chúng ta không nên tùy tiện cấu hình lại hai chân này thành GPIO hoặc ADC.

### Ba GPIO đang bị chiếm bởi PSRAM

Hãy quan sát GPIO35, GPIO36 và GPIO37 trên sơ đồ pinout.

Chúng được đưa ra header giống những GPIO thông thường.

Tuy nhiên, phiên bản N16R8 sử dụng Octal SPI PSRAM.

Để truyền dữ liệu qua giao tiếp Octal SPI, bộ nhớ cần sử dụng thêm những đường tín hiệu mà phiên bản Quad SPI không cần.

Trên ESP32-S3 có Octal PSRAM, GPIO33–37 được sử dụng cho các chức năng bộ nhớ tương ứng.

Trong số đó, GPIO35, GPIO36 và GPIO37 xuất hiện trên header của board này.

![Quad và Octal PSRAM](images/02-13-memory.svg)

*Hình 02.13a — Octal PSRAM cần thêm các đường tín hiệu bộ nhớ GPIO33–37.* [12]

Chúng ta không sử dụng ba chân GPIO35–37 cho thiết bị bên ngoài trên board N16R8.

Việc một chân xuất hiện trên development board không có nghĩa nó đang rảnh.

Đây cũng là lý do không thể sử dụng nguyên vẹn một sơ đồ pinout chung cho mọi ESP32-S3. [12]

### Strapping pin

ESP32-S3 có bốn strapping pin:

```text
GPIO0
GPIO3
GPIO45
GPIO46
```

GPIO0 liên quan đến việc lựa chọn chế độ khởi động và được kết nối với nút BOOT.

GPIO45 có vai trò trong lựa chọn cấu hình điện áp giao tiếp bộ nhớ, tùy các thiết lập phần cứng và eFuse.

GPIO3 và GPIO46 cũng tham gia những thiết lập được lấy mẫu trong quá trình khởi động.

Có một điểm đáng chú ý về GPIO46.

Nhiều sơ đồ pinout trên Internet đánh dấu GPIO46 của ESP32-S3 là input-only.

Tuy nhiên, ESP32-S3 không có nhóm GPIO chỉ hỗ trợ input theo cách ESP32 Classic có. Trong mã nguồn ESP-IDF 5.5.5, tập GPIO hỗ trợ output của ESP32-S3 được xác định bằng toàn bộ tập GPIO hợp lệ.

GPIO46 là một strapping pin cần sử dụng cẩn thận, nhưng không vì thế mà trở thành chân input-only. [14]

### Ánh xạ ngoại vi mặc định

| Ngoại vi | Tín hiệu | GPIO |
|---|---|---:|
| UART0 | TX | 43 |
| | RX | 44 |
| UART1 | TX | 16 |
| | RX | 15 |
| UART2 | TX | 20 |
| | RX | 19 |
| I²C | SDA | 8 |
| | SCL | 9 |
| SPI | MOSI | 11 |
| | MISO | 13 |
| | SCK | 12 |
| | SS | 10 |
| Native USB | D− | 19 |
| | D+ | 20 |

Một lần nữa, chúng ta gặp sự trùng lặp chức năng.

Ánh xạ mặc định của UART2 sử dụng chính hai GPIO được native USB sử dụng.

Khi cần sử dụng đồng thời native USB và UART2, chúng ta phải lựa chọn một cặp GPIO phù hợp khác cho UART2. [9, 13]

### Cấu hình PlatformIO

PlatformIO cung cấp cấu hình board `esp32-s3-devkitc-1`.

Tuy nhiên, trong Espressif32 8.0.0, cấu hình này mặc định mô tả phiên bản có 8 MB Flash và không có PSRAM.

Board N16R8 của chúng ta có cấu hình bộ nhớ khác. Do đó, cần bổ sung một số thiết lập. [15]

```ini
[env:esp32_s3_n16r8]
platform = espressif32@8.0.0
board = esp32-s3-devkitc-1
framework = arduino

board_build.flash_mode = qio
board_build.psram_type = opi
board_build.arduino.memory_type = qio_opi

board_upload.flash_size = 16MB
board_upload.maximum_size = 16777216
board_build.partitions = default_16MB.csv

build_flags =
    -DBOARD_HAS_PSRAM
    -DARDUINO_USB_CDC_ON_BOOT=0

monitor_speed = 115200
monitor_rts = 0
monitor_dtr = 0
```

Những thiết lập bổ sung mô tả cấu hình Quad SPI Flash kết hợp với Octal SPI PSRAM, kích thước Flash và cách framework sử dụng bộ nhớ. [16]

Tệp `default_16MB.csv` là bảng phân vùng được cung cấp sẵn trong Arduino-ESP32, không phải một tệp mà chúng ta cần tự tạo.

Nó chia không gian Flash 16 MB thành các vùng phục vụ chương trình, dữ liệu và những chức năng hệ thống khác. [17]

Điều đó cũng có nghĩa là dung lượng tối đa của một chương trình không nhất thiết bằng toàn bộ 16 MB Flash.

Chúng ta sẽ trở lại với vấn đề phân vùng bộ nhớ trong những chương sau.

Thiết lập:

```ini
-DARDUINO_USB_CDC_ON_BOOT=0
```

giữ đối tượng `Serial` sử dụng UART0.

Với cấu hình mặc định này, cổng USB-to-UART bên phải là cổng được sử dụng để nạp chương trình và quan sát Serial Monitor trong các ví dụ thông thường.

### USB CDC — Một cái tên `Serial`, nhiều đường dữ liệu

Khi nhìn vào hai cổng USB trên board S3, một câu hỏi rất tự nhiên xuất hiện: nếu chúng ta gọi `Serial.println()`, dữ liệu sẽ xuất hiện ở cổng nào?

Câu trả lời không nằm trong hình dạng của cổng USB mà nằm trong cấu hình khi biên dịch firmware.

**CDC — Communications Device Class** là một lớp thiết bị trong chuẩn USB. Với giao diện CDC phục vụ giao tiếp nối tiếp, máy tính có thể nhìn thấy một cổng serial ảo, mặc dù dữ liệu không nhất thiết đi qua một bộ UART vật lý.

Trong `build_flags`, tiền tố `-D` là tùy chọn của compiler dùng để định nghĩa một macro. Chẳng hạn, `-DARDUINO_USB_CDC_ON_BOOT=1` định nghĩa macro `ARDUINO_USB_CDC_ON_BOOT` có giá trị 1 trong quá trình biên dịch. `ON_BOOT` mô tả việc sử dụng USB CDC cho giao diện serial mặc định khi chương trình khởi động.

Arduino-ESP32 sử dụng hai macro sau để quyết định tên `Serial` sẽ đại diện cho đối tượng nào: [9]

| Build flag | Giá trị | Ý nghĩa |
|---|---:|---|
| `ARDUINO_USB_CDC_ON_BOOT` | 0 | `Serial` là `Serial0` (UART0) |
| | 1 | `Serial` dùng giao diện USB CDC |
| `ARDUINO_USB_MODE` | 1 | USB Serial/JTAG phần cứng (`HWCDCSerial` khi CDC bật) |
| | 0 | USB OTG với TinyUSB (`USBSerial` khi CDC bật trên S3) |

Cấu hình board `esp32-s3-devkitc-1` của platform đã định nghĩa `ARDUINO_USB_MODE=1`. [15] Vì vậy, khi sử dụng cấu hình đó, chỉ cần thay giá trị của macro CDC để lựa chọn giữa hai đường giao tiếp nối tiếp mặc định.

![Đường dữ liệu Serial theo CDC](images/02-13b-cdc-paths.svg)

*Hình 02.13b — Hai đường dữ liệu của cùng một lệnh `Serial.println()` trên S3 DevKit, với USB_MODE=1. Nét đậm là đường mà `Serial` sử dụng; đường còn lại vẫn tồn tại trên board.*

Trong trường hợp CDC bằng 0, dữ liệu từ `Serial` đi qua UART0, cặp chân TX43/RX44, IC USB-to-UART rồi đến máy tính. Khi CDC bằng 1 và USB_MODE bằng 1, dữ liệu đi qua bộ USB Serial/JTAG tích hợp, cặp GPIO19 (D−) và GPIO20 (D+), rồi tới cổng native USB.

Nếu lựa chọn USB_MODE bằng 0 trên S3 và bật CDC, `Serial` đi qua lớp USB CDC của TinyUSB và bộ điều khiển USB OTG, sử dụng cùng cặp đường USB native. ESP32-C3 không có ngoại vi USB OTG như S3, vì vậy cấu hình USB Serial/JTAG là lựa chọn của C3 trong cuốn sách này.

![Native USB: hai chế độ](images/02-13c-usb-mode.svg)

*Hình 02.13c — Với CDC=1, USB_MODE lựa chọn cách firmware sử dụng ngoại vi native USB của ESP32-S3.*

**Build flag không phải là công tắc vật lý bật hoặc tắt cổng USB.** Nó thay đổi ánh xạ của `Serial` và cách framework khởi tạo giao diện. Đối tượng `Serial0` vẫn đại diện cho UART0 trong cả hai cấu hình.

Do đó, việc nạp firmware thành công qua một cổng USB không đảm bảo rằng dữ liệu `Serial` của chương trình cũng xuất hiện ở cổng ấy. Khi Serial Monitor không hiển thị gì, hãy kiểm tra cổng đang cắm và ánh xạ `Serial` trước khi nghi ngờ chương trình.

---

## 02.6. ESP32-S3 SuperMini N4R2

*A smaller board, not a smaller processor*

![S3 SuperMini](images/02-14-s3-mini.jpg)

*Hình 02.14 — ESP32-S3 SuperMini N4R2 của tác giả.*

Hãy đặt ESP32-S3 SuperMini cạnh ESP32-S3 DevKit.

Sự khác biệt về kích thước là rất rõ ràng.

Nhưng hai board vẫn có cùng kiến trúc CPU Xtensa LX7 hai nhân và cùng tần số CPU tối đa.

SuperMini không nhất thiết sử dụng một phiên bản CPU yếu hơn chỉ vì PCB của nó nhỏ hơn.

Thay vào đó, nhà sản xuất lựa chọn một cấu hình bộ nhớ khác, bố trí linh kiện trực tiếp trên PCB và giảm số chân xuất hiện trên các hàng header.

### Nhận diện board

ESP32-S3 SuperMini N4R2 thường sử dụng SoC ESP32-S3FH4R2, trong đó Flash và PSRAM được tích hợp trong package của chip.

Điều này giúp thiết kế board nhỏ gọn hơn mà không cần sử dụng module WROOM lớn.

Có thể nhận diện kiểu thiết kế mục tiêu thông qua chip ESP32-S3 dạng QFN, anten ceramic nhỏ, hai nút RST và BOOT, cùng một cổng USB Type-C.

Tương tự ESP32-S3 DevKit N16R8, ESP32-S3 SuperMini được trang bị LED RGB địa chỉ hóa sử dụng GPIO48. Trên thiết kế SuperMini đang xét, GPIO48 còn được kết nối với một LED đơn sắc. Vì vậy, mặc dù GPIO48 được đưa ra solder pad ở mặt sau, nó không phải là một GPIO hoàn toàn không có kết nối trên PCB. [18, 19]

### Thông số kỹ thuật

| Thành phần | Thông số |
|---|---|
| SoC mục tiêu | ESP32-S3FH4R2 |
| CPU | Dual-core Xtensa LX7 |
| Tần số CPU tối đa | 240 MHz |
| SRAM nội | 512 KB |
| Flash | 4 MB |
| Flash interface | Quad SPI |
| PSRAM | 2 MB |
| PSRAM interface | Quad SPI |
| Wi-Fi | 2,4 GHz, 802.11 b/g/n |
| Bluetooth | LE |
| USB | Native USB |
| Số chân header | 18 |
| GPIO trên header | 15 |
| GPIO trên solder pad mặt sau | 20 |
| Tổng GPIO trên header và pad mặt sau | 35 |

### Pinout vật lý

![Pinout S3 SuperMini](images/02-15-s3-mini-pinout.svg)

*Hình 02.15 — Pinout mặt trước ESP32-S3 SuperMini N4R2.* [18, 19]

| Hàng trái | Hàng phải |
|---|---|
| GPIO8 | GPIO7 |
| GPIO9 | GPIO6 |
| GPIO10 | GPIO5 |
| GPIO11 | GPIO4 |
| GPIO12 | GPIO3 |
| GPIO13 | GPIO2 |
| 3V3 | GPIO1 |
| GND | GPIO44 — RX |
| 5V | GPIO43 — TX |

Những chân xuất hiện trên hai hàng header đủ để thực hiện nhiều ứng dụng sử dụng GPIO, ADC, I²C, SPI và UART.

Nhưng ESP32-S3 có nhiều GPIO hơn số chân mà chúng ta vừa liệt kê.

Những chân còn lại đã đi đâu?

### Phần còn lại nằm ở mặt sau

Một cách tiết kiệm diện tích PCB là đưa những kết nối ít được sử dụng tới các solder pad ở mặt sau của board.

![Ảnh mặt sau S3 SuperMini](images/02-16-s3-mini-back.jpg)

*Hình 02.16a — Mặt sau board S3 SuperMini của tác giả, USB hướng lên trên.*

![Pinout mặt sau S3 SuperMini](images/02-16-s3-mini-back.svg)

*Hình 02.16b — Vị trí 20 solder pad GPIO và hai pad B+/B−, nhìn từ mặt sau với USB ở trên.*

| Cột trái | Cột giữa | Cột phải |
|:---:|:---:|:---:|
| GPIO34 | GPIO38 | GPIO48 |
| GPIO33 | GPIO37 | GPIO47 |
| GPIO21 | GPIO36 | GPIO46 |
| GPIO18 | GPIO35 | GPIO45 |
| GPIO17 | | GPIO42 |
| GPIO16 | | GPIO41 |
| GPIO15 | | GPIO40 |
| GPIO14 | | GPIO39 |

| Nhóm pad | Chức năng |
|---|---|
| GPIO14–18 | Digital, ADC2; GPIO14 có TOUCH |
| GPIO21 | GPIO, RTC |
| GPIO33–38 | Digital |
| GPIO39–42 | Digital, các chức năng JTAG mặc định |
| GPIO45–46 | Strapping pin |
| GPIO47–48 | Digital; GPIO48 dùng chung với LED tích hợp |

Hai pad lớn `B+` và `B−` nằm gần cổng USB được dùng để kết nối pin lithium một cell trên thiết kế này, có mạch sạc tích hợp. Cần đúng loại pin và đúng cực tính; không cấp nguồn 5 V trực tiếp vào hai pad pin. [18, 19]

Một solder pad nhỏ có thể cung cấp khả năng kết nối điện tương tự một chân header, nhưng không thuận tiện bằng khi sử dụng breadboard và dây Dupont.

Vì vậy, trong các chương thực hành, chúng ta sẽ ưu tiên các GPIO trên header.

### Quad PSRAM và Octal PSRAM

Ở mục trước, chúng ta đã loại GPIO35, GPIO36 và GPIO37 khỏi danh sách những chân có thể sử dụng trên ESP32-S3 DevKit N16R8.

Nhưng trên ESP32-S3 SuperMini N4R2, tình hình lại khác.

SoC ESP32-S3FH4R2 sử dụng Quad SPI PSRAM tích hợp trong package.

Giao tiếp Quad SPI PSRAM không cần chiếm GPIO33–37 như giao tiếp Octal SPI PSRAM của phiên bản R8.

Do đó, các GPIO này vẫn có thể được sử dụng cho chức năng khác nếu được đưa ra ngoài board và không có kết nối phần cứng nào khác chiếm dụng chúng. [12]

Hai board cùng thuộc dòng ESP32-S3.

Một đoạn chương trình sử dụng GPIO35 có thể phù hợp với một board nhưng lại không phù hợp với board còn lại.

Đây là sự khác biệt về **cấu hình phần cứng**, không phải sự khác biệt về cú pháp lập trình.

### Ánh xạ ngoại vi mặc định

Do sử dụng cùng board variant `esp32s3`, ESP32-S3 SuperMini có những ánh xạ mặc định giống ESP32-S3 DevKit.

| Ngoại vi | Tín hiệu | GPIO |
|---|---|---:|
| UART0 | TX | 43 |
| | RX | 44 |
| UART1 | TX | 16 |
| | RX | 15 |
| UART2 | TX | 20 |
| | RX | 19 |
| I²C | SDA | 8 |
| | SCL | 9 |
| SPI | MOSI | 11 |
| | MISO | 13 |
| | SCK | 12 |
| | SS | 10 |

Tuy nhiên, không phải tất cả các chân mặc định đều thuận tiện để sử dụng trên SuperMini.

GPIO15 và GPIO16 nằm ở các pad mặt sau.

GPIO19 và GPIO20 được sử dụng cho cổng native USB.

Nếu cần thêm một UART, việc lựa chọn rõ ràng các GPIO khác trên header sẽ thuận tiện hơn.

Ví dụ, nếu GPIO1 và GPIO2 đang rảnh, chúng ta có thể sử dụng:

```cpp
Serial1.begin(115200, SERIAL_8N1, 1, 2);
```

GPIO1 được sử dụng làm RX và GPIO2 làm TX.

### Cấu hình PlatformIO

```ini
[env:esp32_s3_supermini]
platform = espressif32@8.0.0
board = esp32-s3-devkitc-1
framework = arduino

board_build.flash_mode = qio
board_build.psram_type = qio
board_build.arduino.memory_type = qio_qspi

board_upload.flash_size = 4MB
board_upload.maximum_size = 4194304
board_build.partitions = default.csv

build_flags =
    -DBOARD_HAS_PSRAM
    -DARDUINO_USB_CDC_ON_BOOT=1

monitor_speed = 115200
monitor_rts = 0
monitor_dtr = 0
```

So với cấu hình của ESP32-S3 DevKit N16R8, có ba khác biệt quan trọng:

Flash được cấu hình thành 4 MB, PSRAM sử dụng giao tiếp Quad SPI và `Serial` được chuyển sang đường giao tiếp USB Serial/JTAG tích hợp.

Chúng ta vẫn sử dụng cùng một board variant Arduino nhưng mô tả cấu hình bộ nhớ và phương thức giao tiếp thích hợp với phần cứng thực tế.

Tệp `default.csv` là bảng phân vùng 4 MB được cung cấp sẵn trong Arduino-ESP32. [17]

Một điều cần phân biệt là `Serial` và `Serial0`.

Khi USB CDC được bật theo cấu hình trên:

```cpp
Serial.println("Hello");
```

gửi dữ liệu qua USB Serial/JTAG.

Trong khi đó:

```cpp
Serial0.println("Hello");
```

sử dụng UART0, với chân TX mặc định là GPIO43.

Hai đối tượng này có thể sử dụng những đường giao tiếp khác nhau. [9]

---

## 02.7. ESP32-C3 SuperMini

*One core can be enough*

![C3 SuperMini](images/02-17-c3-mini.jpg)

*Hình 02.17 — ESP32-C3 SuperMini của tác giả.*

Trong bốn development board, ESP32-C3 SuperMini là board đại diện cho kiến trúc RISC-V.

So với ESP32-S3, nó có ít tài nguyên CPU và bộ nhớ hơn.

Nhưng hãy xem xét một hệ thống đọc nhiệt độ, điều khiển một relay và gửi dữ liệu qua Wi-Fi.

Hệ thống đó có thực sự cần hai nhân CPU, 8 MB PSRAM và hàng chục GPIO không?

Trong nhiều trường hợp, một ESP32-C3 đã cung cấp đủ tài nguyên cần thiết.

### Thông số kỹ thuật

| Thành phần | Thông số |
|---|---|
| SoC | ESP32-C3 |
| CPU | Single-core RISC-V |
| Tần số CPU tối đa | 160 MHz |
| SRAM nội | 400 KB |
| Flash mục tiêu | 4 MB |
| PSRAM | Không có |
| Wi-Fi | 2,4 GHz, 802.11 b/g/n |
| Bluetooth | LE |
| USB | USB Serial/JTAG |
| Số chân header | 16 |
| GPIO trên header | 13 |

ESP32-C3 SuperMini thường sử dụng anten ceramic và một cổng USB Type-C kết nối trực tiếp với chip.

### Pinout vật lý

![Pinout C3 SuperMini](images/02-18-c3-mini-pinout.svg)

*Hình 02.18 — Pinout ESP32-C3 SuperMini.* [20, 21]

| Hàng trái | Hàng phải |
|---|---|
| GPIO0 | GPIO21 — TX |
| GPIO1 | GPIO20 — RX |
| GPIO2 | GPIO10 |
| GPIO3 | GPIO9 |
| GPIO4 | GPIO8 |
| 3V3 | GPIO7 |
| GND | GPIO6 |
| 5V | GPIO5 |

Mặc dù kích thước nhỏ, board vẫn cung cấp đủ số GPIO để kết nối nhiều loại thiết bị ngoại vi.

### Các chân analog

| Chức năng | GPIO |
|---|---|
| ADC1 | 0–4 |
| ADC2 | 5 |
| RTC GPIO dùng cho deep-sleep wake-up | 0–5 |
| DAC | Không có |
| TOUCH | Không có |

GPIO5 được phần cứng ánh xạ tới ADC2.

Tuy nhiên, việc đọc ADC2 trên ESP32-C3 có những hạn chế do đặc điểm phần cứng. ESP-IDF 5.5 không hỗ trợ chế độ ADC2 oneshot thông thường do kết quả chuyển đổi không ổn định.

Vì vậy, chúng ta sẽ sử dụng các chân GPIO0–4 khi thực hiện những ví dụ ADC trên ESP32-C3. [22]

### LED tích hợp và nút BOOT

Trên kiểu ESP32-C3 SuperMini phổ biến, LED tích hợp được kết nối với GPIO8 và hoạt động theo logic **active-low**.

Điều này có nghĩa là:

```cpp
digitalWrite(8, LOW);
```

làm LED sáng, trong khi:

```cpp
digitalWrite(8, HIGH);
```

làm LED tắt, nếu GPIO8 đã được cấu hình làm output.

GPIO9 thường được kết nối với nút BOOT.

Cả GPIO8 và GPIO9 đều là strapping pin.

GPIO2 cũng thuộc nhóm strapping pin của ESP32-C3.

![LED và BOOT](images/02-19-c3-led-boot.svg)

*Hình 02.19 — LED active-low trên GPIO8 và nút BOOT trên GPIO9.*

Khi thiết kế mạch ngoài, cần tránh những kết nối ép các chân strapping sang trạng thái không phù hợp trong quá trình khởi động.

### Native USB trên ESP32-C3

ESP32-C3 tích hợp ngoại vi USB Serial/JTAG.

Nó cho phép giao tiếp với máy tính và hỗ trợ quá trình nạp, debug firmware mà không cần sử dụng một chip USB-to-UART riêng.

Hai đường USB được kết nối với:

| Tín hiệu | GPIO |
|---|---:|
| USB D− | 18 |
| USB D+ | 19 |

Hai GPIO này không xuất hiện trên header của kiểu SuperMini đang xét.

Cần phân biệt USB Serial/JTAG của ESP32-C3 với USB OTG của ESP32-S3.

ESP32-C3 không cung cấp cùng khả năng xây dựng thiết bị USB tùy biến bằng ngoại vi USB OTG như ESP32-S3.

Chúng cùng sử dụng USB Type-C, nhưng khả năng phần cứng phía sau cổng USB khác nhau.

### Ánh xạ ngoại vi mặc định

Với board variant `esp32c3`:

| Ngoại vi | Tín hiệu | GPIO |
|---|---|---:|
| UART0 | TX | 21 |
| | RX | 20 |
| UART1 | TX | 19 |
| | RX | 18 |
| I²C | SDA | 8 |
| | SCL | 9 |
| SPI | MOSI | 6 |
| | MISO | 5 |
| | SCK | 4 |
| | SS | 7 |

ESP32-C3 có một số ánh xạ mặc định đặc biệt đáng chú ý.

UART1 mặc định sử dụng GPIO18 và GPIO19, vốn đang phục vụ native USB.

I²C mặc định sử dụng GPIO8 và GPIO9, vốn liên quan đến LED tích hợp, nút BOOT và strapping.

Để kết nối một thiết bị I²C mà không phải sử dụng cặp chân này, chúng ta có thể chọn hai GPIO khác.

Chẳng hạn:

```cpp
Wire.begin(5, 6);
```

GPIO5 được sử dụng làm SDA và GPIO6 làm SCL.

Tất nhiên, nếu hai GPIO này đang được dùng cho SPI, chúng ta cần lựa chọn một cặp khác.

GPIO matrix cung cấp sự linh hoạt, nhưng chúng ta vẫn phải quản lý việc sử dụng chân của hệ thống.

### Cấu hình PlatformIO

```ini
[env:esp32_c3_supermini]
platform = espressif32@8.0.0
board = esp32-c3-devkitm-1
framework = arduino

build_flags =
    -DARDUINO_USB_MODE=1
    -DARDUINO_USB_CDC_ON_BOOT=1

monitor_speed = 115200
monitor_rts = 0
monitor_dtr = 0
```

Cấu hình `esp32-c3-devkitm-1` cung cấp môi trường tương ứng với ESP32-C3, CPU 160 MHz và Flash 4 MB. [23]

Hai build flag cho phép đối tượng `Serial` sử dụng ngoại vi USB Serial/JTAG, theo cơ chế đã trình bày trong mục 02.5.

Có một khác biệt nhỏ nhưng quan trọng giữa board variant được lựa chọn và phần cứng SuperMini.

Board variant `esp32c3` trong Arduino-ESP32 3.3.12 định nghĩa `LED_BUILTIN` cho một LED RGB địa chỉ hóa, trong khi SuperMini thông thường sử dụng LED đơn sắc trên GPIO8.

Vì vậy, trong các ví dụ sử dụng LED tích hợp trên SuperMini, chúng ta sẽ sử dụng trực tiếp GPIO8 thay vì giả định `LED_BUILTIN` luôn tương ứng với LED đơn sắc trên board. [21]

---

## 02.8. Bốn board đặt cạnh nhau

![So sánh kích thước bốn board](images/02-20-comparison.jpg)

*Hình 02.20 — Các development board của tác giả đặt cạnh nhau để so sánh kích thước.*

Sau khi tìm hiểu riêng từng board, chúng ta có thể đặt chúng cạnh nhau để quan sát những khác biệt quan trọng nhất.

### CPU và bộ nhớ

| Board | CPU | Flash | PSRAM |
|---|---|---:|---:|
| Classic | 2 × LX6, 240 MHz | 4 MB | — |
| S3 DevKit | 2 × LX7, 240 MHz | 16 MB | 8 MB |
| S3 SuperMini | 2 × LX7, 240 MHz | 4 MB | 2 MB |
| C3 SuperMini | 1 × RISC-V, 160 MHz | 4 MB | — |

ESP32-S3 SuperMini có khả năng xử lý CPU cơ bản tương đương ESP32-S3 DevKit khi hoạt động ở cùng tần số.

Nhưng DevKit có nhiều không gian hơn để lưu chương trình và dữ liệu.

ESP32-C3 có ít tài nguyên CPU hơn, song vẫn cung cấp các ngoại vi và kết nối vô tuyến cần thiết cho nhiều ứng dụng IoT.

### Khả năng phần cứng

| Chức năng | Classic | S3 DevKit | S3 Mini | C3 Mini |
|---|:---:|:---:|:---:|:---:|
| GPIO Digital | ✓ | ✓ | ✓ | ✓ |
| ADC | ✓ | ✓ | ✓ | ✓ |
| DAC | ✓ | — | — | — |
| TOUCH | ✓ | ✓ | ✓ | — |
| PWM | ✓ | ✓ | ✓ | ✓ |
| UART | ✓ | ✓ | ✓ | ✓ |
| I²C | ✓ | ✓ | ✓ | ✓ |
| SPI | ✓ | ✓ | ✓ | ✓ |
| Wi-Fi | ✓ | ✓ | ✓ | ✓ |
| Bluetooth Classic | ✓ | — | — | — |
| Bluetooth LE | ✓ | ✓ | ✓ | ✓ |
| USB Serial/JTAG | — | ✓ | ✓ | ✓ |
| USB OTG | — | ✓ | ✓ | — |
| PSRAM trên board mục tiêu | — | ✓ | ✓ | — |

Dấu ✓ cho biết chức năng tương ứng tồn tại trên phần cứng mục tiêu, không có nghĩa mọi board đều có số lượng tài nguyên hoặc khả năng triển khai giống nhau.

### Số lượng GPIO trên header và solder pad

| Board | Chân header | GPIO header | GPIO pad phụ | Tổng GPIO |
|---|---:|---:|---:|---:|
| Classic 30P | 30 | 25 | 0 | 25 |
| S3 DevKit N16R8 | 44 | 36 | 0 | 36 |
| S3 SuperMini N4R2 | 18 | 15 | 20 | 35 |
| C3 SuperMini | 16 | 13 | 0 | 13 |

Trong 36 GPIO trên header S3 DevKit N16R8, ba chân GPIO35–37 bị bộ nhớ chiếm dụng, còn lại 33 GPIO trước khi xét những chức năng khác. Trên S3 SuperMini N4R2, 20 pad mặt sau bổ sung vào 15 GPIO trên header.

Các con số này chưa loại những chân strapping, USB, UART hoặc GPIO đang kết nối với linh kiện trên PCB.

Vì vậy, số GPIO phù hợp cho một ứng dụng thực tế còn phụ thuộc vào những ngoại vi mà ứng dụng đang sử dụng.

### Bảng tra cứu nhanh I²C

| Board | SDA | SCL |
|---|---:|---:|
| Classic | 21 | 22 |
| S3 DevKit | 8 | 9 |
| S3 SuperMini | 8 | 9 |
| C3 SuperMini | 8 | 9 |

Trên C3 SuperMini, có thể ưu tiên một cặp chân thay thế như GPIO5 và GPIO6 để tránh các kết nối tích hợp trên GPIO8 và GPIO9, nếu không xung đột với ngoại vi khác.

### Bảng tra cứu nhanh SPI

| Board | MOSI | MISO | SCK | SS |
|---|---:|---:|---:|---:|
| Classic | 23 | 19 | 18 | 5 |
| S3 DevKit | 11 | 13 | 12 | 10 |
| S3 SuperMini | 11 | 13 | 12 | 10 |
| C3 SuperMini | 6 | 5 | 4 | 7 |

### Bảng tra cứu nhanh UART

Các giá trị sau được trình bày theo thứ tự TX / RX.

| Board | UART0 | UART1 | UART2 |
|---|---|---|---|
| Classic | 1 / 3 | 27 / 26 | 25 / 4 |
| S3 DevKit | 43 / 44 | 16 / 15 | 20 / 19 |
| S3 SuperMini | 43 / 44 | 16 / 15 | 20 / 19 |
| C3 SuperMini | 21 / 20 | 19 / 18 | — |

Đây là ánh xạ mặc định của Arduino-ESP32 3.3.12 với các board variant được lựa chọn trong chương.

Trong quá trình lập trình, chúng ta có thể chỉ định những GPIO khác phù hợp với thiết kế hệ thống.

### Lựa chọn board nào?

**ESP32 Classic** là một lựa chọn hữu ích khi cần Bluetooth Classic, DAC hoặc muốn làm việc với một trong những dòng ESP32 được sử dụng rộng rãi từ lâu.

**ESP32-S3 DevKit N16R8** phù hợp với các chương trình cần nhiều bộ nhớ, nhiều GPIO hoặc cần khai thác những khả năng của native USB.

**ESP32-S3 SuperMini N4R2** cung cấp sức mạnh CPU của dòng S3 trong một PCB nhỏ gọn hơn, thích hợp với những thiết kế có không gian hạn chế.

**ESP32-C3 SuperMini** phù hợp với những hệ thống điều khiển và kết nối không dây không cần lượng tài nguyên lớn.

Không nhất thiết phải sử dụng board có nhiều bộ nhớ nhất để thực hiện mọi chương trình.

Nếu nhiệm vụ chỉ là đọc một nút nhấn và gửi trạng thái qua Wi-Fi, phần lớn 8 MB PSRAM của ESP32-S3 DevKit có thể sẽ không được sử dụng đến.

### Chuyển chương trình giữa các board

Hãy xem xét đoạn chương trình sau:

```cpp
pinMode(4, OUTPUT);
digitalWrite(4, HIGH);
```

GPIO4 xuất hiện trên header của cả bốn board.

Với cách sử dụng phù hợp, đoạn code trên có thể điều khiển GPIO4 trên cả ba họ SoC.

Tuy nhiên, firmware đã được biên dịch cho ESP32 Classic không thể được xem là firmware dùng chung cho ESP32-S3 và ESP32-C3.

Chúng ta có thể sử dụng lại mã nguồn, nhưng cần xây dựng lại firmware bằng cấu hình board tương ứng.

Trong những chương trình phức tạp hơn, khả năng sử dụng lại mã nguồn còn phụ thuộc vào sự tồn tại của ngoại vi.

Một chương trình sử dụng DAC của ESP32 Classic không thể được chuyển nguyên vẹn sang ESP32-S3, bởi vì ESP32-S3 không có ngoại vi DAC tương ứng.

Framework có thể thống nhất cách lập trình.

Nó không thể tạo ra một khối phần cứng vốn không tồn tại trên con chip.

---

## 02.9. Tổng kết

Trong chương này, chúng ta đã xác định hai nhóm thông tin sẽ được sử dụng xuyên suốt Volume I.

Nhóm thứ nhất là môi trường phát triển:

```text
PlatformIO Espressif32 8.0.0
           │
Arduino-ESP32 3.3.12
           │
      ESP-IDF 5.5.5
```

Nhóm thứ hai là bốn development board tham chiếu:

```text
ESP32 Classic 30P
ESP32-S3 DevKit N16R8
ESP32-S3 SuperMini N4R2
ESP32-C3 SuperMini
```

Mỗi board có những đặc điểm riêng về bộ nhớ, kết nối USB, pinout vật lý và các GPIO đang được sử dụng bởi những thành phần khác.

Khi bắt đầu một project trong các chương tiếp theo, chúng ta có thể quay trở lại hồ sơ của board tương ứng trong chương này để lựa chọn cấu hình `platformio.ini` và xác định các chân cần sử dụng.

Đến đây, chúng ta đã có phần cứng, một môi trường phát triển thống nhất và bản đồ kết nối của từng development board.

Còn một công việc nữa cần thực hiện.

Đó là biến tất cả những thứ vừa tìm hiểu thành một chương trình thực sự chạy trên ESP32.

**Chương 03 — Từ project trống đến firmware đầu tiên.**
