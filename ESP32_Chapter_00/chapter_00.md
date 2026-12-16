# CHƯƠNG 00
# ESP32: Từ con chip đến development board

*Meet the ESP32*

## 00.1. Một chiếc máy tính trong thiết bị điện tử

Tháng 8 năm 2014, trang Hackaday đăng một bài viết giới thiệu một module Wi-Fi khá lạ đến từ Trung Quốc. Điều gây chú ý không chỉ là kích thước của nó, mà còn là mức giá: khoảng 5 USD cho một module có khả năng xử lý các công việc liên quan đến Wi-Fi và TCP/IP.

Con chip trên module ấy mang tên **ESP8266**. [1]

![Module ESP-01 sử dụng ESP8266](images/esp01.jpg)

*Ảnh: SparkFun Electronics, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Module ESP-01 dùng chip ESP8266. [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:ESP-01.jpg).*

Ở thời điểm đó, một cách sử dụng ESP8266 khá phổ biến là biến nó thành thiết bị giao tiếp mạng cho một vi điều khiển khác. Vi điều khiển chính có thể gửi lệnh qua UART, yêu cầu ESP8266 kết nối Wi-Fi, mở kết nối mạng hoặc truyền dữ liệu.

Nhưng ESP8266 không chỉ là một bộ thu phát Wi-Fi. Bên trong nó đã có một CPU có khả năng thực thi chương trình của người dùng.

Vậy tại sao không chuyển luôn chương trình của vi điều khiển chính sang ESP8266?

![Hai cách sử dụng ESP8266](images/00-01-esp8266-evolution.svg)

*Hình 00.1 — Từ module giao tiếp mạng cho vi điều khiển khác đến hệ thống có khả năng tự chạy ứng dụng.*

Trong nhiều ứng dụng, vi điều khiển đứng bên cạnh module Wi-Fi không còn cần thiết nữa. SDK cho ESP8266 được cộng đồng công nghệ ghi nhận ngay trong năm 2014. [2]

Ngày 6 tháng 9 năm 2016, Espressif tổ chức sự kiện giới thiệu ESP32 — một vi điều khiển 32 bit tích hợp Wi-Fi, Bluetooth và CPU hai nhân trong phiên bản được giới thiệu tại sự kiện. [3]

ESP32 tiếp tục phát triển ý tưởng đó, nhưng với năng lực xử lý, bộ nhớ và hệ thống ngoại vi phong phú hơn.

Một thiết bị có thể đọc cảm biến, tạo tín hiệu điều khiển động cơ, giao tiếp với màn hình, xử lý dữ liệu và kết nối mạng bằng cùng một con chip.

Đó là điểm khiến ESP32 trở thành một nền tảng đặc biệt thú vị: nó nằm ở giao điểm giữa **điện tử, lập trình hệ thống và lập trình mạng**.

## 00.2. Bên trong ESP32 có gì?

![Die silicon ESP32](images/esp32-dieshot.jpg)

*Ảnh: Mikhail Svarichevsky (Zeptobars), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Die ESP32, 2017. [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:ESP32-Dieshot.jpg).*

Khi loại bỏ lớp vỏ đóng gói màu đen của một chip ESP32, phần còn lại là die silicon với kích thước chỉ khoảng 2,96 × 2,85 mm, theo ảnh vi điện tử được Zeptobars công bố năm 2017. [4]

Trên diện tích nhỏ ấy là các mạch xử lý số, bộ nhớ, mạch analog, hệ thống truyền nhận vô tuyến và những khối phần cứng chuyên dụng.

ESP32 thuộc loại linh kiện được gọi là **SoC — System on Chip**, nghĩa là nhiều thành phần của một hệ thống điện tử được tích hợp vào cùng một chip.

Để hiểu ESP32, trước tiên chúng ta có thể chia hệ thống bên trong nó thành một số nhóm chức năng.

![Các khối chức năng của ESP32](images/00-02-soc-architecture.svg)

