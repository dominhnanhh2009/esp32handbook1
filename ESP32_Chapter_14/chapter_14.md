# Chương 14 — I²C: nhiều thiết bị trên hai đường tín hiệu

## 14.1. Mở chuyện — Từ UART một-đối-một sang "hội trường thiết bị" hai dây

Ở cuối Chương 13, chúng ta dừng lại trước một câu hỏi rất thực tế: UART giải quyết cực kỳ gọn gàng bài toán nối **hai** thiết bị với nhau, nhưng điều gì xảy ra khi bo mạch của bạn cần nói chuyện cùng lúc với một màn hình OLED, một cảm biến nhiệt độ–áp suất, một chip đồng hồ thời gian thực (RTC) và một bộ DAC rời 12-bit như MCP4725 ở Chương 09? Nếu mỗi thiết bị lại đòi riêng một cặp dây `TX/RX` và một bộ UART phần cứng, hai đến ba bộ UART của ESP32 sẽ cạn sạch ngay lập tức, còn bo mạch thì chằng chịt đường đồng.

Đây chính là bài toán mà các kỹ sư của **Philips Semiconductors** (nay là NXP) phải đối mặt vào đầu thập niên 1980 khi thiết kế bo mạch TV màu thế hệ mới. Trong một chiếc TV thời đó, bộ vi xử lý điều khiển phải chỉnh âm lượng, đổi kênh bộ thu sóng, đọc phím bấm mặt trước, lưu kênh vào bộ nhớ EEPROM và điều khiển chip giải mã màu. Nếu nối từng IC bằng đường song song hay từng cặp dây riêng lẻ, chi phí bo mạch in và số chân đóng gói IC sẽ đội lên chóng mặt. Năm 1982, Philips công bố **I²C** (*Inter-Integrated Circuit*, đọc là *"ai-squea-xi"* hoặc *"ai-tu-xi"*) — một chuẩn bus nối tiếp cho phép hàng chục IC trên cùng một mạch điện dùng chung đúng **hai sợi dây tín hiệu**. [1]

![Bo mạch TV màu Philips thế hệ khung K12i dùng IC DIP TDA2572A và các linh kiện rời](images/14-01-philips-tv-pcb.jpg)

*Hình 14.1 — Một bảng mạch IF/Synchro trong TV màu Philips (khung K12i) với IC đóng gói DIP `TDA2572A` và các linh kiện xung quanh. Nhu cầu kết nối ngày càng nhiều IC bên trong thiết bị điện tử gia dụng thập niên 1980 chính là động lực khai sinh bus hai dây I²C của Philips. Ảnh của Mister rf trên Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [11]

Để hình dung cách I²C vận hành trước khi chạm tới bất kỳ hàm lập trình nào, hãy tưởng tượng bus I²C như một **"hội trường thiết bị"**:

- **Chỉ có đúng một chủ tọa điều phối** (**Controller**, tài liệu cũ gọi là *Master*). Chủ tọa giữ cây gậy bắt nhịp cho toàn hội trường (đường đồng hồ **`SCL`**) và là người duy nhất quyết định lúc nào mở phiên, gọi ai và lúc nào đóng phiên.
- **Cả hội trường dùng chung đúng một chiếc micro** (đường dữ liệu **`SDA`**). Mọi thiết bị đều nghe được những gì phát ra trên micro, nhưng tại một thời điểm chỉ một bên được cầm micro nói — đó là truyền hai chiều theo lượt (**half-duplex**).
- **Mỗi vị khách trong hội trường (**Target**, tài liệu cũ gọi là *Slave*) đeo một thẻ số ghế riêng** (**địa chỉ 7-bit**, chẳng hạn `0x3C` cho màn hình OLED, `0x76` cho cảm biến áp suất, `0x60` cho DAC MCP4725). Khi chủ tọa gõ búa mở phiên và gọi đúng số ghế, tất cả các ghế khác vẫn nghe thấy nhưng **im lặng**; chỉ đúng thiết bị mang số ghế ấy giơ tay xác nhận rồi nhận lệnh hoặc trả lời.
- Thậm chí bạn có thể cắm thêm một thiết bị **"spy"** ngồi góc phòng (như một máy phân tích logic hay một ESP32 thứ ba chỉ cấu hình chân ở chế độ đọc `INPUT`) không đeo số ghế, không bao giờ đụng vào micro — chỉ lặng lẽ ghi chép lại toàn bộ cuộc trao đổi trên hai đường dây.

![Sơ đồ kiến trúc bus I2C theo ẩn dụ hội trường thiết bị với một Controller, nhiều Target và một thiết bị quan sát thụ động](images/14-02-auditorium-bus-topology.svg)

*Hình 14.2 — Mô hình "hội trường thiết bị" của bus I²C: một ESP32 đóng vai Controller giữ nhịp `SCL` và gọi từng Target theo địa chỉ 7-bit trên đường `SDA` dùng chung; tất cả nối song song vào hai đường có pull-up lên `3,3 V` và dùng chung `GND`.*

Đặt cạnh hai chuẩn giao tiếp nối tiếp phổ biến khác của Phần III, vai trò của I²C hiện ra rất rõ:

| Giao thức | Số dây tín hiệu | Dây clock chung | Chiều truyền dữ liệu | Tổ chức kết nối | Chương học |
|---|---|---|---|---|---|
| **UART** | 2 (`TX`, `RX`) | Không | Full-duplex (`TX`/`RX` riêng) | 1 – 1 (không địa chỉ) | Chương 13 |
| **I²C** | **2 (`SDA`, `SCL`)** | **Có (`SCL`)** | **Half-duplex (dùng chung `SDA`)** | **1 Controller – nhiều Target (có địa chỉ)** | **Chương 14** |
| **SPI** | 4+ (`SCK`, `MOSI`, `MISO`, mỗi thiết bị 1 `CS`) | Có (`SCK`) | Full-duplex thông thường (`MOSI`/`MISO` riêng) | 1 Controller – nhiều Target (chọn bằng chân `CS`) | Chương 15 |

I²C đánh đổi tốc độ tối đa và khả năng truyền đồng thời hai chiều của SPI để đổi lấy **số dây cực ít** và **cơ chế đánh địa chỉ ngay trên đường dữ liệu**. Khi bạn chỉ cần đọc nhiệt độ vài lần mỗi giây, chỉnh độ sáng màn hình nhỏ hay cấu hình thanh ghi một con chip, hai sợi dây của I²C là lựa chọn khó đánh bại.

---

## 14.2. Bên trong bus I²C: Open-drain, Pull-up, Half-duplex và cấu trúc một giao dịch

### Quay lại câu hỏi bỏ ngỏ ở Chương 06: từ open-drain đến luật phát biểu trên bus

Ở mục `06.6` của Chương 06, chúng ta đã biết một sự thật quan trọng về điện: **nếu nối chung hai đầu ra push-pull lên cùng một dây, chỉ cần một bên đẩy `HIGH` (`3,3 V`) và bên kia kéo `LOW` (`0 V`) là dòng ngắn mạch sẽ phá hỏng chân GPIO**. Giải pháp về mặt điện là **open-drain** kết hợp với một điện trở kéo lên (**pull-up**): mọi thiết bị trên bus chỉ có đúng hai thao tác — **kéo dây xuống `GND`** (xuất mức `0`) hoặc **nhả dây ra trạng thái trở kháng cao `Hi-Z`** để điện trở pull-up tự kéo đường dây về `3,3 V` (mức `1`).

I²C áp dụng open-drain cho **cả hai đường `SDA` lẫn `SCL`**. Nhờ đặc tính *wired-AND* đó, chỉ cần một thiết bị bất kỳ kéo đường dây xuống `0 V`, cả đường dây lập tức ở mức `LOW`; chỉ khi mọi thiết bị cùng nhả tay, đường dây mới trở về `HIGH`.

![Cơ chế open-drain với điện trở pull-up và hai bẫy thực tế khi chọn điện trở quá lớn hoặc ghép song song quá nhiều module](images/14-03-opendrain-pullup-parallel.svg)

*Hình 14.3 — (A) Trên đường open-drain, không bao giờ có xung đột chập nguồn giữa hai thiết bị. (B) Nhưng điện trở pull-up quyết định chất lượng sóng: quá lớn (chỉ dùng pull-up nội `~45 kΩ`) khiến cạnh lên cong tròn chậm chạp; quá nhỏ (ghép song song nhiều module có sẵn pull-up) khiến dòng kéo vượt ngưỡng làm mức `LOW` bị nâng lên và gây lỗi `ACK`.* [1]

Nhưng như Chương 06 đã lưu ý, **open-drain mới chỉ cứu chân chip khỏi cháy**, chứ chưa đảm bảo dữ liệu không bị chồng chéo. Nếu hai thiết bị cùng phát biểu vào chiếc micro `SDA`, tín hiệu sẽ bị trộn thành một chuỗi bit vô nghĩa. Đó là lúc tầng giao thức của I²C bước vào với bốn quy tắc gọn ghẽ:

1. **HALF-DUPLEX trên `SDA`:** Hai hướng truyền (Controller → Target và Target → Controller) chia sẻ duy nhất một đường `SDA` **theo lượt**. Chú ý rằng *half-duplex* là cách mô tả tính chất chia sẻ đường dữ liệu của bus I²C, không phải tên một chế độ cấu hình bạn phải bật trong code. Ngay cả bit phản hồi `ACK`/`NACK` cũng nằm trên chính đường `SDA` nhờ cơ chế trao micro theo từng khung 9 xung nhịp.
2. **Quy tắc lấy mẫu theo nhịp `SCL`:** Khi đang truyền bit dữ liệu, bên phát chỉ được phép thay đổi mức điện áp trên `SDA` **trong lúc `SCL = LOW`**. Khi `SCL` lên `HIGH`, `SDA` phải đứng yên tuyệt đối để bên nhận lấy mẫu sạch sẽ.
3. **Điều kiện `START` và `STOP` — hai ngoại lệ duy nhất:** Vì dữ liệu không bao giờ được đổi khi `SCL = HIGH`, I²C tận dụng đúng hai pha "phạm luật có chủ đích" đó làm tiếng gõ búa của chủ tọa:
   - **`START` (`S`):** `SDA` hạ từ `HIGH` xuống `LOW` **trong khi `SCL` đang `HIGH`** → báo hiệu mở phiên giao dịch mới.
   - **`STOP` (`P`):** `SDA` nâng từ `LOW` lên `HIGH` **trong khi `SCL` đang `HIGH`** → báo hiệu đóng phiên, trả bus về trạng thái rảnh (`SCL = HIGH`, `SDA = HIGH`).
4. **Bit thứ 9 — `ACK` / `NACK`:** Sau đúng 8 xung `SCL` truyền 8 bit (từ bit cao nhất **MSB** đến bit thấp nhất **LSB**), bên phát **nhả đường `SDA`** ở xung thứ 9 để nhường micro cho bên nhận trả lời:
   - Nếu bên nhận kéo `SDA` xuống **`LOW`** → **`ACK`** (*Acknowledge* — *"Tôi đã nghe và nhận byte này"*).
   - Nếu không ai kéo `SDA` xuống (pull-up giữ **`HIGH`**) → **`NACK`** (*Not Acknowledge* — *"Không có ai ở địa chỉ này"*, hoặc *"Tôi bận / không nhận thêm nữa"*).

![Dạng sóng vật lý một byte I2C gồm START, 7 bit địa chỉ cộng 1 bit R/W, bit thứ 9 ACK/NACK và STOP](images/14-04-start-stop-sampling.svg)

*Hình 14.4 — Dạng sóng chuẩn của byte địa chỉ đầu tiên trên bus I²C (ví dụ gọi Target `0x3C` theo chiều ghi `W = 0`, tạo thành byte `0x78` trên dây). Chỉ có duy nhất `START` và `STOP` được phép đổi `SDA` khi `SCL` đang ở mức `HIGH`.*

Hãy nhớ hai điều rất dễ nhầm khi mới làm việc với I²C:

- **Phân biệt địa chỉ 7-bit với byte `Addr + R/W` trên dây:** Datasheet của một số cảm biến cũ ghi *"Write address: `0x78`, Read address: `0x79`"*. Đó thực chất là **địa chỉ 7-bit `0x3C` (`0111100₂`) đã được dịch trái 1 bit** rồi ghép thêm bit `0` (Write) hoặc `1` (Read) vào vị trí LSB (`(0x3C << 1) | 0 = 0x78`, `(0x3C << 1) | 1 = 0x79`). Trong thư viện `Wire` của Arduino-ESP32, bạn **luôn truyền địa chỉ 7-bit thuần (`0x3C`)**; thư viện và phần cứng sẽ tự dịch trái và gắn bit `R/W`. Ngoài ra, chuẩn I²C dành riêng hai dải địa chỉ **`0x00–0x07`** và **`0x78–0x7F`** cho các lệnh đặc biệt (như General Call hay địa chỉ 10-bit), nên thiết bị 7-bit thông thường nằm trong khoảng **`0x08–0x77`** (tối đa `112` ghế hợp lệ trên một bus). [1]
- **`ACK` không phải checksum ứng dụng:** Bit `ACK` ở xung thứ 9 chỉ xác nhận rằng có thiết bị đúng địa chỉ đang lắng nghe hoặc phần cứng vừa nhận đủ 8 bit ở tầng bus. Nó **không** đảm bảo giá trị nhiệt độ bạn vừa đọc ra là chính xác hay lệnh ứng dụng bạn gửi có hợp lệ về mặt logic (nếu cần xác thực dữ liệu trong môi trường nhiễu, thiết bị thật sẽ dùng thêm byte CRC như các cảm biến SHT3x/SHT4x).

