# Chương 15 — SPI: truyền dữ liệu theo nhịp clock

## 15.1. Mở chuyện — Khi hai dây open-drain là chưa đủ

Ở Chương 14, bus I²C đã giải quyết rất đẹp bài toán nối hàng chục thiết bị lên cùng một bo mạch chỉ bằng hai sợi dây `SDA` và `SCL`. Thế nhưng, ngay khi bạn muốn làm mới một màn hình màu TFT `320×240` điểm ảnh (hơn `150 KiB` cho mỗi khung hình), ghi liên tục hàng trăm kilobyte dữ liệu đo đạc vào thẻ nhớ SD, hay đẩy lệnh cập nhật điện áp ở tốc độ hàng chục kilohertz ra một bộ DAC ngoài tốc độ cao, hai giới hạn vật lý của I²C lập tức lộ ra:

1. **Điện trở pull-up kìm tốc độ cạnh lên:** vì I²C dùng ngõ ra open-drain, mỗi lần đường dây trở về mức `HIGH` là một lần tụ ký sinh trên bus phải nạp điện chậm rãi qua điện trở kéo lên. Ở `400 kHz`, một khung hình `150 KiB` sẽ tốn hơn `3 giây` chỉ riêng tiền truyền bit — mắt người nhìn rõ từng vệt quét chậm chạp trên màn hình.
2. **Đường `SDA` dùng chung *half-duplex*:** hai chiều gửi và nhận phải thay phiên nhau chờ lượt, lại cộng thêm bit `ACK/NACK` thứ 9 và byte địa chỉ mở đầu cho mỗi giao dịch.

Nhu cầu một bus nối tiếp **nhanh hơn hàng chục lần, mạch phần cứng đơn giản tối đa và không cần thủ tục địa chỉ rườm rà** đã xuất hiện từ rất sớm — gần như song song với thời điểm Philips ra mắt I²C. Đầu thập niên 1980, các kỹ sư của **Motorola** (khi thiết kế dòng vi điều khiển **MC6805** năm 1983 và sau đó phổ biến rộng rãi trên chiếc **MC68HC11** huyền thoại năm 1984) đã chọn một hướng đi hoàn toàn khác: bỏ cơ chế open-drain, bỏ luôn bộ giải mã địa chỉ phức tạp trên bus, và đưa trực tiếp **hai thanh ghi dịch (*shift register*)** bên trong hai con chip nối đầu–đuôi với nhau qua một đường đồng hồ chung. [1, 2]

Chuẩn giao tiếp ấy mang tên **SPI** (*Serial Peripheral Interface*). Khác với I²C do Philips ban hành thành đặc tả chính thức có số hiệu chuẩn, SPI ban đầu chỉ là một thiết kế ngoại vi nội bộ của Motorola — nhưng vì nó quá gọn, quá nhanh và gần như không tốn diện tích silicon, hàng loạt hãng bán dẫn đã tự sao chép lại để tương thích với 68HC11, biến SPI thành tiêu chuẩn thực tế phổ biến bậc nhất trong thế giới nhúng ngày nay. [1, 2]

![Vi điều khiển Motorola MC68HC11A0FN gắn trong đế PLCC trên một bo mạch thực tế](images/15-01-motorola-68hc11.jpg)

*Hình 15.1 — Vi điều khiển **Motorola `MC68HC11A0FN`** (1984) nằm ở giữa bo mạch trong đế PLCC, bao quanh bởi các IC logic họ 74HC và bộ chuyển mức `MAX232`. Chính sự phổ biến của dòng 68HC11 trong công nghiệp, ô tô và robot thập niên 1980–1990 đã đưa giao tiếp nối tiếp đồng bộ SPI trở thành chuẩn chung của ngành điện tử. Ảnh trên Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).* [12]

Nếu I²C giống một *"hội trường thiết bị"* có đèn tín hiệu, số ghế và giảm xóc điện học open-drain, thì hãy hình dung SPI như **một đoàn tàu cao tốc chạy trên cặp đường ray nối vòng**: nhanh gấp hàng chục lần, không dừng lại chờ phanh `ACK`, nhưng **biên độ an toàn cũng tỷ lệ nghịch với tốc độ** — chỉ cần một điểm chuyển ray chọn thiết bị (`CS`) lệch nhịp, toàn bộ đoàn tàu dữ liệu có thể đâm thẳng vào sai địa chỉ hoặc gây ngắn mạch điện ngay lập tức. Về mặt phần cứng bên trong, đoàn tàu hai làn ấy thực chất là **một cặp thanh ghi dịch 8-bit nối vòng đồng bộ**:

- **Controller** (tài liệu cũ gọi là *Master*) là động cơ duy nhất giữ nhịp quay cho cả hai băng chuyền qua dây đồng hồ **`SCK`**.
- **Một làn chỉ đi từ Controller sang Target** (đường **`MOSI`**), và **một làn riêng chỉ đi từ Target về Controller** (đường **`MISO`**).
- **Mỗi khi Controller phát ra một xung `SCK`**, đúng **1 bit** được đẩy ra khỏi đầu thanh ghi Controller sang Target trên `MOSI`, đồng thời đúng **1 bit** từ đầu thanh ghi Target được kéo về đuôi thanh ghi Controller trên `MISO`. Sau đúng **8 xung clock**, hai con chip đã **tráo đổi trọn vẹn hai byte cho nhau** trong cùng một khoảng thời gian!

![Mô hình cặp thanh ghi dịch 8-bit nối vòng của SPI minh họa truyền full-duplex đồng bộ](images/15-02-shift-register-ring.svg)

*Hình 15.2 — Bản chất phần cứng tối giản của SPI: thanh ghi dịch 8-bit của Controller và Target nối thành một vòng khép kín qua `MOSI` và `MISO`. Mọi giao dịch SPI đều là một phép tráo đổi song công (full-duplex) đồng thời theo từng xung `SCK`.*

Đặt SPI cạnh hai giao thức còn lại của bộ ba Phần III để khép trọn bức tranh đối chiếu từ Chương 13 và Chương 14:

| Giao thức | Số dây tín hiệu | Dây clock chung | Chiều truyền dữ liệu | Chọn thiết bị & Tầng điện | Chương học |
|---|---|---|---|---|---|
| **UART** | 2 (`TX`, `RX`) | Không | Full-duplex (`TX`/`RX` riêng) | 1 – 1 (không địa chỉ), push-pull | Chương 13 |
| **I²C** | 2 (`SDA`, `SCL`) | Có (`SCL`) | Half-duplex (dùng chung `SDA`) | Địa chỉ 7-bit trên bus, open-drain + pull-up | Chương 14 |
| **SPI** | **3 + N (`SCK`, `MOSI`, `MISO`, mỗi IC 1 `CS`)** | **Có (`SCK`)** | **Full-duplex thông thường** *(có biến thể half-duplex)* | **Chân `CS` riêng từng IC, push-pull + `Hi-Z`** | **Chương 15** |

---

## 15.2. Cơ chế bus SPI: 4 dây, Push-Pull + Hi-Z, Full-duplex và 4 chế độ clock

### Bốn đường tín hiệu và tên gọi thực tế trên datasheet

Một bus SPI tiêu chuẩn gồm bốn đường tín hiệu chính (cộng thêm dây **`GND`** chung giữa các mạch):

1. **`SCK`** (hoặc `SCLK`, `CLK` — *Serial Clock*): đường xung nhịp do **duy nhất Controller** phát ra. Khi không truyền, `SCK` đứng yên ở mức nghỉ.
2. **`MOSI`** (*Master Out, Slave In* — tài liệu mới gọi là **`COPI`** *Controller Out, Peripheral In*, trên nhiều cảm biến ghi là **`SDI`** hoặc **`DI`**): đường dữ liệu một chiều từ Controller sang Target.
3. **`MISO`** (*Master In, Slave Out* — tài liệu mới gọi là **`CIPO`**, trên nhiều IC ghi là **`SDO`** hoặc **`DO`**): đường dữ liệu một chiều từ Target về Controller.
4. **`CS`** (hoặc `SS`, `/CS`, `nCS`, `CSB` — *Chip Select* / *Slave Select*): đường chọn thiết bị, mặc định tích cực mức thấp (**active LOW**). Kéo `CS` xuống `LOW` nghĩa là đánh thức đúng Target đó tham gia giao dịch; thả `CS` lên `HIGH` nghĩa là kết thúc giao dịch và cho Target nghỉ.

> **Mẹo đọc nhãn chân trên module để không nối nhầm:** Với hai ký hiệu `MOSI`/`MISO` (hay `COPI`/`CIPO`), hướng tín hiệu đã cố định theo vai trò của cả hệ thống nên bạn **nối thẳng trùng tên** (`MOSI ↔ MOSI`, `MISO ↔ MISO`). Ngược lại, khi một IC cảm biến hay DAC ghi **`SDI`** (*Serial Data In*) và **`SDO`** (*Serial Data Out*) theo góc nhìn của riêng con IC đó, hãy nối **`MOSI` của ESP32 vào `SDI` của IC**, và **`SDO` của IC về `MISO` của ESP32**.

### Đối chiếu thẳng với Chương 06 & Chương 14: Push-Pull + Hi-Z vs Open-Drain

Ở Chương 14, I²C buộc phải dùng open-drain và điện trở pull-up vì nhiều thiết bị cùng phát biểu trên một dây `SDA` chung. SPI rẽ sang hướng hoàn toàn ngược lại:

- Các đường **`SCK`**, **`MOSI`** và **`CS`** chỉ có **một người nói duy nhất** là Controller → chúng được lái **push-pull** hoàn toàn (cả mức `LOW` lẫn mức `HIGH` đều có transistor đẩy/kéo trực tiếp). Nhờ không còn nút cổ chai nạp tụ qua điện trở pull-up, cạnh xung vuông sắc như dao cạo và tần số clock dễ dàng vượt từ vài megahertz lên hàng chục megahertz — gấp 25 đến 100 lần I²C `400 kHz`!
- Riêng đường **`MISO`** là đường **nhiều Target cùng nối chung** về một chân đọc của Controller. Để các Target không chập push-pull với nhau (bài học nền tảng từ mục `06.2` và `06.6` của Chương 06), mọi IC SPI đều tuân thủ một quy tắc phần cứng nghiêm ngặt: **chỉ khi chân `CS` của mình đang ở mức `LOW`, Target mới bật tầng push-pull để lái `MISO`; hễ `CS` lên `HIGH`, Target lập tức chuyển chân `MISO` sang trạng thái trở kháng cao (`Hi-Z`)**, coi như tự rút dây ra khỏi bus.

![Đối chiếu tầng điện học giữa I2C open-drain pull-up với SPI push-pull và Hi-Z trên đường MISO](images/15-03-pushpull-hiz-vs-i2c.svg)

*Hình 15.3 — Đối chiếu trực diện tầng vật lý của I²C (Chương 14) và SPI (Chương 15): đẩy chủ động push-pull giúp SPI đạt tốc độ hàng chục MHz mà không cần điện trở pull-up ngoài, đổi lại kỷ luật `CS`/`Hi-Z` trên `MISO` phải tuyệt đối nghiêm ngặt.*

### Chia sẻ bus bằng chân `CS` và hai hệ quả lớn của mô hình thanh ghi dịch

Để nối nhiều thiết bị lên cùng một bus SPI, tất cả các Target dùng chung ba đường `SCK`, `MOSI`, `MISO`, nhưng **mỗi Target nhận riêng một chân `CS`** từ các chân GPIO bất kỳ của ESP32 (`CS1`, `CS2`, `CS3`…).

![Topology một Controller nối nhiều Target dùng chung SCK/MOSI/MISO và mỗi thiết bị một chân CS riêng](images/15-04-multi-target-cs-topology.svg)

*Hình 15.4 — Mô hình chia sẻ bus SPI: tại một thời điểm, Controller chỉ được phép kéo duy nhất một chân `CS` xuống `LOW`. Các thiết bị còn lại thấy `CS = HIGH` sẽ bỏ qua mọi xung trên `SCK`/`MOSI` và giữ `MISO` ở `Hi-Z`.*

Từ cấu trúc này nảy sinh **ba hệ quả kỹ thuật rất khác I²C** mà bạn cần ghi nhớ ngay trước khi viết dòng code đầu tiên:

1. **Không bao giờ bị trùng địa chỉ, nhưng tốn thêm chân GPIO:** Bạn có thể gắn bốn cảm biến giống hệt nhau lên cùng một bus SPI mà không cần mua multiplexer như I²C — chỉ cần bốn chân `CS` riêng. Đổi lại, gắn 10 thiết bị SPI nghĩa là tốn `3 + 10 = 13` chân GPIO (trừ khi thiết bị hỗ trợ nối tiếp dạng *daisy-chain* nối `MISO` của chip trước sang `MOSI` của chip sau, phổ biến ở thanh ghi dịch LED `74HC595` hoặc một số ADC công nghiệp).
2. **Muốn đọc dữ liệu, bắt buộc phải gửi *dummy byte*:** Vì chỉ Controller mới tạo ra `SCK`, và phần cứng SPI chỉ phát xung `SCK` khi bạn thực hiện một lượt truyền, nên trong SPI **không tồn tại thao tác "đọc riêng mà không gửi"**. Để nhận về 1 byte từ Target, Controller phải gửi đi 1 byte rỗng (**dummy byte**, thường là `0x00` hoặc `0xFF`) trên `MOSI` chỉ để đẻ ra 8 xung nhịp `SCK` kéo byte trả lời từ `MISO` về.
3. **Không có bit `ACK/NACK` tích hợp:** Khác với I²C (báo ngay mã lỗi `NACK` nếu tháo mất cảm biến), SPI **không hề biết ở đầu dây bên kia có con chip nào đang cắm hay không**. Nếu bạn rút dây `MISO`, nối sai chân hoặc quên cấp nguồn cho Target, Controller vẫn vô tư phát đủ 8 xung clock và trả về `0x00` hoặc `0xFF` như thể giao tiếp hoàn toàn thành công! Cách duy nhất để phần mềm xác nhận thiết bị đang sống là đọc một thanh ghi định danh cố định (thường gọi là `WHO_AM_I` ở cảm biến hoặc lệnh `0x9F READ_ID` ở chip Flash).