*Hình 00.2 — Sơ đồ khái niệm các khối chức năng của ESP32. Không biểu diễn đầy đủ các kết nối nội bộ hoặc đường tín hiệu chuyên dụng; các ngoại vi thay đổi theo SoC.* [5–7]

### CPU — Nơi chương trình được thực thi

CPU (*Central Processing Unit*) là thành phần thực thi các lệnh máy được tạo ra từ chương trình C/C++ của chúng ta.

Khi viết:

```cpp
int result = a + b;
```

Trình biên dịch sẽ chuyển phép tính này thành những lệnh máy phù hợp với kiến trúc CPU đang sử dụng, nếu phép tính cần được thực hiện khi chương trình chạy.

Các dòng ESP32 khác nhau không nhất thiết sử dụng cùng một kiến trúc.

| Dòng chip | Kiến trúc CPU |
|---|---|
| ESP32 Classic | Xtensa LX6 |
| ESP32-S3 | Xtensa LX7 |
| ESP32-C3 | RISC-V |

Một chương trình C++ có thể được biên dịch cho cả ba dòng chip, nhưng các lệnh máy tạo ra không nhất thiết giống nhau. Chẳng hạn, một firmware đã biên dịch cho Xtensa không thể được mang nguyên sang CPU RISC-V để thực thi.

Đó là một trong những lý do chúng ta phải chọn đúng board và loại chip trong môi trường lập trình.

### Core — Một CPU hay hai CPU?

ESP32-D0WD-V3 và ESP32-S3 có hai nhân xử lý chính (*dual-core*), trong khi ESP32-C3 có một nhân (*single-core*).

Hai nhân cho phép hai luồng thực thi chạy song song trong những điều kiện phù hợp.

![Single-core và dual-core](images/00-03-core-timeline.svg)

*Hình 00.3 — Ví dụ một core luân phiên thực thi hai task, so với hai core có thể thực thi đồng thời hai task.*

Tuy nhiên, có hai core không có nghĩa là mọi chương trình tự động chạy nhanh gấp đôi.

Một chương trình tuần tự vẫn thực hiện các công việc tuần tự, trừ khi hệ thống hoặc người lập trình tổ chức chúng thành những phần có thể chạy đồng thời.

Trong môi trường phần mềm mà cuốn sách sử dụng, ESP32 dùng FreeRTOS để quản lý các tác vụ (*task*). Chúng ta sẽ quay lại vấn đề này trong Phần V, khi bắt đầu xây dựng firmware có nhiều công việc diễn ra đồng thời.

### Memory — ESP32 ghi nhớ bằng cách nào?

ESP32 sử dụng nhiều loại bộ nhớ với những vai trò khác nhau.

| Bộ nhớ | Vai trò chính | Giữ dữ liệu khi mất điện |
|---|---|:---:|
| ROM | Chứa mã hệ thống cố định | Có |
| Flash | Lưu firmware và dữ liệu | Có |
| SRAM | Bộ nhớ làm việc của CPU | Không |
| PSRAM | Mở rộng bộ nhớ làm việc | Không |

Có thể hình dung Flash như nơi lưu trữ lâu dài, còn RAM là không gian mà chương trình sử dụng trong lúc hoạt động.

Một ESP32 có 16 MB Flash và 8 MB PSRAM không đồng nghĩa với việc CPU có 24 MB RAM. Hai loại bộ nhớ phục vụ những công việc khác nhau, có đặc tính truy cập khác nhau và không thể thay thế trực tiếp cho nhau.

Chương 04 sẽ dành riêng cho hệ thống bộ nhớ của ESP32.

### Peripherals — Những phần cứng làm việc thay CPU

Hãy tưởng tượng chúng ta cần tạo một tín hiệu vuông có tần số 10 kHz trên một chân GPIO.

Một cách thực hiện là liên tục yêu cầu CPU thay đổi trạng thái của chân:

```text
HIGH → chờ → LOW → chờ → HIGH → ...
```