![Ảnh chụp dao động ký LeCroy giải mã trực tiếp một giao dịch I2C thực tế gồm đường SDA vàng và SCL hồng](images/14-05-i2c-scope-decode.jpg)

*Hình 14.5 — Giao dịch I²C thật đo trên dao động ký số LeCroy: kênh `C1` (vàng) là `SDA` đã giải mã thành địa chỉ ghi `0x24(W)` nối tiếp các byte dữ liệu (`0x00`, `0x00`, `0x4C` `'L'`, `0x65` `'e'`, `0x43` `'C'`, `0x72` `'r'`, `0x6F` `'o'`, `0x79` `'y'`…), còn kênh `C2` (hồng) là các cụm 9 xung đồng hồ trên `SCL`. Ảnh của LeCroy France trên Wikimedia Commons, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).* [12]

### Một cuộc trao đổi hoàn chỉnh diễn ra ra sao?

Nếu bạn đã quen lập trình mạng, hãy tạm mượn một phép liên hệ tư duy: một giao dịch I²C khá giống một lượt yêu cầu–phản hồi ngắn — mở phiên (`START`), gọi đúng đích kèm hướng ghi hay đọc (`Addr + R/W`), kiểm tra đích có nghe máy không (`ACK`), trao đổi các byte dữ liệu, rồi đóng phiên (`STOP`). (Tất nhiên đây chỉ là phép so sánh để dễ nhớ; I²C không có kết nối TCP hay socket nào cả.)

Trong thực tế lập trình ESP32, gần như mọi thao tác với cảm biến, EEPROM, RTC hay màn hình OLED đều quy về **ba mẫu giao dịch** trong Hình 14.6:

![Ba mẫu giao dịch I2C cốt lõi: Ghi dữ liệu, Đọc nhiều byte với NACK byte cuối, và Đọc thanh ghi bằng Repeated START](images/14-06-transaction-and-repeated-start.svg)

*Hình 14.6 — Ba mẫu giao dịch chuẩn của I²C. Chú ý màu sắc cho thấy đúng bên đang cầm đường `SDA` ở từng khung: khi đọc nhiều byte, chính **Controller** phát `ACK` sau các byte đầu để báo "đọc tiếp" và phát **`NACK`** sau byte cuối để báo Target nhả `SDA` cho phép phát `STOP`.*

Hãy nhìn kỹ mẫu số 3 — **Đọc thanh ghi bằng Repeated START (`Sr`)**:

Hầu hết IC I²C (cảm biến, đồng hồ RTC, chip điều khiển nguồn) tổ chức dữ liệu bên trong thành các **thanh ghi** (*register*) được đánh số `0x00`, `0x01`, `0x02`… Để đọc giá trị từ thanh ghi `0x02`, Controller phải làm hai việc liên tiếp: đầu tiên **ghi** 1 byte chỉ định số thanh ghi (`0x02`), sau đó **đọc** dữ liệu trả về từ thanh ghi đó. Thay vì phát `STOP` (thả hội trường) rồi lại phát `START` mới, chủ tọa có thể phát ngay một điều kiện **`Repeated START` (`Sr`)** — giữ nguyên quyền kiểm soát bus và lập tức đổi chiều từ `Write` sang `Read` trên cùng địa chỉ Target. Cơ chế này vừa gọn hơn, vừa ngăn một Controller khác (trên bus nhiều chủ tọa) chen vào giữa làm lệch con trỏ thanh ghi.

### Clock Stretching — khi Target cần Controller tạm dừng nhịp đồng hồ

Một chi tiết cực kỳ thông minh có sẵn ngay trong chuẩn **I²C** gốc: không chỉ `SDA`, mà chính đường đồng hồ **`SCL`** cũng là **open-drain (*wired-AND*)**. Điều đó mở ra một cơ chế gọi là **Clock Stretching** (*kéo dài xung nhịp*):

Giả sử Controller vừa gửi `Addr + R(1)` để hỏi đọc dữ liệu từ một cảm biến hoặc một vi điều khiển Target, nhưng Target chưa tính xong giá trị kịp cho 8 xung `SCL` kế tiếp. Lúc đó, Target chỉ việc **chủ động kéo ghìm đường `SCL` xuống `LOW`** — giống như vị khách trong hội trường giơ biển *"chờ tôi lật sổ một nhịp!"*. Khi Controller nhả `SCL` định đẩy lên `HIGH` để phát xung tiếp theo, nó đọc lại chân `SCL` thấy dây vẫn đang ở `LOW` nên **bắt buộc đứng đợi**. Chỉ khi Target chuẩn bị xong dữ liệu và thả `SCL` về `HIGH`, Controller mới tiếp tục phát nhịp đọc như bình thường. [1]

![Dạng sóng cơ chế Clock Stretching trong chuẩn I2C khi Target kéo ghìm đường SCL ở mức LOW để yêu cầu Controller chờ](images/14-07-clock-stretching-waveform.svg)

*Hình 14.7 — **Clock Stretching** là tính năng tiêu chuẩn của chính bus I²C (không phải tính năng riêng của thế hệ sau): nhờ `SCL` là open-drain, Target có thể giữ `SCL` ở mức `LOW` để tạm dừng nhịp đọc của Controller trong lúc chuẩn bị dữ liệu. Nếu Target giữ quá lâu (hoặc bị treo), Controller sẽ ngắt giao dịch theo timeout (`50 ms` mặc định trên Arduino-ESP32 `3.3.12`).*

Chúng ta cần nắm chắc cơ chế này ngay từ đây, bởi sang mục `14.3` và `14.4` bạn sẽ thấy một khác biệt phần cứng rất lớn giữa các dòng chip ESP32 khi đóng vai Target chính là **có hay không mạch tự động Clock Stretching**!

---

## 14.3. Phần cứng I²C trên bốn board ESP32: số bộ I²C, chọn chân và mạch pull-up thực tế

Trước khi cắm một sợi dây nào, hãy đối chiếu khả năng phần cứng I²C của bốn board mục tiêu từ [Chương 02](../ESP32_Chapter_02/chapter_02.md) và mã nguồn `arduino-esp32 3.3.12`: [2][3][6][7]

![Bản đồ số bộ I2C và cặp chân khuyến nghị trên bốn board mục tiêu theo Arduino-ESP32 3.3.12](images/14-08-boards-i2c-map.svg)

*Hình 14.8 — Số lượng bộ I²C phần cứng (`SOC_I2C_NUM`) và cặp chân khuyến nghị cho bốn board. ESP32-C3 chỉ có **một** bộ I²C (`Wire`, không có `Wire1`) và cặp chân mặc định `GPIO8`/`GPIO9` đụng LED + nút `BOOT` nên cần chuyển sang `GPIO5`/`GPIO6`.*

| Board mục tiêu | Số bộ I²C (`SOC_I2C_NUM`) | Đối tượng sẵn có | Mặc định variant (`3.3.12`) | **Khuyến nghị của chương (`SDA` / `SCL`)** | Đặc thù Target mode |
|---|---|---|---|---|---|
| **ESP32 Classic** (D0WD-V3) | `2` | `Wire`, `Wire1` | `21` / `22` | **`21` / `22`** | Không có hardware clock stretching (dùng `slaveWrite()`) |
| **ESP32-S3 DevKit N16R8** | `2` | `Wire`, `Wire1` | `8` / `9` | **`8` / `9`** | Có hardware clock stretching (`onRequest()`) |
| **ESP32-S3 SuperMini N4R2** | `2` | `Wire`, `Wire1` | `8` / `9` | **`8` / `9`** | Có hardware clock stretching (`onRequest()`) |
| **ESP32-C3 SuperMini** | **`1`** | **Chỉ `Wire`** | `8` / `9` *(bẫy LED + BOOT!)* | **`5` / `6`** | Có hardware clock stretching (`onRequest()`) |

Có ba điểm phần cứng cần ghi nhớ ngay từ bảng trên:

1. **Dùng thống nhất đối tượng `Wire` và luôn truyền rõ cặp chân `(SDA_PIN, SCL_PIN)`:** Vì ESP32-C3 không có `Wire1`, dùng `Wire` giúp code của bạn chuyển qua lại giữa cả 4 board mà không lỗi biên dịch. Nhờ **GPIO Matrix** (Chương 00), bạn có thể gán `SDA`/`SCL` sang bất kỳ GPIO nào hỗ trợ **vào–ra hai chiều** (tuyệt đối **không chọn các chân chỉ-vào `GPIO34, 35, 36, 39` trên ESP32 Classic** vì I²C phải kéo được dây xuống `LOW`). Trên **ESP32-C3 SuperMini**, như đã hẹn tại Bảng tra cứu nhanh I²C ở Chương 02, gọi `Wire.begin(5, 6)` sẽ tránh trọn vẹn cặp `GPIO8`/`GPIO9` đang gắn LED tích hợp, nút `BOOT` và strapping.
2. **Pull-up nội của ESP32 chưa đủ cho bus thực tế:** Trong `arduino-esp32 3.3.12`, `Wire.begin()` tự động bật điện trở kéo lên nội bộ trên hai chân `SDA`/`SCL` (`enable_internal_pullup = 1`). [4] Tuy nhiên, pull-up nội trên ESP32 rất yếu (khoảng **`45 kΩ`**). Với dây cắm dài vài cm trên breadboard hay tốc độ `400 kHz`, cạnh lên tín hiệu sẽ nạp điện dung dây quá chậm và bị bo tròn (Hình 14.3B), gây mất `ACK` hoặc đọc sai bit chập chờn. **Giải pháp chuẩn:** luôn gắn một cặp điện trở pull-up ngoài **`4,7 kΩ`** nối `SDA` và `SCL` lên `3,3 V` cho toàn bus (nếu bạn dùng module breakout thương mại như màn hình OLED hay MCP4725 đã hàn sẵn trở `4,7 kΩ`–`10 kΩ` trên bo, không cần gắn thêm).
3. **Xử lý thực tế khi nhiều module đều "tốt bụng" hàn sẵn pull-up:** Nếu bạn cắm song song 4–5 module mà mỗi module đều hàn sẵn pull-up `4,7 kΩ`, tổng trở tương đương chỉ còn khoảng $4{,}7\text{ k}\Omega / 5 = 940\,\Omega$ (dòng kéo xuống `GND` tại `0,4 V` khoảng $(3{,}3 - 0{,}4)/940 \approx 3{,}09\text{ mA}$, vượt ngưỡng dòng sink chuẩn `3 mA` của I²C Standard/Fast-mode). [1] Lúc đó các IC yếu không kéo được mức `LOW` xuống đủ thấp (`< 0,4 V`) và toàn bus sẽ lỗi. Thay vì vội cầm mỏ hàn khò linh kiện dán đầy rủi ro, hãy đi theo thứ tự ba giải pháp sau:
   - **Bước 1 — Đo kiểm tra trước khi lo (tắt nguồn, đo ôm từ `SDA`/`SCL` lên `3,3 V`):** Nhiều module breakout hiện đại thực chất dùng trở **`10 kΩ`** (mã in `103`) chứ không phải `4,7 kΩ` (`472`). Ghép 5 module `10 kΩ` song song vẫn còn **`2,0 kΩ`** ($I_{\text{sink}} \approx 1{,}45\text{ mA} < 3\text{ mA}$) — cắm chung hoàn toàn bình thường, không cần sửa gì!
   - **Bước 2 — Giải pháp thực dụng, không cần mỏ hàn và mở rộng tốt nhất:** Dùng **module chia kênh I²C (*I²C multiplexer* như `TCA9548A`, 8 kênh độc lập)**. Tại mỗi thời điểm nó chỉ nối đúng nhánh đang chọn vào bus chính, nhờ vậy **cô lập hoàn toàn điện trở pull-up giữa các nhánh** (dù ghép 5 hay 8 module vẫn an toàn) và giải quyết luôn trường hợp nhiều module giống nhau bị **trùng địa chỉ 7-bit**.
   - **Bước 3 — Can thiệp trực tiếp lên module (khi làm mạch cố định):** Ưu tiên module có sẵn **cầu cắt `I2C PU`** (chỉ cần rạch nhẹ bằng dao rọc giấy, không cần mỏ hàn), hoặc gỡ bớt cặp trở dán pull-up trên các module thừa sao cho tổng trở tương đương toàn bus nằm gọn trong vùng **`2,2 kΩ – 10 kΩ`**. *(Tuyệt đối **không** thử "bù" pull-up quá mạnh bằng cách gắn thêm trở pull-down xuống `GND` hay mắc trở nối tiếp trên chân nguồn `VCC`: trở pull-down tạo cầu chia áp kéo tụt mức `HIGH` xuống sát ngưỡng chết logic mà lúc `LOW` hầu như không gánh hộ được dòng nào, còn trở nối tiếp trên `VCC` gây sụt áp làm module brownout khi tải thay đổi!)*

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — Điện áp logic `3,3 V` và pull-up `5 V`:**
> - **Không kéo điện trở pull-up của `SDA`/`SCL` lên chân `5 V`** rồi nối trực tiếp vào GPIO ESP32. Các chân GPIO của ESP32 làm việc ở mức logic **`3,3 V`**; điện áp kéo lên `5 V` sẽ đi qua diode bảo vệ vào rail `3,3 V` và có thể làm hỏng chip (Chương 01).
> - Nhiều module I²C cũ thiết kế cho Arduino Uno có sẵn trở pull-up nối lên chân `VCC` của chính module đó. **Trước khi cấp `5 V` cho một module I²C**, hãy kiểm tra sơ đồ mạch hoặc dùng đồng hồ đo điện áp tại `SDA`/`SCL` lúc chưa nối vào ESP32: nếu đo thấy `~5 V`, bạn bắt buộc phải dùng mạch chuyển mức logic hai chiều I²C (*bidirectional level shifter* dùng MOSFET như `BSS138`), hoặc cấp `3,3 V` nếu module hỗ trợ `3,3 V`.
> - Mọi thiết bị trên cùng một bus I²C **bắt buộc nối chung `GND`**.