### Bốn chế độ SPI (`CPOL` × `CPHA`) và thứ tự bit (`Bit Order`)

Vì SPI không có đặc tả cứng duy nhất từ đầu, các nhà sản xuất IC đã có tới bốn quy ước khác nhau về thời điểm cạnh đồng hồ lấy mẫu bit. Chuẩn SPI gom chúng thành **hai bit cấu hình**:

- **`CPOL`** (*Clock Polarity* — cực tính lúc nghỉ):
  - `CPOL = 0`: khi không truyền, dây `SCK` đứng yên ở mức **`LOW`**.
  - `CPOL = 1`: khi không truyền, dây `SCK` đứng yên ở mức **`HIGH`**.
- **`CPHA`** (*Clock Phase* — pha lấy mẫu):
  - `CPHA = 0`: bên nhận **lấy mẫu** dữ liệu ở **cạnh đầu tiên** của mỗi xung clock (sau khi `CS` hạ `LOW`), còn bên gửi đổi sang bit tiếp theo ở cạnh thứ hai.
  - `CPHA = 1`: bên gửi **đặt bit mới** ở **cạnh đầu tiên**, còn bên nhận **lấy mẫu** ở **cạnh thứ hai**.

Tổ hợp `(CPOL, CPHA)` tạo ra đúng **4 chế độ SPI** mà bạn sẽ gặp trong mọi datasheet IC và trong hằng số của Arduino-ESP32:

| Chế độ Arduino | `CPOL` | `CPHA` | Mức nghỉ `SCK` | Cạnh lấy mẫu (Sample) | Cạnh đổi bit (Shift) | Mức độ phổ biến |
|---|:---:|:---:|---|---|---|---|
| **`SPI_MODE0`** | `0` | `0` | `LOW` | **Cạnh lên (`↑`)** | Cạnh xuống (`↓`) | **Phổ biến nhất** (thẻ SD, Flash, phần lớn cảm biến & DAC) |
| **`SPI_MODE1`** | `0` | `1` | `LOW` | Cạnh xuống (`↓`) | Cạnh lên (`↑`) | Một số ADC/IC đo lường (vd. ADS1256, MAX31865) |
| **`SPI_MODE2`** | `1` | `0` | `HIGH` | Cạnh xuống (`↓`) | Cạnh lên (`↑`) | Ít gặp |
| **`SPI_MODE3`** | `1` | `1` | `HIGH` | **Cạnh lên (`↑`)** | Cạnh xuống (`↓`) | **Phổ biến thứ hai** (nhiều IMU, Flash, màn hình) |

![Lưới bốn chế độ SPI_MODE0 đến SPI_MODE3 minh họa mức nghỉ SCK, cạnh lấy mẫu và cạnh đổi bit](images/15-05-spi-4-modes-waveform.svg)

*Hình 15.5 — So sánh bốn chế độ `SPI_MODE0`..`SPI_MODE3` trên cùng bốn bit đầu `1 0 1 0` của byte `0xA5`. Chú ý `SPI_MODE0` và `SPI_MODE3` đều lấy mẫu ở **cạnh lên (`↑`)** — đó là lý do rất nhiều chip (như Flash `W25Qxx` hay DAC `MCP4921`) hỗ trợ đồng thời cả Mode 0 lẫn Mode 3.*

Bên cạnh SPI Mode, cả hai đầu còn phải khớp **thứ tự bit (*Bit Order*)**: **`SPI_MSBFIRST`** (bit trọng số cao nhất `b7` đi trước — mặc định của hơn 95% IC SPI) hoặc **`SPI_LSBFIRST`** (bit thấp nhất `b0` đi trước).

> **Lưu ý về biến thể *half-duplex* của SPI:** Dù bài học cốt lõi của chương là SPI 4 dây **full-duplex** (`MOSI` và `MISO` tách riêng), không nên đánh đồng rằng *mọi* dạng SPI đều full-duplex. Một số IC tiết kiệm chân (như một vài màn hình LCD nhỏ hoặc cảm biến 3 dây) dùng biến thể **SPI 3 dây *half-duplex*** — gộp `MOSI` và `MISO` thành một dây dữ liệu hai chiều duy nhất (`SDIO`), chuyển chiều theo lượt. Ngoài ra, các biến thể tốc độ siêu cao **Dual / Quad / Octal SPI** mà ta sẽ nối lại ở mục `15.7` cũng là *half-duplex* để dồn toàn bộ các dây dữ liệu đẩy song song cùng một hướng.

### Thực tế chia sẻ bus SPI: cái giá của tốc độ và nguyên tắc phân tầng bus

Trên sơ đồ lý thuyết như Hình `15.4`, việc ghép $N$ thiết bị SPI lên chung một bus trông rất gọn. Thế nhưng ngoài đời thực, **chia sẻ bus SPI là một trong những nguồn gây lỗi tốn kém nhất trong thiết kế nhúng** — đôi khi phải trả giá trực tiếp bằng linh kiện hỏng, mạch cháy hoặc phải làm lại cả lô bo mạch in (*PCB respin*):

- **Rủi ro vật lý khi `CS` lệch nhịp hoặc `MISO` không thả `Hi-Z`:** Vì SPI không có giảm xóc open-drain hay cơ chế địa chỉ như I²C, chỉ cần một lỗi firmware (quên kéo `CS` lên `HIGH`, gọi nhầm chân `CS`), một xung nhiễu trên đường dây, hoặc lỗi từ chính module làm hai chân `CS` cùng `LOW`, hai ngõ ra push-pull trên `MISO` sẽ lập tức **đối đầu ngắn mạch** (`3,3 V` ↔ `0 V`). Nghiêm trọng hơn, nếu trên bus có **IC công suất hoặc cơ cấu chấp hành điều khiển qua SPI** (như driver động cơ bước họ `TMC`, gate driver `DRV`, DAC điều khiển nguồn/laser, bộ khuếch đại RF) hay chip **SPI Flash/EEPROM** không khóa chân chống ghi `/WP`, một cú sụt `CS` sai thời điểm ngay lúc ESP32 đang đẩy dữ liệu cho màn hình hoặc cảm biến khác sẽ khiến thiết bị kia hiểu luồng byte lạ thành **lệnh đặt dòng tối đa, bật công suất hoặc xóa vùng nhớ**!
- **Ba *edge case* phần cứng nổi tiếng ngoài đời thực (có cái nằm trong đặc tả, có cái nhà làm module không hề công bố):** [10]
  1. **Mạch đọc thẻ microSD giá rẻ `Catalex / HW-125` (`74LVC125A`):** Nhiều lô bo chuyển mức 5 V → 3,3 V kiểu này hàn chết chân cho phép ngõ ra `/OE` (chân 13) của kênh `MISO` xuống `GND` thay vì nối vào `CS`. Kết quả là ngay cả khi thẻ SD đã thả chân dữ liệu lúc `CS = HIGH`, chip `74LVC125A` trên bo vẫn **khóa chặt `MISO` ở chế độ push-pull vĩnh viễn**, phá nát toàn bộ các thiết bị SPI khác dùng chung bus. [11]
  2. **Màn hình TFT `ILI9488` (và chip Ethernet `Wiznet W5100` đời cũ):** Rất nhiều bo màn hình `ILI9488` phổ biến trong cộng đồng ESP32 không đưa chân `SDO/MISO` về `Hi-Z` khi `CS = HIGH`. Cắm riêng màn hình thì chạy mượt, nhưng vừa ghép chung thẻ SD hay cảm ứng lên cùng bus là đọc lỗi hàng loạt — buộc phải rút bỏ dây `MISO` của màn hình (nếu chỉ ghi), chèn buffer 3 trạng thái riêng (`74AHC1G125`), hoặc tách bus. [10, 11]
  3. **Thẻ nhớ SD ở chế độ SPI đòi thêm xung clock mới chịu nhả `MISO`:** Theo đặc tả SD, sau khi Controller kéo `CS` lên `HIGH`, nhiều thẻ SD vẫn **chưa thả ngay `MISO` về `Hi-Z`** cho tới khi nhận thêm `1` đến `8` xung `SCK` rỗng (gửi thêm một byte `0xFF`). [9, 11]

Chính từ những bài học tốn kém ấy, các kỹ sư phần cứng có kinh nghiệm (trong đó có Paul Stoffregen — tác giả đề xuất chuẩn `SPI.beginTransaction()` cho hệ sinh thái Arduino) hình thành một nguyên tắc **phân tầng bus thực dụng** cho hệ thống nhiều thiết bị: [10]

- **Đừng coi thường I²C `100 kHz`:** Ở `100 kHz`, I²C vẫn đạt thông lượng thực gần `~10 KB/s` — đọc một cảm biến 2 byte mất chưa tới `0,4 ms` (hơn `2 000` lượt/giây). Toàn bộ cảm biến môi trường, RTC, bộ mở rộng I/O, DAC chậm hay màn hình OLED nhỏ nên **gom về bus I²C** để tiết kiệm chân và hưởng sự an toàn của tầng open-drain.
- **Tách bus SPI riêng (*dedicated bus*) cho thiết bị tốc độ cao hoặc "khó tính":** Khi cần tốc độ lớn hoặc gặp module có lịch sử lỗi `MISO` (màn hình TFT màu, thẻ nhớ SD, IC công suất/RF), trên các chip có 2 bộ GP-SPI như ESP32 Classic hay ESP32-S3, nhiều thiết kế thực tế chọn **dành hẳn mỗi thiết bị một ngoại vi SPI phần cứng riêng** (`VSPI`/`FSPI` cho màn hình, `HSPI` cho thẻ SD) thay vì cố nhồi tất cả vào một bus SPI dùng chung với đủ loại `SPISettings` khác nhau.
- **Chỉ chia sẻ một bus SPI** khi bạn đã kiểm chứng từng thiết bị đều thả `MISO = Hi-Z` sạch sẽ, không có thiết bị công suất nhạy cảm đứng chung với tải lạ, và áp dụng đầy đủ điện trở kéo `CS` ở mục `15.3` cùng `beginTransaction()` ở mục `15.4`.

---

## 15.3. Phần cứng SPI trên bốn board ESP32 mục tiêu

### Ranh giới `SPI0`/`SPI1` và cái bẫy tên gọi `FSPI` / `HSPI` / `VSPI`

Nếu bạn nhớ lại Chương 04 (*Flash, RAM và PSRAM*), mọi board ESP32 đều đang dùng phần cứng SPI tốc độ cao ngay bên trong module để đọc mã chương trình từ chip **SPI NOR Flash** (và **PSRAM** trên ESP32-S3). Espressif dành riêng hai bộ điều khiển **`SPI0` và `SPI1`** cho hệ thống bộ nhớ đó — **tuyệt đối không can thiệp vào `SPI0`/`SPI1` hay các chân Flash/PSRAM** khi viết ứng dụng ngoại vi thông thường.

Các bộ SPI còn lại dành cho người dùng gọi là **GP-SPI** (*General-Purpose SPI*): `SPI2` và (trên chip nhiều ngoại vi hơn) `SPI3`. Điều khiến rất nhiều lập trình viên chuyển code giữa các dòng ESP32 vấp ngã nằm ngay ở **tên hằng số bus** trong tệp `esp32-hal-spi.h` của `arduino-esp32 3.3.12`: [3, 4]

| Board mục tiêu (Chương 02) | Số bus GP-SPI | Đối tượng mặc định `SPI` gắn với | Bus phụ thứ hai (nếu cần) | Chân mặc định (`SCK` / `MISO` / `MOSI` / `SS`) | Ràng buộc phần cứng cần lưu ý |
|---|:---:|---|---|---|---|
| **ESP32 Classic** (`30P`) | **2** (`SPI2`, `SPI3`) | **`VSPI`** (`SPI3`) | `HSPI` (`SPI2`) | **`18` / `19` / `23` / `5`** | `GPIO5` là strapping pin (cần `HIGH` lúc boot — khớp trạng thái nghỉ của `CS`); bus phụ `HSPI` mặc định dùng `GPIO12` (strapping nguồn Flash, nên đổi chân nếu dùng `HSPI`). |
| **ESP32-S3 DevKit N16R8** | **2** (`SPI2`, `SPI3`) | **`FSPI`** (`SPI2`) | `HSPI` (`SPI3`) *(không có chân mặc định!)* | **`12` / `13` / `11` / `10`** | Né `GPIO35–37` (Octal PSRAM), `GPIO19/20` (USB) và strapping (`0, 3, 45, 46`). Không tồn tại hằng `VSPI`. |
| **ESP32-S3 SuperMini N4R2** | **2** (`SPI2`, `SPI3`) | **`FSPI`** (`SPI2`) | `HSPI` (`SPI3`) *(không có chân mặc định!)* | **`12` / `13` / `11` / `10`** | Cả bốn chân `GPIO10–13` nằm gọn trên hàng header trái, đồng nhất hoàn toàn với S3 DevKit. |
| **ESP32-C3 SuperMini** | **1** (`SPI2`) | **`FSPI`** (`SPI2`) | **Không có!** | **`4` / `5` / `6` / `7`** | `GPIO5/6` trùng cặp I²C thay thế của Chương 14 — nếu dùng đồng thời I²C và SPI trên C3, chuyển I²C sang `GPIO1/GPIO3` (như đã lưu ý ở mục `02.7`, Chương 02). |

![Bản đồ số bộ SPI, tên bus và chân mặc định trên bốn board mục tiêu trong Arduino-ESP32 3.3.12](images/15-06-esp32-spi-buses-and-pins.svg)

*Hình 15.6 — Bản đồ SPI trên bốn board mục tiêu đối chiếu Chương 02 và mã nguồn `arduino-esp32 3.3.12`. Dùng trực tiếp đối tượng toàn cục **`SPI`** giúp cùng một đoạn code chạy thẳng trên cả Classic, S3 lẫn C3 mà không vấp phải sự biến mất của `VSPI` hay lỗi thiếu bus phụ trên C3.*

