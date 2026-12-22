# CHƯƠNG 07
# ADC — Biến điện áp thành con số

*Chiếc nhiệt kế bắt đầu từ một câu hỏi về điện áp*

---

## 07.1. Khi một bit là chưa đủ

Đầu in đã về đến vị trí gốc. Công tắc hành trình của Chương 06 có thể nghỉ ngơi một lát.

Trên màn hình máy in, một con số vẫn tiếp tục thay đổi.

```text
185 °C / 210 °C
```

Số bên phải dễ giải thích hơn. Đó là nhiệt độ chúng ta yêu cầu. Chỉ cần nhớ giá trị ấy, bộ điều khiển có thể hiển thị nó ngay cả khi chưa nối đầu in.

Còn số bên trái từ đâu ra?

![Cụm đầu nóng với đầu phun và hai đôi dây](images/07-01-hotend.jpg)

*Hình 07.1 — Cụm đầu nóng (hotend) của máy in 3D. Một đôi dây cấp điện cho phần tử gia nhiệt. Đôi còn lại nối với cảm biến. Ảnh A7N8X, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Hotend.jpg), [CC0](https://creativecommons.org/publicdomain/zero/1.0/).*

Trên nhiều đầu in, linh kiện nằm ở cuối đôi dây cảm biến chỉ là một điện trở có trị số thay đổi theo nhiệt độ. Tìm mãi cũng chẳng thấy chân nào phát ra con số 185.

Ở đầu kia của đôi dây, người ta mắc thêm một điện trở. Khi đầu in nóng lên, điện áp tại chỗ nối hai điện trở thay đổi. Ta có thể đưa điểm ấy đến một chân GPIO.

Thử dùng `digitalRead()`. Chừng nào cả hai điện áp trước và sau khi nóng lên còn được nhận là LOW, chương trình vẫn thấy đúng một câu trả lời. Đọc lại một triệu lần cũng chỉ được một triệu số 0.

Điều chúng ta muốn biết lần này là *điện áp đã thay đổi bao nhiêu?*

**ADC** (*Analog-to-Digital Converter*) là bộ chuyển đổi tương tự sang số. Nó nhận điện áp và trả về một số nguyên gọi là **mã thô** (*raw*). Từ con số ấy đến 185 °C còn phải qua vài bước.

```text
Nhiệt độ → điện trở → điện áp → mã thô
                              ↑
                       ADC làm bước này
```

Trong chương trình, cứ bắt đầu bằng **`analogReadMilliVolts()`**. Arduino đổi mã ADC ra milivôn (mV) cho ta. Từ số mV ấy, ta có thể xác định vị trí núm xoay ở mục 07.5 hay tính nhiệt độ phòng ở mục 07.6.

Trước hết, hãy xem một số nguyên giữ lại được bao nhiêu thông tin về điện áp.

---

## 07.2. Từ điện áp đến những bit trả về

### Đo từ đâu? Chia thế nào?

Gọi điểm cần đo trên dây là W. Giả sử đồng hồ chỉ 1,36 V khi que đen ở GND và que đỏ ở W. Nghĩa là W cao hơn GND 1,36 V. Trên ESP32, ta cũng đo điện áp tại chân so với GND của board.

Bây giờ chỉ cho phép ghi kết quả bằng **ba bit**. Ta viết được tám số, từ `000` đến `111`. Tám số này sẽ đại diện cho những điện áp nào?

Giả sử chiếc thước của chúng ta đo từ 0 V đến dưới 2 V. Chia đều 2 V thành tám khoảng, mỗi khoảng rộng 0,25 V. Đánh số từ 0, bắt đầu ở đầu GND.

![Từ W cao hơn GND 1,36 V đến khoảng mang mã 101 trên thang 2 V](images/07-02-gnd.svg)

*Hình 07.2 — Đi theo đường ngang từ W sang cột mã. GND cho ta mốc 0 V. Thang đo và số bit quyết định vị trí các vạch chia.*

1,36 V nằm giữa 1,25 V và 1,50 V. Trên thước, khoảng này mang mã **5**, viết bằng ba bit là **`101`**. Đúng tại 1,25 V ta đã sang mã 5. Đến 1,50 V ta sang mã 6.

Bây giờ, che cột điện áp lại và đưa cho người bên cạnh ba bit `101`. Liệu họ có khôi phục được 1,36 V?

![Đặc tuyến bậc thang của ADC 3 bit, 1,36 V nằm trên bậc mang mã 5](images/07-03-stairs.svg)

*Hình 07.3 — Vẫn chiếc thước ấy, lần này đặt nằm ngang. Đi dọc bậc 5 từ trái sang phải, điện áp tăng mà mã vẫn giữ nguyên.*

Biết cách chia thước, người ấy có thể trả lời “từ 1,25 V đến dưới 1,50 V”. Còn 1,26 V, 1,36 V hay 1,49 V đều cho ba bit y hệt. Việc gom cả một khoảng vào cùng một mã gọi là **lượng tử hóa** (*quantization*).

### 12 bit chia cho 4095 hay 4096?

Trên bốn board của Chương 02, mã thô mặc định có 12 bit. **12 bit cho biết có bao nhiêu mã. Riêng con số ấy chưa cho biết ADC đo tới bao nhiêu volt.** Cứ thêm một bit, số mã có thể viết được lại gấp đôi.

| Số bit | Số khoảng | Mã đầu … cuối | Bề rộng một khoảng nếu thang là 2 V |
|---:|---:|---:|---:|
| 3 | 8 | 0 … 7 | 250 mV |
| 8 | 256 | 0 … 255 | 7,8125 mV |
| 12 | 4096 | 0 … 4095 | ≈ 0,488 mV |

Muốn biết **một khoảng rộng bao nhiêu** trên thước lý tưởng 12 bit, lấy bề rộng toàn thang chia cho **4096**. Một bước mã còn gọi là 1 LSB (*least significant bit*). Con số 0,488 mV ở trên thuộc chiếc thước 2 V trên giấy.

Nếu lấy mã hiện tại chia cho **4095** rồi nhân 100, mã cuối sẽ hiện 100%. Ta vừa tính phần trăm **dải mã**. Ngay cả khi đọc được 4095, núm xoay vẫn có thể còn cả một đoạn nữa mới đến cuối hành trình.

![Tám khoảng đánh số 0 đến 7 và 4096 khoảng đánh số 0 đến 4095](images/07-04-bits.svg)

*Hình 07.4 — Cả mã 0 lẫn mã cuối đều chiếm một khoảng. Hàng dưới chỉ vẽ vài khoảng ở hai đầu thang 12 bit.*

**Độ phân giải** (*resolution*) cho biết ta chia nhỏ đến đâu. **Độ chính xác** (*accuracy*) cho biết kết quả gần giá trị thật đến đâu. Một chiếc thước có vạch 0 đặt lệch vẫn có thể có những vạch chia rất sít.

> **Khoan chia 3,3 V cho 4096.** Chiếc thước vừa rồi chia đều vì chính ta đã vẽ nó như vậy. Trên ESP32, thang đo có thể ngắn hơn dải điện áp của nguồn và các khoảng điện áp ứng với từng mã cũng có thể rộng hẹp khác nhau.

### Đo vào lúc nào?

![Tín hiệu liên tục, các thời điểm lấy mẫu và mã 3 bit](images/07-05-sampling.svg)

*Hình 07.5 — Mỗi chấm là một lần lấy mẫu. Dãy mã bên dưới dùng thang 2 V ở Hình 07.3. Đường cong giữa hai chấm chỉ có trên hình vẽ.*

Lấy giá trị của tín hiệu tại một thời điểm gọi là **lấy mẫu** (*sampling*). Cứ 1 ms lấy một mẫu thì tần số lấy mẫu là 1000 mẫu mỗi giây, thường viết 1 kS/s.

Thêm bit làm các bậc thang sít lại theo chiều điện áp. Lấy mẫu nhanh hơn làm các chấm sít lại theo chiều thời gian. Một xung điện nằm gọn giữa hai chấm có thể lọt qua cả một ADC 16 bit.

### Điện áp thay đổi trong lúc ADC đang đo thì sao?

Hãy phóng to một chấm ở Hình 07.5. ADC cần một khoảng thời gian ngắn để lấy mẫu, rồi thêm thời gian để tìm mã. Trong mô hình dưới đây, một tụ nhỏ bên trong ADC giúp tách hai việc ấy ra.

![Công tắc đóng để tụ lấy mẫu nạp hoặc xả. Công tắc mở khi bộ chuyển đổi dùng mức điện áp đã giữ.](images/07-06-sample-hold.svg)

*Hình 07.6 — Nửa trái là lúc lấy mẫu. Nửa phải là lúc giữ mẫu. Dù điện áp bên ngoài tiếp tục thay đổi, bộ chuyển đổi vẫn có một mức điện áp để so sánh.*

Khi công tắc đóng, điện áp trên tụ tiến dần đến điện áp đầu vào. Khi công tắc mở, tụ giữ mức vừa đạt được. Hai thao tác ấy gọi là **lấy mẫu và giữ mẫu** (*sample-and-hold*). Nếu điện áp trên tụ chưa kịp theo sát đầu vào khi công tắc mở, mẫu đã bị lệch. Ở mục 07.8 ta sẽ thấy điều này ngay cả với hai nguồn điện áp đứng yên.

### Đọc thêm · Ba lần thử để tìm mã 5

Làm thế nào mạch điện biết 1,36 V thuộc khoảng mang mã 5? Nếu đã từng tìm kiếm nhị phân trong một mảng có thứ tự, chúng ta có thể đoán được mốc thử đầu tiên.

![Ba lần so sánh 1,36 V với các mốc 1 V, 1,50 V và 1,25 V](images/07-07-sar.svg)

*Hình 07.7 — Ba lần thử từ bit cao nhất đến bit thấp nhất. Giữ bit nếu mốc thử không vượt quá điện áp mẫu.*

Với mẫu 1,36 V đã được giữ lại, một bộ chuyển đổi số sang tương tự (DAC) tạo điện áp thử từ mã nhị phân. Mốc 1,00 V vừa sức, 1,50 V cao quá, 1,25 V lại vừa. Kết thúc ba lượt, ta giữ được `101`.

Cách dò dần từng bit ấy có tên **xấp xỉ liên tiếp**. Chữ SAR trong tài liệu về ADC của ESP32 là viết tắt của *Successive Approximation Register*, thanh ghi giữ những bit đang thử. Thú vị ở chỗ để biến điện áp thành số, mạch này lại dùng một bộ phận làm việc theo chiều ngược lại. Chúng ta sẽ gặp DAC ở Chương 09.

---

## 07.3. Từ Arduino Uno R3 sang ESP32 — 4095 là bao nhiêu volt?

### Hai điều dễ mang nhầm từ Uno R3

Trên **Arduino Uno R3** ở cấu hình mặc định, ta thường mắc hai đầu biến trở tuyến tính vào GND và 5 V của chính Uno. Chân giữa nối với A0. Khi xoay núm từ đầu này sang đầu kia, số đọc 10 bit ở A0 đi từ khoảng 0 đến 1023. Ở giữa, ta chờ một số quanh 512. Cách ước lượng này tiện vì biến trở và ADC cùng dựa vào nguồn 5 V thực tế của board.

Đổi sang **ESP32-C3**, ta cấp cho biến trở **3,3 V**. ADC có 12 bit. Cứ thay 1023 bằng 4095, thay 5 bằng 3,3 là xong chứ?

![Uno R3 đo từ GND đến nguồn 5 V. Vùng đo rộng nhất của C3 chỉ tới 2,50 V trên nguồn 3,30 V.](images/07-08-uno-c3.svg)

*Hình 07.8 — Hai board dùng nguồn riêng. Đọc theo trục volt. Dải kẻ chéo dài 0,80 V ở cuối hàng C3 nằm ngoài vùng đo công bố, dù ta đã chọn thang rộng nhất.*

**Thứ nhất, thước có thể hết trước khi hết nguồn.** Trên C3, đồng hồ có thể chỉ 2,70 V rồi 3,10 V trong khi ADC đã đứng số. Cả hai đều dưới 3,3 V. Nếu hai lần cùng đọc được mã 4095, phép tính `raw × 3,3 / 4095` sẽ báo 3,3 V cho cả hai. Đổi mẫu số sang 4096 vẫn không phân biệt được hai vị trí.

**Thứ hai, các khoảng giữa hai vạch có thể rộng hẹp khác nhau.** Ta thu nhỏ ví dụ về ba bit để nhìn thấy từng khoảng.

![Mã 3 ứng với 300 đến dưới 400 mV trên thước đều và 270 đến dưới 420 mV trên thước giả định chia không đều.](images/07-09-uneven-steps.svg)

*Hình 07.9 — Ở hàng trên, tăng từ 290 lên 410 mV đưa ta từ mã 2 sang mã 4. Ở hàng dưới, cả hai điện áp đều nằm trong ô số 3.*

Độ rộng một bước mã thay đổi là một dạng **phi tuyến**. ADC thật trên Uno cũng có sai số. Điểm cần bỏ khi chuyển board là giả định ta có thể lấy điện áp nguồn chia đều cho số mã để tìm điện áp ở chân.

> **Riêng khoản đo từ GND tới hết nguồn bằng một biến trở, ADC của ESP32 “đểu” hơn ADC của Uno R3.** Trên cả bốn board ESP32 ở đây, ngay cả thang rộng nhất cũng không phủ trọn 0–3,3 V. Đừng mang dây 5 V từ Uno sang GPIO của ESP32.
>
> **Với các bài trong chương, `analogRead()` gần như vô dụng.** Hàm này cho mã thô. Đổi thang là các mốc mã của núm có thể đổi theo. Để tính nhiệt độ từ mã ấy, ta còn phải tự đổi sang điện áp. Chọn thang chung rồi gọi **`analogReadMilliVolts()`** để lấy thẳng số mV đã hiệu chuẩn. Cả hai hàm đều trả số nguyên.

**Hiệu chuẩn** là dùng các giá trị đã biết để xác định và bù sai lệch khi đổi mã sang điện áp. Nó giúp ta đọc đúng hơn trong vùng đo. Khi nhiều điện áp đã cho cùng một mã, phần mềm cũng chỉ còn một mã để đổi.

### Cùng 600 mV, tại sao mã lại đổi?

Giữ W ở 600 mV so với GND. Ta muốn chọn một thang để đo những thay đổi nhỏ quanh 600 mV, hoặc một thang rộng hơn để đo cả khi W lên 2 V. Mạch làm gì khi ta đổi thang?

Hãy hình dung ta đứng yên một chỗ, chụp hai tấm ảnh. Tấm đầu vừa khít một tòa nhà. Xoay vòng zoom về phía góc rộng, tấm thứ hai lấy được cả con phố. Tòa nhà vẫn ở đó, nhưng bây giờ chỉ chiếm một phần nhỏ bức ảnh. Cả hai ảnh vẫn có cùng số điểm ảnh.

Đổi thang đo cũng có một nét giống như vậy. Ta vẫn có bấy nhiêu mã để mô tả một khoảng điện áp rộng hơn.

Bên trong chip có một mạch làm giảm tín hiệu trước khi đo. Mức suy giảm ấy gọi là **attenuation**.

**Khi chỉ đổi attenuation, bộ chuyển đổi vẫn giữ nguyên số bit. Phần cứng nằm sau chân GPIO và trước bộ chuyển đổi điều chỉnh biên độ tín hiệu.** Điện áp tại W vẫn là 600 mV so với GND.

![Đường đi của 600 mV từ W qua hai mức suy giảm bên trong đến bộ chuyển đổi](images/07-10-path.svg)

*Hình 07.10 — Hai cách đặt thang trong một mô hình giả định. Đồng hồ ngoài mạch vẫn chỉ 600 mV ở W. Chỗ có thể chỉ còn 300 mV nằm bên trong chip.*

Bây giờ nhìn từ phía người cầm đồng hồ. Mỗi vạch dưới đây ghi điện áp **tại GPIO**. Cả hai hàng đều dùng bộ chuyển đổi 3 bit.

![Hai thang cùng tám mã cho 600 mV tại chân](images/07-11-scale.svg)

*Hình 07.11 — Trên cả hai hàng, tìm mũi tên 600 mV rồi đọc số trong ô. Hàng trên cho mã 4, hàng dưới cho mã 2. Tỉ lệ một nửa chỉ để minh họa trên thước ba bit.*

Ở hàng dưới, W phải thay đổi 250 mV mới đi hết một ô, gấp đôi hàng trên. Đây chính là chiếc thước 2 V ở Hình 07.2.

### Chọn thang cho tín hiệu của mình

Tìm cột của chip. Chọn thang hẹp nhất còn chứa **cả hai đầu** của tín hiệu, kể cả dao động. Chép đúng **một dòng** ở cột đầu vào `setup()`. Ba cột còn lại ghi vùng đo theo Arduino-ESP32 3.3.12, đơn vị mV tại GPIO.

| Chép vào `setup()` | Classic | S3 | C3 |
|---|---:|---:|---:|
| `analogSetAttenuation(ADC_0db);` | 100–950 | 0–950 | 0–750 |
| `analogSetAttenuation(ADC_2_5db);` | 100–1250 | 0–1250 | 0–1050 |
| `analogSetAttenuation(ADC_6db);` | 150–1750 | 0–1750 | 0–1300 |
| `analogSetAttenuation(ADC_11db);` | 150–3100 | 0–3100 | 0–2500 |

Với `ADC_11db`, cả ba chip đều đo được 1650 mV. Còn 50 mV thì sao? Đọc lại đầu trái mỗi ô. S3 và C3 bắt đầu ở 0 mV. Trên Classic, cả bốn hàng đều bỏ sót vùng rất gần GND.

### Tra theo board · Khi nào số đo đứng yên?

Giả sử tín hiệu của ta thay đổi trong khoảng **1100–1500 mV**. Tìm hình của board mình, đặt ngón tay ở 1500 trên trục ngang rồi dóng lên. Trục ngang là **điện áp thật tại GPIO**. Trục dọc là **số mV do `analogReadMilliVolts(pinA)` trả về**. Mỗi đường ứng với một lần chọn thang trong `setup()`. `pinA` là số GPIO ghi ở góc trên của hình.

**Đọc từ nhãn bên phải về phía trái.** Mỗi thang có một màu và kiểu nét riêng. Trên đoạn dốc, điện áp tăng thì số đọc tăng theo. Ở đoạn nằm ngang, điện áp tăng mà số đọc đứng yên. Đó là **bão hòa**.

Tại sao lại có đoạn vẽ xen màu? Trên Classic, ở 1500 mV, cả `ADC_6db` lẫn `ADC_11db` đều cho số đọc quanh `1500`. Nếu bỏ qua sai số, **hai đường trùng lên nhau**. Nét chấm chéo là trường hợp lý tưởng, số mV trả về bằng đúng số mV tại chân.

> **Chọn thang theo các khoảng ghi bên phải.** Đường cong chỉ minh họa điều có thể xảy ra. Điểm bắt đầu bão hòa tùy chip. Ra ngoài vùng công bố, kết quả có thể sai ngay cả khi số đọc vẫn thay đổi.

![Classic GPIO34. Trục dọc là analogReadMilliVolts(pinA) theo mV. Hai thang hẹp không đo được 1500 mV. Ô phóng to minh họa bão hòa gần GND.](images/07-12-all-classic.svg)

*Hình 07.12 — Classic. Ở vạch 1500 mV, hai thang hẹp đã nằm ngang, hai thang rộng còn trên đoạn dốc. Chọn `ADC_6db` cho 1100–1500 mV. Ô phóng to cho thấy nhiều điện áp gần GND cũng có thể cho cùng một số đọc.*

![S3 GPIO4. Trục dọc là analogReadMilliVolts(pinA) theo mV. Hai thang rộng còn đo được 1500 mV.](images/07-13-all-s3.svg)

*Hình 07.13 — Cả hai board S3. Vẫn chọn `ADC_6db`. So với Classic, hãy nhìn thêm đầu trái của bốn khoảng. Chúng đều bắt đầu từ 0 mV.*

![C3 GPIO0. Trục dọc là analogReadMilliVolts(pinA) theo mV. Ở 1500 mV chỉ còn ADC_11db trong vùng đo.](images/07-14-all-c3.svg)

*Hình 07.14 — C3. Cùng tín hiệu ấy, `ADC_6db` chỉ tới 1300 mV. Để giữ phần từ 1300 đến 1500 mV, chọn `ADC_11db`.*

### Chừa bao nhiêu là đủ?

Giả sử một cảm biến trên C3 thường cho 300–720 mV. Theo thông số giả định của cảm biến và nguồn nuôi, hai đầu có thể lệch 40 mV. Trên dây còn có nhiễu đỉnh tới 20 mV. Khi hai sai lệch cùng chiều, đầu dưới có thể xuống 240 mV, đầu trên lên 780 mV.

![C3 đo tín hiệu danh định 300 đến 720 mV, kể cả sai lệch cần chứa 240 đến 780 mV](images/07-15-margin.svg)

*Hình 07.15 — Ở đầu trên, thang 750 mV còn dư 30 mV khi chỉ nhìn trị số danh định. Cần dư tới 60 mV trong tình huống này.*

Nếu chỉ nhìn 720 mV, ta sẽ chọn `ADC_0db`. Tính cả đỉnh 780 mV, ta chọn `ADC_2_5db`. Không có một tỉ lệ dự phòng cố định cho mọi cảm biến. Nếu tải đã kéo lệch điện áp tại W, chọn thang rộng hơn chỉ giúp đo được điện áp **đã lệch**. Ta sẽ gặp trường hợp ấy ở mục 07.8.

---

## 07.4. Chọn chân, đặt thang và đọc một mẫu

Dùng cấu hình của đúng board trong [Chương 02](../ESP32_Chapter_02/chapter_02.md). Trong chương này, **GPIO A** là chân dùng cho núm thứ nhất hoặc nhiệt kế. **GPIO B** dành cho núm thứ hai. Đây là cách gọi của sách. Khi tìm chân trên board, hãy dùng số GPIO trong bảng.

| Board | ADC1 trên header | GPIO A | GPIO B |
|---|---|---:|---:|
| Classic 30P · 02.4 | 32–36, 39 | 34 | 35 |
| S3 DevKit N16R8 · 02.5 | 1–10 | 4 | 5 |
| S3 SuperMini N4R2 · 02.6 | 1–10 | 4 | 5 |
| C3 SuperMini · 02.7 | 0–4 | 0 | 1 |

Chẳng hạn, trên Classic, GPIO A là **GPIO34**. Trong code, `pinA` mang giá trị `34`. Trong sơ đồ chức năng của chip ta thấy **ADC1_CH6**, tức kênh 6 của bộ ADC thứ nhất.

![GPIO34 và GPIO35 lần lượt đi qua bộ chọn kênh tới GPIO ADC1](images/07-16-mux.svg)

*Hình 07.16 — Trên Classic, công tắc đang chọn GPIO34. Khi chuyển sang GPIO35, bộ chuyển đổi vẫn là ADC1. Khối suy giảm tín hiệu ở phía sau bộ chọn kênh là khối ta vừa gặp khi đổi thang.*

**Unit** là bộ chuyển đổi, **channel** là kênh đầu vào. Bộ chọn kênh (*multiplexer*, MUX) cho phép nhiều chân lần lượt dùng chung một bộ chuyển đổi. Đọc GPIO A rồi GPIO B cho ta hai kết quả ở hai thời điểm hơi khác nhau. Với hai núm xoay do bàn tay điều khiển, chênh lệch ấy thường chẳng đáng kể. Khi so pha hai tín hiệu biến thiên nhanh, nó lại rất đáng kể.

Tại sao chọn sẵn hai chân **ADC1**? Trên Classic, ADC2 dùng chung tài nguyên với Wi-Fi. Chọn hai chân ADC1 trong bảng giúp ta dùng chung các ví dụ cho cả bốn board.

### Hai dòng dùng suốt chương

Với tín hiệu có thể lên đến 2200 mV, cả ba chip đều cần thang rộng nhất. Trên Classic, `pinA` là 34. Trên S3 là 4, trên C3 là 0.

| Đặt ở đâu? | Dòng cần dùng | Ý nghĩa |
|---|---|---|
| `setup()` | `analogSetAttenuation(ADC_11db);` | Chọn thang chung trước lần đo đầu |
| `loop()` | `uint32_t mv = analogReadMilliVolts(pinA);` | Chờ một mẫu mới, nhận số mV đã hiệu chuẩn |

Cách đọc từng lần này gọi là *oneshot*. Nếu đồng hồ chỉ 1,65 V, ta chờ một số nguyên quanh `1650`. Dùng số ấy so với ngưỡng ngay, chẳng cần đổi sang volt hay dùng `float`.

**Sao không có `pinMode(pinA, INPUT)`?** Ở Chương 06, ta dùng `INPUT` để đọc HIGH hoặc LOW. Với ADC, lần đọc đầu tự tìm và cấu hình kênh. Ta dùng được ngay mẫu đầu. Gọi lại `pinMode()` còn có thể chuyển chân về GPIO digital và làm mất thang riêng đã đặt cho chân ấy.

### Ai nhớ thang đo khi ta gọi `analogReadMilliVolts()`?

![Arduino lưu thang chung và dùng lại khi đổi mã thành mV](images/07-17-calibration.svg)

*Hình 07.17 — Cùng một lựa chọn trong `setup()` được dùng ở hai chỗ. Một bên đặt thang cho phần cứng, bên kia đổi mã thô ra mV tại GPIO A.*

Với chế độ đọc đơn của **Arduino-ESP32 3.3.12**, có ba chỗ cần phân biệt.

| Cái gì được nhớ? | Dùng chung đến đâu? |
|---|---|
| Thang chung | Arduino giữ một giá trị cho mọi chân đọc đơn. Mặc định là `ADC_11db`. |
| Thang dùng khi lấy mẫu | Trình điều khiển ESP-IDF cấu hình riêng cho từng kênh. Phần cứng đo theo thang của kênh đang chọn. |
| Cách đổi mã thành mV | Arduino giữ một cấu hình hiệu chuẩn cho mỗi bộ ADC, dùng chung cho các kênh của bộ đó. |

Arduino lưu thang chung trong `__analogAttenuation`. Đây là **biến toàn cục dùng chung cho các chân**. Trong tệp `esp32-hal-adc.c`, biến này được khai báo `static uint8_t __analogAttenuation = ADC_11db;`. Chữ `static` ở đây cho biết tên biến chỉ dùng được bên trong tệp đó. Trong chương trình của mình, ta chỉ cần gọi `analogSetAttenuation()`.

Lần đầu gọi `analogReadMilliVolts(pinA)`, Arduino tạo kênh nếu cần và chuẩn bị hiệu chuẩn theo thang chung nếu bộ ADC chưa có. Mỗi lần gọi, chương trình chờ một mẫu mới, rồi phần mềm dùng cấu hình hiệu chuẩn đó để đổi mã ra mV. Với 600 mV ở GPIO, đổi thang **chung** có thể làm mã ADC thay đổi, còn kết quả vẫn quanh `600` nếu cả hai thang đều đo được.

### Vì sao đổi thang riêng có thể làm sai số mV?

Trên Classic, GPIO34 luôn ở 600 mV, GPIO35 luôn ở 1650 mV. Cả hai cùng dùng ADC1. Đặt `ADC_11db` cho cả hai là đủ. Điều gì xảy ra nếu ta thu hẹp riêng thang của GPIO34? **Bước 3 dưới đây là chỗ dễ làm sai phép đo.**

| Thứ tự | Lời gọi trong chương trình | Điều xảy ra |
|---|---|---|
| 1 | `analogSetAttenuation(ADC_11db);` | Đặt thang chung 11 dB. |
| 2 | `analogReadMilliVolts(34);` rồi `analogReadMilliVolts(35);` | Tạo hai kênh. ADC1 dùng hiệu chuẩn 11 dB. |
| 3 | `analogSetPinAttenuation(34, ADC_0db);` | Chỉ kênh của GPIO34 chuyển sang 0 dB. |
| 4 | `analogReadMilliVolts(34);` | Phần cứng đo ở 0 dB. Phần mềm vẫn đổi mã theo 11 dB. |

![Sau khi đổi thang riêng của GPIO34, phần cứng đo ở ADC_0db nhưng thang đổi mã ra mV được lưu ở tầng phần mềm vẫn là ADC_11db.](images/07-18-attenuation.svg)

*Hình 07.18 — So sánh hàng GPIO34 trước và sau bước 3. GPIO35 vẫn khớp thang. Riêng GPIO34 có thể báo sai mV dù 600 mV nằm trong cả hai thang.*

> **Thẻ đỏ · `analogSetPinAttenuation()` trên Arduino-ESP32 3.3.12**
>
> API hơi ngu. SE lâu năm đọc sẽ khó chịu.
>
> **Gọi quá sớm**, khi chân chưa có kênh ADC đọc đơn, yêu cầu bị bỏ qua và chỉ có thông báo lỗi trong log. `pinMode(34, INPUT)` không tạo kênh. Hàm trả `void` nên ta không nhận được trạng thái.
>
> **Gọi sau khi đã tạo kênh**, thang riêng thay đổi nhưng biến thang chung và cấu hình hiệu chuẩn ADC1 vẫn giữ nguyên. Kết quả mV có thể trông rất hợp lý mà vẫn sai.

**Cách dùng cho các ví dụ trong chương.** Chọn một thang chung đủ cho mọi chân. Nếu đã thử bước 3 trong bảng trên, gọi lại `analogSetAttenuation(ADC_11db);`. Lệnh này áp lại thang cho các kênh đang dùng, cập nhật hiệu chuẩn đã tạo và đặt mặc định cho các kênh mở sau. Nó ghi đè cả thang riêng của GPIO34.

### Trong thang rồi, có thể sai bao nhiêu?

Tìm hai mốc **2450** và **3100 mV** trên hàng Classic của hình dưới. Cả hai đều nói về cùng một chân, cùng mức `ADC_11db`.

![Đối chiếu vùng đo Arduino và vùng có thông số sai số sau hiệu chuẩn trên ba dòng chip](images/07-19-accuracy.svg)

*Hình 07.19 — Viền ngoài là vùng đo của Arduino. Phần đậm là vùng hiệu dụng đi cùng sai số tổng sau hiệu chuẩn trong điều kiện Espressif công bố. Các hàng dùng cùng trục mV.*

| Chip · `ADC_11db` | Vùng áp dụng | Sai số tổng |
|---|---:|---:|
| Classic | 150–2450 mV | ±60 mV |
| S3 | 0–2900 mV | ±50 mV |
| C3 | 0–2500 mV | ±35 mV |

Chẳng hạn, 2700 mV vẫn nằm trong vùng đo Arduino của Classic. Tuy nhiên, mốc 2450 mV đã ở phía sau. Ta không được kéo thông số ±60 mV tới 2700 mV. Bảng cũng chưa tính sai số của cảm biến, biến trở hay nguồn ngoài.

**Vì sao cần hiệu chuẩn?** Cùng đưa ba điện áp đã biết vào một hệ đo, ta có thể gặp ba kiểu lệch sau đây.

![Cùng đo 500, 1000 và 1500 mV, sai lệch cố định, theo tỉ lệ và phi tuyến](images/07-20-errors.svg)

*Hình 07.20 — Ba hệ đo giả định. Mỗi ô ghi số đọc theo mV. Dòng trên cùng là điện áp ta đã biết nhờ phép đo đối chiếu.*

Đọc cao đều 20 mV ở cả ba điểm minh họa lệch gốc (*offset*). Lệch 10, 20 rồi 30 mV ứng với đọc cao 2%, tức sai độ dốc (*gain error*). Hai đầu đúng mà ở giữa vẫn lệch là dấu hiệu phi tuyến (*nonlinearity*). Trừ đi 20 mV ở mọi nơi chỉ giải quyết được hàng đầu tiên.

Với mạch của chương, cứ bắt đầu bằng `analogReadMilliVolts()`. Khi cần chính xác hơn, đối chiếu **chính board ấy**, đúng thang và vùng điện áp đang dùng.

### Đọc thêm · Xin 16 bit có đo thêm được chi tiết không?

`analogReadResolution(bits)` đặt độ rộng kết quả của `analogRead()` từ 1 đến 16 bit. Ở cả bốn board, xin 16 bit từ mã 12 bit chỉ tương đương `raw12 << 4`. Mã 2001 thành 32016. Hai điện áp cùng cho 2001 vẫn cùng cho 32016. Muốn đọc mV, cứ để mặc định 12 bit.

---

## 07.5. Ứng dụng · Đọc vị trí núm xoay

Nếu mở một chiếc radio cũ, chúng ta có thể tìm thấy ngay phía sau núm chỉnh âm lượng một linh kiện trông giống thế này.

![Biến trở xoay có trục kim loại và ba chân](images/07-21-pot.jpg)

*Hình 07.21 — Biến trở xoay. Ba chân cho phép lấy điện áp ở một điểm có thể di chuyển dọc theo dải điện trở. Ảnh Evan-Amos, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Electronic-Component-Potentiometer.jpg), phạm vi công cộng.*