---

## 14.4. Ánh xạ giao dịch sang thư viện `Wire` (`arduino-esp32 3.3.12`)

Trong Arduino-ESP32, API I²C nằm trong lớp `TwoWire` của **thư viện đi kèm `Wire`** — bạn phải khai báo tường minh **`#include <Wire.h>`** (không có sẵn trong `Arduino.h`). Đối tượng mặc định `Wire` được khai báo sẵn cho bộ I²C số 0. [2]

Trước khi đi vào từng hàm, hãy nói thẳng một sự thật mà ngay cả người lập trình Arduino lâu năm cũng từng "dính bẫy": **bản thân giao thức I²C ở mục `14.2` vốn rất gọn** — chỉ có gửi/nhận byte, Master lo `START`/`STOP`/địa chỉ/`Sr`, còn Slave điền byte vào chỗ trống và kéo `SCL` khi cần. Phần gây rối chính là **thiết kế lịch sử từ năm 2006 của thư viện `Wire`**: nó nhồi chung cả hai vai trò Master và Slave vào đúng một lớp `TwoWire`, đặt tên `beginTransmission()` dù chưa hề truyền gì ra dây, và để cùng tên hàm `Wire.write()` mang hành vi khác nhau tùy ngữ cảnh gọi! Tệ hơn nữa, cùng một tập hàm Arduino biên dịch trơn tru trên mọi board, nhưng hành vi thực tế bên dưới (cỡ đệm, mã lỗi, hay Target trên AVR so với ESP32 Classic và S3/C3) lại khác hẳn — đúng nghĩa **"write once, compile everywhere" nhưng không xác định hành vi**. Vì vậy, chiến lược khôn ngoan nhất của mục này là **xem chuỗi sơ đồ bên dưới để hiểu rõ đúng một lần chuyện gì xảy ra trên RAM và trên dây**, sau đó khi làm dự án thật bạn chỉ cần **dùng thẳng các khung hàm bọc sạch ở mục `14.5` và `14.8.3`** (chép và chỉnh tham số) mà không phải nhớ lắt nhắt từng ngoại lệ của `Wire`.

### Bản đồ lớp `Wire`: phần dùng chung, chỉ Master và chỉ Slave

Bước đầu tiên để hết nhầm lẫn là tách rạch ròi ba vùng hàm trên cùng một đối tượng `Wire` (đối chiếu trực tiếp `Wire.h` và `Wire.cpp` của `3.3.12`): [2][3]

![Bản đồ quyền hạn và bộ đệm của lớp TwoWire tách riêng phần dùng chung, chỉ Master và chỉ Slave](images/14-09-wire-api-roles-map.svg)

*Hình 14.9 — Cùng đối tượng `Wire`, nhưng tại một thời điểm nó chỉ đóng đúng **một** vai trò (Controller hay Target) tùy overload `Wire.begin()` bạn gọi. Đặc biệt, **Target (Slave) không bao giờ dùng `beginTransmission()` / `endTransmission()`** — hai hàm đó bị khóa ngay ở Slave mode.*

### Controller (Master): ba luồng giao dịch theo trục thời gian thực

Trên `arduino-esp32 3.3.12` (chạy trên driver `driver/i2c_master.h` của `ESP-IDF 5.5.5`), mọi giao dịch Master đều đi qua cặp bộ đệm RAM mặc định **`128 byte`** mỗi chiều (gấp 4 lần mức `32 byte` trên Arduino Uno AVR), tốc độ mặc định **`100 kHz`** (tối đa `1 MHz`) và thời gian chờ mặc định **`50 ms`** (`Wire.setTimeOut(ms)`). [3][4]

Ba biểu đồ thời gian dưới đây dùng chung một hệ trục đồng bộ 3 hàng (**CPU Master** ↔ **Dây bus `SCL/SDA` phân màu rõ bên kéo `SDA`** ↔ **Phản ứng thụ động bên Slave**) để bạn thấy chính xác khoảnh khắc nào hàm chỉ chạm vào RAM và khoảnh khắc nào tín hiệu thực sự chạy ra dây:

#### Luồng 1 — Ghi một chiều với `endTransmission(true)` (*One-shot Write*)

![Biểu đồ thời gian đồng trục cho luồng Master Ghi 1 chiều endTransmission(true) và phản ứng thụ động của Slave](images/14-10-wire-write-true-timeline.svg)

*Hình 14.10 — **`beginTransmission()` và `write()` chưa hề phát tín hiệu gì ra bus!** Chỉ đến `endTransmission(true)` (blocking tối đa `50 ms`), toàn bộ `txBuffer` mới chạy thành một dải ngang duy nhất ra dây `SCL/SDA`. Bên Slave, phần cứng tự kéo `SDA` trả `ACK` ở từng byte, và đúng vạch `STOP` (`P`), driver mới kích hoạt thụ động `onReceive()`.* [3][4][5]

Giá trị trả về thực tế của `Wire.endTransmission(true)` trong `arduino-esp32 3.3.12` (khi `txLength == 0`, driver gọi `i2c_master_probe()` để quét bus): [3][4]
- **`0`**: Thành công (nhận đủ `ACK`).
- **`2`**: Nhận **`NACK`** (trên `3.3.12`, cả `ESP_FAIL` lẫn `ESP_ERR_NOT_FOUND` đều quy về `2`; thư viện không tách mã `2` địa chỉ / mã `3` dữ liệu và không trả mã `1` tràn đệm như Arduino AVR cũ — nếu `write()` vượt `128 B`, chính `write()` trả `0`).
- **`5`**: **Timeout (`50 ms`)** — thường do thiếu pull-up, dây `SDA`/`SCL` bị kẹt `LOW`, hoặc Target kéo dài `SCL` quá lâu.
- **`4`**: Lỗi khác (chưa gọi `begin()`, địa chỉ $\ge 128$, hoặc đang ở Slave mode).

#### Luồng 2 — Đọc thẳng với `requestFrom()` + `available()` / `read()`

![Biểu đồ thời gian đồng trục cho luồng Master Đọc thẳng requestFrom và phản ứng thụ động của Slave](images/14-11-wire-read-timeline.svg)

*Hình 14.11 — `requestFrom(addr, len, true)` chặn luồng gọi cho tới khi phát xong `S + Addr(R)`, đợi Slave kéo `SCL` chuẩn bị dữ liệu (nếu có *clock stretching*), nhận đủ `len` byte vào `rxBuffer` và phát `NACK + STOP`. Sau khi `requestFrom()` trả về số byte thực nhận, bus đã rảnh hoàn toàn — `available()` và `read()` chỉ rút từng byte từ RAM (non-blocking, trả `int` `-1` nếu rỗng).* [3][4][5]

#### Luồng 3 — Ghi-rồi-đọc ngay bằng Repeated START (`endTransmission(false)` + `requestFrom()`)

![Biểu đồ thời gian đồng trục cho luồng Master Repeated START endTransmission(false) nối tiếp requestFrom với 1 dải bus ngang duy nhất](images/14-12-wire-repeated-start-timeline.svg)

*Hình 14.12 — Khi truyền `false` vào `endTransmission(false)`, **`3.3.12` vẫn CHƯA phát gì ra bus!** Nó chỉ bật cờ `nonStop = true` và giữ nguyên mutex chờ lời gọi `requestFrom()` ngay sau đó (với **đúng cùng địa chỉ `0x3C`**) để bắn nguyên tử một dải ngang nối đuôi `S → Write → Sr → Read → P` (`i2c_master_transmit_receive()`). Nếu quên gọi `requestFrom()` hoặc truyền sai địa chỉ, giao dịch sẽ lỗi và giữ sai trạng thái khóa.* [3][4]

*(Lưu ý phụ để tránh nhầm với Chương 13: trái ngược với `Serial.flush()` chờ phát xong ra dây, `Wire.flush()` trong `3.3.12` chỉ đặt `rxIndex = rxLength = txLength = 0` — tức là **xóa sạch bộ đệm RAM** chứ không phát gì ra bus.)*

### Target (Slave chuẩn trên ESP32-S3 và ESP32-C3): vòng đời, sự thụ động và ống dẫn `Wire.write()`

Để biến một ESP32 thành Target mang địa chỉ `0x3C`, bạn đăng ký hai callback `Wire.onReceive(cb)` và `Wire.onRequest(cb)` **trước**, rồi gọi `Wire.begin(addr, sda, scl, freq)` (kiểm trả về `bool`: nếu dây `SDA` hoặc `SCL` đang bị kẹt `LOW` lúc khởi tạo, driver báo `"bad pin state"` và trả `false`). [3][5]

![Workflow vòng đời đầy đủ các hàm Wire theo trục thời gian cho Controller (Master) và Target chuẩn (ESP32-S3 / ESP32-C3)](images/14-13-master-and-slave-s3c3-workflow.svg)

*Hình 14.13 — Toàn cảnh vị trí từng hàm `Wire` theo trục thời gian từ `setup()` qua `loop()` / task nền đến `Wire.end()` cho cả Controller (Master) và Target chuẩn (ESP32-S3, ESP32-C3).*

Điểm khiến người mới hay bỡ ngỡ nhất ở chế độ Target là **tính thụ động**: bạn không bao giờ gọi `onReceive()` hay `onRequest()` trong `loop()`. Trên `arduino-esp32 3.3.12`, `Wire.begin(addr, ...)` tự tạo một **FreeRTOS task nền tên `i2c_slave_task`** nằm ngủ chờ sự kiện từ phần cứng I²C và chạy **song song với `loop()`**: [5]

![Biểu đồ timeseries sự thụ động của Target (ESP32-S3 / ESP32-C3) trên cùng trục thời gian với bus và vòng loop()](images/14-14-slave-passive-timeseries.svg)

*Hình 14.14 — Timeseries sự thụ động của Target (S3/C3): `i2c_slave_task` chỉ thức dậy tại đúng 2 vạch dọc — lúc Master kết thúc `STOP` của pha Ghi (gọi `onReceive()`) và lúc Master gửi `Addr + R` (phần cứng kéo `SCL = LOW` chờ `onRequest()`). Giữa hai task chỉ trao đổi biến qua ô khóa `portMUX_TYPE` siêu ngắn.*

Nhìn vào Hình 14.14, hãy phân biệt thật rạch ròi hai lớp ngữ cảnh bên trong Target:

- **Bên trong callback `onReceive()` / `onRequest()` (NGOÀI vùng khóa `portMUX`):** Vì `i2c_slave_task` là một task FreeRTOS thông thường chứ không phải ISR, bạn **hoàn toàn gọi được** `Wire.read()`, `Wire.write()`, `Wire.slaveWrite()` (và về mặt kỹ thuật không bị cấm gắt như ISR ở Chương 11 — dù vẫn nên tránh `Serial.print()` hay `delay()` nặng trong `onRequest()` kẻo kéo *clock stretching* vượt quá timeout `50 ms` của Master).
- **Bên trong vùng khóa `portENTER_CRITICAL(&g_mux)` … `portEXIT_CRITICAL(&g_mux)`:** Như đã học ở Chương 11 (`11.3`), `portENTER_CRITICAL` **tắt toàn bộ ngắt cục bộ và giữ spinlock**. Nếu đặt `Wire.read()`, `Wire.write()`, `Wire.slaveWrite()` hay `Serial.print()` *vào trong vùng khóa*, các hàm I/O đó có thể cố xin mutex hoặc chờ hàng đợi/FIFO lúc ngắt đang tắt → **treo cứng (deadlock), panic hoặc kích Interrupt Watchdog reset**. Do đó, vùng khóa chỉ dùng để **chép vài byte biến RAM trong `< 1 µs`**, thoát khóa xong mới gọi `Wire` hoặc `Serial` ở bên ngoài!

**Và đây là bẫy "nguy hiểm" nhất của `Wire.write()` ở chế độ Slave — phân biệt tận gốc `Wire.write()` với `Wire.slaveWrite()`:** [3][5]

![Giải phẫu đường ống Wire.write so với Wire.slaveWrite ở chế độ Target (Slave) trong Arduino-ESP32 3.3.12](images/14-15-slave-write-vs-slavewrite-pipes.svg)

*Hình 14.15 — `Wire.write()` chỉ chép vào `txBuffer` trên RAM. Nó chạy được trong `onRequest()` **chỉ vì** wrapper `onRequestService` của thư viện tự gọi `slaveWrite()` hộ ở cuối hàm! Nếu bạn gọi nhầm `Wire.write()` trong `onReceive()` hay `setup()`/`loop()` của Slave, dữ liệu sẽ **nằm chết trong RAM** vì `onReceiveService` không gọi `slaveWrite()`, còn `beginTransmission()`/`endTransmission()` bị khóa ở Slave mode. Muốn đẩy thẳng dữ liệu xuống phần cứng TX FIFO từ ngoài `onRequest()`, bắt buộc phải dùng **`Wire.slaveWrite(buf, len)`**!*