> **Ba "quả mìn" phần cứng đặc thù của riêng ESP32 Classic (`D0WD-V3`) khi dùng SPI:**
> 1. **`HSPI MISO = GPIO12` — Cắm module vào là chết boot:** Bộ chân mặc định của bus phụ `HSPI` (`SPI2`) trên Classic là `14/12/13/15`, trong đó **`GPIO12` (`MTDI`) là strapping pin chọn điện áp nguồn Flash (`VDD_SDIO`)** (`LOW = 3,3 V`, `HIGH = 1,8 V`, Chương 01–02). Nếu một module SPI (như thẻ SD hay cảm biến có pull-up trên `DO`) kéo `GPIO12` lên `HIGH` ngay lúc cấp điện, ESP32 Classic sẽ tự hạ nguồn chip Flash xuống `1,8 V` khiến board **treo cứng hoặc boot-loop vô tận** trước khi chạy một dòng code nào! Khi dùng `HSPI` trên Classic, hãy đổi sang nhóm chân sạch thay vì giữ `GPIO12`.
> 2. **`VSPI CS = GPIO5` và `HSPI SCK/CS = GPIO14, GPIO15` là strapping pin / có xung lúc boot:** Ngay chân `SS` mặc định của Classic (`GPIO5`) là strapping pin SDIO timing (và cùng `GPIO14`/`GPIO15` có thể thay đổi trạng thái trong giai đoạn ROM bootloader). Với thí nghiệm đơn giản trên bàn thì dùng `GPIO5` vẫn tiện, nhưng khi điều khiển **IC công suất, Flash ngoài hoặc module nhạy cảm** trên Classic, hãy giữ `18/19/23` cho `SCK/MISO/MOSI` và chọn một chân GPIO sạch hoàn toàn (như `GPIO16`, `GPIO17`, `GPIO25`, `GPIO27`, `GPIO32`, `GPIO33`) làm chân `CS`.
> 3. **Bẫy tên hằng `FSPI` và `SPIClass` mặc định:** Trên **Classic**, hằng `FSPI` mang giá trị `1` — trỏ thẳng vào **`SPI1` của Flash**, còn `VSPI` mới là bus mặc định của `SPI`; ai bê thói quen từ S3 sang viết `SPIClass(FSPI)` trên Classic sẽ đụng thẳng bus Flash đang chạy code và gây crash ngay lập tức! Ngược lại, **trên S3 và C3**, `FSPI = 0` (`SPI2`), `VSPI` không tồn tại, còn `HSPI = 1` (`SPI3` — **không có trên C3**, nên khai báo `SPIClass mySpi;` dùng tham số mặc định `HSPI` sẽ luôn thất bại trên C3 vì vượt `SPI_COUNT == 1`). [3, 4, 5]

### GPIO Matrix, tốc độ thực tế và sàn tần số `78,1 kHz` trên S3/C3

Trên chip ESP32, mỗi bộ GP-SPI có một nhóm chân nối thẳng phần cứng (**IO_MUX**) để đạt tốc độ cực đại (`40–80 MHz`), và cũng có thể định tuyến linh hoạt ra gần như bất kỳ GPIO nào qua **GPIO Matrix** (mục `00.3`, Chương 00). Tuy nhiên, khi kiểm tra mã nguồn `esp32-hal-spi.c` của `arduino-esp32 3.3.12`, có **ba sự thật kỹ thuật** ảnh hưởng trực tiếp tới kết quả thực tế: [5]

1. **Thư viện `<SPI.h>` luôn định tuyến qua GPIO Matrix** (`pinMatrixOutAttach()` / `pinMatrixInAttach()`), kể cả khi bạn giữ nguyên bộ chân mặc định. Độ trễ đi vòng qua ma trận khiến đường đọc `MISO` ở chế độ full-duplex thường ổn định tối đa quanh **`~26,6 MHz`** trên mạch in ngắn (còn chế độ chỉ ghi ra màn hình TFT có thể lên `40 MHz`). Trên **breadboard và dây cắm Dupont dài `10–20 cm`**, điện cảm và nhiễu xuyên âm giữa các sợi dây sẽ làm méo sóng ở tần số quá cao — **vùng an toàn thực dụng khi thí nghiệm bằng dây cắm là `1 MHz` đến `10 MHz`**.
2. **Tần số clock thực tế luôn làm tròn xuống `<=` giá trị bạn yêu cầu:** Bộ chia clock của `SPI` lấy nguồn từ `APB_CLK = 80 MHz` (trên cả Classic, S3 và C3) và tìm bội chia nguyên gần nhất không vượt quá tốc độ bạn đặt. Chẳng hạn, yêu cầu `30 MHz` sẽ chạy thực ở `26,67 MHz` (`80 / 3`); yêu cầu `15 MHz` chạy ở `13,33 MHz` (`80 / 6`).
3. **Sàn tần số tối thiểu khác nhau giữa Classic và S3/C3:** Trên ESP32 Classic, bộ chia sơ cấp (`clkdiv_pre`) rộng `13 bit` (tối đa `8192 × 64`), nên SPI có thể chạy chậm tới `~153 Hz`. Nhưng trên **ESP32-S3 và ESP32-C3**, thanh ghi `clkdiv_pre` chỉ còn **`4 bit`** (tối đa `16 × 64 = 1024`), dẫn tới **tần số SPI thấp nhất có thể tạo ra là `80 MHz / 1024 = 78 125 Hz (~78,1 kHz)`**. Nếu bạn yêu cầu `10 000 Hz` để thử chậm trên S3/C3, phần cứng sẽ âm thầm kẹp ở **`~78,1 kHz`**! [5, 6]

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — Khóa chân `CS` lúc khởi động, điện áp `3,3 V` và chống chập push-pull**
> - **Điện trở kéo `10 kΩ` trên mọi chân `CS` trong khoảng thời gian ESP32 đang boot:** Đừng quên bài học ở Chương 01 — từ lúc cấp điện hoặc nhấn Reset cho tới khi dòng đầu tiên trong `setup()` kịp chạy, ESP32 mất hàng chục đến hàng trăm mili-giây chạy ROM bootloader và khởi tạo hệ thống. Trong khoảng thời gian "mù" đó, các chân GPIO đang thả nổi (`Hi-Z`) hoặc nhấp nháy strapping. Nếu thiết bị SPI không có điện trở kéo ngoài, chân `CS` rất dễ trôi về mức kích hoạt gây đối đầu `MISO` hoặc ra lệnh nhầm **trước cả khi code của bạn bắt đầu chạy**!
>   - **Cách làm đúng:** Đảm bảo mỗi chân `CS` tích cực mức thấp có **điện trở pull-up `10 kΩ` lên `3,3 V`** (và **pull-down `10 kΩ` xuống `GND`** nếu gặp IC hiếm dùng `CS` tích cực mức cao). Nhiều module breakout thương mại đã hàn sẵn điện trở này, nhưng tuyệt đối **không mặc nhiên tin** — hãy kiểm tra sơ đồ hoặc đo thực tế, đặc biệt khi nối IC rời, mạch tự thiết kế hay thiết bị công suất. [10]
>   - **Mẹo nhỏ ở phần mềm:** Trong `setup()`, gọi `digitalWrite(csPin, HIGH)` **trước** `pinMode(csPin, OUTPUT)` cho mọi chân `CS` (để chốt sẵn mức `HIGH` trước khi bật ngõ ra push-pull, tránh một gai xung `LOW` cực ngắn lúc chuyển hướng chân).
> - **Mức logic `3,3 V` tuyệt đối:** Mọi chân GPIO của ESP32 chỉ chịu tối đa `3,3 V` (Chương 01). Nhiều module thẻ SD hoặc màn hình LCD giá rẻ có bộ hạ áp `5 V → 3,3 V` cho nguồn nhưng nối thẳng chân `SCK`/`MOSI`/`CS` vào chip `5 V` — tuyệt đối không đấu chân tín hiệu `5 V` trực tiếp vào ESP32 khi chưa có mạch chuyển mức logic (*level shifter*).
> - **Không để hai ngõ ra push-pull đấu đầu nhau:** Tuyệt đối không kéo hai chân `CS` cùng lúc xuống `LOW` trên cùng một bus. Khi nối hai board ESP32 ở Ví dụ 2, phải **nạp đúng chương trình Controller cho A và Target cho B trước khi cắm dây**, để chắc chắn không có hai chân `OUTPUT` đấu thẳng vào nhau.
> - **Không dùng chân chỉ-vào (`GPIO34–39` trên Classic)** cho `SCK`, `MOSI` hoặc `CS` (chúng không có tầng xuất; chỉ có thể dùng cho `MISO` nếu bất đắc dĩ).

---

## 15.4. Từ tín hiệu bus đến thư viện `<SPI.h>`

Cũng như `<Wire.h>` ở Chương 14, giao tiếp SPI nằm trong thư viện đi kèm framework **`#include <SPI.h>`** (không có sẵn trong `<Arduino.h>`). Tin vui là thiết kế API của `<SPI.h>` **trung thực với phần cứng hơn `Wire` rất nhiều**: hàm nào gọi truyền là đẩy xung ngay ra dây, và khi hàm trả về thì bit cuối cùng đã rời khỏi chân vật lý.

### Bộ API lõi theo chiến lược ưu thế

Thay vì học thuộc hơn 20 hàm (gồm nhiều hàm kế thừa cũ từ thời Arduino AVR 8-bit), bạn chỉ cần làm chủ **9 thành phần lõi** sau là đủ điều khiển hầu hết mọi IC SPI ngoài đời:

1. **`SPI.begin(sck, miso, mosi, ss)`** → trả về `bool` (`true` nếu khởi tạo bus và gắn chân thành công).
   - Có thể truyền `-1` cho `miso` (nếu thiết bị chỉ ghi như màn hình TFT hoặc DAC), cho `mosi` (nếu chỉ đọc), hoặc cho `ss` (vì ta tự điều khiển `CS` bằng `digitalWrite()`).
   - **Ràng buộc dễ gây lỗi âm thầm #1:** `SPI.begin()` **KHÔNG** gọi `pinMode(ss, OUTPUT)` và **KHÔNG** tự kéo chân `CS` khi truyền! Bạn bắt buộc phải tự gọi `pinMode(csPin, OUTPUT); digitalWrite(csPin, HIGH);` cho từng thiết bị.
   - **Ràng buộc dễ gây lỗi âm thầm #2:** Nếu gọi `SPI.begin(...)` lần thứ hai khi bus đã mở (`if (_spi) return true;`), hàm sẽ **lờ đi bộ chân mới** mà vẫn trả `true`. Muốn đổi chân giữa chừng, bắt buộc gọi **`SPI.end()`** trước. [3]
2. **`SPISettings(clockHz, bitOrder, dataMode)`**: gói gọn 3 thông số riêng của một thiết bị vào một cấu trúc bất biến (ví dụ `SPISettings(4000000, SPI_MSBFIRST, SPI_MODE0)`).
3. **`SPI.beginTransaction(settings)`** và **`SPI.endTransaction()`**:
   - `beginTransaction()` thực hiện đồng thời hai việc: **khóa mutex bảo vệ bus** (để tác vụ khác không chen ngang giữa giao dịch) và **nạp lại bộ chia clock, `CPOL`/`CPHA`, `bitOrder`** vào thanh ghi SPI.
   - `endTransaction()` **nhả mutex**. Quên gọi `endTransaction()` rồi gọi `beginTransaction()` lần nữa sẽ làm chương trình **treo cứng (*deadlock*) vĩnh viễn** vì khóa chờ `portMAX_DELAY`! [3, 5]
4. **Trình tự vàng 5 bước cho mọi giao dịch SPI:**

```cpp
SPI.beginTransaction(devSettings);   // 1. Khóa bus & đổi CPOL/clock an toàn lúc CS còn HIGH
digitalWrite(csPin, LOW);            // 2. Chọn đúng 1 Target
// 3. Gọi một hoặc nhiều hàm transfer*() / writeBytes() nối tiếp nhau
digitalWrite(csPin, HIGH);           // 4. Kết thúc giao dịch, trả MISO về Hi-Z
SPI.endTransaction();                // 5. Nhả khóa bus
```

![Biểu đồ thời gian đồng trục ánh xạ chuỗi hàm beginTransaction, CS LOW, transferBytes, CS HIGH và endTransaction sang tín hiệu vật lý](images/15-07-spi-transaction-timeline.svg)

*Hình 15.7 — Ánh xạ 1–1 giữa 5 dòng code chuẩn của `<SPI.h>` với diễn tiến vật lý trên bốn đường dây. Đặt `beginTransaction()` **trước** `digitalWrite(csPin, LOW)` giúp bảo đảm mọi cú chuyển mức nghỉ `CPOL` trên `SCK` diễn ra khi Target đang ngủ (`CS = HIGH`), tránh bơm nhầm một xung clock giả vào đầu khung.*

> **Vì sao KHÔNG khuyến nghị `SPI.setHwCs(true)` và nhóm hàm cũ `setFrequency()`/`setDataMode()`?**
> - Khi bật `SPI.setHwCs(true)`, phần cứng SPI chỉ điều khiển được **duy nhất 1 chân `CS0`**, và quan trọng hơn là nó **tự kéo `CS` lên `HIGH` ngay sau từng lời gọi `transfer()` lẻ**. Nếu bạn viết hai dòng `SPI.transfer(cmd); uint8_t v = SPI.transfer(0x00);`, chân `CS` sẽ nhảy lên `HIGH` ngay giữa hai dòng đó, cắt đứt giao dịch làm hai và làm hỏng hoàn toàn lệnh đọc!
> - Các hàm kiểu cũ `SPI.setFrequency()`, `SPI.setDataMode()`, `SPI.setBitOrder()`, `SPI.setClockDivider()` không giữ khóa bus xuyên suốt khung `CS LOW` — chỉ cần hai thiết bị khác mode dùng chung bus hoặc có thêm task FreeRTOS (Chương 22–23) là chúng đè cấu hình của nhau. Hãy bỏ qua chúng và luôn dùng `beginTransaction(SPISettings(...))`.