Cách này có thể hoạt động, nhưng CPU phải liên tục dành thời gian cho việc tạo tín hiệu. Nếu chương trình còn phải đọc cảm biến, truyền dữ liệu hoặc xử lý kết nối mạng, mọi thứ bắt đầu trở nên phức tạp.

Một cách khác là giao công việc đó cho một khối phần cứng chuyên dụng.

CPU chỉ cần thiết lập tần số và các thông số cần thiết. Phần cứng sẽ tiếp tục tạo tín hiệu mà không yêu cầu CPU tự thực hiện từng lần chuyển mức.

![CPU cấu hình ngoại vi PWM](images/00-04-pwm-engine.svg)

*Hình 00.4 — Ngoại vi PWM tự tạo chuỗi xung sau khi CPU cấu hình.*

Đó là tư tưởng đằng sau nhiều ngoại vi (*peripheral*) của ESP32.

| Ngoại vi | Công việc |
|---|---|
| GPIO | Đọc và điều khiển mức logic |
| ADC | Chuyển điện áp thành giá trị số |
| DAC | Tạo điện áp analog |
| LEDC | Tạo tín hiệu PWM |
| Timer | Đếm và đo thời gian |
| UART | Giao tiếp nối tiếp |
| I²C | Giao tiếp với các thiết bị trên bus |
| SPI | Truyền dữ liệu đồng bộ |
| I²S | Truyền dòng mẫu số |
| RMT | Phát và nhận chuỗi xung |
| PCNT | Đếm xung phần cứng |
| MCPWM | Tạo xung điều khiển chuyên dụng |
| TWAI | Giao tiếp tương thích Classical CAN |

Không phải mọi dòng ESP32 đều có tất cả các ngoại vi trên.

Ngoại vi cũng không nhất thiết là một linh kiện nằm bên ngoài chip. Trong ngữ cảnh này, chúng là những khối phần cứng hỗ trợ CPU thực hiện các công việc cụ thể.

Đây là một tư tưởng xuyên suốt cuốn sách:

**Đừng bắt CPU làm thủ công một công việc mà phần cứng đã được thiết kế để thực hiện.**

### Radio — Khi đường truyền không còn là sợi dây

Bên cạnh các ngoại vi giao tiếp có dây, ESP32 Classic, ESP32-S3 và ESP32-C3 đều tích hợp hệ thống vô tuyến hỗ trợ Wi-Fi và Bluetooth Low Energy.

Hệ thống này bao gồm các mạch thu phát RF, xử lý tín hiệu và những thành phần phần cứng hỗ trợ giao thức.

Khi gửi dữ liệu qua Wi-Fi, CPU không phải tự điều khiển một chân GPIO dao động ở tần số 2,4 GHz.

Công việc được phân chia giữa chương trình ứng dụng, các lớp phần mềm mạng, firmware điều khiển radio và phần cứng vô tuyến.

Ở Phần VI, chúng ta sẽ đi từ một kết nối Wi-Fi đơn giản đến TCP, UDP, socket, HTTP, ESP-NOW và Bluetooth.

## 00.3. Chip, module và development board

Khi tìm kiếm ESP32, chúng ta thường bắt gặp những sản phẩm trông rất khác nhau, nhưng tất cả đều được gọi bằng cùng một cái tên.

![Ba cấp độ tích hợp phần cứng](images/00-05-integration-levels.svg)

*Hình 00.5 — Từ trái sang phải: SoC, module có anten và development board. Hình minh họa khái niệm, không theo tỉ lệ hoặc pinout thực tế.*

Ba sản phẩm trên đại diện cho ba cấp độ tích hợp phần cứng khác nhau.

### SoC — Con chip

**ESP32-D0WD-V3** là tên của một loại chip cụ thể thuộc dòng ESP32 nguyên bản.

Tên gọi của nó không hoàn toàn ngẫu nhiên.

![Giải mã ESP32-D0WD-V3](images/00-06-chip-name.svg)