### Ngoại lệ phần cứng: Chế độ Target trên ESP32 Classic

ESP32 Classic làm **Controller (Master)** hoàn toàn xuất sắc giống hệt S3 và C3. Ngoại lệ duy nhất chỉ xảy ra khi bạn dùng **ESP32 Classic đóng vai Target (Slave)**:

Ngay sau khi Target gửi `ACK` cho `Addr + R(1)`, chỉ vài micro-giây sau Master sẽ phát ngay 8 xung `SCL` để đọc dữ liệu. Trên **ESP32-S3 và ESP32-C3**, phần cứng tự kéo `SCL = LOW` (*clock stretching*) để đợi `onRequest()` nạp byte mới vào TX FIFO. Ngược lại, **silicon I²C của ESP32 Classic không có mạch hardware *clock stretching* ở chế độ Target**, và trong `esp32-hal-i2c-slave.c` của `3.3.12`, nhánh ngắt duy nhất kích `onRequest()` trên Classic nằm bên trong ngắt `STOP` (`I2C_TRANS_COMPLETE_INT_ENA`). [5]

Điều này mang tính **tuyệt đối do phần cứng và driver** (không phải do CPU bận hay giữ lock lâu): kể cả khi CPU Classic rảnh 100%, **`onRequest()` luôn luôn chỉ chạy sau khi lượt đọc đã kết thúc `STOP`** — quá muộn cho lượt đọc hiện tại! Phần cứng Classic buộc phải đẩy thẳng những gì **đã nằm sẵn trong Hardware TX FIFO từ trước** (rỗng thì ra `0x00`, còn byte cũ thì ra byte cũ).

![So sánh ba tầng dây SCL/SDA, TX FIFO phần cứng và CPU giữa ESP32-S3/C3 và ESP32 Classic ở chế độ Target](images/14-16-target-s3c3-vs-classic.svg)

*Hình 14.16 — Mối nối nhân–quả trực tiếp giữa **không có hardware Clock Stretching** trên Classic với **yêu cầu nạp trước TX FIFO bằng `Wire.slaveWrite()`**. Trên S3/C3, phần cứng tự dừng `SCL` chờ `onRequest()`. Trên Classic, `SCL` chạy tuột nên phần cứng đọc thẳng TX FIFO ngay lập tức.* [5]

Do đó, khi lập trình Target trên ESP32 Classic, bạn phải đi theo một workflow riêng và lường trước **ba vấn đề nan giải đặc thù** trong Hình 14.17:

![Workflow riêng và ba vấn đề nan giải đặc thù khi dùng ESP32 Classic làm I2C Target](images/14-17-classic-slave-workflow-pitfalls.svg)

*Hình 14.17 — Workflow bắt buộc của ESP32 Classic Target (nạp sẵn bằng `Wire.slaveWrite()` trong `setup()` và ngay trong `onReceive()`, dùng giao thức 2 pha Ghi → `STOP` + `delay()` → Đọc) cùng ba vấn đề nan giải cần tránh (race condition với Master, không trả lời được dữ liệu tươi khi đọc thẳng, và bẫy `i2c_ll_txfifo_rst()` nếu gọi `slaveWrite()` bừa bãi từ `loop()`).* [5]

Trong thực tế, nếu viết firmware Target cần chạy đồng nhất trên cả bốn board, bạn chỉ cần dùng khung bọc sẵn nhánh `#if CONFIG_IDF_TARGET_ESP32` như Ví dụ 2A (`14.6`) hoặc chép thẳng **Khung chép nhanh Target** ở mục `14.8.3`.

---

## 14.5. Ví dụ 1 (1 board) — I²C Bus Scanner & giao tiếp IC thật không cần thư viện

Trước khi nối hai ESP32 với nhau, hãy trang bị hai công cụ bạn sẽ dùng đi dùng lại gần như trong mọi dự án I²C sau này: một chương trình **quét bus (Bus Scanner)** độc lập để điểm danh các thiết bị trên mạch, và bộ **reusable snippet** đọc/ghi thanh ghi chuẩn cùng cách điều khiển trực tiếp bộ DAC MCP4725 đã hẹn từ Chương 09.

### Phần A — Complete example: I²C Bus Scanner (chẩn đoán mạch và tìm địa chỉ)

**Thiết lập phần cứng và mục tiêu:** Nạp chương trình vào bất kỳ board nào trong 4 board (cấu hình PlatformIO ở Chương 02). Đổi `SDA_PIN`/`SCL_PIN` đúng theo board của bạn (nhớ `5`/`6` cho C3 SuperMini). Nếu chưa có module I²C ngoài, bạn vẫn có thể chạy thử với hai điện trở pull-up `4,7 kΩ` nối `SDA`/`SCL` lên `3,3 V` (hoặc cắm một cảm biến/OLED/MCP4725 có sẵn trên bàn). Chương trình sẽ quét toàn bộ `112` địa chỉ hợp lệ (`0x08..0x77`) mỗi `5` giây bằng cách gọi `Wire.beginTransmission(addr)` + `Wire.endTransmission(true)` không kèm byte dữ liệu nào (kích hoạt `i2c_master_probe()` trong `3.3.12`) và phân loại rõ thiết bị có mặt với lỗi kẹt bus.

```cpp
// Ví dụ 1 (Complete example) — I2C Bus Scanner cho Arduino-ESP32 3.3.12
// Chép vào src/main.cpp với cấu hình board tương ứng ở Chương 02.

#include <Arduino.h>
#include <Wire.h>
#include <cstdint>

// Chọn cặp chân I2C theo board (Bảng mục 14.3 & Chương 02):
// - ESP32 Classic (D0WD-V3):     SDA = 21, SCL = 22
// - ESP32-S3 DevKit N16R8:       SDA = 8,  SCL = 9
// - ESP32-S3 SuperMini N4R2:     SDA = 8,  SCL = 9
// - ESP32-C3 SuperMini (né 8/9): SDA = 5,  SCL = 6
constexpr int SDA_PIN = 21;
constexpr int SCL_PIN = 22;
constexpr uint32_t I2C_FREQ_HZ = 100000;      // 100 kHz Standard-mode
constexpr uint16_t I2C_TIMEOUT_MS = 50;       // Timeout mỗi lần thăm dò
constexpr uint32_t SCAN_INTERVAL_MS = 5000;

uint32_t g_lastScanMs = 0;

void scanI2cBus() {
  Serial.println("\n--- Bat dau quet bus I2C (0x08..0x77) ---");
  unsigned foundCount = 0;
  unsigned timeoutCount = 0;

  for (uint8_t addr = 0x08; addr <= 0x77; ++addr) {
    Wire.beginTransmission(addr);
    uint8_t err = Wire.endTransmission(true);  // 0=ACK, 2=NACK, 5=Timeout, 4=Khac

    if (err == 0) {
      Serial.printf("  [OK]      Tim thay thiet bi tai dia chi 7-bit: 0x%02X\n",
                    static_cast<unsigned>(addr));
      ++foundCount;
    } else if (err == 5) {
      ++timeoutCount;
      if (timeoutCount <= 3) {
        Serial.printf("  [TIMEOUT] 0x%02X (ma 5) -> kiem tra pull-up / day ket LOW!\n",
                      static_cast<unsigned>(addr));
      }
    } else if (err != 2) {
      Serial.printf("  [LOI %u]  Tai dia chi 0x%02X\n",
                    static_cast<unsigned>(err), static_cast<unsigned>(addr));
    }
  }

  if (timeoutCount > 0) {
    Serial.printf("Canh bao: %u lan timeout. Kiem tra dien tro pull-up 4,7 kOhm, "
                  "chung GND va day SDA/SCL co bi cham GND khong.\n", timeoutCount);
  } else if (foundCount == 0) {
    Serial.println("Ket qua: Bus ranh, khong co thiet bi nao phan hoi ACK.");
  } else {
    Serial.printf("Ket qua: Tim thay tong cong %u thiet bi.\n", foundCount);
  }
}

void setup() {
  Serial.begin(115200);
  delay(300);

  if (!Wire.begin(SDA_PIN, SCL_PIN, I2C_FREQ_HZ)) {
    Serial.println("LOI: Khong khoi tao duoc Wire! Kiem tra cap chan SDA/SCL.");
    while (true) {
      delay(1000);
    }
  }
  Wire.setTimeOut(I2C_TIMEOUT_MS);

  Serial.printf("I2C Scanner san sang (SDA=%d, SCL=%d, %lu Hz)\n",
                SDA_PIN, SCL_PIN, static_cast<unsigned long>(I2C_FREQ_HZ));
  scanI2cBus();
  g_lastScanMs = millis();
}

void loop() {
  uint32_t now = millis();
  if (now - g_lastScanMs >= SCAN_INTERVAL_MS) {
    g_lastScanMs = now;
    scanI2cBus();
  }
}
```

**Kết quả mong đợi:**
- Nếu có nối module (ví dụ màn hình OLED ở `0x3C` và MCP4725 ở `0x60`), Serial Monitor in chính xác địa chỉ 7-bit `0x3C`, `0x60` (và báo tổng cộng `2` thiết bị).
- Nếu bus đang trống nhưng mạch điện đúng (pull-up tốt), toàn bộ `112` địa chỉ đều trả mã `2` (`NACK`) và chương trình kết luận *"Bus rảnh, không có thiết bị nào phản hồi ACK"* trong chưa đầy vài chục mili-giây.
- Ngược lại, nếu bạn cố tình nối thử `SDA` hoặc `SCL` xuống `GND`, chương trình lập tức báo mã `5` (`TIMEOUT`) và chậm hẳn lại — một dấu hiệu chẩn đoán phần cứng tức thì.

### Phần B — Reusable snippets: đọc/ghi thanh ghi chuẩn & điều khiển DAC 12-bit MCP4725

Khi làm việc với cảm biến hay IC I²C thật bên ngoài (như BMP280, DS3231, MPU6050), hai thao tác bạn cần nhất là ghi 1 byte vào thanh ghi và đọc `N` byte từ thanh ghi bằng **Repeated START**. Hai hàm tự chứa dưới đây có thể chép thẳng vào dự án (sau khi đã gọi `Wire.begin(SDA_PIN, SCL_PIN, I2C_FREQ_HZ)`):

```cpp
// Reusable snippet — Ghi 1 byte vao thanh ghi va doc N byte bang Repeated START
// Yeu cau: #include <Wire.h>, #include <cstddef>, #include <cstdint>, da goi Wire.begin(...)

bool i2cWriteReg(uint8_t addr, uint8_t reg, uint8_t value) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission(true) == 0;
}

bool i2cReadRegs(uint8_t addr, uint8_t reg, uint8_t *buf, size_t len) {
  if (buf == nullptr || len == 0) {
    return false;
  }
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) {  // Repeated START (giu bus, chua phat)
    return false;
  }
  size_t got = Wire.requestFrom(addr, len, true);  // Phat nguyen tu Write -> Sr -> Read -> STOP
  if (got != len) {
    return false;
  }
  for (size_t i = 0; i < len; ++i) {
    int b = Wire.read();
    if (b < 0) {
      return false;
    }
    buf[i] = static_cast<uint8_t>(b);
  }
  return true;
}
```

Và đúng như đã hẹn ở Chương 09 (`09.6`), bạn **không cần cài bất kỳ thư viện bên ngoài nào** để điều khiển một IC thật như **DAC 12-bit MCP4725**. Theo datasheet của Microchip, chế độ *Fast Mode Write* của MCP4725 (cập nhật ngay điện áp ngõ ra mà không ghi mài mòn EEPROM) chỉ gồm đúng **2 byte dữ liệu** sau địa chỉ 7-bit `0x60` (khi chân `A0` nối `GND`, hoặc `0x61` khi `A0` nối `3,3 V`): byte đầu chứa 4 bit cấu hình `0000` (`C2=0, C1=0, PD=00`) ghép với 4 bit cao `D11..D8`, còn byte thứ hai chứa 8 bit thấp `D7..D0`. [9]

```cpp
// Reusable snippet — Dieu khien truc tiep DAC 12-bit MCP4725 khong can thu vien ngoai
// Tiep noi Chuong 09 (09.6): chay duoc tren ca 4 board ESP32 Classic, S3 va C3.
// Yeu cau: #include <Wire.h>, #include <cstdint>, da goi Wire.begin(...).
// addr = 0x60 (A0 -> GND) hoac 0x61 (A0 -> 3,3 V); code12 nam trong 0..4095.

bool mcp4725WriteFast(uint8_t addr, uint16_t code12) {
  if (code12 > 4095U) {
    code12 = 4095U;
  }
  Wire.beginTransmission(addr);
  Wire.write(static_cast<uint8_t>((code12 >> 8) & 0x0FU));  // 0000 + D11..D8
  Wire.write(static_cast<uint8_t>(code12 & 0xFFU));         // D7..D0
  return Wire.endTransmission(true) == 0;
}
// Vi du goi: mcp4725WriteFast(0x60, 2048); -> xuat khoang 1,65 V (nua thang 3,3 V)
```

Chỉ đúng 5 dòng gọi `Wire`, bạn đã biến một con chip DAC 12-bit thành công cụ mở rộng chạy đồng nhất trên cả ESP32 Classic, S3 và C3.

---