### Hành vi thực thi của các hàm truyền và cái bẫy ghi đè mảng

Một điểm cực kỳ sáng rõ khi soi `esp32-hal-spi.c` của `arduino-esp32 3.3.12`: **mọi hàm truyền của `SPIClass` đều chạy đồng bộ (*blocking*) qua bộ đệm FIFO phần cứng 64 byte (`16 × 32 bit`), không dùng DMA**. Với mảng lớn hơn `64 byte`, driver tự cắt thành từng lát `64 byte`, nạp vào thanh ghi, bật `cmd.usr = 1` và vòng chờ `while (spi->dev->cmd.usr)` cho tới khi bit cuối cùng rời dây. Nhờ đó:

- **Khi hàm truyền trả về, toàn bộ giao dịch trên dây đã hoàn tất 100%** — bạn có thể kéo `digitalWrite(csPin, HIGH)` ngay dòng kế tiếp mà không cần hàm `flush()` như UART (Chương 13).
- Tuyệt đối **không gọi các hàm `SPI.*` bên trong ISR** (như đã chốt ở Chương 11) vì chúng chiếm mutex FreeRTOS và vòng chờ bận theo tốc độ bus.

Để chọn đúng hàm truyền trong 4 lựa chọn phổ biến, hãy đối chiếu Hình `15.8`:

![So sánh bốn nhóm hàm truyền của SPIClass và cảnh báo bẫy ghi đè tại chỗ của transfer(buf, len)](images/15-08-api-transfer-variants.svg)

*Hình 15.8 — Phân biệt nhanh bốn kiểu truyền của `<SPI.h>`. Lưu ý quan trọng: `SPI.transfer(buf, len)` ghi đè ngay lên mảng `buf`, còn `SPI.transferBytes(tx, rx, len)` tách rạch ròi hai bộ đệm và cho phép truyền `nullptr` khi chỉ cần một chiều.*

- **`uint8_t SPI.transfer(uint8_t data)`**: trao đổi đúng **1 byte** (`8 xung SCK`), tiện nhất cho gửi byte lệnh hoặc đọc 1 byte bằng `SPI.transfer(0x00)` / `SPI.transfer(0xFF)`.
- **`uint16_t SPI.transfer16(uint16_t data)`** (và `transfer32()`): trao đổi `16 bit` (`32 bit`). Khi đặt `SPI_MSBFIRST`, hàm **tự đảo thứ tự để đẩy byte cao ra dây trước** dù CPU ESP32 lưu số kiểu little-endian trong RAM — rất gọn cho các IC nhận khung `16 bit` như DAC `MCP4921`.
- **`void SPI.transferBytes(const uint8_t *tx, uint8_t *rx, uint32_t size)`**: lựa chọn sạch nhất khi truyền mảng. Mảng gửi `tx` không bị thay đổi; nếu chỉ đọc thì truyền `tx = nullptr` (phần cứng tự đẩy toàn `0xFF` trên `MOSI`); nếu chỉ ghi thì truyền `rx = nullptr` (tương đương **`SPI.writeBytes(tx, size)`**).
- **Tránh bẫy của `SPI.transfer(void *buf, uint32_t size)`:** Bên trong `SPI.cpp`, hàm này gọi `transferBytes(buf, buf, size)` — tức là **ghi đè toàn bộ mảng `buf` bằng dữ liệu đọc về từ `MISO`**. Nếu bạn dùng lại cùng một mảng lệnh trong vòng lặp mà quên nạp lại, lượt thứ hai trở đi sẽ gửi toàn byte rác của lượt trước!

### Ranh giới quan trọng: `<SPI.h>` không có chế độ Target (Slave)

Khác với `<Wire.h>` (nhồi cả Master và Slave vào cùng lớp `TwoWire`), thư viện `<SPI.h>` của `arduino-esp32 3.3.12` **chỉ hỗ trợ vai trò Controller (Master)**. Điều này hoàn toàn tự nhiên vì trong hơn 95% dự án ESP32, board luôn là bên điều khiển cảm biến, màn hình hay thẻ nhớ.

Khi cần một ESP32 đóng vai **Target (Slave)** — chẳng hạn để tự dựng thiết bị giả lập cho Ví dụ 2 ở mục `15.6` — ta sử dụng trực tiếp lớp driver chuẩn có sẵn trong nền ESP-IDF 5.5.5 đi kèm framework: **`#include <driver/spi_slave.h>`** với đúng hai hàm cốt lõi `spi_slave_initialize()` và `spi_slave_transmit()`. Ta sẽ gói gọn phần đó đúng vào vai trò giả lập thiết bị và giữ bảng API lõi của chương hoàn toàn tập trung vào `<SPI.h>`.

---

## 15.5. Ví dụ 1 (1 board): Loopback `MOSI ↔ MISO` và các mẫu giao tiếp dùng ngay

### Phần A — Chương trình hoàn chỉnh: tự kiểm SPI Loopback chỉ với một sợi dây

Trước khi nối ESP32 với bất kỳ cảm biến hay board thứ hai nào, cách nhanh nhất để chứng minh tận mắt phần cứng SPI đang chạy đúng trên chính board bạn đang cầm là thí nghiệm **SPI Loopback**: nối tắt chân **`MOSI`** trực tiếp vào chân **`MISO`** bằng **đúng một sợi dây Dupont** (chân `SCK` và `CS` để trống).

Khi Controller phát bất kỳ chuỗi byte nào ra `MOSI`, từng bit đi ra sẽ chạy thẳng vòng ngược vào chính chân `MISO` của nó trên cùng nhịp `SCK`! Chương trình sau chạy độc lập trên **cả 4 board mục tiêu** (chọn đúng cấu hình `platformio.ini` tại Chương 02), kiểm chứng liền ba hiện tượng cốt lõi:
1. Trao đổi full-duplex từng byte (`SPI.transfer`) và mảng nhiều byte (`SPI.transferBytes`) ở `SPI_MSBFIRST`.
2. Đảo bit tự động bằng phần cứng với `SPI_LSBFIRST` (ví dụ `0xA5 = 1010 0101` vẫn khớp nguyên vì cả hai chiều đều đảo, còn so sánh với bộ đếm cho thấy mảng gửi `tx` không hề bị ghi đè).
3. Thử **rút sợi dây nối tắt** trong khi board đang chạy để tận mắt thấy SPI **không báo bất kỳ lỗi nào** mà im lặng trả về `0x00` hoặc `0xFF` (minh chứng không có `ACK/NACK`).

![Sơ đồ nối dây Ví dụ 1 SPI Loopback trên 1 board và cấu trúc khung lệnh 16-bit của DAC MCP4921](images/15-09-loopback-and-mcp4921.svg)

*Hình 15.9 — Trái: sơ đồ nối dây Ví dụ 1 (chỉ 1 dây nối `MOSI ↔ MISO` trên 1 board). Phải: khung lệnh 16-bit của IC DAC SPI `MCP4921` dùng cho mẫu code ở Phần B.*

**Chương trình hoàn chỉnh (`Complete example` — nạp lên 1 board ESP32 bất kỳ):**

```cpp
#include <Arduino.h>
#include <SPI.h>
#include <cstddef>
#include <cstdint>
#include <cstring>

// Chọn chân SPI mặc định theo Chương 02 (khớp cả 4 board mục tiêu)
#if CONFIG_IDF_TARGET_ESP32
constexpr int8_t PIN_SCK  = 18;
constexpr int8_t PIN_MISO = 19;
constexpr int8_t PIN_MOSI = 23;
constexpr int8_t PIN_CS   = 5;
#elif CONFIG_IDF_TARGET_ESP32S3
constexpr int8_t PIN_SCK  = 12;
constexpr int8_t PIN_MISO = 13;
constexpr int8_t PIN_MOSI = 11;
constexpr int8_t PIN_CS   = 10;
#elif CONFIG_IDF_TARGET_ESP32C3
constexpr int8_t PIN_SCK  = 4;
constexpr int8_t PIN_MISO = 5;
constexpr int8_t PIN_MOSI = 6;
constexpr int8_t PIN_CS   = 7;
#endif

constexpr uint32_t TEST_INTERVAL_MS = 2000;
const SPISettings LOOP_MSB(2000000, SPI_MSBFIRST, SPI_MODE0);
const SPISettings LOOP_LSB(2000000, SPI_LSBFIRST, SPI_MODE3);

uint32_t g_lastMs = 0;
uint8_t g_round = 0;

void printHexLine(const char *label, const uint8_t *buf, size_t len) {
  Serial.print(label);
  for (size_t i = 0; i < len; ++i) {
    Serial.printf(" %02X", static_cast<unsigned>(buf[i]));
  }
  Serial.println();
}

void setup() {
  Serial.begin(115200);
  delay(400);

  // Luôn chốt HIGH trước khi bật OUTPUT cho CS (tránh gai LOW lúc khởi tạo)
  digitalWrite(PIN_CS, HIGH);
  pinMode(PIN_CS, OUTPUT);

  if (!SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS)) {
    Serial.println("[ERR] SPI.begin() that bai!");
    while (true) {
      delay(1000);
    }
  }

  Serial.printf("SPI Loopback san sang (SCK=%d, MISO=%d, MOSI=%d, CS=%d)\n",
                PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS);
  Serial.println("Noi tat 1 day MOSI <-> MISO, sau do thu rut day de quan sat.");
}

void loop() {
  const uint32_t now = millis();
  if (now - g_lastMs < TEST_INTERVAL_MS) {
    return;
  }
  g_lastMs = now;
  ++g_round;

  // 1. Trao doi 1 byte (SPI_MODE0, MSBFIRST)
  const uint8_t txByte = static_cast<uint8_t>(0xA0U + (g_round & 0x0FU));
  SPI.beginTransaction(LOOP_MSB);
  digitalWrite(PIN_CS, LOW);
  const uint8_t rxByte = SPI.transfer(txByte);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();

  // 2. Trao doi mang 4 byte voi transferBytes() (SPI_MODE3, LSBFIRST)
  const uint8_t txBuf[4] = {0x9F, 0xA5, g_round, 0x3C};
  uint8_t rxBuf[4] = {0, 0, 0, 0};

  SPI.beginTransaction(LOOP_LSB);
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(txBuf, rxBuf, sizeof(txBuf));
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();

  const bool byteOk = (rxByte == txByte);
  const bool bufOk  = (std::memcmp(txBuf, rxBuf, sizeof(txBuf)) == 0);

  Serial.printf("\n--- Luot #%u ---\n", static_cast<unsigned>(g_round));
  Serial.printf("1-byte (Mode 0, MSB): TX=0x%02X -> RX=0x%02X [%s]\n",
                static_cast<unsigned>(txByte), static_cast<unsigned>(rxByte),
                byteOk ? "KHOP" : "LECH / KHONG CO DAY");
  printHexLine("4-byte TX (Mode 3, LSB):", txBuf, sizeof(txBuf));
  printHexLine("4-byte RX (Mode 3, LSB):", rxBuf, sizeof(rxBuf));
  Serial.printf("Ket qua mang: %s\n",
                bufOk ? "KHOP 100% (mang txBuf giu nguyen)"
                      : "LECH (SPI van chay im lang, khong bao loi ACK!)");
}
```

**Kết quả dự kiến trên Serial Monitor:**
- Khi nối dây `MOSI ↔ MISO`: cả `rxByte` lẫn 4 byte trong `rxBuf` đều khớp tuyệt đối từng bit với dữ liệu gửi, kể cả khi chuyển đổi liên tục giữa `Mode 0 (MSBFIRST)` và `Mode 3 (LSBFIRST)` ngay giữa hai lượt truyền.
- Khi rút dây `MOSI ↔ MISO` lúc đang chạy: không có mã lỗi nào trả về từ `SPI.transfer()` hay `SPI.transferBytes()` — chương trình vẫn chạy bình thường nhưng `rxByte` và `rxBuf` biến thành toàn `0x00` (hoặc `0xFF`/giá trị nhiễu thả nổi), cho thấy vì sao phần mềm SPI luôn phải tự kiểm tra dữ liệu định danh hoặc checksum ở tầng ứng dụng.

---

### Phần B — Ba mẫu hàm dùng ngay (`Reusable snippets`) cho phần cứng thật

Khi đã nối ESP32 với cảm biến, DAC hoặc nhiều thiết bị trên cùng một bus, bạn có thể chép trực tiếp ba khung hàm dưới đây vào dự án (sau khi đã gọi `SPI.begin(...)` và đặt tất cả chân `CS` ở `OUTPUT` + `HIGH`):

#### 1. Đọc và ghi thanh ghi cảm biến SPI chuẩn (`spiWriteReg` / `spiReadRegs`)

Rất nhiều cảm biến SPI thực tế (như cảm biến áp suất `BMP280`, gia tốc kế `LIS3DH`, IMU `MPU-6500`…) dùng quy ước **bit 7 của byte địa chỉ thanh ghi chọn hướng**: `0` là ghi (`reg & 0x7F`), `1` là đọc (`reg | 0x80`). *(Kiểm tra lại datasheet IC cụ thể của bạn vì một số cảm biến dùng bit 7 = `0` cho đọc hoặc cần thêm 1 byte dummy sau địa chỉ.)*

```cpp
// Reusable snippet — đặt sau #include <SPI.h> và cấu hình chân CS = OUTPUT/HIGH
void spiWriteReg(uint8_t csPin, const SPISettings &cfg,
                 uint8_t reg, uint8_t value) {
  SPI.beginTransaction(cfg);
  digitalWrite(csPin, LOW);
  SPI.transfer(static_cast<uint8_t>(reg & 0x7FU));  // Bit 7 = 0 (Write)
  SPI.transfer(value);
  digitalWrite(csPin, HIGH);
  SPI.endTransaction();
}

void spiReadRegs(uint8_t csPin, const SPISettings &cfg,
                 uint8_t startReg, uint8_t *out, size_t len) {
  if (out == nullptr || len == 0) return;
  SPI.beginTransaction(cfg);
  digitalWrite(csPin, LOW);
  SPI.transfer(static_cast<uint8_t>(startReg | 0x80U));  // Bit 7 = 1 (Read)
  SPI.transferBytes(nullptr, out, len);                  // Tự phát 0xFF để kéo về len byte
  digitalWrite(csPin, HIGH);
  SPI.endTransaction();
}
```

