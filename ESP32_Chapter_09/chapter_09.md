# CHƯƠNG 09
# DAC — Tạo điện áp analog thực

*Biến trực tiếp một con số trong firmware thành mức điện áp phẳng trên chân chip*

---

Ở Chương 08, PWM đã giúp chân GPIO thoát khỏi cảnh chỉ biết bật và tắt bằng cách đóng cắt `0 V ↔ 3,3 V` thật nhanh. Khi cần một mức điện áp gần liên tục, thêm một điện trở và một tụ điện sau chân PWM sẽ tạo thành mạch lọc thông thấp RC để san phẳng chuỗi sóng vuông.

Nhưng ngay khi nhìn vào tín hiệu sau mạch lọc RC trên dao động ký, bạn sẽ thấy hai giới hạn cố hữu: nếu chọn tụ lớn để giảm **gợn sóng (*ripple*)**, điện áp sẽ phản hồi chậm chạp mỗi khi bạn đổi lệnh; còn nếu chọn tụ nhỏ để đổi mức nhanh, răng cưa lại hiện ra rõ rệt. Trong những bài toán cần tín hiệu analog thực sự — như tạo mức điện áp tham chiếu cho mạch so sánh, phát dạng sóng kiểm tra mạch khuếch đại, hay xuất tín hiệu âm thanh cơ bản — đóng cắt xung rồi lọc lại không phải lúc nào cũng là câu trả lời tốt nhất.

![Sóng sin 10 kHz liên tục hiển thị trên màn hình dao động ký tương tự ống tia âm cực](images/09-01-scope-sine.jpg)

*Hình 09.1 — Một sóng sin `10 kHz` liên tục trên màn hình dao động ký tương tự. Khác với sóng vuông PWM ở Hình 08.1 chỉ nhảy giữa hai mức biên, tín hiệu analog có thể dừng và biến thiên mượt qua mọi mức điện áp trung gian. Ảnh của Pittigrilli, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Sine_wave_10_kHz_displayed_on_analog_oscilloscope.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Đây là lúc chúng ta cần bộ **DAC** (*Digital-to-Analog Converter* — bộ chuyển đổi số sang tương tự). Thay vì đánh lừa tải bằng tỷ lệ thời gian bật–tắt, DAC nhận trực tiếp một số nguyên từ firmware và xuất thẳng ra chân vật lý một **mức điện áp liên tục** tương ứng.

Điểm cần biết ngay từ đầu trên họ ESP32: **không phải board nào trong bốn board của cuốn sách cũng có DAC tích hợp**. Chỉ riêng **ESP32 Classic** mang trong mình hai kênh DAC 8-bit; cả hai board ESP32-S3 và ESP32-C3 đều không có ngoại vi này. Chương này sẽ giúp bạn hiểu rõ cơ chế DAC, nắm chắc những giới hạn điện thực tế của DAC tích hợp trên ESP32 Classic, dùng đúng hai hàm Arduino đi kèm, và biết chính xác khi nào nên quay lại PWM + lọc RC hoặc chuyển sang một IC DAC ngoài cho cả bốn board.

---

## 09.1. Từ con số đến điện áp: bậc thang lượng tử hóa và khái niệm `Vref`

Một máy tính hay vi điều khiển chỉ lưu trữ được những con số rời rạc. Muốn biến một con số `uint8_t` (từ `0` đến `255`) thành điện áp vật lý, phần cứng DAC cần hai thứ: **một mức điện áp chuẩn để lấy làm thước đo** và **một mạng chia điện áp theo từng nấc đều nhau**.

### `Vref` — điện áp tham chiếu là gì?

Trước khi nói đến bất kỳ con số volt nào, hãy làm rõ khái niệm **`Vref`** (*Reference Voltage* — điện áp tham chiếu).

Bạn có thể hình dung `Vref` là **chiều cao tổng cộng của chiếc thang** mà bộ DAC dùng để chia bậc. Một bộ DAC không hề "biết" thế nào là `1,00 V` hay `2,50 V` một cách tuyệt đối; nó chỉ biết chia điện áp giữa `0 V` (`GND`) và `Vref` thành những phần bằng nhau.

Với bộ DAC **8-bit** như trên ESP32 Classic, đầu vào số có $2^8 = 256$ trạng thái từ `0` đến `255` (tức `255` khoảng chia từ đáy lên đỉnh). Trong mô hình lý tưởng, điện áp ngõ ra tỷ lệ thuận trực tiếp với `Vref`:

$$V_{\text{out}} = V_{\text{ref}} \times \frac{\text{code}}{255} \qquad (\text{code} \in [0..255])$$

Khoảng cách giữa hai mã số liền kề — gọi là **bước lượng tử hóa** hay **1 LSB** (*Least Significant Bit*) — bằng:

$$\Delta V = \frac{V_{\text{ref}}}{255}$$

Nếu `Vref = 3,30 V`, mỗi bước tăng thêm `1` đơn vị của `code` làm điện áp nhích lên xấp xỉ:

$$\Delta V = \frac{3,30\text{ V}}{255} \approx 0,01294\text{ V} \approx 12,94\text{ mV}$$

Hệ quả thực tế của `Vref` rất quan trọng và hay bị bỏ qua: **nếu `Vref` thay đổi, toàn bộ ngõ ra DAC sẽ trôi theo cùng tỷ lệ dù code trong firmware giữ nguyên không đổi.**

![Nguyên lý bậc thang 8-bit và vai trò quyết định của điện áp tham chiếu Vref](images/09-02-dac-staircase-vref.svg)

*Hình 09.2 — (A) Bộ DAC 8-bit biến số nguyên `0..255` thành 256 mức điện áp rời rạc từ `0 V` đến `Vref`. (B) `Vref` đóng vai trò chiều cao của cả thước đo: cùng ghi `code = 128`, nếu `Vref` là `3,30 V` thì mức lý thuyết là `1,66 V`, nhưng nếu `Vref` sụt xuống `3,10 V` thì điện áp tụt theo còn `1,56 V`.*

Trên các IC DAC chính xác chuyên dụng, người ta thường cấp riêng một nguồn `Vref` cực kỳ sạch và ổn định (chẳng hạn `2,500 V ± 0,05%` từ IC tạo áp chuẩn). Ngược lại, để tiết kiệm chi phí và số chân, **DAC tích hợp trên ESP32 Classic lấy thẳng đường nguồn `VDD3P3_RTC`** (đường nguồn `3,3 V` cấp cho miền RTC của chip) làm `Vref`.

Điều đó có nghĩa là:
- Nếu bộ ổn áp `3,3 V` trên dev board của bạn thực tế xuất ra `3,24 V` (hoặc tụt xuống `3,12 V` khi cắm qua một sợi cáp USB mỏng), mọi mức điện áp DAC đều thấp hơn công thức tính với `3,30 V`.
- Khi Wi-Fi hoặc Bluetooth trên ESP32 bật lên và rút dòng xung vài trăm miliampe, nhiễu gợn trên rail `3,3 V` sẽ đi thẳng vào `Vref` và xuất hiện trên chân DAC.
- **Không thể tùy chọn mức `Vref` tự do cho từng bài toán.** Khác với nhiều IC DAC ngoài có chân `VREF` độc lập để chọn dải `1,024 V`, `2,500 V` hay `5,0 V`, trên ESP32 Classic dải điện áp luôn bị khóa theo rail `3,3 V`. Nếu muốn thu hẹp dải xuống thấp hơn (ví dụ `0–1,0 V`) bạn phải lắp thêm **cầu chia áp** bên ngoài (thường kèm tầng đệm nếu có tải); còn nếu muốn nâng dải lên cao hơn `3,3 V` (ví dụ `0–5 V` hoặc `0–10 V` công nghiệp) hay dịch biên, bạn phải bổ sung **mạch op-amp khuếch đại với mạng điện trở** bên ngoài — tức cần thêm linh kiện phụ trợ thay vì chọn thẳng `Vref`.

### Bên trong khối DAC hoạt động ra sao?

Làm thế nào chip biến `code = 128` thành một nửa `Vref` mà không cần đóng cắt PWM?

Kiến trúc kinh điển nhất (và là nền tảng của DAC tích hợp trên ESP32) là **thang điện trở chia áp** (*resistor string*) kết hợp một **tầng đệm tương tự (*analog output buffer*)**:

1. Một chuỗi các điện trở giống hệt nhau nối nối tiếp giữa `Vref` (`VDD3P3_RTC`) và `GND`, tạo ra các nút chia áp cố định từ thấp đến cao.
2. Giá trị 8-bit bạn ghi vào thanh ghi điều khiển một mạng khóa điện tử, chọn đúng **một nút chia áp** duy nhất tương ứng với `code`.
3. Nút chia áp đó có trở kháng rất lớn nên không thể nối thẳng ra chân ngoài; nó được đưa qua một **tầng đệm nội** (bộ khuếch đại thuật toán cấu hình lặp lại điện áp) để xuất ra chân vật lý.

![Sơ đồ nguyên lý rút gọn bên trong một kênh DAC: thanh ghi 8-bit, thang điện trở chia áp và tầng đệm nội](images/09-03-resistor-string-buffer.svg)

*Hình 09.3 — Nguyên lý rút gọn của một kênh DAC tích hợp trên ESP32 Classic. Thanh ghi 8-bit giữ mã số, khóa chọn đúng một nấc trên thang điện trở nối giữa `Vref` và `GND`, rồi tầng đệm nội giữ điện áp phẳng liên tục trên chân vật lý mà không cần CPU tham gia.*