## 14.6. Ví dụ 2 (2 board ESP32) — Controller điều khiển module giả tưởng `MiniOLED-14`

Nhiều người khi mới lập trình nhúng thường nghĩ các thư viện cảm biến hay màn hình OLED có "phép màu" nào đó bên trong. Cách tốt nhất để gỡ bỏ lớp sương mù ấy là **tự đóng vai nhà sản xuất linh kiện**: ta thiết kế một module hiển thị **giả tưởng** mang tên **`MiniOLED-14`** với bản đặc tả thanh ghi rõ ràng, triển khai phần lõi module trên **ESP32 B (Target)**, rồi dùng **ESP32 A (Controller)** nói chuyện với nó thuần túy bằng `Wire`.

> **Phân biệt mô hình giả tưởng và thiết bị thật:** `MiniOLED-14` là đặc tả giao thức rút gọn do chương này đặt ra để bạn quan sát trực tiếp hai đầu giao tiếp mà không cần mua thêm màn hình rời — nó **không phải** bộ lệnh của chip màn hình SSD1306 ngoài đời thật. Tuy nhiên, kiến trúc bảng thanh ghi (`WHO_AM_I`, `CTRL`, `CONTRAST`, `STATUS`) và luồng giao dịch hoàn toàn giống cách các IC I²C thật vận hành.

### Đặc tả giao thức của `MiniOLED-14`

- **Địa chỉ 7-bit:** `0x3C`.
- **Tốc độ bus:** `100 kHz`.
- **Bản đồ 5 thanh ghi:**

| Mã thanh ghi | Tên | Quyền | Ý nghĩa và định dạng payload |
|---|---|---|---|
| `0x00` | `WHO_AM_I` | Chỉ đọc (`RO`) | Luôn trả mã định danh **`0x14`**. Cố ghi vào sẽ bị từ chối và đặt `STATUS = 0x02`. |
| `0x01` | `CTRL` | Đọc/Ghi (`RW`) | `0x00` = Tắt màn hình, `0x01` = Bật màn hình (mặc định `0x01`). |
| `0x02` | `CONTRAST` | Đọc/Ghi (`RW`) | Độ tương phản `0..255` (mặc định `128`). |
| `0x10` | `TEXT_BUF` | Chỉ ghi (`WO`) | Ghi `1..16` ký tự ASCII in được để hiển thị lên khung. Quá `16` ký tự: chỉ lưu `16` ký tự đầu và đặt `STATUS = 0x03`. |
| `0x20` | `STATUS` | Chỉ đọc (`RO`) | Mã trạng thái lần thao tác gần nhất: `0x00` = OK, `0x01` = Sai mã thanh ghi, `0x02` = Ghi vào thanh ghi chỉ đọc, `0x03` = Chuỗi quá `16` ký tự. |

![Bản đồ thanh ghi và luồng điều khiển giữa ESP32 A và module giả tưởng MiniOLED-14 chạy trên ESP32 B](images/14-18-minioled14-registers-flow.svg)

*Hình 14.18 — Cách một hàm ứng dụng ở tầng trên (`readWhoAmI()`, `setContrast()`, `writeText()`) dịch thẳng thành các giao dịch `Wire` tới đúng 5 thanh ghi của `MiniOLED-14` trên ESP32 B.*

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — Trình tự đấu nối hai board ESP32 trên bus I²C:**
> 1. **Nạp xong đúng chương trình cho từng board trước khi nối dây** (ESP32 A chạy code Controller, ESP32 B chạy code Target) để tránh trường hợp một board đang chạy firmware cũ đẩy push-pull `HIGH` trên chân `SDA`/`SCL`.
> 2. **Cấp nguồn riêng qua cáp USB cho từng board** (để mở cùng lúc 2 cửa sổ Serial Monitor) và **KHÔNG nối chân `3V3` của A sang `3V3` của B** (tránh hai bộ ổn áp LDO đấu song song).
> 3. **Chỉ lấy đúng một chân `3V3` (ví dụ của ESP32 A)** để kéo hai điện trở pull-up `4,7 kΩ` cho `SDA` và `SCL`. Không bao giờ kéo pull-up lên `5 V`.
> 4. **Nối `GND` chung trước**, sau đó mới nối thẳng `SDA ↔ SDA` và `SCL ↔ SCL` (khác với UART phải nối chéo `TX ↔ RX`).

![Sơ đồ nối dây hai ESP32 giao tiếp I2C với hai điện trở kéo lên 4,7 kOhm và GND chung](images/14-19-two-esp32-i2c-wiring.svg)

*Hình 14.19 — Sơ đồ đấu nối hai ESP32 cho Ví dụ 2. Hai đường `SDA`/`SCL` nối thẳng cùng tên, dùng chung `GND` và chỉ kéo một cặp điện trở pull-up `4,7 kΩ` lên nguồn `3,3 V` của ESP32 A.*

### Vì sao nối 2 ESP32 lại tách thành 2 giao dịch thay vì dùng Repeated START?

Trong Ví dụ 1 (`14.5`), khi đọc từ một **IC cảm biến phần cứng thật** (như BMP280, DS3231), bộ giải mã thanh ghi là mạch logic phần cứng phản hồi trong vài **nano-giây**, nên ta dùng Repeated START (`endTransmission(false)` + `requestFrom()`) cực kỳ trơn tru.

Nhưng ở Ví dụ 2, Target của chúng ta là một **ESP32 chạy phần mềm mô phỏng thanh ghi** bên trong FreeRTOS task nền `i2c_slave_task`. Nếu Controller A bắn `Write [0x02] → Repeated START → Read` liên tiếp nhau trong vài micro-giây, `i2c_slave_task` trên ESP32 B **chưa kịp chạy xong `onReceive()`** để cập nhật `selectedReg = 0x02` (và trên ESP32 Classic chưa kịp gọi `Wire.slaveWrite()`), khiến pha Đọc nhận nhầm giá trị của thanh ghi cũ! Vì vậy, khi giao tiếp giữa hai ESP32, Controller A tách bước chọn thanh ghi thành một giao dịch ghi kết thúc bằng `STOP` (`endTransmission(true)`), chờ ngắn `delay(2)` để `onReceive()` trên ESP32 B chạy trọn vẹn, rồi mới gọi `requestFrom(0x3C, 1, true)` — bảo đảm chạy ổn định trên **mọi tổ hợp** của 4 board (Classic ↔ S3, S3 ↔ C3, Classic ↔ C3…).

![So sánh giữa dùng Repeated START và tách hai giao dịch có delay 2 ms khi hai ESP32 giao tiếp thanh ghi I2C](images/14-20-two-esp32-repeated-start-vs-split.svg)

*Hình 14.20 — (A) Dùng Repeated START với ESP32 Target làm pha đọc bắn tới trước khi `i2c_slave_task` kịp chạy xong `onReceive()`. (B) Tách thành `endTransmission(true)` → `delay(2)` → `requestFrom()` tạo đủ khoảng nghỉ cho `onReceive()` cập nhật thanh ghi (và nạp sẵn TX FIFO trên Classic) trước khi Controller đọc.*

### Chương trình cho ESP32 B (Target — giả lập `MiniOLED-14` ở địa chỉ `0x3C`)

```cpp
// Ví dụ 2A (Complete example) — ESP32 B: Target gia lap MiniOLED-14 (0x3C)
// Chay duoc tren ca 4 board (co xu ly rieng nhanh Classic vs S3/C3).

#include <Arduino.h>
#include <Wire.h>
#include <cstddef>
#include <cstdint>
#include <cstring>

// Chon cap chan I2C theo loai board cua ESP32 B (Bảng mục 14.3):
// Classic: 21/22 | S3 DevKit & S3 SuperMini: 8/9 | C3 SuperMini: 5/6
constexpr int SDA_PIN = 8;
constexpr int SCL_PIN = 9;
constexpr uint8_t MINI_OLED_ADDR = 0x3C;
constexpr uint32_t I2C_FREQ_HZ = 100000;

// Ban do thanh ghi theo dac ta MiniOLED-14
constexpr uint8_t REG_WHO_AM_I = 0x00;
constexpr uint8_t REG_CTRL     = 0x01;
constexpr uint8_t REG_CONTRAST = 0x02;
constexpr uint8_t REG_TEXT_BUF = 0x10;
constexpr uint8_t REG_STATUS   = 0x20;

constexpr uint8_t WHO_AM_I_VAL  = 0x14;
constexpr uint8_t ERR_OK        = 0x00;
constexpr uint8_t ERR_BAD_REG   = 0x01;
constexpr uint8_t ERR_READ_ONLY = 0x02;
constexpr uint8_t ERR_TOO_LONG  = 0x03;

constexpr size_t MAX_TEXT_LEN = 16;

struct MiniOledState {
  uint8_t selectedReg = REG_WHO_AM_I;
  uint8_t ctrl = 0x01;
  uint8_t contrast = 128;
  uint8_t status = ERR_OK;
  char text[MAX_TEXT_LEN + 1] = "READY";
  bool dirty = true;
};

portMUX_TYPE g_mux = portMUX_INITIALIZER_UNLOCKED;
MiniOledState g_oled;

// Chi goi khi da nam giu g_mux
uint8_t readSelectedRegLocked() {
  switch (g_oled.selectedReg) {
    case REG_WHO_AM_I: return WHO_AM_I_VAL;
    case REG_CTRL:     return g_oled.ctrl;
    case REG_CONTRAST: return g_oled.contrast;
    case REG_STATUS:   return g_oled.status;
    default:           return 0xFF;
  }
}

void onTargetReceive(int numBytes) {
  if (numBytes <= 0) {
    return;
  }

  // Doc het du lieu tu Wire vao mang cuc bo ben ngoai vung khoa
  uint8_t rx[32];
  size_t count = 0;
  while (Wire.available() > 0) {
    int b = Wire.read();
    if (b < 0) {
      break;
    }
    if (count < sizeof(rx)) {
      rx[count++] = static_cast<uint8_t>(b);
    }
  }
  if (count == 0) {
    return;
  }

  const uint8_t reg = rx[0];
  const size_t payloadLen = count - 1;
  uint8_t nextReplyByte = 0xFF;

  portENTER_CRITICAL(&g_mux);
  g_oled.selectedReg = reg;

  if (payloadLen == 0) {
    // Khung 1 byte: Controller chi dang chon thanh ghi de sap doc
    if (reg != REG_WHO_AM_I && reg != REG_CTRL &&
        reg != REG_CONTRAST && reg != REG_STATUS) {
      g_oled.status = ERR_BAD_REG;
      g_oled.dirty = true;
    }
  } else {
    // Khung >= 2 byte: Controller ghi du lieu vao thanh ghi
    switch (reg) {
      case REG_WHO_AM_I:
      case REG_STATUS:
        g_oled.status = ERR_READ_ONLY;
        break;
      case REG_CTRL:
        g_oled.ctrl = (rx[1] & 0x01U);
        g_oled.status = ERR_OK;
        break;
      case REG_CONTRAST:
        g_oled.contrast = rx[1];
        g_oled.status = ERR_OK;
        break;
      case REG_TEXT_BUF: {
        size_t copyLen = payloadLen;
        if (copyLen > MAX_TEXT_LEN) {
          copyLen = MAX_TEXT_LEN;
          g_oled.status = ERR_TOO_LONG;
        } else {
          g_oled.status = ERR_OK;
        }
        for (size_t i = 0; i < copyLen; ++i) {
          uint8_t ch = rx[1 + i];
          g_oled.text[i] = (ch >= 32 && ch <= 126) ? static_cast<char>(ch) : '?';
        }
        g_oled.text[copyLen] = '\0';
        break;
      }
      default:
        g_oled.status = ERR_BAD_REG;
        break;
    }
    g_oled.dirty = true;
  }

  nextReplyByte = readSelectedRegLocked();
  portEXIT_CRITICAL(&g_mux);

#if CONFIG_IDF_TARGET_ESP32
  // ESP32 Classic khong co slave clock stretching -> nap san TX FIFO truoc khi doc
  Wire.slaveWrite(&nextReplyByte, 1);
#else
  (void)nextReplyByte;
#endif
}

void onTargetRequest() {
  uint8_t replyByte = 0xFF;
  portENTER_CRITICAL(&g_mux);
  replyByte = readSelectedRegLocked();
  portEXIT_CRITICAL(&g_mux);

#if !CONFIG_IDF_TARGET_ESP32
  // ESP32-S3 / ESP32-C3 tu keo SCL LOW doi onRequest() nap byte tra loi
  Wire.write(&replyByte, 1);
#else
  (void)replyByte;
#endif
}

const char *statusText(uint8_t st) {
  switch (st) {
    case ERR_OK:        return "OK";
    case ERR_BAD_REG:   return "BAD_REG";
    case ERR_READ_ONLY: return "READ_ONLY";
    case ERR_TOO_LONG:  return "TOO_LONG";
    default:            return "UNKNOWN";
  }
}

void renderFrame(const MiniOledState &s) {
  Serial.println("\n+------------------+");
  if (s.ctrl & 0x01U) {
    Serial.printf("| %-16s |  [PWR=ON  CTR=%3u]\n", s.text, static_cast<unsigned>(s.contrast));
  } else {
    Serial.printf("| %-16s |  [PWR=OFF CTR=%3u]\n", "(DISPLAY OFF)", static_cast<unsigned>(s.contrast));
  }
  Serial.printf("+------------------+  [STATUS=0x%02X %s]\n",
                static_cast<unsigned>(s.status), statusText(s.status));
}

void setup() {
  Serial.begin(115200);
  delay(300);

  Wire.onReceive(onTargetReceive);
  Wire.onRequest(onTargetRequest);

  if (!Wire.begin(MINI_OLED_ADDR, SDA_PIN, SCL_PIN, I2C_FREQ_HZ)) {
    Serial.println("LOI: Khoi tao I2C Target that bai! Kiem tra pull-up 4,7 kOhm "
                   "va dam bao SDA/SCL khong bi ket LOW.");
    while (true) {
      delay(1000);
    }
  }

#if CONFIG_IDF_TARGET_ESP32
  uint8_t initReply = WHO_AM_I_VAL;
  Wire.slaveWrite(&initReply, 1);
#endif

  Serial.printf("MiniOLED-14 Target san sang tai 0x%02X (SDA=%d, SCL=%d)\n",
                static_cast<unsigned>(MINI_OLED_ADDR), SDA_PIN, SCL_PIN);
}

void loop() {
  MiniOledState snap;
  bool shouldRender = false;

  portENTER_CRITICAL(&g_mux);
  if (g_oled.dirty) {
    snap = g_oled;
    g_oled.dirty = false;
    shouldRender = true;
  }
  portEXIT_CRITICAL(&g_mux);

  if (shouldRender) {
    renderFrame(snap);
  }
}
```