Chọn biến trở **tuyến tính 10 kΩ**. Hai chân nối với hai đầu dải điện trở. Chân thứ ba nối với một tiếp điểm trượt gọi là con chạy (*wiper*). Ta dùng chính con chạy làm điểm W.

Nếu chưa rõ chân nào là W, dùng đồng hồ ở thang Ω khi biến trở còn rời mạch. Tìm cặp chân luôn cho xấp xỉ 10 kΩ dù xoay theo hướng nào. Chân còn lại là W.

> **Trước khi lắp mạch — kiểm tra nguồn và con chạy**
>
> Ngắt USB và các nguồn khác trước khi thay dây. Chỉ dùng **3V3** của chính board và GND. Dùng 5 V có thể đưa gần 5 V tới GPIO khi xoay hết hành trình và làm hỏng chip. Nếu nhầm W với một đầu ngoài, xoay đến cuối có thể nối tắt nguồn. Nếu firmware cũ từng lái GPIO A hoặc GPIO B làm đầu ra, nạp chương trình ADC khi chưa gắn con chạy vào chân ấy.

### Nguồn cho mạch đo trên bốn board

Gọi đầu cấp điện cho biến trở là **Vs**. Với **Classic và C3**, nối Vs thẳng tới 3V3. Với **hai board S3**, mắc một công tắc gạt hai chân giữa 3V3 và Vs. Công tắc chỉ ngắt điện của biến trở hoặc cảm biến. Board vẫn được cấp nguồn qua USB.