*Hình 00.6 — Ý nghĩa các thành phần trong tên ESP32-D0WD-V3, theo quy tắc đặt tên của Espressif. V3 chỉ revision v3.0 hoặc mới hơn; các chip mang tên này có thể dùng die revision v3.0 hoặc v3.1.* [5]

ESP32-D0WD-V3 được đóng gói dưới dạng QFN kích thước 5 × 5 mm, không tích hợp Flash hoặc PSRAM trong package.

Điều đó không có nghĩa là một development board sử dụng D0WD-V3 không có Flash. Bộ nhớ Flash có thể là một linh kiện khác nằm bên cạnh chip.

Để sử dụng trực tiếp SoC, nhà thiết kế mạch cần bổ sung các linh kiện cần thiết, chẳng hạn bộ nhớ Flash, nguồn điện, thạch anh và mạch anten phù hợp.

### Module — Một hệ thống nhỏ đã được tích hợp

ESP32-WROOM-32E là một ví dụ về module sử dụng chip ESP32.

Thay vì yêu cầu người thiết kế tự xử lý toàn bộ những vấn đề liên quan đến bộ nhớ và mạch RF, module đã tích hợp nhiều thành phần đó lên một PCB nhỏ.

![Module ESP-WROOM-32 có lớp che chắn RF](images/esp-wroom32.jpg)

*Ảnh: Ubahnverleih, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Module ESP-WROOM-32 với nắp chắn RF. [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:ESP32_Espressif_ESP-WROOM-32_Shielded.jpg).*

![Bên trong module ESP32 WROOM](images/00-07-module-blocks.svg)

*Hình 00.7 — Các khối chính của một module WROOM có anten PCB. Sơ đồ khái niệm, không phải schematic dùng để sản xuất module.*

Module ESP32-WROOM-32E có anten PCB tích hợp, thạch anh 40 MHz và bộ nhớ Flash với nhiều tùy chọn dung lượng. Module ESP32-WROOM-32UE có đầu nối cho anten ngoài thay vì anten PCB. [8]

Miếng kim loại màu bạc thường thấy trên các module WROOM là lớp che chắn RF.

Một nhà sản xuất thiết bị điện tử có thể mua module ESP32, hàn nó trực tiếp lên PCB của sản phẩm rồi bổ sung các linh kiện phục vụ ứng dụng.

Tuy nhiên, đối với người đang học lập trình hoặc thử nghiệm trên breadboard, module vẫn chưa phải hình thức thuận tiện nhất.

### Development board — Sẵn sàng để thử nghiệm

Development board bổ sung các thành phần giúp người dùng cấp nguồn, nạp firmware và kết nối với linh kiện bên ngoài dễ dàng hơn.

![Development board ESP32 Classic](images/esp32-devboard.jpg)

*Ảnh: Ubahnverleih, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Development board dùng module ESP-WROOM-32. [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:ESP32_Espressif_ESP-WROOM-32_Dev_Board.jpg).*

Một development board điển hình có thể bao gồm:

- Chip hoặc module ESP32.
- Mạch ổn áp 3,3 V.
- Cổng USB.
- Chip chuyển đổi USB-to-UART, nếu thiết kế cần.
- Nút BOOT và RESET.
- LED báo nguồn hoặc LED điều khiển được.
- Các hàng chân để kết nối với breadboard và thiết bị ngoài.

Nhờ những thành phần này, người dùng không cần tự thiết kế mạch nguồn và mạch nạp chương trình trước khi bắt đầu thử nghiệm.

Chỉ cần một development board, cáp USB có đường dữ liệu và máy tính, chúng ta đã có thể chuẩn bị cho việc viết và nạp firmware đầu tiên.

### Board variant — Phần cứng được mô tả bằng phần mềm

Ngoài ba khái niệm phần cứng trên, chúng ta còn gặp một khái niệm thuộc về môi trường lập trình: **board variant**.

