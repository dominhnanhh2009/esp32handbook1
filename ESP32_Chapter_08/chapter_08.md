# CHƯƠNG 08
# PWM và LEDC — Điều khiển bằng thời gian

*Khi công tắc bật–tắt đủ nhanh để thế giới thấy một giá trị liên tục*

---

Ở Chương 06, một chân GPIO số chỉ làm được đúng hai việc khi ở chế độ xuất: kéo dây lên `3,3 V` hoặc kéo xuống `0 V`. Thế giới số thích sự dứt khoát ấy, nhưng thế giới vật lý xung quanh ta hiếm khi chỉ có hai nấc bật và tắt.

Một chiếc đèn bàn cần sáng dịu vào ban đêm chứ không chỉ tắt hẳn hoặc chói gắt. Một chiếc quạt tản nhiệt máy tính cần quay chậm khi CPU đang rảnh rồi tăng tốc mượt mà khi tải tăng lên. Một cánh tay robot dùng RC servo cần xoay tới đúng góc `35°` hoặc `120°`, chứ không chỉ đập qua lại giữa hai biên cứng.

![Màn hình dao động ký hiển thị sóng vuông ở kênh dưới và sóng tam giác ở kênh trên](images/08-01-scope-square.jpg)

*Hình 08.1 — Hai dạng tín hiệu trên màn hình dao động ký: sóng vuông ở kênh dưới chỉ nhảy giữa hai mức điện áp, còn sóng tam giác ở kênh trên biến thiên liên tục. Ảnh của Xato, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Triangular_wave_and_square_wave_on_oscilloscope_screen_(cropped).jpg), [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).*

Nếu không thể trực tiếp chỉnh điện áp trên một chân GPIO số xuống còn `1,65 V`, chúng ta vẫn có một vũ khí rất chính xác bên trong vi điều khiển: **thời gian**.

Thay vì tìm cách giữ chân ở nửa điện áp (hoặc nối nối tiếp một điện trở lớn để đốt phần năng lượng dư thành nhiệt), mạch điều khiển đóng và ngắt chân GPIO liên tục với tốc độ hàng trăm đến hàng chục nghìn lần mỗi giây. Nếu trong mỗi chu kỳ, chân ở mức HIGH một phần tư thời gian và ở mức LOW ba phần tư thời gian, năng lượng trung bình đưa tới tải chỉ còn một phần tư. Nếu giữ nguyên nhịp lặp nhưng kéo dài thời gian HIGH lên ba phần tư chu kỳ, tải nhận được ba phần tư năng lượng.

Kỹ thuật điều biến độ rộng phần xung HIGH trong một chu kỳ cố định được gọi là **PWM** (*Pulse Width Modulation* — điều chế độ rộng xung).

Điểm hay của PWM là nó không chỉ phục vụ một mục đích duy nhất. Với LED hay động cơ DC, tải phản ứng với **tỷ lệ thời gian bật** (năng lượng trung bình). Với RC servo, mạch điều khiển bên trong servo lại đo **độ rộng tuyệt đối của xung** tính bằng microgiây để quyết định góc quay. Còn với một chiếc còi thụ động, tai người nghe **tần số lặp lại** của sóng vuông.

Trước khi mở API của ESP32, hãy tách rõ ba con số mô tả trọn vẹn một tín hiệu PWM.

---

## 08.1. Khi chân GPIO chỉ biết bật và tắt

Hãy thử một thí nghiệm tưởng tượng ngay trên chiếc đèn LED ở Chương 06.

Nếu bạn bật LED trong `0,5 giây` rồi tắt trong `0,5 giây`, mắt bạn thấy rõ một chiếc đèn đang nhấp nháy ở nhịp `1 Hz`. Bây giờ tăng tốc độ lặp lên 1 000 lần: bật `0,5 ms`, tắt `0,5 ms`, tức `1 000 Hz`. Lúc này đèn vẫn đang tắt hẳn một nửa thời gian, nhưng tế bào cảm quang trong mắt người không thể theo kịp một nghìn lần chớp mỗi giây. Mắt bạn gộp ánh sáng qua thời gian và thấy LED sáng đều, dịu hơn so với khi bật liên tục.

Với một chiếc quạt hay động cơ nhỏ, hiện tượng tương tự xảy ra nhờ **quán tính cơ học** của cánh quạt và **độ tự cảm** của cuộn dây. Động cơ không thể tăng tốc lên tối đa rồi dừng khựng lại trong vài chục microgiây; nó đáp ứng theo giá trị trung bình của chuỗi xung.

Lợi thế lớn nhất của cách làm này so với điều chỉnh điện áp tuyến tính nằm ở hiệu suất. Khi công tắc điện tử bên trong transistor mở hoàn toàn (OFF), dòng điện gần bằng `0` nên công suất tỏa nhiệt gần bằng `0`. Khi công tắc đóng hoàn toàn (ON), điện áp rơi trên nó rất nhỏ nên tổn hao nhiệt cũng nhỏ. Năng lượng được điều tiết bằng **tỷ lệ thời gian đóng mở**, thay vì bị đốt bỏ trên một phần tử cản dòng.

Tuy vậy, không phải cứ bật–tắt nhanh là xong. Nếu chọn sai tần số, đèn LED sẽ rung khi lia mắt hoặc tạo sọc đen trên camera điện thoại, còn động cơ hay cuộn cảm có thể phát ra tiếng rít khó chịu. Nếu chia chu kỳ quá thô, servo sẽ quay giật cục từng nấc lớn. Để làm chủ PWM trên ESP32, bạn cần kiểm soát đồng thời ba đại lượng.

---

## 08.2. Ba thông số của một xung PWM: duty cycle, frequency và resolution

### Duty cycle — phần trăm thời gian mức HIGH

Trong một chu kỳ lặp lại có độ dài $T$, gọi $t_{\text{on}}$ là khoảng thời gian tín hiệu ở mức HIGH. **Duty cycle** ($D$) là tỷ lệ giữa thời gian bật và toàn bộ chu kỳ:

$$D = \frac{t_{\text{on}}}{T} \times 100\%$$

Với chân GPIO dùng nguồn logic `3,3 V` ở trạng thái không tải nặng, điện áp trung bình theo thời gian của chuỗi xung là:

$$V_{\text{tb}} = \frac{t_{\text{on}}}{T} \times 3{,}3\text{ V}$$

![So sánh ba mức duty cycle 25%, 50% và 75% trên cùng chu kỳ 1 ms](images/08-02-duty-cycle.svg)

*Hình 08.2 — Ba tín hiệu PWM cùng tần số `1 kHz` (`T = 1 ms`) với duty cycle `25%`, `50%` và `75%`. Đường nét đứt chỉ giá trị điện áp trung bình theo thời gian; trên chân vật lý, điện áp tức thời vẫn chỉ nhảy giữa `0 V` và `3,3 V`.*

Đặt `D = 0%` nghĩa là chân giữ LOW suốt chu kỳ. Đặt `D = 100%` nghĩa là chân giữ HIGH suốt chu kỳ. Mọi mức trung gian đều chỉ khác nhau ở độ rộng phần xung HIGH.

### Frequency — nhịp lặp lại trong một giây

**Tần số PWM** ($f_{\text{PWM}} = 1 / T$) cho biết có bao nhiêu chu kỳ lặp lại trong một giây, đơn vị là hertz (`Hz`). Giữ nguyên duty cycle `50%` nhưng đổi tần số từ `20 Hz` lên `5 000 Hz`, điện áp trung bình vẫn là `1,65 V`, song hành vi thực tế của mạch thay đổi hoàn toàn:

- Ở `20–60 Hz`, mắt người nhận ra LED đang chớp nháy.
- Ở `50 Hz` (`T = 20 ms`), đúng nhịp mà hầu hết RC servo dân dụng mong đợi.
- Ở `1–5 kHz`, LED sáng ổn định trước mắt thường và khá êm với camera phổ thông, nhưng nếu cấp cho động cơ hoặc quạt không có mạch lọc, cuộn dây có thể rung trong dải nghe được của tai người (`20 Hz – 20 kHz`) và phát ra tiếng rít.
- Ở `25 kHz`, nhịp đóng cắt vượt ra ngoài ngưỡng nghe của tai người — đây chính là tần số chuẩn của quạt PWM 4 dây trong máy tính.

### Resolution — chia một chu kỳ thành bao nhiêu nấc

Vi điều khiển không chỉnh $t_{\text{on}}$ theo một số thực liên tục vô hạn. Bộ đếm phần cứng bên trong nó chia mỗi chu kỳ $T$ thành $2^N$ nấc rời rạc, trong đó $N$ là **độ phân giải (resolution)** tính bằng bit.

- Với **3 bit**, một chu kỳ chỉ có $2^3 = 8$ nấc: bạn chỉ chọn được `0%`, `12,5%`, `25%`, ..., không thể đặt `65%`.
- Với **8 bit**, một chu kỳ có $2^8 = 256$ nấc (mỗi bước `≈ 0,39%`), đủ mịn cho nhiều ứng dụng LED cơ bản.
- Với **14 bit**, một chu kỳ có $2^{14} = 16\,384$ nấc (mỗi bước `≈ 0,006%`), đủ để chỉnh độ rộng xung chính xác đến cỡ microgiây ở `50 Hz`.

### Sự đánh đổi bắt buộc giữa frequency và resolution

Tần số và độ phân giải **không độc lập với nhau**. Để thấy vì sao mà không phải học thuộc công thức, hãy hình dung bộ đếm bên trong chip chia thời gian thành các **nhịp đếm (block thời gian)** bằng nhau có độ rộng $x$. Một chu kỳ PWM gồm đúng $2^N$ block, nên chu kỳ dài $T = 2^N \times x$.

Độ rộng $x$ **có thể thay đổi được** thông qua bộ chia xung (*clock divider*) nối từ đồng hồ nguồn $f_{\text{clk}}$:

- **Khi $x$ chưa đạt mức nhanh nhất (bộ chia $> 1$):** nếu bạn muốn tăng độ phân giải (chia chu kỳ thành nhiều block hơn để chỉnh duty mịn hơn), phần cứng chỉ cần giảm bộ chia để mỗi block $x$ chạy **nhanh hơn** — giữ nguyên chu kỳ $T$ (tức giữ nguyên tần số) mà vẫn tăng được số nấc.
- **Sự đánh đổi chỉ thực sự xuất hiện khi $x$ chạm giới hạn nhỏ nhất có thể** ($x_{\min} = 1 / f_{\text{clk}}$: tức `12,5 ns` trên ESP32 Classic dùng APB `80 MHz`, và `25 ns` trên ESP32-S3 / ESP32-C3 dùng XTAL `40 MHz`). Khi không thể thu nhỏ $x$ thêm được nữa, bạn buộc phải **chia ngân sách thời gian**: muốn lấy nhiều block hơn ($2^N$ lớn hơn để mịn hơn) thì chu kỳ $T$ bắt buộc phải dài ra (**tần số giảm xuống**); ngược lại, muốn ép chu kỳ $T$ ngắn lại (**tần số tăng lên**) thì số block chứa vừa trong một chu kỳ ít đi (**độ phân giải giảm xuống**).

![Trực giác block thời gian x giải thích lúc chưa phải đánh đổi và lúc chạm sàn đồng hồ](images/08-03-clock-blocks.svg)

*Hình 08.3 — (A) Khi độ rộng nhịp đếm $x$ chưa chạm sàn, phần cứng có thể rút ngắn $x$ để tăng gấp đôi số nấc mà giữ nguyên chu kỳ $T$. (B) Khi $x$ đã chạm sàn $x_{\min} = 1 / f_{\text{clk}}$, mỗi lần tăng thêm 1 bit sẽ nhân đôi chu kỳ $T$, buộc tần số tối đa giảm một nửa.*

Giới hạn vật lý đó được tóm gọn thành một bất đẳng thức duy nhất:

$$f_{\text{PWM}} \times 2^N \le f_{\text{clk}}$$

Từ bất đẳng thức này, ta thấy ngay giới hạn thực tế: **ở vùng giới hạn, tần số càng cao thì độ phân giải tối đa càng giảm**, và ngược lại.

![Độ phân giải theo số bit và đường đánh đổi tần số với độ phân giải giữa Classic và S3/C3](images/08-04-frequency-resolution.svg)

*Hình 08.4 — (A) Số bit quyết định độ mịn của các nấc trong một chu kỳ. (B) Giới hạn độ phân giải tối đa theo tần số PWM trên ESP32 Classic (APB `80 MHz`, trần phần cứng `20 bit`) và ESP32-S3 / ESP32-C3 (mặc định XTAL `40 MHz` trong Arduino-ESP32 `3.3.12`, trần phần cứng `14 bit`).*

Hãy nhìn vào bảng các điểm hoạt động phổ biến dưới đây để thấy ngay ảnh hưởng khi chuyển code giữa các board mục tiêu trong [Board Atlas](../ESP32_Chapter_02/chapter_02.md):

| Tần số PWM ($f_{\text{PWM}}$) | Ứng dụng điển hình | Trần độ phân giải trên Classic (APB `80 MHz`) | Trần độ phân giải trên S3 / C3 (XTAL `40 MHz`) | Mức chọn an toàn cho cả 4 board |
|---:|---|---:|---:|---:|
| `50 Hz` | RC servo | `20 bit` | `14 bit` | `14 bit` |
| `1 kHz` | LED cơ bản | `16 bit` | `14 bit` | `8–12 bit` |
| `5 kHz` | LED ít chớp camera | `13 bit` | `12 bit` | `10–12 bit` |
| `25 kHz` | Quạt PWM 4 dây | `11 bit` | `10 bit` | `8–10 bit` |
| `100 kHz` | Xung tốc độ cao | `9 bit` | `8 bit` | `8 bit` |

Nếu bạn viết một chương trình cấu hình `25 kHz` và `11 bit`, nó chạy bình thường trên ESP32 Classic (`25 000 × 2 048 = 51,2 MHz ≤ 80 MHz`), nhưng khi nạp sang ESP32-S3 hoặc ESP32-C3 (`51,2 MHz > 40 MHz`), lời gọi khởi tạo LEDC sẽ **thất bại và trả về `false`**. Biết công thức trên giúp bạn chọn thông số chạy nhất quán trên mọi board ngay từ đầu, thay vì đoán mò khi API báo lỗi.

---

## 08.3. Bộ ngoại vi LEDC bên trong ESP32

Bạn có thể tự hỏi: ở Chương 06 ta đã biết `digitalWrite()`, sao không tự viết vòng lặp bật chân `0,5 ms` rồi tắt `0,5 ms` để tạo PWM?

Cách làm bằng phần mềm đó (bit-banging) gặp hai vấn đề lớn ngay khi chương trình làm thêm bất kỳ việc gì khác. Thứ nhất, CPU bị trói vào việc canh thời gian cho từng cạnh xung. Thứ hai, trên ESP32, hệ thống còn chạy FreeRTOS, trình xử lý USB/UART và sau này là Wi-Fi hoặc BLE ở nền; chỉ cần CPU bị ngắt vài chục microgiây, độ rộng xung lập tức bị méo — LED chớp nhẹ, còn RC servo có thể giật lệch góc.

ESP32 giải quyết bài toán này bằng một khối phần cứng chuyên dụng gọi là **LEDC** (*LED Control*). Dù mang tên gắn với LED, trên thực tế LEDC là bộ phát PWM đa dụng chuẩn của họ ESP32.

### Hai tầng tách biệt: Timer và Channel

Để hiểu mọi hành vi của API ở phần sau (đặc biệt là lỗi hai chân tự đổi tần số của nhau ở mục 08.6), bạn chỉ cần nắm đúng mô hình hai tầng của LEDC:

1. **Timer (bộ định thời):** tạo ra bộ đếm tuần hoàn quyết định **tần số** và **độ phân giải (số bit)**.
2. **Channel (kênh xuất):** nối vào một timer để lấy nhịp đếm, giữ riêng một giá trị **duty cycle**, rồi so sánh bộ đếm với duty đó để phát ra sóng vuông đi qua **GPIO Matrix** tới chân vật lý.

Nhiều channel có thể dùng chung một timer. Khi đó chúng chạy ở **cùng một tần số và cùng độ phân giải**, nhưng mỗi channel vẫn có **duty cycle hoàn toàn độc lập**.

![Kiến trúc Timer, Channel, GPIO Matrix của LEDC và trục thời gian giải phóng CPU](images/08-05-ledc-architecture.svg)

*Hình 08.5 — (A) Một timer LEDC có thể cấp nhịp cho nhiều channel có duty khác nhau; các chân cần tần số khác nhau phải dùng timer khác nhau. (B) CPU chỉ gọi `ledcAttach()` và `ledcWrite()` trong vài microgiây, sau đó phần cứng LEDC tự duy trì sóng xung liên tục ngay cả khi CPU đang làm việc khác.*

Đó cũng là ví dụ trực quan đầu tiên về **giao việc cho phần cứng (hardware offload)**: sau khi `ledcWrite()` ghi con số duty mới vào thanh ghi phần cứng, hàm trả về ngay lập tức. Kể từ thời điểm ấy, dù `loop()` của bạn đang đọc Serial, tính toán hay chờ `millis()`, tín hiệu PWM trên chân vẫn đều tăm tắp từng chu kỳ mà không tốn chu kỳ CPU nào. *(Phần cứng LEDC còn có cơ chế tự quét tăng/giảm duty theo thời gian, nhưng với phạm vi nền tảng của chương này, ta điều khiển trực tiếp qua các hàm LEDC lõi để giữ hành vi nhất quán trên mọi board.)*

### Tài nguyên LEDC trên bốn board mục tiêu

Ba họ SoC của bốn board trong [Board Atlas](../ESP32_Chapter_02/chapter_02.md) không có cùng số lượng timer và kênh LEDC:

| Họ SoC (Board trong Chương 02) | Nhóm tốc độ (*speed group*) | Số timer | Số kênh (channel) | Độ phân giải tối đa | Clock mặc định (`3.3.12`) |
|---|---|---:|---:|---:|---|
| **ESP32 Classic** (Board 30P, §02.4) | 2 cụm: High-Speed (`ch 0–7`) & Low-Speed (`ch 8–15`) | `4 + 4 = 8` | `8 + 8 = 16` | `20 bit` | `LEDC_AUTO_CLK` (ưu tiên APB `80 MHz`) |
| **ESP32-S3** (DevKit N16R8 §02.5, SuperMini §02.6) | 1 cụm: Low-Speed (`ch 0–7`) | `4` | `8` | `14 bit` | `LEDC_USE_XTAL_CLK` (`40 MHz`) |
| **ESP32-C3** (SuperMini §02.7) | 1 cụm: Low-Speed (`ch 0–5`) | `4` | `6` | `14 bit` | `LEDC_USE_XTAL_CLK` (`40 MHz`) |

Ba điểm cần phân biệt rõ ngay từ bảng này:

- **Nhóm tốc độ (*speed group*) không phải là channel:** trên phần cứng ESP32 Classic, ngoại vi LEDC được chia thành **hai cụm phần cứng tách biệt** gọi là nhóm High-Speed (`4` timer + `8` kênh) và nhóm Low-Speed (`4` timer + `8` kênh); hai cụm này có bộ timer độc lập nhau. Trong khi đó, ESP32-S3 và ESP32-C3 chỉ có **duy nhất một cụm** (`4` timer dùng chung cho toàn bộ `8` kênh trên S3 hoặc `6` kênh trên C3).
- Tên gọi *Low-Speed* trên S3 và C3 **không có nghĩa là tần số PWM thấp** — nó chỉ phân biệt cơ chế cập nhật thanh ghi (phần cứng tự cập nhật không cần phần mềm kích hoạt ở High-Speed của Classic, còn Low-Speed cập nhật đồng bộ theo lệnh `update_duty` mà driver Arduino đã làm sẵn cho bạn). S3 và C3 vẫn phát được PWM hàng trăm kHz đến hàng MHz.
- Số **tần số PWM độc lập** chạy đồng thời tối đa bằng số timer: **4 tần số khác nhau** trên ESP32-S3 và ESP32-C3, và **8 tần số khác nhau** trên ESP32 Classic (`4` ở cụm High-Speed, `4` ở cụm Low-Speed).

### Chọn chân cho các ví dụ trong chương

Nhờ GPIO Matrix, tín hiệu LEDC có thể định tuyến tới **bất kỳ chân GPIO nào hỗ trợ đầu ra** — không bị khóa vào vài chân cố định có dấu `~` như trên Arduino UNO. Tuy nhiên, mọi ràng buộc phần cứng của Chương 02 và Chương 06 vẫn giữ nguyên hiệu lực:

- Tránh nhóm chân chỉ-input `GPIO34`, `35`, `36`, `39` trên ESP32 Classic.
- Tránh các chân đang dành cho Flash, PSRAM hoặc cổng USB native (chẳng hạn `GPIO18`/`19` trên C3 SuperMini, `GPIO19`/`20` và `GPIO35–37` trên S3 DevKit N16R8).
- Hạn chế nối tải nhạy (như servo hoặc mạch kích động cơ) vào strapping pin nếu thiết bị không chịu được xung khởi động ngắn lúc chip boot (xem §01.4 và §02.4–02.7).

Để nhất quán với Chương 06, các ví dụ trong chương này dùng cùng cụm ba chân an toàn sau:

| Board và mục tra cứu | `LED_PIN` | `SERVO_PIN` (hoặc `PIN_B`) | `FAN_PIN` |
|---|---:|---:|---:|
| ESP32 Classic 30P (§02.4) | `23` | `18` | `19` |
| ESP32-S3 DevKit N16R8 (§02.5) | `4` | `5` | `6` |
| ESP32-S3 SuperMini N4R2 (§02.6) | `4` | `5` | `6` |
| ESP32-C3 SuperMini (§02.7) | `3` | `10` | `1` |

Code trong chương đặt sẵn hằng chân cho ESP32 Classic 30P; nếu dùng board khác, bạn chỉ cần đổi các hằng chân tương ứng ở đầu chương trình và giữ nguyên cấu hình PlatformIO từ Chương 02.

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — KHÔNG CẤP NGUỒN TẢI DÒNG LỚN TỪ CHÂN GPIO**
>
> Chân GPIO của ESP32 chỉ là ngõ ra tín hiệu `3,3 V` công suất rất nhỏ. Với LED đơn, luôn mắc nối tiếp điện trở hạn dòng `220 Ω – 330 Ω` để giữ dòng ở mức an toàn vài miliampe (dòng khuyến nghị của mỗi chân nằm trong khoảng vài mA đến khoảng `20 mA`, giới hạn tuyệt đối của chân không vượt quá `40 mA` và tổng dòng cả nhóm chân cũng bị giới hạn). Tuyệt đối không nối trực tiếp động cơ DC, cuộn rơ-le, dây LED công suất hay nguồn lực của servo/quạt vào chân GPIO — dòng quá lớn hoặc xung cảm ứng ngược có thể làm hỏng tầng xuất GPIO hoặc gây sập nguồn chip.

---

## 08.4. API LEDC cốt lõi và điều khiển độ sáng LED

Trong Arduino-ESP32 `3.3.12`, toàn bộ hàm LEDC và `analogWrite()` đã được khai báo sẵn qua `#include <Arduino.h>` — bạn không cần cài thư viện ngoài.