### Chương trình cho ESP32 A (Controller — điều khiển `MiniOLED-14` theo đặc tả)

```cpp
// Ví dụ 2B (Complete example) — ESP32 A: Controller dieu khien MiniOLED-14 (0x3C)
// Gom lop ham theo dac ta va kich ban kiem thu ca truong hop dung lan edge case.

#include <Arduino.h>
#include <Wire.h>
#include <cstddef>
#include <cstdint>
#include <cstring>

// Chon cap chan I2C theo loai board cua ESP32 A (Bảng mục 14.3):
// Classic: 21/22 | S3 DevKit & S3 SuperMini: 8/9 | C3 SuperMini: 5/6
constexpr int SDA_PIN = 21;
constexpr int SCL_PIN = 22;
constexpr uint32_t I2C_FREQ_HZ = 100000;
constexpr uint16_t I2C_TIMEOUT_MS = 50;

constexpr uint8_t MINI_OLED_ADDR = 0x3C;
constexpr uint8_t WRONG_ADDR     = 0x3D;

constexpr uint8_t REG_WHO_AM_I = 0x00;
constexpr uint8_t REG_CTRL     = 0x01;
constexpr uint8_t REG_CONTRAST = 0x02;
constexpr uint8_t REG_TEXT_BUF = 0x10;
constexpr uint8_t REG_STATUS   = 0x20;

// --- Lop ham dieu khien MiniOLED-14 (dich yeu cau thanh transaction Wire) ---

uint8_t oledWriteBytes(uint8_t addr, uint8_t reg, const uint8_t *data, size_t len) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (data != nullptr && len > 0) {
    Wire.write(data, len);
  }
  return Wire.endTransmission(true);  // 0=OK, 2=NACK, 5=Timeout, 4=Khac
}

// Tach 2 buoc chon thanh ghi + doc de tuong thich ca ESP32 Classic Target
bool oledReadReg(uint8_t addr, uint8_t reg, uint8_t &outVal) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(true) != 0) {
    return false;
  }
  delay(2);  // Cho i2c_slave_task cua ESP32 B kip xu ly va nap TX FIFO

  size_t got = Wire.requestFrom(addr, static_cast<size_t>(1), true);
  if (got != 1) {
    return false;
  }
  int b = Wire.read();
  if (b < 0) {
    return false;
  }
  outVal = static_cast<uint8_t>(b);
  return true;
}

bool oledSetPower(bool on) {
  uint8_t v = on ? 0x01 : 0x00;
  return oledWriteBytes(MINI_OLED_ADDR, REG_CTRL, &v, 1) == 0;
}

bool oledSetContrast(uint8_t contrast) {
  return oledWriteBytes(MINI_OLED_ADDR, REG_CONTRAST, &contrast, 1) == 0;
}

bool oledWriteText(const char *msg) {
  if (msg == nullptr) {
    return false;
  }
  return oledWriteBytes(MINI_OLED_ADDR, REG_TEXT_BUF,
                        reinterpret_cast<const uint8_t *>(msg), strlen(msg)) == 0;
}

void printTargetStatus(const char *label) {
  uint8_t st = 0xFF;
  if (oledReadReg(MINI_OLED_ADDR, REG_STATUS, st)) {
    Serial.printf("  [%s] STATUS = 0x%02X\n", label, static_cast<unsigned>(st));
  } else {
    Serial.printf("  [%s] Khong doc duoc STATUS!\n", label);
  }
}

void runDemoSequence() {
  Serial.println("\n=== Bat dau chuoi kiem thu MiniOLED-14 ===");

  // 1. Nhan dien thiet bi bang WHO_AM_I
  uint8_t id = 0;
  if (oledReadReg(MINI_OLED_ADDR, REG_WHO_AM_I, id)) {
    Serial.printf("1. WHO_AM_I = 0x%02X (%s)\n",
                  static_cast<unsigned>(id), (id == 0x14) ? "DUNG MiniOLED-14" : "SAI MA");
  } else {
    Serial.println("1. LOI: Khong thay MiniOLED-14 tai 0x3C! Kiem tra day & pull-up.");
    return;
  }

  // 2. Dieu khien hop le: bat man hinh, chinh do sang, ghi chu
  oledSetPower(true);
  oledSetContrast(200);
  oledWriteText("HELLO ESP32 I2C");
  printTargetStatus("2. Ghi hop le");
  delay(1500);

  // 3. Edge case 1: goi sai dia chi 0x3D -> tang bus phai tra NACK (ma 2)
  uint8_t wrongVal = 100;
  uint8_t errWrong = oledWriteBytes(WRONG_ADDR, REG_CONTRAST, &wrongVal, 1);
  Serial.printf("3. Ghi vao dia chi sai 0x%02X -> endTransmission = %u (ky vong 2=NACK)\n",
                static_cast<unsigned>(WRONG_ADDR), static_cast<unsigned>(errWrong));

  // 4. Edge case 2: ghi vao thanh ghi chi-doc WHO_AM_I (0x00)
  // Tang bus van tra ACK (0), nhung tang ung dung dat STATUS = 0x02 (READ_ONLY)
  uint8_t fakeId = 0x99;
  uint8_t errRo = oledWriteBytes(MINI_OLED_ADDR, REG_WHO_AM_I, &fakeId, 1);
  Serial.printf("4. Ghi vao RO reg 0x00 -> endTransmission = %u (van ACK ở tang bus!)\n",
                static_cast<unsigned>(errRo));
  printTargetStatus("4. Sau ghi RO");
  delay(1500);

  // 5. Edge case 3: ghi chuoi dai hon 16 ky tu -> Target cat con 16 va bao 0x03
  oledWriteText("1234567890ABCDEFGHIJ");
  printTargetStatus("5. Chuoi > 16 ky tu");
  delay(1500);

  // 6. Tat man hinh roi bat lai
  oledSetPower(false);
  delay(1000);
  oledSetPower(true);
  oledSetContrast(128);
  oledWriteText("DONE OK");
  printTargetStatus("6. Ket thuc sach");
}

void setup() {
  Serial.begin(115200);
  delay(800);  // Cho ESP32 B khoi dong Target truoc

  if (!Wire.begin(SDA_PIN, SCL_PIN, I2C_FREQ_HZ)) {
    Serial.println("LOI: Khong khoi tao duoc Wire Controller!");
    while (true) {
      delay(1000);
    }
  }
  Wire.setTimeOut(I2C_TIMEOUT_MS);
  Serial.printf("Controller A san sang (SDA=%d, SCL=%d, %lu Hz)\n",
                SDA_PIN, SCL_PIN, static_cast<unsigned long>(I2C_FREQ_HZ));
}

void loop() {
  runDemoSequence();
  delay(6000);
}
```

### Kết quả mong đợi và bài học nhìn thấy ngay trên hai cửa sổ Serial Monitor

| Bước thử | Kết quả trên ESP32 A (Controller) | Kết quả trên ESP32 B (Target `MiniOLED-14`) | Ý nghĩa kỹ thuật cần rút ra |
|---|---|---|---|
| **1. `WHO_AM_I`** | `0x14 (DUNG MiniOLED-14)` | Không đổi màn hình | Mọi thư viện cảm biến đều bắt đầu bằng bước kiểm tra mã `WHO_AM_I` để biết đúng chip đang cắm trên bus. |
| **2. Ghi hợp lệ** | `STATUS = 0x00` | In khung `| HELLO ESP32 I2C  | [PWR=ON CTR=200]` | Lớp hàm thân thiện thực chất chỉ gói `[mã thanh ghi + dữ liệu]` thành một transaction `Wire`. |
| **3. Sai địa chỉ `0x3D`** | `endTransmission = 2 (NACK)` | Im lặng hoàn toàn | Không có thiết bị nào mang ghế `0x3D` nên không ai kéo `SDA` xuống ở bit thứ 9. |
| **4. Ghi `0x00` (`RO`)** | `endTransmission = 0` nhưng `STATUS = 0x02` | `[STATUS=0x02 READ_ONLY]` | **Minh họa trực tiếp quy tắc mục `14.2`:** tầng bus vẫn trả `ACK`, lỗi nghiệp vụ chỉ lộ ra ở tầng giao thức thiết bị (`STATUS`). |
| **5. Chuỗi `20` ký tự** | `STATUS = 0x03` | In `| 1234567890ABCDEF | [STATUS=0x03 TOO_LONG]` | Chặn tràn bộ đệm an toàn ở cả hai phía và báo mã lỗi tường minh. |

---

## 14.7. Mở rộng & Chuyện thật — Multi-controller I²C, MIPI I3C và I²C trong điện thoại Nokia

### Mở rộng ngay trong chuẩn I²C: Multi-controller, Arbitration và các mức tốc độ

Bên cạnh *Clock Stretching* đã học ở mục `14.2`, bản thân chuẩn **I²C** còn có hai mở rộng đáng biết khi thiết kế hệ thống lớn hơn:

1. **Multi-controller và Arbitration (khép lại câu hỏi bỏ ngỏ từ Chương 06):** Điều gì xảy ra nếu trên cùng một bus I²C có **hai chủ tọa** cùng mở phiên một lúc? Nhờ mạch open-drain *wired-AND*, mỗi chủ tọa vừa phát từng bit lên `SDA` vừa đọc lại chính đường `SDA` ở lúc `SCL = HIGH`. Chừng nào cả hai phát giống nhau thì không sao; ngay tại bit đầu tiên mà Chủ tọa 1 định nhả micro (`HIGH = 1`) nhưng đọc thấy bus bị Chủ tọa 2 kéo xuống (`LOW = 0`), **Chủ tọa 1 biết ngay mình đã thua phân xử (*arbitration lost*)**, lập tức ngừng phát và lùi về nghe mà **không hề làm hỏng dữ liệu của Chủ tọa 2**. Đây chính là đáp án ở tầng vật lý cho câu hỏi *"làm gì khi mức đọc về khác với bit định gửi"* từ mục `06.6`.
   - **Nhưng Arbitration có một giới hạn cực kỳ lắt léo ở tầng ứng dụng:** Phân xử chỉ xảy ra khi có ít nhất **1 bit khác nhau** giữa hai Controller! Giả sử cả Master 1 và Master 2 vô tình gửi đi **một giao dịch giống hệt nhau từng bit** (cùng địa chỉ Target, cùng mã lệnh/thanh ghi) trong cùng khoảnh khắc — chẳng hạn lệnh tăng bộ đếm, lệnh ghi cấu hình giống nhau, hay đọc một thanh ghi cờ tự xóa (*read-to-clear*). Vì không có bit nào khác biệt để phân xử, trên bus thực chất chỉ diễn ra **đúng 1 giao dịch vật lý** và Target chỉ thực thi **1 lần**, nhưng **cả Master 1 lẫn Master 2 đều nhận được `ACK` và đều tin lượt của riêng mình đã thành công!** Tai hại hơn nữa, vì trạng thái nội tại của hai Master vốn khác nhau, khi bước sang lượt yêu cầu–phản hồi kế tiếp, một bên có thể nhận dữ liệu hoặc trạng thái lệch hẳn kỳ vọng (ví dụ nghĩ thiết bị đã nhận 2 lần lệnh hoặc trạng thái đã chuyển theo kịch bản riêng của mình), buộc phần mềm phải gánh thêm những edge-case đồng bộ rất rối rắm. Do đó, **Arbitration chỉ bảo vệ khung truyền vật lý khi bit khác nhau chứ không thay thế được đồng bộ ứng dụng** — trong thực tế thiết kế nhúng, trừ khi thật sự bắt buộc, kiến trúc lành mạnh nhất vẫn là **chỉ dùng một Controller duy nhất** làm chủ bus I²C.
2. **Các mức tốc độ của I²C:** Phổ thông nhất trên vi điều khiển là **Standard-mode (`100 kHz`)** và **Fast-mode (`400 kHz`)** (ngoài ra còn có Fast-mode Plus `1 MHz` và High-speed `3,4 MHz` trên một số SoC chuyên dụng). Vì mọi cạnh lên của I²C đều phải chờ điện trở pull-up nạp điện dung dây, tốc độ càng cao càng đòi hỏi dây ngắn và điện trở pull-up nhỏ hơn.