Hai development board sử dụng cùng một loại SoC vẫn có thể khác nhau về chân LED tích hợp, chân I²C mặc định, dung lượng Flash và PSRAM, cách kết nối USB hoặc những chân được đưa ra ngoài.

Board variant giúp framework mô tả một số đặc điểm riêng của board, chẳng hạn ánh xạ các tên chân mặc định. Những thông số khác, như loại chip, dung lượng Flash và chế độ sử dụng PSRAM, còn thuộc về cấu hình board và quá trình biên dịch.

Đây là lý do hai board cùng sử dụng ESP32-S3 không nhất thiết có cùng cấu hình phần mềm. Chúng ta sẽ quay lại vấn đề này trong Chương 02, khi lựa chọn đúng board và thiết lập môi trường phát triển.

## 00.4. GPIO Matrix — Bảng định tuyến bên trong con chip

Một đặc điểm thú vị của ESP32 là nhiều tín hiệu ngoại vi không bị gắn cứng với duy nhất một chân vật lý.

Để hiểu điều này, giả sử một vi điều khiển có một ngoại vi UART với hai tín hiệu TX và RX. Trong một thiết kế có ánh xạ chân cố định, UART TX luôn nối đến PIN A, còn UART RX luôn nhận dữ liệu từ PIN B.

Nếu PIN A đã được sử dụng cho một công việc khác, người thiết kế có thể gặp khó khăn khi muốn tiếp tục sử dụng UART.

ESP32 có một cơ chế định tuyến tín hiệu linh hoạt hơn, được gọi là **GPIO Matrix**, hoạt động kết hợp với **IO MUX**.

![GPIO Matrix](images/00-08-gpio-matrix.svg)

*Hình 00.8 — Ví dụ định tuyến tín hiệu số giữa ngoại vi và GPIO: UART TX ra GPIO C, UART RX nhận từ GPIO A, còn PWM ra GPIO D. Đây là các tên chân minh họa, không phải GPIO thực tế.*

Thay vì kết nối cứng mọi tín hiệu với một chân duy nhất, nhiều ngoại vi có thể được ánh xạ tới những GPIO phù hợp bằng phần mềm. [5–7, 9]

Chẳng hạn, cùng một ngoại vi UART có thể nhận dữ liệu từ một GPIO và truyền dữ liệu qua một GPIO khác do người lập trình lựa chọn. Khi thiết kế thay đổi, chúng ta có thể chuyển hai tín hiệu ấy sang cặp chân phù hợp khác mà không cần thay đổi bản chất của ngoại vi UART. Chương 13 sẽ trình bày cách thực hiện bằng chương trình.

Đây là tính linh hoạt rất hữu ích khi thiết kế hệ thống có nhiều thiết bị kết nối.

Tuy nhiên, GPIO Matrix không phải phép màu. Nó không thể biến một chân bất kỳ thành một đầu vào analog, tạo ra DAC trên con chip vốn không có DAC, hay sử dụng an toàn một chân đã được dành cho giao tiếp với Flash.

**GPIO Matrix định tuyến các tín hiệu mà phần cứng hỗ trợ; nó không tạo ra phần cứng mới.**

Một số chức năng còn có đường kết nối trực tiếp qua IO MUX, hữu ích trong những trường hợp có yêu cầu đặc biệt về tốc độ hoặc timing.

Chi tiết về cách lựa chọn GPIO sẽ xuất hiện trong Board Atlas ở Chương 02.

## 00.5. ESP32 không còn là tên của một con chip duy nhất

Ngày nay, ESP32 là tên của cả một họ sản phẩm.

Điều này có thể gây nhầm lẫn vì dòng chip đầu tiên trong họ đó cũng mang tên ESP32.

Trong cuốn sách này, tên **ESP32 Classic** được dùng để chỉ dòng ESP32 nguyên bản, nhằm phân biệt nó với ESP32-S3, ESP32-C3 và những dòng khác.

### Bản đồ họ ESP32

![Bản đồ một phần họ ESP32](images/00-09-family-map.svg)