> **Lưu ý khi đọc tài liệu cũ trên mạng (bản 2.x vs 3.x):** Ở Arduino-ESP32 phiên bản `2.x` trở về trước, người lập trình phải tự chọn số `channel` và gọi cặp hàm `ledcSetup(channel, freq, res)` + `ledcAttachPin(pin, channel)`, rồi truyền số `channel` vào `ledcWrite()`. Kể từ phiên bản `3.0` (bao gồm bản khóa `3.3.12` của sách này), hai hàm cũ đó **đã bị loại bỏ**. Phần cứng LEDC bên trong chip không hề thay đổi, nhưng **chính framework Arduino-ESP32 nay đứng ra che đi lớp chọn kênh và timer**: API xoay quanh **số chân GPIO** (`ledcAttach()`, `ledcWrite()`, `ledcRead()`, `ledcDetach()`), còn framework tự tìm kênh trống và tự tái sử dụng timer có cùng `(freq, resolution)`. Cơ chế tự động này giúp code gọn hơn nhiều, nhưng cũng kéo theo một hệ quả quan trọng khi đổi tần số trên nhiều chân mà ta sẽ mổ xẻ kỹ ở mục 08.6.

### Chiến lược chủ đạo: bộ API LEDC lõi

Trong hầu hết các ứng dụng thực tế trên ESP32, **bộ API LEDC lõi nên là lựa chọn mặc định của bạn**. Nó tường minh cả ba thông số (chân, tần số, độ phân giải), báo lỗi rõ ràng qua giá trị trả về và không ẩn chứa biến cấu hình toàn cục ngầm.

Bốn hàm dùng thường xuyên nhất tạo thành một vòng đời gọn gàng:

1. **`bool ledcAttach(uint8_t pin, uint32_t freq, uint8_t resolution)`**
   Gắn `pin` vào một kênh LEDC còn trống, cấu hình tần số `freq` (`Hz`) và độ phân giải `resolution` (`bit`), rồi bắt đầu phát xung trên kênh đó. Hàm trả về `true` nếu thành công và `false` nếu thất bại (chẳng hạn `freq == 0`, vượt giới hạn $f_{\text{PWM}} \cdot 2^N \le f_{\text{clk}}$, hết kênh/timer trống, chân không hợp lệ, **hoặc chân đó đã được gắn LEDC trước đó mà chưa `ledcDetach()`**). Hàm trả về ngay (**non-blocking**). Sau khi `ledcAttach()`, hãy gọi `ledcWrite()` ngay để đặt giá trị duty ban đầu xác định.

2. **`bool ledcWrite(uint8_t pin, uint32_t duty)`**
   Cập nhật độ rộng xung của `pin`. Giá trị `duty` nằm từ `0` (tắt hẳn, `0%`) đến `maxDuty = (1UL << resolution) - 1` (sáng tối đa, `100%`). Hàm trả về `true` nếu chân đã gắn LEDC và cập nhật thành công, `false` nếu chân chưa được attach. Lời gọi **non-blocking**: phần cứng sẽ chốt duty mới vào chu kỳ PWM và tự giữ nguyên mức đó cho tới lần `ledcWrite()` tiếp theo.
   *Chi tiết cần biết ở `3.3.12`:* Với `resolution ≥ 2`, khi bạn truyền `duty >= (1UL << resolution) - 1` (ví dụ `255` ở `8 bit`), Arduino-ESP32 `3.3.12` tự nâng giá trị ghi xuống phần cứng lên `2^resolution` (`256`) để tín hiệu giữ mức HIGH liên tục `100%` thực sự, không bị một nhịp rơi xuống LOW cực ngắn ở cuối chu kỳ. Hệ quả là nếu gọi `ledcRead(pin)` ngay sau `ledcWrite(pin, 255)`, bạn sẽ đọc về `256` chứ không phải `255`.

3. **`uint32_t ledcChangeFrequency(uint8_t pin, uint32_t freq, uint8_t resolution)`**
   Đổi tần số và độ phân giải trên timer đang gắn với `pin` ngay khi chương trình đang chạy. Trả về tần số thực tế phần cứng đạt được (`Hz`), hoặc `0` nếu thất bại (chân chưa attach, `freq == 0`, hoặc cặp `freq`/`resolution` không hợp lệ). **Ràng buộc quan trọng:** vì hàm sửa trực tiếp timer phần cứng, mọi chân khác đang dùng chung timer đó cũng bị đổi theo (xem chi tiết ở mục 08.6).

4. **`bool ledcDetach(uint8_t pin)`**
   Ngắt `pin` khỏi LEDC, giải phóng kênh (và giải phóng cả timer nếu không còn kênh nào khác dùng timer ấy), đưa chân về trạng thái không còn do LEDC điều khiển. Dùng hàm này khi muốn trả chân về GPIO thường (`pinMode`/`digitalWrite`) hoặc trước khi gọi lại `ledcAttach()` với cấu hình hoàn toàn mới.

Ngoài bốn hàm chính, có hai hàm đọc kiểm tra rất gọn:

- **`uint32_t ledcRead(uint8_t pin)`** — trả về giá trị duty hiện tại trong thanh ghi phần cứng (`0` nếu chân chưa attach; trả về `2^resolution` khi đang ở mức `100%` với `resolution ≥ 2`).
- **`uint32_t ledcReadFreq(uint8_t pin)`** — trả về tần số thực tế của timer (`Hz`). **Cạm bẫy âm thầm trong `3.3.12`:** bên trong hàm này có câu lệnh kiểm tra `if (!ledcRead(pin)) return 0;`. Nghĩa là **khi `duty == 0`, `ledcReadFreq(pin)` luôn trả về `0`** dù timer vẫn đang cấu hình đúng tần số! Nếu muốn kiểm tra tần số thực tế bằng `ledcReadFreq()`, hãy gọi sau khi đã ghi một giá trị `duty > 0`.

### Hai hàm tiện ích bọc trên LEDC: `analogWrite()` và `ledcWriteTone()`

Nếu bạn từng dùng Arduino UNO, chắc hẳn bạn quen với `analogWrite(pin, value)`. Trên ESP32 (`3.3.12`), **`analogWrite()` không phải một cơ chế phần cứng riêng** — nó chỉ là một lớp proxy gọi thẳng sang `ledcAttach()` và `ledcWrite()` với tham số mặc định `1 000 Hz`, `8 bit`:

```cpp
// API snippet — dùng nhanh tương đương Arduino truyền thống (mặc định 1000 Hz, 8 bit)
// Đặt trong setup() hoặc loop(); không cần gọi pinMode() hay ledcAttach() trước.
analogWrite(LED_PIN, 128);  // Tự gọi ledcAttach(LED_PIN, 1000, 8) lần đầu, rồi ledcWrite(LED_PIN, 128)
```

Tiện là vậy, nhưng ngay khi cần đổi tần số hoặc độ phân giải, bộ đôi đi kèm `analogWriteFrequency(pin, freq)` và `analogWriteResolution(pin, res)` lại có hành vi dễ gây nhầm: ngoài việc gọi `ledcChangeFrequency()` cho `pin` nếu chân đã attach (kéo theo mọi chân cùng timer), chúng còn **thay đổi luôn biến mặc định toàn cục** cho mọi chân gọi `analogWrite()` về sau. Vì thế, chỉ nên dùng `analogWrite()` cho thí nghiệm cực nhanh một chân LED ở `1 kHz / 8 bit`; mọi trường hợp khác hãy dùng thẳng `ledcAttach()` và `ledcWrite()`.

Tương tự, **`uint32_t ledcWriteTone(uint8_t pin, uint32_t freq)`** cũng là một hàm tiện ích proxy bọc trên LEDC dành cho còi thụ động (*passive buzzer*): truyền `freq > 0` để phát sóng vuông xấp xỉ `50%` và `freq = 0` để tắt tiếng. Tuy nhiên, nó vừa **bắt buộc phải gọi `ledcAttach()` trước**, vừa tự động cấu hình lại timer của chân sang cố định **`10 bit`** tại `freq` mới (nên thừa kế trọn vẹn rủi ro đụng timer chung và còn âm thầm thay đổi độ phân giải mà không hiện ra ở tham số gọi hàm). Vì lý do đó, các đoạn mã trong sách không dùng `ledcWriteTone()` mà đi thẳng bằng bộ API LEDC lõi (`ledcChangeFrequency()` + `ledcWrite()`, xem mục 08.6).

### Ví dụ 1 — Điều khiển độ sáng LED (Complete example)

Mắc một LED thường nối tiếp với điện trở `220 Ω – 330 Ω` từ `LED_PIN` về `GND` như Hình 08.6. Với LED đỏ hoặc xanh lá phổ thông ($V_f \approx 2{,}0\text{ V}$) và điện trở `220 Ω`, dòng khi ở mức HIGH chỉ khoảng $(3{,}3 - 2{,}0) / 220 \approx 5{,}9\text{ mA}$ — đủ sáng rõ và rất an toàn cho mọi chân GPIO.

![Sơ đồ mạch LED nối tiếp điện trở 220-330 ohm vào chân PWM của ESP32](images/08-06-led-circuit.svg)

*Hình 08.6 — Mạch LED cho Ví dụ 1. Mắc kiểu Active HIGH: chân dài (Anode) về phía điện trở và GPIO, chân ngắn hoặc cạnh vát (Cathode) về GND.*

Chương trình hoàn chỉnh dưới đây thay thế nội dung `src/main.cpp` trong project PlatformIO của Chương 03 (giữ cấu hình board tương ứng ở Chương 02). Nó tăng rồi giảm duty tuyến tính từ `0` đến `255` bằng `millis()` (kỹ thuật non-blocking đã học ở Chương 05) ở tần số `5 000 Hz`, độ phân giải `8 bit`:

```cpp
// Complete example — Ví dụ 1: Quét độ sáng LED tuyến tính bằng LEDC (5 kHz, 8 bit)
// Thay toàn bộ src/main.cpp. Đổi LED_PIN theo bảng ở mục 08.3 nếu không dùng Classic 30P.
#include <Arduino.h>

constexpr uint8_t LED_PIN = 23;         // Classic: 23 | S3: 4 | C3: 3
constexpr uint32_t PWM_FREQ_HZ = 5000;  // 5 kHz: không nhấp nháy mắt thường
constexpr uint8_t PWM_RES_BITS = 8;     // 8 bit: duty 0..255
constexpr uint32_t MAX_DUTY = (1UL << PWM_RES_BITS) - 1;
constexpr uint32_t STEP_INTERVAL_MS = 8;

uint32_t lastStepMs = 0;
int32_t duty = 0;
int32_t direction = 1;  // +1 tăng dần, -1 giảm dần

void setup() {
  Serial.begin(115200);

  if (!ledcAttach(LED_PIN, PWM_FREQ_HZ, PWM_RES_BITS)) {
    Serial.println("Loi: khong khoi tao duoc LEDC cho LED_PIN.");
    while (true) {
      delay(1000);
    }
  }

  ledcWrite(LED_PIN, 0);
  Serial.println("LEDC san sang o 5 kHz, 8 bit.");
}

void loop() {
  const uint32_t now = millis();
  if (now - lastStepMs < STEP_INTERVAL_MS) {
    return;
  }
  lastStepMs = now;

  ledcWrite(LED_PIN, static_cast<uint32_t>(duty));

  duty += direction;
  if (duty >= static_cast<int32_t>(MAX_DUTY)) {
    duty = MAX_DUTY;
    direction = -1;
  } else if (duty <= 0) {
    duty = 0;
    direction = 1;
  }
}
```

Khi chạy Ví dụ 1, bạn sẽ thấy LED sáng dần lên rồi tắt dần trong chu kỳ khoảng `4 giây` (`255 × 8 ms ≈ 2,04 s` mỗi chiều). Nhưng nếu quan sát kỹ, bạn sẽ nhận ra một điều hơi "lạ":

- Trong khoảng đầu (`duty` từ `0` lên `50`, tức mới `20%` công suất), LED đã sáng vọt lên rất nhanh.
- Trong nửa sau (`duty` từ `128` lên `255`), mắt bạn gần như chỉ thấy LED sáng thêm một chút rất ít — cảm giác đèn bị "đứng" ở mức sáng chói suốt nửa thời gian.