#### 2. Điều khiển trực tiếp DAC 12-bit SPI `MCP4921` không cần thư viện ngoài

Như đã hẹn ở mục `09.6` và `09.8` của Chương 09, bên cạnh DAC I²C `MCP4725` ở Chương 14, bạn có thể tạo điện áp analog thực `12 bit` tốc độ cao trên **cả 4 board** bằng IC DAC SPI **Microchip `MCP4921`** (giá rất rẻ, hỗ trợ clock tới `20 MHz`, `SPI_MODE0` hoặc `SPI_MODE3`). [8]

Theo datasheet Microchip `DS22248A`, mỗi lệnh ghi của `MCP4921` chỉ là **đúng 1 khung 16 bit** (MSB trước, nối chân `/LDAC` xuống `GND` để đầu ra cập nhật ngay khi `CS` lên `HIGH`):
- Bit `15`: `0` (ghi vào thanh ghi DAC)
- Bit `14` (`BUF`): `0` (không qua tầng đệm `Vref`, cho phép đặt `Vref = VDD = 3,3 V` mà vẫn sát hai biên)
- Bit `13` (`/GA`): `1` (hệ số khuếch đại `1×`, nên $V_{\text{out}} = V_{\text{ref}} \cdot \frac{\text{code}}{4096}$)
- Bit `12` (`/SHDN`): `1` (bật ngõ ra hoạt động)
- Bit `11..0`: giá trị 12-bit `0..4095`.

Ghép 4 bit điều khiển thành `0b0011 = 0x3`, cả hàm điều khiển chỉ gọn đúng **6 dòng** nhờ `SPI.transfer16()` tự đẩy byte cao trước:

```cpp
// Reusable snippet — DAC 12-bit SPI MCP4921 (nối /LDAC -> GND, Vref -> 3,3 V)
void mcp4921Write(uint8_t csPin, uint16_t code12) {
  if (code12 > 4095U) code12 = 4095U;
  const uint16_t cmd = static_cast<uint16_t>(0x3000U | (code12 & 0x0FFFU));
  SPI.beginTransaction(SPISettings(4000000, SPI_MSBFIRST, SPI_MODE0));
  digitalWrite(csPin, LOW);
  SPI.transfer16(cmd);        // Tự gửi byte cao (0x30..0x3F) rồi byte thấp
  digitalWrite(csPin, HIGH);  // Chốt điện áp mới ngay ra chân VOUT
  SPI.endTransaction();
}
```

#### 3. Chia sẻ một bus SPI cho hai thiết bị khác Mode và tốc độ

Khi cắm cùng lúc hai thiết bị khác cấu hình (ví dụ DAC `MCP4921` chạy `Mode 0 @ 4 MHz` ở `CS1`, và một cảm biến chạy `Mode 3 @ 1 MHz` ở `CS2`), bạn chỉ cần kéo **cả hai `CS` lên `HIGH` ngay trong `setup()`** rồi bọc từng lượt truy cập bằng hằng `SPISettings` tương ứng:

![Diễn tiến chuyển đổi an toàn giữa hai thiết bị khác SPI Mode và tốc độ trên cùng một bus](images/15-10-shared-bus-two-devices.svg)

*Hình 15.10 — Cặp `beginTransaction()` / `endTransaction()` chuyển `SCK` từ mức nghỉ `LOW` (Mode 0) lên mức nghỉ `HIGH` (Mode 3) ngay trong khoảng an toàn khi cả `CS1` lẫn `CS2` đều đang ở mức `HIGH`.*

```cpp
// Reusable snippet — khởi tạo 2 thiết bị chung 1 bus SPI nhưng khác Mode/tốc độ
// Trong setup():
//   digitalWrite(CS_DAC, HIGH);    pinMode(CS_DAC, OUTPUT);
//   digitalWrite(CS_SENSOR, HIGH); pinMode(CS_SENSOR, OUTPUT);
//   SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1); // -1 vì ta tự quản lý mọi CS
const SPISettings CFG_DAC(4000000, SPI_MSBFIRST, SPI_MODE0);
const SPISettings CFG_SENSOR(1000000, SPI_MSBFIRST, SPI_MODE3);

// Khi dùng trong loop():
//   mcp4921Write(CS_DAC, 2048);                         // Mode 0 @ 4 MHz
//   uint8_t id = 0;
//   spiReadRegs(CS_SENSOR, CFG_SENSOR, 0x0F, &id, 1);   // Tự chuyển Mode 3 @ 1 MHz
```

---

## 15.6. Ví dụ 2 (2 board): Controller A ↔ Target B giả lập `MiniFlash-15`

Để nhìn thấu tận gốc cách một thư viện SPI nói chuyện với một con chip bộ nhớ hay cảm biến ở cấp từng byte — đồng thời quan sát cả các trường hợp lỗi thật — ta sẽ dựng một **thiết bị SPI giả tưởng có đặc tả công bố rõ ràng** mang tên **`MiniFlash-15`** chạy trên **ESP32 B (Target)**, rồi cho **ESP32 A (Controller)** viết bằng thuần `<SPI.h>` điều khiển nó.

### Đặc tả giao thức `MiniFlash-15`

`MiniFlash-15` mô phỏng gọn cách các chip SPI NOR Flash thật (như dòng `25Qxx`) nhận mã lệnh: mọi giao dịch là một **khung cố định 4 byte (`32 bit`)**, chạy ở **`SPI_MODE0`, `SPI_MSBFIRST`, `1 MHz`**:

- **Khung gửi từ Controller A (`MOSI`):** `[CMD, ADDR, DATA, 0x00]`
- **Khung đáp từ Target B (`MISO`):** `[STATUS, PAYLOAD0, PAYLOAD1, SEQ]`
- **4 thanh ghi 8-bit trong RAM của Target B:** `reg[0]` (`CFG`, mặc định `0x01`), `reg[1]` (`BRIGHT`), `reg[2]` (`THRESH`), `reg[3]` (`SCRATCH`).
- **Tập 5 mã lệnh:** `0x00` (`NOP/FETCH`), `0x9F` (`READ_ID` → trả mã thiết bị `0xE5, 0x15`), `0x05` (`READ_STAT` → trả trạng thái cuối & bộ đếm lượt ghi), `0x02` (`WRITE_REG` → ghi `DATA` vào `reg[ADDR]`), `0x03` (`READ_REG` → đọc `reg[ADDR]`).
- **Mã `STATUS`:** `0x00` (`OK`), `0xAA` (`READY` khi chưa có lệnh trước đó), `0xE1` (`BAD_CMD` khi gửi mã lệnh lạ), `0xE2` (`BAD_ADDR` khi `ADDR > 3`).

![Đặc tả thiết bị SPI giả lập MiniFlash-15 gồm cấu trúc khung 4 byte, tập 5 mã lệnh và 4 thanh ghi nội bộ](images/15-11-miniflash15-spec.svg)

*Hình 15.11 — Toàn bộ bảng đặc tả của thiết bị giả lập `MiniFlash-15`. Bộ mã lệnh `0x9F`, `0x05`, `0x02`, `0x03` được mượn trực tiếp từ quy ước chuẩn ngành của các chip SPI NOR Flash thật.*

### Vì sao Target phần mềm ESP32 giao dịch theo cặp 2 khung (`Command → Fetch`)?

Trước khi xem code, có một khác biệt kiến trúc cực kỳ đáng giá giữa **IC phần cứng thật** và **vi điều khiển làm Target phần mềm**:

- Trong một chip Flash hay cảm biến thật, bộ giải mã lệnh là **mạch logic cứng** chạy ngay trên từng xung `SCK`: vừa nhận xong byte đầu `CMD` là chỉ sau vài chục nanogiây (hoặc 1 *dummy byte*), nó đã đẩy ngay dữ liệu trả lời ra `MISO` **trong cùng một lần hạ `CS`**.
- Ngược lại, trên ESP32 B chạy `spi_slave_transmit()`, phần mềm phải **nạp sẵn toàn bộ mảng `txBuf` vào phần cứng *trước* khi Controller kéo `CS` xuống `LOW`**. Lúc `CS` đang ở `LOW` và `CMD` mới chạy vào trên `MOSI`, CPU của B vẫn đang ngủ chờ xong giao dịch nên không thể đổi `txBuf` giữa chừng được! Vì vậy, ở **Khung 1** (gửi lệnh), B đẩy ra trạng thái cũ trong khi nhận lệnh mới; khi `CS` lên `HIGH`, B thức dậy giải mã lệnh, nạp kết quả vào `txBuf` và chờ sẵn; sau `2 ms`, Controller A đẩy **Khung 2** (`NOP`) để thu đúng khung kết quả về.

![Đối chiếu cơ chế trả lời trong 1 lần hạ CS của IC phần cứng thật với mô hình 2 khung Command-Fetch của ESP32 Target](images/15-12-miniflash15-two-frame-sequence.svg)

*Hình 15.12 — Cơ chế trễ 1 khung (gửi yêu cầu ở khung $k$, thu kết quả ở khung $k+1$) là mô hình kinh điển của mọi hệ thống ghép hai vi điều khiển qua SPI — khác với IC phần cứng thuần vốn có thể phản hồi ngay sau 1 byte dummy trong cùng khung `CS`.*

### Sơ đồ nối dây 2 board ESP32

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — Thực hiện đúng thứ tự trước khi cắm dây**
> 1. **Nạp xong code cho cả hai board khi chưa nối dây với nhau:** nạp **Ví dụ 2A (Target B)** trước, nạp **Ví dụ 2B (Controller A)** sau, rồi rút cáp USB cả hai board.
> 2. **Chỉ nối 5 dây (`SCK↔SCK`, `MOSI↔MOSI`, `MISO↔MISO`, `CS↔CS`, `GND↔GND`)** theo đúng bảng chân từng board ở Hình `15.6` — **tuyệt đối KHÔNG nối chân `3V3` hay `5V` giữa hai board** khi cắm hai cáp USB riêng vào máy tính.
> 3. Khác với UART ở Chương 13 (bắt chéo `TX↔RX`), **SPI luôn nối thẳng cùng tên** (`MOSI` sang `MOSI`, `MISO` sang `MISO`).

![Sơ đồ nối 5 dây thẳng hàng giữa Board A Controller và Board B Target MiniFlash-15](images/15-13-two-esp32-spi-wiring.svg)

*Hình 15.13 — Sơ đồ nối dây Ví dụ 2: hai board bất kỳ trong bốn board mục tiêu (vd. ESP32 Classic làm A, ESP32-C3 SuperMini làm B, hoặc cặp S3) nối thẳng 5 dây theo bảng chân mặc định của từng board.*

---

### Ví dụ 2A — Firmware cho ESP32 B (Target giả lập `MiniFlash-15`)

Như đã nêu ở mục `15.4`, vì `<SPI.h>` không có chế độ Target, ESP32 B dùng đúng hai hàm chuẩn từ **`driver/spi_slave.h`** của ESP-IDF 5.5.5 (`spi_slave_initialize()` và `spi_slave_transmit()`) trên **`SPI2_HOST`** với **`SPI_DMA_DISABLED`** ở tốc độ `1 MHz`.

> **Vì sao cố ý chọn `SPI_DMA_DISABLED` và `1 MHz` cho Ví dụ 2A?** Theo mục *Restrictions and Known Issues* dành riêng cho ESP32 Classic trong tài liệu `ESP-IDF v5.5.5` (`spi_slave.rst`), khi bật DMA ở chế độ Slave, phần cứng **ESP32 Classic** đẩy cạnh phát `MISO` sớm hơn nửa chu kỳ clock ở `SPI_MODE0` và `SPI_MODE2` (chỉ đúng chuẩn ở Mode 1 và Mode 3), đồng thời trần tốc độ SPI Slave của Classic qua GPIO Matrix tụt xuống **`< 7,2 MHz`** (trong khi S3/C3 đạt tới `60 MHz`). Tắt DMA (`SPI_DMA_DISABLED`, đủ gọn cho khung `4 byte <= 64 byte`) và chạy ở `1 MHz` giúp chương trình chạy chính xác tuyệt đối với `SPI_MODE0` trên **cả 4 board mục tiêu**. [7]