*Hình 00.9 — Một bản đồ định hướng họ sản phẩm ESP32, không phải cây phả hệ theo thứ tự thời gian hay danh sách đầy đủ mọi SoC.* [10]

Các dòng chip không đơn thuần là những thế hệ nối tiếp nhau, trong đó phiên bản mới luôn thay thế hoàn toàn phiên bản cũ.

Một số được thiết kế hướng tới thiết bị kết nối chi phí thấp. Một số hỗ trợ xử lý tín hiệu và dữ liệu mạnh hơn. Một số tập trung vào các giao thức mạng như Thread và Zigbee. ESP32-P4 lại hướng tới những ứng dụng xử lý phức tạp hơn và không có radio Wi-Fi/Bluetooth tích hợp.

Trong cuốn sách này, chúng ta sẽ tập trung vào ba dòng SoC: **ESP32 Classic, ESP32-S3 và ESP32-C3.**

### Ba dòng chip, ba lựa chọn khác nhau

| Đặc điểm | Classic | S3 | C3 |
|---|---|---|---|
| CPU | Xtensa LX6 | Xtensa LX7 | RISC-V |
| Số core chính | 2¹ | 2 | 1 |
| Xung nhịp tối đa | 240 MHz¹ | 240 MHz | 160 MHz |
| SRAM nội | 520 KB | 512 KB | 400 KB |
| Wi-Fi | 2,4 GHz | 2,4 GHz | 2,4 GHz |
| Bluetooth Classic | Có | Không | Không |
| BLE | 4.2 | 5.0 | 5.0 |
| DAC tích hợp | Có | Không | Không |
| Capacitive touch | Có | Có | Không |
| USB Serial/JTAG tích hợp | Không | Có | Có |
| USB OTG | Không | Có | Không |
| PSRAM (hỗ trợ bộ nhớ ánh xạ) | Có | Có | Không |

¹ Thông số của ESP32-D0WD-V3 được chọn trong sách. Dòng ESP32 nguyên bản cũng từng có các biến thể một nhân.

*Bảng 00.1 — So sánh các đặc tính phần cứng quan trọng của ba dòng SoC mục tiêu. Dung lượng SRAM công bố không phải lượng RAM hoàn toàn khả dụng cho ứng dụng; phiên bản BLE ghi theo bảng thông số của hãng.* [5–7, 11]

### ESP32 Classic — Vẫn chưa lỗi thời

ESP32 Classic có một số khả năng mà cả S3 và C3 đều không có.

Hai ví dụ đáng chú ý là DAC tích hợp và Bluetooth Classic.

DAC cho phép tạo điện áp analog trực tiếp bằng phần cứng. Bluetooth Classic cho phép thực hiện những ứng dụng sử dụng giao thức SPP (*Serial Port Profile*), tạo một dạng giao tiếp nối tiếp không dây.

Vì vậy, khi một ứng dụng cần các tính năng này, chuyển sang ESP32-S3 không nhất thiết là nâng cấp.

### ESP32-S3 — Mạnh hơn ở những công việc phù hợp

ESP32-S3 sử dụng hai nhân Xtensa LX7, có hệ thống ngoại vi phong phú, hỗ trợ PSRAM và bổ sung các lệnh xử lý vector giúp tăng tốc một số thuật toán xử lý tín hiệu và mạng neural. [6]

Các lệnh vector cho phép xử lý nhiều phần tử dữ liệu trong một lệnh, thay vì luôn phải xử lý từng phần tử riêng lẻ.

![Minh họa xử lý scalar và vector](images/00-10-vector.svg)

*Hình 00.10 — Minh họa khái niệm scalar và vector; số phần tử và kiểu phép toán phụ thuộc vào lệnh thực tế.*

Đây là một trong những lý do S3 phù hợp với các ứng dụng xử lý âm thanh, hình ảnh và những mô hình machine learning nhỏ.

S3 cũng có ngoại vi USB OTG, cho phép nó đảm nhận những vai trò USB mà Classic không thể thực hiện trực tiếp bằng phần cứng tích hợp.