![Công tắc cấp điện cho mạch đo trên S3, trạng thái ở lúc reset và sau khi chương trình chạy](images/07-22-s3.svg)

*Hình 07.22 — Với S3, ngắt 3V3 ở đầu trên của biến trở. W vẫn nối tới GPIO A và có đường về GND qua phần điện trở phía dưới. Khi dùng hai núm, cấp cả hai từ cùng một điểm Vs.*

**Tại sao S3 lại phải vòng vèo như vậy?** Vì nhà sản xuất bảo thế 😺

Trong **5 ms đầu** mỗi lần khởi động, Espressif yêu cầu điện áp ở chân dùng làm ADC **không quá 1,4 V hoặc lớn hơn 2,0 V**. Mốc bắt đầu là lúc điện áp tại chân cho phép chip chạy (`CHIP_PU`) tăng tới 75% điện áp nguồn.

Với núm ở giữa và Vs đang cấp 3,3 V, W ở 1,65 V. Nếu biến trở vẫn được cấp điện lúc RESET, 1,65 V đã có trên chân trước khi chương trình chạy tới `setup()`. Thêm `delay(5)` chỉ dời lần đọc đầu tiên. Ngắt nguồn biến trở từ trước mới đưa W về gần GND.

![Mốc 0 khi CHIP_PU lên tới 75% điện áp nguồn. Ngắt Vs trước khi khởi động, giữ W gần GND qua 5 ms đầu và chỉ cấp lại khi chương trình đã in kết quả.](images/07-23-s3-start.svg)