```cpp
// Ví dụ 2A (Complete example) — Nạp lên ESP32 B (Target giả lập MiniFlash-15)
#include <Arduino.h>
#include <driver/gpio.h>
#include <driver/spi_slave.h>
#include <cstddef>
#include <cstdint>
#include <cstring>

// Chân SPI mặc định của từng board (Chương 02)
#if CONFIG_IDF_TARGET_ESP32
constexpr int PIN_SCK  = 18;
constexpr int PIN_MISO = 19;
constexpr int PIN_MOSI = 23;
constexpr int PIN_CS   = 5;
#elif CONFIG_IDF_TARGET_ESP32S3
constexpr int PIN_SCK  = 12;
constexpr int PIN_MISO = 13;
constexpr int PIN_MOSI = 11;
constexpr int PIN_CS   = 10;
#elif CONFIG_IDF_TARGET_ESP32C3
constexpr int PIN_SCK  = 4;
constexpr int PIN_MISO = 5;
constexpr int PIN_MOSI = 6;
constexpr int PIN_CS   = 7;
#endif

constexpr size_t FRAME_LEN = 4;

// Mã lệnh và mã trạng thái theo đặc tả MiniFlash-15
constexpr uint8_t CMD_NOP       = 0x00;
constexpr uint8_t CMD_WRITE_REG = 0x02;
constexpr uint8_t CMD_READ_REG  = 0x03;
constexpr uint8_t CMD_READ_STAT = 0x05;
constexpr uint8_t CMD_READ_ID   = 0x9F;

constexpr uint8_t STAT_OK       = 0x00;
constexpr uint8_t STAT_READY    = 0xAA;
constexpr uint8_t STAT_BAD_CMD  = 0xE1;
constexpr uint8_t STAT_BAD_ADDR = 0xE2;

constexpr uint8_t DEV_ID_HI     = 0xE5;
constexpr uint8_t DEV_ID_LO     = 0x15;

uint8_t g_regs[4]   = {0x01, 0x00, 0x40, 0x00};  // CFG, BRIGHT, THRESH, SCRATCH
uint8_t g_lastErr   = STAT_OK;
uint8_t g_writeCnt  = 0;
uint8_t g_seq       = 0;

alignas(4) uint8_t g_txFrame[FRAME_LEN] = {STAT_READY, 0x00, 0x00, 0x00};

void prepareReply(uint8_t status, uint8_t p0, uint8_t p1) {
  ++g_seq;
  g_txFrame[0] = status;
  g_txFrame[1] = p0;
  g_txFrame[2] = p1;
  g_txFrame[3] = g_seq;
}

void handleCommand(const uint8_t rx[FRAME_LEN]) {
  const uint8_t cmd  = rx[0];
  const uint8_t addr = rx[1];
  const uint8_t data = rx[2];

  if (cmd == CMD_NOP) {
    // Khung Fetch xong -> đặt lại trạng thái sẵn sàng cho lệnh mới
    prepareReply(STAT_READY, 0x00, 0x00);
    return;
  }

  switch (cmd) {
    case CMD_READ_ID:
      g_lastErr = STAT_OK;
      prepareReply(STAT_OK, DEV_ID_HI, DEV_ID_LO);
      Serial.println("[MiniFlash-15] CMD READ_ID -> nap 0xE5 0x15");
      break;

    case CMD_READ_STAT:
      prepareReply(STAT_OK, g_lastErr, g_writeCnt);
      Serial.printf("[MiniFlash-15] CMD READ_STAT -> err=0x%02X, writes=%u\n",
                    static_cast<unsigned>(g_lastErr),
                    static_cast<unsigned>(g_writeCnt));
      break;

    case CMD_WRITE_REG:
      if (addr >= 4U) {
        g_lastErr = STAT_BAD_ADDR;
        prepareReply(STAT_BAD_ADDR, addr, 0x00);
        Serial.printf("[MiniFlash-15] LOI WRITE: dia chi %u khong hop le!\n",
                      static_cast<unsigned>(addr));
      } else {
        g_regs[addr] = data;
        ++g_writeCnt;
        g_lastErr = STAT_OK;
        prepareReply(STAT_OK, addr, data);
        Serial.printf("[MiniFlash-15] WRITE reg[%u] = 0x%02X\n",
                      static_cast<unsigned>(addr), static_cast<unsigned>(data));
      }
      break;

    case CMD_READ_REG:
      if (addr >= 4U) {
        g_lastErr = STAT_BAD_ADDR;
        prepareReply(STAT_BAD_ADDR, addr, 0x00);
        Serial.printf("[MiniFlash-15] LOI READ: dia chi %u khong hop le!\n",
                      static_cast<unsigned>(addr));
      } else {
        g_lastErr = STAT_OK;
        prepareReply(STAT_OK, addr, g_regs[addr]);
        Serial.printf("[MiniFlash-15] READ reg[%u] -> 0x%02X\n",
                      static_cast<unsigned>(addr),
                      static_cast<unsigned>(g_regs[addr]));
      }
      break;

    default:
      g_lastErr = STAT_BAD_CMD;
      prepareReply(STAT_BAD_CMD, cmd, 0x00);
      Serial.printf("[MiniFlash-15] LOI: ma lenh la 0x%02X!\n",
                    static_cast<unsigned>(cmd));
      break;
  }
}

void setup() {
  Serial.begin(115200);
  delay(400);

  // Cấu hình bus SPI Slave (ESP-IDF 5.5.5 trên SPI2_HOST, không cần DMA)
  spi_bus_config_t busCfg = {};
  busCfg.mosi_io_num     = PIN_MOSI;
  busCfg.miso_io_num     = PIN_MISO;
  busCfg.sclk_io_num     = PIN_SCK;
  busCfg.quadwp_io_num   = -1;
  busCfg.quadhd_io_num   = -1;
  busCfg.data4_io_num    = -1;
  busCfg.data5_io_num    = -1;
  busCfg.data6_io_num    = -1;
  busCfg.data7_io_num    = -1;
  busCfg.max_transfer_sz = static_cast<int>(FRAME_LEN);

  spi_slave_interface_config_t slvCfg = {};
  slvCfg.spics_io_num = PIN_CS;
  slvCfg.flags        = 0;
  slvCfg.queue_size   = 2;
  slvCfg.mode         = 0;  // SPI_MODE0

  const esp_err_t err = spi_slave_initialize(SPI2_HOST, &busCfg, &slvCfg, SPI_DMA_DISABLED);
  if (err != ESP_OK) {
    Serial.printf("[ERR] spi_slave_initialize that bai: %d\n", static_cast<int>(err));
    while (true) {
      delay(1000);
    }
  }

  // Bật pull-up nội tránh nhiễu thả nổi khi Controller chưa cắm hoặc đang reset
  gpio_set_pull_mode(static_cast<gpio_num_t>(PIN_MOSI), GPIO_PULLUP_ONLY);
  gpio_set_pull_mode(static_cast<gpio_num_t>(PIN_SCK),  GPIO_PULLUP_ONLY);
  gpio_set_pull_mode(static_cast<gpio_num_t>(PIN_CS),   GPIO_PULLUP_ONLY);

  Serial.printf("MiniFlash-15 Target san sang (SCK=%d, MISO=%d, MOSI=%d, CS=%d)\n",
                PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS);
}

void loop() {
  alignas(4) uint8_t rxFrame[FRAME_LEN] = {};

  spi_slave_transaction_t trans = {};
  trans.length    = FRAME_LEN * 8;  // Đơn vị là BIT (4 byte = 32 bit)
  trans.tx_buffer = g_txFrame;
  trans.rx_buffer = rxFrame;

  // Chờ tối đa 500 ms rồi trả về để vòng loop() luôn thông thoáng
  const esp_err_t res = spi_slave_transmit(SPI2_HOST, &trans, pdMS_TO_TICKS(500));
  if (res == ESP_ERR_TIMEOUT) {
    return;
  }
  if (res == ESP_OK && trans.trans_len >= FRAME_LEN * 8) {
    handleCommand(rxFrame);
  }
}
```

---

### Ví dụ 2B — Firmware cho ESP32 A (Controller dùng thuần `<SPI.h>`)

ESP32 A chỉ dùng đúng bộ API Arduino `<SPI.h>` của chương này. Mỗi chu kỳ `3 giây`, nó thực hiện trọn vẹn chuỗi giao tiếp như một driver thiết bị thật: đọc mã định danh `READ_ID`, ghi giá trị độ sáng tăng dần vào `reg[1]`, đọc ngược lại để đối chiếu, đọc thanh ghi trạng thái, rồi **cố tình gửi hai lệnh sai** (địa chỉ vượt biên `0x09` và mã lệnh lạ `0x77`) để kiểm chứng khả năng bắt lỗi tầng ứng dụng.

```cpp
// Ví dụ 2B (Complete example) — Nạp lên ESP32 A (Controller dùng thuần <SPI.h>)
#include <Arduino.h>
#include <SPI.h>
#include <cstddef>
#include <cstdint>

// Chân SPI mặc định của từng board (Chương 02)
#if CONFIG_IDF_TARGET_ESP32
constexpr int8_t PIN_SCK  = 18;
constexpr int8_t PIN_MISO = 19;
constexpr int8_t PIN_MOSI = 23;
constexpr int8_t PIN_CS   = 5;
#elif CONFIG_IDF_TARGET_ESP32S3
constexpr int8_t PIN_SCK  = 12;
constexpr int8_t PIN_MISO = 13;
constexpr int8_t PIN_MOSI = 11;
constexpr int8_t PIN_CS   = 10;
#elif CONFIG_IDF_TARGET_ESP32C3
constexpr int8_t PIN_SCK  = 4;
constexpr int8_t PIN_MISO = 5;
constexpr int8_t PIN_MOSI = 6;
constexpr int8_t PIN_CS   = 7;
#endif

constexpr size_t   FRAME_LEN        = 4;
constexpr uint32_t CYCLE_INTERVAL_MS = 3000;
const SPISettings  FLASH_CFG(1000000, SPI_MSBFIRST, SPI_MODE0);

constexpr uint8_t CMD_NOP       = 0x00;
constexpr uint8_t CMD_WRITE_REG = 0x02;
constexpr uint8_t CMD_READ_REG  = 0x03;
constexpr uint8_t CMD_READ_STAT = 0x05;
constexpr uint8_t CMD_READ_ID   = 0x9F;

constexpr uint8_t STAT_OK       = 0x00;

uint32_t g_lastCycleMs = 0;
uint8_t  g_brightVal   = 0x10;

// Trao đổi đúng 1 khung 4 byte theo trình tự 5 bước chuẩn
void flashTransferFrame(const uint8_t tx[FRAME_LEN], uint8_t rx[FRAME_LEN]) {
  SPI.beginTransaction(FLASH_CFG);
  digitalWrite(PIN_CS, LOW);
  SPI.transferBytes(tx, rx, FRAME_LEN);
  digitalWrite(PIN_CS, HIGH);
  SPI.endTransaction();
}

// Gửi lệnh (Khung 1) -> chờ 2 ms để Target B chuẩn bị -> thu phản hồi (Khung 2)
void flashExec(uint8_t cmd, uint8_t addr, uint8_t data, uint8_t resp[FRAME_LEN]) {
  const uint8_t reqFrame[FRAME_LEN]   = {cmd, addr, data, 0x00};
  const uint8_t fetchFrame[FRAME_LEN] = {CMD_NOP, 0x00, 0x00, 0x00};
  uint8_t dummyRx[FRAME_LEN]          = {};

  flashTransferFrame(reqFrame, dummyRx);
  delay(2);  // Khoảng nghỉ cho Target phần mềm nạp xong txFrame mới
  flashTransferFrame(fetchFrame, resp);
}

void setup() {
  Serial.begin(115200);
  delay(800);  // Cho Target B kịp khởi động xong

  digitalWrite(PIN_CS, HIGH);
  pinMode(PIN_CS, OUTPUT);

  if (!SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS)) {
    Serial.println("[ERR] SPI.begin() that bai!");
    while (true) {
      delay(1000);
    }
  }
  Serial.println("Controller A san sang giao tiep voi MiniFlash-15.");
}

void loop() {
  const uint32_t now = millis();
  if (now - g_lastCycleMs < CYCLE_INTERVAL_MS) {
    return;
  }
  g_lastCycleMs = now;

  uint8_t resp[FRAME_LEN] = {};
  Serial.println("\n=== Chu ky giao tiep MiniFlash-15 ===");

  // 1. Kiem tra su hien dien cua thiet bi (vi SPI khong co ACK!)
  flashExec(CMD_READ_ID, 0x00, 0x00, resp);
  if (resp[0] != STAT_OK || resp[1] != 0xE5 || resp[2] != 0x15) {
    Serial.printf("[ERR] Khong thay MiniFlash-15! RX=[%02X %02X %02X %02X]\n",
                  static_cast<unsigned>(resp[0]), static_cast<unsigned>(resp[1]),
                  static_cast<unsigned>(resp[2]), static_cast<unsigned>(resp[3]));
    Serial.println("Kiem tra lai 5 day (SCK/MOSI/MISO/CS/GND) va nguon Board B.");
    return;
  }
  Serial.printf("1. READ_ID OK: ID=0x%02X%02X (seq=%u)\n",
                static_cast<unsigned>(resp[1]), static_cast<unsigned>(resp[2]),
                static_cast<unsigned>(resp[3]));

  // 2. Ghi thanh ghi BRIGHT (reg[1])
  flashExec(CMD_WRITE_REG, 1, g_brightVal, resp);
  Serial.printf("2. WRITE reg[1]=0x%02X -> status=0x%02X\n",
                static_cast<unsigned>(g_brightVal), static_cast<unsigned>(resp[0]));

  // 3. Doc lai reg[1] de doi chieu
  flashExec(CMD_READ_REG, 1, 0x00, resp);
  Serial.printf("3. READ  reg[1] -> status=0x%02X, addr=%u, val=0x%02X [%s]\n",
                static_cast<unsigned>(resp[0]), static_cast<unsigned>(resp[1]),
                static_cast<unsigned>(resp[2]),
                (resp[0] == STAT_OK && resp[2] == g_brightVal) ? "KHOP" : "SAI");

  // 4. Doc trang thai va so luot ghi
  flashExec(CMD_READ_STAT, 0x00, 0x00, resp);
  Serial.printf("4. STATUS -> lastErr=0x%02X, tong luot ghi=%u\n",
                static_cast<unsigned>(resp[1]), static_cast<unsigned>(resp[2]));

  // 5. Thu tinh huong loi 1: ghi vao dia chi khong ton tai (addr = 9)
  flashExec(CMD_WRITE_REG, 9, 0xFF, resp);
  Serial.printf("5. Edge case BAD_ADDR (addr=9) -> status=0x%02X (ky vong 0xE2)\n",
                static_cast<unsigned>(resp[0]));

  // 6. Thu tinh huong loi 2: gui ma lenh khong ho tro (0x77)
  flashExec(0x77, 0x00, 0x00, resp);
  Serial.printf("6. Edge case BAD_CMD  (0x77)   -> status=0x%02X (ky vong 0xE1)\n",
                static_cast<unsigned>(resp[0]));

  g_brightVal = static_cast<uint8_t>(g_brightVal + 0x10U);
}
```