### ESP32-C3 — Nhỏ hơn nhưng không hề vô dụng

ESP32-C3 sử dụng một nhân RISC-V 32 bit, hoạt động ở tần số tối đa 160 MHz, có 400 KB SRAM nội, Wi-Fi và Bluetooth LE. [7]

So với hai dòng còn lại, C3 có ít tài nguyên phần cứng hơn.

Nhưng đối với một thiết bị chỉ cần đọc cảm biến, điều khiển một vài GPIO và định kỳ gửi dữ liệu lên mạng, những tài nguyên đó có thể đã quá đủ.

Không có lý do bắt buộc phải sử dụng CPU hai nhân để đọc trạng thái một công tắc và gửi nó qua Wi-Fi.

Trong thiết kế hệ thống nhúng, lựa chọn tốt không nhất thiết là con chip mạnh nhất, mà là con chip đáp ứng được bài toán với chi phí và độ phức tạp hợp lý.

## 00.6. Bốn development board của cuốn sách

Ba dòng SoC sẽ được đại diện bằng bốn development board.

Việc sử dụng hai development board cùng thuộc dòng S3 là có chủ đích: nó cho phép chúng ta quan sát sự khác biệt giữa năng lực của SoC và cách nhà sản xuất triển khai SoC đó trên một PCB cụ thể.

![Bốn development board mục tiêu](images/00-11-board-overview.svg)

*Hình 00.11 — Bốn dạng board mục tiêu. Hình minh họa kiểu cấu tạo, không biểu diễn chính xác số chân, kích thước, anten hoặc vị trí linh kiện của từng phiên bản.*

### Board 01 — ESP32 Classic

Board Classic được lựa chọn trong sách sử dụng SoC ESP32-D0WD-V3.

Đây là board thích hợp để tiếp cận những chức năng truyền thống của ESP32, đặc biệt là GPIO, ADC, DAC, PWM, các bus giao tiếp và Bluetooth Classic.

Do SoC không có ngoại vi USB tích hợp, development board Classic thông thường sử dụng một chip chuyển đổi USB-to-UART, chẳng hạn CP2102 hoặc CH340.

Chip USB-to-UART là một linh kiện hỗ trợ trên board, không phải CPU chính của ESP32.

### Board 02 — ESP32-S3 DevKit N16R8

Đây là board có tài nguyên bộ nhớ lớn nhất trong bốn board được lựa chọn.

Ký hiệu **N16R8** cho biết cấu hình bộ nhớ tương ứng là 16 MB Flash và 8 MB PSRAM. Espressif có phiên bản chính thức ESP32-S3-DevKitC-1-N16R8 với cấu hình bộ nhớ này. [12] Tên gọi tương tự trên board của hãng khác chưa đủ để xác nhận pinout trùng với board chính thức.

Nhiều development board S3 có hai cổng USB. Một cổng kết nối qua USB-to-UART bridge, trong khi cổng còn lại kết nối với ngoại vi USB bên trong ESP32-S3.

Hai cổng trông giống nhau nhưng đường đi của dữ liệu có thể rất khác nhau.

![So sánh đường USB trên Classic và S3](images/00-12-usb-paths.svg)

*Hình 00.12 — Đường giao tiếp USB trên Classic và một thiết kế DevKit S3 hai cổng điển hình.*

Với bộ nhớ PSRAM lớn, board này đặc biệt hữu ích cho những chương trình cần buffer dữ liệu, xử lý nhiều tác vụ có nhu cầu bộ nhớ lớn hoặc mở rộng sang các ứng dụng hình ảnh và âm thanh.

### Board 03 — ESP32-S3 SuperMini N4R2

Board này vẫn sử dụng CPU hai nhân Xtensa LX7 của ESP32-S3. Nhiều thiết kế SuperMini sử dụng SoC trực tiếp trên PCB thay vì một module WROOM riêng.