Chỉ cần nhìn vào Hình 09.3, bạn đã có thể tự suy ra gần như mọi ưu điểm lẫn nhược điểm của DAC ESP32 trước cả khi đọc datasheet:
- **Vì thanh ghi giữ nguyên trạng thái**, một khi bạn ghi `code = 128`, điện áp nằm yên ở mức đó mãi mãi mà CPU không phải làm thêm bất cứ việc gì.
- **Vì không hề đóng cắt `0 V ↔ 3,3 V`**, không có sóng vuông tần số cao, không có gợn sóng PWM (*ripple*) và không có độ trễ nạp tụ $\tau$ của mạch lọc RC.
- **Nhưng vì mọi thứ đi qua tầng đệm nội và bám vào `VDD3P3_RTC`**, ngõ ra DAC thừa hưởng trọn vẹn hai giới hạn phần cứng: không kéo được tải nặng và không chạm sát tuyệt đối hai biên nguồn — ta sẽ mổ xẻ kỹ ở mục 09.3.

---

## 09.2. Bản đồ phần cứng: không phải ESP32 nào cũng có DAC

Một trong những lỗi kinh điển khi lấy code cũ trên mạng cho ESP32 là biên dịch một chương trình có `dacWrite()` trên board ESP32-S3 hoặc ESP32-C3, rồi nhận ngay lỗi biên dịch kiểu `'dacWrite' was not declared in this scope`.

Đó không phải lỗi cài thiếu thư viện. Trong bốn board chuẩn của cuốn sách (đã lập hồ sơ đầy đủ tại Chương 02), **chỉ duy nhất ESP32 Classic có DAC tích hợp**:

| Board mục tiêu (Chương 02) | DAC tích hợp | Chân phần cứng | Macro `SOC_DAC_SUPPORTED` (`3.3.12`) | Phương án tạo analog |
|---|---|---|---|---|
| **ESP32 Classic (D0WD-V3)** | **Có** (2 kênh 8-bit) | `GPIO25` (`DAC1`), `GPIO26` (`DAC2`) | `1` (được định nghĩa) | DAC nội, PWM + lọc RC, hoặc DAC ngoài |
| **ESP32-S3 DevKit N16R8** | Không | — | Không định nghĩa | PWM + lọc RC hoặc DAC ngoài I²C/SPI |
| **ESP32-S3 SuperMini N4R2** | Không | — | Không định nghĩa | PWM + lọc RC hoặc DAC ngoài I²C/SPI |
| **ESP32-C3 SuperMini** | Không | — | Không định nghĩa | PWM + lọc RC hoặc DAC ngoài I²C/SPI |

![Bản đồ hỗ trợ DAC tích hợp trên bốn board mục tiêu và xung đột chân trên ESP32 Classic](images/09-04-boards-dac-map.svg)

*Hình 09.4 — Chỉ ESP32 Classic hỗ trợ hai kênh DAC cố định tại `GPIO25` (`DAC1`) và `GPIO26` (`DAC2`). Ba board S3 và C3 không có ngoại vi DAC trong silicon nên trình biên dịch không khai báo `dacWrite()` và `dacDisable()`.*

### Ba điều cần nhớ về chân DAC trên ESP32 Classic

1. **Chân cố định cứng — GPIO Matrix không đổi chân được.** Khác với LEDC PWM ở Chương 08 có thể gắn ra hầu hết các chân đầu ra, ngõ ra DAC là đường dây analog nối trực tiếp từ khối RTC analog ra đúng hai pad vật lý `GPIO25` và `GPIO26`. Trên board variant `esp32`, framework định nghĩa sẵn hai hằng tiện dụng là `DAC1` (`25`) và `DAC2` (`26`).
2. **Trùng với `ADC2` và hai cổng UART phụ mặc định trong Arduino-ESP32 `3.3.12` (nhưng KHÔNG đụng `Serial` qua USB).** Như đã ghi nhận ở Chương 02:
   - Cả `GPIO25` và `GPIO26` đều nằm trên `ADC2`. Khi một chân đang chạy DAC, bạn không thể đồng thời dùng nó làm đầu vào ADC hay GPIO số.
   - **Yên tâm về in debug qua USB:** đối tượng **`Serial` (không kèm số)** dùng để nạp code và in thông tin lên Serial Monitor của máy tính chạy trên `UART0` (`GPIO1 TX`, `GPIO3 RX`), hoàn toàn tách biệt với `GPIO25` và `GPIO26`. Vì vậy bạn **không cần đổi `Serial` hay sửa cấu hình `[env:esp32_classic]` ở Chương 02** khi dùng DAC.
   - Điểm cần lưu ý chỉ nằm ở hai cổng UART phụ dùng để nối thêm thiết bị ngoài: trong Arduino-ESP32 `3.3.12` (board `esp32dev`), ánh xạ mặc định của **`Serial2` (`UART2 TX`) là `GPIO25`** và **`Serial1` (`UART1 RX`) là `GPIO26`**. Nếu sau này firmware của bạn vừa dùng DAC vừa mở `Serial1` hoặc `Serial2`, chỉ cần chỉ định cặp chân khác khi khởi tạo (ví dụ `Serial2.begin(115200, SERIAL_8N1, 16, 17)` như Chương 02) để nhường trọn `GPIO25` và `GPIO26` cho DAC. Nếu khái niệm nhiều cổng UART lúc này nghe còn hơi lạ, đừng lo — ta sẽ mổ xẻ đầy đủ cơ chế `Serial` và `HardwareSerial` ở **Chương 13 — UART**.
3. **Luôn bọc code DAC bằng `#if SOC_DAC_SUPPORTED` nếu project nhắm tới nhiều board.** Trong `esp32-hal-dac.h` của Arduino-ESP32 `3.3.12`, toàn bộ khai báo `dacWrite()` và `dacDisable()` nằm bên trong khối `#if SOC_DAC_SUPPORTED`. Nhờ vậy, bạn có thể dùng chính macro này để chặn lỗi biên dịch hoặc chuyển nhánh sang PWM + lọc RC trên S3/C3 một cách chủ động:

```cpp
// API snippet — Kiểm tra khả năng hỗ trợ DAC ngay lúc biên dịch (Arduino-ESP32 3.3.12)
// Đặt ở đầu file nguồn hoặc bọc quanh các lời gọi dacWrite() / dacDisable().
#if SOC_DAC_SUPPORTED
  constexpr uint8_t DAC_OUT_PIN = DAC1;  // GPIO25 trên ESP32 Classic (có thể chọn DAC2 = 26)
#else
  #error "Board hiện tại (ESP32-S3/C3) không có DAC tích hợp. Xem mục 09.6 để dùng PWM + lọc RC."
#endif
```

Nếu dùng `#error` như trên, người biên dịch nhầm sang môi trường S3 hoặc C3 sẽ nhận được thông báo tiếng Việt rõ ràng thay vì một lỗi thiếu khai báo khó hiểu; hoặc bạn có thể thay nhánh `#else` bằng đường đi PWM + lọc RC ở mục 09.6 để cùng một mã nguồn chạy được trên cả bốn board.

---

## 09.3. Các giới hạn điện của ngõ ra DAC trên ESP32 Classic

Nhiều người mới dùng DAC lần đầu gặp ngay hai cú sốc nhỏ: ghi `dacWrite(25, 0)` mà đồng hồ vạn năng vẫn báo khoảng `0,07 V`, ghi `dacWrite(25, 255)` lại chỉ lên khoảng `3,15 V`; rồi khi thử cắm thẳng một chiếc loa mini `8 Ω` vào `GPIO25`, âm thanh gần như mất hút còn điện áp trên chân sụt thảm hại.

Cả hai hiện tượng đó đều không phải do chip hỏng. Chúng đến từ các giới hạn kỹ thuật rất cụ thể — và ta cần tách rạch ròi ba lớp giới hạn để không bao giờ đánh đồng chúng: **ngoại vi**, **phần cứng** và **phần mềm**.

### Khái niệm `rail-to-rail` — vì sao DAC ESP32 không chạm sát `0 V` và `3,3 V`?

Trong điện tử tương tự, hai đường nguồn cấp cho một mạch khuếch đại hoặc bộ DAC — ở đây là đường nguồn dưới **`0 V` (`GND`)** và đường nguồn trên **`Vref` (`~3,3 V`)** — được gọi là hai **đường ray nguồn (*power rails*)**.

Một ngõ ra được gọi là **rail-to-rail** khi điện áp của nó có thể vươn sát tới tận đường ray dưới (`0 V`) và sát tới tận đường ray trên (`Vref`), thường chỉ cách vài milivolt khi không tải. Ngược lại, một ngõ ra **không rail-to-rail** luôn để lại một khoảng hụt ở gần đáy và gần đỉnh, bởi các transistor bên trong tầng đệm nội cần một phần điện áp rơi tối thiểu để duy trì trạng thái làm việc tuyến tính.

Tầng đệm bên trong DAC của ESP32 Classic **không phải là tầng đệm rail-to-rail chính xác cao**, và datasheet ESP32 cũng không cam kết thông số sai số tuyến tính (INL/DNL) như các chip DAC đo lường chuyên dụng. Trong thực tế sử dụng với nguồn `3,3 V` không tải, bạn thường thấy:
- Ở `code = 0`, ngõ ra thường dừng quanh **`0,05–0,08 V`** thay vì chạm `0,00 V`.
- Ở `code = 255`, ngõ ra thường chỉ đạt khoảng **`3,10–3,20 V`** thay vì chạm sát `3,30 V`.
- Sát hai đầu dải (gần `0` và gần `255`), các bậc điện áp bị nén lại (phi tuyến); còn ở **vùng giữa khoảng `0,2 V` đến `3,0 V`** (tương ứng khoảng `code 20..235`), đường đặc tuyến tương đối thẳng và ít méo hơn nhiều.