*Hình 07.23 — Hai board S3. Vùng tô màu bắt đầu ở mốc phần cứng `CHIP_PU`. Khi chương trình đã in kết quả, ta bật lại nguồn biến trở.*

1. **OFF (ngắt)** trước khi cấp nguồn, nạp lại hoặc nhấn RESET. Nếu mạch có tụ 100 nF và vừa chạy, đợi khoảng một giây ở OFF trước khi khởi động lại. Như vậy tụ có dư thời gian xả qua nhánh điện trở xuống GND.
2. **ON (cấp điện)** khi đã thấy chương trình in kết quả trên Serial Monitor. Chỉ dùng những dòng sau khi điện áp đã ổn định.

**Chỉ có biến trở và chưa có công tắc?** Với mạch Hình 07.24, có thể nối Vs thẳng tới 3V3 và xoay W hết về đầu GND trước mỗi lần cấp nguồn, nạp lại hoặc RESET. Xoay trở lại khi chương trình đã chạy. Nếu có hai núm thì làm với cả hai. Khi chuyển sang mạch nhiệt kế ở 07.6, nhớ lắp công tắc vì lúc ấy không còn núm để xoay.

Cả bốn board chạy cùng chương trình. Hai cách trên dành cho bàn thực hành, nơi ta chủ động bật nguồn và RESET. Nếu thiết bị có thể tự khởi động lại, dùng mạch điều khiển nguồn cho cảm biến, mặc định tắt khi reset và chỉ bật sau khi chip khởi động.

### Khi con chạy ở giữa

![Hai nửa 5 kΩ của biến trở chia đều 3,30 V, con chạy W ở 1,65 V](images/07-24-divider.svg)

*Hình 07.24 — Biến trở mắc thành mạch chia điện áp. Nối hai đầu ngoài với Vs và GND, nối W với GPIO A. Đảo hai đầu ngoài sẽ đảo chiều tăng giảm khi xoay núm.*

### Ví dụ 1 — Xoay núm và đọc từng số mV

Với mạch Hình 07.24, muốn phân biệt cả 1100 mV lẫn 1500 mV và còn đo tiếp lên trên 2 V, ta chọn `ADC_11db`. Chép trọn chương trình vào `src/main.cpp` với cấu hình board ở Chương 02. Mở Serial Monitor ở 115200 baud. Đặt núm gần giữa, ta chờ một số quanh **1650 mV**.

```cpp
#include <Arduino.h>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t pinA = 34;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t pinA = 4;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t pinA = 0;
#endif

void setup() {
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
}

void loop() {
  uint32_t mv = analogReadMilliVolts(pinA);
  Serial.print(mv);
  Serial.println(" mV");
  delay(100);
}
```

Mỗi dòng là **đúng một lần** gọi `analogReadMilliVolts(pinA)`. `delay(100)` chỉ giãn nhịp hiển thị. Thấy `1200 → 1500 → 1800`, ta biết con chạy đang tiến về phía Vs. Chưa cần lấy trung bình để biết nó đang đi đâu.

> **Nếu đối chiếu bằng đồng hồ**
>
> Cắm que đen ở COM, que đỏ ở cổng đo V và chọn điện áp DC trước khi chạm vào mạch. Đo dòng bằng cách mắc song song có thể gây ngắn mạch qua đồng hồ. Đặt que đen tại GND và que đỏ tại W.

### Đặt nhầm thang thì thấy gì?

Giữ W ở giữa. Trên C3, so sánh hai lần chạy Ví dụ 1. Lần đầu đặt `analogSetAttenuation(ADC_0db);` trong `setup()`, lần sau đặt `analogSetAttenuation(ADC_11db);`. Ở cả hai lần chạy, `loop()` đều in kết quả `analogReadMilliVolts(0)` theo mV.

![Cùng 1650 mV trên GPIO0 của C3, vượt thang 750 mV và nằm trong thang 2500 mV](images/07-25-c3.svg)

*Hình 07.25 — Mỗi hàng là một lần chạy riêng của Ví dụ 1 trên C3. Đường đánh dấu W đứng yên. Khung vùng đo thay đổi.*

Ở hàng trên, 1650 mV đã vượt 750 mV. Có thể chương trình vẫn in ra một con số rất ổn định. Ta không dùng nó để kết luận W đang có bao nhiêu mV. Ở hàng dưới, 1650 mV nằm trong vùng đo. Chương trình sẽ in một số gần 1650 mV.

**Đặt lại `ADC_11db` trước khi tiếp tục.** Thay đổi thang trong chương trình không làm giảm điện áp thật ngoài chân.

### Thấp hơn, cao hơn, có hỏng chân không?

Lấy Classic ở `ADC_11db`. Vùng đo công bố là 150–3100 mV. Hãy đặt ba vị trí của biến trở lên cùng một hình.

![Ba điểm đo ở 50, 1650 và 3200 mV trên Classic với thang ADC_11db](images/07-26-limits.svg)

*Hình 07.26 — Cả ba điện áp đều có thể lấy từ biến trở mắc giữa GND và 3V3. Chỉ điểm giữa nằm trong vùng đo công bố ở thang này.*

**50 mV.** W vẫn cao hơn GND nhưng đã dưới cận đo. Ta chưa thể dựa vào con số ESP32 báo để biết W cách GND bao nhiêu mV.

**1650 mV.** Nằm trong vùng. Ta có thể đọc theo mV, rồi xét xem sai số có đủ nhỏ cho mục đích của mình hay không.

**3200 mV.** Đã vượt thang. Số đọc có thể sai nhiều hoặc bão hòa. Với board đang chạy ở 3,3 V, chính biến trở nối đúng như Hình 07.24 có thể đưa W lên tới 3,3 V. Vượt vùng đo ở đây làm mất thông tin về vị trí núm. GPIO vẫn đang nhận một điện áp nằm giữa GND và nguồn của board.

Vậy con số **3,6 V** thường gặp ở đâu? Espressif nêu mức chịu điện áp của GPIO là 3,6 V. Còn bảng thang đo trả lời câu hỏi ADC phân biệt được những điện áp nào. Chẳng hạn, riêng C3 đã hết vùng đo ở 2,5 V dù board vẫn chạy với nguồn 3,3 V.

> **Đừng dùng thang rộng để thay cho mạch hạ áp**
>
> Giữ tín hiệu của các mạch trong chương từ GND đến 3V3 của board đang được cấp nguồn. Tránh điện áp âm và không đưa 5 V trực tiếp vào GPIO. Quá áp có thể làm hỏng chân. Nếu nguồn tín hiệu có thể vượt mức cho phép, phải hạ áp **trước chân GPIO**. Chọn `ADC_11db` chỉ tác động lên tín hiệu đã đi vào chip.

### Xoay thêm mà màn hình đứng yên

Ở Ví dụ 1, giữ nguyên thang đo và xoay núm từ đầu GND đến đầu nguồn. Hãy tưởng tượng vừa có người nhìn đồng hồ tại W, vừa có người ghi lại số trên Serial Monitor. Để dễ so sánh, cả hai cùng ghi theo volt. Chẳng hạn, thấy `1650 mV` trên màn hình thì ghi 1,65 V.

![Trục ngang là điện áp thật tại W, trục dọc là số mV do analogReadMilliVolts(pinA) trả về, đã đổi sang volt](images/07-27-transfer.svg)

*Hình 07.27 — Trục dọc dùng kết quả `analogReadMilliVolts(pinA)` chia cho 1000 để đổi mV sang V. Đường nét đứt là trường hợp đo đúng. Đường liền minh họa bão hòa hai đầu trên một thang giả định, độc lập với bốn thang ở mục 07.3.*

Đi từ P sang Q. Đồng hồ cho biết điện áp tại W đã tăng. Trên hình, hai chấm vẫn cao bằng nhau. Chỉ nhìn màn hình ESP32, ta không thể biết núm đang ở P hay Q.

Nhìn tiếp hai điểm L và M trong ô phóng to. **Cả một đoạn hành trình có thể cho cùng số đọc thấp nhất.** Trong hình, đoạn nằm ngang ấy vẫn ở **phía trên** vạch 0 V.

### Thang đo bắt đầu ở 150 mV, sao vẫn thấy 0?

Quay lại vị trí 50 mV ở Hình 07.26. Trên Classic, GPIO34 đang dùng `ADC_11db`. **150 mV là đầu vùng đo công bố.** Dưới mốc ấy, ADC vẫn thực hiện chuyển đổi. Nhiều điện áp khác nhau có thể cùng cho mã thấp nhất là `0`.

![Điện áp 50 mV dưới vùng công bố. Nếu chuyển đổi cho mã 0, kết quả hiệu chuẩn vẫn có thể khác 0 mV.](images/07-28-zero.svg)

*Hình 07.28 — Đồng hồ đo được 50 mV. Giả sử ADC trả mã 0, phần mềm vẫn có thể đổi mã ấy thành một số mV khác 0. Ngưỡng bắt đầu xuất hiện mã 0 tùy từng chip.*

| Thấy số 0 ở đâu? | Ta biết được gì? |
|---|---|
| Đồng hồ đo giữa W và GND chỉ 0 V | Điện áp ở W gần GND trong giới hạn của đồng hồ. |
| Mã ADC bên trong bằng `0` | Nếu đọc thành công, đây là mã thấp nhất. Nhiều điện áp gần GND có thể cùng cho mã ấy. |
| `analogReadMilliVolts(pinA)` trả `0` | Cần xét chip, thang đo và khả năng đọc lỗi. Trên Classic ở thang này, 0 mV nằm ngoài vùng đo công bố. |

Vì sao mã 0 có thể đổi thành một số mV khác 0? Khi hiệu chuẩn, phần mềm có thể phải bù một độ lệch ngay ở đầu thang. Việc bù ấy không khôi phục được những vị trí mà ADC đã gom chung vào một mã.

`analogReadMilliVolts()` cũng có thể trả `0` khi gặp lỗi. Nếu một cảm biến thường cho khoảng 1,65 V mà chương trình đột nhiên in toàn số 0, hãy kiểm tra chân, dây nối, nguồn cảm biến và thang đo. Trên S3 và C3, vùng đo trong bảng bắt đầu ở 0 mV. Hãy tra đúng cột của chip đang dùng.

### Ví dụ 2 — Núm đã qua vạch nào?

Đặt hai vạch trên mặt núm. Dùng Ví dụ 1 để đọc số mV tại từng vạch. Giả sử ta được **1000 mV** và **2000 mV**. Cả hai đều nằm trong vùng đo của bốn board ở `ADC_11db`.

Vẫn dùng Hình 07.24 và Serial Monitor ở 115200 baud. Thay toàn bộ `src/main.cpp` bằng chương trình dưới. Để dùng vạch của mình, điền số nhỏ hơn vào `firstMarkMv` và số lớn hơn vào `secondMarkMv`.

```cpp
#include <Arduino.h>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t pinA = 34;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t pinA = 4;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t pinA = 0;
#endif

constexpr int firstMarkMv = 1000;
constexpr int secondMarkMv = 2000;

void setup() {
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
}

void loop() {
  int mv = analogReadMilliVolts(pinA);

  if (mv < firstMarkMv) {
    Serial.println("Truoc vach 1");
  } else if (mv < secondMarkMv) {
    Serial.println("Tu vach 1 den truoc vach 2");
  } else {
    Serial.println("Tu vach 2 tro di");
  }
  delay(100);
}
```