Điểm khác biệt lớn nằm ở kích thước PCB, cấu hình bộ nhớ và số chân được đưa ra ngoài.

Phiên bản N4R2 mục tiêu có:

| Thành phần | Dung lượng |
|---|---:|
| Flash | 4 MB |
| PSRAM | 2 MB |
| SRAM nội | 512 KB |

Một biến thể SoC tương ứng với cấu hình bộ nhớ này là ESP32-S3FH4R2, tích hợp 4 MB Flash và 2 MB PSRAM trong package. [6, 9]

![Cấu hình bộ nhớ của hai board S3](images/00-13-memory-codes.svg)

*Hình 00.13 — Cách đọc dung lượng Flash và PSRAM trong hai cấu hình bộ nhớ mục tiêu của board S3.*

Không nên nhìn kích thước nhỏ của SuperMini rồi kết luận CPU của nó yếu hơn CPU trên DevKit S3.

Cả hai đều thuộc dòng ESP32-S3. Nếu hoạt động ở cùng tần số và trong cùng điều kiện, chúng có năng lực xử lý CPU cơ bản tương đương nhau. Sự khác biệt sẽ trở nên rõ rệt khi ứng dụng cần nhiều bộ nhớ, nhiều GPIO hoặc phụ thuộc vào thiết kế nguồn, anten và ngoại vi của board.

### Board 04 — ESP32-C3 SuperMini

ESP32-C3 SuperMini hướng tới những ứng dụng cần một hệ thống kết nối không dây nhỏ gọn.

Nó có CPU RISC-V một nhân, Wi-Fi, Bluetooth LE và ngoại vi USB Serial/JTAG tích hợp.

Cổng USB trên những thiết kế C3 SuperMini phổ biến có thể kết nối trực tiếp tới chip, không cần một IC USB-to-UART riêng.

Tuy nhiên, cần phân biệt USB Serial/JTAG của C3 với USB OTG của S3. Việc cả hai board đều có cổng USB Type-C không có nghĩa là chúng có khả năng USB giống nhau.

Tên **SuperMini** cũng không đảm bảo một thiết kế phần cứng thống nhất giữa mọi nhà sản xuất. Chúng ta sẽ sử dụng pinout và cấu hình của đúng phiên bản board mục tiêu trong Chương 02.

## 00.7. Tổng kết

ESP32 là một họ vi điều khiển SoC tích hợp CPU, bộ nhớ nội và nhiều ngoại vi chuyên dụng. Nhiều dòng trong họ ESP32 còn tích hợp khả năng giao tiếp vô tuyến.

Ba dòng chip được sử dụng trong cuốn sách có những đặc điểm riêng:

- **Classic:** đa dụng, có DAC và Bluetooth Classic.
- **S3:** hai nhân LX7, USB OTG, hỗ trợ PSRAM và tăng tốc xử lý vector.
- **C3:** một nhân RISC-V, thích hợp cho các hệ thống kết nối nhỏ gọn.

Cần phân biệt rõ SoC, module, development board và board variant. Chúng thuộc những cấp độ khác nhau của cùng một hệ thống.

Khi lập trình, chúng ta không chỉ điều khiển CPU. Chúng ta còn cấu hình các khối phần cứng để chúng có thể thực hiện công việc thay cho CPU.

Trong chương tiếp theo, trước khi viết bất kỳ chương trình nào, chúng ta sẽ tìm hiểu chuyện gì xảy ra kể từ khoảnh khắc ESP32 được cấp điện.

Tại sao đôi khi chỉ cần nối một dây vào GPIO là ESP32 không còn khởi động được? Nút BOOT thực sự làm gì? Và điều gì xảy ra khi nguồn điện không đủ ổn định?

**Chương 01 — Nguồn điện, reset và quá trình khởi động.**

---

*Tài liệu tham khảo: các nguồn [1]–[12] được liệt kê trong [Nguồn chương 00](sources.md), để tập hợp vào Phụ lục E khi dàn trang toàn sách.*