![Minh họa khái niệm rail-to-rail lý tưởng và đặc tuyến thực tế không rail-to-rail của DAC ESP32 Classic](images/09-05-rail-to-rail-explained.svg)

*Hình 09.5 — So sánh ngõ ra rail-to-rail lý tưởng (A) với đặc tính thực tế không rail-to-rail của DAC tích hợp trên ESP32 Classic (B). Khi tạo sóng sin hoặc tín hiệu điều khiển nhạy méo biên, nên giữ dải mã nằm gọn trong vùng giữa (ví dụ `28..228`) thay vì ép sát `0` và `255`.*

Lời khuyên "nên chừa khoảng dự phòng ở hai đầu dải" ở đây có căn cứ rất rõ:
- **Đại lượng biến thiên:** mức điện áp thực tại biên dưới và biên trên thay đổi theo từng con chip, nhiệt độ và điện áp nguồn `VDD3P3_RTC`.
- **Hậu quả nếu không chừa dự phòng:** nếu bạn tạo một sóng sin trải hết từ `0` đến `255`, hai chóp trên và dưới của sóng sin sẽ bị bẹt phẳng (*clipping*), tạo ra méo hài rõ rệt; còn nếu bạn dùng `code = 0` để ngắt hẳn một mạch cần ngưỡng `< 0,02 V`, mạch phía sau có thể vẫn chưa tắt hoàn toàn.

### Giới hạn kéo tải và an toàn điện phần cứng

Bởi vì ngõ ra DAC đi qua một tầng đệm tương tự công suất rất nhỏ bên trong miền RTC, **chân DAC là ngõ ra tín hiệu (*signal output*), không phải ngõ ra cấp nguồn hay lái công suất**.

> **[CẢNH BÁO AN TOÀN PHẦN CỨNG — KHÔNG ĐẤU TẢI NẶNG HOẶC NGẮN MẠCH CHÂN DAC]**
>
> **Cần tránh:** Không nối trực tiếp chân `GPIO25` hoặc `GPIO26` (khi đang bật DAC) vào loa trở kháng thấp (`4–32 Ω`), động cơ, cuộn dây relay, đèn LED không có điện trở hạn dòng, hoặc nối tắt trực tiếp chân DAC xuống `GND` hay lên `3,3 V`.
>
> **Hậu quả:** Tầng đệm analog nội bị rút dòng vượt ngưỡng thiết kế sẽ khiến điện áp sụt mạnh, kéo nhiễu sang rail `3,3 V` và có nguy cơ làm hỏng vĩnh viễn mạch DAC hoặc pad GPIO trên chip.
>
> **Cách làm đúng:** Chỉ nối trực tiếp chân DAC vào thiết bị đo có trở kháng vào cao (đồng hồ vạn năng số, dao động ký — thường $\ge 1\text{ M}\Omega$) hoặc ngõ vào tín hiệu trở kháng cao (khuyến nghị $\ge 10\text{ k}\Omega$). Một mẹo rất vui khi trên bàn chưa có dao động ký: **chân đầu vào ADC của một board khác** (một chiếc ESP32 thứ hai, Arduino Uno R3/Nano, hay STM32, nối chung `GND`) cũng là tải trở kháng cao — bạn hoàn toàn có thể nối thẳng `GPIO25` sang chân ADC của board kia để đọc mẫu liên tục và vẽ sóng lên Serial Plotter như một "dao động ký tự chế" (dải `0–3,3 V` an toàn cho cả chân ADC `3,3 V` lẫn `5 V`; chỉ nhớ không bao giờ làm chiều ngược lại là đưa `5 V` vào chân ESP32). Khi cần cấp tín hiệu cho tải rút dòng lớn hơn (như loa, tai nghe, mạch công suất hoặc dây dài), **bắt buộc đặt một tầng đệm op-amp (*voltage follower*)** hoặc module khuếch đại âm thanh có tụ ghép nối tiếp ở giữa.

![So sánh nối thẳng tải trở kháng thấp và nối qua tầng đệm op-amp voltage follower sau chân DAC](images/09-06-load-and-opamp-buffer.svg)

*Hình 09.6 — (Trên) Đấu trực tiếp tải trở kháng thấp vào chân DAC khiến trở kháng nội kéo sụt áp, méo sóng và gây quá dòng. (Dưới) Tầng đệm op-amp cấu hình voltage follower lấy tín hiệu gần như không rút dòng từ ESP32, rồi dùng nguồn ngoài của op-amp để cấp dòng cho tải.*

Tóm gọn ba lớp giới hạn của DAC ESP32 Classic để dễ tra cứu:

| Lớp giới hạn | Phạm vi cụ thể | Ý nghĩa thực hành |
|---|---|---|
| **Phần cứng (an toàn điện)** | Ngõ ra tín hiệu áp `0..VDD3P3_RTC`, không kéo tải trở kháng thấp, không nối tắt xuống `GND`/`3,3 V`. | Đo bằng đồng hồ/dao động ký ($\ge 1\text{ M}\Omega$), nối vào ngõ vào $\ge 10\text{ k}\Omega$ hoặc chân ADC của board khác (ESP32, Uno/Nano, STM32, chung `GND`); tải nặng phải qua op-amp đệm / mạch khuếch đại. |
| **Ngoại vi (đặc tính DAC)** | Độ phân giải cố định `8 bit` (`256` mức, $\Delta V \approx 12{,}9\text{ mV}$ ở `3,3 V`); `Vref` bám `VDD3P3_RTC`; không rail-to-rail (~`0,05–0,08 V` đến ~`3,10–3,20 V`). | Kết quả có sai lệch tuyệt đối theo nguồn `3,3 V` và bị nén sát hai biên; nên đo thực tế `VDD` của board và chừa khoảng dự phòng khi tạo sóng. |
| **Phần mềm (API `3.3.12`)** | `value` kiểu `uint8_t` (`0..255`); chỉ tồn tại khi `SOC_DAC_SUPPORTED` bật; chỉ chấp nhận `GPIO25` và `GPIO26`. | Truyền số lớn hơn `255` sẽ bị cắt tràn 8-bit (`uint8_t` wraparound!) nếu không kẹp biên trước; gọi trên chân khác trả `false`; biên dịch trên S3/C3 sẽ lỗi nếu thiếu `#if SOC_DAC_SUPPORTED`. |

---

## 09.4. Hai hàm Arduino điều khiển DAC: `dacWrite()` và `dacDisable()`

So với 8 hàm của LEDC ở Chương 08, giao diện DAC của Arduino-ESP32 `3.3.12` gọn đến bất ngờ. Khi biên dịch cho ESP32 Classic, `#include <Arduino.h>` đã tự động nạp `esp32-hal-dac.h` với đúng **hai hàm**:

```cpp
bool dacWrite(uint8_t pin, uint8_t value);
bool dacDisable(uint8_t pin);
```

Đừng để sự ngắn gọn ấy đánh lừa — đằng sau hai dòng khai báo này có vài hành vi thực thi rất đáng nắm rõ để tránh lỗi âm thầm.

### Chuyện gì xảy ra khi gọi `dacWrite(pin, value)`?

1. **Kiểm tra chân:** Nếu `pin` không phải `25` (`DAC1`) hoặc `26` (`DAC2`), hàm ghi log lỗi và trả về `false` ngay lập tức.
2. **Lần gọi đầu tiên trên chân đó:** Arduino-ESP32 `3.3.12` quản lý tài nguyên chân qua hệ thống *Peripheral Manager* (`periman`). Nếu chân chưa được gắn vào DAC, `dacWrite()` sẽ tự động:
   - Gỡ bỏ ngoại vi trước đó đang chiếm chân (ví dụ chân đang ở chế độ GPIO số hoặc LEDC),
   - Chuyển pad sang chế độ analog (`gpio_config_as_analog` — ngắt mạch input/output số và tắt điện trở kéo pull-up/pull-down nội),
   - Cấp nguồn bật kênh DAC tương ứng,
   - Ghi `value` (`0..255`) vào thanh ghi xuất áp.
3. **Các lần gọi tiếp theo:** Kênh DAC đã sẵn sàng, nên `dacWrite()` chỉ ghi thẳng `value` mới vào thanh ghi phần cứng rồi trả về `true` ngay lập tức (**non-blocking**).
4. **Sau khi hàm trả về:** Phần cứng DAC **tự giữ mức điện áp phẳng đó liên tục** trên chân vật lý. Bạn không cần gọi lặp lại `dacWrite()` trong `loop()` để duy trì một mức điện áp DC tĩnh.

### Chuyện gì xảy ra khi gọi `dacDisable(pin)`?

Khi không còn cần xuất điện áp analog (chẳng hạn muốn tiết kiệm điện cho kênh DAC hoặc muốn trả `GPIO25`/`GPIO26` về dùng việc khác), bạn gọi `dacDisable(pin)`:

- Phần cứng tắt nguồn kênh DAC và tháo đăng ký trong `periman`.
- **Trạng thái điện của chân ngay sau đó:** chân **không** tự kéo xuống `0 V`! Ngược lại, ngõ ra DAC bị ngắt hẳn nên chân rơi về trạng thái trở kháng cao / thả nổi (**Hi-Z**). Nếu muốn kéo chân về `0 V` chắc chắn hoặc dùng lại làm GPIO số, bạn cần gọi `pinMode(pin, OUTPUT); digitalWrite(pin, LOW);` sau đó (lưu ý: gọi thẳng `pinMode()` trên một chân đang chạy DAC cũng sẽ nhờ `periman` tự động tắt DAC giúp bạn, nhưng gọi `dacDisable()` tường minh khi muốn ngừng xuất áp giúp ý định trong code rõ ràng hơn).
- **Cái bẫy âm thầm của `dacDisable()`:** Trong mã nguồn `esp32-hal-dac.c` của `3.3.12`, nếu bạn gọi `dacDisable(25)` khi `GPIO25` **hiện chưa gắn vào DAC** (chưa từng gọi `dacWrite(25, ...)`, hoặc đã gọi `dacDisable(25)` một lần trước đó rồi), hàm sẽ **trả về `false`** và in lỗi nội bộ! Vì vậy, khi kiểm tra giá trị trả về của `dacDisable()`, hãy chỉ gọi nó khi bạn biết kênh DAC đang bật (hoặc theo dõi bằng một biến cờ trạng thái).