**Kết quả dự kiến và ba thử nghiệm chẩn đoán ngay trên bàn:**
- Khi nối đúng 5 dây: Controller A in lần lượt `READ_ID OK: ID=0xE515`, ghi–đọc `reg[1]` khớp `0x10`, `0x20`, `0x30`…, bộ đếm lượt ghi tăng đều, còn hai ca kiểm tra lỗi trả đúng mã `0xE2` và `0xE1`.
- **Thử lỗi 1 (rút dây `MISO` hoặc tắt nguồn B):** Bước 1 lập tức in `[ERR] Khong thay MiniFlash-15! RX=[00 00 00 00]` (hoặc `[FF FF FF FF]`) và dừng chu kỳ an toàn — minh họa đúng cách dùng lệnh `READ_ID` để bù cho việc SPI không có `ACK`.
- **Thử lỗi 2 (đổi `FLASH_CFG` trên A sang `SPI_MODE1` trong khi B vẫn ở `mode = 0`):** Mã `0xE5 0x15` sẽ bị lệch bit sang giá trị sai kiểu `0xCA 0x2A` hoặc `0x72 0x8A`, chứng minh trực quan hậu quả của sai `CPHA` ở Hình `15.5`.

---

## 15.7. Mở rộng và Chuyện thật — Thẻ nhớ SD và chip Flash ngay trong ESP32

### Mở rộng: từ 3 dây *half-duplex* đến Dual / Quad / Octal SPI và DMA

Cốt lõi SPI 4 dây của chương này là điểm khởi đầu của cả một "gia tộc" giao thức nối tiếp tốc độ cao:

![So sánh độ rộng đường dữ liệu từ 3-wire half-duplex, Standard SPI đến Dual, Quad và Octal SPI](images/15-14-spi-extensions-widths.svg)

*Hình 15.14 — Sự tiến hóa theo độ rộng đường dữ liệu của họ SPI: để tăng băng thông gấp `2×`, `4×` hoặc `8×` ở cùng tần số clock, các biến thể Dual/Quad/Octal chuyển từ full-duplex sang **half-duplex nhiều làn song song**.*

- **SPI 3 dây (*Half-duplex*):** gộp `MOSI` và `MISO` thành một dây `SDIO` để tiết kiệm chân; chỉ truyền một chiều tại một thời điểm.
- **Dual SPI (`DSPI`, 2 làn), Quad SPI (`QSPI`, 4 làn), Octal SPI (`OPI`, 8 làn):** giữ nguyên nguyên tắc chọn bằng `CS` và giữ nhịp bằng `SCK`, nhưng biến tất cả các đường dữ liệu (`IO0..IO3` hoặc `IO0..IO7`) thành đường hai chiều đồng loạt để đẩy 2, 4 hoặc 8 bit trên mỗi nhịp clock (thậm chí gấp đôi ở chế độ *DDR* lấy mẫu cả hai cạnh lên–xuống). Chính đây là giao diện đang nối Flash (`qio_qspi`) và PSRAM (`qio_opi`, chiếm `GPIO33–37` trên S3 N16R8) mà bạn đã thấy ở Chương 02 và Chương 04!
- **Truyền không chặn CPU bằng DMA:** Với các màn hình màu lớn cần đẩy hàng chục kilobyte mỗi khung hình mà vẫn để CPU rảnh làm việc khác, tầng ESP-IDF (`driver/spi_master.h`) cung cấp hàng đợi transaction qua **DMA** (*Direct Memory Access*) và cho phép đi thẳng chân **IO_MUX** lên tới `40–80 MHz`. Nếu sau này dùng DMA trên **ESP32 Classic**, cần nhớ hai giới hạn phần cứng riêng của dòng chip này trong `ESP-IDF v5.5.5`: bộ đệm nhận `rx_buffer` bắt buộc căn lề 32-bit và có độ dài bội số của `4 byte` (nếu không DMA sẽ ghi đè tràn sang biến kế bên trong RAM), và chế độ half-duplex có cả hai pha Ghi + Đọc không tương thích với DMA. [7] Ở Volume I, ta giữ gọn ở `<SPI.h>` để nắm chắc bản chất giao thức; các dự án màn hình và lưu trữ quy mô lớn sẽ khai thác sâu hơn ở Volume II.

---

### Chuyện thật 1 — "Cửa hậu" SPI trên hàng tỷ chiếc thẻ nhớ SD

Năm 1999, khi liên minh **SanDisk, Panasonic (Matsushita) và Toshiba** hợp tác xây dựng chuẩn **Secure Digital (SD)** kế thừa từ thẻ MultiMediaCard (MMC), họ thiết kế cho nó một giao thức tốc độ cao riêng mang tên **SD Bus 4-bit song song** (`CLK`, `CMD`, và 4 đường `DAT0..DAT3`) để phục vụ máy ảnh số, máy nghe nhạc và máy tính. [9]

![Ảnh mặt trước và mặt sau thẻ nhớ SanDisk SDHC 8 GB lộ rõ chín chân tiếp xúc mạ vàng](images/15-15-sandisk-sd-card.jpg)

*Hình 15.15 — Thẻ nhớ **SanDisk SDHC 8 GB** nhìn từ hai mặt: chín chân tiếp xúc đồng mạ vàng ở mặt sau vừa phục vụ bus SD 4-bit song song tốc độ cao, vừa kiêm luôn chế độ dự phòng **SPI 4 dây** (`CS`, `MOSI`, `SCK`, `MISO`) cho mọi vi điều khiển nhỏ bé. Ảnh của Asim18 trên Wikimedia Commons, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).* [13]

Thế nhưng các kiến trúc sư của chuẩn SD đã đưa ra một quyết định thiên tài làm thay đổi hoàn toàn thế giới phần cứng nhúng: **mọi thẻ SD tiêu chuẩn đều phải tích hợp sẵn một "cửa hậu" mang tên *SPI Mode*** dùng lại ngay 4 chân trong hàng chân tiếp xúc kia! [9]

Khi mới cấp nguồn, thẻ SD luôn khởi động ở chế độ SD gốc. Nhưng nếu một vi điều khiển nhỏ bé (không hề có bộ điều khiển phần cứng SDIO đắt tiền) **kéo chân `CS` xuống `LOW`** rồi gửi đúng một khung lệnh reset **`CMD0`** (`0x40 0x00 0x00 0x00 0x00 0x95`) ở tốc độ khởi động chậm (`100–400 kHz`), con chip điều khiển bên trong thẻ SD lập tức hiểu rằng *"à, bên kia chỉ là một vi điều khiển nói tiếng SPI"* — và tự khóa vào chế độ **SPI 4 dây (`SPI_MODE0`)** cho đến khi rút nguồn! Nhờ chiếc "cửa hậu" 4 dây này, bất kỳ chiếc board ESP32 nào — kể cả **ESP32-C3 SuperMini** chỉ có vỏn vẹn 13 chân GPIO — đều có thể gắn thẳng một khe thẻ microSD và đọc/ghi hàng chục gigabyte dữ liệu mà không cần thêm một chip chuyển đổi nào.

---

### Chuyện thật 2 — Chip SPI NOR Flash: từ BIOS máy tính đến ngay dưới nắp kim loại của ESP32

Không chỉ nằm trong thẻ nhớ gắn ngoài, giao thức SPI còn đang lặng lẽ chạy **ngay trong máy tính bạn đang dùng để đọc trang này và ngay bên trong chính board ESP32 đặt trên bàn**.

Hầu hết mọi bo mạch chủ PC và laptop hiện đại đều chứa một con chip 8 chân nhỏ xíu — rất phổ biến là dòng **Winbond `25Q64` / `25Q128`** (`8 MB`–`16 MB`) — để lưu toàn bộ firmware **UEFI/BIOS** khởi động máy tính. Cũng chính con chip 8 chân họ `25Qxx` đó nằm sát bên cạnh SoC ESP32 dưới nắp kim loại chống nhiễu của module `ESP-WROOM-32`!

![Cận cảnh chip nhớ SPI NOR Flash 8 chân Winbond 25Q64FVAIG lưu UEFI/BIOS trên bo mạch chủ ASUS P8H61-MX](images/15-16-winbond-spi-flash-mobo.jpg)

*Hình 15.16 — Chip **Winbond `25Q64FVAIG`** (64 Mbit = 8 MB SPI NOR Flash, vỏ 8 chân) nằm trong đế cắm trên bo mạch chủ PC **ASUS P8H61-MX USB3** để lưu firmware UEFI/BIOS. Tám chân của nó chính là nguồn, đất, `CS`, `CLK` và bốn đường dữ liệu `IO0..IO3` (ban đầu khởi động bằng Standard SPI 1-bit rồi mới bật lên Quad SPI). Ảnh của Raimond Spekking trên Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [14]

![Ảnh bên trong module ESP-WROOM-32 đã tháo nắp chống nhiễu lộ rõ SoC ESP32-D0WDQ6 nằm cạnh chip SPI NOR Flash 8 chân 25Q32](images/15-17-esp-wroom32-inside-flash.jpg)

*Hình 15.17 — Bên trong một module **ESP-WROOM-32** đã mở nắp chống nhiễu: ở giữa là SoC **`ESP32-D0WDQ6`**, ngay sát bên phải (`U2`) là con chip **SPI NOR Flash 8 chân (`25Q32`, 4 MB)** chứa toàn bộ chương trình firmware bạn nạp mỗi ngày — còn phía trên bảng mạch là hàng chân `IO18`, `IO19`, `IO23` dành cho bus SPI người dùng của chính Chương 15! Ảnh của Brian Krent trên Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [15]

Điều thú vị nhất khép lại vòng tròn kiến thức từ Chương 01, Chương 04 đến Chương 15 là cách ROM bootloader của ESP32 đánh thức con chip Flash 8 chân ấy: **ở khoảnh khắc vừa bật điện, ESP32 luôn nói chuyện với Flash bằng Standard SPI 1-bit kinh điển** (gửi đúng lệnh `0x9F` đọc mã chip, lệnh đọc header bảng phân vùng ở tốc độ an toàn), rồi sau khi đọc cấu hình `qio` từ đầu firmware, nó mới phát lệnh chuyển chip Flash sang chế độ **Quad SPI 4 làn tốc độ `40–80 MHz`** để chạy chương trình của bạn qua Flash Cache! Nói cách khác, bài học 4 dây bạn vừa thực hành trên breadboard chính là ngôn ngữ khởi sinh đang nuôi sống toàn bộ hệ thống ESP32.

---

## 15.8. Tổng kết và tra cứu nhanh độc lập

### 1. Quy trình chuẩn 4 bước và bản đồ bốn board

1. **Khóa mọi chân `CS` cả phần cứng lẫn phần mềm trước khi giao tiếp:** Đảm bảo mỗi chân `CS` có **điện trở kéo `10 kΩ`** (pull-up lên `3,3 V` cho `CS` active-LOW; pull-down xuống `GND` cho `CS` active-HIGH) để khóa an toàn trong lúc ESP32 đang boot trước khi vào `setup()`. Trong `setup()`, gọi `digitalWrite(csPin, HIGH); pinMode(csPin, OUTPUT);` cho **tất cả** thiết bị trên bus trước khi mở SPI.
2. **Mở bus một lần trong `setup()` và phân tầng bus hợp lý:** Gom cảm biến tốc độ thấp/trung bình sang I²C (`100 kHz` đạt `~10 KB/s`, không hề chậm), còn thiết bị SPI tốc độ cao hoặc "khó tính" nên tách bus riêng khi chip có 2 bộ GP-SPI. Dùng đối tượng mặc định `SPI` và kiểm `if (!SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1)) { ... }`. (Muốn đổi chân về sau, bắt buộc gọi `SPI.end()` trước.)
3. **Bọc mọi giao dịch bằng đúng 5 dòng chuẩn:** `SPI.beginTransaction(SPISettings(freq, bitOrder, mode))` → `digitalWrite(csPin, LOW)` → `transfer*()` / `transferBytes()` / `writeBytes()` → `digitalWrite(csPin, HIGH)` → `SPI.endTransaction()`.
4. **Tự xác minh sự sống thiết bị:** vì SPI **không có bit `ACK/NACK`**, luôn đọc thanh ghi định danh (`WHO_AM_I` / `READ_ID`) lúc khởi động để phát hiện đứt dây hoặc sai SPI Mode.

| Board mục tiêu | Bus mặc định `SPI` | Bus phụ | `SCK` / `MISO` / `MOSI` / `SS` | Sàn tần số thấp nhất | Lưu ý riêng |
|---|---|---|---|---|---|
| **ESP32 Classic** | `VSPI` (`SPI3`) | `HSPI` (`SPI2`) | `18` / `19` / `23` / `5` | `~153 Hz` | `GPIO5` strapping (nên đổi `CS` sang `16/17/25/27/32/33` với IC nhạy cảm); né `GPIO12` (`HSPI` gây tụt Flash `1,8 V` chết boot); cấm `GPIO34–39` làm `SCK`/`MOSI`/`CS`. |
| **S3 DevKit N16R8** | `FSPI` (`SPI2`) | `HSPI` (`SPI3`) | `12` / `13` / `11` / `10` | **`78,1 kHz`** | Né `GPIO35–37` (Octal PSRAM); `HSPI` không có chân mặc định. |
| **S3 SuperMini N4R2** | `FSPI` (`SPI2`) | `HSPI` (`SPI3`) | `12` / `13` / `11` / `10` | **`78,1 kHz`** | Cả 4 chân nằm trên header trái; đồng nhất code với S3 DevKit. |
| **C3 SuperMini** | `FSPI` (`SPI2`) | **Không có** | `4` / `5` / `6` / `7` | **`78,1 kHz`** | Không tạo `SPIClass` thứ hai; nếu dùng chung I²C (Ch. 14), dời I²C sang `GPIO1/GPIO3`. |

*(Tốc độ thực tế qua GPIO Matrix của `<SPI.h>`: khuyến nghị `1–10 MHz` trên dây Dupont, tối đa `~26 MHz` full-duplex trên PCB ngắn; mọi tần số đều làm tròn xuống theo bội chia từ `80 MHz`.)*

### 2. Bảng tra cứu API lõi (`#include <SPI.h>`, `arduino-esp32 3.3.12`)