### Tại sao cần bù gamma khi làm mờ LED?

Nguyên nhân không nằm ở ESP32 hay LED — công suất quang học của LED gần như tỷ lệ thuận với duty cycle. Nguyên nhân nằm ở **mắt người**: thị giác cảm nhận độ sáng theo đường cong phi tuyến gần với hàm lũy thừa (định luật cảm nhận gần tương đương đường cong gamma khoảng `2,2`). Mắt cực nhạy với thay đổi nhỏ trong bóng tối, nhưng kém nhạy hơn nhiều khi nguồn sáng đã mạnh.

![Biểu đồ cảm nhận độ sáng phi tuyến của mắt và đường cong bù gamma](images/08-07-gamma-perception.svg)

*Hình 08.7 — (A) Khi tăng duty tuyến tính, mắt cảm nhận gần `50%` độ sáng ngay tại `20%` duty. (B) Áp dụng đường bù gamma ($\text{duty} \propto \text{mức}^{2{,}2}$) giúp các bước chia dày ở vùng tối và thưa dần ở vùng sáng, tạo cảm giác mượt đều.*

Để sửa điều này mà không cần tính hàm `pow()` phức tạp mỗi lần lặp, ta dùng một **hàm ánh xạ gọn có bù gamma** (nhận mức sáng cảm nhận từ `0` đến `100%`, trả về duty tương ứng cho độ phân giải bất kỳ). Đây là đoạn mã dùng lại được:

```cpp
// Reusable snippet — Ánh xạ mức sáng cảm nhận (0..100%) sang duty PWM có bù gamma (~2.0)
// Chép hàm này lên trên setup(). Dùng phép xấp xỉ bậc hai bằng số nguyên, không cần math.h.
uint32_t brightnessPercentToDuty(uint8_t percent, uint8_t resolutionBits) {
  const uint32_t maxDuty = (1UL << resolutionBits) - 1;
  if (percent >= 100) {
    return maxDuty;
  }
  // Xấp xỉ gamma = 2.0 bằng số nguyên 64 bit (tránh tràn cả ở 20 bit): (percent^2 * maxDuty + 5000) / 10000
  const uint64_t scaled = static_cast<uint64_t>(percent) * percent;
  return static_cast<uint32_t>((scaled * maxDuty + 5000ULL) / 10000ULL);
}
```

Đổi Ví dụ 1 sang dùng `10 bit` (`PWM_RES_BITS = 10`, vẫn ở `5 kHz` — hoàn toàn hợp lệ trên cả bốn board) và cho `percent` chạy `0 → 100 → 0` (mỗi bước `20 ms`), rồi thay dòng `ledcWrite(...)` bằng:

```cpp
// Chèn thay thế dòng ledcWrite() trong Ví dụ 1 khi dùng biến percent (0..100)
ledcWrite(LED_PIN, brightnessPercentToDuty(percent, PWM_RES_BITS));
```

Tại `percent = 10%`, hàm trả về `duty = 10 / 1023` (`≈ 1%` công suất thực); tại `percent = 50%`, hàm trả về `duty = 256 / 1023` (`25%`); đến `percent = 100%`, hàm trả về `1023`. Dùng `10 bit` thay vì `8 bit` giúp vùng tối `1–15%` không bị giật cục thành các nấc nhảy từ `0` lên `1` rồi `2`. Mắt bạn sẽ thấy LED thở êm hẳn so với bản quét tuyến tính ban đầu.

---

## 08.5. Khi độ rộng xung là tín hiệu lệnh: RC servo và quạt PWM 4 dây

Cho đến đây, ta nhìn PWM như cách chỉnh năng lượng trung bình. Bây giờ hãy xem hai thiết bị cực kỳ phổ biến dùng chính ngoại vi LEDC của ESP32, nhưng lại đòi hỏi **hai cực cấu hình hoàn toàn trái ngược nhau**:

- **RC servo:** tần số thấp cố định (`50 Hz`), đòi hỏi **độ phân giải cao (`14 bit`)** để căn chính xác độ rộng xung đến từng microgiây.
- **Quạt PWM 4 dây của máy tính:** tần số siêu âm (`25 kHz`), chấp nhận **độ phân giải vừa (`8–10 bit`)** để đánh đổi lấy sự im lặng hoàn toàn.

### 1. RC Servo — độ rộng xung quyết định góc quay

![Động cơ RC servo Hitec HS-322HD cùng đầu cắm ba dây](images/08-08-servo-photo.jpg)