![Biểu đồ thời gian hai làn thể hiện hành vi non-blocking của dacWrite() và trạng thái thả nổi sau dacDisable()](images/09-07-dac-timeline-periman.svg)

*Hình 09.7 — Diễn tiến giữa firmware và phần cứng DAC. Cả `dacWrite()` và `dacDisable()` đều non-blocking và trả về `bool` ngay. Sau `dacWrite()`, điện áp được phần cứng tự giữ phẳng trong khi CPU rảnh; sau `dacDisable()`, kênh tắt nguồn và chân chuyển sang trạng thái thả nổi (Hi-Z).*

### Hàm đổi milivolt sang mã 8-bit an toàn

Làm việc trực tiếp với mã `0..255` dễ nhầm lẫn khi bạn cần xuất một điện áp cụ thể theo milivolt, và càng dễ mắc lỗi tràn kiểu `uint8_t` (chẳng hạn truyền nhầm `300` vào `uint8_t` sẽ bị cắt còn `44` — tức từ lệnh gần `3,3 V` tụt thẳng xuống `0,57 V`!). Hai hàm tiện ích dưới đây dùng phép tính số nguyên `uint64_t`, làm tròn đúng nửa bậc và kẹp biên an toàn trong `[0..255]`, đồng thời cho phép bạn truyền đúng giá trị `vrefMv` đo được trên board thật của mình:

```cpp
// Reusable snippet — Quy đổi hai chiều giữa milivolt (mV) và mã DAC 8-bit (0..255)
// Đặt ở đầu file (trên setup()). Tham số vrefMv mặc định 3300 mV; nên thay bằng điện áp chân 3V3
// đo thực tế trên board ESP32 Classic của bạn để giảm sai số tỷ lệ.
// Lưu ý: công thức mô tả quan hệ lý tưởng; ngõ ra thực tế vẫn chịu biên không rail-to-rail (~0,08..3,15 V).
uint8_t millivoltsToDacCode(uint32_t targetMv, uint32_t vrefMv = 3300) {
  if (vrefMv == 0) {
    return 0;
  }
  if (targetMv >= vrefMv) {
    return 255;
  }
  uint32_t code = static_cast<uint32_t>(
      (static_cast<uint64_t>(targetMv) * 255ULL + (vrefMv / 2U)) / vrefMv);
  return (code > 255U) ? 255 : static_cast<uint8_t>(code);
}

uint32_t dacCodeToMillivolts(uint8_t code, uint32_t vrefMv = 3300) {
  return static_cast<uint32_t>(
      (static_cast<uint64_t>(code) * vrefMv + 127ULL) / 255ULL);
}
```

Hãy thử kiểm tra nhanh công thức trên bằng tay với `vrefMv = 3300`:
- `millivoltsToDacCode(0)` → `0` (`0 mV`).
- `millivoltsToDacCode(1650)` → `(1650 × 255 + 1650) / 3300 = 128` (`dacCodeToMillivolts(128)` → `1656 mV`, sai lệch nửa bậc `~6 mV` là giới hạn tự nhiên của độ phân giải 8-bit).
- `millivoltsToDacCode(4000)` → bị kẹp an toàn về `255`, không bị tràn vòng kiểu `uint8_t`.

### Ví dụ 1 — Nguồn điện áp tham chiếu điều chỉnh qua Serial

**Thiết lập phần cứng và mục tiêu:**
- **Board:** ESP32 Classic (`[env:esp32_classic]` ở Chương 02, không cần cấu hình PlatformIO bổ sung).
- **Đo kiểm:** Nối que đỏ của đồng hồ vạn năng số (thang DC Volt) hoặc đầu đo dao động ký vào **`GPIO25` (`DAC1`)**, nối que đen vào **`GND`** của board. **Không** đấu thêm tải trở kháng thấp.
- **Mục tiêu:** Nhập lệnh qua Serial Monitor (`115200 baud`, kết thúc dòng bằng `Newline` hoặc `CR+LF`):
  - `v 1650` — xuất xấp xỉ `1650 mV` (`1,65 V`),
  - `c 200` — ghi trực tiếp mã `200`,
  - `off` — tắt kênh DAC bằng `dacDisable(DAC1)` (không bị lỗi `false` ngay cả khi gõ `off` nhiều lần liên tiếp).

```cpp
// Complete example — Ví dụ 1: Bộ phát điện áp DC điều chỉnh qua Serial (ESP32 Classic)
// Cấu hình PlatformIO: dùng [env:esp32_classic] ở Chương 02.
// Nối đồng hồ vạn năng (thang DC V) giữa GPIO25 (DAC1) và GND; không gắn tải nặng.
#include <Arduino.h>
#include <cstdlib>
#include <cstring>

#if !SOC_DAC_SUPPORTED
  #error "Ví dụ 1 cần ESP32 Classic có DAC tích hợp (SOC_DAC_SUPPORTED). Xem mục 09.6 cho S3/C3."
#endif

// ---- Tham số dễ chỉnh ----
constexpr uint8_t  DAC_PIN      = DAC1;   // GPIO25 (có thể đổi sang DAC2 = 26)
constexpr uint32_t VREF_MV      = 3300;   // Đo chân 3V3 của board bằng đồng hồ rồi điền vào đây
constexpr size_t   CMD_BUF_SIZE = 32;

char cmdBuf[CMD_BUF_SIZE];
size_t cmdLen = 0;
bool dacActive = false;

uint8_t millivoltsToDacCode(uint32_t targetMv, uint32_t vrefMv = 3300) {
  if (vrefMv == 0) {
    return 0;
  }
  if (targetMv >= vrefMv) {
    return 255;
  }
  uint32_t code = static_cast<uint32_t>(
      (static_cast<uint64_t>(targetMv) * 255ULL + (vrefMv / 2U)) / vrefMv);
  return (code > 255U) ? 255 : static_cast<uint8_t>(code);
}

uint32_t dacCodeToMillivolts(uint8_t code, uint32_t vrefMv = 3300) {
  return static_cast<uint32_t>(
      (static_cast<uint64_t>(code) * vrefMv + 127ULL) / 255ULL);
}

void applyDacCode(uint8_t code) {
  if (!dacWrite(DAC_PIN, code)) {
    Serial.println("Loi: dacWrite() that bai (kiem tra lai chan DAC).");
    return;
  }
  dacActive = true;
  uint32_t idealMv = dacCodeToMillivolts(code, VREF_MV);
  Serial.printf("GPIO%u -> code = %u (ly thuyet ~%lu mV voi Vref=%lu mV)\n",
                DAC_PIN, code,
                static_cast<unsigned long>(idealMv),
                static_cast<unsigned long>(VREF_MV));
}

void turnOffDac() {
  if (!dacActive) {
    Serial.println("DAC dang tat san (khong goi dacDisable() de tranh tra false).");
    return;
  }
  if (dacDisable(DAC_PIN)) {
    dacActive = false;
    Serial.printf("Da tat DAC tren GPIO%u (chan dang o trang thai tha noi Hi-Z).\n", DAC_PIN);
  } else {
    Serial.println("Loi: dacDisable() tra ve false.");
  }
}

void processCommand(const char* line) {
  if (strcmp(line, "off") == 0) {
    turnOffDac();
    return;
  }

  if (line[0] == 'v' && line[1] == ' ') {
    long reqMv = strtol(line + 2, nullptr, 10);
    if (reqMv < 0) {
      reqMv = 0;
    }
    uint8_t code = millivoltsToDacCode(static_cast<uint32_t>(reqMv), VREF_MV);
    applyDacCode(code);
    return;
  }

  if (line[0] == 'c' && line[1] == ' ') {
    long reqCode = strtol(line + 2, nullptr, 10);
    if (reqCode < 0) {
      reqCode = 0;
    } else if (reqCode > 255) {
      reqCode = 255;
    }
    applyDacCode(static_cast<uint8_t>(reqCode));
    return;
  }

  Serial.println("Lenh hop le: 'v <mV>' (vd: v 1650), 'c <0..255>' (vd: c 128), hoac 'off'.");
}

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.println("DAC DC Generator san sang tren GPIO25 (DAC1).");
  Serial.println("Nhap 'v 1650', 'c 128', hoac 'off'.");

  // Dat muc khoi dau o giua dai (~1,65 V) de de kiem tra ngay bang dong ho
  applyDacCode(millivoltsToDacCode(1650, VREF_MV));
}

void loop() {
  while (Serial.available() > 0) {
    char ch = static_cast<char>(Serial.read());
    if (ch == '\r') {
      continue;
    }
    if (ch == '\n') {
      cmdBuf[cmdLen] = '\0';
      if (cmdLen > 0) {
        processCommand(cmdBuf);
      }
      cmdLen = 0;
    } else if (cmdLen < CMD_BUF_SIZE - 1) {
      cmdBuf[cmdLen++] = ch;
    }
  }
}
```