| API / Kiểu dữ liệu | Công dụng & Tham số | Hành vi & Giá trị trả về | Ràng buộc dễ gây lỗi âm thầm & Cách tránh |
|---|---|---|---|
| `SPI.begin(sck, miso, mosi, ss)` | Khởi tạo bus mặc định và gắn chân qua GPIO Matrix (`-1` nếu bỏ qua chân). | Trả `bool` (`true` = thành công). | **Không tự đặt `pinMode`/`digitalWrite` cho `CS`!** Gọi lần 2 khi bus đang mở sẽ âm thầm không đổi chân mà vẫn trả `true` → gọi `SPI.end()` trước. |
| `SPI.end()` | Ngắt chân khỏi GPIO Matrix và dừng ngoại vi SPI. | Trả `void`. | Cần gọi trước khi gọi lại `SPI.begin()` với bộ chân mới. |
| `SPISettings(freq, order, mode)` | Đóng gói tốc độ (`Hz`), `SPI_MSBFIRST`/`SPI_LSBFIRST`, `SPI_MODE0`..`SPI_MODE3`. | Hằng cấu hình, mặc định `1 MHz`, `MSBFIRST`, `MODE0`. | Trên **S3/C3**, đặt `freq < 78 125 Hz` sẽ âm thầm bị kẹp lên `~78,1 kHz`. Luôn làm tròn xuống `<= freq`. |
| `SPI.beginTransaction(settings)` | Khóa mutex bus và nạp `freq`, `mode`, `bitOrder` vào phần cứng. | Blocking nếu tác vụ khác đang giữ bus. | **Bắt buộc gọi trước `digitalWrite(CS, LOW)`** để tránh xung `CPOL` giả. Gọi 2 lần mà thiếu `endTransaction()` gây **deadlock vĩnh viễn**. Cấm gọi trong ISR. |
| `SPI.endTransaction()` | Nhả mutex khóa bus SPI. | Trả `void`. | **Bắt buộc gọi sau `digitalWrite(CS, HIGH)`** và phải khớp 1–1 với mọi `beginTransaction()`. |
| `SPI.transfer(uint8_t tx)` | Trao đổi full-duplex đúng 1 byte (`8 xung SCK`). | **Blocking**; trả `uint8_t` nhận từ `MISO` ngay khi bit cuối xong. | Không có `ACK` — đứt dây `MISO` vẫn trả `0x00`/`0xFF` mà không báo lỗi. Dùng `transfer(0x00)`/`transfer(0xFF)` để đọc 1 byte. |
| `SPI.transfer16(uint16_t tx)` | Trao đổi full-duplex 16 bit (`transfer32` cho 32 bit). | **Blocking**; trả `uint16_t`. | Khi `SPI_MSBFIRST`, hàm **tự đảo đẩy byte cao trước** (tiện cho khung 16-bit như `MCP4921`, nhưng khác thứ tự thô của `transferBytes()`). |
| `SPI.transferBytes(tx, rx, len)` | Trao đổi mảng `len` byte tách riêng đệm gửi `const uint8_t *tx` và nhận `uint8_t *rx`. | **Blocking** (FIFO 64 B/lượt); trả `void`. | **Khuyến nghị cho mảng:** `tx == nullptr` tự phát `0xFF` (chỉ đọc); `rx == nullptr` chỉ ghi. **Tránh nhầm với `SPI.transfer(buf, len)` vốn ghi đè lên chính `buf`!** |
| `SPI.writeBytes(tx, len)` | Ghi một chiều mảng `len` byte ra `MOSI` (bỏ qua `MISO`). | **Blocking** (FIFO 64 B/lượt); trả `void`. | Không làm thay đổi mảng `tx`; thích hợp đẩy dữ liệu màn hình hoặc khối cấu hình lớn. |

*(Lưu ý mở rộng: không dùng `SPI.setHwCs(true)` cho giao dịch nhiều bước hay nhiều thiết bị, và không dùng các hàm cũ `setFrequency()`/`setDataMode()`/`setBitOrder()`/`setClockDivider()` trên bus dùng chung. Khi cần chế độ Target trên ESP32, dùng `driver/spi_slave.h` của ESP-IDF như Ví dụ 2A ở mục `15.6`.)*

### 3. Khung chép nhanh và tra cứu snippet theo nhu cầu

**Khung chép nhanh — Bọc trọn 1 giao dịch SPI an toàn (dùng cho mọi IC):**

```cpp
#include <Arduino.h>
#include <SPI.h>
#include <cstddef>
#include <cstdint>

inline void spiExec(uint8_t csPin, const SPISettings &cfg,
                    const uint8_t *tx, uint8_t *rx, size_t len) {
  SPI.beginTransaction(cfg);
  digitalWrite(csPin, LOW);
  SPI.transferBytes(tx, rx, len);  // tx=nullptr -> chỉ đọc; rx=nullptr -> chỉ ghi
  digitalWrite(csPin, HIGH);
  SPI.endTransaction();
}
// Trong setup(): digitalWrite(csPin, HIGH); pinMode(csPin, OUTPUT);
//                SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, -1);
```

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Kiểm tra nhanh bus SPI của board mà không cần IC ngoài | Loopback 1 dây `MOSI ↔ MISO` | Chạy cả 4 board, thử đồng thời `Mode 0/MSB`, `Mode 3/LSB` và hiệu ứng rút dây. | `15.5` · Phần A (Ví dụ 1) |
| Ghi 1 byte vào thanh ghi cảm biến SPI (bit 7 = `0`) | `spiWriteReg(cs, cfg, reg, val)` | Đã mở `SPI.begin()` và kéo `CS` lên `HIGH`. Gửi `reg & 0x7F` + `val`. | `15.5` · Phần B · Mục 1 |
| Đọc `N` byte liên tiếp từ thanh ghi cảm biến SPI (bit 7 = `1`) | `spiReadRegs(cs, cfg, reg, out, len)` | Gửi `reg | 0x80` rồi tự phát `0xFF` kéo về `len` byte vào `out`. | `15.5` · Phần B · Mục 1 |
| Xuất điện áp analog 12-bit qua DAC SPI `MCP4921` không cần thư viện | `mcp4921Write(csPin, code12)` | Nối `/LDAC → GND`, `Vref → 3,3 V`; kẹp `0..4095`, gửi khung 16-bit bằng `transfer16()`. | `15.5` · Phần B · Mục 2 |
| Dùng chung 1 bus SPI cho 2 thiết bị khác Mode và tốc độ | `CFG_DAC` + `CFG_SENSOR` | Kéo cả hai `CS` lên `HIGH` trong `setup()`, bọc từng lượt bằng `beginTransaction()`. | `15.5` · Phần B · Mục 3 |
| Trao đổi khung byte bất kỳ an toàn (tách đệm `tx`/`rx`) | `spiExec(cs, cfg, tx, rx, len)` | Không ghi đè mảng `tx`; truyền `nullptr` cho chiều không dùng. | `15.8.3` · Khung chép nhanh |
| Giả lập một thiết bị SPI có tập lệnh/thanh ghi trên ESP32 thứ hai | `spi_slave_initialize()` + `spi_slave_transmit()` | Chạy trên cả 4 board (`SPI2_HOST`, `SPI_DMA_DISABLED`, khung 4 byte). | `15.6` · Ví dụ 2A (ESP32 B Target) |
| Điều khiển ESP32 Target theo giao dịch 2 khung và bắt lỗi | `flashTransferFrame()` + `flashExec()` | Gửi lệnh → `delay(2)` → thu kết quả bằng `NOP`, kiểm `READ_ID` và mã lỗi. | `15.6` · Ví dụ 2B (ESP32 A Controller) |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng quan sát được | Nguyên nhân gốc rễ thường gặp | Cách xử lý |
|---|---|---|
| Đọc về toàn `0x00` hoặc toàn `0xFF` mà code không hề báo lỗi | Đứt dây `MISO`, quên nối chung `GND`, nối nhầm `MOSI`↔`MISO`, Target mất nguồn hoặc quên kéo `CS` xuống `LOW`. | Kiểm lại 5 dây nối thẳng (`MOSI↔MOSI`, `MISO↔MISO`, `GND`), đo nguồn `3,3 V`, kiểm tra `pinMode(CS, OUTPUT)` và thử bài Loopback `15.5`. |
| Dữ liệu đọc về có vẻ có quy luật nhưng bị dịch lệch `1 bit` (vd. `0x52` → `0xA4` hoặc `0x29`) | Sai chế độ **`SPI_MODE0..3`** (`CPOL`/`CPHA`) giữa ESP32 và thiết bị, hoặc kéo `CS LOW` *trước* `beginTransaction()`. | Tra lại đúng Mode trong datasheet IC và luôn gọi `beginTransaction()` trước khi kéo `CS LOW`. |
| Cắm riêng từng module SPI đều chạy, nhưng cắm chung 2 module lên 1 bus là hỏng dữ liệu | Quên kéo `CS` của module kia lên `HIGH` (hoặc thiếu trở pull-up `10 kΩ` lúc boot), hoặc lỗi phần cứng không thả `MISO` về `Hi-Z`: **mạch microSD `Catalex/HW-125`** (hàn chết `/OE` của `74LVC125A`), **màn `ILI9488`**, hay **thẻ SD** đòi thêm 1–8 xung clock (`0xFF`) sau `CS↑`. | Kéo mọi `CS` lên `HIGH` + gắn trở kéo `10 kΩ`; với màn hình chỉ ghi hãy rút dây `MISO`; với thẻ SD đẩy thêm 1 byte `0xFF` sau `CS↑`; hoặc **tách sang bus SPI phần cứng thứ hai** (`HSPI` trên Classic/S3) / chèn buffer `74AHC1G125`. |
| **ESP32 Classic** cắm module vào bus phụ `HSPI` (`14/12/13/15`) là treo cứng hoặc boot-loop | Module kéo chân **`GPIO12` (`MISO`)** lên `HIGH` lúc khởi động khiến Classic tụt điện áp nguồn Flash xuống `1,8 V`. | Đổi chân `HSPI` sang các GPIO sạch không phải strapping (tránh `GPIO12`, `GPIO15`). |
| Thiết bị SPI tự kích hoạt lạ hoặc hỏng dữ liệu ngay khoảnh khắc vừa bật nguồn / nhấn Reset | Chân `CS` bị thả nổi trong vài chục–trăm mili-giây trước khi `setup()` chạy, hoặc dùng `GPIO5`/`GPIO15` (Classic) cho thiết bị công suất/nhạy cảm. | Gắn **điện trở pull-up `10 kΩ` lên `3,3 V`** (pull-down với `CS` active-HIGH) sát chân `CS`, đổi `CS` khỏi strapping pin, và gọi `digitalWrite(CS, HIGH)` trước `pinMode(CS, OUTPUT)`. |
| Lượt gọi đầu tiên chạy đúng, từ lượt thứ 2 trở đi thiết bị nhận toàn dữ liệu lạ | Dùng `SPI.transfer(buf, len)` làm ghi đè mảng lệnh gốc `buf` bằng byte đọc về từ `MISO`. | Đổi sang `SPI.transferBytes(tx, rx, len)` hoặc `SPI.writeBytes(tx, len)`. |
| Chương trình đứng hình hoàn toàn sau một giao dịch SPI | Quên gọi `SPI.endTransaction()` (trước một nhánh `return` sớm), làm lần `beginTransaction()` tiếp theo deadlock vĩnh viễn trên mutex. | Đảm bảo mọi đường thoát đều đi qua `digitalWrite(cs, HIGH)` và `SPI.endTransaction()` (tốt nhất gom vào 1 hàm bọc gọn như `spiExec()`). |
| Gọi `SPI.begin(sck2, miso2, mosi2, -1)` lần thứ hai nhưng tín hiệu vẫn ra chân cũ | `SPI.begin()` trả `true` ngay nếu bus đang mở mà không gán lại chân mới. | Gọi `SPI.end()` trước khi gọi lại `SPI.begin(...)` với bộ chân mới. |
| Code tạo `SPIClass hspi(HSPI)` chạy tốt trên Classic/S3 nhưng lỗi trên **ESP32-C3** | ESP32-C3 chỉ có **1 bus GP-SPI (`FSPI`)**; dùng `HSPI` hoặc `VSPI` sẽ báo lỗi biên dịch hoặc `begin()` trả `false`. | Dùng chung đối tượng `SPI` cho cả 4 board với nhiều chân `CS`, hoặc bọc `#if SOC_SPI_PERIPH_NUM > 2`. |
| Đã đặt tần số `10 kHz` trên **ESP32-S3 / C3** nhưng đo thấy xung chạy tận `~78 kHz` | Thanh ghi `clkdiv_pre` của S3/C3 chỉ rộng `4 bit` → sàn tần số tối thiểu là `80 MHz / 1024 ≈ 78,1 kHz`. | Không cần giảm dưới `78,1 kHz` với IC SPI thông thường (mọi IC SPI chuẩn đều chịu dễ dàng từ `100 kHz` đến `1 MHz`). |
| Giao tiếp với dây Dupont dài chạy ổn ở `1 MHz` nhưng lỗi ngẫu nhiên ở `20–40 MHz` | Điện cảm dây cắm dài làm méo cạnh xung và vượt giới hạn trễ đọc `MISO` qua GPIO Matrix (`~26 MHz`). | Hạ tốc độ về `1–10 MHz` trên dây cắm thử nghiệm, rút ngắn dây và đi dây `GND` sát dây `SCK`. |

---

Đến đây, bạn đã đi trọn bộ ba bus nối tiếp kinh điển của thế giới nhúng: **UART** không đồng hồ (Chương 13), **I²C** hai dây có địa chỉ (Chương 14) và **SPI** tốc độ cao full-duplex theo nhịp clock (Chương 15). Cả ba đều xoay quanh những gói lệnh và thanh ghi rời rạc — khi bạn cần gửi gì thì phần mềm chủ động gọi hàm. Nhưng điều gì xảy ra khi dữ liệu không còn là vài byte cấu hình mà là **một dòng mẫu âm thanh số liên tục hàng chục nghìn mẫu mỗi giây**, nơi chỉ cần nhịp đồng hồ lệch đi vài microgiây là âm thanh méo tiếng ngay lập tức? Đó là lúc ngoại vi đồng bộ chuyên biệt tiếp theo bước ra sân khấu:

**Chương 16 — I²S: dòng mẫu số theo thời gian thực.**