*Hình 08.8 — Một RC servo chuẩn (Hitec HS-322HD) với cáp ba dây: nguồn dương (đỏ), GND (đen/nâu) và dây tín hiệu PWM (vàng/cam). Ảnh của José Luis Gálvez (Digigalos), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Servomotor_01.jpg), [CC BY-SA 2.5](https://creativecommons.org/licenses/by-sa/2.5/).*

Bên trong một RC servo có sẵn động cơ DC, hộp giảm tốc, biến trở đo góc trục và một mạch hồi tiếp kín. Bạn không cấp năng lượng động cơ qua dây tín hiệu; bạn chỉ gửi cho mạch điều khiển bên trong một **tín hiệu lệnh** lặp lại mỗi `20 ms` (`50 Hz`). Mạch servo đo thời gian mức HIGH của từng xung:

- Xung rộng khoảng `1 000 µs` (`1,0 ms`): trục quay về một đầu biên (quy ước `0°`).
- Xung rộng khoảng `1 500 µs` (`1,5 ms`): trục quay về vị trí giữa (`90°`).
- Xung rộng khoảng `2 000 µs` (`2,0 ms`): trục quay về đầu biên còn lại (`180°`).

*(Nhiều servo mini giá rẻ như SG90 dùng dải rộng hơn, khoảng `500–2 400 µs`, để đi hết góc `180°`. Luôn bắt đầu kiểm thử trong vùng an toàn `1 000–2 000 µs` rồi mới mở rộng dần để tránh ép bánh răng chạm chốt cơ khí.)*

Hãy tính thử xem chuyện gì xảy ra nếu ta vô tình dùng độ phân giải mặc định `8 bit` (`256` nấc) ở `50 Hz`:

$$\text{Độ rộng 1 nấc (8 bit)} = \frac{20\,000\text{ }\mu\text{s}}{256} \approx 78{,}1\text{ }\mu\text{s}$$

Toàn bộ vùng điều khiển từ `1 000 µs` đến `2 000 µs` chỉ rộng `1 000 µs`, tức là với `8 bit` bạn chỉ có khoảng `1 000 / 78,1 ≈ 13` vị trí góc khác nhau! Mỗi lần tăng `duty` thêm `1`, cần servo giật phắt một cú khoảng `14°`.

Bây giờ nâng lên **`14 bit`** (`16 384` nấc — trần phần cứng dùng chung cho cả bốn board Classic, S3 và C3 ở `50 Hz`):

$$\text{Độ rộng 1 nấc (14 bit)} = \frac{20\,000\text{ }\mu\text{s}}{16\,384} \approx 1{,}22\text{ }\mu\text{s}$$

Trong cửa sổ `1 000 µs`, bạn có gần **820 nấc** (tương đương `≈ 0,22°/nấc`), mịn hơn cả độ rơ cơ khí của hầu hết bánh răng servo.

![Xung điều khiển servo 50 Hz và so sánh độ mịn 8 bit với 14 bit](images/08-09-servo-pulse.svg)

*Hình 08.9 — (A) Tín hiệu servo ở `50 Hz` chỉ dùng khoảng `5%–10%` chu kỳ `20 ms`. (B) Khi phóng to cửa sổ `1 000–2 000 µs`, `8 bit` chỉ chia được khoảng 13 nấc thô, còn `14 bit` chia tới hơn 800 nấc.*

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — CẤP NGUỒN RIÊNG CHO SERVO**
>
> Một RC servo mini khi bắt đầu quay hoặc bị kẹt trục có thể hút dòng tức thời từ `500 mA` đến hơn `1 A`. Không cấp dây đỏ (`VCC`) của servo từ chân `3,3 V` của board ESP32 — dòng quá tải sẽ làm sập nguồn 3,3 V gây brownout reset liên tục (xem §01.5) hoặc làm hỏng IC ổn áp trên board. Luôn dùng **nguồn `5 V` ngoài** (adapter `5 V ≥ 1 A` hoặc bộ 4 pin AA) cấp cho servo, và **bắt buộc nối chung `GND`** giữa nguồn `5 V`, servo và ESP32. Dây tín hiệu nối vào `SERVO_PIN` có trở kháng vào cao nên chỉ mang dòng điều khiển cỡ microampe và an toàn với GPIO `3,3 V` (hầu hết servo nhận tốt ngưỡng logic HIGH `3,3 V`).
>
> *Thói quen bảo vệ tốt (không bắt buộc):* Dù dây tín hiệu không cần điện trở hạn dòng để servo hoạt động, bạn vẫn có thể mắc nối tiếp một điện trở **`330 Ω – 1 kΩ`** trên đường tín hiệu làm lớp bảo hiểm bảo vệ chân GPIO khi cắm nhầm dây hoặc bật nguồn `5 V` của servo trước khi cấp nguồn cho ESP32. Không nên chọn trị số quá lớn (như `10 kΩ`), vì một số servo có điện trở kéo xuống hoặc tụ lọc đầu vào khiến trở nối tiếp lớn làm sụt mức HIGH `3,3 V`.

![Sơ đồ nối dây an toàn cho RC servo với nguồn 5 V ngoài và GND chung](images/08-10-servo-wiring.svg)

*Hình 08.10 — Mạch nối dây an toàn cho RC servo. Nguồn lực đi riêng từ bộ nguồn `5 V` ngoài vào servo; ESP32 chỉ gửi dây tín hiệu (tùy chọn thêm điện trở bảo vệ `330 Ω – 1 kΩ`) và chia sẻ mốc `GND` chung.*

#### Ví dụ 2 — Điều khiển RC servo theo microgiây và góc (Complete example + Reusable snippet)

Thay vì viết công thức tính tay mỗi lần đổi góc, ta đóng gói hai hàm chuyển đổi nhỏ gọn `pulseUsToDuty()` và `writeServoAngle()` có kẹp biên an toàn. Hai hàm này tách riêng khỏi `loop()` để bạn có thể chép thẳng sang bất kỳ dự án nào.

```cpp
// Complete example — Ví dụ 2: Điều khiển RC servo 50 Hz, 14 bit
// Chú ý: cấp nguồn 5 V riêng cho servo và nối chung GND (Hình 08.10).
#include <Arduino.h>

constexpr uint8_t SERVO_PIN = 18;            // Classic: 18 | S3: 5 | C3: 10
constexpr uint32_t SERVO_FREQ_HZ = 50;       // Chu kỳ 20 000 us
constexpr uint32_t SERVO_PERIOD_US = 20000;
constexpr uint8_t SERVO_RES_BITS = 14;       // 16 384 nấc (~1.22 us/nấc), chạy trên cả 4 board
constexpr uint32_t SERVO_MIN_US = 1000;      // Biên an toàn ban đầu (0°)
constexpr uint32_t SERVO_MAX_US = 2000;      // Biên an toàn ban đầu (180°)

// Reusable snippet — Đổi độ rộng xung (us) sang giá trị duty LEDC (có làm tròn)
uint32_t pulseUsToDuty(uint32_t pulseUs, uint32_t periodUs, uint8_t resolutionBits) {
  if (periodUs == 0) {
    return 0;
  }
  if (pulseUs >= periodUs) {
    return (1UL << resolutionBits) - 1;
  }
  const uint64_t ticksPerPeriod = 1ULL << resolutionBits;
  return static_cast<uint32_t>((static_cast<uint64_t>(pulseUs) * ticksPerPeriod + periodUs / 2) / periodUs);
}

// Reusable snippet — Đặt góc servo 0..180 độ với kẹp biên microgiây an toàn
bool writeServoAngle(uint8_t pin, uint8_t angleDeg) {
  if (angleDeg > 180) {
    angleDeg = 180;
  }
  const uint32_t spanUs = SERVO_MAX_US - SERVO_MIN_US;
  const uint32_t pulseUs = SERVO_MIN_US + (spanUs * angleDeg) / 180UL;
  const uint32_t duty = pulseUsToDuty(pulseUs, SERVO_PERIOD_US, SERVO_RES_BITS);
  return ledcWrite(pin, duty);
}

constexpr uint8_t TARGET_ANGLES[] = {0, 90, 180, 90};
constexpr size_t ANGLE_COUNT = sizeof(TARGET_ANGLES) / sizeof(TARGET_ANGLES[0]);
constexpr uint32_t HOLD_MS = 1200;

size_t angleIndex = 0;
uint32_t lastMoveMs = 0;

void setup() {
  Serial.begin(115200);

  if (!ledcAttach(SERVO_PIN, SERVO_FREQ_HZ, SERVO_RES_BITS)) {
    Serial.println("Loi: khong khoi tao duoc LEDC cho SERVO_PIN.");
    while (true) {
      delay(1000);
    }
  }

  writeServoAngle(SERVO_PIN, 90);  // Đưa về vị trí giữa ngay khi khởi động
  lastMoveMs = millis();
  Serial.println("Servo san sang o 50 Hz, 14 bit (vi tri 90 do).");
}

void loop() {
  const uint32_t now = millis();
  if (now - lastMoveMs < HOLD_MS) {
    return;
  }
  lastMoveMs = now;

  const uint8_t angle = TARGET_ANGLES[angleIndex];
  writeServoAngle(SERVO_PIN, angle);
  Serial.printf("Dat goc servo: %u do\n", angle);

  angleIndex = (angleIndex + 1) % ANGLE_COUNT;
}
```

Kiểm tra nhanh các con số trung gian của `pulseUsToDuty()` ở `14 bit` (`ticksPerPeriod = 16 384`, `periodUs = 20 000`):

- `0°` → `1 000 µs` → `duty = 819` (`≈ 999,8 µs`).
- `90°` → `1 500 µs` → `duty = 1 229` (`≈ 1 500,2 µs`).
- `180°` → `2 000 µs` → `duty = 1 638` (`≈ 1 999,5 µs`).

Phép tính dùng `uint64_t` ở bước nhân giúp công thức không bị tràn ngay cả nếu bạn đem hàm này sang độ phân giải `16–20 bit` trên ESP32 Classic.

### 2. Quạt PWM 4 dây 12 V — cực đối lập ở tần số 25 kHz

Quạt tản nhiệt PC chuẩn 4 dây (Intel *4-Wire PWM Controlled Fans Specification*) có bốn chân theo thứ tự: chân `1` là `GND`, chân `2` là `+12 V`, chân `3` là xung đếm vòng quay *Tachometer* (ngõ ra từ quạt) và chân `4` là **ngõ vào điều khiển PWM**.

Khác với servo `50 Hz`, chuẩn Intel quy định tần số PWM mục tiêu là **`25 kHz`** (dải chấp nhận `21–28 kHz`) để đặt hoàn toàn trên ngưỡng nghe `20 kHz` của tai người. Ở `25 kHz`, nếu kiểm tra theo công thức mục 08.2 trên S3/C3 (`40 MHz / 25 000 = 1 600`), số bit tối đa là **`10 bit`** (`2^10 = 1 024 ≤ 1 600`); còn **`8 bit`** (`256` nấc tốc độ) hay **`10 bit`** (`1 024` nấc) đều chạy ổn định trên cả bốn board.

> **CẢNH BÁO AN TOÀN PHẦN CỨNG — KIỂM TRA ĐIỆN ÁP HỞ MẠCH CHÂN PWM QUẠT 4 DÂY**
>
> Theo đặc tả Intel Rev 1.3, mạch bên trong quạt 4 dây tự kéo chân PWM (chân `4`) lên một điện áp dương nội bộ để khi đứt dây điều khiển, quạt tự quay `100%` tránh quá nhiệt cho CPU. Điện áp kéo lên tối đa cho phép bởi đặc tả là **`5,25 V`** (nhiều quạt đời mới kéo lên `3,3 V`, nhưng nhiều quạt đời cũ hoặc quạt công nghiệp vẫn kéo lên `5 V`).
>
> **Trước khi nối dây PWM của quạt vào chân GPIO `3,3 V` của ESP32:** cấp riêng `12 V` và `GND` cho quạt (chưa nối ESP32), dùng đồng hồ vạn năng đo điện áp giữa chân `4` (PWM) và chân `1` (GND).
> - Nếu điện áp đo được **$\le 3,3\text{ V}$**: có thể nối trực tiếp vào `FAN_PIN` (Hình 08.11A).
> - Nếu điện áp đo được **$> 3,3\text{ V}$** (chẳng hạn `4,5–5,2 V`): **không nối trực tiếp vào GPIO**. Hãy dùng một transistor NPN (`2N2222`) hoặc N-MOSFET tín hiệu nhỏ (`2N7000`) làm tầng kéo xuống kiểu **open-drain** như Hình 08.11B để cách ly điện áp `5 V` khỏi ESP32.

![Hai phương án nối dây an toàn cho quạt PWM 4 dây 12 V](images/08-11-fan-4wire-wiring.svg)

*Hình 08.11 — (A) Nối trực tiếp khi đã đo xác nhận điện áp kéo lên nội bộ chân PWM $\le 3,3\text{ V}$. (B) Tầng đệm open-drain cho quạt kéo lên `5 V`: khi GPIO lên HIGH, transistor dẫn và kéo chân PWM của quạt xuống GND (đảo cực tín hiệu).*

#### Reusable snippet — Điều khiển tốc độ quạt 4 dây 25 kHz (hỗ trợ cả nối trực tiếp lẫn tầng đệm đảo cực)

Đoạn mã sau chỉ cần chép lên trên `setup()`, gọi `initPwmFan()` một lần trong `setup()` rồi gọi `setFanSpeedPercent(0..100)` ở bất cứ đâu trong `loop()`:

```cpp
// Reusable snippet — Điều khiển quạt PWM 4 dây 25 kHz (8 bit, chạy trên cả 4 board)
// Đặt FAN_INVERTED = true nếu dùng mạch đệm open-drain đảo cực ở Hình 08.11B.
constexpr uint8_t FAN_PIN = 19;          // Classic: 19 | S3: 6 | C3: 1
constexpr uint32_t FAN_FREQ_HZ = 25000;  // Chuẩn Intel 25 kHz (vượt ngưỡng nghe)
constexpr uint8_t FAN_RES_BITS = 8;      // 8 bit (tối đa 10 bit trên S3/C3 ở 25 kHz)
constexpr bool FAN_INVERTED = false;     // true khi dùng tầng đệm NPN / N-MOSFET

bool initPwmFan(uint8_t pin) {
  if (!ledcAttach(pin, FAN_FREQ_HZ, FAN_RES_BITS)) {
    return false;
  }
  const uint32_t maxDuty = (1UL << FAN_RES_BITS) - 1;
  // Khởi động ở tốc độ 40% để nhiều quạt PC dễ vượt mô-men khởi động
  const uint32_t duty = (40UL * maxDuty) / 100UL;
  return ledcWrite(pin, FAN_INVERTED ? (maxDuty - duty) : duty);
}

bool setFanSpeedPercent(uint8_t pin, uint8_t percent) {
  if (percent > 100) {
    percent = 100;
  }
  const uint32_t maxDuty = (1UL << FAN_RES_BITS) - 1;
  const uint32_t duty = (static_cast<uint32_t>(percent) * maxDuty) / 100UL;
  const uint32_t dutyOut = FAN_INVERTED ? (maxDuty - duty) : duty;
  return ledcWrite(pin, dutyOut);
}
```

Lưu ý nhỏ về phần cứng quạt thực tế: nhiều quạt PC được thiết kế để không bao giờ dừng hẳn dù nhận `0%` duty (chúng giữ tốc độ tối thiểu khoảng `20–30%` để bảo vệ linh kiện làm mát). Đó là hành vi của mạch điều khiển bên trong quạt, không phải lỗi của PWM trên ESP32.

---

## 08.6. Chia sẻ tài nguyên: cái bẫy hai chân dùng chung một timer

Bây giờ hãy nối ba điều bạn vừa biết lại với nhau: LED chạy `5 kHz`, servo chạy `50 Hz`, quạt chạy `25 kHz`. Điều gì xảy ra khi một dự án dùng nhiều chân PWM cùng lúc?

Hãy nhìn trực tiếp vào cách `ledcAttach()` làm việc bên trong `esp32-hal-ledc.c` của Arduino-ESP32 `3.3.12`. Khi bạn gọi `ledcAttach(pin, freq, resolution)`, driver làm theo đúng hai bước để tiết kiệm timer:

1. Trước hết, nó tìm xem trong cùng nhóm tốc độ đã có **timer nào đang chạy khớp đúng cả hai thông số `(freq, resolution)`** ấy chưa. Nếu có, nó **gắn kênh mới dùng chung timer đó**.
2. Chỉ khi không có timer nào khớp cả hai số, nó mới lấy một timer trống và cấu hình mới.

*Lưu ý:* Driver yêu cầu **khớp chính xác cả `freq` lẫn `resolution`**, chứ không ghép hai chân chỉ vì cùng tích $f_{\text{PWM}} \cdot 2^N$. Chẳng hạn, cặp `(2 000 Hz, 8 bit)` và `(1 000 Hz, 9 bit)` có cùng tích `512 000 Hz` — hay `(4 000 Hz, 8 bit)` và `(1 000 Hz, 10 bit)` cùng tích `1 024 000 Hz` — nhưng vẫn được cấp **hai timer riêng biệt**. Lý do rất đơn giản: một bộ đếm timer chỉ có thể quay vòng tại một mốc duy nhất (`256`, `512` hay `1 024` nhịp), nên không thể đồng thời đếm hết `256` nhịp cho chân này và `512` nhịp cho chân kia.

Cơ chế tiết kiệm timer này rất hợp lý khi bạn điều khiển một dải LED RGB (3 chân cùng `5 kHz, 10 bit` chỉ tốn đúng 1 timer). Nhưng nó tạo ra một **cạm bẫy rất kín** ngay khi bạn gọi `ledcChangeFrequency()` (hoặc `analogWriteFrequency()`, `ledcWriteTone()`) trên một trong các chân đang dùng chung timer.

### Counterexample — Lỗi âm thầm khi đổi tần số trên một chân dùng chung timer

> **Đoạn code dưới đây cố ý minh họa một lỗi phổ biến — KHÔNG chép để dùng trong ứng dụng thật.**

```cpp
// Counterexample — LỖI: PIN_A và PIN_B dùng chung Timer 0, đổi PIN_B làm hỏng PIN_A
#include <Arduino.h>

constexpr uint8_t PIN_A = 23;  // Classic: 23 | S3: 4 | C3: 3
constexpr uint8_t PIN_B = 18;  // Classic: 18 | S3: 5 | C3: 10

void setup() {
  // Bước 1: cả hai cùng (1000 Hz, 8 bit) → Arduino-ESP32 3.3.12 gộp chung Timer 0
  ledcAttach(PIN_A, 1000, 8);
  ledcWrite(PIN_A, 128);  // PIN_A: 1000 Hz, duty = 128 / 256 (50%)

  ledcAttach(PIN_B, 1000, 8);
  ledcWrite(PIN_B, 64);   // PIN_B: 1000 Hz, duty = 64 / 256 (25%)

  // Bước 2: đổi PIN_B sang cấu hình servo 50 Hz, 14 bit
  // LỖI: Timer 0 bị cấu hình lại → PIN_A cũng rơi xuống 50 Hz, 14 bit!
  ledcChangeFrequency(PIN_B, 50, 14);
  ledcWrite(PIN_B, 1229);
}

void loop() {}
```

![Sơ đồ xung đột khi hai chân LEDC dùng chung Timer 0 và một chân đổi tần số](images/08-12-timer-sharing-conflict.svg)

*Hình 08.12 — Trước và sau lời gọi `ledcChangeFrequency(PIN_B, 50, 14)`. Vì `PIN_A` và `PIN_B` cùng lấy nhịp từ Timer 0, `PIN_A` không hề được nhắc tên nhưng vẫn bị kéo xuống `50 Hz`, còn thanh ghi duty cũ `128` của nó nay nằm trên thang `16 384` nên độ sáng tụt thẳng từ `50%` xuống còn `0,78%` và nhấp nháy!*

Điều đáng chú ý nhất là **không có lỗi biên dịch hay giá trị `false` nào xuất hiện**. Mọi hàm đều trả về thành công, nhưng `PIN_A` âm thầm chạy sai cả tần số lẫn độ phân giải (thậm chí thông tin độ phân giải mà driver lưu riêng cho `PIN_A` trong RAM lúc này cũng đã lệch khỏi phần cứng timer).

### Chiến lược mặc định để không bao giờ đụng timer

Hãy nhớ rõ sự phân biệt giữa hai tầng: **Timer** giữ nhịp tần số và độ phân giải, còn **Channel** chỉ là nhánh rẽ (*fork*) lấy nhịp từ một timer để xuất duty cycle riêng — đổi số channel tự thân nó không giải quyết việc dùng chung timer.

Thay vì phải tự nhớ trong đầu xem chân nào đang dùng chung timer với chân nào, bạn có thể áp dụng một **quy tắc rẽ nhánh duy nhất**:

- **Hầu hết mọi trường hợp đổi cấu hình (chiến lược mặc định):** hãy gọi **`ledcDetach(pin)` rồi `ledcAttach(pin, newFreq, newRes)`** thay vì gọi `ledcChangeFrequency()`. Khi `ledcDetach()` chạy, kênh cũ rời khỏi timer cũ mà không hề chạm tới các chân đang ở lại; lời gọi `ledcAttach()` kế tiếp sẽ xin một timer mới phù hợp (miễn chưa vượt trần `4` timer trên S3/C3 hoặc `8` timer trên Classic). Rủi ro làm hỏng chân khác bằng `0`. *Tác dụng phụ phần cứng duy nhất:* vì `ledcDetach()` tạm ngắt chân khỏi GPIO Matrix rồi `ledcAttach()` nối lại, trên dây sẽ có một **khoảng ngắt xung rất ngắn (*glitch/gap*)** ngay lúc chuyển — hoàn toàn vô hại với LED, quạt hay đổi chế độ không thường xuyên.
- **Trường hợp ngoại lệ — phát âm thanh / còi / ứng dụng đổi tần số liên tục:** nếu bạn làm loa, còi quét cao độ hoặc bất kỳ tải nào cần **thay đổi tần số thường xuyên và không muốn có khoảng ngắt sóng**, hãy đi theo con đường **`ledcChangeFrequency()`** — nhưng bắt buộc khởi tạo chân đó ngay từ đầu với một cặp `(freq, resolution)` **khác biệt** với mọi chân PWM cố định khác để nó đứng một mình trên một timer riêng.

```cpp
// Reusable snippet — Chuyển cấu hình PWM của một chân an toàn mà không ảnh hưởng chân khác
// Dùng làm cách mặc định khi không cần đổi tần số liên tục kiểu loa/còi.
// Điều kiện: hệ thống còn ít nhất một timer LEDC trống (tối đa 4 timer trên S3/C3, 8 trên Classic).
bool reattachPwmSafely(uint8_t pin, uint32_t newFreqHz, uint8_t newResBits, uint32_t initialDuty) {
  ledcDetach(pin);  // Rời timer cũ mà không làm thay đổi tần số các chân đang ở lại
  if (!ledcAttach(pin, newFreqHz, newResBits)) {
    return false;
  }
  return ledcWrite(pin, initialDuty);
}
```

```cpp
// Reusable snippet — Phát và đổi cao độ còi thụ động (passive buzzer) bằng API LEDC lõi
// Điều kiện: BUZZER_PIN đã ledcAttach(BUZZER_PIN, 2000, 8) trên một timer riêng không dùng chung chân nào khác.
// Truyền freqHz = 0 để tắt tiếng; dùng cố định 8 bit (duty = 128 là 50%) nên không bị ép ngầm độ phân giải.
bool setBuzzerTone(uint8_t pin, uint32_t freqHz) {
  if (freqHz == 0) {
    return ledcWrite(pin, 0);
  }
  if (ledcChangeFrequency(pin, freqHz, 8) == 0) {
    return false;
  }
  return ledcWrite(pin, 128);  // 50% duty của 8 bit (256 nấc)
}
```

### Đọc thêm — `ledcAttachChannel()` và cách Arduino gộp nhóm tốc độ trên ESP32 Classic

Khi đọc `esp32-hal-ledc.h`, bạn có thể bắt gặp thêm hàm `ledcAttachChannel(pin, freq, resolution, channel)` và tự hỏi liệu tự chọn số `channel` khác nhau (`0` và `1`) có tách được timer hay không.

Câu trả lời là **không trên cùng một cụm phần cứng**: channel chỉ là nhánh rẽ từ timer, nên bên trong `3.3.12`, `ledcAttachChannel()` vẫn tìm và gộp các chân trùng `(freq, resolution)` trong cùng một cụm vào chung một timer.

Điểm thú vị nằm ở cách Arduino-ESP32 đánh số cho riêng **ESP32 Classic**: ở tầng phần cứng, Classic có hai cụm LEDC độc lập là High-Speed (`4` timer, kênh `0–7`) và Low-Speed (`4` timer, kênh `0–7`). Để API Arduino chỉ cần nhận **một tham số `channel` duy nhất** thay vì thêm tham số `speed_mode`, framework chủ ý gộp hai cụm thành dải phẳng `0..15`: kênh `0–7` rơi vào cụm High-Speed, còn kênh `8–15` rơi vào cụm Low-Speed (`group = channel / 8`). Do hai cụm này có hai bộ timer hoàn toàn tách biệt, trên riêng ESP32 Classic việc ép `PIN_A` vào kênh `0` và `PIN_B` vào kênh `8` thực sự có thể tách chúng sang hai timer khác nhau dù ban đầu trùng `(freq, resolution)`.

Tuy nhiên, đây là **mẹo đặc thù riêng từng dòng chip (*board-specific*)**: ESP32-S3 (`0–7`) và ESP32-C3 (`0–5`) đã bỏ cụm High-Speed và chỉ còn một cụm duy nhất, nên đổi số channel hoàn toàn không tách được timer trên S3 và C3. Vì vậy bạn **không nên ưu tiên học hay dựa vào `ledcAttachChannel()`** để quản lý timer; cứ dùng `ledcAttach()` kết hợp quy tắc `ledcDetach()` + `ledcAttach()` ở trên để code chạy nhất quán trên cả bốn board.

### Đọc thêm — Vì sao `ledcChangeFrequency()` không tự "cứu" mình bằng cách chuyển timer?

Nếu nhìn bộ API LEDC bằng con mắt kiến trúc phần mềm, bạn sẽ thấy một sự bất đối xứng khá thú vị: lúc **thêm** (`ledcAttach()`) và lúc **xóa** (`ledcDetach()`), Arduino-ESP32 `3.3.12` đều tự quét bảng tài nguyên để gộp hoặc thu hồi timer; nhưng lúc **sửa** (`ledcChangeFrequency()`), nó lại ghi đè thẳng lên timer cũ mà không kiểm tra xem có chân nào khác đang bám chung hay không.

Thực ra **phần cứng LEDC không hề bị trói tay như vậy**. Ở tầng ESP-IDF bên dưới, driver có sẵn thao tác chuyển liên kết của một channel sang một timer khác (`ledc_bind_channel_timer()`) mà không cần tháo chân khỏi GPIO Matrix. Về mặt kỹ thuật, một lớp wrapper hoàn toàn có thể quét trước trong RAM, chuẩn bị sẵn một timer mới trong lúc sóng cũ vẫn chạy, rồi chuyển kênh sang timer mới trong tích tắc — tránh cả lỗi đụng chân khác lẫn khoảng ngắt dài của `ledcDetach()`. Lý do Arduino-ESP32 `3.3.12` không làm vậy chủ yếu để giữ ngữ nghĩa đơn giản (ai muốn đổi tần số cùng lúc cho cả cụm chân dùng chung timer vẫn làm được bằng một lệnh) và tránh phá hành vi cũ.

Một chi tiết thực tế nữa: ngay cả khi đứng trên timer riêng, `ledcChangeFrequency()` vẫn cấu hình lại và reset bộ đếm timer về `0`, nên chu kỳ đang phát dở có thể bị cắt cụt một nhịp (gãy pha). Với các tải có quán tính vật lý như LED, quạt hay màng loa, điểm gãy một nhịp này thường không gây vấn đề; chỉ với mạch đo xung nhạy cạnh bạn mới cần lưu ý.

---

## 08.7. Vì sao PWM không phải là điện áp analog thực?

Cái tên `analogWrite()` đã gieo một hiểu lầm kéo dài hàng chục năm trong cộng đồng Arduino: rằng gọi `analogWrite(pin, 128)` sẽ làm chân xuất ra một mức điện áp phẳng `1,65 V`.

Nếu bạn cắm đầu đo của một chiếc đồng hồ vạn năng (multimeter) ở thang đo DC vào chân PWM `50%`, màn hình đúng là sẽ hiện xấp xỉ `1,65 V` — bởi vì đồng hồ vạn năng tự lấy trung bình điện áp qua hàng trăm mili giây. Nhưng nếu cắm **dao động ký** (oscilloscope) hoặc dùng một ngõ vào điện tử nhanh để quan sát, sự thật hiện ra ngay lập tức: **chân GPIO không bao giờ dừng lại ở `1,65 V`**. Nó liên tục đóng cắt giữa `0 V` và `3,3 V`.

*(Lưu ý về mô hình lý tưởng: trên dây dẫn vật lý, điện áp luôn là một hàm số liên tục chứ không nhảy dựng đứng trong `0 giây` — do điện dung ký sinh của chân chip và mạch ngoài, mỗi cạnh lên/xuống tốn vài đến vài chục nanogiây và tất nhiên đi lướt qua mức `1,65 V` trong tích tắc ấy. Ở thang thời gian microgiây đến mili giây của chu kỳ PWM, sóng vuông cạnh thẳng đứng là mô hình lý tưởng hóa đủ chính xác để phân tích: gần như toàn bộ thời gian của chu kỳ, tín hiệu vẫn bám ở `0 V` hoặc `3,3 V`.)*

Sự khác biệt này quyết định khi nào PWM đủ dùng và khi nào bạn buộc phải chọn phương án khác:

- **PWM hoạt động xuất sắc** với tải tự tích phân theo thời gian: LED (nhờ lưu ảnh của mắt), thanh nhiệt (nhờ nhiệt dung), động cơ DC/quạt (nhờ quán tính và cuộn cảm), hay thiết bị đọc độ rộng xung như RC servo.
- **PWM thô sẽ thất bại** nếu bạn nối nó vào đầu vào của một mạch khuếch đại âm thanh, một chân tạo điện áp tham chiếu cho bộ so sánh analog, hay một cảm biến/IC đòi hỏi điện áp DC tĩnh ổn định — những mạch đó sẽ nhận trọn một chuỗi sóng vuông `3,3 V` đầy hài tần số cao.

### Mạch lọc thông thấp RC — cầu nối giữa PWM và analog

Bạn có thể biến chuỗi xung PWM thành một điện áp gần phẳng bằng cách cho nó đi qua một **mạch lọc thông thấp RC** gồm một điện trở $R$ nối tiếp với chân PWM và một tụ điện $C$ nối từ đầu ra xuống `GND` như Hình 08.13. Tụ nạp điện qua $R$ khi xung lên HIGH và xả chậm khi xung xuống LOW, giữ điện áp tại nút $V_{\text{out}}$ dao động quanh giá trị trung bình $V_{\text{tb}}$.

![Sơ đồ nối mạch lọc thông thấp RC sau chân PWM của ESP32](images/08-13-rc-filter-circuit.svg)

*Hình 08.13 — Mạch lọc thông thấp RC bậc một. Chẳng hạn với PWM `25 kHz` (`T = 40 µs`), cặp `R = 10 kΩ` và `C = 100 nF` tạo hằng số thời gian $\tau = R \cdot C = 1\text{ ms}$ (gấp 25 lần chu kỳ xung), giúp tụ làm phẳng phần lớn sóng vuông tại nút $V_{\text{out}}$.*

![So sánh sóng vuông PWM thô, PWM sau mạch lọc thông thấp RC và ngõ ra DAC phẳng](images/08-14-pwm-vs-rc-vs-dac.svg)

*Hình 08.14 — Cùng mục tiêu `1,65 V`: (1) PWM thô luôn đóng cắt `0 V ↔ 3,3 V` (mô hình lý tưởng); (2) thêm mạch lọc thông thấp RC ở Hình 08.13 giúp san phẳng bớt nhưng vẫn còn gợn sóng (ripple) và trễ đáp ứng; (3) DAC thực xuất thẳng điện áp liên tục phẳng.*

Tuy nhiên, lọc RC luôn có **hai đánh đổi cố hữu**:

1. **Gợn sóng (*ripple*) vs tốc độ phản hồi:** nếu chọn hằng số thời gian $\tau = R \cdot C$ lớn (ví dụ gấp nhiều lần chu kỳ PWM) để điện áp thật phẳng, đầu ra sẽ mất nhiều thời gian để leo lên mức mới mỗi khi bạn đổi duty. Ngược lại, muốn đầu ra phản hồi nhanh thì gợn sóng răng cưa lại lớn. (Tăng tần số PWM giúp giảm gợn sóng, nhưng lại gặp giới hạn đánh đổi độ phân giải ở mục 08.2.)
2. **Trở kháng ra lớn:** điện áp sau lọc RC rất yếu dòng — nếu nối trực tiếp tải rút dòng qua nó, điện áp sẽ sụt mạnh trừ khi có thêm tầng đệm op-amp.

Nếu bạn chỉ cần một mức điện áp DC thay đổi chậm (ví dụ đặt ngưỡng cho mạch so sánh hoặc ngõ vào trở kháng cao) — đặc biệt khi đang dùng **ESP32-S3** hoặc **ESP32-C3** vốn không có DAC tích hợp — đoạn mã dưới đây dùng cấu hình **`25 kHz`, `10 bit`** ($25\,000 \times 1\,024 = 25,6\text{ MHz} \le 40\text{ MHz}$) chạy nhất quán trên cả bốn board kết hợp với mạch lọc RC `10 kΩ / 100 nF` ở Hình 08.13:

```cpp
// Reusable snippet — Tạo điện áp DC gần phẳng trên cả 4 board bằng PWM 25 kHz (10 bit) + mạch lọc RC
// Yêu cầu phần cứng: mắc mạch lọc thông thấp RC (R = 10 kΩ nối tiếp, C = 100 nF xuống GND — Hình 08.13).
// Chân gợi ý an toàn (mục 08.3): GPIO23 (Classic), GPIO4 (S3 DevKit/SuperMini), GPIO3 (C3 SuperMini).
// Lưu ý: đợi tối thiểu ~5 ms (5τ) sau mỗi lần đổi mức để tụ nạp ổn định; không nối tải trở kháng thấp trực tiếp sau lọc RC.
constexpr uint32_t PWM_RC_FREQ_HZ   = 25000;
constexpr uint8_t  PWM_RC_RES_BITS  = 10;
constexpr uint32_t PWM_RC_MAX_DUTY  = (1UL << PWM_RC_RES_BITS) - 1U;  // 1023

bool initPwmRcDac(uint8_t pin) {
  if (!ledcAttach(pin, PWM_RC_FREQ_HZ, PWM_RC_RES_BITS)) {
    return false;
  }
  return ledcWrite(pin, 0);
}

bool pwmRcWriteMillivolts(uint8_t pin, uint32_t targetMv, uint32_t vccMv = 3300) {
  if (vccMv == 0) {
    return false;
  }
  uint32_t duty = PWM_RC_MAX_DUTY;
  if (targetMv < vccMv) {
    duty = static_cast<uint32_t>(
        (static_cast<uint64_t>(targetMv) * PWM_RC_MAX_DUTY + (vccMv / 2U)) / vccMv);
  }
  return ledcWrite(pin, duty);
}
```

Khi bài toán không chấp nhận độ trễ nạp tụ hay gợn sóng còn dư của lọc RC, một số vi điều khiển tích hợp hẳn bộ **DAC** (*Digital-to-Analog Converter*) để tạo trực tiếp điện áp analog phẳng mà không cần đóng cắt PWM. Trong bốn board của sách này, **chỉ ESP32 Classic có hai kênh DAC tích hợp**, còn ESP32-S3 và ESP32-C3 không có. Chúng ta sẽ khảo sát kỹ DAC và đối chiếu trực tiếp nó với PWM qua lọc RC ở **Chương 09**.

Và cũng cần nhớ một ranh giới nữa: LEDC rất giỏi cho LED, servo, quạt và các xung độc lập thông thường, nhưng nếu bạn cần điều khiển mạch cầu H công suất lớn với **cặp xung nghịch pha đồng bộ**, **khoảng trễ chết (*dead time*)** để hai transistor không bao giờ chập nguồn cùng lúc, hay tự ngắt tức thời khi có tín hiệu quá dòng, đó là lãnh địa của ngoại vi chuyên dụng **MCPWM** ở **Chương 20**.

---

## 08.8. Chuyện thật — Từ sọc đen trên camera đến tiếng rít của cuộn cảm

Nếu từng giơ điện thoại quay phim màn hình một chiếc laptop cũ đang hạ độ sáng thấp, hoặc quay đèn hậu LED của một chiếc ô tô chạy phía trước, rất có thể bạn đã thấy những dải sọc đen dày đặc chạy ngang khung hình — dù mắt thường nhìn thấy đèn vẫn sáng bình thường.

Thủ phạm chính là **tần số PWM dimming quá thấp**. Để giảm chi phí mạch điều khiển đèn nền hoặc đèn LED ô tô, nhiều nhà sản xuất từng chạy PWM chỉ ở mức `100–400 Hz`. Mắt thường khó nhận ra từng nhịp chớp ở `240 Hz` khi nhìn tĩnh, nhưng khi đảo mắt nhanh (hiệu ứng cầu vồng/vệt chấm) hoặc khi cảm biến màn trập cuốn (*rolling shutter*) của camera quét từng hàng điểm ảnh trong vài mili giây, một số hàng ảnh rơi đúng lúc LED đang bật và các hàng tiếp theo rơi đúng lúc LED đang tắt — tạo thành các vệt tối sáng rõ rệt. Với một bộ phận người nhạy cảm, PWM tần số thấp ở độ sáng yếu còn gây mỏi mắt và đau đầu. Đó là lý do các thế hệ màn hình OLED điện thoại gần đây bắt đầu quảng bá mạnh thông số PWM cao hơn (`1 920 Hz`, `2 160 Hz` hoặc cao hơn) kết hợp điều chỉnh dòng DC ở vùng sáng cao.

![Đầu cắm quạt CPU 4 chân PWM trên máy trạm System76 Thelio Mira](images/08-15-cpu-fan-4pin.jpg)

*Hình 08.15 — Đầu cắm quạt CPU 4 chân theo chuẩn PWM trên máy trạm System76 Thelio Mira. Dây thứ tư truyền tín hiệu PWM ở `25 kHz` để tách hẳn khỏi dải nghe của tai người. Ảnh của System76, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:S76-tech-docs_thelio-mira-r1.0_cpu-fan-connectors.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Một câu chuyện kỹ thuật nổi tiếng không kém nằm ngay bên trong thùng máy tính để bàn. Ở thế hệ quạt 3 dây đời cũ, bo mạch chủ giảm tốc độ quạt bằng cách hạ điện áp DC cấp vào (`12 V` xuống `7 V` hoặc `5 V`), hoặc đóng cắt PWM ở tần số thấp vài chục đến vài trăm hertz. Khi hạ điện áp quá thấp, quạt dễ không thắng nổi ma sát khởi động; còn khi dùng PWM vài trăm hertz đến vài kilohertz trên dây nguồn, dòng điện giật cục chạy qua cuộn dây đồng của động cơ làm lõi sắt và dây quấn rung cơ học theo đúng tần số PWM — phát ra tiếng **rít hoặc ù khó chịu** (*motor noise* / *coil whine*), vì `1–10 kHz` lại nằm ngay vùng tai người nhạy cảm nhất!

Khi xây dựng đặc tả **4-Wire PWM Controlled Fans** (Rev 1.3), các kỹ sư Intel tách nguồn `12 V` ổn định khỏi dây tín hiệu điều khiển thứ tư và ấn định tần số PWM chuẩn là **`25 kHz`** (cho phép `21–28 kHz`). Con số `25 kHz` không hề ngẫu nhiên: nó nằm vừa đủ cao trên ngưỡng nghe lý thuyết `20 kHz` của tai người để triệt tiêu tiếng rít nghe được, nhưng vẫn đủ thấp để mạch công suất nhỏ bên trong trục quạt đóng cắt gọn gàng mà không tăng tổn hao chuyển mạch.

Con số bạn gõ vào tham số `freq` của `ledcAttach()` chưa bao giờ chỉ là một con số phần mềm vô tri — nó trực tiếp quyết định thứ mắt bạn nhìn thấy, camera bạn ghi lại và tai bạn nghe được.

---

## 08.9. Tổng kết và tra cứu nhanh

Phần này tổng hợp kiến thức cốt lõi, API và danh mục đoạn mã của Chương 08 để bạn có thể tra cứu trực tiếp khi thiết kế hoặc viết firmware mà không cần đọc lại cả chương.

### 1. Kiến thức cốt lõi và nguyên tắc chọn thông số

- **Bản chất PWM:** chân GPIO vẫn chỉ xuất `0 V` và `3,3 V`. PWM điều khiển **tỷ lệ thời gian bật** ($D = t_{\text{on}} / T$) cho tải có quán tính (LED, quạt) hoặc **độ rộng xung tuyệt đối** ($t_{\text{on}}$ theo µs) cho thiết bị đọc xung lệnh (RC servo). PWM thô **không** tạo ra điện áp analog phẳng.
- **Ràng buộc tần số – độ phân giải:** luôn kiểm tra $f_{\text{PWM}} \times 2^N \le f_{\text{clk}}$ trước khi chọn thông số.
  - **ESP32 Classic:** APB `80 MHz`, trần `20 bit`, **8 timer / 16 kênh** (2 nhóm độc lập: `ch 0–7` và `ch 8–15`).
  - **ESP32-S3:** XTAL `40 MHz` mặc định (`3.3.12`), trần `14 bit`, **4 timer / 8 kênh** (1 nhóm).
  - **ESP32-C3:** XTAL `40 MHz` mặc định (`3.3.12`), trần `14 bit`, **4 timer / 6 kênh** (1 nhóm).
- **Mức chọn an toàn chạy nhất quán trên cả bốn board:**
  - LED sáng/mờ mượt: `5 000 Hz`, `10 bit` (hoặc `8 bit` đơn giản).
  - RC servo: `50 Hz`, `14 bit` (`1,22 µs/nấc`; `8 bit` quá thô).
  - Quạt PWM 4 dây chuẩn Intel: `25 000 Hz`, `8 bit` hoặc `10 bit`.
- **Chiến lược API:** ưu tiên bộ **LEDC lõi** (`ledcAttach`, `ledcWrite`, `ledcDetach`). Chỉ xem `analogWrite()` và `ledcWriteTone()` là hàm tiện ích bọc trên LEDC cho tình huống đơn lẻ.
- **Quy tắc chống đụng timer:** hai chân gọi `ledcAttach()` với cùng `(freq, resolution)` trong cùng cụm phần cứng sẽ **dùng chung một timer** (channel chỉ là nhánh rẽ từ timer để giữ duty riêng). **Quy tắc rẽ nhánh:** nếu làm loa, còi hoặc ứng dụng đổi tần số liên tục không muốn ngắt sóng thì dùng `ledcChangeFrequency()` trên một timer riêng; mọi trường hợp đổi cấu hình khác cứ dùng **`ledcDetach()` rồi `ledcAttach()`** (rủi ro đụng chân khác = `0`, chỉ có khoảng ngắt xung rất ngắn lúc chuyển).
- **An toàn điện cứng:** LED luôn cần điện trở nối tiếp `220–330 Ω`; RC servo phải dùng nguồn `5 V` riêng + chung `GND` (tùy chọn thêm trở bảo vệ `330 Ω – 1 kΩ` trên dây tín hiệu); quạt PWM 4 dây phải đo điện áp hở mạch chân PWM trước khi nối — nếu `> 3,3 V` phải qua tầng đệm open-drain.

### 2. Bảng tra cứu API (Arduino-ESP32 `3.3.12`, `#include <Arduino.h>`)

Mọi hàm dưới đây đều trả về ngay (**non-blocking**); sau khi ghi cấu hình thành công, phần cứng LEDC tự duy trì sóng xung liên tục ở nền.

| API và chữ ký | Công dụng & giá trị trả về | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `bool ledcAttach(uint8_t pin, uint32_t freq, uint8_t resolution)` | Gắn chân vào kênh LEDC trống, tự chọn/tái sử dụng timer. Trả `true` nếu thành công, `false` nếu lỗi. | **Trả `false` nếu `pin` đã attach trước đó** (phải `ledcDetach()` trước). Trả `false` nếu `freq == 0`, vượt $f_{\text{PWM}} \cdot 2^N \le f_{\text{clk}}$ hoặc hết kênh/timer. Nên gọi `ledcWrite()` ngay sau đó để đặt duty ban đầu xác định. |
| `bool ledcWrite(uint8_t pin, uint32_t duty)` | Đặt độ rộng xung từ `0` đến `(1UL << resolution) - 1`. Trả `true` nếu thành công, `false` nếu chân chưa attach. | Với `resolution ≥ 2`, ghi `duty >= maxDuty` được tự động nâng thành `2^resolution` để giữ HIGH `100%` thực sự (nên `ledcRead()` trả về `2^resolution`). |
| `uint32_t ledcChangeFrequency(uint8_t pin, uint32_t freq, uint8_t resolution)` | Đổi tần số và độ phân giải của timer gắn với `pin`. Trả tần số thực tế (`Hz`) hoặc `0` nếu lỗi. | **Sửa trực tiếp timer phần cứng → mọi chân dùng chung timer đó bị đổi tần số & sai tỷ lệ duty âm thầm.** Chỉ dùng khi làm loa/còi hoặc cần đổi tần số liên tục trên một timer riêng; mọi trường hợp khác cứ `ledcDetach()` rồi `ledcAttach()`. |
| `bool ledcDetach(uint8_t pin)` | Ngắt chân khỏi LEDC, giải phóng kênh (và timer nếu không còn kênh nào dùng). Trả `true`/`false`. | Bắt buộc gọi trước khi trả chân về `pinMode`/`digitalWrite` hoặc khi muốn `ledcAttach()` lại chân đó sang cấu hình mới. |
| `uint32_t ledcRead(uint8_t pin)` | Đọc giá trị duty hiện tại trong thanh ghi phần cứng (`0` nếu chưa attach). | Ở mức `100%` với `resolution ≥ 2`, trả về `2^resolution` (ví dụ `256` ở `8 bit`) chứ không phải `255`. |
| `uint32_t ledcReadFreq(uint8_t pin)` | Đọc tần số thực tế của timer (`Hz`), `0` nếu lỗi. | **Bẫy âm thầm:** khi `duty == 0`, hàm luôn trả về `0` dù timer đang chạy bình thường! Chỉ đọc đúng sau khi ghi `duty > 0`. |
| `void analogWrite(uint8_t pin, int value)` | Hàm tiện ích bọc LEDC: tự `ledcAttach(pin, 1000, 8)` lần đầu rồi ghi `value` (`0..255`). | Không báo lỗi nếu hết kênh/timer. Dùng kèm `analogWriteFrequency()`/`analogWriteResolution()` vừa đổi biến mặc định toàn cục vừa ảnh hưởng chân dùng chung timer. |
| `uint32_t ledcWriteTone(uint8_t pin, uint32_t freq)` | Hàm tiện ích proxy phát sóng vuông ~50% (`freq == 0` để tắt). Trả tần số thực tế hoặc `0`. | **Phải gọi `ledcAttach()` trước.** Âm thầm ép timer của chân sang cố định `10 bit` và đổi luôn mọi chân dùng chung timer — nên ưu tiên dùng thẳng `ledcChangeFrequency()` + `ledcWrite()`. |

### 3. Bảng tra cứu snippet theo nhu cầu

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Làm mờ LED nhanh trên một chân duy nhất | `analogWrite(LED_PIN, value)` | Không cần setup; mặc định `1 kHz`, `8 bit` (`0..255`). | 08.4 · API snippet `analogWrite()` |
| Chỉnh độ sáng LED không nhấp nháy (`5 kHz`) bằng LEDC chuẩn | `ledcAttach()` + `ledcWrite()` | Mắc LED + điện trở `220–330 Ω` về GND. Chạy hoàn chỉnh, non-blocking bằng `millis()`. | 08.4 · Ví dụ 1 (Complete example) |
| Chỉnh độ sáng LED mượt theo cảm nhận mắt người (`0..100%`) | `brightnessPercentToDuty(percent, resBits)` | Khuyến nghị `10 bit` ở `5 kHz`. Xấp xỉ gamma bằng số nguyên, không cần `math.h`. | 08.4 · Reusable snippet `brightnessPercentToDuty()` |
| Điều khiển góc RC servo (`0–180°`) hoặc theo độ rộng xung (`µs`) | `pulseUsToDuty()` + `writeServoAngle()` | `50 Hz`, **`14 bit`**, nguồn `5 V` riêng + chung `GND`. Kẹp biên an toàn `1 000–2 000 µs`. | 08.5 · Ví dụ 2 (`pulseUsToDuty`, `writeServoAngle`) |
| Điều khiển tốc độ quạt PC 4 dây `12 V` không gây tiếng rít | `initPwmFan()` + `setFanSpeedPercent()` | `25 kHz`, `8 bit`. Đo chân PWM hở mạch trước; đặt `FAN_INVERTED = true` nếu dùng mạch đệm open-drain cho pull-up `5 V`. | 08.5 · Reusable snippet `initPwmFan()` & `setFanSpeedPercent()` |
| Phát và đổi cao độ còi thụ động (*passive buzzer*) không ngắt sóng | `setBuzzerTone(pin, freqHz)` (`ledcChangeFrequency()` + `ledcWrite()`) | Khởi tạo `ledcAttach(pin, 2000, 8)` trên timer riêng; truyền `0` để tắt tiếng. | 08.6 · Reusable snippet `setBuzzerTone()` |
| Đổi tần số/độ phân giải một chân mà không làm hỏng chân PWM khác | `reattachPwmSafely()` | Cần còn ít nhất 1 timer trống (tối đa 4 trên S3/C3, 8 trên Classic). Tách khỏi timer cũ bằng `ledcDetach()`. | 08.6 · Reusable snippet `reattachPwmSafely()` |
| Tạo điện áp DC đổi chậm gần phẳng trên cả 4 board (kể cả S3/C3) | `initPwmRcDac()` + `pwmRcWriteMillivolts()` | `25 kHz`, `10 bit` + mạch lọc RC (`10 kΩ`, `100 nF`, Hình 08.13). Đợi ~`5 ms` sau mỗi lần đổi mức; không gắn tải nặng trực tiếp. | 08.7 · Reusable snippet `pwmRcWriteMillivolts()` |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| `ledcAttach()` trả về `false` | Vượt giới hạn $f_{\text{PWM}} \cdot 2^N \le f_{\text{clk}}$ (nhất là khi mang code Classic `80 MHz` sang S3/C3 `40 MHz`); chân đã attach trước đó; chọn chân chỉ-input (`GPIO34–39` Classic); hết kênh/timer. | Kiểm tra bảng tần số–độ phân giải mục 08.2; gọi `ledcDetach()` trước khi attach lại; chọn chân đầu ra hợp lệ từ bảng mục 08.3. |
| `ledcReadFreq(pin)` trả về `0` dù xung vẫn cấu hình đúng | `duty` hiện tại đang bằng `0` (hành vi nội bộ của `3.3.12`). | Ghi một giá trị `duty > 0` bằng `ledcWrite()` trước khi đọc `ledcReadFreq()`. |
| Đổi tần số chân B làm chân A nhấp nháy hoặc mờ hẳn | Hai chân cùng `(freq, resolution)` ban đầu nên dùng chung một timer; `ledcChangeFrequency()` (hoặc `ledcWriteTone()`) ghi đè timer chung. | Khởi tạo khác cặp `(freq, resolution)` ngay từ đầu hoặc dùng `reattachPwmSafely()` (`ledcDetach()` rồi `ledcAttach()`). |
| Servo rung mạnh, nhảy góc thô hoặc làm ESP32 tự reset | Dùng `8 bit` ở `50 Hz` (~13 nấc) hoặc lấy nguồn `5 V` servo từ chân `3,3 V` của board, hoặc quên nối chung `GND`. | Chuyển sang `14 bit`; cấp nguồn `5 V` ngoài $\ge 1\text{ A}$ và nối chung `GND` (Hình 08.10). |
| LED tăng sáng vọt ở `0–20%` rồi gần như đứng yên ở `50–100%` | Quét duty tuyến tính trong khi mắt người cảm nhận theo đường cong gamma. | Dùng `brightnessPercentToDuty()` kết hợp độ phân giải `10–12 bit`. |
| Mạch analog/âm thanh nối vào chân PWM bị nhiễu nặng | Nhầm PWM là điện áp DC phẳng `1,65 V`. | Thêm lọc thông thấp RC (Hình 08.13, chấp nhận ripple/trễ) hoặc dùng bộ DAC thực ở Chương 09. |

---

Bằng cách đóng và ngắt một công tắc số đủ nhanh, PWM giúp chân GPIO điều chỉnh được độ sáng LED, góc quay servo và tốc độ quạt mà không cần thêm phần cứng phức tạp. Khi cần điện áp trung bình, một điện trở và một tụ điện còn có thể san phẳng chuỗi sóng vuông ấy thành đường điện áp gần liên tục.

Nhưng đường điện áp sau mạch lọc RC vẫn mang theo hai cái giá phải trả: độ gợn sóng (*ripple*) không bao giờ biến mất hoàn toàn, và độ trễ mỗi khi bạn muốn đổi mức điện áp thật nhanh. Nếu mạch phía sau cần một điện áp analog thực sự — phẳng, thay đổi tức thì theo từng giá trị số, không hề đóng cắt `0 V ↔ 3,3 V` — thì sao?

Lần này, chúng ta cần một ngoại vi biến trực tiếp con số trong firmware thành mức điện áp vật lý.

**Chương 09 — DAC: tạo điện áp analog thực.**