**Kết quả mong đợi và điều cần quan sát:**
- Ngay khi board khởi động, `GPIO25` giữ ổn định quanh `1,65 V` (dù `loop()` không hề gọi lại `dacWrite()`).
- Khi gõ lần lượt `v 500`, `v 1500`, `v 2500`, đồng hồ vạn năng bám khá sát giá trị lý thuyết — đặc biệt nếu bạn đo trước điện áp thật của chân `3V3` trên board (chẳng hạn `3260 mV`) rồi điền vào `VREF_MV`.
- Khi gõ `c 0` và `c 255`, bạn sẽ tự thấy ngay hiện tượng không rail-to-rail của mục 09.3: `c 0` thường vẫn nhỉnh hơn `0 V` một chút (~`0,05–0,08 V`), còn `c 255` thường dừng dưới `VREF_MV` khoảng `100–200 mV`.
- Khi gõ `off`, kênh DAC ngắt nguồn. Trên đồng hồ vạn năng trở kháng cao (`10 MΩ`), số đo trên `GPIO25` có thể trôi chậm hoặc dao động nhẹ theo nhiễu môi trường — đó chính là dấu hiệu trực quan nhất của trạng thái thả nổi (*Hi-Z*).

---

## 09.5. Tạo dạng sóng analog liên tục bằng bảng tra (LUT)

Giữ một mức điện áp DC tĩnh là công dụng thứ nhất của DAC. Công dụng thứ hai thú vị hơn nhiều: nếu bạn cập nhật `dacWrite()` liên tục theo một chuỗi giá trị định trước ở nhịp thời gian đều đặn, chân DAC sẽ "vẽ" ra một **dạng sóng analog** thực sự — sóng răng cưa, sóng tam giác, hay sóng sin.

### Vì sao nên dùng bảng tra (LUT) thay vì gọi `sin()` liên tục?

Giả sử bạn muốn phát một sóng sin `100 Hz` gồm `32` mẫu mỗi chu kỳ. Mỗi giây bạn phải đẩy ra `3 200` mẫu, tức cứ mỗi `312,5 µs` lại đổi giá trị một lần. Nếu ở mỗi bước bạn gọi phép tính dấu phẩy động `sinf(2 * PI * phase)` ngay trong vòng lặp, vừa tốn thời gian CPU, vừa dễ làm nhịp xuất mẫu không đều khi chương trình làm thêm việc khác.

Giải pháp kinh điển trong lập trình nhúng là **LUT (*Look-Up Table* — bảng tra tính sẵn)**: tính trước toàn bộ `32` giá trị `uint8_t` của một chu kỳ sóng sin và lưu thành mảng hằng `const uint8_t SINE_LUT[32]`. Lúc chạy, CPU chỉ cần đọc đúng một byte từ mảng và gọi `dacWrite()` — thao tác mất chưa tới vài microgiây.

Một chi tiết thiết kế thông minh nối thẳng với mục 09.3: thay vì kéo sóng sin trải hết từ `0` đến `255` (khiến hai đỉnh sóng bị bẹt do giới hạn không rail-to-rail), ta đặt tâm sóng ở `128` (`~1,65 V`) với biên độ `100`, nghĩa là mã chạy trong **`28..228`** (xấp xỉ `0,36 V .. 2,95 V`). Toàn bộ sóng sin nằm gọn trong vùng tuyến tính tốt nhất của DAC ESP32 Classic.

![Minh họa sóng sin 8-bit 32 mẫu/chu kỳ tạo bằng bảng tra LUT trong vùng tuyến tính 28..228](images/09-08-lut-sine-steps.svg)

*Hình 09.8 — Sóng sin `100 Hz` dựng từ mảng `SINE_LUT[32]` (`28..228`) với nhịp cập nhật $\Delta t = 10\,000 / 32 \approx 312\text{ µs}$. Chừa dải an toàn ở hai đầu (`< 28` và `> 228`) giúp đỉnh và đáy sóng sin không bị bẹt do đặc tính không rail-to-rail của tầng đệm nội.*

### Ví dụ 2 — Bộ phát sóng sin, tam giác và răng cưa dùng state machine không chặn vòng lặp

Đoạn mã dưới đây tổ chức bộ phát sóng trên `GPIO25` (`DAC1`) theo một **state machine** (*máy trạng thái*, nối mạch với Chương 05 và Chương 06) kết hợp nhịp `micros()` non-blocking:
- **Trạng thái khởi đầu:** `WaveMode::Sine`.
- **Sự kiện chuyển trạng thái:** nhận ký tự `'1'` (sang `Sine`), `'2'` (sang `Triangle`), hoặc `'3'` (sang `Sawtooth`) qua Serial Monitor.
- **Hành động ở từng trạng thái:** cứ mỗi `STEP_INTERVAL_US`, `sampleWaveCode()` lấy mẫu 8-bit tương ứng với trạng thái hiện hành (`currentMode`) và đẩy ra `dacWrite()` mà không chặn vòng lặp.

```cpp
// Complete example — Ví dụ 2: Phát sóng sin / tam giác / răng cưa bằng LUT và micros()
// Cấu hình PlatformIO: dùng [env:esp32_classic] ở Chương 02.
// Nối đầu đo dao động ký giữa GPIO25 (DAC1) và GND (nếu muốn quan sát chậm bằng đồng hồ vạn năng,
// đặt WAVE_FREQ_HZ = 1 để thấy điện áp lên xuống từng giây).
#include <Arduino.h>

#if !SOC_DAC_SUPPORTED
  #error "Ví dụ 2 cần ESP32 Classic có DAC tích hợp (SOC_DAC_SUPPORTED)."
#endif

// ---- Tham số dễ chỉnh ----
constexpr uint8_t  DAC_PIN      = DAC1;   // GPIO25
constexpr uint32_t WAVE_FREQ_HZ = 100;    // Đổi thành 1 Hz nếu quan sát bằng đồng hồ vạn năng
constexpr uint8_t  LUT_SIZE     = 32;     // 32 mẫu / chu kỳ
constexpr uint8_t  WAVE_MIN     = 28;     // ~0,36 V (tránh vùng lệch đáy)
constexpr uint8_t  WAVE_MAX     = 228;    // ~2,95 V (tránh vùng hụt trần)

// Khoảng thời gian giữa hai mẫu liên tiếp (microgiây).
// Với 100 Hz và 32 mẫu/chu kỳ: 1 000 000 / (100 * 32) = 312 µs.
constexpr uint32_t STEP_INTERVAL_US = 1000000UL / (WAVE_FREQ_HZ * LUT_SIZE);

// Reusable snippet — Bảng tra 32 mẫu sóng sin đã căn giữa (128 ± 100 → dải 28..228)
// Công thức: round(128 + 100 * sin(2 * pi * i / 32)), i = 0..31.
constexpr uint8_t SINE_LUT[LUT_SIZE] = {
  128, 148, 166, 184, 199, 211, 220, 226,
  228, 226, 220, 211, 199, 184, 166, 148,
  128, 108,  90,  72,  57,  45,  36,  30,
   28,  30,  36,  45,  57,  72,  90, 108
};

enum class WaveMode : uint8_t {
  Sine,
  Triangle,
  Sawtooth
};

// Reusable snippet — Sinh mẫu 8-bit theo chỉ số pha idx (0..LUT_SIZE-1)
// Không dùng phép tính dấu phẩy động lúc chạy; luôn nằm gọn trong [WAVE_MIN..WAVE_MAX].
uint8_t sampleWaveCode(WaveMode mode, uint8_t idx) {
  constexpr uint16_t SPAN = WAVE_MAX - WAVE_MIN;  // 200
  constexpr uint8_t  HALF = LUT_SIZE / 2;         // 16

  switch (mode) {
    case WaveMode::Sine:
      return SINE_LUT[idx];

    case WaveMode::Triangle: {
      // Nửa đầu (0..15): tăng tuyến tính từ WAVE_MIN lên WAVE_MAX;
      // Nửa sau (16..31): giảm tuyến tính từ WAVE_MAX về WAVE_MIN.
      uint8_t step = (idx < HALF) ? idx : static_cast<uint8_t>(LUT_SIZE - idx);
      return static_cast<uint8_t>(WAVE_MIN + (static_cast<uint16_t>(step) * SPAN) / HALF);
    }

    case WaveMode::Sawtooth:
      // Tăng đều từ WAVE_MIN (idx = 0) đến WAVE_MAX (idx = LUT_SIZE - 1), rồi rơi về WAVE_MIN.
      return static_cast<uint8_t>(
          WAVE_MIN + (static_cast<uint16_t>(idx) * SPAN) / (LUT_SIZE - 1));
  }
  return 128;
}

WaveMode currentMode = WaveMode::Sine;
uint8_t  sampleIdx   = 0;
uint32_t lastStepUs  = 0;

void setup() {
  Serial.begin(115200);
  delay(200);
  Serial.printf("Phat song %lu Hz (buoc %lu us) tren GPIO%u.\n",
                static_cast<unsigned long>(WAVE_FREQ_HZ),
                static_cast<unsigned long>(STEP_INTERVAL_US),
                DAC_PIN);
  Serial.println("Gui '1' (Sin), '2' (Tam giac), '3' (Rang cua).");

  dacWrite(DAC_PIN, sampleWaveCode(currentMode, 0));
  lastStepUs = micros();
}

void loop() {
  // 1. Đổi dạng sóng qua Serial mà không chặn nhịp phát mẫu
  if (Serial.available() > 0) {
    char cmd = static_cast<char>(Serial.read());
    if (cmd == '1') {
      currentMode = WaveMode::Sine;
      Serial.println("Che do: Song Sin (LUT)");
    } else if (cmd == '2') {
      currentMode = WaveMode::Triangle;
      Serial.println("Che do: Song Tam giac");
    } else if (cmd == '3') {
      currentMode = WaveMode::Sawtooth;
      Serial.println("Che do: Song Rang cua");
    }
  }

  // 2. Đẩy mẫu tiếp theo khi đủ thời gian bước (phép trừ unsigned an toàn khi micros() tràn)
  uint32_t nowUs = micros();
  if (nowUs - lastStepUs >= STEP_INTERVAL_US) {
    lastStepUs = nowUs;
    sampleIdx = static_cast<uint8_t>((sampleIdx + 1) % LUT_SIZE);
    dacWrite(DAC_PIN, sampleWaveCode(currentMode, sampleIdx));
  }
}
```