| Số đọc minh họa | Vị trí chương trình báo |
|---|---|
| 900 mV | Trước vạch 1 |
| 1000 mV hoặc 1650 mV | Từ vạch 1 đến trước vạch 2 |
| 2000 mV hoặc 2100 mV | Từ vạch 2 trở đi |

Ba số `1200 → 1500 → 1800` bây giờ cho cùng một thông báo. Lần này chương trình tự gom chúng vào một đoạn. Ta vẫn có thể in mV để thấy núm di chuyển. Ở vùng bão hòa, ngay cả số mV cũng có thể đứng yên.

Nếu đặt núm sát một vạch, thông báo có thể đổi qua đổi lại dù ta đã buông tay. Mục 07.8 sẽ xử lý riêng chuyện này.

### Muốn đo hết hành trình núm trên C3

Trên C3, lấy 2500 chia cho 3300, ta được khoảng 76%. Với biến trở tuyến tính lý tưởng, **khoảng 24% cuối hành trình** nằm ngoài vùng đo công bố, ngay cả ở thang rộng nhất.

![Điện áp tại W tăng suốt hành trình, phần ngoài vùng đo trên C3 bắt đầu ở khoảng 76 phần trăm](images/07-29-travel.svg)

*Hình 07.29 — Hành trình tính từ đầu GND. Mốc 76% cho biết lúc W đi qua 2500 mV. Vị trí đầu tiên xuất hiện mã 4095 trên một chip cụ thể có thể khác.*

Muốn đưa cả hành trình vào vùng đo của C3, ngắt nguồn rồi thêm **4,7 kΩ nối tiếp giữa Vs và đầu trên của biến trở 10 kΩ**. Vẫn nối đầu dưới xuống GND và W vào GPIO A. Với linh kiện danh định, điện áp lớn nhất ở W còn `3300 × 10 / (4,7 + 10) ≈ 2245 mV`. Với mạch thật, kiểm tra trường hợp nguồn cao nhất, biến trở có trị số lớn nhất và điện trở nối tiếp có trị số nhỏ nhất theo dung sai của linh kiện.

![Thêm điện trở nối tiếp phía trên biến trở để hạ điện áp cực đại tại W](images/07-30-external.svg)

*Hình 07.30 — Phương án riêng cho núm xoay C3 ở `ADC_11db`. Ở giữa núm nay chỉ khoảng 1122 mV. Chỉ áp dụng điện trở nối tiếp cho mạch núm này. Khi dùng Ví dụ 2, đo lại hai vạch sau khi đổi mạch.*

Đây cũng là lý do phải biết mạch trước khi diễn giải số đo. Hai chiếc núm cùng xoay đến giữa, cùng gọi `analogReadMilliVolts(0)`, một chiếc cho khoảng 1650 mV và một chiếc cho khoảng 1122 mV. Cả hai đều có thể đúng.

Muốn hiển thị phần trăm hành trình, dùng số mV đo ở hai đầu của biến trở tuyến tính làm mốc 0% và 100% sau khi kiểm tra ADC còn phân biệt được các vị trí trên suốt hành trình.

---

## 07.6. Ứng dụng · Từ hai điện trở đến một chiếc nhiệt kế

Với biến trở, ta vừa thay đổi điện áp bằng cách xoay núm. Bây giờ hãy để nhiệt độ làm việc ấy.

![Điện trở nhiệt dạng đĩa trên bảng mạch](images/07-31-ntc.jpg)

*Hình 07.31 — Điện trở nhiệt NTC dạng đĩa. Hình dáng chưa cho biết trị số hay đường đặc tuyến của cảm biến. Ảnh Soumyapatra13, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NTC_Thermistor.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

**NTC** là viết tắt của *Negative Temperature Coefficient*. Trong vùng sử dụng của điện trở nhiệt này, nhiệt độ tăng thì điện trở giảm.

Chọn một NTC có điện trở danh định **10 kΩ ở 25 °C** và hệ số **B = 3950 K** cho vùng nhiệt độ quanh phòng. Trị số 10 kΩ cho ta một điểm trên đường cong. Hệ số B cho biết điện trở biến thiên nhanh đến đâu quanh điểm đó.

### Thay hai nửa của biến trở

> **Dùng mạch đo riêng trên bàn**
>
> Ngắt nguồn trước khi thay dây. Dùng cảm biến rời và 3V3 của board. Không ghép chân ADC vào dây gia nhiệt hoặc mạch cảm biến đang nối với bộ điều khiển máy in. Điện áp từ mạch khác có thể làm hỏng ESP32. Chương trình chỉ hiển thị nhiệt độ phòng, không dùng để điều khiển hay bảo vệ bộ gia nhiệt.

Tháo biến trở. Dùng lại GPIO A ở mục 07.4 và nguồn Vs ở Hình 07.22. Trên hai board S3, gạt công tắc về OFF trước khi cấp nguồn, nạp lại hoặc RESET. Khi chương trình bắt đầu in, gạt sang ON để cấp điện cho mạch đo.

![Điện trở cố định từ Vs đến M, NTC và tụ từ M xuống GND, M tới GPIO A](images/07-32-thermometer.svg)

*Hình 07.32 — Phía trên là Rf = 10 kΩ, ưu tiên dung sai 1%. Phía dưới là NTC. Tụ gốm 100 nF mắc song song với NTC, đặt gần GPIO A. Dây từ M tới GPIO A nên ngắn.*

Ở 25 °C, hai điện trở bằng nhau. Điểm M ở nửa nguồn, **1650 mV** nếu Vs là 3300 mV. Làm ấm NTC, điện trở phía dưới nhỏ đi, điểm M bị kéo gần GND hơn. Vậy **nhiệt độ tăng, điện áp giảm**. Đổi chỗ hai điện trở thì cả chiều biến thiên lẫn công thức tính đều thay đổi.

### 1200 mV là bao nhiêu độ?

Khi điện áp đã ổn định, cùng một dòng chạy qua Rf và NTC. Biết điện áp trên mỗi điện trở, ta biết ngay tỉ số điện trở của chúng.

```text
Trên NTC          1200 mV
Trên Rf           3300 − 1200 = 2100 mV
Rntc              10 000 Ω × 1200 / 2100
                  ≈ 5714 Ω
```

Cảm biến đã ấm hơn 25 °C vì điện trở nhỏ hơn 10 kΩ. Muốn biết ấm hơn bao nhiêu, ta cần đường đặc tuyến của nó.

![Điện trở NTC và điện áp tại M cùng giảm khi nhiệt độ tăng](images/07-33-beta.svg)

*Hình 07.33 — Mô hình Beta với NTC 10 kΩ ở 25 °C, B = 3950 K, Rf = 10 kΩ và Vs = 3,3 V. Hai đồ thị dùng chung trục nhiệt độ.*

| Nhiệt độ | Rntc gần đúng | Điện áp tại M |
|---|---:|---:|
| 10 °C | 20,17 kΩ | 2206 mV |
| 20 °C | 12,54 kΩ | 1836 mV |
| 25 °C | 10,00 kΩ | 1650 mV |
| 30 °C | 8,04 kΩ | 1470 mV |
| 40 °C | 5,30 kΩ | 1143 mV |

Tra bảng, 1200 mV ứng với nhiệt độ gần 40 °C. Tính theo mô hình Beta được khoảng **38,15 °C**. Hai hàm `ntcOhm()` và `toCelsius()` bên dưới làm lần lượt hai bước ấy.

### Ví dụ 3 — Một số đo, một nhiệt độ

Với mạch Hình 07.32, chép chương trình vào `src/main.cpp` và mở Serial Monitor ở 115200 baud. Nếu biết điện áp thật lúc mạch đang chạy, sửa `supplyMv` theo mV. Nhập trị số điện trở cố định theo Ω vào `fixedOhm`. Lấy `r25Ohm` và `betaK` theo tài liệu NTC.

Mỗi lần hiển thị, chương trình đọc **một mẫu mV**. Hai điện áp dùng trong phép chia là `mv` và `supplyMv - mv`. Cả hai phải dương để tính được điện trở và lấy logarit. Vì thế ta chặn ngay hai đầu trước khi tính.

```cpp
#include <Arduino.h>
#include <math.h>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t pinA = 34;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t pinA = 4;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t pinA = 0;
#endif

constexpr float supplyMv = 3300.0f;
constexpr float fixedOhm = 10000.0f;
constexpr float r25Ohm = 10000.0f;
constexpr float betaK = 3950.0f;

float ntcOhm(float mv) {
  float dropMv = supplyMv - mv;
  return fixedOhm * mv / dropMv;
}

float toCelsius(float ohm) {
  float ratio = ohm / r25Ohm;
  float invK = 1.0f / 298.15f + logf(ratio) / betaK;
  return 1.0f / invK - 273.15f;
}

void showTemperature() {
  float mv = analogReadMilliVolts(pinA);
  if (mv <= 0 || mv >= supplyMv) {
    Serial.println("Check input / supply");
    return;
  }

  float ohm = ntcOhm(mv);
  float c = toCelsius(ohm);
  Serial.printf("%.0f mV  %.0f ohm  %.1f C\n",
                mv, ohm, c);
}

void setup() {
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
}

void loop() {
  showTemperature();
  delay(500);
}
```

Với `1650 mV`, chương trình sẽ in khoảng `25.0 C`. Dòng `Check input / supply` cho biết phép tính không dùng được điện áp vừa đọc. Hai điều kiện trên chỉ bảo vệ phép tính. Chẳng hạn, một điện áp bất thường **850 mV** vẫn lọt qua và cho ra một nhiệt độ. Ở mục 07.8, ta sẽ kiểm tra từng mẫu theo vùng nhiệt độ của căn phòng rồi mới lấy trung bình.

**Một phép thử đáng giữ.** Ngắt nguồn, thay riêng NTC bằng điện trở cố định 10 kΩ thứ hai. Với hai điện trở bằng nhau và nguồn đúng 3300 mV, kết quả lý tưởng là

```text
1650 mV  10000 ohm  25.0 C
```

Căn phòng có thể nóng đến 32 °C. Điện trở vừa lắp vẫn cứ khăng khăng rằng hôm nay là 25 °C. Phép thử này tách phần đo điện áp và tính toán khỏi đặc tính nhiệt của cảm biến.

Ngắt nguồn trước khi lắp lại NTC. Khi cảm biến ấm dần, hai cột đầu giảm và cột cuối tăng. Nếu nó nguội đi chậm, tăng tốc độ in cũng chẳng làm hạt NTC nguội nhanh hơn.

### Đứt dây nào?

![Nhánh NTC bị hở, NTC bị chập và dây M tới GPIO ADC bị đứt](images/07-34-faults.svg)

*Hình 07.34 — Ba sự cố với mạch đã được cấp điện. Dấu × đánh dấu chỗ đứt. Hình lược tụ để nhìn đường đi của dòng điện sau khi mạch đã ổn định.*

Đứt **nhánh NTC** để lại Rf kéo M lên gần Vs. ADC có thể đã bão hòa trước khi báo được 3300 mV. Nếu NTC chập, M bị kéo về gần GND. Đứt **dây từ M tới GPIO A** lại để GPIO A thả nổi. Nó thậm chí có thể cho vài số trông như số đo hợp lệ.

Vì vậy, thông báo chỉ nhắc kiểm tra đầu vào và nguồn. Một lần đọc thấp cũng có thể đến từ lỗi đọc ADC. Ngược lại, một con số trông giống nhiệt độ phòng chưa chứng minh được dây còn nguyên.

### Đọc thêm · Bên trong `toCelsius()`

Mô hình Beta dùng nhiệt độ tuyệt đối T tính bằng kelvin. Tại 25 °C, T₀ = 298,15 K và điện trở R₀ = 10 000 Ω. Hệ số B tính bằng kelvin. `logf()` lấy logarit tự nhiên của tỉ số hai điện trở.

