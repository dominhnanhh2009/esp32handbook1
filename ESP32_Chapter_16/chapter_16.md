# Chương 16 — I²S: dòng mẫu số theo thời gian thực

## 16.1. Mở chuyện — Khi dữ liệu không còn là gói lệnh rời rạc

Ba chương vừa qua đã đưa bạn đi trọn bộ ba bus nối tiếp kinh điển của thế giới vi điều khiển: **UART** bất đồng bộ (Chương 13), **I²C** hai dây có địa chỉ (Chương 14) và **SPI** tốc độ cao full-duplex theo nhịp clock (Chương 15). Dù khác nhau rất nhiều ở tầng điện học và tốc độ, cả ba bus đó đều chung một kiểu làm việc: **trao đổi các gói lệnh và thanh ghi rời rạc**. Khi firmware cần đọc cảm biến, gửi một dòng log hay ghi một thanh ghi cấu hình thì gọi hàm; xong việc, đường dây lại đứng yên nghỉ bao lâu tùy thích. Trễ thêm vài mili-giây giữa hai lần đọc nhiệt độ chẳng làm ai bận tâm.

Âm thanh số sống trong một thế giới hoàn toàn khác. Khi một chiếc đầu đĩa CD (như mẫu Philips CD472 ở Hình `16.1`) phát nhạc ở chuẩn `44,1 kHz`, `16 bit`, `2 kênh` (stereo), dữ liệu không đến theo từng câu lệnh ngắn mà chảy thành **một dòng mẫu số liên tục không bao giờ ngừng nghỉ**: cứ đúng mỗi `22,68 µs`, một cặp mẫu Trái–Phải mới phải được đưa tới bộ chuyển đổi số–tương tự (DAC) đúng hẹn. Ở mức khiêm tốn hơn cho giọng nói (`16 kHz`, `16 bit`, `2 kênh`), băng thông cũng đã là `64 000 byte/s` (`62,5 µs` mỗi khung). Chỉ cần khoảng cách giữa các mẫu co giãn thất thường vài chục micro-giây (*jitter*), hoặc CPU bận xử lý Wi-Fi/Serial làm đứt quãng dòng mẫu trong một tích tắc, tai người sẽ nghe thấy ngay tiếng rung cao độ, tiếng rè hoặc tiếng *"tạch"* rất chói tai.

![Đầu đĩa CD Philips CD472 thế hệ 1987 sử dụng chuẩn âm thanh số 16 bit và bus I²S nội bộ](images/16-01-philips-cd472-player.jpg)

*Hình 16.1 — Đầu đĩa CD **Philips CD472** (1987) với dòng chữ nổi bật trên mặt máy: `DIGITAL FILTERING 16 BIT D/A CONVERTER / FOUR TIMES OVERSAMPLING`. Chính nhu cầu nối liền chip giải mã đĩa, chip lọc số và chip DAC âm thanh trên bo mạch của những thế hệ đầu đĩa CD đầu tiên đã khai sinh ra chuẩn bus **I²S** tại Philips. Ảnh của Raimond Spekking, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Philips_CD472-8028.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [1, 10]

Bạn đã từng thấy giới hạn của phần mềm trước bài toán này ở hai chương trước:

- Ở **Chương 09**, khi đẩy từng mẫu sóng sin ra `dacWrite()` bằng vòng lặp `micros()`, chỉ cần thêm vài dòng `Serial.println()` là tần số sóng lập tức bị rung; hơn nữa, chỉ riêng ESP32 Classic có DAC nội 8-bit, còn ESP32-S3 và ESP32-C3 hoàn toàn không có.
- Ở **Chương 11**, ta đã rút ra ranh giới rõ ràng cho ngắt phần cứng: mỗi lần vào và thoát ISR tốn vài micro-giây lưu/khôi phục ngữ cảnh CPU. Nếu cố bắn ngắt timer `44 100` lần mỗi giây để đẩy hay đọc từng mẫu lẻ, CPU sẽ kiệt sức trong cơn bão ngắt (*interrupt storm*), chưa kể nhiều hàm ngoại vi không được phép gọi bên trong ISR.

![So sánh bus gói lệnh rời rạc, phát từng mẫu bằng CPU hoặc ISR và dòng mẫu liên tục I2S kết hợp DMA](images/16-02-packet-bus-vs-i2s-stream.svg)

*Hình 16.2 — Ba chiến lược đẩy dữ liệu trên cùng trục thời gian. (1) UART/I²C/SPI tối ưu cho các giao dịch rời rạc. (2) Bắt CPU hoặc ISR tự đẩy từng mẫu âm thanh dễ vỡ nhịp vì jitter và bão ngắt. (3) Ngoại vi **I²S kết hợp DMA** khóa nhịp bằng đồng hồ phần cứng độc lập và cho phép CPU nạp/đọc theo từng lô lớn.*

Lời giải triệt để cho bài toán này ra đời năm **1986** tại phòng thí nghiệm của **Philips Semiconductors** (cùng hãng đã tạo ra I²C ở Chương 14): chuẩn **I²S** (*Inter-IC Sound*, đọc là *"ai-sque-ét"* — dù tên gọi na ná I²C nhưng hai giao thức hoàn toàn khác nhau và không tương thích điện học với nhau). [1, 2]

Để hình dung nhanh bản chất của I²S trên ESP32, hãy coi nó như **một dây chuyền đóng hộp tự động chạy theo nhịp trống**:

- Đường đồng hồ bit **`BCLK`** là nhịp bánh răng quay đều từng tích tắc, đẩy chính xác từng bit dữ liệu đi trên dây.
- Đường chọn kênh **`WS`** (hay `LRCLK`) là cần gạt chia luồng nhịp nhàng: gạt xuống là khay **kênh Trái**, gạt lên là khay **kênh Phải**.
- Đường dữ liệu **`DOUT`** / **`DIN`** là mặt băng tải chở liên tục các mẫu số nhị phân (**PCM** — sẽ định nghĩa ngay dưới đây), không địa chỉ, không byte lệnh, không bit `ACK`.
- **Bộ điều khiển DMA** (*Direct Memory Access* — cơ chế hệ thống sẽ mổ xẻ kỹ ở mục `16.3`) là chiếc xe nâng tự động bốc từng pallet hàng trăm mẫu giữa RAM nội và ngoại vi, để CPU chỉ việc chuẩn bị hoặc xử lý từng lô lớn rồi rảnh tay làm việc khác.

### Phân biệt kỹ ba khái niệm dễ nhầm: PWM, PDM và PCM

Trước khi cầm dây nối mạch I²S, có một bộ ba chữ cái rất dễ làm người học rối trí vì chỉ khác nhau đúng một ký tự ở giữa: **PWM**, **PDM** và **PCM**. Cả ba đều giải quyết cùng một bài toán — biểu diễn một tín hiệu biến thiên liên tục (như sóng âm thanh) bằng các mức số `0` và `1` — nhưng theo **ba nguyên lý hoàn toàn khác nhau**:

1. **PWM (*Pulse-Width Modulation* — điều chế độ rộng xung, Chương 08):** giữ nguyên chu kỳ cố định, rồi thay đổi **độ rộng phần `HIGH`** (duty cycle) trong mỗi chu kỳ để biểu thị biên độ. Sóng càng cao, xung càng rộng; sóng càng thấp, xung càng hẹp. Chỉ cần cho qua một mạch lọc thông thấp RC (Chương 08) là lấy lại được điện áp analog xấp xỉ.
2. **PDM (*Pulse-Density Modulation* — điều chế mật độ xung, gặp ở micro MEMS tại mục `16.7`):** bỏ khái niệm chu kỳ rộng/hẹp cố định, thay bằng một luồng xung **1 bit chạy ở tần số rất cao (`1–3 MHz`)**, rồi thay đổi **mật độ xuất hiện của các bit `1`**. Sóng ở đỉnh dương thì bit `1` dày đặc (`11110111...`); sóng ở đáy âm thì bit `1` thưa thớt (`00001000...`). Giống PWM, bản thân mật độ xung trung bình đã tỷ lệ thuận với biên độ analog.
3. **PCM (*Pulse-Code Modulation* — điều chế mã xung):** đây chính là cách biểu diễn mà bạn đã thực hành ở **Chương 07 (ADC)** và **Chương 09 (DAC)**, chỉ nay mới gọi đúng tên kỹ thuật ra đời từ năm 1937 trong ngành viễn thông! Thay vì dùng độ rộng hay mật độ xung tương tự, PCM cắt sóng theo **nhịp thời gian đều nhau** ($T_s = 1 / f_s$), lượng tử hóa biên độ tại mỗi mốc thành một **con số nguyên có dấu** (vd. `int16_t` từ `-32 768` đến `+32 767`), rồi biểu diễn con số đó bằng **một mã nhị phân nhiều bit** (16 bit, 24 bit…). Dòng các con số nối tiếp chưa nén đó chính là **dữ liệu PCM**.

![Phân biệt PWM, PDM và PCM khi cùng biểu diễn một chu kỳ sóng sin tương tự](images/16-03-pwm-pdm-pcm-compare.svg)

*Hình 16.3 — Cùng một chu kỳ sóng sin tương tự nhưng biểu diễn theo ba cách khác hẳn nhau: **PWM** đổi độ rộng xung, **PDM** đổi mật độ bit `1` ở tốc độ MHz, còn **PCM** đổi thành chuỗi số nguyên nhị phân nhiều bit (`int16_t`).*

| Tiêu chí so sánh | **PWM** *(Chương 08)* | **PDM** *(Mục 16.7)* | **PCM** *(Trọng tâm Chương 16)* |
|---|---|---|---|
| **Biên độ nằm ở đâu?** | Độ rộng (`duty cycle`) của xung | Mật độ bit `1` trong luồng `1-bit` | **Giá trị của con số nhị phân nhiều bit** (`int16_t` / `int32_t`) |
| **Cách khôi phục về analog** | Lọc thông thấp RC (tích phân trực tiếp) | Lọc thông thấp hoặc lọc số `PDM→PCM` | **Phải có bộ DAC giải mã lại từng con số** |
| **Nằm ở tầng nào?** | Tín hiệu xung vật lý trên 1 chân | Luồng 1-bit (`CLK` + `DATA`) | **Tầng biểu diễn dữ liệu** (cần một bus số chở đi) |
| **Ứng dụng điển hình trên ESP32** | LED, động cơ, servo, còi bíp | Micro MEMS 2 dây siêu nhỏ | Âm thanh số chuẩn CD, giọng nói, DSP, **bus I²S** |

> **Đừng nhầm tầng dữ liệu (`PCM`) với tầng đường dây (`UART / I²C / SPI / I²S`):** Ở tầng điện học trên dây đồng, cả UART (`TX`/`RX`), I²C (`SDA`), SPI (`MOSI`/`MISO`) lẫn I²S (`DOUT`/`DIN`) đều truyền bit `0`/`1` bằng cùng kiểu mức điện áp **NRZ** (`0 V = 0`, `3,3 V = 1`). Vì **PCM là tầng dữ liệu** chứ không phải chuẩn dây, nên UART hay SPI *không tự nó là PCM* (chúng thường chở lệnh, chữ ASCII, thanh ghi), nhưng **vẫn có thể chở dữ liệu PCM nếu bạn gửi liên tục các mẫu số cách đều thời gian** (như khi đẩy sóng sin ra DAC SPI `MCP4921` ở Chương 15). Điểm khác biệt là chỉ **I²S** được sinh ra chuyên biệt để chở dòng mẫu PCM đúng nhịp từng nano-giây mà không cần gói lệnh rườm rà.

| Giao thức | Nhiệm vụ điển hình | Dây clock chung | Chọn thiết bị / kênh | Vai trò CPU & DMA trong Volume I | Chương |
|---|---|---|---|---|---|
| **UART** | Dòng văn bản, log, lệnh nối tiếp | Không | 1 – 1 | Đọc/ghi byte qua FIFO & ring buffer | Chương 13 |
| **I²C** | Nhiều cảm biến, thanh ghi cấu hình | Có (`SCL`) | Địa chỉ 7-bit | Giao dịch ngắn theo gói (open-drain) | Chương 14 |
| **SPI** | Flash, thẻ SD, màn hình, DAC nhanh | Có (`SCK`) | Chân `CS` riêng từng IC | Giao dịch khối blocking (`<SPI.h>`) | Chương 15 |
| **I²S** | **Dòng mẫu PCM liên tục thời gian thực** | **Có (`BCLK`, `WS`)** | **1 – 1 (chọn kênh Trái/Phải qua `WS`)** | **Truyền/thu liên tục theo lô bằng DMA** | **Chương 16** |

> **Phạm vi của chương:** Mục tiêu ở Volume I là giúp bạn làm chủ hoàn toàn **ngoại vi I²S**, hiểu cơ chế đồng bộ, bộ đệm DMA và lớp `<ESP_I2S.h>` của `arduino-esp32 3.3.12` trên cả bốn board mục tiêu. Ta chỉ dùng những dạng sóng sin, nốt nhạc và phép đo biên độ/tần số vừa đủ để kiểm chứng đường truyền — không đi sâu vào xử lý âm thanh chuyên ngành (bộ lọc số DSP, giải mã MP3/AAC hay phát tệp từ thẻ nhớ SD, vốn thuộc Volume II).

---

## 16.2. Cơ chế bus I²S: từ SPI đến I²S, quyền Master và các định dạng thiết yếu

### Biến hình trực tiếp từ SPI (Chương 15) sang I²S

Thay vì học I²S như một giao thức xa lạ từ con số không, bạn có thể nhìn thẳng nó như kết quả của **5 thao tác chỉnh sửa từ chính bus SPI 4 dây (`SCK`, `MOSI`, `MISO`, `CS`)** ở Chương 15:

1. **Bỏ dây `CS` (`−1` dây):** bỏ cơ chế chọn nhiều thiết bị trên cùng bus → chuyển từ bus 1-nhiều thành **liên kết điểm–điểm 1–1** chạy liên tục (không mở/đóng từng giao dịch rời rạc).
2. **Cho dây `SCK` chạy clock liên tục không ngừng nghỉ:** thay vì chỉ bật xung từng cụm khi gửi lệnh rồi đứng im như SPI, giữ đồng hồ quay đều đặn vĩnh viễn ở tần số khóa chặt theo tốc độ lấy mẫu $f_s$ → dây `SCK` trở thành **`BCLK`**.
3. **Tinh gọn đường dữ liệu (`MOSI` / `MISO` → `DOUT` / `DIN`):** với bài toán chỉ phát loa hoặc chỉ thu micro, bỏ bớt 1 đường không dùng (`−1` dây nữa). Khi cần chạy song công hai chiều (như tai nghe kèm micro, Ví dụ 1 Loopback, hoặc các giao thức tự chế), bạn vẫn giữ đủ cả hai đường `DOUT` và `DIN` tương tự `MOSI`/`MISO`.
4. **Thêm dây `WS` (`+1` dây, cùng tùy chọn `MCLK`):** vì đã bỏ `CS` và không dừng clock, ta cần một đường sóng vuông **`WS`** đảo đều ở tần số $f_s$ để phân ranh giới từng mẫu và đánh dấu **kênh Trái (`0`) / kênh Phải (`1`)**, kèm quy ước trễ 1 xung `BCLK` của chuẩn Philips.
5. **Chuyên biệt hóa nội dung & tách vai trò Master:** thay vì chở byte lệnh/thanh ghi tùy từng IC như SPI, chuỗi bit NRZ liên tục trên dây được quy ước cứng là **dòng mẫu PCM** (`MSB` đi trước), đồng thời **quyền giữ clock (Master) tách rời khỏi hướng phát dữ liệu**.

![Biến hình trực tiếp từ SPI bốn dây ở Chương 15 sang I2S ở Chương 16 qua năm thao tác](images/16-04-spi-to-i2s-transform.svg)

*Hình 16.4 — Từ SPI (Chương 15) sang I²S (Chương 16): cả hai đều lái push-pull và truyền bit NRZ `0/1`, chỉ khác ở chỗ I²S bỏ `CS`, giữ clock chạy liên tục, thêm đường `WS` chia khung Trái/Phải và chuyên biệt hóa luồng bit thành dòng mẫu PCM.*

### Ba đường tín hiệu cốt lõi và đường `MCLK` tùy chọn

Giống SPI, toàn bộ các đường tín hiệu của I²S đều lái **push-pull** (không cần điện trở pull-up ngoài như I²C) và luôn đi kèm một dây **`GND`** chung giữa các mạch. Một kết nối I²S tiêu chuẩn gồm ba đường lõi (hoặc bốn đường nếu chạy song công hai chiều) và một đường đồng hồ tùy chọn: [1, 2, 5]

1. **`BCLK`** (đặc tả gốc Philips gọi là **`SCK`** — *Continuous Serial Clock*, nhiều module ghi là `BCK`): đường xung nhịp bit chạy liên tục. Mỗi chu kỳ `BCLK` tương ứng chính xác **1 bit** dữ liệu chạy qua dây.
2. **`WS`** (*Word Select*, còn gọi là **`LRCLK`** / **`LRC`** — *Left-Right Clock*, hoặc `FS` — *Frame Sync*): đường chọn kênh (khe thời gian). Trong chuẩn Philips I²S, **`WS = LOW (0)`** đánh dấu **kênh Trái (Left)** và **`WS = HIGH (1)`** đánh dấu **kênh Phải (Right)**. Tần số của `WS` bằng chính **tần số lấy mẫu** $f_s$ (*sample rate*).
3. **`DOUT`** và **`DIN`** (đặc tả gốc gọi chung là **`SD`** — *Serial Data*): trên ESP32, hai chiều phát và thu được tách thành hai chân riêng: **`DOUT`** là ngõ ra phát mẫu từ ESP32 (nối vào chân `DIN` của DAC/loa), còn **`DIN`** là ngõ vào nhận mẫu về ESP32 (nối với chân `SD`/`DOUT` của micro hoặc thiết bị phát).
4. **`MCLK`** (*Master Clock* — tùy chọn): đường xung nhịp tham chiếu tần số cao (thường bằng `256 × fs` hoặc `384 × fs`) mà một số chip audio codec đa năng (như `ES8311`, `WM8960`) đòi hỏi để đồng bộ bộ lọc số nội bộ. Tin vui cho người mới thực hành là **rất nhiều DAC/Amp và micro I²S phổ biến (`MAX98357A`, `PCM5102A`, `INMP441`) cũng như kết nối trực tiếp giữa hai ESP32 không cần `MCLK`** — chỉ cần đúng ba dây lõi `BCLK`, `WS`, `DOUT`/`DIN` và `GND`!

![Sơ đồ đường tín hiệu bus I2S giữa I2S Master và I2S Slave gồm BCLK, WS, DOUT, DIN và MCLK tùy chọn](images/16-05-i2s-three-wire-signals.svg)

*Hình 16.5 — Sơ đồ các đường tín hiệu trên bus I²S. Bên giữ vai trò **Master** phát nhịp `BCLK` và `WS`; bên **Slave** lắng nghe thụ động theo hai đường clock đó. Lưu ý đường dữ liệu luôn nối chéo vai trò: **`DOUT` bên phát → `DIN` bên thu**.*

### Master chỉ sở hữu `BCLK` và `WS` — tách rời hoàn toàn với chiều dữ liệu

Một hiểu lầm rất hay gặp khi chuyển từ SPI sang I²S là tưởng rằng *"Master phải là bên gửi dữ liệu chính"*. Thực tế theo đặc tả gốc Philips I²S (1986), **Master đơn giản chỉ là thiết bị sở hữu và phát ra hai đường đồng hồ `BCLK` và `WS`** — hoàn toàn không có ràng buộc nào về chiều chảy của dữ liệu `SD`! [1] Chính vì vậy, I²S tồn tại tới **ba cấu hình phần cứng hợp lệ** (Hình `16.6`):

1. **Master = Bên phát (`Transmitter`, 2 thiết bị):** Master vừa phát `BCLK`/`WS` vừa đẩy `DOUT` sang `DIN` của Slave (ví dụ: ESP32 phát nhạc ra DAC `MAX98357A`, hoặc Ví dụ 2 ở mục `16.6`).
2. **Master = Bên thu (`Receiver`, 2 thiết bị):** Master phát `BCLK`/`WS` ra để "kéo" nhịp, nhưng dữ liệu `SD` lại đi **ngược chiều** từ Slave về chân `DIN` của Master (ví dụ: ESP32 đọc micro `INMP441`).
3. **Master độc lập (3 thiết bị):** Một bộ điều phối/tạo clock (*Controller*) chỉ nắm đúng **2 dây `BCLK` và `WS`** phát chung cho cả hai thiết bị còn lại; bản thân Master **không cần nối `DIN` hay `DOUT` trực tiếp**! Khi đó, **Transmitter (Slave)** đẩy dây dữ liệu `SD` chảy thẳng sang **Receiver (Slave)** (chẳng hạn một ADC ngoài truyền thẳng dòng âm thanh sang DAC/DSP dưới nhịp clock chuẩn chung); nếu Master muốn nghe ké/giám sát thì chỉ cần rẽ nhánh qua tầng đệm (*branch / buffer*) sang một chân nhận thụ động.

![Ba mô hình phân vai I2S Master và chiều truyền dữ liệu gồm cả mô hình ba thiết bị nơi Master chỉ nắm hai dây BCLK và WS](images/16-06-i2s-master-3-topologies.svg)

*Hình 16.6 — Ba cấu hình hệ thống hợp lệ theo đặc tả Philips I²S (1986): Master chỉ định nghĩa **ai nắm quyền phát `BCLK` và `WS`**, hoàn toàn độc lập với ai là Transmitter và ai là Receiver.* [1]

> **Chốt phạm vi thực hành cho phần còn lại của chương:** Bạn **không** cần tự làm phức tạp mạch bằng sơ đồ 3 thiết bị trừ khi thiết kế hệ thống âm thanh chuyên biệt có mạch tạo clock trung tâm. Trong đa số ứng dụng ESP32 thực tế và toàn bộ các ví dụ từ mục `16.4` trở đi, ta chỉ cần **mô hình 1 và 2** (2 thiết bị gọn gàng: ESP32 làm Master nối DAC/Micro, hoặc 2 ESP32 Master–Slave). Mô hình 3 chỉ giúp bạn nắm chắc nguyên lý gốc để không bao giờ bối rối khi đọc schematic thực tế.

### Các đại lượng cốt lõi và công thức tính nhịp I²S

Mọi dòng mẫu I²S đều được xác định hoàn toàn bởi **bốn thông số** (cũng chính là bốn tham số bạn truyền vào `i2s.begin()`):