**Kết quả mong đợi và giới hạn tự nhiên của cách làm này:**
- Với `WAVE_FREQ_HZ = 100`, trên dao động ký bạn sẽ thấy sóng sin bậc thang mịn (`32` bậc/chu kỳ) dao động đối xứng giữa `~0,36 V` và `~2,95 V` không bị bẹt hai chóp; gửi `'2'` hoặc `'3'` state machine lập tức chuyển sang sóng tam giác hoặc răng cưa. Nếu chưa có dao động ký, bạn có hai cách kiểm chứng ngay trên bàn: sửa `WAVE_FREQ_HZ = 1` để nhìn số volt lên xuống từng giây trên đồng hồ vạn năng, **hoặc** nối `GPIO25` cùng `GND` sang chân ADC của một board khác (ESP32 thứ hai, Arduino Uno R3/Nano, STM32) chạy ở tần số `5–20 Hz` để vẽ trực tiếp dạng sóng lên Serial Plotter.
- **Giới hạn tần số và rung pha (*jitter*):** Ở Ví dụ 2, chính `loop()` đang tự đếm thời gian bằng `micros()` để gọi `dacWrite()`. Ở tần số vài hertz đến vài trăm hertz khi CPU rảnh, cách này rất gọn và đủ dùng. Nhưng khi bạn đẩy tần số lên vài kilohertz, hoặc khi firmware đồng thời chạy `Serial.print()`, đọc cảm biến hay bật Wi-Fi, vòng `loop()` có thể đến trễ vài chục đến vài trăm microgiây — làm khoảng cách $\Delta t$ giữa các bậc không còn đều nhau (*jitter*), khiến sóng bị rung và tần số thực tụt xuống.
- Ngoài ra, nếu bạn chỉ cần phát một sóng cosin tần số cố định mà không muốn CPU đẩy từng mẫu, đáng chú ý là **bản thân silicon ESP32 Classic còn tích hợp một bộ phát sóng cosin phần cứng** (*Cosine Wave Generator*) chạy độc lập theo xung nhịp RTC (và còn có chế độ đẩy mẫu liên tục bằng DMA ở tầng driver ESP-IDF / I²S). Trong phạm vi cuốn sách, lớp Arduino-ESP32 không bọc hai chế độ nâng cao đó; khi cần nhịp thời gian chính xác cho ứng dụng tổng quát, ta sẽ bước sang **hardware timer ở Chương 10**, còn khi cần truyền dòng mẫu âm thanh tốc độ cao thực thụ, ta sẽ làm việc với **I²S ở Chương 16**.

---

## 09.6. Đối chiếu trực tiếp: DAC tích hợp vs PWM qua lọc RC (và DAC ngoài)

Quay lại câu hỏi lớn nhất của chương này: **bạn đang có trong tay một trong bốn board của sách — khi cần một mức điện áp analog, nên chọn phương án nào?**

Hãy đặt thẳng hai giải pháp chúng ta đã nắm trong tay lên cùng một bài kiểm tra thực chiến: chuyển điện áp đầu ra từ **`0,80 V`** lên **`2,50 V`**, so sánh **DAC tích hợp của ESP32 Classic** với **PWM `25 kHz` (`10 bit`) đi qua mạch lọc thông thấp RC (`R = 10 kΩ`, `C = 100 nF`, $\tau = 1\text{ ms}$)** đã vẽ ở Hình 08.13.

![Đối chiếu đáp ứng bước từ 0,80 V lên 2,50 V giữa DAC tích hợp và PWM 25 kHz qua mạch lọc RC](images/09-09-step-response-dac-vs-rc.svg)

*Hình 09.9 — Đáp ứng bước (*step response*) khi đổi lệnh từ `0,80 V` lên `2,50 V`. DAC tích hợp nhảy gần như tức thì và nằm phẳng; còn PWM + lọc RC mất khoảng $5\tau \approx 5\text{ ms}$ mới bò lên gần ổn định (đạt ~99,3% mức đích) và luôn còn một phần gợn sóng răng cưa quanh mức mới.*

Bảng đối chiếu dưới đây giúp bạn ra quyết định chỉ trong vài giây:

| Tiêu chí kỹ thuật | DAC tích hợp (ESP32 Classic) | PWM + mạch lọc RC (Chương 08) | DAC ngoài I²C/SPI (vd. MCP4725) |
|---|---|---|---|
| **Hỗ trợ trên 4 board** | **Chỉ ESP32 Classic** (2 kênh cố định `GPIO25`, `GPIO26`) | **Cả 4 board** (mọi chân xuất LEDC hợp lệ) | **Cả 4 board** (qua bus I²C/SPI ở Phần III) |
| **Linh kiện ngoài tối thiểu** | `0` linh kiện (thêm op-amp nếu kéo tải nặng) | `1` điện trở `R` + `1` tụ `C` (thêm op-amp nếu kéo tải) | `1` module IC DAC (nối 4 dây nguồn + bus) |
| **Độ phân giải thực tế** | Cố định **`8 bit`** (`256` mức, $\approx 12,9\text{ mV}$) | Dễ đạt **`10–12 bit`** ở `10–25 kHz` (nhưng bị giới hạn bởi ripple) | Phổ biến **`12 bit`** (`4 096` mức, $\approx 0,8\text{ mV}$) đến **`16 bit`** |
| **Gợn sóng (*ripple*)** | **Không có** gợn chuyển mạch PWM | Luôn còn một ít ripple (giảm được bằng tăng $R \cdot C$ nhưng tăng trễ) | **Không có** gợn chuyển mạch PWM |
| **Tốc độ đổi mức điện áp** | **Rất nhanh** (tính bằng microgiây) | **Chậm** (phải đợi khoảng $5\tau$, thường vài ms đến vài chục ms) | Nhanh (phụ thuộc tốc độ bus I²C/SPI, thường chục–trăm µs) |
| **Đặc tính rail-to-rail & `Vref`** | **Không rail-to-rail** (~`0,08..3,15 V`), `Vref` dính nhiễu nguồn `VDD3P3_RTC` | Có thể tiến rất sát `0 V` và `VDD` (`duty 0%` và `100%`), vẫn phụ thuộc `VDD` | Nhiều dòng **rail-to-rail** tốt; dòng cao cấp cho phép gắn `Vref` chuẩn riêng |
| **Khả năng kéo tải** | Yếu (trở kháng ra nội, cần op-amp đệm cho tải thấp) | Rất yếu (chặn bởi chính điện trở `R`, ví dụ `10 kΩ` → bắt buộc đệm nếu có tải) | Tốt hơn RC, vẫn là ngõ tín hiệu (vài mA) |

### Phương án cho ESP32-S3 và ESP32-C3: xuất điện áp DC chậm bằng PWM + lọc RC

Nếu bạn đang cầm trên tay **ESP32-S3 DevKit**, **ESP32-S3 SuperMini** hay **ESP32-C3 SuperMini** và chỉ cần tạo một điện áp DC thay đổi chậm (ví dụ chỉnh ngưỡng so sánh, chỉnh độ sáng driver nhận tín hiệu `0–3,3 V` trở kháng cao, hay kiểm tra mạch analog đơn giản), bạn **không cần đổi board**.

Chỉ cần lắp thêm mạch lọc thông thấp RC (`R = 10 kΩ`, `C = 100 nF`, hằng số thời gian $\tau = 1\text{ ms}$) vào một chân xuất LEDC an toàn (`GPIO4` trên hai board S3, `GPIO3` trên C3 SuperMini, `GPIO23` trên Classic) rồi dùng thẳng cặp hàm **`initPwmRcDac()`** và **`pwmRcWriteMillivolts()`** chạy ở `25 kHz`, `10 bit` đã chuẩn bị sẵn tại **Chương 08 — mục `08.7` (Hình `08.13`)**. Hãy nhớ hai ràng buộc cốt lõi của cách này: đợi tối thiểu ~`5 ms` ($5\tau$) sau mỗi lần đổi mức để tụ nạp ổn định, và không đấu trực tiếp tải trở kháng thấp sau tụ lọc nếu chưa qua tầng đệm op-amp.

### Khi nào nên dùng một module DAC ngoài như MCP4725?

Nếu bài toán của bạn rơi vào một trong các yêu cầu sau — bất kể bạn đang dùng Classic, S3 hay C3 — hãy ngừng cố "ép" DAC 8-bit tích hợp hay mạch lọc RC và chuyển sang một **IC DAC ngoài**:
- Bạn cần độ phân giải mịn hơn nhiều so với `12,9 mV/bậc` của 8-bit (chẳng hạn `12 bit` cho bước chỉ `~0,8 mV` ở `3,3 V`),
- Bạn cần đầu ra **rail-to-rail** sạch ở gần `0 V` và `3,3 V`,
- Bạn cần điện áp analog thực trên **ESP32-S3** hoặc **ESP32-C3** mà không chấp nhận độ trễ `5 ms` và gợn sóng của lọc RC.

![Ảnh thực tế module DAC 12-bit giao tiếp I2C dùng chip MCP4725](images/09-10-mcp4725-module.jpg)