### Thế hệ kế nhiệm: MIPI I3C

Chính giới hạn vật lý của điện trở pull-up — vừa tiêu hao dòng mỗi khi kéo `LOW`, vừa giới hạn tốc độ khó vượt vài MHz — đã thúc đẩy liên minh MIPI phát triển thế hệ kế nhiệm độc lập mang tên **MIPI I3C** (*Improved Inter-Integrated Circuit*). I3C vẫn giữ đúng hai sợi dây gọn nhẹ nhưng có thể **chuyển động linh hoạt giữa open-drain và push-pull** để đạt tốc độ tiêu chuẩn tới **`12,5 MHz`**, bổ sung gán địa chỉ động, ngắt trong băng (*In-Band Interrupt* — cảm biến báo ngắt ngay trên 2 dây mà không cần kéo thêm dây `INT` rời) và hỗ trợ tương thích ngược với nhiều thiết bị I²C cũ trên cùng bus trong điều kiện nhất định. [10]

### Chuyện thật — Ba "hội trường I²C" bên trong chiếc Nokia N900

Những chiếc điện thoại Nokia thời kỳ đỉnh cao là ví dụ kinh điển cho thấy bus hai dây nhỏ bé này gánh vác bao nhiêu công việc trong một sản phẩm thương mại thật. Hãy mở hồ sơ phần cứng công khai của chiếc smartphone **Nokia N900** (mã bo mạch `RX-51`, ra mắt năm 2009, dùng SoC **Texas Instruments OMAP3430** và chạy nhân Linux — sơ đồ phần cứng của nó được mô tả chi tiết trong tệp `omap3-n900.dts` của nhân Linux chính thức). [8]

![Bo mạch chủ Nokia N900 đã mở nắp chống nhiễu lộ chip quản lý nguồn TI TWL5030B trên bus I2C](images/14-21-nokia-n900-board.jpg)

*Hình 14.21 — Bo mạch chủ chiếc điện thoại **Nokia N900** (`RX-51`) sau khi mở lồng chống nhiễu: ngay cạnh cụm SoC/RAM xếp tầng Samsung là chip quản lý nguồn **`TI TWL5030B`** (tương thích họ TWL4030), giao tiếp trực tiếp với SoC qua bus `i2c1` ở địa chỉ `0x48`. Ảnh của Raimond Spekking trên Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [13]

Bên trong chiếc điện thoại gọn lỏn trong lòng bàn tay ấy có tới **ba bus I²C độc lập**, tách rạch ròi theo tốc độ và mức độ ưu tiên: [8]

- **Bus `i2c1` (`2,2 MHz`, đường ưu tiên cao):** Dành riêng cho chip quản lý nguồn trung tâm **TI TWL4030/TWL5030** ở địa chỉ `0x48` — lo toàn bộ điện áp nuôi lõi SoC, đồng hồ thời gian thực và phím cứng.
- **Bus `i2c2` (`100 kHz`, "hội trường" đông nhất — 9 IC dùng chung đúng 2 sợi dây):** Cặp chip giải mã âm thanh **TI TLV320AIC3x** (`0x18` và `0x19`), cảm biến ánh sáng môi trường **TSL2563** (`0x29`), mạch lái đèn flash camera **ADP1653** (`0x30`), chip điều khiển 9 kênh LED đèn nền bàn phím & báo trạng thái **LP5523** (`0x32`), chip đo dung lượng pin **BQ27200** (`0x55`), mạch khuếch đại tai nghe **TPA6130A2** (`0x60`), chip phát sóng FM **Si4713** (`0x63`) và mạch sạc pin **BQ24150A** (`0x6B`).
- **Bus `i2c3` (`400 kHz`):** Cảm biến gia tốc 3 trục **ST LIS302DL** (`0x1D`), cảm biến camera 5 MP **Toshiba ET8EK8** (`0x3E`) và chip DAC điều khiển cuộn dây lấy nét tự động thấu kính **ADI AD5820** (`0x0C`).

![Cụm camera Carl Zeiss 5 MP lấy nét tự động và đèn flash kép trên Nokia N900](images/14-22-nokia-n900-camera.jpg)

*Hình 14.22 — Cụm camera **Carl Zeiss Tessar AF 5 MP** cùng đèn flash LED kép của Nokia N900. SoC chỉnh phơi sáng cảm biến (`0x3E`), điều khiển mô-tơ lấy nét (`0x0C`) và kích đèn flash (`0x30`) qua các bus I²C, còn luồng pixel ảnh tốc độ cao đi riêng trên bus camera chuyên dụng CCP2. Ảnh của Raimond Spekking trên Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [14]

Chi tiết hay nhất nằm ở chính cụm camera ấy: **I²C không hề phải gánh dòng ảnh 5 megapixel!** Các kỹ sư Nokia dùng I²C làm **kênh điều khiển (control plane)** gọn nhẹ để ra lệnh cho cảm biến đặt ISO, tốc độ màn trập, vị trí lấy nét và bật flash; trong khi hàng chục megabit dữ liệu ảnh thô mỗi giây được đổ qua một đường truyền tốc độ cao riêng biệt (bus camera CCP2). Kiến trúc *"I²C điều khiển thanh ghi + bus tốc độ cao chở dữ liệu chính"* này vẫn là chuẩn mực trong hầu hết máy ảnh, chip âm thanh và màn hình hiện đại ngày nay.

---

## 14.8. Tổng kết và tra cứu nhanh

### 1. Quy trình chuẩn 3 bước, kiến thức cốt lõi & bảng cấu hình 4 board

**Quy trình chuẩn 3 bước khi triển khai I²C trên ESP32:**
1. **Chốt phần cứng:** Dùng chung `GND`, mắc đúng 1 cặp điện trở pull-up ngoài `4,7 kΩ` lên `3,3 V` (nếu các module chưa có sẵn; giữ tổng trở tương đương `2,2 kΩ – 10 kΩ`), **tuyệt đối không kéo lên `5 V`**, và chọn cặp chân hai chiều hợp lệ (không dùng `GPIO34–39` trên Classic).
2. **Khởi tạo tường minh & thăm dò:** `#include <Wire.h>`, gọi `Wire.begin(SDA_PIN, SCL_PIN, 100000)` (Controller) hoặc `Wire.begin(addr, SDA_PIN, SCL_PIN, 100000)` (Target), kiểm tra giá trị `bool`, đặt `Wire.setTimeOut(50)`, rồi chạy **Bus Scanner** (`14.5`) xác nhận địa chỉ 7-bit trước khi viết logic.
3. **Giao dịch đúng luồng & kiểm mã lỗi:** Luôn kiểm giá trị trả về của `endTransmission(true)` (`0` mới là OK) và số byte trả về của `requestFrom()`; với Repeated START (`endTransmission(false)`), bắt buộc gọi ngay `requestFrom()` cùng địa chỉ đích; với Target mode trên **ESP32 Classic**, luôn nạp sẵn phản hồi bằng `Wire.slaveWrite()`.