```text
1/T = 1/T₀ + ln(Rntc / R₀) / B
°C  = T − 273,15
```

Khi Rntc bằng R₀, tỉ số bằng 1, logarit bằng 0. Ta trở về đúng 25 °C. Quanh đó, điện áp thay đổi khoảng 36 mV mỗi độ. Lệch 18 mV đã đủ làm kết quả xê dịch khoảng nửa độ. In thêm hai chữ số sau dấu phẩy chẳng giúp gì cho sai lệch ấy.

Còn 185 °C ở đầu chương? Bộ điều khiển có thể đi từ điện áp đến nhiệt độ theo đúng trình tự ta vừa dùng. Nhưng phải chọn cảm biến, mạch chia áp và đặc tuyến cho vùng nhiệt độ của đầu in. Khi NTC nóng lên, điện áp trong mạch trên bàn càng dồn về những bậc thấp nhất. Chiếc nhiệt kế dùng tốt trong phòng có thể đã hết thang từ rất lâu trước khi máy in sẵn sàng in lớp nhựa đầu tiên.

---

## 07.7. Ứng dụng · Joystick và vùng chết quanh tâm

Đẩy cần sang phải rồi buông tay. Lò xo đưa cần về giữa. Lần nào nó cũng đưa được con chạy về đúng một chỗ chứ?

![Cần analog trên tay cầm Wii Nunchuk](images/07-35-stick.jpg)

*Hình 07.35 — Cần analog trên Wii Nunchuk. Một ngón tay điều khiển cả hai trục. Ảnh Nzeemin, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wii_Nunchuk_Stick.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).*

Hãy nhìn vào bên trong một tay cầm khác. Khi tháo DualSense của PlayStation 5, iFixit cho thấy hai cụm biến trở nằm ở hai cạnh vuông góc của cơ cấu cần điều khiển. Một cụm theo dõi chuyển động trái–phải, cụm kia theo dõi chuyển động trước–sau. Lò xo đưa cần về giữa khi người chơi buông tay.

### Đọc hai trục theo mV

Với hai biến trở rời, mắc mỗi trục như Hình 07.24. Dùng chung Vs và GND, nối hai con chạy lần lượt với GPIO A và GPIO B ở mục 07.4. Ngắt nguồn khi thay dây. Hai board S3 dùng chung công tắc ở Hình 07.22. Các số đo dưới đây là ví dụ cho mạch hai biến trở rời.

Trong **Ví dụ 1**, giữ nguyên mọi dòng đến hết `setup()`. Thay toàn bộ `loop()` bằng khối dưới. Cả hai chân dùng chung `ADC_11db`. Mỗi dòng in hai số mV lấy ở hai thời điểm kế tiếp nhau.

```cpp
#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t pinB = 35;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t pinB = 5;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t pinB = 1;
#endif

void loop() {
  uint32_t xMv = analogReadMilliVolts(pinA);
  uint32_t yMv = analogReadMilliVolts(pinB);
  Serial.printf("X=%lu mV  Y=%lu mV\n",
                (unsigned long)xMv, (unsigned long)yMv);
  delay(100);
}
```

### Lấy điện áp lúc thả cần làm mốc

GPIO A đo trục trái–phải, GPIO B đo trục trước–sau. Tạm giữ trục trước–sau ở giữa và chỉ nhìn trục trái–phải.

Lúc mới lắp, ta thả cần và ghi nhớ số đo ở GPIO A là **1,65 V**. Ta chọn số đo ấy làm mốc ở tâm. Gạt nhẹ sang phải, ta đo được **1,70 V**. Điện áp đo được lệch **0,05 V** so với lúc thả cần. Gạt sang trái đến 1,60 V thì độ lệch cũng lớn chừng ấy, chỉ khác hướng.

Một hôm, buông tay rồi mà GPIO A vẫn báo 1,70 V. Đó là một biểu hiện của *drift*. Tiếp điểm có thể đã mòn, bám bẩn hoặc cơ cấu hồi vị không còn đưa cần về chỗ cũ.

### Khi nào phần mềm coi độ lệch bằng 0 V?

Ta có thể dặn chương trình coi mọi số đo **từ 1,55 V đến 1,75 V** là ở tâm. Khoảng ấy gọi là **vùng chết** (*dead zone*). Hãy nhìn chấm cam ở cùng vị trí trên hai hàng.

![Trước khi đặt vùng chết, chỉ 1,65 V cho độ lệch 0 V. Sau đó cả đoạn từ 1,55 V đến 1,75 V đều cho 0 V](images/07-36-zone.svg)

*Hình 07.36 — Gạt cần từ trái sang phải. Trục ngang ghi điện áp tại GPIO so với GND. Trục dọc ghi độ lớn của phần lệch so với tâm, trước và sau khi xử lý.*

**Trước khi đặt vùng chết**, chỉ một điểm ở đáy chữ V có độ lệch bằng 0. Tại chấm cam, GPIO A ở 1,70 V, lệch 0,05 V so với tâm 1,65 V.

**Sau khi đặt vùng chết**, đáy chữ V trở thành một đoạn nằm ngang. Chấm cam lọt vào đoạn ấy nên **phần mềm trả độ lệch 0 V**. In trực tiếp `analogReadMilliVolts(pinA)`, bạn vẫn thấy quanh `1700 mV`. Gạt tiếp đến 1,80 V, phần vượt khỏi vùng chết là 0,05 V.

Ở Hình 07.27, ADC đã gộp nhiều vị trí gần đáy thang vào cùng một số đọc. Với joystick, ta vẫn đo được những vị trí khác nhau và chủ động coi cả một vùng là vị trí nghỉ.

### Từ chữ V đến hình nón

Bây giờ cho cả hai trục cùng chuyển động. Hình dung ta xoay chữ V ở hàng trên quanh đường thẳng đứng đi qua tâm. Hai cạnh chữ V quét thành một mặt nón. Làm thế với hàng dưới, đoạn nằm ngang ở giữa quét thành một đĩa tròn.

![Chiều cao là độ lệch điện áp. Chấm cam cao 0,05 V trên nón nhọn và nằm ở 0 V trên đáy nón cụt](images/07-37-cones.svg)

*Hình 07.37 — Hai trục có cùng tỉ lệ. Ta cắt đi nửa trước của mỗi mặt nón để nhìn rõ đáy. Ở chấm cam, GPIO A vẫn đo được 1,70 V như Hình 07.36. Trục còn lại ở tâm. Đọc chiều cao của chấm, ta thấy 0,05 V ở bên trái và 0 V ở bên phải.*

**Mọi vị trí trên đáy phẳng đều cho 0 V.** Cần có thể lệch sang trái, sang phải hay chéo một chút khi ta thả tay. Miễn là điểm đo vẫn nằm trong đáy phẳng, chương trình sẽ coi cần đang ở tâm.

Chọn vùng này rộng bao nhiêu? Thử buông cần từ vài hướng rồi xem các số đo lúc nghỉ nằm ở đâu. Chọn vùng vừa đủ bao lấy chúng. Mở rộng thêm, ta sẽ bỏ qua cả những cú gạt nhẹ có chủ ý. Các mốc trong hình chỉ dành cho chiếc cần giả định này.

Nếu vừa buông cần mà màn hình vẫn báo lệch, ta cần biết các **mẫu mới** đang nói gì. Đó cũng là câu hỏi đầu tiên khi muốn làm mượt số đo.

---

## 07.8. Làm sạch số đo · Khi nào nên lọc?

Trở lại Ví dụ 1. Ta đã biết từng lần gọi `analogReadMilliVolts()` trả gì. Bây giờ mới đặt các mẫu cạnh nhau. Nếu đã chuyển sang mạch khác, ngắt nguồn trước khi nối lại biến trở.

Giữ núm của Hình 07.24 ở giữa. Đặt cả hai tay lên bàn. Chữ số cuối trên Serial Monitor vẫn thỉnh thoảng thay đổi.

Có lẽ chúng ta cần một chiếc núm xoay tốt hơn?

Hãy xem tám lần đọc minh họa của `analogReadMilliVolts(pinA)`, đơn vị mV.

```text
1649  1652  1648  1651
1650  1650  1651  1649
```

![Tám giá trị tức thời, đường trung bình và số lần xuất hiện của từng giá trị](images/07-38-noise.svg)

*Hình 07.38 — Bên trái giữ lại thứ tự thời gian. Bên phải gom các giá trị giống nhau vào cùng một cột. Cột 1650 mV có hai lần xuất hiện.*

Số lớn nhất và số nhỏ nhất chỉ cách nhau 4 mV. Trung bình vừa đúng 1650 mV. Nếu số tiếp theo là 1652, chừng ấy dữ kiện chưa đủ để kết luận có ai vừa xoay núm.

### Khi nào nên xem lại mạch?

**Dao động khi đứng yên.** Nguồn nuôi biến trở có thể dao động, dây có thể thu nhiễu, hoạt động chuyển mạch trong chip cũng có thể ảnh hưởng đến phép đo. Gần ranh giới hai bậc, một thay đổi rất nhỏ đã đủ đổi mã. Trung bình giúp giảm phần dao động ngẫu nhiên. Nhiễu lặp đúng nhịp lấy mẫu có thể rơi vào cùng một pha ở mọi lần đọc.

**Điện áp bị kéo lệch.** Ở giữa biến trở 10 kΩ, hai nửa cùng 5 kΩ. Nếu mắc thêm tải 5 kΩ từ W xuống GND, nửa dưới trở thành hai điện trở 5 kΩ song song, tương đương 2,5 kΩ. Điện áp tại W bây giờ là `3300 × 2,5 / (5 + 2,5) = 1100 mV`. Đọc 1100 mV có khi lại rất chính xác. Tải 5 kΩ là ví dụ về một mạch khác cùng nối vào W.

### Hai điện áp đứng yên, sao đổi kênh lại có thể làm lệch số đo?

Giả sử GPIO A luôn ở **2,0 V**, GPIO B luôn ở **0,5 V**. Cả hai dùng `ADC_11db`. Khi chương trình đọc A rồi đọc B, bộ chọn kênh trong Hình 07.16 chuyển từ A sang B. Hai nguồn đều là DC. Chính bộ chọn kênh làm điện áp đưa tới mạch lấy mẫu thay đổi.

Nhớ lại tụ nhỏ ở mục 07.2. Trong mô hình dưới đây, tụ vừa giữ 2,0 V của A. Khi nối sang B, tụ phải xả bớt điện để theo kịp mức 0,5 V. Nếu nguồn B có trở kháng cao, quá trình ấy chậm hơn.

![Hai nguồn DC cố định 2,0 V và 0,5 V. Sau khi chuyển sang B, điện áp tụ giảm nhanh với nguồn trở kháng thấp và giảm chậm với nguồn trở kháng cao.](images/07-39-settling.svg)

*Hình 07.39 — Trục dọc là điện áp trên tụ trong mô hình, trước khi đổi thành mã. Đọc tại vạch “Giữ mẫu B”. Đường liền đã gần 0,5 V. Đường đứt còn cao nên mẫu B có thể bị ảnh hưởng bởi A.*

**Cần chờ bao lâu?** Tốc độ lấy mẫu cho biết số mẫu mỗi giây. Nó không cho biết tụ được nối với B bao lâu trong mỗi lần đo. Thời gian cần để tới đủ gần 0,5 V còn phụ thuộc trở kháng nguồn, điện dung của mạch, mức chênh ban đầu và sai số chấp nhận được. Không có một con số `delay()` chung để chép cho mọi mạch. Chờ lâu trước khi gọi hàm cũng chưa chắc kéo dài thời gian tụ thực sự nối với B.

Nếu B đọc riêng thì đúng nhưng đọc ngay sau A lại lệch, hãy kiểm tra trở kháng nguồn B. Ví dụ, cùng xoay đến giữa, biến trở 1 MΩ và 10 kΩ đều cho nửa nguồn khi để hở. Loại 10 kΩ giúp tụ lấy mẫu tiến đến điện áp cần đo nhanh hơn.