*Hình 09.10 — Một bo mạch module **MCP4725** thực tế: chip DAC **12-bit** nhỏ xíu (gói 6 chân ở giữa bo) nhận giá trị `0..4095` qua hai dây I²C (`SDA`, `SCL`) và xuất điện áp analog rail-to-rail ra chân `VOUT` — dùng chung được cho cả bốn board ESP32 Classic, S3 và C3. Ảnh từ Adafruit Learning System ([MCP4725 12-Bit DAC Tutorial](https://learn.adafruit.com/mcp4725-12-bit-dac-tutorial)), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).*

Cách lập trình giao tiếp trực tiếp với các IC I²C và SPI như MCP4725 mà không cần thư viện bên ngoài sẽ nằm ngay ở **Phần III (Chương 14 — I²C và Chương 15 — SPI)**.

---

## 09.7. Chuyện thật — Từ thang điện trở trên cổng máy in PC đến chip DAC trong đầu đĩa CD

Nếu bạn thấy con số `8 bit` (`256` bậc) của DAC trên ESP32 Classic có vẻ "khiêm tốn", hãy quay ngược thời gian về cuối thập niên 1980 — thời mà đa số máy tính IBM PC chỉ có duy nhất một chiếc loa bíp nhỏ xíu bên trong thùng máy để kêu *tít-tít* bằng sóng vuông `1 bit`, còn một chiếc card âm thanh chuyên dụng có giá ngang nửa tháng lương.

Năm 1986–1987, một hãng nhỏ ở bang Oregon tên là **Covox Inc.** tung ra một phụ kiện cực kỳ khéo léo mang tên **Covox Speech Thing** (bằng sáng chế Mỹ `4,812,847`). Thay vì cắm vào khe mở rộng ISA phức tạp bên trong máy tính, họ cắm thẳng nó vào **cổng máy in song song DB25 (LPT)** phía sau thùng máy!

Lý do thiên tài nằm ở chính bản chất của cổng máy in: cổng LPT có sẵn **8 chân dữ liệu song song (`D0..D7`)**, nghĩa là phần mềm có thể ghi một byte `0..255` ra 8 đường dây số cùng lúc chỉ bằng một lệnh `OUT`. Bên trong chiếc hộp nhỏ gắn vào cổng máy in chẳng có vi xử lý hay chip DSP nào cả — linh hồn của nó chỉ là một **mạng điện trở R-2R** (dạng thang điện trở chỉ cần hai giá trị điện trở $R$ và $2R$) nối 8 chân dữ liệu số lại thành **một ngõ ra điện áp analog 8-bit duy nhất**, lọc qua một tụ nhỏ rồi đưa ra giắc âm thanh.

![Mạch DAC 8-bit kiểu Covox tự hàn bằng mạng điện trở R-2R nối trực tiếp vào đầu cắm cổng máy in song song DB25](images/09-11-covox-lpt-r2r.jpg)

*Hình 09.11 — Một mạch DAC 8-bit kiểu Covox tự lắp trên bo đục lỗ: đầu nối cổng máy in song song **DB25** ở bên trái đưa 8 đường dữ liệu qua hai hàng điện trở chính xác tạo thành **thang R-2R**, gom thẳng thành tín hiệu âm thanh analog ra giắc 3,5 mm ở bên phải. Ảnh của Xkucf03, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:8bit_DAC_for_LPT_port_a.k.a._covox.JPG), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).*

![Thiết bị thương mại Covox Speech Thing bản gốc gắn cổng song song DB25 năm 1987](images/09-12-covox-speech-thing.jpg)

*Hình 09.12 — Chiếc **Covox Speech Thing** bản thương mại (U.S. Patent `4,812,847`) với vỏ nhựa xám đặc trưng cuối thập niên 1980, cắm thẳng vào cổng máy in DB25 để biến máy tính PC đời cũ thành nguồn phát giọng nói và nhạc số 8-bit. Ảnh của Clint Basinger, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Covox_Speech_Thing.jpg), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).*

Rất nhanh sau đó, giới đam mê máy tính và *demoscene* ở châu Âu phát hiện ra họ có thể tự mua hai chục con điện trở `1%` giá vài xu, hàn thẳng vào một đầu cắm DB25 ngay trên bàn gỗ như Hình 09.11 để làm "card âm thanh" chơi nhạc *tracker* (`.MOD`) và game DOS! Tất nhiên, vì mạch R-2R đó lấy luôn mức điện áp `5 V` chập chờn từ các chân logic cổng máy in làm `Vref`, độ chính xác điện trở có sai số và chỉ có `256` mức lượng tử hóa, âm thanh Covox luôn lẫn tiếng xì nền đặc trưng — y hệt bài học về `Vref` và `8 bit` ta vừa thấy trên ESP32 Classic.

Cùng thời điểm năm 1987 ấy, ở thái cực đối lập bên trong những chiếc đầu đĩa CD của Philips và Marantz, các kỹ sư âm thanh đang giải quyết cùng một bài toán — biến các con số nhị phân thành điện áp analog — nhưng ở một đẳng cấp hoàn toàn khác: **`16 bit`** (`65 536` bậc điện áp, mịn gấp **256 lần** thang 8-bit!).

![Cận cảnh chip DAC 16-bit Philips TDA1541 sản xuất năm 1987 trên bo mạch chính đầu đĩa CD Philips CD472](images/09-13-philips-tda1541-pcb.jpg)

*Hình 09.13 — Chip DAC đôi 16-bit **Philips TDA1541** (mã tuần sản xuất `8727` — giữa năm 1987) trên bo mạch phenolic của đầu đĩa CD Philips CD472. Cùng mục đích biến con số thành điện áp liên tục như Covox hay DAC trên ESP32, nhưng TDA1541 dùng các nguồn dòng chính xác nội bộ và nguồn cấp riêng biệt để đạt 65 536 bậc điện áp sạch nhiễu cho chuẩn âm thanh CD. Ảnh của Raimond Spekking, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Philips_CD472_-_main_board_-_Philips_TDA1541-9737.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Ở mức `16 bit`, chỉ riêng sai số `0,1%` của điện trở rời trên bàn hàn đã lớn hơn hàng chục bậc lượng tử hóa, và một chút gợn nguồn từ CPU số cũng đủ phá hỏng dải động của bản nhạc. Bởi vậy, con chip **Philips TDA1541** trên Hình 09.13 phải tách riêng hoàn toàn khỏi mạch số, dùng các nguồn dòng ghép cặp cực chuẩn bên trong silicon và hàng loạt tụ lọc nguồn đặt sát chân chip.

Từ chiếc thang điện trở hàn tay cắm vào cổng máy in năm 1986, đến con chip TDA1541 trong đầu đĩa CD năm 1987, cho tới hai kênh DAC 8-bit tích hợp trên ESP32 Classic ngày nay, nguyên lý cốt lõi chưa bao giờ thay đổi: **độ phân giải quyết định độ mịn của bậc thang, `Vref` quyết định độ chuẩn của cả thước đo, và tầng đệm quyết định tín hiệu có sống sót khi chạm vào thế giới tải thực hay không.**

---

## 09.8. Tổng kết và tra cứu nhanh

Phần này cô đọng kiến thức cốt lõi, quy tắc chọn phương án trên bốn board, bảng tra cứu API và danh mục đoạn mã của Chương 09 để bạn tra cứu trực tiếp mà không cần đọc lại cả chương.

### 1. Kiến thức cốt lõi và quy tắc chọn phương án trên 4 board

- **Bản chất DAC:** xuất thẳng một mức điện áp analog liên tục, không đóng cắt `0 V ↔ 3,3 V` như PWM, không có ripple chuyển mạch và đổi mức gần tức thì.
- **Khái niệm `Vref`:** điện áp tham chiếu xác định chiều cao toàn dải của DAC: $V_{\text{out}} = V_{\text{ref}} \times (\text{code}/255)$, mỗi bậc $\Delta V = V_{\text{ref}} / 255 \approx 12,94\text{ mV}$ ở `3,30 V`. Trên ESP32 Classic, `Vref` nối thẳng vào nguồn `VDD3P3_RTC`, nên vừa dễ trôi/nhiễu theo nguồn `3,3 V` (USB, Wi-Fi), vừa **không tùy chọn `Vref` tự do được** (muốn hạ dải phải thêm cầu chia áp, muốn nâng áp trên `3,3 V` phải thêm op-amp khuếch đại cùng mạng điện trở ngoài).
- **Khái niệm `rail-to-rail`:** ngõ ra lý tưởng chạm sát cả hai đường nguồn (`0 V` và `Vref`). DAC tích hợp trên ESP32 Classic **không rail-to-rail**: thực tế thường lệch đáy quanh `~0,05–0,08 V` và hụt trần quanh `~3,10–3,20 V`; vùng giữa (`~0,2–3,0 V`, tức khoảng `code 28..228`) tuyến tính tốt hơn và ít méo sóng.
- **Hỗ trợ phần cứng trên 4 board:**
  - **ESP32 Classic:** có **2 kênh 8-bit cố định** tại **`GPIO25` (`DAC1`)** và **`GPIO26` (`DAC2`)** (không đổi chân qua GPIO Matrix; trùng `ADC2`). **`Serial` (không kèm số) in debug qua USB dùng `UART0` (`GPIO1`/`GPIO3`) nên hoàn toàn không đụng DAC** và không cần sửa `[env:esp32_classic]` ở Chương 02; chỉ hai cổng phụ `Serial2` (`UART2 TX = 25`) và `Serial1` (`UART1 RX = 26`) mới trùng chân mặc định trong `3.3.12` (sẽ học kỹ ở Chương 13).
  - **ESP32-S3 DevKit, ESP32-S3 SuperMini, ESP32-C3 SuperMini:** **không có DAC tích hợp** (`SOC_DAC_SUPPORTED` không được định nghĩa → gọi `dacWrite()` sẽ lỗi biên dịch nếu không bọc `#if SOC_DAC_SUPPORTED`).