- **Tần số lấy mẫu (*Sample Rate*, $f_s$, đơn vị `Hz`):** số khung mẫu (cặp Trái–Phải) mỗi giây. Các mốc phổ biến ngoài đời: `8 000 Hz` (điện thoại), **`16 000 Hz`** (giọng nói / nhận dạng lệnh — gọn nhẹ, ta dùng làm chuẩn cho các ví dụ trong chương), `44 100 Hz` (đĩa CD), `48 000 Hz` (video/âm thanh số hiện đại).
- **Độ sâu bit (*Bit Depth / Data Bit Width*):** số bit biểu diễn một mẫu số có dấu (bù hai, *signed two's complement*). Phổ biến nhất là **`16 bit`** (`int16_t`, từ `-32 768` đến `+32 767`, `65 536` bậc) và **`32 bit`** (`int32_t`, thường dùng để đựng dữ liệu 24-bit từ micro MEMS).
- **Chế độ khe (*Slot Mode* — Mono / Stereo):** một chu kỳ `WS` trên dây I²S tiêu chuẩn luôn gồm **2 khe** (*slot*: Trái và Phải) tạo thành **1 khung (*frame*)**. Ở chế độ **Stereo** (`2` kênh), mảng dữ liệu chứa xen kẽ hai kênh độc lập `[L0, R0, L1, R1, ...]`; ở chế độ **Mono** (`1` kênh), bạn chỉ xử lý một dòng mẫu duy nhất trên khe được chọn (`LEFT` hoặc `RIGHT`).
- **Tần số xung nhịp bit (`BCLK`) và băng thông byte/giây:**

$$\text{BCLK} = f_s \times \text{bits\_per\_slot} \times 2$$

$$\text{Bytes/s} = f_s \times \text{num\_channels} \times \frac{\text{bits\_per\_sample}}{8}$$

Áp dụng ngay hai con số thực tế để hình dung gánh nặng bộ nhớ và tốc độ dây:

| Cấu hình dòng mẫu | Tần số `WS` | Tần số `BCLK` | Kích thước 1 Frame (RAM) | Băng thông dữ liệu | 128 Frame dài bao lâu? |
|---|---:|---:|---:|---:|---:|
| **`16 kHz · 16-bit · Stereo`** *(chuẩn ví dụ)* | `16 kHz` | **`512 kHz`** | `4 byte` (`2 × int16_t`) | **`64 000 byte/s`** (`~62,5 KiB/s`) | `512 byte` = **`8,0 ms`** |
| `16 kHz · 32-bit · Mono` *(micro INMP441)* | `16 kHz` | `1,024 MHz` | `4 byte` (`1 × int32_t`) | `64 000 byte/s` | `512 byte` = `8,0 ms` |
| `44,1 kHz · 16-bit · Stereo` *(chuẩn CD)* | `44,1 kHz` | `1,4112 MHz` | `4 byte` (`2 × int16_t`) | `176 400 byte/s` (`~172 KiB/s`) | `512 byte` = `2,9 ms` |

### Dạng sóng chuẩn Philips I²S và ba định dạng thường gặp

Khi soi đường dây I²S trên máy phân tích logic, có **hai quy tắc vàng** của chuẩn **Philips I²S** (chuẩn mặc định của `I2S_MODE_STD` trong `<ESP_I2S.h>`) mà bạn phải nhận ra ngay ở Hình `16.7`: [1, 2, 5]

1. **Bit đầu tiên (`MSB`) luôn xuất hiện TRỄ ĐÚNG 1 CHU KỲ `BCLK` sau cạnh đổi của `WS`:** khi `WS` hạ xuống `LOW` báo hiệu bắt đầu kênh Trái, bit đang nằm trên dây ở xung `BCLK` đó thực ra vẫn là bit cuối (`LSB`) của kênh Phải vừa kết thúc! Phải sang xung `BCLK` tiếp theo, bit dấu (`MSB`) của kênh Trái mới lên dây. Thiết kế "lùi 1 nhịp" này giúp phần cứng thu có trọn vẹn 1 chu kỳ để chốt xong mẫu cũ và chuẩn bị thanh ghi nhận mẫu mới mà không cần logic đồng bộ phức tạp.
2. **Bit trọng số cao nhất (`MSB`) luôn đi trước:** trên dây, bên phát đổi bit tại **cạnh xuống (`↓`)** của `BCLK`, còn bên thu lấy mẫu đọc bit tại **cạnh lên (`↑`)** của `BCLK`. Vì `MSB` đi trước, một bộ phát `16 bit` và một chip DAC `24 bit` vẫn có thể nói chuyện trực tiếp với nhau: sau khi truyền xong 16 bit, đường dây giữ `0` ở 8 xung còn lại — chip DAC chỉ mất phần lẻ siêu nhỏ ở đuôi mà biên độ và pha âm thanh vẫn chính xác hoàn toàn!

![Giải phẫu dạng sóng chuẩn Philips I2S minh họa độ trễ 1 xung BCLK sau cạnh WS và thứ tự MSB đi trước](images/16-07-i2s-philips-waveform.svg)

*Hình 16.7 — Dạng sóng chuẩn **Philips I²S**. Chú ý hai vùng tô vàng ở đầu mỗi nửa chu kỳ `WS`: dữ liệu kênh mới luôn khởi đầu trễ đúng 1 chu kỳ `BCLK` sau cạnh chuyển `WS`.*

Bên cạnh **Philips**, khi đọc datasheet của các chip DAC/ADC công nghiệp hay DSP, bạn còn có thể gặp hai biến thể anh em là **MSB-justified (*Left-justified*)** (bỏ khoảng trễ 1 `BCLK`, `MSB` ra ngay tại cạnh `WS`) và **PCM Short** (`WS` rút gọn thành một xung nhọn rộng đúng 1 chu kỳ `BCLK` báo đầu khung — chú ý tách biệt tên gọi định dạng khung `PCM Short` này với khái niệm *dữ liệu PCM* ở mục `16.1`). Hình `16.8` đặt ba định dạng cạnh nhau cùng cách các phần tử `int16_t` trong mảng RAM ánh xạ xen kẽ ra khe Trái/Phải trên dây:

![So sánh ba định dạng Philips, MSB-justified, PCM Short và bố cục mảng mẫu stereo trong bộ nhớ RAM](images/16-08-i2s-three-formats-compare.svg)

*Hình 16.8 — Ba biến thể định dạng I²S chuẩn (trên) và cách mảng `int16_t buf[]` ánh xạ xen kẽ `[L0, R0, L1, R1, ...]` ra đường dây (dưới). Nếu một bên phát Philips còn bên kia đọc theo MSB-justified, toàn bộ mẫu bị dịch lệch 1 bit (mất bit dấu, âm thanh vỡ thành tiếng rè chói tai).*

> **Ranh giới API:** Lớp `<ESP_I2S.h>` của `arduino-esp32 3.3.12` cố định `I2S_MODE_STD` ở chuẩn **Philips** (`I2S_STD_PHILIP_SLOT_DEFAULT_CONFIG`) — khớp với đại đa số module phổ thông (`MAX98357A`, `PCM5102A`, `INMP441`, `ES8311` ở chế độ chuẩn). Chỉ khi gặp một IC đặc thù bắt buộc *MSB-justified* hoặc *PCM Short*, bạn mới cần xuống trực tiếp `driver/i2s_std.h` của ESP-IDF. [3, 5]

---

## 16.3. Phần cứng I²S & đường ống DMA trên bốn board ESP32

### So sánh ba họ chip: Classic (`HW v1`) vs S3 & C3 (`HW v2`)

Tất cả bốn board mục tiêu của cuốn sách đều có ngoại vi I²S phần cứng, nhưng giữa **ESP32 Classic** (thế hệ silicon I²S đời đầu `SOC_I2S_HW_VERSION_1`) với **ESP32-S3** và **ESP32-C3** (thế hệ mới `SOC_I2S_HW_VERSION_2`) có bốn khác biệt thực tế ảnh hưởng trực tiếp đến thiết kế mạch và code: [4, 5]

| Khía cạnh phần cứng | ESP32 Classic (`HW v1`) | ESP32-S3 DevKit & Mini (`HW v2`) | ESP32-C3 SuperMini (`HW v2`) |
|---|---|---|---|
| **Số bộ I²S (`SOC_I2S_NUM`)** | `2` (`I2S_NUM_0`, `I2S_NUM_1`) | `2` (`I2S_NUM_0`, `I2S_NUM_1`) | **`1` duy nhất (`I2S_NUM_0`)** |
| **Chế độ Full-duplex TX + RX** | Có, nhưng TX và RX cùng bộ **bắt buộc chung clock & cấu hình** | Có full-duplex, hoặc tách TX/RX chạy độc lập | Có full-duplex, hoặc tách TX/RX chạy độc lập |
| **Chân `MCLK` (tùy chọn)** | **Khóa cứng vào `GPIO0`, `GPIO1` hoặc `GPIO3`** (đụng nút `BOOT` / `UART0`!) | Định tuyến qua GPIO Matrix ra bất kỳ GPIO sạch nào | Định tuyến qua GPIO Matrix ra bất kỳ GPIO sạch nào |
| **Nguồn clock** | Có **APLL** độ chính xác cao + `PLL_160M` | `XTAL` + `PLL_160M` | `XTAL` + `PLL_160M` |
| **Chế độ Mono 8/16-bit** | FIFO phần cứng có lỗi tráo cặp mẫu → `<ESP_I2S.h>` tự chạy Stereo rồi lọc Mono bằng phần mềm (tốn thêm buffer heap tạm ở RX) | Hỗ trợ trực tiếp ở phần cứng | Hỗ trợ trực tiếp ở phần cứng |
| **Mở rộng `TDM` / `PDM`** | Không có TDM · PDM chỉ có trên `I2S0` (16-bit) | Có TDM · PDM trên `I2S0` (tới 4 dây `DIN`) | Có TDM · PDM trên `I2S0` (1 dây `DIN`) |

> **Chú ý cho ESP32 Classic về `MCLK`:** Nếu sau này bạn ghép một audio codec yêu cầu `MCLK` với ESP32 Classic, việc xuất `MCLK` ra `GPIO0` có thể ảnh hưởng nút `BOOT` lúc khởi động (Chương 01), còn xuất ra `GPIO1`/`GPIO3` sẽ mất cổng `Serial` debug (`UART0`). Với những thiết kế cần `MCLK` sạch, **ESP32-S3** hoặc **ESP32-C3** thoải mái hơn hẳn; còn với Classic, giải pháp gọn nhất là dùng các DAC/micro không cần `MCLK` như `MAX98357A`, `PCM5102A` và `INMP441`. [5]

### Bộ chân sạch cho bốn board mục tiêu (khớp Chương 02)

Khác với I²C hay SPI, **I²S trên ESP32 không có bộ chân mặc định cố định** — mọi chân `BCLK`, `WS`, `DOUT`, `DIN` đều định tuyến linh hoạt qua **GPIO Matrix**. Ta chọn thống nhất một bộ 4 chân sạch nằm trọn trên header chính của từng board (tránh hoàn toàn chân *input-only* `GPIO34–39` của Classic cho các đường xuất clock/data, tránh strapping, tránh Octal PSRAM `GPIO35–37` của S3 N16R8, và tránh các pad mặt sau của S3 SuperMini):

![Khả năng ngoại vi I2S trên ba họ chip và bộ bốn chân sạch đề xuất cho bốn board ESP32 mục tiêu](images/16-09-esp32-i2s-4board-pins.svg)

*Hình 16.9 — Bản đồ khả năng phần cứng I²S của ba họ SoC và bộ 4 chân sạch dùng xuyên suốt Chương 16 (đối chiếu trực tiếp pinout tại Chương 02).*

| Board mục tiêu (Chương 02) | `BCLK` | `WS` (`LRCLK`) | `DOUT` | `DIN` | Ghi chú xung đột khi ghép thêm bus khác |
|---|---:|---:|---:|---:|---|
| **ESP32 Classic 30P** | `26` | `25` | `27` | `33` | 4 chân liền cụm cạnh trái; giữ trống I²C (`21/22`) và SPI (`18/19/23/5`). Trùng `DAC1/DAC2` (`25/26`) nếu đồng thời dùng DAC nội. |
| **ESP32-S3 DevKit N16R8** | `4` | `5` | `6` | `7` | Giữ trống I²C (`8/9`), SPI (`10–13`), USB (`19/20`), PSRAM (`35–37`). |
| **ESP32-S3 SuperMini N4R2** | `4` | `5` | `6` | `7` | Giống hệt S3 DevKit; cả 4 chân đều nằm trên header mặt trước. |
| **ESP32-C3 SuperMini** | `4` | `5` | `6` | `7` | Giống hệt hai board S3; tránh strapping/LED (`2/8/9`) và `UART0` (`20/21`). Nếu ghép đồng thời I²C thay thế (`5/6`) hoặc SPI (`4–7`), dời I²S sang `0/1/3/10`. |

### DMA không thuộc riêng về I²S — cơ chế truy cập RAM dùng chung của hệ thống

Trước khi mổ xẻ bộ đệm của I²S, cần tách bạch một điều quan trọng cho toàn bộ phần còn lại của cuốn sách: **DMA (*Direct Memory Access*) KHÔNG phải là một phần của chuẩn I²S.** Ở Chương 04 (mục `PSRAM và DMA`), ta mới nhắc qua rằng DMA cho phép phần cứng chuyển dữ liệu trực tiếp với bộ nhớ mà không cần CPU sao chép từng byte và các **DMA descriptor** bắt buộc nằm trong **SRAM nội**. Trong thực tế kiến trúc vi điều khiển, DMA là **một cơ chế truy cập RAM dùng chung của cả hệ thống**:

- Bất kỳ ngoại vi nào cần đẩy/thu luồng dữ liệu lớn đều có thể dùng DMA: **I²S** (chương này), **ADC Continuous** (Chương 7.1), **SPI tốc độ cao** (mục `15.7`), **UART**, **USB OTG** (Chương 17), **LCD/Camera**, hay các khối tăng tốc mã hóa AES/SHA — thậm chí về mặt nguyên lý phần cứng, một **mạch phần cứng tự chế / ngoại vi tùy biến** cũng có thể kết nối trực tiếp vào bộ điều khiển DMA miễn nó tuân thủ đúng giao thức bắt tay yêu cầu/xác nhận dữ liệu (*request/acknowledge*) theo datasheet bus của hệ thống.
- Trên họ ESP32, **ESP32 Classic** bố trí các kênh DMA gắn riêng theo từng ngoại vi, còn trên các thế hệ mới hơn như **ESP32-S3 và ESP32-C3**, Espressif gom lại thành một khối **GDMA (*General DMA*)** dùng chung để cấp phát kênh linh hoạt cho nhiều ngoại vi khác nhau. [4, 5]

I²S chỉ là một trong những "khách hàng" phụ thuộc nặng nhất vào DMA bởi tính chất dòng mẫu thời gian thực. Khi bạn gọi `i2s.begin()` trong `arduino-esp32 3.3.12`, thư viện tự xin cấp phát từ bộ điều khiển DMA một danh sách vòng gồm **`6` DMA descriptor** cho mỗi chiều (TX hoặc RX), mỗi descriptor giữ **`240` frame**, và bật sẵn cờ **`auto_clear = true`** (Hình `16.10`). [3]

Hãy tính nhanh dung lượng đường ống này ở cấu hình ví dụ `16 kHz`, `16-bit Stereo` (`4 byte/frame`):

- **1 DMA descriptor** = `240 frame × 4 byte` = **`960 byte`**, chứa được **`15 ms`** âm thanh.
- **Tổng 6 DMA descriptor** = `6 × 960 byte` = **`5 760 byte`**, tương đương một vùng đệm an toàn dài **`90 ms`**.

![Kiến trúc DMA dùng chung của hệ thống và phóng to bộ đệm vòng 6 descriptor nhân 240 frame của I2SClass](images/16-10-i2s-dma-ring-buffer.svg)

*Hình 16.10 — (A) DMA/GDMA là cơ chế truy cập RAM chung phục vụ nhiều ngoại vi khác nhau (I²S, SPI, ADC, UART, USB OTG…), không thuộc riêng về I²S. (B) Phóng to danh sách vòng `6 descriptor × 240 frame` (`90 ms` @ `16 kHz Stereo`) mà `I2SClass` thiết lập trong SRAM nội.*

### Underrun và Overrun: lấy mốc nào làm chuẩn — và có TX Overrun hay RX Underrun không?

Khi làm việc với bất kỳ bộ đệm vòng thời gian thực nào (không chỉ I²S mà cả UART, ADC Continuous hay mạng ở các chương sau), bạn sẽ liên tục gặp hai thuật ngữ **Underrun** và **Overrun**. Rất nhiều người học nhầm lẫn hai khái niệm này vì cố lấy *"CPU nhanh hay chậm"* làm mốc trực tiếp. Cách hiểu chuẩn xác và bất biến nhất là **lấy mực dữ liệu sẵn có trong bộ đệm (`0%` cạn vs `100%` tràn) làm mốc**, dựa trên cuộc đua tốc độ giữa **Bên sản xuất (*Producer* — bên bơm vào đệm)** và **Bên tiêu thụ (*Consumer* — bên rút ra khỏi đệm)**:

- **Underrun (*đói dữ liệu* — mực đệm tụt về `0%`):** xảy ra khi **Consumer chạy nhanh hơn Producer** → bên tiêu thụ tới lấy dữ liệu thì bộ đệm đã trống rỗng.
- **Overrun (*tràn dữ liệu* — mực đệm chạm trần `100%`):** xảy ra khi **Producer chạy nhanh hơn Consumer** → bên sản xuất đẩy thêm dữ liệu mới tới nhưng bộ đệm đã chật kín không còn chỗ chứa.

Đặt quy tắc đó lên cả hai chiều **Phát (TX)** và **Thu (RX)** của I²S, bạn sẽ thấy ngay bức tranh `2 × 2` trọn vẹn — giải đáp luôn hai câu hỏi ngược chiều: *"có Overrun khi phát không?"* và *"có Underrun khi thu không?"* (Hình `16.11`):

![Hệ quy chiếu Producer–Consumer và ma trận 2 nhân 2 Underrun và Overrun ở cả hai chiều TX và RX](images/16-11-underrun-overrun-matrix.svg)

*Hình 16.11 — Ma trận `2 × 2` giải phẫu Underrun và Overrun. Cột trái (CPU chậm hơn dòng mẫu) là hai lỗi phổ biến nhất trên I²S; cột phải (CPU nhanh hơn dòng mẫu) cho thấy cách `i2s.write()` / `i2s.readBytes()` chặn tự nhiên (*blocking*) để ngăn lỗi, cùng trường hợp mà TX Overrun hoặc RX Underrun vẫn xảy ra ngoài đời thực.*

1. **Khi CPU CHẬM hơn dòng mẫu (2 lỗi thực tế cần tránh trên I²S):**
   - **TX Underrun (Phát bị đói, đệm → `0%`):** Ở chiều phát, CPU là Producer còn phần cứng I²S là Consumer. Nếu `loop()` bị kẹt lâu hơn `90 ms` (vd. `delay(120)` hay tác vụ mạng blocking), I²S rút cạn sạch cả 6 descriptor. Nhờ `auto_clear = true`, DMA tự phát toàn `0` (im lặng) thay vì lặp lại mẫu cũ kêu rè — nhưng điểm gãy đột ngột xuống `0` vẫn tạo ra tiếng *"tạch / khựng"* rất rõ.
   - **RX Overrun (Thu bị tràn, đệm → `100%`):** Ở chiều thu, phần cứng I²S là Producer còn CPU là Consumer. Nếu `loop()` bận in log nặng quá `90 ms` không quay lại gọi `readBytes()`, 6 descriptor đầy ắp trong khi âm thanh thực ngoài đời không thể dừng lại chờ CPU → các mẫu bị rơi mất âm thầm (*dropped samples*), làm nhảy cóc sóng và sai phép đo tần số.
2. **Khi CPU NHANH hơn dòng mẫu (xảy ra liên tục vì CPU chạy 160–240 MHz!):**
   - **Có *TX Overrun* (phát bị tràn) không?** Với hàm blocking `i2s.write()` của `<ESP_I2S.h>` thì **KHÔNG** — ngay khi mực đệm chạm `100%`, driver kích hoạt áp suất ngược (*backpressure*) bắt CPU ngủ chờ tới khi DMA nhả chỗ trống. Tuy nhiên, **TX Overrun hoàn toàn CÓ thể xảy ra** nếu bạn tự dùng ring buffer không chặn (*non-blocking*) hoặc nối một luồng nguồn thời gian thực có đồng hồ nhanh hơn đồng hồ DAC (vd. âm thanh truyền từ mạng/USB lệch nhịp `+0,1%` so với thạch anh I²S) → kho đệm đầy tràn và buộc phải vứt bớt mẫu!
   - **Có *RX Underrun* (thu bị đói) không?** Với hàm blocking `i2s.readBytes()` thì **KHÔNG gây hỏng dữ liệu** — khi bộ đệm cạn `0%`, CPU chỉ ngủ chờ đủ khối (hoặc thoát ra với `ESP_ERR_TIMEOUT` nếu Master dừng clock). Ngược lại, **RX Underrun VẪN xảy ra** nếu bên đọc dùng chế độ non-blocking hoặc khi một đầu ra thời gian thực khác đòi lấy mẫu ngay nhưng phía thu chưa kịp bơm đủ → bên tiêu thụ nhận mảng rỗng hoặc phải tự chèn mẫu `0`.

Hình `16.12` trực quan hóa đường lên xuống của mực đệm DMA (`0 → 6 descriptor`) theo thời gian cho ba kịch bản quen thuộc nhất khi lập trình I²S:

![Biểu đồ mực đệm DMA theo trục thời gian so sánh trạng thái ổn định, TX Underrun và RX Overrun](images/16-12-dma-buffer-level-timeseries.svg)

*Hình 16.12 — Theo dõi mực đệm DMA (`0..6 descriptor`): (1) Nhịp khỏe mạnh dao động đều trong vùng an toàn; (2) **TX Underrun** khi CPU bị chặn quá `90 ms` làm mực đệm chạm đáy `0`; (3) **RX Overrun** khi CPU đọc trễ làm mực đệm chạm trần `6` và làm rơi mẫu.*

---

## 16.4. Lập trình I²S với `<ESP_I2S.h>` (`arduino-esp32 3.3.12`)

Trong phiên bản khóa chuẩn `arduino-esp32 3.3.12`, bạn **không** dùng thư viện `driver/i2s.h` cũ kỹ của kỷ nguyên 2.x nữa (đã bị loại bỏ/thay thế ở ESP-IDF 5.x), mà dùng thẳng lớp **`I2SClass`** trong **`#include <ESP_I2S.h>`** đi kèm sẵn trong core (không cần cài thêm thư viện ngoài trong `platformio.ini`). [2, 3]

### Quy trình chuẩn 4 bước

```cpp
// API snippet — Khung khởi tạo và vòng lặp đọc/ghi chuẩn của <ESP_I2S.h>
#include <Arduino.h>
#include <ESP_I2S.h>

I2SClass i2s;  // Không có đối tượng toàn cục sẵn; mặc định chọn I2S_NUM_AUTO

void setup() {
  // Bước 1: Gắn chân TRƯỚC khi gọi begin() (truyền -1 cho chân không dùng)
  i2s.setPins(26, 25, 27, -1, -1);  // bclk, ws, dout, din, mclk

  // Bước 2: Mở kênh I²S và bật DMA (chuẩn Philips, 16 kHz, 16-bit, Stereo, Master)
  if (!i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_16BIT,
                 I2S_SLOT_MODE_STEREO, -1, I2S_ROLE_MASTER)) {
    // Khởi tạo thất bại — kiểm tra i2s.lastError()
    return;
  }

  // Bước 3 (tùy chọn): Đặt hạn chờ timeout (ms) cho write() và readBytes()
  i2s.setTimeout(500);
}

// Trong loop(): đọc/ghi theo mảng khối (int16_t / int32_t), không đọc từng byte lẻ.
// Khi xong hẳn hoặc trước khi đổi chân: gọi Bước 4 -> i2s.end();
```

### Hành vi thực thi của `write()` và `readBytes()`: khi sang dòng kế tiếp, việc gì đã xong?

Để điều khiển được dòng thời gian thực mà không gặp lỗi ngầm, hãy nhìn rõ điều gì xảy ra bên trong `ESP_I2S.cpp` mỗi khi bạn gọi hai hàm truyền dữ liệu chính: [3, 5]

![Chuỗi thời gian thực thi blocking của i2s.write() và i2s.readBytes() theo hàng đợi DMA và timeout](images/16-13-i2s-api-blocking-timeline.svg)

*Hình 16.13 — Trả lời câu hỏi *"khi chạy sang dòng code kế tiếp, DMA đã làm xong chưa?"*: `write()` chỉ bảo đảm mẫu đã vào **hàng đợi DMA** (và tự hãm tốc độ CPU khi DMA đầy), còn `readBytes()` chặn chờ cho tới khi gom đủ đúng số byte yêu cầu hoặc hết `_timeout`.*

1. **`size_t i2s.write(const void *buf, size_t size)` — Chép vào DMA & tự điều tốc CPU:**
   - Khi mới khởi động, 6 descriptor DMA còn trống nên những lượt `write()` đầu tiên **chép xong là trả về gần như tức thì** — lúc đó dữ liệu mới nằm trong RAM của DMA, **chưa rời khỏi chân `DOUT`**.
   - Khi DMA đã đầy cả 6 descriptor, lượt `write()` kế tiếp sẽ **chặn (*block*)** (nhường CPU cho FreeRTOS ở nền, không bận vòng lặp `while`) cho đến khi phần cứng phát xong một khoảng trống đủ chứa khối mới, rồi mới chép và trả về. Nhờ cơ chế áp suất ngược (*backpressure*) tự nhiên này, bạn **không cần (và không nên!) tự viết `delay()` hay `micros()` để canh nhịp trong `loop()`** — chính `i2s.write()` sẽ tự giữ vòng lặp chạy đều tăm tắp đúng bằng nhịp `sample_rate`!
2. **`size_t i2s.readBytes(char *buf, size_t size)` — Chặn gom đủ khối hoặc trả `0` khi timeout:**
   - Hàm gọi `i2s_channel_read()` lặp lại cho tới khi điền đủ đúng `size` byte vào `buf`.
   - Nếu đang ở chế độ `I2S_ROLE_SLAVE` mà Master ngừng phát xung `BCLK`/`WS`, hàm sẽ chờ hết `_timeout` (mặc định **`1000 ms`**, chỉnh qua `i2s.setTimeout(ms)`), thoát ra với **giá trị trả về bằng `0`** và đặt `i2s.lastError() == ESP_ERR_TIMEOUT`.

### Bốn "cạm bẫy âm thầm" khi đối chiếu trực tiếp `ESP_I2S.cpp` (`3.3.12`)

Vì `I2SClass` kế thừa lớp `Stream` quen thuộc của Arduino, rất nhiều lập trình viên vô tình áp thói quen của `Serial` sang `I2SClass` và dính ngay các lỗi cực kỳ khó tìm. Soi trực tiếp mã nguồn `ESP_I2S.cpp` của `arduino-esp32 3.3.12` cho thấy bốn điểm bắt buộc phải biết: [3]

![Bốn cạm bẫy âm thầm trong mã nguồn ESP_I2S.cpp của arduino-esp32 3.3.12](images/16-14-i2s-api-traps.svg)

*Hình 16.14 — Bốn bẫy hành vi thực tế trong `ESP_I2S.cpp` (`3.3.12`). Luôn đọc/ghi theo khối `int16_t`/`int32_t`, bỏ qua `available()`, tránh `24-bit` trực tiếp và luôn kiểm tra `got == sizeof(buf)`.*

1. **`i2s.available()` là hàm giả:** trong `ESP_I2S.cpp`, `available()` hoàn toàn không kiểm tra DMA có bao nhiêu byte đang chờ — nó chỉ trả cứng hằng số **`1920`** (`I2S_READ_CHUNK_SIZE`) nếu kênh RX đang mở, hoặc `-1` nếu chưa mở RX! Đừng bao giờ viết `while (i2s.available()) { ... }` như với `Serial` vì vòng lặp đó sẽ quay vô tận.
2. **`i2s.write(uint8_t)` và `i2s.read()` từng byte lẻ bị lỗi hoặc bị bỏ qua âm thầm:** ở chế độ `16 bit` hoặc `32 bit`, nếu bạn gọi `write()` với số byte nhỏ hơn độ rộng 1 mẫu (`< 2 byte` hoặc `< 4 byte`), `ESP_I2S.cpp` ghi log cảnh báo, **âm thầm trả `0` và đặt `last_error = ESP_OK`**. Luôn đọc và ghi theo mảng khối `int16_t` hoặc `int32_t`.
3. **`I2S_DATA_BIT_WIDTH_24BIT` bị sai tần số vì `MCLK = 256×`:** macro mặc định trong `ESP_I2S.cpp` khóa cứng bội số `mclk_multiple = I2S_MCLK_MULTIPLE_256`. Vì `256` không chia hết cho `3`, dùng `24-bit` trực tiếp sẽ làm `BCLK`/`WS` sai lệch so với `sample_rate` yêu cầu (chế độ 24-bit đòi hỏi `384×`). [2, 3, 5] Giải pháp chuẩn và sạch nhất trong `<ESP_I2S.h>` là dùng **`I2S_DATA_BIT_WIDTH_16BIT`** (cho âm thanh gọn nhẹ) hoặc **`I2S_DATA_BIT_WIDTH_32BIT`** (cho các micro/DAC 24-bit như `INMP441`, căn trái trong khe 32-bit rồi dịch bit).
4. **Cẩn thận khi đổi chân hoặc gọi `begin()` mà quên `setPins()`:** mọi chân trong constructor `I2SClass` khởi tạo bằng `-1`. Nếu gọi `begin()` trước `setPins()`, cả `tx_chan` lẫn `rx_chan` đều bằng `NULL` (hàm vẫn trả `true` một cách đánh lừa nhưng mọi thao tác đọc/ghi sau đó đều thất bại!). Muốn đổi sang bộ chân khác, hãy gọi `i2s.end()` trước, rồi `setPins()` và `begin()` lại. *(Ngoài ra, một chi tiết nhỏ sai trong tài liệu `i2s.rst` của `3.3.12`: tài liệu ghi `void end()`, nhưng mã nguồn `ESP_I2S.h` thực tế trả về **`bool end()`**.)* [2, 3]

---

## 16.5. Ví dụ 1 (1 board, 1 dây nối): Full-Duplex Loopback & hai snippet âm thanh thực tế

Giống bài tự kiểm vòng lặp ở Chương 13 (UART) và Chương 15 (SPI), bạn **không cần mua thêm bất kỳ module âm thanh nào** để kiểm chứng trọn vẹn ngoại vi I²S và đường ống DMA ngay trên một chiếc ESP32 duy nhất.

### Chuẩn bị phần cứng (Ví dụ 1)

Chọn đúng cấu hình board trong `platformio.ini` tại **Chương 02**. Dùng **đúng một sợi dây cắm** nối thẳng chân **`DOUT`** sang chân **`DIN`** trên cùng board (Hình `16.15A`):

- **ESP32 Classic 30P:** nối **`GPIO27` (`DOUT`) ↔ `GPIO33` (`DIN`)** (`BCLK = 26`, `WS = 25` để trống, bộ I²S tự dùng chung nội bộ cho cả TX và RX).
- **ESP32-S3 DevKit N16R8 / S3 SuperMini N4R2 / C3 SuperMini:** nối **`GPIO6` (`DOUT`) ↔ `GPIO7` (`DIN`)** (`BCLK = 4`, `WS = 5`).

![Sơ đồ nối dây Ví dụ 1 Full-Duplex Loopback một board và hai module thực tế MAX98357A cùng INMP441](images/16-15-loopback-and-modules-wiring.svg)

*Hình 16.15 — (A) Mạch tự kiểm Loopback 1 dây `DOUT → DIN` cho Ví dụ 1. (B) và (C) Sơ đồ đấu nối nhanh hai module I²S phổ biến ngoài đời (`MAX98357A` và `INMP441`) dùng chung đúng bộ chân sạch đó cho hai Reusable Snippet ngay bên dưới.*

### Chương trình hoàn chỉnh — Ví dụ 1: Full-Duplex Loopback & đo tách kênh Trái/Phải

Chương trình chạy ở **`16 000 Hz`, `16-bit Stereo`**, sử dụng bảng tra sóng sin `32` điểm (kế thừa trực tiếp ý tưởng `SINE_LUT[32]` từ Chương 09 và kết quả benchmark tránh gọi `sinf()` liên tục ở Chương 10):

- **Kênh Trái (`WS = 0`):** bước tiến `+1` mẫu/chu kỳ → `16 000 / 32` = **`500 Hz`**, biên độ đỉnh **`12 000`**.
- **Kênh Phải (`WS = 1`):** bước tiến `+2` mẫu/chu kỳ → `16 000 / 16` = **`1000 Hz`**, biên độ đỉnh **`6 000`**.

Mỗi lượt `loop()`, CPU đẩy một khối nhỏ **`128` frame** (`512 byte` = `8 ms`, nhỏ hơn 1 descriptor DMA `960 byte`) qua `write()`, rồi đọc ngay `128` frame từ `DIN` qua `readBytes()`. Sau mỗi `64` khối (`8 192` frame ≈ `0,512 s`), chương trình báo cáo biên độ đỉnh và tần số ước lượng (đếm số lần sóng vượt lên qua vùng trễ *Schmitt trigger* `[-500, +500]` để chống nhiễu quanh điểm `0`) của riêng từng kênh Trái và Phải.

```cpp
// Complete example — Chương 16, Ví dụ 1: I2S Full-Duplex Loopback (1 board, 1 dây DOUT -> DIN)
// Dùng cấu hình platformio.ini tương ứng cho board của bạn tại Chương 02.
#include <Arduino.h>
#include <ESP_I2S.h>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdlib>

// Bộ chân sạch khớp Chương 02 và Hình 16.9
#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr int8_t I2S_BCLK = 26;
constexpr int8_t I2S_WS   = 25;
constexpr int8_t I2S_DOUT = 27;
constexpr int8_t I2S_DIN  = 33;
#elif defined(CONFIG_IDF_TARGET_ESP32S3) || defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr int8_t I2S_BCLK = 4;
constexpr int8_t I2S_WS   = 5;
constexpr int8_t I2S_DOUT = 6;
constexpr int8_t I2S_DIN  = 7;
#else
#error "Board muc tieu khong nam trong 4 board tham chieu cua Volume I"
#endif

constexpr uint32_t SAMPLE_RATE  = 16000;
constexpr size_t   CHUNK_FRAMES = 128;              // 128 frame = 8 ms @ 16 kHz
constexpr size_t   CHUNK_SAMPS  = CHUNK_FRAMES * 2; // Stereo: [L, R, L, R, ...]
constexpr size_t   LUT_SIZE     = 32;               // 16000 / 32 = 500 Hz
constexpr size_t   REPORT_CHUNKS = 64;              // 64 * 128 = 8192 frame (~0.512 s)
constexpr float    PI_F         = 3.14159265f;

// Bộ đo biên độ đỉnh và tần số cho một kênh (dùng ngưỡng trễ tránh đếm nhầm nhiễu quanh 0)
struct ChannelMeter {
  int16_t  peak      = 0;
  uint32_t crossings = 0;
  bool     armed     = false;

  void feed(int16_t s) {
    int32_t mag = (s < 0) ? -static_cast<int32_t>(s) : static_cast<int32_t>(s);
    if (mag > peak) {
      peak = static_cast<int16_t>(mag);
    }
    if (s <= -500) {
      armed = true;
    } else if (armed && s >= 500) {
      crossings++;
      armed = false;
    }
  }

  void reset() {
    peak = 0;
    crossings = 0;
  }
};

I2SClass i2s;
int16_t  sineLutL[LUT_SIZE];
int16_t  sineLutR[LUT_SIZE];
int16_t  txBuf[CHUNK_SAMPS];
int16_t  rxBuf[CHUNK_SAMPS];

uint32_t     phaseIdx = 0;
size_t       chunkCount = 0;
ChannelMeter meterL;
ChannelMeter meterR;

void buildSineTables() {
  for (size_t i = 0; i < LUT_SIZE; ++i) {
    float angle = (2.0f * PI_F * static_cast<float>(i)) / static_cast<float>(LUT_SIZE);
    float s = sinf(angle);
    sineLutL[i] = static_cast<int16_t>(s * 12000.0f);  // Kênh Trái: đỉnh ~12000
    sineLutR[i] = static_cast<int16_t>(s * 6000.0f);   // Kênh Phải: đỉnh ~6000
  }
}

void setup() {
  Serial.begin(115200);
  delay(400);
  Serial.println("\n=== Chuong 16 - Vi du 1: I2S Full-Duplex Loopback ===");
  Serial.printf("Noi 1 day: GPIO%d (DOUT) -> GPIO%d (DIN)\n",
                static_cast<int>(I2S_DOUT), static_cast<int>(I2S_DIN));

  buildSineTables();

  // Bước 1: Gắn cả DOUT và DIN để tự mở chế độ Full-Duplex trên cùng 1 bộ I²S
  i2s.setPins(I2S_BCLK, I2S_WS, I2S_DOUT, I2S_DIN, -1);

  // Bước 2: Khởi tạo chuẩn Philips, 16 kHz, 16-bit Stereo, Master
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT,
                 I2S_SLOT_MODE_STEREO, -1, I2S_ROLE_MASTER)) {
    Serial.printf("Loi i2s.begin(), lastError=%d\n", i2s.lastError());
    while (true) {
      delay(1000);
    }
  }
  i2s.setTimeout(500);
  Serial.printf("I2S san sang tren port I2S_NUM_%d (16 kHz, 16-bit Stereo)\n",
                static_cast<int>(i2s.getPort()));
}

void loop() {
  // 1. Nạp 128 frame sóng sin liên tục pha: Trái = 500 Hz, Phải = 1000 Hz
  for (size_t f = 0; f < CHUNK_FRAMES; ++f) {
    txBuf[f * 2]     = sineLutL[phaseIdx % LUT_SIZE];
    txBuf[f * 2 + 1] = sineLutR[(phaseIdx * 2U) % LUT_SIZE];
    phaseIdx++;
  }

  // 2. Đẩy khối phát vào DMA TX và thu khối phản hồi từ DMA RX
  size_t sent = i2s.write(txBuf, sizeof(txBuf));
  size_t got  = i2s.readBytes(reinterpret_cast<char *>(rxBuf), sizeof(rxBuf));

  if (sent != sizeof(txBuf) || got != sizeof(rxBuf)) {
    Serial.printf("Canh bao: sent=%u/%u got=%u/%u err=%d\n",
                  static_cast<unsigned>(sent), static_cast<unsigned>(sizeof(txBuf)),
                  static_cast<unsigned>(got), static_cast<unsigned>(sizeof(rxBuf)),
                  i2s.lastError());
    return;
  }

  // 3. Tách kênh Trái (chỉ số chẵn) và Phải (chỉ số lẻ) để đo biên độ & tần số
  for (size_t f = 0; f < CHUNK_FRAMES; ++f) {
    meterL.feed(rxBuf[f * 2]);
    meterR.feed(rxBuf[f * 2 + 1]);
  }

  chunkCount++;
  if (chunkCount >= REPORT_CHUNKS) {
    uint32_t totalFrames = static_cast<uint32_t>(chunkCount * CHUNK_FRAMES);
    uint32_t freqL = (meterL.crossings * SAMPLE_RATE) / totalFrames;
    uint32_t freqR = (meterR.crossings * SAMPLE_RATE) / totalFrames;

    Serial.printf("RX | Left: peak=%5d, freq=%4u Hz | Right: peak=%5d, freq=%4u Hz\n",
                  static_cast<int>(meterL.peak), static_cast<unsigned>(freqL),
                  static_cast<int>(meterR.peak), static_cast<unsigned>(freqR));

    meterL.reset();
    meterR.reset();
    chunkCount = 0;
  }
}
```

**Quan sát thực nghiệm dự kiến:**

- Khi cắm dây `DOUT → DIN`, Serial Monitor in đều mỗi nửa giây:
  ```text
  RX | Left: peak=12000, freq= 500 Hz | Right: peak= 6000, freq=1000 Hz
  RX | Left: peak=12000, freq= 500 Hz | Right: peak= 6000, freq=1000 Hz
  ```
  (Báo cáo đầu tiên ngay lúc mới khởi động có thể có `freq` thấp hơn một chút vì vài frame đầu trong ống DMA RX còn chứa số `0` của giai đoạn khởi động — minh chứng trực quan cho **độ trễ đường ống DMA**!).
- Nếu bạn tháo dây `DOUT → DIN` và cắm tạm `DIN` xuống `GND`, cả hai cột `peak` và `freq` lập tức rơi về **`0`** (nếu để chân `DIN` thả nổi giữa không trung, chân số sẽ bắt nhiễu điện trường và hiện giá trị hỗn loạn — đúng bài học chân thả nổi ở Chương 06).

---

### Hai Reusable Snippet cho phần cứng âm thanh phổ biến ngoài đời

Nếu trên bàn làm việc của bạn có sẵn một module DAC/khuếch đại lớp D **`MAX98357A`** (hoặc DAC `PCM5102A`) hay một micro MEMS I²S **`INMP441`**, hai đoạn mã dùng lại ngắn gọn dưới đây giúp bạn ghép thẳng vào dự án mà không cần bất kỳ thư viện âm thanh bên thứ ba nào.

> **Cảnh báo an toàn phần cứng & thính giác trước khi nối loa/micro:**
> - **Với `MAX98357A`:** đây là mạch khuếch đại công suất lớp D lên tới `3,2 W` ở nguồn `5 V`. **Không bao giờ** phát sóng sin toàn dải (`amplitude = 32 767`) ngay lần đầu thử kẻo giật mình hoặc cháy loa mini `0,5 W` — luôn bắt đầu ở biên độ nhỏ (`2 000 – 6 000`). Ngoài ra, ngõ ra loa (`+`/`-`) là cầu H (*BTL*), tuyệt đối **không** nối bất kỳ cực loa nào xuống `GND`.
> - **Với `INMP441`:** điện áp nguồn tối đa chỉ là **`3,6 V`** — luôn cấp từ chân **`3V3`**, không cắm `5V`. Bắt buộc nối chân **`L/R`** xuống `GND` (khe Trái) hoặc `3V3` (khe Phải), không để thả nổi.

#### Reusable Snippet A — Phát âm thanh/nốt nhạc sạch không jitter ra DAC `MAX98357A` / `PCM5102A`

Khép lại trọn vẹn câu hỏi về phát sóng âm thanh không jitter đặt ra từ Chương 09 và Chương 11: nối 3 dây `BCLK`, `WS` (`LRC`), `DOUT` (`DIN` của module) cùng nguồn & `GND` theo Hình `16.15B` (với `PCM5102A`, nhớ nối chân `SCK` của module xuống `GND` để chip tự sinh `MCLK` nội bộ). [7] Hàm `playToneI2S()` tự tạo đoạn mở/tắt êm `5 ms` (*fade-in / fade-out*) để loa không bị kêu *"bụp"* ở đầu và cuối nốt:

```cpp
// Reusable snippet — Phát một nốt sóng sin Stereo 16-bit ra DAC I²S (MAX98357A / PCM5102A)
// Yêu cầu: đã gọi bus.setPins(BCLK, WS, DOUT, -1, -1) và
//          bus.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO).
void playToneI2S(I2SClass &bus, float freqHz, uint32_t durationMs, int16_t amplitude = 4000) {
  const uint32_t rate = bus.txSampleRate();
  if (rate == 0 || freqHz <= 0.0f) {
    return;
  }
  if (amplitude < 0) {
    amplitude = 0;
  } else if (amplitude > 8000) {
    amplitude = 8000;  // Giới hạn biên độ an toàn cho loa mini
  }

  constexpr size_t CHUNK = 128;
  int16_t buf[CHUNK * 2];
  const uint32_t totalFrames = (rate * durationMs) / 1000U;
  const uint32_t fadeFrames  = (rate * 5U) / 1000U;  // Êm 5 ms đầu/cuối tránh tiếng bụp
  const float phaseStep = (2.0f * 3.14159265f * freqHz) / static_cast<float>(rate);
  float phase = 0.0f;

  uint32_t done = 0;
  while (done < totalFrames) {
    size_t n = (totalFrames - done < CHUNK) ? static_cast<size_t>(totalFrames - done) : CHUNK;
    for (size_t i = 0; i < n; ++i) {
      uint32_t idx = done + static_cast<uint32_t>(i);
      float env = 1.0f;
      if (fadeFrames > 0) {
        if (idx < fadeFrames) {
          env = static_cast<float>(idx) / static_cast<float>(fadeFrames);
        } else if (idx + fadeFrames > totalFrames) {
          env = static_cast<float>(totalFrames - idx) / static_cast<float>(fadeFrames);
        }
      }
      int16_t s = static_cast<int16_t>(sinf(phase) * static_cast<float>(amplitude) * env);
      buf[i * 2]     = s;  // Kênh Trái
      buf[i * 2 + 1] = s;  // Kênh Phải
      phase += phaseStep;
      if (phase >= 6.28318530f) {
        phase -= 6.28318530f;
      }
    }
    bus.write(buf, n * 2 * sizeof(int16_t));
    done += static_cast<uint32_t>(n);
  }
}
```

#### Reusable Snippet B — Đọc mức âm lượng RMS từ micro MEMS `INMP441` (khung 32-bit)

Micro `INMP441` xuất mẫu âm thanh có dấu **24 bit** căn trái bên trong một **khe 32 bit** theo chuẩn Philips (8 bit thấp cuối cùng là `0`). Như đã phân tích ở mục `16.4`, thay vì chọn `24-bit` (dính bẫy `MCLK 256×`), cách chuẩn mực nhất là mở RX ở **`I2S_DATA_BIT_WIDTH_32BIT`**, **`I2S_SLOT_MODE_MONO`**, **`I2S_STD_SLOT_LEFT`** (khi nối `L/R → GND`), đọc thẳng vào mảng `int32_t` rồi dịch phải số học `raw >> 16` để lấy trọn 16 bit trọng số cao sạch dấu (Hình `16.16`): [3, 6]

![Bố cục từ 32-bit của micro INMP441 và phép dịch phải 16 bit lấy mẫu int16_t có dấu](images/16-16-inmp441-32bit-slot-shift.svg)

*Hình 16.16 — Giải phẫu một từ `int32_t` thu từ `INMP441`. Phép dịch phải `raw >> 16` không tốn thêm bộ đệm heap tạm như `I2S_RX_TRANSFORM_32_TO_16` mà vẫn giữ nguyên bit dấu âm/dương.*

```cpp
// Reusable snippet — Đọc mức âm lượng RMS (thang 16-bit) từ micro INMP441
// Yêu cầu: nối L/R -> GND (khe Trái), cấp nguồn 3V3, gọi:
//   mic.setPins(BCLK, WS, -1, DIN, -1);
//   mic.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_32BIT,
//             I2S_SLOT_MODE_MONO, I2S_STD_SLOT_LEFT);
float readInmp441Rms16(I2SClass &mic, int16_t *outPeak = nullptr) {
  constexpr size_t N = 128;  // 8 ms @ 16 kHz
  int32_t raw[N];
  if (mic.readBytes(reinterpret_cast<char *>(raw), sizeof(raw)) != sizeof(raw)) {
    return -1.0f;  // Lỗi hoặc timeout — kiểm tra mic.lastError()
  }

  // Bước 1: Dịch lấy 16 bit cao và tính trung bình DC (khử độ lệch DC nhẹ của INMP441)
  int16_t samples[N];
  int32_t sum = 0;
  for (size_t i = 0; i < N; ++i) {
    samples[i] = static_cast<int16_t>(raw[i] >> 16);
    sum += samples[i];
  }
  const int32_t mean = sum / static_cast<int32_t>(N);

  // Bước 2: Tính biên độ hiệu dụng (RMS) và đỉnh sau khi đã trừ DC offset
  uint64_t sumSq = 0;
  int16_t  peak  = 0;
  for (size_t i = 0; i < N; ++i) {
    int32_t ac = static_cast<int32_t>(samples[i]) - mean;
    int32_t mag = (ac < 0) ? -ac : ac;
    if (mag > peak) {
      peak = static_cast<int16_t>(mag);
    }
    sumSq += static_cast<uint64_t>(ac * ac);
  }
  if (outPeak != nullptr) {
    *outPeak = peak;
  }
  return sqrtf(static_cast<float>(sumSq) / static_cast<float>(N));
}
```

---

## 16.6. Ví dụ 2 (2 board ESP32): Đồng bộ Master TX → Slave RX

Điểm cực kỳ lợi hại của `<ESP_I2S.h>` trên `arduino-esp32 3.3.12` là **chính thư viện chuẩn này hỗ trợ trực tiếp cả `I2S_ROLE_MASTER` lẫn `I2S_ROLE_SLAVE`** — không cần mượn driver ESP-IDF rời như SPI Slave ở Chương 15. Nhờ vậy, chỉ với **hai chiếc ESP32 bất kỳ** trong bốn board của cuốn sách (vd. Classic ↔ S3, S3 ↔ C3, Classic ↔ C3) và bốn sợi dây nối, bạn sẽ nhìn thấy tận mắt mối quan hệ sống còn giữa **nguồn phát nhịp Master** và **bên nghe thụ động Slave**.

> **Cảnh báo an toàn phần cứng trước khi nối hai board ESP32:**
> 1. **Nạp đúng chương trình cho từng board TRƯỚC khi cắm 3 dây tín hiệu (`BCLK`, `WS`, `DOUT → DIN`).** Nếu cả hai board vô tình cùng chạy firmware `I2S_ROLE_MASTER`, hai ngõ ra push-pull trên `BCLK` và `WS` sẽ đối đầu ngắn mạch nhau (`3,3 V` ↔ `0 V`), dễ gây hư hại chân GPIO (bài học Chương 06).
> 2. **Không nối chung chân `3V3` hay `5V` giữa hai board** khi cả hai đang cắm cáp USB vào máy tính; chỉ nối chung duy nhất dây **`GND`** trước, rồi mới cắm 3 dây tín hiệu (giữ dây ngắn `< 20 cm` để tránh méo cạnh xung ở `512 kHz`).

![Sơ đồ nối bốn dây Ví dụ 2 giữa ESP32 A Master TX và ESP32 B Slave RX kèm lưu ý an toàn](images/16-17-two-esp32-i2s-wiring.svg)

*Hình 16.17 — Sơ đồ nối 4 dây cho Ví dụ 2: `BCLK ↔ BCLK`, `WS ↔ WS`, **`DOUT (A) → DIN (B)`** và `GND ↔ GND`. Trên Classic dùng `26/25/27/33`; trên S3 và C3 dùng `4/5/6/7`.*

### Ví dụ 2A — ESP32 A (`I2S_ROLE_MASTER`, TX-only): Bộ phát dòng sóng sin có điều khiển

Nạp chương trình sau cho **ESP32 A** (mở Serial Monitor ở `115200 baud`). Bạn có thể gõ các phím lệnh để điều khiển dòng mẫu đang chạy trực tiếp trên bus:

- **`1`**: chế độ 1 — Kênh Trái `440 Hz` (nốt La chuẩn), Kênh Phải `880 Hz` (cao gấp đôi).
- **`2`**: chế độ 2 — Kênh Trái `1000 Hz`, Kênh Phải `250 Hz`.
- **`m`**: im lặng (*mute* — vẫn chạy clock `BCLK`/`WS` bình thường nhưng bơm mẫu `0`).
- **`s`**: **tắt hẳn hoặc bật lại bộ I²S** (`i2s.end()` / `startMaster()`) — để bạn quan sát trực tiếp điều gì xảy ra ở ESP32 B khi mất clock từ Master!

```cpp
// Complete example — Chương 16, Ví dụ 2A: ESP32 A (I2S_ROLE_MASTER, phát Stereo 16 kHz / 16-bit)
// Nạp code này cho Board A TRƯỚC khi nối dây sang Board B.
#include <Arduino.h>
#include <ESP_I2S.h>
#include <cmath>
#include <cstddef>
#include <cstdint>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr int8_t I2S_BCLK = 26;
constexpr int8_t I2S_WS   = 25;
constexpr int8_t I2S_DOUT = 27;
#elif defined(CONFIG_IDF_TARGET_ESP32S3) || defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr int8_t I2S_BCLK = 4;
constexpr int8_t I2S_WS   = 5;
constexpr int8_t I2S_DOUT = 6;
#else
#error "Board muc tieu khong nam trong 4 board tham chieu cua Volume I"
#endif

constexpr uint32_t SAMPLE_RATE  = 16000;
constexpr size_t   CHUNK_FRAMES = 128;              // 8 ms mỗi khối
constexpr size_t   CHUNK_SAMPS  = CHUNK_FRAMES * 2;
constexpr float    TWO_PI_F     = 6.28318530f;

I2SClass i2s;
int16_t  txBuf[CHUNK_SAMPS];

bool  i2sRunning = false;
float freqL      = 440.0f;
float freqR      = 880.0f;
float ampL       = 14000.0f;
float ampR       = 7000.0f;
float phaseL     = 0.0f;
float phaseR     = 0.0f;

bool startMaster() {
  // Chỉ dùng chiều phát TX -> din = -1, mclk = -1
  i2s.setPins(I2S_BCLK, I2S_WS, I2S_DOUT, -1, -1);
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT,
                 I2S_SLOT_MODE_STEREO, -1, I2S_ROLE_MASTER)) {
    Serial.printf("[Master] Loi begin(), err=%d\n", i2s.lastError());
    return false;
  }
  i2s.setTimeout(500);
  return true;
}

void handleSerialCommand() {
  while (Serial.available() > 0) {
    char c = static_cast<char>(Serial.read());
    if (c == '1') {
      freqL = 440.0f;  freqR = 880.0f;
      ampL  = 14000.0f; ampR = 7000.0f;
      Serial.println("[Master] Che do 1: Left=440 Hz (14000), Right=880 Hz (7000)");
    } else if (c == '2') {
      freqL = 1000.0f; freqR = 250.0f;
      ampL  = 10000.0f; ampR = 10000.0f;
      Serial.println("[Master] Che do 2: Left=1000 Hz (10000), Right=250 Hz (10000)");
    } else if (c == 'm' || c == 'M') {
      ampL = 0.0f; ampR = 0.0f;
      Serial.println("[Master] Mute: van giu BCLK/WS nhung bom mau 0");
    } else if (c == 's' || c == 'S') {
      if (i2sRunning) {
        i2s.end();
        i2sRunning = false;
        Serial.println("[Master] DA DUNG I2S (ngung phat BCLK/WS) -> xem Slave B bao TIMEOUT!");
      } else {
        i2sRunning = startMaster();
        if (i2sRunning) {
          Serial.println("[Master] Da bat lai I2S Master.");
        }
      }
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(400);
  Serial.println("\n=== Chuong 16 - Vi du 2A: ESP32 A (I2S MASTER TX) ===");
  Serial.println("Lenh Serial: '1' (440/880 Hz), '2' (1000/250 Hz), 'm' (mute), 's' (stop/start)");

  i2sRunning = startMaster();
  if (!i2sRunning) {
    while (true) {
      delay(1000);
    }
  }
  Serial.println("[Master] Dang phat che do 1: Left=440 Hz, Right=880 Hz");
}

void loop() {
  handleSerialCommand();

  if (!i2sRunning) {
    delay(20);
    return;
  }

  const float stepL = (TWO_PI_F * freqL) / static_cast<float>(SAMPLE_RATE);
  const float stepR = (TWO_PI_F * freqR) / static_cast<float>(SAMPLE_RATE);

  for (size_t f = 0; f < CHUNK_FRAMES; ++f) {
    txBuf[f * 2]     = static_cast<int16_t>(sinf(phaseL) * ampL);
    txBuf[f * 2 + 1] = static_cast<int16_t>(sinf(phaseR) * ampR);

    phaseL += stepL;
    if (phaseL >= TWO_PI_F) {
      phaseL -= TWO_PI_F;
    }
    phaseR += stepR;
    if (phaseR >= TWO_PI_F) {
      phaseR -= TWO_PI_F;
    }
  }

  // write() tự điều tốc vòng lặp theo đúng nhịp 16 000 frame/giây
  size_t sent = i2s.write(txBuf, sizeof(txBuf));
  if (sent != sizeof(txBuf)) {
    Serial.printf("[Master] Canh bao write(): %u/%u, err=%d\n",
                  static_cast<unsigned>(sent), static_cast<unsigned>(sizeof(txBuf)),
                  i2s.lastError());
  }
}
```

### Ví dụ 2B — ESP32 B (`I2S_ROLE_SLAVE`, RX-only): Bộ thu thụ động đo biên độ & tần số

Nạp chương trình sau cho **ESP32 B**, sau đó mới nối 4 dây theo Hình `16.17` và mở Serial Monitor của B ở `115200 baud`:

```cpp
// Complete example — Chương 16, Ví dụ 2B: ESP32 B (I2S_ROLE_SLAVE, thu Stereo 16 kHz / 16-bit)
// Nạp code này cho Board B TRƯỚC khi nối dây sang Board A.
#include <Arduino.h>
#include <ESP_I2S.h>
#include <cstddef>
#include <cstdint>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr int8_t I2S_BCLK = 26;
constexpr int8_t I2S_WS   = 25;
constexpr int8_t I2S_DIN  = 33;
#elif defined(CONFIG_IDF_TARGET_ESP32S3) || defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr int8_t I2S_BCLK = 4;
constexpr int8_t I2S_WS   = 5;
constexpr int8_t I2S_DIN  = 7;
#else
#error "Board muc tieu khong nam trong 4 board tham chieu cua Volume I"
#endif

constexpr uint32_t SAMPLE_RATE   = 16000;
constexpr size_t   CHUNK_FRAMES  = 128;
constexpr size_t   CHUNK_SAMPS   = CHUNK_FRAMES * 2;
constexpr size_t   REPORT_CHUNKS = 64;  // ~0,512 s

struct ChannelMeter {
  int16_t  peak      = 0;
  uint32_t crossings = 0;
  bool     armed     = false;

  void feed(int16_t s) {
    int32_t mag = (s < 0) ? -static_cast<int32_t>(s) : static_cast<int32_t>(s);
    if (mag > peak) {
      peak = static_cast<int16_t>(mag);
    }
    if (s <= -500) {
      armed = true;
    } else if (armed && s >= 500) {
      crossings++;
      armed = false;
    }
  }

  void reset() {
    peak = 0;
    crossings = 0;
  }
};

I2SClass     i2s;
int16_t      rxBuf[CHUNK_SAMPS];
size_t       chunkCount = 0;
ChannelMeter meterL;
ChannelMeter meterR;

void setup() {
  Serial.begin(115200);
  delay(400);
  Serial.println("\n=== Chuong 16 - Vi du 2B: ESP32 B (I2S SLAVE RX) ===");

  // Chỉ thu RX -> dout = -1, mclk = -1; giữ vai trò I2S_ROLE_SLAVE
  i2s.setPins(I2S_BCLK, I2S_WS, -1, I2S_DIN, -1);
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT,
                 I2S_SLOT_MODE_STEREO, -1, I2S_ROLE_SLAVE)) {
    Serial.printf("[Slave] Loi begin(), err=%d\n", i2s.lastError());
    while (true) {
      delay(1000);
    }
  }

  // Timeout 500 ms để báo rõ khi Master ngừng phát xung BCLK/WS
  i2s.setTimeout(500);
  Serial.println("[Slave] Dang lang nghe clock tu ESP32 A...");
}

void loop() {
  size_t got = i2s.readBytes(reinterpret_cast<char *>(rxBuf), sizeof(rxBuf));
  if (got != sizeof(rxBuf)) {
    if (i2s.lastError() == ESP_ERR_TIMEOUT) {
      Serial.println("[Slave] TIMEOUT: khong thay xung BCLK/WS tu Master A!");
    } else {
      Serial.printf("[Slave] Loi readBytes(), err=%d\n", i2s.lastError());
    }
    meterL.reset();
    meterR.reset();
    chunkCount = 0;
    return;
  }

  for (size_t f = 0; f < CHUNK_FRAMES; ++f) {
    meterL.feed(rxBuf[f * 2]);
    meterR.feed(rxBuf[f * 2 + 1]);
  }

  chunkCount++;
  if (chunkCount >= REPORT_CHUNKS) {
    uint32_t totalFrames = static_cast<uint32_t>(chunkCount * CHUNK_FRAMES);
    uint32_t freqL = (meterL.crossings * SAMPLE_RATE) / totalFrames;
    uint32_t freqR = (meterR.crossings * SAMPLE_RATE) / totalFrames;

    Serial.printf("[Slave] Left: peak=%5d, freq=%4u Hz | Right: peak=%5d, freq=%4u Hz\n",
                  static_cast<int>(meterL.peak), static_cast<unsigned>(freqL),
                  static_cast<int>(meterR.peak), static_cast<unsigned>(freqR));

    meterL.reset();
    meterR.reset();
    chunkCount = 0;
  }
}
```

**Thử nghiệm ba kịch bản trên Serial Monitor của A và B:**

1. Gõ `1` rồi `2` ở cửa sổ Serial của A → B lập tức đổi số đọc từ `Left: 440 Hz (14000) | Right: 880 Hz (7000)` sang `Left: 1000 Hz (10000) | Right: 250 Hz (10000)` (sai số ước lượng đếm cắt không chỉ khoảng `±2 Hz`).
2. Gõ `m` (*mute*) ở A → B vẫn nhận dữ liệu bình thường, **không hề timeout**, chỉ thấy cả `peak` lẫn `freq` về `0` — vì đường `BCLK`/`WS` vẫn đang quay đều, chỉ có mẫu trên băng tải bằng `0`.
3. Gõ `s` (*stop*) ở A → đúng `500 ms` sau, B báo ngay `[Slave] TIMEOUT: khong thay xung BCLK/WS tu Master A!`. Gõ `s` lần nữa ở A, B lập tức khóa lại dòng mẫu ngay tức khắc! Đó chính là sự khác biệt bản chất giữa **im lặng có clock (`mute`)** và **mất nhịp đồng hồ (`clock stop`)**.

---

## 16.7. Mở rộng & Câu chuyện ngoài đời

### Mở rộng ngắn: PDM, TDM và kiến trúc "cặp bài trùng" I²C + I²S

Khi bước sang các dự án âm thanh quy mô lớn hơn (Volume II), bạn sẽ gặp ba hướng mở rộng rất phổ biến ngay trên nền ngoại vi I²S của ESP32 (Hình `16.18`): [2, 5]

- **PDM (*Pulse-Density Modulation* — 2 dây `CLK` + `DATA`):** như đã phân biệt ở Hình `16.3`, nhiều micro MEMS siêu nhỏ trong tai nghe không dây hay loa thông minh bỏ luôn bộ lọc số cồng kềnh bên trong micro, chỉ đẩy ra một chuỗi xung `1 bit` chạy ở `1–3 MHz` (càng nhiều bit `1` dày đặc thì biên độ âm thanh càng dương). Bộ `I2S_NUM_0` trên cả ba họ ESP32 tích hợp sẵn mạch lọc số phần cứng chuyển thẳng **PDM ↔ PCM 16-bit** (riêng ESP32-S3 nhận tới 4 dây `DIN` = **8 micro PDM** đồng thời!).
- **TDM (*Time-Division Multiplexing* — ghép nhiều khe trên 1 dây):** thay vì chỉ 2 khe Trái–Phải như I²S chuẩn, TDM nhét 4, 8 hoặc tới **16 khe mẫu** liên tiếp trong cùng một khung `WS` để truyền mảng micro hoặc âm thanh đa kênh chỉ qua một sợi dây dữ liệu. Trên 4 board của sách, **ESP32-S3 và ESP32-C3** hỗ trợ TDM phần cứng (`I2S_MODE_TDM`), còn **ESP32 Classic không có TDM**.
- **Cặp bài trùng I²C (Control Plane) + I²S (Data Plane):** vì I²S cố tình tối giản tới mức **không có địa chỉ, không có thanh ghi lệnh**, làm sao ESP32 chỉnh được âm lượng tai nghe, độ lợi micro (*mic gain*) hay tắt bật mạch chống ồn của một chip audio codec phức tạp? Câu trả lời chính là kiến trúc mà bạn đã gặp trên chiếc **Nokia N900** ở mục `14.7` (Chương 14) với cặp chip giải mã âm thanh **`TI TLV320AIC3x`**: **bus I²C chậm (`100 kHz`) đảm nhận kênh điều khiển thanh ghi, còn bus I²S tốc độ cao đảm nhận dòng mẫu âm thanh hai chiều liên tục!** [8]

![Mở rộng I2S gồm PDM hai dây, TDM nhiều kênh trên S3/C3 và kiến trúc kết hợp I2C Control Plane với I2S Data Plane của Audio Codec](images/16-18-pdm-tdm-and-i2c-i2s-codec.svg)

*Hình 16.18 — Ba hướng mở rộng thực tế xoay quanh I²S: (trên trái) micro PDM 2 dây, (trên phải) TDM nhiều khe trên S3/C3, và (dưới) sự phân công lao động giữa **I²C** và **I²S** trên các chip Audio Codec hiện đại.*

### Câu chuyện thật: Từ bo mạch đầu đĩa CD Philips (1986) đến máy tính bảng & loa thông minh ngày nay

Nếu bạn còn nhớ tấm ảnh macro con chip DAC đôi 16-bit **`Philips TDA1541`** sản xuất năm 1987 ở mục `09.7` của Chương 09, hãy lùi ống kính ra để nhìn **toàn cảnh bo mạch chính của chính chiếc đầu đĩa `Philips CD472` đó** ở Hình `16.19`:

![Bo mạch chính đầu đĩa CD Philips CD472 lộ chuỗi ba chip nối tiếp qua bus I²S: SAA7210P, SAA7220P/A và TDA1541](images/16-19-philips-cd472-mainboard-i2s.jpg)

*Hình 16.19 — Toàn cảnh bo mạch chính đầu đĩa **Philips CD472** (1987). Hãy nhìn chuỗi ba chip số lớn ở nửa dưới bên phải: **`SAA7210P`** (ở giữa, giải mã dữ liệu quang học từ đĩa CD) → **`SAA7220P/A`** (góc dưới phải, bộ lọc số *4× oversampling*) → **`TDA1541`** (ngay phía trên `SAA7220P/A`, DAC đôi 16-bit xuất ra cặp giắc RCA ở góc trên phải). Sợi dây vô hình nối ba con chip huyền thoại này trên PCB chính là **bus I²S 3 dây**! Ảnh của Raimond Spekking, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Philips_CD472_-_main_board-8122.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [1, 11]

Đầu thập niên 1980, khi Philips và Sony đưa đĩa CD (`44,1 kHz / 16 bit`) ra thị trường đại chúng, các kỹ sư của Philips vấp phải một bài toán sản xuất rất thực tế: bên trong một chiếc đầu CD hay máy thu thanh kỹ thuật số, chip giải mã đĩa, chip lọc số và chip DAC là ba IC tách rời do nhiều nhóm khác nhau thiết kế. Nếu mỗi thế hệ DAC (14 bit, 16 bit, rồi 18 bit, 24 bit) lại đòi một kiểu bus song song riêng hàng chục chân, chi phí đóng gói IC và đi dây mạch in sẽ đội lên khủng khiếp; còn nếu truyền nối tiếp bất đồng bộ thì từng con chip DAC giá rẻ lại phải gánh thêm mạch khóa pha khôi phục clock (*clock recovery*) đắt tiền. [1]

Bản đặc tả **I²S Bus Specification** do Philips công bố tháng **2 năm 1986** giải quyết bài toán ấy chỉ bằng đúng **ba đường dây** (`SCK`, `WS`, `SD`) và hai ý tưởng gọn đến mức kinh ngạc mà bạn vừa học ở mục `16.2`: tách hẳn clock ra khỏi dữ liệu để bên thu cực kỳ đơn giản, và đưa **`MSB` đi trước** để chip `16 bit` vẫn bắt tay được với chip `24 bit` sinh ra hàng chục năm sau. [1]

Gần bốn thập kỷ trôi qua, đĩa CD vật lý đã dần lùi vào quá khứ, nhưng kiến trúc I²S của Philips lại sống khỏe hơn bao giờ hết trong hầu hết mọi thiết bị âm thanh cầm tay xung quanh bạn:

![Chip Audio Codec Wolfson WM1811AE trên bo mạch máy tính bảng Samsung Galaxy Tab 2 10.1](images/16-20-wolfson-wm1811-audio-codec.jpg)

*Hình 16.20 — Chip **Audio Codec Wolfson `WM1811AE`** trên bo mạch máy tính bảng Samsung Galaxy Tab 2 10.1 (bên dưới góc phải là tinh thể thạch anh tạo nhịp `MCLK`). Giống cặp `TLV320AIC3x` trên Nokia N900 ở Chương 14, bên trong con chip vuông vài milimet này là toàn bộ hệ thống ADC/DAC âm thanh nhận lệnh điều khiển qua **I²C** và trao đổi dòng mẫu âm thanh liên tục qua **I²S / PCM / TDM**. Ảnh của Raimond Spekking, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_Tab_2_10.1_-_Wolfson_WM1811AE-3962.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [9, 12]

![Micro MEMS số MK3 trên bo mạch mảng micro của loa thông minh Amazon Echo Dot](images/16-21-echo-dot-mems-mic-board.jpg)

*Hình 16.21 — Cận cảnh một chiếc **micro MEMS số** vỏ kim loại mạ vàng (`MK3`, kích thước chỉ khoảng `3 × 4 mm`) đặt giữa vòng đèn LED trên bo mạch loa thông minh **Amazon Echo Dot**. Thay vì đưa tín hiệu điện áp analog mong manh dễ nhiễm nhiễu Wi-Fi chạy xuyên qua bo mạch, chính bên trong hạt micro tí hon này đã tích hợp sẵn ADC để đẩy thẳng dòng mẫu số (**I²S / PDM / TDM**) về bộ xử lý trung tâm. Ảnh của Raimond Spekking, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Amazon_Echo_Dot_(RS03QR)_-_LED_and_microphone_board_-_detail-1138.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [13]

---

## 16.8. Tổng kết và tra cứu nhanh

### 1. Kiến thức cốt lõi, quy trình 4 bước và bản đồ 4 board

- **Bốn khái niệm nền cần tách bạch để không nhầm:**
  - **PWM / PDM / PCM:** PWM đổi *độ rộng xung*, PDM đổi *mật độ bit `1`*, còn **PCM** biểu diễn biên độ bằng *mã số nguyên nhiều bit* lấy mẫu đều ($f_s$) — bản thân PCM là tầng dữ liệu, còn I²S là đường ống sinh ra chuyên chở dòng PCM.
  - **Master ≠ Bên phát:** Master trong I²S chỉ là thiết bị phát `BCLK` và `WS`, không bị ràng buộc chiều dữ liệu `SD` (kể cả mô hình 3 thiết bị nơi Master chỉ giữ 2 dây clock).
  - **DMA không thuộc riêng về I²S:** DMA/GDMA là cơ chế truy cập RAM dùng chung của hệ thống (phục vụ cả I²S, SPI, UART, ADC Continuous, USB OTG…); `I2SClass` dùng bộ đệm vòng `6 descriptor × 240 frame` (`90 ms` @ `16 kHz Stereo`).
  - **Underrun vs Overrun (mốc = mực đệm `0%` vs `100%`):** Underrun (*đệm cạn*) khi Consumer nhanh hơn Producer; Overrun (*đệm tràn*) khi Producer nhanh hơn Consumer. Với `<ESP_I2S.h>`, CPU chậm gây **TX Underrun** / **RX Overrun**, còn khi CPU nhanh hơn thì cơ chế blocking tự hãm để tránh lỗi.
- **Quy trình chuẩn 4 bước khi dùng `<ESP_I2S.h>`:**
  1. **Gắn chân (`setPins`)** trước khi mở bus — truyền `-1` cho đường không dùng (`din`, `dout`, hoặc `mclk`).
  2. **Khởi tạo (`begin`)** với đủ `mode`, `rate`, `bits`, `slotMode`, `slotMask`, `role` và kiểm tra kết quả `bool`.
  3. **Đọc/ghi theo khối** bằng `write(buf, sizeof(buf))` và `readBytes(buf, sizeof(buf))` (để DMA tự điều tốc CPU; đặt `setTimeout()` và kiểm tra `lastError()`).
  4. **Đóng sạch (`end`)** khi xong việc hoặc trước khi đổi sang bộ chân khác.
- **Hai công thức nằm lòng:**
  - $\text{BCLK} = f_s \times \text{bits\_per\_slot} \times 2$ (vd. `16 kHz × 16 × 2 = 512 kHz`).
  - $\text{Bytes/s} = f_s \times \text{channels} \times (\text{bits}/8)$ (vd. `16 kHz × 2 × 2 = 64 000 byte/s`).
- **Tài nguyên và bộ chân sạch 4 board:**

| Board | Số bộ I²S | `BCLK / WS / DOUT / DIN` | Lưu ý đặc thù |
|---|---:|---|---|
| **ESP32 Classic 30P** | `2` (`I2S0/1`) | `26 / 25 / 27 / 33` | `MCLK` khóa vào `GPIO0/1/3`; không TDM; tránh `34–39` cho đường xuất; Mono 8/16-bit dùng workaround phần mềm. |
| **ESP32-S3 DevKit N16R8** | `2` (`I2S0/1`) | `4 / 5 / 6 / 7` | Hỗ trợ đủ STD, PDM (tới 4 `DIN`), TDM; `MCLK` tự do; tránh `35–37` (PSRAM). |
| **ESP32-S3 SuperMini N4R2** | `2` (`I2S0/1`) | `4 / 5 / 6 / 7` | Cả 4 chân nằm trên header mặt trước; đầy đủ STD/PDM/TDM như S3 DevKit. |
| **ESP32-C3 SuperMini** | **`1` (`I2S0`)** | `4 / 5 / 6 / 7` | Chỉ có `I2S_NUM_0` (không gọi `I2S_NUM_1`); nếu dùng chung I²C (`5/6`) hoặc SPI (`4–7`) thì dời sang `0/1/3/10`. |

### 2. Bảng tra cứu API cốt lõi (`#include <ESP_I2S.h>`, `arduino-esp32 3.3.12`)

| Chữ ký hàm | Chức năng & giá trị trả về | Hành vi thực thi & bẫy âm thầm cần nhớ |
|---|---|---|
| `I2SClass i2s(port = I2S_NUM_AUTO)` | Tạo đối tượng điều khiển một bộ I²S. | Không có biến toàn cục sẵn; chọn `I2S_NUM_AUTO` để chạy chung được trên cả C3 (`1` bộ) lẫn Classic/S3 (`2` bộ). |
| `void setPins(bclk, ws, dout, din=-1, mclk=-1)` | Định tuyến chân qua GPIO Matrix. | **Bắt buộc gọi trước `begin()`.** Quên gọi sẽ khiến `tx_chan` và `rx_chan` đều là `NULL`. |
| `bool begin(mode, rate, bits, ch, slot_mask=-1, role=I2S_ROLE_MASTER)` | Cấp phát kênh, DMA (`6 × 240` frame, `auto_clear=true`) và bắt đầu chạy. | `I2S_MODE_STD` cố định chuẩn **Philips**. Tránh `24-bit` (bẫy `MCLK 256×`); dùng `16-bit` hoặc `32-bit`. Hỗ trợ thẳng `I2S_ROLE_SLAVE`. |
| `size_t write(const void *buf, size_t size)` | Chép mảng mẫu vào hàng đợi DMA TX; trả số byte đã nạp. | **Blocking** khi 6 descriptor DMA đầy (tự điều tốc CPU). **Trả `0` + `ESP_OK` âm thầm nếu `size < bits/8`** (không dùng `write(uint8_t)`!). |
| `size_t readBytes(char *buf, size_t size)` | Đọc đủ `size` byte mẫu từ DMA RX; trả số byte đọc được. | **Blocking** tới khi đủ `size` byte hoặc quá `_timeout`. **Gặp timeout giữa chừng sẽ trả thẳng `0`** — luôn kiểm `got == size` và `lastError()`. |
| `void setTimeout(unsigned long ms)` | Đặt hạn chờ blocking (mặc định `1000 ms`, kế thừa `Stream`). | Đặt `200–500 ms` ở chế độ `I2S_ROLE_SLAVE` để phát hiện kịp thời khi Master ngừng phát clock. |
| `bool configureTX(...)` / `bool configureRX(rate, bits, ch, transform, slot_mask)` | Tạm tắt kênh, đổi tần số/độ sâu bit/slot hoặc bật `I2S_RX_TRANSFORM_32_TO_16` lúc đang chạy. | `I2S_RX_TRANSFORM_32_TO_16` cấp phát thêm buffer heap tạm (`3 840 byte`); chỉ gọi sau khi đã `begin()`. |
| `int lastError()` | Trả mã `esp_err_t` của thao tác gần nhất (`ESP_OK = 0`). | Dùng để phân biệt `ESP_ERR_TIMEOUT` (mất clock Master) với lỗi cấu hình tham số (`ESP_ERR_INVALID_ARG`). |
| `bool end()` | Dừng DMA, hủy kênh và trả chân về trình quản lý ngoại vi. | Gọi trước khi đổi chân và `begin()` lại. *(Tài liệu `3.3.12` ghi nhầm là `void`, mã nguồn thực tế trả `bool`.)* |

> **Nhóm hàm kế thừa từ `Stream` cần tránh dùng trên `I2SClass`:** `available()` (hàm giả, luôn trả cứng `1920` khi RX mở), `peek()` (luôn trả `-1`), `read()` và `write(uint8_t)` (lệch kích thước mẫu 16/32-bit). Các chế độ `I2S_MODE_PDM_TX`, `I2S_MODE_PDM_RX`, `I2S_MODE_TDM`, cùng `playWAV()`/`recordWAV()`/`playMP3()` và driver cấp thấp `driver/i2s_std.h` chỉ mang tính mở rộng (mục `16.7`), không thuộc tập API cốt lõi của chương này.

### 3. Khung chép nhanh & bảng tra cứu theo nhu cầu

Khung khởi tạo tối giản chạy được ngay trên cả 4 board (chọn 1 trong 2 chiều TX hoặc RX tùy nhu cầu):

```cpp
// Reusable snippet — Khởi tạo nhanh I²S Master (TX hoặc RX) dùng chung 4 board
#include <Arduino.h>
#include <ESP_I2S.h>

I2SClass i2s;

bool initI2STx(int8_t bclk, int8_t ws, int8_t dout, uint32_t rate = 16000) {
  i2s.setPins(bclk, ws, dout, -1, -1);
  if (!i2s.begin(I2S_MODE_STD, rate, I2S_DATA_BIT_WIDTH_16BIT,
                 I2S_SLOT_MODE_STEREO, -1, I2S_ROLE_MASTER)) {
    return false;
  }
  i2s.setTimeout(500);
  return true;
}
```

| Tôi cần làm gì? | Dùng hàm / mẫu nào? | Chép ở đâu? |
|---|---|---|
| Kiểm chứng ngoại vi I²S & DMA chỉ với 1 board và 1 dây nối | Full-Duplex Loopback `DOUT → DIN` + đo tần số/đỉnh L & R | `16.5` · Ví dụ 1 |
| Phát nốt nhạc / sóng sin không jitter ra `MAX98357A` hoặc `PCM5102A` | `playToneI2S()` (có fade-in/out `5 ms`, giới hạn biên độ an toàn) | `16.5` · Snippet A |
| Đọc độ lớn âm thanh (RMS/đỉnh) từ micro `INMP441` (khử DC offset) | `readInmp441Rms16()` (`32-bit Mono LEFT` + dịch `raw >> 16`) | `16.5` · Snippet B |
| Truyền dòng mẫu số liên tục giữa 2 board ESP32 | `I2S_ROLE_MASTER` TX ↔ `I2S_ROLE_SLAVE` RX (`4` dây) | `16.6` · Ví dụ 2A & 2B |
| Phát hiện khi Master mất nguồn hoặc ngừng phát clock ở phía Slave | `setTimeout(500)` + kiểm `got != sizeof(buf)` và `lastError() == ESP_ERR_TIMEOUT` | `16.6` · Ví dụ 2B |
| Khởi tạo nhanh I²S Master TX cho cả 4 board | `initI2STx()` | `16.8` · Khung chép nhanh |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng quan sát được | Nguyên nhân gốc rễ thường gặp | Cách xử lý |
|---|---|---|
| Vòng lặp treo cứng mãi không thoát ra `loop()` | Dùng `while (i2s.available())` theo thói quen `Serial` (trong `3.3.12`, `available()` luôn trả cứng `1920`). | Xóa hoàn toàn `available()`; gọi thẳng `i2s.readBytes(buf, sizeof(buf))`. |
| `i2s.begin()` trả `true` nhưng `write()` / `readBytes()` luôn trả `0` | Quên gọi `i2s.setPins(...)` trước `begin()` (tất cả chân mặc định là `-1`), hoặc truyền `size < bits/8` vào `write()`. | Gọi `setPins()` trước `begin()`, và luôn truyền mảng đủ tối thiểu vài chục frame. |
| Loa phát ra tiếng rè, vỡ tiếng hoặc cao độ bị sai/méo nặng | Lệch chuẩn **Philips** vs **MSB-justified**, sai độ sâu bit (`16` vs `32`) giữa hai đầu, hoặc chọn `24-bit` dính bẫy `MCLK = 256×`. | Khớp cùng `I2S_DATA_BIT_WIDTH_16BIT` (hoặc `32BIT`), dùng chuẩn Philips; với `PCM5102A` nhớ nối `SCK → GND`. |
| Loa có tiếng *"tạch"* hoặc ngắt quãng định kỳ (*underrun*) | `loop()` bị chặn lâu hơn thời lượng đệm DMA (`~90 ms` @ `16 kHz`) do `delay()`, in Serial nặng hoặc tác vụ mạng blocking. | Bỏ `delay()` trong luồng phát; để `i2s.write()` tự điều tốc; tách việc nặng sang cơ chế không chặn (hoặc FreeRTOS task ở Chương 22). |
| Micro `INMP441` đọc toàn số `0` | Chân **`L/R`** để thả nổi hoặc nối lệch khe với `slot_mask` (`L/R = GND` nhưng code lại đặt `I2S_STD_SLOT_RIGHT`), hoặc nối nhầm `SD` sang `DOUT`. | Nối chắc `L/R → GND`, đặt `I2S_STD_SLOT_LEFT`, nối `SD` của micro về chân `DIN` của ESP32 và kiểm tra nguồn `3V3`. |
| Dữ liệu từ `INMP441` có biên độ tĩnh khác `0` ngay cả khi phòng im lặng | Micro MEMS có độ lệch DC nhỏ (*DC offset*) cố hữu trong chuỗi mẫu 24-bit. | Tính trung bình khối rồi trừ đi (`ac = s - mean`) trước khi tính RMS hoặc biên độ đỉnh (như Snippet B). |
| ESP32 Slave luôn trả `0` sau mỗi `500 ms` (`ESP_ERR_TIMEOUT`) | Master chưa bật, chưa nối chung `GND`, hoặc cắm nhầm `BCLK`/`WS` (Slave không tự tạo được xung nhịp). | Kiểm tra 4 dây `BCLK`, `WS`, `DOUT → DIN`, `GND` và chắc chắn Master đang chạy `I2S_ROLE_MASTER`. |
| Gọi `setPort(I2S_NUM_1)` chạy tốt trên Classic/S3 nhưng lỗi trên **ESP32-C3** | ESP32-C3 chỉ có **1 bộ I²S duy nhất (`I2S_NUM_0`)**. | Để mặc định `I2S_NUM_AUTO` (hoặc `I2S_NUM_0`) khi viết code chạy đa board. |
| Dùng `MCLK` trên **ESP32 Classic** làm mất Serial Monitor hoặc lỗi nạp code | Trên Classic, `MCLK` chỉ xuất được ra `GPIO0` (`BOOT`), `GPIO1` (`TX0`) hoặc `GPIO3` (`RX0`). | Dùng DAC/micro không cần `MCLK` (`MAX98357A`, `PCM5102A`, `INMP441`), hoặc chuyển sang ESP32-S3 / C3. |
| Nối hai ESP32 xong board nóng bất thường hoặc reset liên tục | Nạp nhầm cả hai board làm `I2S_ROLE_MASTER` (đối đầu push-pull trên `BCLK`/`WS`), hoặc nối chập hai nguồn `5V`/`3V3` từ hai cổng USB. | Ngắt dây ngay; chỉ nối chung `GND`, nạp tách biệt Master cho A và Slave cho B trước khi cắm lại 3 dây tín hiệu. |

---

Đến đây, bạn đã hoàn tất trọn vẹn bốn giao thức dây dẫn nền tảng của thế giới nhúng trên ESP32: **UART**, **I²C**, **SPI** và **I²S**. Ở mọi chương từ đầu sách đến giờ, có một sợi cáp mà bạn cắm vào máy tính mỗi ngày để nạp code và mở Serial Monitor nhưng ta mới chỉ lướt qua bề mặt — có board đi qua chip cầu nối `CH340`/`CP2102`, có board lại đi thẳng vào lõi silicon ESP32-S3 hay ESP32-C3 mà chẳng cần khung Start/Stop hay lệch baud. Đã đến lúc mổ xẻ nốt mảnh ghép cuối cùng của Phần III:

**Chương 17 — USB: cổng lập trình và giao tiếp native.**