**Kiến thức cốt lõi:**
- **Từ khóa:** `bus`, `Controller`/`Target` (*Master*/*Slave*), `SDA`/`SCL`, `open-drain`, `pull-up`, **`half-duplex`**, địa chỉ 7-bit (`0x08–0x77`), `START` (`S`), `Repeated START` (`Sr`), `STOP` (`P`), `ACK`/`NACK`, `transaction`, `clock stretching`, `arbitration`, `MIPI I3C`.
- **Hội trường thiết bị:** `1` Controller phát nhịp `SCL` và điều phối phiên; nhiều Target nối song song chia sẻ `SDA` theo lượt; `SDA` chỉ đổi khi `SCL = LOW` (ngoại lệ duy nhất là `START` và `STOP`).
- **Mặc định `arduino-esp32 3.3.12`:** Bộ đệm `128 byte` mỗi chiều (khác `32 byte` AVR), tốc độ `100 kHz`, timeout `50 ms`, bật sẵn pull-up nội `~45 kΩ` (quá yếu cho bus thật).

| Board mục tiêu | Số bộ I²C | Đối tượng | Chân khuyến nghị (`SDA` / `SCL`) | Bẫy đặc thù cần nhớ |
|---|---|---|---|---|
| **ESP32 Classic** | `2` | `Wire`, `Wire1` | **`21` / `22`** | Không dùng `GPIO34–39` (input-only). Target **không có clock stretching** → phải nạp trước bằng `slaveWrite()`. |
| **ESP32-S3 DevKit N16R8** | `2` | `Wire`, `Wire1` | **`8` / `9`** | Né `GPIO35–37` (Octal PSRAM), `19/20` (USB) và strapping (`0, 3, 45, 46`). Target có clock stretching. |
| **ESP32-S3 SuperMini N4R2** | `2` | `Wire`, `Wire1` | **`8` / `9`** | Cả hai nằm trên header mặt trước; né RGB LED (`GPIO48`). Target có clock stretching. |
| **ESP32-C3 SuperMini** | **`1`** | **Chỉ `Wire`** | **`5` / `6`** | **Không có `Wire1`!** Phải đổi khỏi mặc định `8/9` vì trùng LED tích hợp, nút `BOOT` và strapping. Target có clock stretching. |

### 2. Bảng tra cứu API lõi (`TwoWire` / `Wire`, `#include <Wire.h>`, `arduino-esp32 3.3.12`)

| Hàm API | Công dụng & trả về | Hành vi thực thi (blocking / non-blocking) | Ràng buộc & bẫy dễ gây lỗi âm thầm |
|---|---|---|---|
| `Wire.begin(sda, scl, freq)` | Khởi tạo Controller (mặc định `freq = 0` → `100 kHz`, tối đa `1 MHz`). Trả `bool`. | Gọi 1 lần trong `setup()`. Cấp phát đệm `128 B` và tự gỡ ngoại vi cũ qua `periman`. | **Không gọi thiếu chân trên C3 SuperMini** (sẽ chiếm `GPIO8`/`GPIO9` là LED + nút `BOOT`). Pull-up nội `~45 kΩ` vẫn cần bổ sung trở ngoài `4,7 kΩ`. |
| `Wire.begin(addr, sda, scl, freq)` | Khởi tạo Target với địa chỉ 7-bit `addr` (`0x08..0x77`). Trả `bool`. | Tạo task nền `i2c_slave_task` để gọi `onReceive`/`onRequest`. | Trả **`false`** nếu `SDA` hoặc `SCL` đang bị kẹt `LOW` lúc khởi tạo (*"bad pin state"*). Đăng ký `onReceive`/`onRequest` trước khi gọi `begin()`. |
| `Wire.end()` | Dừng bộ I²C, giải phóng đệm RAM và trả chân về `periman`. Trả `bool`. | Chặn ngắn khi chờ lock. | Phải gọi `end()` trước nếu muốn đổi vai trò Controller ↔ Target hoặc đổi cặp chân `SDA`/`SCL`. |
| `Wire.setClock(freq)` | Đổi tần số `SCL` (`100000`, `400000`… tối đa `1000000` Hz). Trả `bool`. | Chỉ dùng ở chế độ Controller sau `begin()`. | Tốc độ `400 kHz` đòi hỏi pull-up ngoài đủ thấp (`2,2 kΩ – 4,7 kΩ`) và dây ngắn; quá chậm sẽ vỡ sóng. |
| `Wire.setTimeOut(ms)` | Đặt thời gian chờ tối đa mỗi giao dịch (mặc định **`50 ms`**). Trả `void`. | Non-blocking (chỉ lưu biến nội bộ). | Nếu Target cần clock stretch lâu, đặt timeout quá nhỏ sẽ cắt ngang giao dịch và trả mã lỗi `5`. |
| `Wire.beginTransmission(addr)` | Chuẩn bị địa chỉ 7-bit đích (`0x08..0x77`) và reset `txLength = 0`. Trả `void`. | **Không phát gì ra bus**; chỉ lưu biến và giữ lock nội bộ. | Truyền **địa chỉ 7-bit** (vd. `0x3C`, không phải `0x78`). Luôn phải kết thúc bằng `endTransmission()`. |
| `Wire.write(val)` / `Wire.write(buf, len)` | Nạp byte vào `txBuffer` trên RAM (Master, hoặc trong `onRequest()` trên S3/C3). Trả `size_t` số byte chép được. | **Non-blocking**, chỉ chép vào RAM (`128 B`). | Trả **`0`** nếu vượt `128 B`. **Bẫy Slave:** gọi `Wire.write()` ở `onReceive()` / `setup()` / `loop()` sẽ nằm chết trên RAM (phải dùng `slaveWrite()`). |
| `Wire.endTransmission(sendStop)` | **Chỉ Master.** `true`: phát ra bus, trả `0`=OK, `2`=NACK, `5`=Timeout, `4`=Khác. `false`: giữ lock chờ `requestFrom()`. | `true`: **Blocking** tới `STOP` / `50 ms`. `false`: **chưa phát bus**, giữ lock chờ `requestFrom()`. | Bị khóa ở Slave mode (trả `4`). Với `false`, bắt buộc gọi liền `requestFrom()` cùng `addr`. Trên `3.3.12` không tách mã `2`/`3`, không trả `1`. |
| `Wire.requestFrom(addr, len, sendStop)` | **Chỉ Master.** Đọc `len` byte từ Target `addr` (mặc định `sendStop = true`). Trả `size_t` số byte thực nhận (`0` nếu lỗi). | **Blocking** tới hết giao dịch / `50 ms`; sau `endTransmission(false)` sẽ chạy nguyên tử `Write → Sr → Read → STOP`. | Nếu `len > 128`, bị cắt âm thầm xuống `128` (gọi `setBufferSize()` trước `begin()` nếu cần lớn hơn). Luôn kiểm `got == len`. |
| `Wire.available()` / `Wire.read()` | **Dùng chung.** Kiểm số byte còn trong `rxBuffer` (`int`) và rút 1 byte (`0..255`, hoặc `-1` nếu rỗng). | **Non-blocking**, chỉ đọc RAM sau `requestFrom()` (Master) hoặc trong `onReceive()` (Slave). | **Không ép thẳng `Wire.read()` sang `uint8_t`** trước khi kiểm `< 0` (`-1` thành `0xFF`). |
| `Wire.onReceive(cb)` / `Wire.onRequest(cb)` | **Chỉ Slave.** Đăng ký callback nhận dữ liệu `void cb(int n)` và callback trả lời đọc `void cb()`. | Chạy thụ động trong task nền `i2c_slave_task` (gọi được `Wire.read()`/`write()`/`slaveWrite()` ngoài vùng khóa). | Bảo vệ biến chung với `loop()` bằng **`portMUX_TYPE`** — cấm đặt `Wire`/`Serial` trong vùng khóa. Trên **Classic**, `onRequest()` **tuyệt đối luôn chạy sau `STOP`** (do phần cứng + HAL). |
| `Wire.slaveWrite(buf, len)` | **Chỉ Slave.** Bơm thẳng dữ liệu xuống Hardware TX FIFO (bỏ qua `txBuffer`, không cần `beginTransmission`). Trả `size_t`. | Ghi thẳng FIFO (`32 B`) + `tx_queue`. | **Bắt buộc trên Classic Target** (gọi trong `setup()`/`onReceive()`). Trên Classic hàm này tự gọi `i2c_ll_txfifo_rst()` xóa FIFO cũ → không gọi bừa trong `loop()` lúc Master đang đọc. |

*(Hàm mở rộng ngoài bảng chính: `Wire1` chỉ có trên Classic/S3; `Wire.setBufferSize(n)` đổi cỡ đệm tối thiểu `32 B` trước `begin()`; `Wire.setPins(sda, scl)` cài chân trước khi thư viện khác gọi `Wire.begin()` không tham số; `Wire.flush()` chỉ xóa sạch bộ đệm phần mềm `RX`/`TX`, không phát ra dây.)*

### 3. Khung chép nhanh (bọc sạch bẫy `Wire`) & bảng tra cứu snippet theo nhu cầu

**Khung chép nhanh 1 — Master (3 hàm bọc gọn cho IC thật, che sạch mọi bẫy `Wire`):**

```cpp
#include <Wire.h>
#include <cstddef>
#include <cstdint>

bool i2cWriteReg(uint8_t addr, uint8_t reg, uint8_t val) {
  Wire.beginTransmission(addr);
  Wire.write(reg);
  Wire.write(val);
  return Wire.endTransmission(true) == 0;
}

bool i2cReadBytes(uint8_t addr, uint8_t *buf, size_t len) {
  if (buf == nullptr || len == 0) return false;
  if (Wire.requestFrom(addr, len, true) != len) return false;
  for (size_t i = 0; i < len; ++i) {
    int b = Wire.read();
    if (b < 0) return false;
    buf[i] = static_cast<uint8_t>(b);
  }
  return true;
}

bool i2cReadRegs(uint8_t addr, uint8_t reg, uint8_t *buf, size_t len) {
  if (buf == nullptr || len == 0) return false;
  Wire.beginTransmission(addr);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  return i2cReadBytes(addr, buf, len);
}
```

**Khung chép nhanh 2 — Target (Slave) tối giản chạy cả 4 board (kể cả ngoại lệ Classic — chỉ sửa đúng 2 chỗ đánh dấu):**

```cpp
#include <Arduino.h>
#include <Wire.h>
#include <cstdint>

portMUX_TYPE g_i2cMux = portMUX_INITIALIZER_UNLOCKED;
uint8_t g_lastCmd = 0;
uint8_t g_replyVal = 0x14;  // Giá trị phản hồi mặc định

void onSlaveRx(int n) {
  if (n <= 0) return;
  uint8_t rx[16];
  size_t len = 0;
  while (Wire.available() > 0) {
    int b = Wire.read();
    if (b < 0) break;
    if (len < sizeof(rx)) rx[len++] = static_cast<uint8_t>(b);
  }
  if (len == 0) return;

  uint8_t preload = 0;
  portENTER_CRITICAL(&g_i2cMux);
  // 1. Sửa logic xử lý dữ liệu Master gửi tới tại đây (giữ < 1 us):
  g_lastCmd = rx[0];
  if (len >= 2) g_replyVal = rx[1];
  preload = g_replyVal;
  portEXIT_CRITICAL(&g_i2cMux);

#if CONFIG_IDF_TARGET_ESP32
  Wire.slaveWrite(&preload, 1);  // Classic: nạp sẵn TX FIFO ngay
#else
  (void)preload;
#endif
}

void onSlaveReq() {
  portENTER_CRITICAL(&g_i2cMux);
  // 2. Sửa byte trả lời cho Master tại đây (giữ < 1 us):
  uint8_t out = g_replyVal;
  portEXIT_CRITICAL(&g_i2cMux);

#if !CONFIG_IDF_TARGET_ESP32
  Wire.write(&out, 1);           // S3/C3: trả ngay trong lúc clock stretch
#else
  (void)out;
#endif
}
// Trong setup(): Wire.onReceive(onSlaveRx); Wire.onRequest(onSlaveReq);
// Wire.begin(0x3C, SDA_PIN, SCL_PIN, 100000);
// #if CONFIG_IDF_TARGET_ESP32 -> Wire.slaveWrite(&g_replyVal, 1); #endif
```

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Tìm địa chỉ 7-bit các thiết bị đang cắm trên bus hoặc kiểm tra dây kẹt | `scanI2cBus()` | Quét `0x08..0x77`, phân biệt `0` (có mặt), `2` (trống) và `5` (timeout/kẹt dây). | `14.5` · Ví dụ 1 (Complete example) |
| Ghi 1 byte cấu hình vào thanh ghi của cảm biến/IC thật | `i2cWriteReg(addr, reg, val)` | Đã gọi `Wire.begin(SDA, SCL, freq)`. Trả `true` khi nhận `ACK` (`0`). | `14.5` · Phần B & `14.8.3` |
| Đọc thẳng `N` byte từ IC không cần chọn thanh ghi trước | `i2cReadBytes(addr, buf, len)` | Đọc trực tiếp qua `requestFrom()`, kiểm đủ `len` byte và `< 0`. | `14.8.3` · Khung chép nhanh 1 |
| Đọc 1 hoặc nhiều byte từ thanh ghi IC thật (không nhả bus) | `i2cReadRegs(addr, reg, buf, len)` | Dùng Repeated START (`endTransmission(false)` + `requestFrom()`). Trả `true` khi đọc đủ `len` byte. | `14.5` · Phần B & `14.8.3` |
| Điều khiển trực tiếp DAC 12-bit MCP4725 không cần thư viện ngoài | `mcp4725WriteFast(0x60, code12)` | Chạy trên cả 4 board; `code12` kẹp `0..4095`, ghi Fast Mode 2 byte (không mòn EEPROM). | `14.5` · Phần B (`mcp4725WriteFast`) |
| Dựng nhanh khung ESP32 Target gọn nhẹ chạy được cả 4 board | `onSlaveRx()` + `onSlaveReq()` | Khung ~30 dòng bọc sẵn `portMUX` + `#if CONFIG_IDF_TARGET_ESP32` (`slaveWrite`), chỉ sửa 2 chỗ. | `14.8.3` · Khung chép nhanh 2 |
| Biến một ESP32 thành thiết bị Target đầy đủ bản đồ thanh ghi & báo lỗi | `onTargetReceive()` + `onTargetRequest()` | Tương thích cả **Classic** lẫn **S3/C3**, in khung OLED mô phỏng từ `loop()`. | `14.6` · Ví dụ 2A (ESP32 B Target) |
| Viết lớp điều khiển Controller giao tiếp với ESP32 Target và bắt lỗi | `oledWriteBytes()` + `oledReadReg()` | Tách `endTransmission(true)` + `delay(2)` + `requestFrom()` ổn định cho cả Classic Target. | `14.6` · Ví dụ 2B (ESP32 A Controller) |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng quan sát được | Nguyên nhân gốc rễ thường gặp | Cách xử lý |
|---|---|---|
| Scanner báo `NACK` (mã `2`) trên mọi địa chỉ dù đã cắm module | Nối ngược `SDA`/`SCL`, quên nối `GND` chung, module chưa có nguồn, hoặc nhầm địa chỉ 8-bit (`0x78`) thay cho 7-bit (`0x3C`). | Đo nguồn `3,3 V` và `GND` tại chân module, kiểm lại đúng chân `SDA`/`SCL` (C3 nhớ dùng `5/6`), kiểm tra địa chỉ 7-bit. |
| Scanner chạy rất chậm và báo liên tiếp mã `5` (`TIMEOUT`) | Thiếu điện trở pull-up, dây `SDA` hoặc `SCL` bị chập xuống `GND`, hoặc một Target bị treo giữa giao dịch đang ghìm `SCL`/`SDA` ở mức `LOW`. | Gắn trở pull-up `4,7 kΩ` lên `3,3 V`, kiểm tra ngắn mạch, cấp lại nguồn (hoặc phát 9 xung `SCL` giải phóng Target bị kẹt). |
| `Wire.begin(addr, ...)` ở chế độ Target trả về `false` | Đường `SDA` hoặc `SCL` đang ở mức `LOW` lúc khởi tạo (`i2c_slave_check_line_state` từ chối). | Bảo đảm có điện trở pull-up `4,7 kΩ` lên `3,3 V` và không thiết bị nào đang kéo dây xuống `LOW` khi khởi động. |
| ESP32-C3 SuperMini nạp lỗi hoặc không boot sau khi đấu bus I²C | Dùng cặp chân mặc định `GPIO8`/`GPIO9` vốn là strapping pin và nút `BOOT`. | Chuyển sang `Wire.begin(5, 6, 100000)` theo Bảng mục `14.3` và Chương 02. |
| Chạy được ở `100 kHz` nhưng chuyển sang `400 kHz` là lỗi dữ liệu chập chờn | Chỉ dựa vào pull-up nội `~45 kΩ`, dây cắm quá dài, hoặc ghép quá nhiều module khiến tổng trở pull-up `< 1,5 kΩ`. | Dùng pull-up ngoài `4,7 kΩ` (hoặc `2,2 kΩ` cho `400 kHz`), rút ngắn dây; nếu nhiều module có sẵn pull-up, đo tổng trở (nếu `< 1,5 kΩ` dùng **multiplexer `TCA9548A`** hoặc cắt cầu `I2C PU`, không thêm pull-down). |
| ESP32 Classic làm Target trả về `0x00` hoặc dữ liệu cũ của lượt trước | Classic không có hardware clock stretching ở chế độ Target; `onRequest()` chạy quá muộn sau `STOP`. | Nạp sẵn phản hồi bằng `Wire.slaveWrite()` ngay trong `onReceive()` trước khi Controller gọi `requestFrom()` (như Ví dụ 2A). |
| Sau khi gọi `endTransmission(false)`, giao dịch tiếp theo báo lỗi hoặc kẹt | Quên gọi `requestFrom()` ngay sau đó, hoặc truyền sai địa chỉ đích khác với `beginTransmission()`. | Luôn ghép chặt `endTransmission(false)` với `requestFrom(cùng_địa_chỉ, len, true)` trên cùng một mạch lệnh. |
| Dùng `Wire1` trên ESP32-C3 báo lỗi biên dịch không tìm thấy đối tượng | ESP32-C3 chỉ có `SOC_I2C_NUM = 1` (chỉ có `Wire`). | Dùng chung `Wire` cho cả 4 board, hoặc bọc `#if SOC_I2C_NUM > 1` nếu thực sự cần bus thứ hai trên Classic/S3. |
| Gọi `Wire.write()` trên 128 byte bị mất phần đuôi âm thầm | `I2C_BUFFER_LENGTH` mặc định là `128 byte`; byte thừa bị bỏ qua mà `endTransmission()` vẫn trả `0`. | Chia nhỏ gói ghi hoặc gọi `Wire.setBufferSize(n)` trước `Wire.begin()`. |

---

I²C đã cho bạn thấy sức mạnh của một bus hai dây có địa chỉ: gọn gàng, tiết kiệm chân và đủ sức điều phối hàng chục cảm biến, bộ nhớ hay màn hình nhỏ trong cùng một "hội trường". Nhưng cái giá của open-drain và đường `SDA` dùng chung *half-duplex* là tốc độ bị kìm lại bởi điện trở kéo lên và bạn không thể vừa gửi vừa nhận dữ liệu cùng một nhịp đồng hồ. Khi cần đẩy hàng megabit dữ liệu mỗi giây ra một màn hình màu, thẻ nhớ hay bộ chuyển đổi tốc độ cao — nơi mọi tín hiệu được lái chủ động kiểu *push-pull* và đường đi–về tách hẳn thành hai làn riêng `MOSI`/`MISO` — chúng ta bước sang giao thức tốc độ cao kế tiếp của Phần III:

**Chương 15 — SPI: truyền dữ liệu theo nhịp clock.**