- **Quy tắc chọn giải pháp tạo điện áp analog:**
  - Cần đổi mức nhanh / phát sóng đơn giản 8-bit trên **ESP32 Classic** → dùng **DAC tích hợp** (`dacWrite()`).
  - Cần điện áp DC đổi chậm (chấp nhận trễ ~`5 ms` và ít ripple) trên **ESP32-S3 / ESP32-C3** → dùng **PWM `25 kHz` (`10 bit`) + mạch lọc RC (`10 kΩ`, `100 nF`)** ở **Chương 08, mục `08.7`**.
  - Cần `12–16 bit`, rail-to-rail hoặc độ chính xác cao trên **cả 4 board** → dùng **DAC ngoài qua I²C/SPI** (ví dụ MCP4725, xem Chương 14–15).
- **An toàn điện cứng:** chân DAC là ngõ ra tín hiệu, **không nối trực tiếp loa, động cơ, LED không trở hay tải trở kháng thấp**, không nối tắt xuống `GND`/`3,3 V`. Đo bằng đồng hồ/dao động ký ($\ge 1\text{ M}\Omega$), ngõ vào $\ge 10\text{ k}\Omega$ hoặc chân ADC của board khác (ESP32, Arduino Uno R3/Nano, STM32, nối chung `GND`); với tải nặng, bắt buộc đặt tầng đệm **op-amp *voltage follower*** ở giữa.

### 2. Bảng tra cứu API (Arduino-ESP32 `3.3.12`, `#include <Arduino.h>`, chỉ khi `SOC_DAC_SUPPORTED`)

Cả hai hàm đều **non-blocking** và trả về ngay lập tức.

| API / Macro | Công dụng & giá trị trả về | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `#if SOC_DAC_SUPPORTED` | Macro kiểm tra lúc biên dịch xem SoC có DAC tích hợp hay không (`1` trên Classic; không định nghĩa trên S3/C3). | **Bắt buộc bọc code DAC nếu project biên dịch cho nhiều board:** trên S3/C3, `dacWrite()` và `dacDisable()` không hề được khai báo trong header → gây lỗi biên dịch ngay. |
| `bool dacWrite(uint8_t pin, uint8_t value)` | Xuất mức điện áp ứng với `value` (`0..255`) lên chân DAC. Trả `true` nếu thành công, `false` nếu sai chân hoặc lỗi khởi tạo. | Chỉ nhận `GPIO25` (`DAC1`) hoặc `GPIO26` (`DAC2`) trên Classic. Lần gọi đầu tự gỡ ngoại vi cũ qua `periman`, tắt pull-up/pull-down và bật kênh DAC; sau đó phần cứng **tự giữ mức phẳng** mà không cần gọi lặp lại. **Cẩn thận tràn `uint8_t`:** truyền số `> 255` không kẹp biên sẽ vòng về số nhỏ sai hẳn điện áp! |
| `bool dacDisable(uint8_t pin)` | Tắt nguồn kênh DAC và tháo đăng ký `periman`. Trả `true` nếu đã tắt thành công, `false` nếu lỗi. | **Bẫy âm thầm:** trả `false` nếu `pin` hiện **chưa gắn DAC** (chưa gọi `dacWrite()` hoặc đã tắt trước đó). Sau khi tắt, chân chuyển về trạng thái **thả nổi (Hi-Z)** chứ không tự kéo xuống `0 V` — gọi `pinMode()` nếu muốn đưa chân về GPIO số. |

### 3. Bảng tra cứu snippet theo nhu cầu

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Bảo vệ code khỏi lỗi biên dịch nhầm sang S3/C3 | `#if SOC_DAC_SUPPORTED ... #error` | Chặn ngay lúc build nếu chọn sai board không có DAC nội. | 09.2 · API snippet `#if SOC_DAC_SUPPORTED` |
| Đổi điện áp mục tiêu (`mV`) sang mã DAC `0..255` an toàn (không tràn `uint8_t`) | `millivoltsToDacCode()` & `dacCodeToMillivolts()` | Truyền được `vrefMv` đo thực tế trên board (mặc định `3300 mV`). Làm tròn nửa bậc và kẹp biên `0..255`. | 09.4 · Reusable snippet `millivoltsToDacCode()` |
| Tạo nguồn áp DC chỉnh được qua Serial (`v <mV>`, `c <code>`, `off`) | `dacWrite()` + `dacDisable()` + cờ `dacActive` | Chạy hoàn chỉnh trên ESP32 Classic (`GPIO25`). Xử lý an toàn lệnh `off` lặp lại. | 09.4 · Ví dụ 1 (Complete example) |
| Phát sóng sin 8-bit sạch méo đỉnh mà không gọi `sin()` lúc chạy | `SINE_LUT[32]` (`28..228`) | 32 mẫu/chu kỳ, tránh vùng phi tuyến hai đầu dải. Cập nhật bằng `micros()`. | 09.5 · Ví dụ 2 · `SINE_LUT[32]` |
| Sinh sóng sin / tam giác / răng cưa bằng **state machine** không chặn `loop()` | `WaveMode` + `sampleWaveCode()` + vòng `micros()` | Chạy hoàn chỉnh trên ESP32 Classic (`GPIO25`), đổi trạng thái sóng bằng `'1'/'2'/'3'` qua Serial. Phù hợp tần số thấp/trung bình. | 09.5 · Ví dụ 2 (Complete example) |
| Tạo điện áp DC gần phẳng trên **ESP32-S3 / ESP32-C3** (hoặc cả 4 board) | `initPwmRcDac()` + `pwmRcWriteMillivolts()` | LEDC `25 kHz`, `10 bit` + mạch lọc RC (`10 kΩ`, `100 nF`, Hình 08.13). Đợi ~`5 ms` sau mỗi lần đổi mức. | **Chương 08** · `08.7` · Reusable snippet `pwmRcWriteMillivolts()` |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Lỗi biên dịch `'dacWrite' was not declared in this scope` | Đang build cho ESP32-S3 hoặc ESP32-C3 (không có DAC nội). | Bọc code trong `#if SOC_DAC_SUPPORTED` và dùng nhánh PWM + lọc RC (`09.6`) hoặc DAC ngoài cho S3/C3. |
| `dacWrite()` trả `false` trên ESP32 Classic | Truyền sai số chân (nhầm chân thường có thể gắn DAC qua GPIO Matrix). | Chỉ dùng `DAC1` (`GPIO25`) hoặc `DAC2` (`GPIO26`). |
| `dacDisable()` trả `false` dù truyền đúng `GPIO25`/`GPIO26` | Chân chưa từng gọi `dacWrite()`, đã tắt trước đó hoặc đã bị ngoại vi khác (`pinMode`, UART) chiếm lại. | Chỉ gọi `dacDisable()` khi kênh đang bật (quản lý bằng biến cờ như Ví dụ 1). |
| Ghi `code = 0` vẫn đo thấy `~0,07 V`; ghi `255` chỉ lên `~3,15 V` | Đặc tính không rail-to-rail của tầng đệm nội DAC ESP32 Classic (và/hoặc `VDD3P3_RTC < 3,30 V`). | Đây là hành vi phần cứng bình thường: đo `3V3` thật để cập nhật `VREF_MV`, giữ sóng trong vùng `28..228`, hoặc dùng DAC ngoài rail-to-rail nếu cần chạm sát biên. |
| Điện áp DAC tụt mạnh khi nối tải hoặc loa vào `GPIO25` | Tải trở kháng thấp kéo quá dòng tầng đệm nội. | Ngắt tải ngay; chèn tầng đệm op-amp *voltage follower* (Hình 09.6) hoặc module khuếch đại trung gian. |
| Sóng sin phát bằng `micros()` bị rung tần số khi bật Serial/Wi-Fi | `loop()` bị trễ nhịp giữa các lần gọi `dacWrite()` (*jitter*). | Giảm công việc chặn trong `loop()`; với yêu cầu nhịp đều chính xác cao, chuyển sang hardware timer (Chương 10) hoặc I²S/DMA (Chương 16). |
| Bật cổng phụ `Serial1` hoặc `Serial2` làm hỏng tín hiệu DAC trên Classic | Trong `3.3.12`, mặc định `UART2 TX = GPIO25` (`DAC1`) và `UART1 RX = GPIO26` (`DAC2`). *(Lưu ý: `Serial` in debug qua USB dùng `UART0` ở `GPIO1`/`GPIO3`, không hề đụng DAC.)* | Chỉ định chân riêng khi gọi `Serial2.begin(baud, SERIAL_8N1, rxPin, txPin)` để né `25` và `26` (chi tiết ở Chương 13). |

---

Ở Ví dụ 2, bạn vừa chạm mặt một giới hạn rất thật của việc lập lịch bằng vòng lặp `loop()`: khi chỉ cần một nhịp chậm vài chục hertz lúc CPU rảnh, kiểm tra `micros()` trong `loop()` tỏ ra gọn nhẹ; nhưng ngay khi chương trình phải làm thêm nhiều việc hoặc cần những khoảng thời gian chính xác đến từng microgiây không phụ thuộc vào độ bận của `loop()`, đồng hồ phần mềm bắt đầu lộ rõ độ trễ và rung nhịp (*jitter*).

Đã đến lúc mở hộp thời gian bên trong ESP32 — từ `delay()`, `millis()`, `micros()` và bẫy tràn bộ đếm cho tới những bộ **hardware timer** chạy độc lập hoàn toàn với vòng lặp chính.

**Chương 10 — Đồng hồ và thời gian: từ `delay()` đến hardware timer.**