### Tụ 100 nF ngoài chân có cùng nhiệm vụ không?

| Tụ | Làm gì? |
|---|---|
| Tụ lấy mẫu bên trong ADC | Giữ điện áp trong lúc bộ chuyển đổi tìm mã. |
| Tụ 100 nF mắc ngoài, từ W xuống GND | Cấp điện tích tại chỗ cho mạch lấy mẫu và làm giảm dao động nhanh ở W. |

![Tụ gốm từ W xuống GND ở gần chân ADC và đáp ứng khi điện áp thay đổi đột ngột](images/07-40-rc.svg)

*Hình 07.40 — Ở giữa biến trở 10 kΩ, nhìn từ W về hai đầu nguồn lý tưởng ta có 5 kΩ song song 5 kΩ, tức 2,5 kΩ. Với tụ 100 nF, sau khoảng 0,25 ms điện áp đi được 63% quãng thay đổi trong mô hình RC.*

Với núm xoay, có thể ngắt nguồn rồi mắc thêm tụ gốm 100 nF giữa W và GND, sát chân ADC. Tụ ngoài này cung cấp điện tích tại chỗ và làm suy giảm biến thiên nhanh. Nếu điều cần đo là một xung ngắn, nó có thể làm mất phần thú vị nhất của tín hiệu.

### Trung bình trượt hay đợi cả nhóm?

**Nếu cần làm mượt một giá trị hiển thị liên tục, hãy bắt đầu với trung bình trượt.** Mỗi mẫu mới cho một kết quả mới. Nếu cần một kết quả đại diện cho từng đợt đo riêng, chẳng hạn nhiệt độ phòng mỗi nửa giây, hãy lấy trung bình theo nhóm.

Trong hình dưới, **trung bình nhóm** gom bốn mẫu, báo một lần rồi bắt đầu nhóm mới. Với **trung bình trượt**, mỗi khi có mẫu mới ta tính lại trên tối đa bốn mẫu gần nhất.

Giả sử `analogReadMilliVolts(pinA)` trả về bốn mẫu 1000 mV rồi bốn mẫu 2000 mV. Hãy nhìn cả ba hàng ở mẫu thứ năm.

![Cùng tám mẫu mV. Trung bình nhóm có kết quả ở mẫu 4 và 8. Trung bình trượt cập nhật từng mẫu, từ mẫu 5 lần lượt là 1250, 1500, 1750 và 2000 mV.](images/07-41-averages.svg)

*Hình 07.41 — Dóng theo cột số 5. Nhóm mới chỉ có một mẫu nên chưa có kết quả. Cửa sổ trượt còn ba mẫu 1000 mV, thêm một mẫu 2000 mV nên báo 1250 mV.*

| Việc cần làm | Chọn cách nào? |
|---|---|
| Hiển thị điện áp hoặc theo dõi núm liên tục | `Mean4` cập nhật sau mỗi mẫu. Đổi lại, số đọc theo sau chuyển động thật một chút. |
| Đo theo đợt, cần cả min, max và trung bình | `readGroup()` ở Ví dụ 4. Đợi đủ một nhóm rồi dùng kết quả. |
| Tìm đỉnh ngắn | Giữ mẫu hoặc theo dõi `max`. Trung bình có thể che đỉnh. |
| Núm nhảy giữa hai trạng thái sát vạch | Dùng hai ngưỡng cho mỗi vạch. |
| Buông joystick rồi vẫn lệch tâm | Đặt vùng chết quanh tâm. |

**Chờ đủ mẫu và chặn chương trình là hai việc khác nhau.** `readGroup()` dưới đây tự đọc cả nhóm trong một lần gọi nên bên gọi phải chờ. Cũng có thể cộng dồn mỗi vòng `loop()` một mẫu, làm việc khác rồi chỉ công bố kết quả khi đủ nhóm.

### Ví dụ 4 — Đo một nhóm, in một dòng

Trở lại **tám mẫu** ở Hình 07.38. Dùng mạch Hình 07.24, thang `ADC_11db` và Serial Monitor ở 115200 baud. Chép trọn ví dụ vào `src/main.cpp`. Nếu chỉ cần phần đo, chép `GroupMv` và `readGroup()` sau `#include <Arduino.h>`. Gọi `GroupMv g = readGroup(pinA);` sau khi đã chọn thang. Bốn trường kết quả đều tính theo mV.

```cpp
#include <Arduino.h>

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t pinA = 34;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t pinA = 4;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t pinA = 0;
#endif

struct GroupMv {
  uint32_t last, low, high;
  float mean;
};

GroupMv readGroup(uint8_t pin) {
  constexpr int samples = 8;
  GroupMv g = {0, UINT32_MAX, 0, 0};
  uint32_t sum = 0;

  for (int i = 0; i < samples; ++i) {
    g.last = analogReadMilliVolts(pin);
    if (g.last < g.low)  g.low = g.last;
    if (g.last > g.high) g.high = g.last;
    sum += g.last;
    delay(5);
  }
  g.mean = sum / float(samples);
  return g;
}

void setup() {
  Serial.begin(115200);
  analogSetAttenuation(ADC_11db);
}

void loop() {
  GroupMv g = readGroup(pinA);
  Serial.printf("last=%lu min=%lu max=%lu ",
                (unsigned long)g.last,
                (unsigned long)g.low,
                (unsigned long)g.high);
  Serial.printf("avg=%.2f mV\n", g.mean);
}
```

Với tám mẫu ở trên, dòng kết quả là

```text
last=1649 min=1648 max=1652 avg=1650.00 mV
```

`readGroup()` **chờ cả nhóm**. Tám lần `delay(5)` đã chiếm khoảng 40 ms kể cả lần cuối, cộng thêm thời gian đọc. Nếu đổi `samples` thành 32, riêng phần chờ sẽ thành khoảng 160 ms.

Đây là một lần đáng thử xoay núm thật nhanh rồi dừng. Trong nhóm chứa cú xoay, `max − min` có thể lên tới hàng trăm mV. Mẫu cuối đã tới gần vị trí mới, còn trung bình vẫn nằm đâu đó giữa hai vị trí. Kết luận nguồn vừa bị nhiễu hàng trăm mV sẽ hơi oan cho bộ nguồn.

### Đỉnh đến sớm hay muộn?

Lấy lại tám số đo của Ví dụ 4. Lần này, chỉ đổi chỗ mẫu thứ 2 và mẫu thứ 7. Hãy xem đỉnh 1652 mV đi đâu.

![Hai nhóm tám mẫu có đỉnh ở mẫu thứ 2 và thứ 7, cùng cho trung bình 1650 mV](images/07-42-peak.svg)

*Hình 07.42 — Hàng trên là tám mẫu ở Hình 07.38. Hàng dưới, đỉnh đã dời về gần cuối nhóm. Cả hai lần, Serial Monitor đều hiện đúng dòng vừa thấy ở Ví dụ 4.*

`max` cho biết đỉnh cao bao nhiêu. **Cả bốn số `last`, `min`, `max` và `avg` vẫn chưa cho biết đỉnh xuất hiện lúc nào.** Muốn biết đỉnh rơi vào mẫu thứ mấy, ta cần lưu thêm số thứ tự của mẫu mỗi khi cập nhật `max`.

### Muốn có kết quả sau mỗi mẫu

Với **trung bình trượt** (*moving average*), ta giữ bốn mẫu gần nhất. Khi mẫu thứ năm đến, mẫu thứ nhất rời cửa sổ.

```text
[1649 1652 1648 1651] 1650    → 1650,00
 1649 [1652 1648 1651 1650]   → 1650,25
```

Để dùng ngay, giữ nguyên Ví dụ 1 đến hết `setup()`, thay toàn bộ `loop()` và phần sau nó bằng khối dưới đây. Trong ứng dụng khác, chép riêng lớp `Mean4` rồi tạo một đối tượng cho mỗi chân cần lọc.

```cpp
class Mean4 {
  uint32_t samples[4] = {};
  unsigned next = 0;
  unsigned count = 0;

public:
  float add(uint32_t mv) {
    samples[next] = mv;
    next = (next + 1) % 4;
    if (count < 4) ++count;

    uint32_t sum = 0;
    for (uint32_t value : samples)
      sum += value;
    return sum / float(count);
  }
};

Mean4 voltage;

void loop() {
  uint32_t mv = analogReadMilliVolts(pinA);
  Serial.print(mv);
  Serial.print(" -> ");
  Serial.println(voltage.add(mv), 2);
  delay(100);
}
```

`add()` trả kết quả ngay với mẫu vừa đưa vào. Ba lần đầu, nó chia lần lượt cho 1, 2 và 3. Từ lần thứ tư, luôn chia cho 4. Vị trí ghi tiếp theo lần lượt là 0, 1, 2, 3 rồi trở về 0. Tạo `voltage` **ngoài** `loop()` để mẫu cũ còn đó khi có mẫu mới.

![Đầu vào từ 1 V lên 2 V, trung bình bốn mẫu theo kịp sau bốn mẫu mới](images/07-43-window.svg)

*Hình 07.43 — Khi cửa sổ đang đầy các mẫu 1 V, bốn mẫu 2 V liên tiếp cho 1,25 V, 1,50 V, 1,75 V rồi 2,00 V. Với nhịp khoảng 100 ms, từ mẫu mới đầu tiên đến mẫu mới thứ tư có ba khoảng chờ.*

Làm mượt số đo có cái giá là độ trễ. Nếu đồng hồ luôn đọc cao hơn 20 mV, lấy trung bình một nghìn lần sẽ cho một kết quả cao hơn 20 mV rất ổn định.

### Núm xoay · Giữ nguyên thông báo khi số đo sát vạch

Giả sử lúc vừa vượt vạch 1000 mV, ta thấy `1002 → 998 → 1001`. Ví dụ 2 đổi thông báo ba lần nếu ban đầu ở dưới vạch. Ta có thể yêu cầu núm đi qua vạch thêm 10 mV mới đổi. Đi lên tới 1010 mV mới tính là qua, đi xuống tới 990 mV mới tính là quay lại. Khoảng giữa giữ kết quả trước. Đó là **độ trễ ngưỡng** (*hysteresis*).

Giữ nguyên Ví dụ 2 đến hết `setup()`. Thay toàn bộ `loop()` bằng khối sau. Chọn `bandMv` nhỏ hơn nửa khoảng cách giữa hai vạch. Cả hai vạch phải còn đủ chỗ cho biên này trong thang đo.

```cpp
constexpr int bandMv = 10;

bool pastMark(int mv, int mark, bool wasPast) {
  if (wasPast) return mv > mark - bandMv;
  return mv >= mark + bandMv;
}

void loop() {
  int mv = analogReadMilliVolts(pinA);
  static bool first = mv >= firstMarkMv;
  static bool second = mv >= secondMarkMv;

  first = pastMark(mv, firstMarkMv, first);
  second = pastMark(mv, secondMarkMv, second);

  if (second) Serial.println("Tu vach 2 tro di");
  else if (first) Serial.println("Tu vach 1 den truoc vach 2");
  else Serial.println("Truoc vach 1");
  delay(100);
}
```

Lần đầu, hai biến `static` lấy trạng thái theo đúng hai vạch. Các lần sau, mỗi vạch nhớ riêng núm đã qua hay chưa. Phép so sánh dùng số nguyên mV, không cần chờ gom mẫu.

### Nhiệt kế · Kiểm tra từng mẫu trước khi lấy trung bình

Quay lại mạch Hình 07.32 và Ví dụ 3. Với bài đo **10–40 °C**, giá trị danh định ở M đi từ 2206 xuống 1143 mV. Ta chọn nhận mẫu từ **950 đến 2350 mV**, kể cả hai đầu. Như vậy có thêm 193 mV phía dưới và 144 mV phía trên cho sai lệch nguồn, điện trở, cảm biến, ADC và nhiễu.

Khoảng này giúp phát hiện số đo đáng ngờ trong bài nhiệt kế phòng. Nó rộng hơn vùng danh định và vẫn nằm trong vùng hiệu dụng ở `ADC_11db` của cả ba chip. Nó chưa đủ để bảo đảm mọi linh kiện đều đạt một sai số nhiệt độ cho trước. Một NTC hoàn toàn tốt đặt trong nước đá cũng có thể bị báo ngoài vùng.

Giả sử mạch thường cho 1650 mV. Trong một nhóm 16 mẫu, có một lần điện áp tụt xuống **850 mV**. ADC ở cả bốn board đều đo được mức này trên thang `ADC_11db`. Nhưng 850 mV đã nằm ngoài khoảng mà nhiệt kế phòng chấp nhận.

![Một mẫu 850 mV nằm ngoài khoảng 950–2350 mV nhưng trung bình 1600 mV vẫn lọt qua kiểm tra](images/07-44-outlier.svg)

*Hình 07.44 — Nếu chỉ kiểm tra trung bình, cả hai nhóm đều hợp lệ. Nhiệt kế sẽ báo 26,4 °C thay vì 25,0 °C chỉ vì một mẫu bất thường.*

Trong **Ví dụ 3**, giữ nguyên mọi thứ trừ hàm `showTemperature()`. Thay riêng hàm đó bằng cả khối sau. Hai ngưỡng `minMv` và `maxMv` chỉ dành cho mạch và vùng nhiệt độ ở trên. Tính lại chúng nếu thay nguồn, linh kiện hoặc dải nhiệt độ.

```cpp
constexpr uint32_t minMv = 950;
constexpr uint32_t maxMv = 2350;

bool readRoomMv(uint8_t pin, float& meanMv) {
  constexpr int samples = 16;
  uint32_t sum = 0;

  for (int i = 0; i < samples; ++i) {
    uint32_t mv = analogReadMilliVolts(pin);
    if (mv < minMv || mv > maxMv) return false;
    sum += mv;
    delay(5);
  }
  meanMv = sum / float(samples);
  return true;
}

void showTemperature() {
  float mv;
  if (!readRoomMv(pinA, mv) || mv >= supplyMv) {
    Serial.println("Check input / supply");
    return;
  }

  float ohm = ntcOhm(mv);
  float c = toCelsius(ohm);
  Serial.printf("%.0f mV  %.0f ohm  %.1f C\n",
                mv, ohm, c);
}
```

`readRoomMv()` bỏ cả nhóm và trả `false` ngay khi gặp một mẫu ngoài 950–2350 mV, kể cả số 0 do lỗi đọc. Nếu đủ 16 mẫu hợp lệ, riêng các lần `delay(5)` đã chiếm khoảng 80 ms. Lúc đó ta mới đổi số mV trung bình sang °C.

### Joystick · Trễ hay lệch tâm?

Trở lại trục trái–phải ở mục 07.7. Nhìn các mẫu trước khi áp dụng vùng chết. Lần này ta muốn biết số đo lệch một lúc hay lệch mãi.

![Sau khi buông, các mẫu mới ở hàng trên trở về tâm, ở hàng dưới vẫn lệch phải](images/07-45-drift.svg)

*Hình 07.45 — Mỗi chấm là một lần đọc. Đường đứt là trung bình trượt của `Mean4`. Hãy nhìn các chấm sau vạch Buông trước.*

**Hàng trên.** Các mẫu mới đã về tâm. Trong cửa sổ vẫn còn vài mẫu lớn lúc ta đẩy cần sang phải. Từng mẫu cũ ra khỏi cửa sổ, đường trung bình hạ dần về tâm. Đó là độ trễ của bộ lọc.

**Hàng dưới.** Mẫu cuối cùng lúc ta đẩy cần đã ra khỏi cửa sổ từ lâu. Các mẫu mới vẫn lệch về bên phải. Lấy trung bình kỹ hơn có thể cho ta một con số rất ổn định, chẳng hạn 1,70 V. Nó vẫn lệch so với tâm 1,65 V đã lưu.

Nếu lần nào buông tay cũng về đúng 1,70 V, ta có thể ghi nhớ lại tâm. Nếu mỗi lần về một chỗ hơi khác nhau, đó là lúc cần đến đáy phẳng của Hình 07.37.

**Áp dụng cho một trục.** Dùng trục X ở GPIO A. Giữ nguyên Ví dụ 1 đến hết `setup()` và thay `loop()` bằng khối sau. Đặt `centerMv` theo số mV khi thả cần. `radiusMv` là bề rộng vùng chết về **mỗi phía**. Chương trình in cả số mV tại GPIO và độ lệch có dấu sau xử lý.

```cpp
constexpr int centerMv = 1650;
constexpr int radiusMv = 100;

int offsetMv(int mv) {
  int delta = mv - centerMv;
  if (delta > radiusMv) return delta - radiusMv;
  if (delta < -radiusMv) return delta + radiusMv;
  return 0;
}

void loop() {
  int mv = analogReadMilliVolts(pinA);
  Serial.printf("X=%d mV  offset=%d mV\n", mv, offsetMv(mv));
  delay(100);
}
```

Với `1700 mV`, độ lệch trả về là `0`. Với `1800 mV`, ta nhận `+50 mV`. Với `1500 mV`, ta nhận `−50 mV`. Khối này dùng cho một trục. Áp dụng độc lập cho hai trục sẽ cho vùng chết hình vuông. Đáy tròn ở Hình 07.37 xét khoảng cách đến tâm trên cả hai trục.

---

## 07.9. Tổng kết và tra cứu nhanh

### Tra nhanh năm hàm ADC

**Chọn thang chung rồi đọc `analogReadMilliVolts()`.** Hàm tự tạo kênh, chờ một mẫu mới và có thể trả 0 khi lỗi. Không cần `pinMode()`. Với các bài này, **`analogRead()` gần như vô dụng** vì mã thô phụ thuộc thang và các bước mã có thể rộng hẹp khác nhau. `4095` không có nghĩa là 3,3 V.

| Hàm Arduino-ESP32 | Tham số theo thứ tự | Trả về |
|---|---|---|
| **`analogSetAttenuation(a)`** | `adc_attenuation_t a` · thang chung trong `setup()` | `void` |
| **`analogReadMilliVolts(pin)`** | `uint8_t pin` · số GPIO | **`uint32_t` · mV đã hiệu chuẩn** |
| `analogRead(pin)` | `uint8_t pin` · chỉ khi cần chính mã ADC | `uint16_t` · mã thô, mặc định 0–4095 |
| `analogReadResolution(bits)` | `uint8_t bits` · 1–16, mặc định 12 | `void` · chỉnh độ rộng mã |
| `analogSetPinAttenuation(pin, a)` | `uint8_t pin` đã có kênh, `adc_attenuation_t a` · thang riêng | `void` · có thể làm sai mV |

### Chọn chân và thang đo

Chọn một thang chung chứa cả dao động của tín hiệu. **Không thang nào đo trọn 0–3,3 V.** Tra đặc tuyến theo board ở Hình 07.12–07.14, sai số ở Hình 07.19.

| Chân và vùng đo (mV) | Classic | Hai board S3 | C3 |
|---|---:|---:|---:|
| GPIO A / GPIO B | 34 / 35 | 4 / 5 | 0 / 1 |
| `ADC_0db` | 100–950 | 0–950 | 0–750 |
| `ADC_2_5db` | 100–1250 | 0–1250 | 0–1050 |
| `ADC_6db` | 150–1750 | 0–1750 | 0–1300 |
| `ADC_11db` | 150–3100 | 0–3100 | 0–2500 |

| Trước khi đo | Thao tác |
|---|---|
| Mọi board | Ngắt nguồn khi nối dây. Dùng chung GND, tín hiệu từ GND đến 3V3. Không đưa 5 V vào GPIO. |
| S3 · Hình 07.22 | Ngắt nhánh đo trước khi cấp nguồn, nạp hoặc RESET. Nếu mạch vừa chạy và có tụ, chờ một giây ở OFF. Bật lại khi chương trình chạy. |

### Chép đoạn nào?

| Tôi cần… | Dùng gì? | Chép ở đâu? |
|---|---|---|
| Đo điện áp hoặc tìm vạch trên núm | Đọc một mẫu, in mV | 07.5 · Ví dụ 1 |
| Xác định vị trí núm | So một mẫu mV với hai vạch | 07.5 · Ví dụ 2 |
| Đo nhiệt độ phòng | NTC · một mẫu mV sang °C | 07.6 · Hình 07.32 và Ví dụ 3 |
| Đọc hai chân | Hai trục, hai số mV liên tiếp | 07.7 · Đọc hai trục theo mV |
| Xem mức dao động | `GroupMv` và `readGroup()` · 8 mẫu, chờ cả nhóm | 07.8 · Ví dụ 4 |
| Cập nhật hiển thị liên tục | `Mean4` · trung bình trượt tối đa 4 mẫu | 07.8 · Muốn có kết quả sau mỗi mẫu |
| Tránh nhảy qua lại sát vạch | `pastMark()` · hai ngưỡng cho mỗi vạch | 07.8 · Núm xoay, thay `loop()` của Ví dụ 2 |
| Lọc nhiệt độ phòng | `readRoomMv()` · 16 mẫu hợp lệ hoặc báo lỗi | 07.8 · Nhiệt kế, thay `showTemperature()` của Ví dụ 3 |
| Giữ tâm joystick | `offsetMv()` · vùng chết một trục | 07.8 · Joystick, thay `loop()` của Ví dụ 1 |

### Thẻ đỏ · `analogSetPinAttenuation()`

Trên Arduino-ESP32 3.3.12, lệnh đổi thang riêng bị bỏ qua nếu chân chưa có kênh đọc đơn. Khi đã có kênh, lệnh chỉ đổi thang phần cứng của kênh. **Hiệu chuẩn vẫn theo thang chung lưu trong phần mềm**, nên số mV có thể sai. Dùng `analogSetAttenuation()` để áp lại thang chung cho mọi kênh.

### Ba điều cần nhớ

Thang đo khác với giới hạn điện của GPIO. Đã bão hòa thì đọc mV cũng không lấy lại được thông tin. Ưu tiên **trung bình trượt** để cập nhật liên tục, **trung bình nhóm** để lấy một kết quả mỗi đợt (Hình 07.41).

### Khi kết quả có vẻ lạ

| Hiện tượng | Kiểm tra trước |
|---|---|
| Luôn thấy 0 | Mã 0 chưa chắc là 0 V. Kiểm tra nguồn, GND, GPIO và lỗi đọc · Hình 07.28 |
| Xoay thêm vẫn đứng số | Dóng điện áp thật trên đặc tuyến của board · Hình 07.12–07.14 |
| Số ổn định nhưng sai | Thang riêng, tải tại điểm đo, nguồn cảm biến · 07.4 và 07.8 |
| B đọc riêng thì đúng, sau A lại lệch | Trở kháng nguồn B và tụ lấy mẫu · Hình 07.39 |
| Số nhảy hoặc phản ứng chậm | Dây hở, nhiễu, tụ và bộ lọc · 07.8 |
| Nhiệt kế báo lỗi | Nguồn và dây ở Hình 07.34. Bản lọc 07.8 còn kiểm tra 950–2350 mV |
| Buông cần vẫn lệch | Độ trễ, tâm đã lưu và vùng chết · 07.7–07.8 |

Muốn ADC tiếp tục đo trong lúc chương trình bận in? Xem [Chương 7.1 — ADC Continuous](../ESP32_Chapter_07_1/chapter_07_1.md).

---

Xoay núm về giữa, ta đo được khoảng 1,65 V. Muốn chiếc LED ở Chương 06 sáng dịu đi, ta sẽ làm gì khi `digitalWrite()` chỉ nhận HIGH hoặc LOW?

**[Chương 08 · PWM và LEDC — Điều khiển bằng thời gian](../ESP32_Chapter_08/chapter_08.md)**
