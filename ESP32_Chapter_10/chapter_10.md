# CHƯƠNG 10
# Đồng hồ và thời gian — Từ `delay()` đến hardware timer

*Cách ESP32 đếm từng mili-giây, sống sót qua mốc tràn 32-bit và bấm giờ chính xác tới phần mười microgiây*

---

Ở cuối Chương 09, khi dùng `micros()` trong `loop()` để đẩy từng mẫu sóng sin ra chân DAC, bạn đã chạm mặt một giới hạn rất thực tế của lập lịch phần mềm: chỉ cần chương trình bận gửi vài dòng `Serial.println()` hoặc chờ một thao tác chậm, nhịp thời gian lập tức bị kéo dãn và rung nhịp (*jitter*). Xa hơn nữa, từ Chương 05, bạn cũng biết `delay()` có thể làm cả vòng lặp `loop()` đứng yên tại chỗ, khiến nút nhấn mất phản hồi ngay trước mắt người dùng.

Trong lập trình máy tính thông thường, thời gian thường đồng nghĩa với giờ trên đồng hồ treo tường. Nhưng trong một vi điều khiển không có bàn phím hay màn hình như ESP32, **thời gian là xương sống điều phối mọi thứ**: nháy đèn đúng nhịp, lọc dội nút nhấn sau vài chục mili-giây, tự ngắt máy bơm nếu cảm biến không phản hồi quá 3 giây, hay đo xem một đoạn code đang ngốn bao nhiêu microgiây của CPU.

![Một chiếc đồng hồ bấm giờ cơ học cổ điển với mặt chia vạch giây và phút sắc nét](images/10-01-stopwatch.jpg)

*Hình 10.1 — Một chiếc đồng hồ bấm giờ cơ học cổ điển. Khác với đồng hồ treo tường chỉ chạy một chiều để xem giờ, đồng hồ bấm giờ cho phép bấm chạy, tạm dừng và đặt lại về 0 bất kỳ lúc nào. Bên trong ESP32 cũng tồn tại đúng hai loại "đồng hồ" như vậy: đồng hồ hệ thống chạy liên tục (`millis()`, `micros()`) và các bộ **hardware timer** có thể điều khiển độc lập. Ảnh của Ansgar Koreng, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Stopwatch,_1810201155,_ako.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Chương này đi trọn vẹn từ các hàm thời gian quen thuộc trong `Arduino.h` (`delay()`, `delayMicroseconds()`, `millis()`, `micros()`) — bóc tách cơ chế thật phía sau từng hàm trên ESP32 — sang kỹ thuật lập lịch không chặn an toàn qua mốc tràn 32-bit, rồi mở rộng tới bộ **Hardware Timer** thuần Arduino-ESP32 `3.3.12` chạy đồng nhất trên cả bốn board mục tiêu. Phần dùng hardware timer để tự gọi ngắt CPU sẽ được tách sạch sang **Chương 11**, nơi bạn học trọn vẹn các quy tắc an toàn cho ngắt và ISR.

---

## 10.1. Bốn bài toán thời gian trong firmware

Trước khi viết một dòng code nào về thời gian, hãy dừng lại phân biệt bốn bài toán khác nhau. Phần lớn lỗi timing ở người mới đến từ việc cầm một công cụ duy nhất — thường là `delay()` — để giải cả bốn bài toán.

1. **Tạm dừng ngắn (*blocking delay*):** Cố ý dừng hẳn luồng `loop()` tại chỗ một khoảng thời gian rồi mới chạy dòng tiếp theo — ví dụ chờ một IC ngoài ổn định nguồn `10 ms` lúc khởi động trong `setup()`, hoặc giữ một xung tín hiệu rất ngắn cỡ vài chục microgiây.
2. **Lập lịch định kì (*periodic scheduling*):** Lặp lại một công việc đều đặn sau mỗi chu kỳ $T$ (như nháy LED mỗi `500 ms`, in trạng thái mỗi `2 000 ms`, lấy mẫu cảm biến mỗi `20 ms`) trong khi các công việc khác trong `loop()` vẫn chạy bình thường.
3. **Hẹn giờ một lần và giới hạn chờ (*one-shot* và *timeout*):** Bắt đầu đếm khi có một sự kiện xảy ra, rồi thực hiện đúng một hành động khi đủ hạn — chẳng hạn tự tắt đèn hành lang sau `3 000 ms` kể từ lần nhấn nút cuối, hoặc báo lỗi nếu thiết bị đối diện không trả lời trong `600 ms` (như bài toán bắt tay `REQ`/`ACK` ở Chương 06).
4. **Đồng hồ bấm giờ và đo chính xác (*stopwatch* và *profiling*):** Đo thời gian thực thi của một đoạn code, đo khoảng cách giữa hai sự kiện với độ phân giải mịn hơn `1 µs`, hoặc cần một đồng hồ có thể bấm dừng, tiếp tục và đặt về `0` độc lập với đồng hồ hệ thống.

![Bản đồ bốn bài toán thời gian trong firmware và công cụ phù hợp trên ESP32](images/10-02-four-timing-tasks.svg)

*Hình 10.2 — Ánh xạ trực tiếp từ nhu cầu thực tế sang công cụ thời gian trên ESP32. Bốn bài toán trên đều giải quyết gọn gàng bằng API Arduino trong chương này; chỉ khi cần phần cứng tự cắt ngang CPU đúng hạn bất chấp `loop()` đang bận, ta mới chuyển sang ngắt Timer ở Chương 11.*

Giữ bản đồ ở Hình 10.2 trong đầu: mỗi mục tiếp theo sẽ lần lượt mổ xẻ từng công cụ, chỉ rõ cơ chế thực thi trên `arduino-esp32 3.3.12`, giới hạn kỹ thuật và cách chọn đúng cho bài toán của bạn.

---

## 10.2. Hai kiểu chờ hoàn toàn khác nhau: `delay()` và `delayMicroseconds()`

Nhìn bề ngoài, `delay(1)` và `delayMicroseconds(1000)` có vẻ giống hệt nhau — cả hai đều bảo chương trình chờ `1 ms` rồi mới chạy tiếp. Thực tế bên trong `arduino-esp32 3.3.12` (`esp32-hal-misc.c`), **hai hàm này vận hành theo hai cơ chế đối lập hoàn toàn**.

### `delay(ms)` — ngủ và nhường CPU cho FreeRTOS

Như bạn đã gặp sơ lược ở Chương 05, trên ESP32 lời gọi `delay(ms)` được chuyển thẳng xuống hàm lập lịch của FreeRTOS:

```cpp
// Thực thi bên trong esp32-hal-misc.c (arduino-esp32 3.3.12)
void delay(uint32_t ms) {
  vTaskDelay(ms / portTICK_PERIOD_MS);
}
```

Khi `loop()` gọi `delay(ms)`, luồng `loopTask` được đưa vào trạng thái **Blocked** (ngủ chờ). CPU **không ngồi quay vòng vô ích**; bộ lập lịch lập tức giao CPU cho các tác vụ nền khác như Wi-Fi, Bluetooth, ngăn xếp USB hoặc **Idle task** (tác vụ chịu trách nhiệm nuôi **Task Watchdog** để chip không tưởng chương trình bị treo).

Nhưng cơ chế dựa trên nhịp hệ điều hành (**FreeRTOS tick**, mặc định `1000 Hz` tức **`1 ms` mỗi tick** trên cấu hình chuẩn của sách) đi kèm hai hệ quả kỹ thuật quan trọng:

- **Độ chính xác bị lượng tử hóa theo ranh giới tick `1 ms`:** `vTaskDelay(n)` đánh thức tác vụ sau đúng $n$ nhịp tick hệ thống kể từ hiện tại, chứ không đếm đủ $n \times 1{,}000\text{ ms}$ từ khoảnh khắc bạn gọi hàm. Nếu bạn gọi `delay(3)` lúc đồng hồ đang ở `0,66 ms` (đã qua hai phần ba của tick đầu tiên), `loopTask` sẽ thức dậy ngay tại `tick 3` — thời gian ngủ thực tế chỉ khoảng **`2,34 ms`**! Tương tự, `delay(1)` thực tế có thể chỉ kéo dài từ vài chục microgiây đến gần `1 ms`.
- **Không thể ngủ ngắn hơn 1 tick:** Nếu truyền `delay(0)`, biểu thức `0 / portTICK_PERIOD_MS` bằng `0` — hàm trả về ngay (hoặc chỉ nhường nhẹ), không tạo ra khoảng trễ thực sự nào.

### `delayMicroseconds(us)` — quay vòng bận (busy-wait) đốt 100% CPU

Ngược hẳn với `delay()`, hàm `delayMicroseconds(us)` **không hề gọi FreeRTOS**. Nó đọc đồng hồ hệ thống 64-bit (`esp_timer_get_time()`), tính mốc kết thúc `e = now + us`, rồi giữ CPU đứng quay vòng tại chỗ thực thi lệnh rỗng `NOP()` cho tới khi đồng hồ vượt qua `e`:

- **Không nhường CPU:** Trong suốt thời gian chờ, `loopTask` chiếm trọn lõi CPU. Các tác vụ ngang hoặc thấp ưu tiên hơn (đặc biệt là **Idle task** nuôi Watchdog) hoàn toàn không được chạy. Trên **ESP32-C3 SuperMini** (chỉ có một lõi CPU), nếu bạn dùng `delayMicroseconds()` lặp liên tục kéo dài vài giây mà không có nhịp nhường CPU, **Task Watchdog** có thể kích hoạt và tự reset board.
- **Không tắt ngắt hệ thống:** Một ngắt phần cứng (ISR) hoặc một tác vụ ưu tiên cao hơn vẫn có thể chen ngang vào giữa vòng lặp bận. Nếu đoạn chen ngang đó vắt qua đúng mốc `e`, khi CPU quay lại vòng lặp thì hạn đã quá và hàm thoát ngay. Vì thế, `delayMicroseconds(us)` bảo đảm thời gian trễ thực tế **ít nhất bằng `us`** (luôn $\ge us$, có thể dài hơn nếu bị chen ngang, không bao giờ ngắn hơn).
- **Trường hợp `us = 0`:** Hàm bỏ qua vòng lặp và trả về ngay lập tức.

![So sánh hành vi thực thi của delay() và delayMicroseconds()](images/10-03-delay-vs-delayus.svg)

*Hình 10.3 — Đối chiếu diễn tiến thực thi trên trục thời gian. (A) `delay(3)` đưa `loopTask` về trạng thái Blocked và nhường CPU cho tác vụ hệ thống/Watchdog, nhưng thời gian ngủ thực tế bị làm tròn theo ranh giới tick `1 ms`. (B) `delayMicroseconds(300)` giữ CPU quay vòng bận `NOP`, chặn các task ngang/thấp ưu tiên và vẫn có thể kéo dài hơn `300 µs` nếu bị ngắt chen ngang qua hạn.*

### Quy tắc chọn nhanh giữa hai hàm chờ

| Đặc điểm | `delay(uint32_t ms)` | `delayMicroseconds(uint32_t us)` |
|---|---|---|
| Cơ chế thực thi | **Blocking + nhường CPU** (`vTaskDelay`) | **Blocking + quay vòng bận** (`while` + `NOP`) |
| Nuôi Task Watchdog / chạy nền | Có (Idle task và Wi-Fi vẫn chạy) | **Không** (chiếm trọn lõi CPU) |
| Độ phân giải và sai số | Bước `1 ms`; có thể **ngắn hơn** tới gần `1 ms` so với tham số | Bước `1 µs`; thời gian thực **$\ge$ `us`** (có thể dài hơn nếu bị ngắt chen) |
| Khi nào nên dùng | Chờ phần cứng ổn định trong `setup()`, tạo khoảng nghỉ `1–10 ms` nhường CPU, chương trình demo đơn giản | Tạo khoảng trễ rất ngắn (vài `µs` đến vài trăm `µs`) cho xung kích hoặc giao tiếp bit-banging |
| Khi nào cần tránh | Trong `loop()` đang cần phản hồi nút nhấn, Serial hoặc nhiều tác vụ song song | Dùng cho khoảng chờ dài (hàng chục mili-giây trở lên) — vừa lãng phí CPU vừa dễ gây reset Watchdog |

> [!IMPORTANT]
> **Không biến `delayMicroseconds()` thành `delay()` dài.** Muốn chờ `50 ms`, hãy dùng `delay(50)` (hoặc lập lịch không chặn bằng `millis()` ở mục 10.4), **đừng** gọi `delayMicroseconds(50000)`. Giữ CPU quay vòng bận hàng chục mili-giây không chỉ đóng băng mọi tác vụ ngang ưu tiên mà còn có thể làm gián đoạn kết nối USB/Wi-Fi hoặc kích hoạt Task Watchdog nếu lặp liên tục.

---

## 10.3. Đồng hồ hệ thống `millis()`, `micros()` và bẫy tràn bộ đếm

Để làm nhiều việc trong `loop()` mà không bao giờ dừng lại chờ, bạn cần một cách nhìn đồng hồ rồi đi tiếp: **hỏi xem từ lúc khởi động board tới nay đã trôi qua bao nhiêu thời gian**. Arduino cung cấp hai hàm non-blocking trả về ngay lập tức:

- `unsigned long millis()` — số **mili-giây** kể từ lúc ESP32 khởi động.
- `unsigned long micros()` — số **micro-giây** kể từ lúc ESP32 khởi động.

Trên `arduino-esp32 3.3.12`, cả hai hàm đều đọc từ cùng một bộ đếm phần cứng đơn điệu 64-bit bên dưới (`esp_timer_get_time()`), rồi **cắt về kiểu `unsigned long`** để giữ tương thích với hệ sinh thái Arduino. Trên kiến trúc 32-bit của cả ba dòng chip ESP32 Classic, ESP32-S3 và ESP32-C3, `unsigned long` chiếm đúng **32 bit** (tương đương `uint32_t`, biểu diễn từ `0` đến `4 294 967 295`, tức `0xFFFFFFFF`).

Chính độ rộng 32-bit này tạo ra hai cột mốc **tràn bộ đếm (*rollover* / *wrap-around*)** mà mọi lập trình viên nhúng phải nằm lòng:

- **`millis()` tràn sau:** $2^{32}\text{ ms} = 4\,294\,967\,296\text{ ms} \approx \mathbf{49{,}71\text{ ngày}}$.
- **`micros()` tràn sau:** $2^{32}\ \mu\text{s} = 4\,294\,967\,296\ \mu\text{s} \approx \mathbf{71{,}58\text{ phút}}$ (khoảng 1 giờ 11 phút 35 giây).

Con số `49,71 ngày` có thể khiến nhiều người chủ quan khi mới thử nghiệm trên bàn làm việc — cho tới khi một thiết bị IoT cắm điện chạy thông suốt hai tháng rồi bỗng nhiên đóng băng. Nhưng với `micros()`, bạn thậm chí không cần đợi tới tháng sau: **chỉ cần để board chạy qua bữa trưa (hơn 71 phút), `micros()` đã vòng từ `0xFFFFFFFF` về `0x00000000` ngay trước mắt bạn!**

### Counterexample — Cách viết lỗi dễ vỡ ngay trước mốc tràn

> **Cảnh báo mục đích đoạn code:** Đây là **cách viết có lỗi (*counterexample*)** thường thấy trong các hướng dẫn cũ. Không dùng mẫu so sánh mốc tương lai này trong firmware chạy lâu dài.

```cpp
// COUNTEREXAMPLE — KHÔNG DÙNG TRONG SẢN PHẨM THẬT!
uint32_t nextTime = 0;

void setup() {
  Serial.begin(115200);
  nextTime = micros() + 1000000UL;  // Hẹn 1 giây sau
}

void loop() {
  // LỖI KHI SẮP TRÀN: nếu nextTime đã vòng qua 0 về số nhỏ,
  // còn micros() vẫn đang ở gần 0xFFFFFFFF thì điều kiện đúng liên tục!
  if (micros() >= nextTime) {
    nextTime = micros() + 1000000UL;
    Serial.println("1 giay da troi qua");
  }
}
```

Tại sao đoạn code trông rất tự nhiên này lại hỏng?

Hãy tưởng tượng bộ đếm 32-bit là một chiếc đồng hồ vòng tròn. Giả sử hiện tại `start = 0xFFFFFFF0` (chỉ còn `16` bước nữa là chạm mốc tràn `0xFFFFFFFF → 0x00000000`), và bạn muốn hẹn thêm `32` bước (`0x20`).

Khi tính mốc tương lai `nextTime = start + 0x20`, phép cộng số nguyên không dấu 32-bit vòng qua `0` và ra **`0x00000010`**. Chỉ `5` bước sau (`now = 0xFFFFFFF5`), mới đi được `5/32` chặng đường, chương trình đem so sánh `0xFFFFFFF5 >= 0x00000010` — kết quả lập tức là **`true`**! Hàm chạy sớm hàng loạt lần liên tiếp cho tới khi đồng hồ vượt hẳn qua mốc `0`, rồi sau đó có thể còn gây kẹt ngược nếu `now` vừa vòng về `0` trong khi `nextTime` vẫn đang nằm sát đỉnh `0xFFFFFFFF`.

![Vòng tròn bộ đếm 32-bit minh họa bẫy so sánh mốc tương lai và cách phép trừ không dấu giải quyết](images/10-04-rollover-unsigned-clock.svg)

*Hình 10.4 — Biểu diễn bộ đếm 32-bit như một mặt đồng hồ vòng tròn. So sánh mốc tương lai (`now >= nextTime`) gãy ngay khi phép cộng làm `nextTime` vòng sớm qua mốc `0`. Ngược lại, phép trừ không dấu `(uint32_t)(now - start)` luôn đo đúng độ dài cung đã đi qua theo chiều kim đồng hồ.*

### Cách viết đúng — Toán học trừ không dấu (*unsigned subtraction*)

Thay vì tính mốc tương lai `start + interval`, hãy luôn lưu **mốc bắt đầu `start`** và hỏi **"từ `start` đến `now` đã trôi qua bao nhiêu?"** bằng phép trừ giữa hai biến **`uint32_t` (không dấu)**:

```cpp
// API snippet — Kiểm tra hết khoảng thời gian an toàn qua mốc tràn 32-bit
uint32_t now = micros();  // hoặc millis()
if (static_cast<uint32_t>(now - lastTime) >= INTERVAL) {
  lastTime = now;
  // Thực hiện công việc định kì
}
```

Hãy kiểm chứng bằng đúng con số ở Hình 10.4 (`start = 0xFFFFFFF0`, `INTERVAL = 32`):
- Lúc `now = 0xFFFFFFF5` (trước mốc tràn, mới đi `5` bước): `0xFFFFFFF5 - 0xFFFFFFF0 = 5` (`< 32` → chưa đến hạn).
- Lúc `now = 0x0000000A` (vừa băng qua mốc tràn `0xFFFFFFFF → 0x00000000`, đã đi tổng cộng `16 + 10 = 26` bước): theo số học modulo $2^{32}$ của số nguyên không dấu trong C++, `(uint32_t)(0x0000000A - 0xFFFFFFF0)` bằng:
  $$10 - (2^{32} - 16) \equiv 10 + 16 = \mathbf{26} \pmod{2^{32}}$$
  Kết quả vẫn là **`26`** (`< 32` → vẫn chưa đến hạn!).
- Đúng lúc `now = 0x00000010`: hiệu bằng đúng **`32`** → kích hoạt chuẩn xác từng nhịp, không một dấu vết gián đoạn nào tại thời điểm tràn!

### Hai điều kiện để phép trừ không dấu luôn đúng

Phép trừ không dấu không phải phép màu vô hạn; nó chỉ giữ nguyên tính đúng khi thỏa hai điều kiện:

1. **Cả hai vế `now` và `lastTime` đều phải là kiểu nguyên không dấu 32-bit (`uint32_t` hoặc `unsigned long`)** — tuyệt đối không lưu `millis()`/`micros()` vào `int` hay `int32_t` có dấu, vì tràn số có dấu trong C++ là hành vi không xác định (*undefined behavior*) và sai dấu ngay khi vượt quá nửa chu kỳ (`~24,85 ngày` với `millis()` hoặc `~35,79 phút` với `micros()`).
2. **Khoảng đo thực tế không được vượt quá một chu kỳ đầy (và trong thực hành an toàn, chọn `INTERVAL` nhỏ hơn nửa chu kỳ: `< 24,85 ngày` với `millis()`, `< 35,79 phút` với `micros()`).** Nếu chương trình không kiểm tra trong suốt hơn một vòng đầy (`> 71,58 phút` với `micros()`, hoặc `> 49,71 ngày` với `millis()`), bộ đếm 32-bit quay vòng trở lại vùng số cũ khiến phép trừ không dấu **mất dấu chu kỳ một cách âm thầm** — trả ra một con số nhỏ có vẻ hoàn toàn hợp lý nhưng thiếu trắng một vòng `2³²`.

![Minh họa giới hạn mất dấu chu kỳ của phép trừ không dấu khi vượt quá một vòng đầy 32-bit](images/10-05-rollover-missed-cycle.svg)

*Hình 10.5 — Hai trường hợp cho cùng cặp giá trị đọc `start = 0x10` và `now = 0x30`: (A) kim chưa quay hết một vòng, hiệu `32` phản ánh đúng thực tế; (B) kim đã quay trọn một vòng đầy (`+2³²` bước, tức `71,58 phút` với `micros()`) rồi đi thêm `32` bước, phép trừ không dấu vẫn trả về `32` mà không hề báo lỗi. Khi cần đo kéo dài trên `71,58 phút` ở bước microgiây, hãy chuyển sang `hw_timer_t` 54/64-bit ở mục 10.5.*

---

## 10.4. Lập lịch không chặn vòng lặp: nhịp trôi, nhịp cố định và timeout

Biết phép trừ không dấu mới là nửa đầu câu chuyện. Nửa sau — nơi ngay cả người lập trình lâu năm cũng hay nhầm — nằm ở đúng **một dòng cập nhật `lastTime`** sau khi điều kiện đến hạn trở thành `true`.

### Phân biệt nhịp trôi (`last = now`) và nhịp cố định (`last += interval`)

Giả sử bạn muốn một tác vụ chạy mỗi `100 ms`. Hai lần đầu ở `0 ms` và `100 ms` diễn ra suôn sẻ. Nhưng gần mốc `200 ms`, một tác vụ khác làm `loop()` bận mất một lúc, nên tới tận **`235 ms`** chương trình mới quay lại kiểm tra điều kiện thời gian (`trễ 35 ms`). Lúc này, hai cách cập nhật cho ra hai hành vi hoàn toàn khác nhau:

1. **Nhịp trôi (`last = now`):** Đặt mốc mới bằng đúng thời điểm hiện tại (`235 ms`). Lần chạy tiếp theo sẽ rơi vào `335 ms`, rồi `435 ms`.
   - *Ưu điểm:* Khoảng nghỉ giữa hai lần chạy luôn **tối thiểu `100 ms`**; dù `loop()` có từng bị kẹt `5 giây`, khi tỉnh dậy tác vụ cũng chỉ chạy đúng 1 lần chứ không bị "bắn bù dồn".
   - *Nhược điểm:* Mỗi lần trễ sẽ cộng dồn làm pha bị trôi dần (*cumulative drift*).
   - *Phù hợp:* Nháy LED báo trạng thái, gửi log định kì, thăm dò cảm biến chậm, kiểm tra nút nhấn.
2. **Nhịp cố định (`last += interval`):** Cộng cứng `100 ms` vào mốc cũ (`100 + 100 = 200 ms`). Vì hiện tại đã là `235 ms`, lần chạy kế tiếp chỉ cần chờ thêm **`65 ms`** là khớp lại đúng vạch lưới **`300 ms`**, rồi `400 ms`, `500 ms`.
   - *Ưu điểm:* Giữ **tần số trung bình dài hạn cực chuẩn**, không bị trôi pha tích lũy.
   - *Bẫy cần đề phòng:* Nếu `loop()` bị kẹt lâu (chẳng hạn `600 ms`, quá nhiều chu kỳ `100 ms`), `last` bị tụt lại tận 6 nhịp phía sau — vừa thoát kẹt, điều kiện `now - last >= 100` sẽ đúng liên tiếp 6 vòng `loop()` gây ra **bắn bù dồn (*catch-up burst*)**. Cách xử lý chuẩn: nếu `elapsed >= 2 * interval` (trễ nặng hơn hai chu kỳ), kẹp lại `last = now` để bỏ qua các nhịp đã lỡ thay vì bắn dồn.

![So sánh nhịp trôi (last = now) và nhịp cố định (last += 100) khi loop() bị trễ 35 ms](images/10-06-drift-vs-fixed-rate.svg)

*Hình 10.6 — Cùng một cú trễ `35 ms` của `loop()` quanh mốc `200 ms`: cập nhật `last = now` đẩy toàn bộ các mốc sau trôi lệch `+35 ms` (`335`, `435 ms`), trong khi `last += 100` rút ngắn nhịp kế tiếp còn `65 ms` để kéo hệ thống quay lại đúng lưới `300`, `400`, `500 ms`.*

### Hai bộ hẹn giờ phần mềm dùng lại được (`PeriodicTimer` và `OneShotTimer`)

Thay vì lặp đi lặp lại hàng chục biến `lastLedMs`, `lastPrintMs`, `lampStartMs`, `lampRunning` dễ lẫn lộn trong chương trình lớn, bạn có thể đóng gói trọn vẹn quy tắc chống tràn 32-bit vào hai `struct` rất nhỏ gọn dưới đây. Cả hai đều nhận tham số `now` từ bên ngoài nên **dùng chung được cho cả `millis()` lẫn `micros()`** — chỉ cần giữ nhất quán đơn vị giữa `period`/`duration` và `now`.

![Cơ chế hoạt động của PeriodicTimer và máy trạng thái hai trạng thái của OneShotTimer](images/10-07-periodic-and-oneshot-structs.svg)

*Hình 10.7 — Mô hình vận hành hai `struct` dùng lại trước khi đọc code. (A) `PeriodicTimer` chạy lặp vô hạn mỗi chu kỳ `T` và tự dời mốc `lastTick`. (B) `OneShotTimer` là một máy trạng thái hai trạng thái (`IDLE` ↔ `ACTIVE`): gọi lại `start()` lúc đang đếm sẽ tự gia hạn từ `now`, `cancel()` hủy sạch không kích hoạt, còn `expired(now)` trả `true` đúng một lần khi đủ hạn rồi tự tắt về `IDLE`.*

**Reusable snippet — `PeriodicTimer` và `OneShotTimer` (chép đặt phía trên `setup()`, chỉ cần `#include <Arduino.h>`):**

```cpp
// Reusable snippet — Bộ hẹn giờ định kì không chặn (dùng được với millis() hoặc micros())
struct PeriodicTimer {
  uint32_t interval = 0;
  uint32_t lastTick = 0;

  void begin(uint32_t period, uint32_t now) {
    interval = period;
    lastTick = now;
  }

  // Nhịp trôi (last = now): bảo đảm khoảng nghỉ tối thiểu = interval, không bắn bù dồn
  bool readyDrift(uint32_t now) {
    if (interval == 0) {
      return false;
    }
    if (static_cast<uint32_t>(now - lastTick) >= interval) {
      lastTick = now;
      return true;
    }
    return false;
  }

  // Nhịp cố định (last += interval): bù pha giữ tần số trung bình, có chặn bắn bù dồn
  bool readyFixed(uint32_t now) {
    if (interval == 0) {
      return false;
    }
    uint32_t elapsed = static_cast<uint32_t>(now - lastTick);
    if (elapsed < interval) {
      return false;
    }
    if (elapsed >= interval * 2U) {
      lastTick = now;  // Trễ quá 2 chu kỳ: đồng bộ lại mốc mới, tránh bắn bù liên tiếp
    } else {
      lastTick += interval;
    }
    return true;
  }
};

// Reusable snippet — Hẹn giờ một lần & timeout không chặn (dùng với millis() hoặc micros())
struct OneShotTimer {
  bool active = false;
  uint32_t startedAt = 0;
  uint32_t duration = 0;

  // Gọi start() khi đang chạy sẽ tự động gia hạn lại từ thời điểm now
  void start(uint32_t waitDuration, uint32_t now) {
    duration = waitDuration;
    startedAt = now;
    active = true;
  }

  void cancel() {
    active = false;
  }

  bool isRunning() const {
    return active;
  }

  // Trả về true ĐÚNG MỘT LẦN khi hết hạn, sau đó tự tắt
  bool expired(uint32_t now) {
    if (!active) {
      return false;
    }
    if (static_cast<uint32_t>(now - startedAt) >= duration) {
      active = false;
      return true;
    }
    return false;
  }
};
```

Để ý giao diện của hai `struct` trên:
- Gọi `lampTimer.start(3000, now)` khi đèn đang bật sẽ tự động **gia hạn thêm 3 giây** kể từ cú nhấn mới nhất — cực kỳ tiện cho đèn hành lang, màn hình tự tắt hoặc timeout nhận gói tin.
- `lampTimer.expired(now)` tự hạ cờ `active = false` ngay lúc trả về `true`, nên hành động kết thúc chỉ xảy ra đúng một lần.

### Ví dụ 1 — Trạm điều phối đa tác vụ không chặn và đo độ trễ vòng lặp (Complete example)

Ví dụ này chạy đồng nhất trên **cả bốn board mục tiêu**, dùng lại cấu hình `platformio.ini` tương ứng ở **Chương 02** (`[env:esp32_classic]`, `[env:esp32s3_devkit]`, `[env:esp32s3_supermini]`, `[env:esp32c3_supermini]`) và đúng mạch **1 LED + 1 nút nhấn** quen thuộc của **Chương 06** (ngắt nguồn trước khi cắm dây):
- **LED:** nối anode qua điện trở `330 Ω` vào `LED_PIN`, cathode về `GND` (active HIGH).
- **Nút nhấn:** nối một chân vào `BUTTON_PIN`, chân còn lại về `GND` (dùng `INPUT_PULLUP` nội bộ, nhấn xuống = `LOW`).

Chọn đúng cặp chân theo board của bạn (trùng cụm chân an toàn từ Chương 02 và Chương 06):

| Board mục tiêu | `LED_PIN` | `BUTTON_PIN` |
|---|---|---|
| ESP32 Classic 30P | `23` | `18` |
| ESP32-S3 DevKit N16R8 | `4` | `5` |
| ESP32-S3 SuperMini N4R2 | `4` | `5` |
| ESP32-C3 SuperMini | `3` | `10` |

**Mục tiêu chương trình:**
1. Bình thường LED nháy nhịp tim mỗi `500 ms` (`readyDrift`).
2. Nhấn nút sẽ bật LED sáng liên tục trong `3 000 ms` (`OneShotTimer`); nhấn thêm lần nữa trước khi tắt sẽ gia hạn thêm `3 000 ms`.
3. Mỗi `2 000 ms` (`readyFixed`), board in thống kê qua Serial kèm **`maxLoopUs`** — thời gian thực thi lớn nhất của một lượt `loop()` đo bằng `micros()`.
4. Gửi ký tự `'b'` qua Serial Monitor sẽ cố tình chèn một cú `delay(150)` để bạn tận mắt chứng kiến `maxLoopUs` nhảy vọt từ vài chục microgiây lên `~150 000 µs` và nút nhấn bị trễ phản hồi ra sao; gửi `'r'` để đặt lại số đếm.

```cpp
// Complete example — Chương 10, Ví dụ 1: Lập lịch không chặn đa tác vụ & đo độ trễ loop()
#include <Arduino.h>

// Đổi cặp chân theo bảng board mục tiêu (mặc định bên dưới cho ESP32 Classic 30P)
#if defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t LED_PIN = 4;
constexpr uint8_t BUTTON_PIN = 5;
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
constexpr uint8_t LED_PIN = 3;
constexpr uint8_t BUTTON_PIN = 10;
#else
constexpr uint8_t LED_PIN = 23;
constexpr uint8_t BUTTON_PIN = 18;
#endif

constexpr uint32_t HEARTBEAT_MS = 500;
constexpr uint32_t HOLD_LAMP_MS = 3000;
constexpr uint32_t REPORT_MS = 2000;
constexpr uint32_t DEBOUNCE_MS = 30;

struct PeriodicTimer {
  uint32_t interval = 0;
  uint32_t lastTick = 0;

  void begin(uint32_t period, uint32_t now) {
    interval = period;
    lastTick = now;
  }

  bool readyDrift(uint32_t now) {
    if (interval == 0) {
      return false;
    }
    if (static_cast<uint32_t>(now - lastTick) >= interval) {
      lastTick = now;
      return true;
    }
    return false;
  }

  bool readyFixed(uint32_t now) {
    if (interval == 0) {
      return false;
    }
    uint32_t elapsed = static_cast<uint32_t>(now - lastTick);
    if (elapsed < interval) {
      return false;
    }
    if (elapsed >= interval * 2U) {
      lastTick = now;
    } else {
      lastTick += interval;
    }
    return true;
  }
};

struct OneShotTimer {
  bool active = false;
  uint32_t startedAt = 0;
  uint32_t duration = 0;

  void start(uint32_t waitDuration, uint32_t now) {
    duration = waitDuration;
    startedAt = now;
    active = true;
  }

  void cancel() {
    active = false;
  }

  bool isRunning() const {
    return active;
  }

  bool expired(uint32_t now) {
    if (!active) {
      return false;
    }
    if (static_cast<uint32_t>(now - startedAt) >= duration) {
      active = false;
      return true;
    }
    return false;
  }
};

PeriodicTimer heartbeatTimer;
PeriodicTimer reportTimer;
OneShotTimer lampTimer;

bool ledState = false;
int lastRawButton = HIGH;
int stableButton = HIGH;
uint32_t buttonChangedAt = 0;

uint32_t pressCount = 0;
uint32_t loopIterations = 0;
uint32_t maxLoopUs = 0;
bool injectBlockingFault = false;

// Đọc nút nhấn có lọc dội, trả về true đúng lúc vừa nhấn xuống (cạnh HIGH -> LOW)
bool pollButtonPressed(uint32_t nowMs) {
  int raw = digitalRead(BUTTON_PIN);
  if (raw != lastRawButton) {
    lastRawButton = raw;
    buttonChangedAt = nowMs;
  }

  if (static_cast<uint32_t>(nowMs - buttonChangedAt) >= DEBOUNCE_MS) {
    if (raw != stableButton) {
      stableButton = raw;
      if (stableButton == LOW) {
        return true;
      }
    }
  }
  return false;
}

void handleSerialCommands() {
  while (Serial.available() > 0) {
    int ch = Serial.read();
    if (ch == 'b' || ch == 'B') {
      injectBlockingFault = true;
      Serial.println("[Lenh] Chen delay(150) vao vong lap ke tiep...");
    } else if (ch == 'r' || ch == 'R') {
      pressCount = 0;
      loopIterations = 0;
      maxLoopUs = 0;
      Serial.println("[Lenh] Da dat lai bo dem thong ke.");
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  digitalWrite(LED_PIN, LOW);

  uint32_t nowMs = millis();
  heartbeatTimer.begin(HEARTBEAT_MS, nowMs);
  reportTimer.begin(REPORT_MS, nowMs);

  Serial.println("=== Chuong 10 - Vi du 1: Lap lich khong chan ===");
  Serial.printf("LED_PIN=%u, BUTTON_PIN=%u\n", LED_PIN, BUTTON_PIN);
  Serial.println("Nhan nut de bat den 3 giay. Gui 'b' de thu chen delay(150), 'r' de reset.");
}

void loop() {
  uint32_t loopStartUs = micros();
  uint32_t nowMs = millis();

  // 1. Xu ly lenh Serial (khong chan)
  handleSerialCommands();

  // 2. Doc nut nhan va kich hoat / gia han OneShotTimer 3 giay
  if (pollButtonPressed(nowMs)) {
    pressCount++;
    lampTimer.start(HOLD_LAMP_MS, nowMs);
    ledState = true;
    digitalWrite(LED_PIN, HIGH);
    Serial.printf("[%lu ms] Nhan nut lan #%lu -> Giu den sang 3000 ms\n",
                  static_cast<unsigned long>(nowMs),
                  static_cast<unsigned long>(pressCount));
  }

  // 3. Kiem tra het han den sang lien tuc
  if (lampTimer.expired(nowMs)) {
    ledState = false;
    digitalWrite(LED_PIN, LOW);
    heartbeatTimer.begin(HEARTBEAT_MS, nowMs);  // Bat dau lai nhip nhay sach se
    Serial.printf("[%lu ms] Het han 3000 ms -> Tro ve che do nhay nhip tim\n",
                  static_cast<unsigned long>(nowMs));
  }

  // 4. Nhip tim dinh ki 500 ms (chi nhay khi den khong trong che do giu sang)
  if (!lampTimer.isRunning() && heartbeatTimer.readyDrift(nowMs)) {
    ledState = !ledState;
    digitalWrite(LED_PIN, ledState ? HIGH : LOW);
  }

  // 5. Mo phong mot doan code chan khi nguoi dung gui 'b'
  if (injectBlockingFault) {
    injectBlockingFault = false;
    delay(150);
  }

  // 6. In bao cao moi 2000 ms (nhip co dinh)
  if (reportTimer.readyFixed(nowMs)) {
    Serial.printf("[Bao cao %lu ms] So lan nhan=%lu | Luot loop/2s=%lu | maxLoopUs=%lu us\n",
                  static_cast<unsigned long>(nowMs),
                  static_cast<unsigned long>(pressCount),
                  static_cast<unsigned long>(loopIterations),
                  static_cast<unsigned long>(maxLoopUs));
    loopIterations = 0;
    maxLoopUs = 0;
  }

  // Do thoi gian thuc thi cua chinh luot loop() nay bang phep tru khong dau
  uint32_t loopDurationUs = static_cast<uint32_t>(micros() - loopStartUs);
  if (loopDurationUs > maxLoopUs) {
    maxLoopUs = loopDurationUs;
  }
  loopIterations++;
}
```

**Kết quả mong đợi và điều cần quan sát:**
- Ở trạng thái bình thường, mỗi 2 giây Serial Monitor sẽ in hàng trăm nghìn lượt `loop()` với `maxLoopUs` chỉ cỡ vài chục đến vài trăm microgiây (đỉnh cao nhất rơi vào đúng lượt có gọi `Serial.printf()`!).
- Nhấn nút bất kỳ lúc nào LED cũng chuyển sang sáng liên tục gần như tức thì, rồi tự động quay lại nháy nhịp `500 ms` sau đúng `3 000 ms`.
- Khi bạn gửi `'b'`, dòng báo cáo tiếp theo sẽ báo ngay `maxLoopUs ≈ 150000 us` — con số đó chính là bằng chứng định lượng rõ nhất cho thấy **chỉ một lời gọi `delay()` lạc vào vòng lặp đã phá vỡ toàn bộ thời gian phản hồi của hệ thống** như thế nào.

---

## 10.5. Hardware Timer (GPTimer) trên ESP32: khi đồng hồ hệ thống là chưa đủ

Đồng hồ `millis()` và `micros()` đủ giải quyết 80% nhu cầu thời gian thông thường. Nhưng sẽ có những lúc bạn gặp đúng ba giới hạn cố hữu của chúng:

1. **Không thể bấm dừng, chạy tiếp hay đặt lại về `0`:** `millis()` và `micros()` là đồng hồ hệ thống chạy một chiều cho toàn bộ firmware. Nếu cần một đồng hồ bấm giờ tính tổng thời gian một máy đang hoạt động (tạm dừng khi máy nghỉ, cộng tiếp khi máy chạy lại), dùng `millis()` phải tự quản lý thêm nhiều biến cộng dồn dễ sai sót.
2. **`micros()` chỉ có 32 bit và cố định ở bước `1 µs`:** Nếu cần đo liên tục dài hơn `71,58 phút` ở độ phân giải microgiây mà không lo tràn, hoặc cần đo một đoạn code rất nhanh ở mức **dưới microgiây** (ví dụ `0,1 µs` mỗi nhịp đếm), `micros()` không đáp ứng được.
3. **Muốn có bộ đếm phần cứng độc lập để sau này gắn báo thức tự đánh thức CPU (Chương 11).**

Đó là vai trò của các khối **Hardware Timer** đa dụng (**GPTimer** — *General Purpose Timer*) tích hợp ngay trong silicon của ESP32.

### Bên trong một Hardware Timer hoạt động thế nào?

Mỗi bộ Hardware Timer là một mạch đếm số chạy độc lập hoàn toàn với CPU, gồm ba tầng nối tiếp nhau:

1. **Nguồn xung nhịp (*Clock Source*):** Lấy từ xung `APB 80 MHz` trên cả ba dòng chip; riêng ESP32-S3 và ESP32-C3 có thêm lựa chọn nguồn thạch anh `XTAL 40 MHz`.
2. **Bộ chia tần (*Prescaler*):** Một mạch chia nguyên 16-bit có hệ số chia từ **`2` đến `65 536`**. Khi bạn yêu cầu tần số đếm `frequency`, Arduino-ESP32 `3.3.12` tự chọn nguồn clock và hệ số chia `divider = clock_hz / frequency` sao cho $2 \le \text{divider} \le 65\,536$.
3. **Thanh ghi đếm tăng (*Up-Counter*):** Mỗi nhịp sau bộ chia tần, thanh ghi này tự động tăng thêm `+1` bằng phần cứng:
   - **64 bit** trên **ESP32 Classic**.
   - **54 bit** trên **ESP32-S3** và **ESP32-C3** (ở `1 MHz`, $2^{54}\ \mu\text{s} \approx \mathbf{571\text{ năm}}$; ở `10 MHz` vẫn chạy hơn **57 năm** không tràn!).

![Kiến trúc Hardware Timer (GPTimer) và bản đồ tài nguyên trên bốn board mục tiêu](images/10-08-gptimer-architecture-boards.svg)

*Hình 10.8 — Chuỗi xử lý bên trong một Hardware Timer và sự khác biệt tài nguyên trên bốn board mục tiêu (`arduino-esp32 3.3.12` / `ESP-IDF 5.5.5`). Lưu ý đặc biệt hai khác biệt ảnh hưởng trực tiếp tới code: ESP32-C3 chỉ có **2 timer** (một nửa so với Classic/S3), còn ESP32 Classic không chấp nhận `timerBegin(1000)` vì chỉ có nguồn `APB 80 MHz`.*

### Bảng tài nguyên Hardware Timer trên bốn board mục tiêu

| Thông số | ESP32 Classic (D0WD-V3) | ESP32-S3 (DevKit & SuperMini) | ESP32-C3 SuperMini |
|---|---|---|---|
| Số nhóm × số timer mỗi nhóm | `2 × 2` | `2 × 2` | `2 × 1` |
| **Tổng số Hardware Timer** | **4** | **4** | **2** |
| Độ rộng thanh ghi đếm | `64-bit` | `54-bit` | `54-bit` |
| Nguồn xung nhịp hỗ trợ | Chỉ `APB (80 MHz)` | `APB (80 MHz)`, `XTAL (40 MHz)` | `APB (80 MHz)`, `XTAL (40 MHz)` |
| **Dải `frequency` hợp lệ của `timerBegin()`** | **`1 221 Hz – 40 MHz`** | **`611 Hz – 40 MHz`** | **`611 Hz – 40 MHz`** |

> [!WARNING]
> **Cái bẫy đa board kinh điển: `timerBegin(1000)` trả về `NULL` trên ESP32 Classic!**
> Nhiều người muốn tạo timer bước `1 ms` liền viết `timerBegin(1000)`. Trên S3 và C3, lệnh này chạy bình thường vì core chuyển sang `XTAL 40 MHz` (`divider = 40 000 ≤ 65 536`). Nhưng trên **ESP32 Classic** (chỉ có `APB 80 MHz`), `80 000 000 / 1 000 = 80 000 > 65 536` vượt quá giới hạn prescaler nên `timerBegin(1000)` **thất bại và trả về `NULL`**!
> **Cách chọn an toàn cho cả 4 board:** Luôn dùng **`1 000 000 Hz`** (`1 MHz` → 1 tick = `1 µs`) hoặc **`10 000 000 Hz`** (`10 MHz` → 1 tick = `0,1 µs`), rồi đọc theo mili-giây bằng `timerReadMillis()` khi cần.

### Bộ 10 hàm Hardware Timer thuần Arduino-ESP32 `3.3.12` (không cần ngắt)

Toàn bộ API này đã được nạp sẵn qua `#include <Arduino.h>` (bên trong `esp32-hal-timer.h`). Lưu ý: **Arduino-ESP32 bản `3.x` đã rút gọn và thay đổi chữ ký hàm so với bản `2.x` cũ** — `timerBegin()` nay chỉ nhận **đúng 1 tham số `frequency`** (Hz) thay vì 3 tham số `(timer_id, divider, countUp)` như các bài viết trước năm 2024.

#### Nhóm 1 — Cấp phát, kiểm tra tần số và giải phóng

- `hw_timer_t *timerBegin(uint32_t frequency)`: Xin cấp phát một hardware timer trống từ pool, cấu hình tần số đếm `frequency` (Hz), bật và **cho chạy ngay lập tức**. Trả về con trỏ `hw_timer_t *`, hoặc **`NULL`** nếu tần số nằm ngoài dải hợp lệ hoặc đã hết timer trống.
- `uint32_t timerGetFrequency(hw_timer_t *timer)`: Trả về tần số đếm thực tế (Hz) mà phần cứng đang chạy (trả `0` nếu `timer == NULL`). Hữu ích khi truyền tần số không chia hết cho `80 MHz` để biết phần cứng đã làm tròn về mức nào.
- `void timerEnd(hw_timer_t *timer)`: Dừng, tắt và giải phóng bộ timer trả về pool (đồng thời giải phóng vùng nhớ `malloc` nội bộ). **Sau khi gọi `timerEnd(timer)`, phải tự gán lại `timer = nullptr;`** để tránh dùng con trỏ treo (*dangling pointer*).

#### Nhóm 2 — Điều khiển bấm giờ (Start / Stop / Write)

- `void timerStart(hw_timer_t *timer)`: Cho bộ đếm tiếp tục tăng từ giá trị hiện tại.
- `void timerStop(hw_timer_t *timer)`: Tạm dừng bộ đếm, **giữ nguyên** giá trị hiện có.
- `void timerWrite(hw_timer_t *timer, uint64_t val)`: Ghi trực tiếp một giá trị đếm bất kỳ `val` (tính theo số tick) vào thanh ghi bộ đếm. Để đặt đồng hồ về `0`, chỉ cần gọi **`timerWrite(timer, 0)`**. Thao tác này **chỉ đổi con số trong thanh ghi, hoàn toàn không làm đổi trạng thái đang chạy hay đang dừng** — nếu timer đang bị `timerStop()`, gọi `timerWrite(timer, 0)` xong nó vẫn đứng yên ở `0` cho tới khi bạn gọi `timerStart()`.

> [!NOTE]
> **Hàm tiện ích `timerRestart(timer)`:** Trong `esp32-hal-timer.c` của `arduino-esp32 3.3.12`, framework có cung cấp thêm một hàm tiện ích là `timerRestart(timer)` — thực chất bên trong nó gọi giống hệt `timerWrite(timer, 0)` (`gptimer_set_raw_count(handle, 0)`) và **không** tự khởi động lại một timer đang dừng. Dùng thống nhất `timerWrite(timer, 0)` vừa bớt một hàm phải nhớ, vừa tránh hiểu nhầm rằng chữ *"Restart"* sẽ tự bật cho timer chạy lại.

#### Nhóm 3 — Đọc giá trị bộ đếm (tất cả đều non-blocking, trả về ngay)

- `uint64_t timerRead(hw_timer_t *timer)`: Đọc số tick thô 64-bit hiện tại. Đây là hàm nhanh nhất (không nhân chia đổi đơn vị).
- `uint64_t timerReadMicros(hw_timer_t *timer)`: Đọc thời gian quy đổi sang microgiây (`ticks * 1 000 000 / frequency`).
- `uint64_t timerReadMillis(hw_timer_t *timer)`: Đọc thời gian quy đổi sang mili-giây (`ticks * 1 000 / frequency`).
- `double timerReadSeconds(hw_timer_t *timer)`: Đọc thời gian quy đổi sang giây dạng dấu phẩy động (`(double)ticks / frequency`).

![Sơ đồ trạng thái vòng đời một Hardware Timer trong Arduino-ESP32 3.3.12](images/10-09-hwtimer-lifecycle.svg)

*Hình 10.9 — Vòng đời đầy đủ của một `hw_timer_t`. Hãy đặc biệt ghi nhớ hai điểm dễ gây nhầm lẫn nhất: (1) `timerBegin()` đưa timer thẳng vào trạng thái **Đang chạy** chứ không đứng chờ; (2) `timerWrite(timer, 0)` (hay `timerWrite(timer, v)`) chỉ ghi lại giá trị thanh ghi đếm, hoàn toàn giữ nguyên trạng thái đang chạy hoặc đang dừng hiện tại.*

**API snippet — Chuẩn bị một đồng hồ bấm giờ `1 MHz` ở trạng thái đứng yên sẵn sàng tại mốc `0`, hoặc nạp sẵn mốc `5 giây`:**

```cpp
// API snippet — Khởi tạo đồng hồ bấm giờ ở trạng thái đứng yên tại 0
hw_timer_t *sw = timerBegin(1000000);  // 1 MHz -> 1 tick = 1 us (tự chạy ngay!)
if (sw == nullptr) {
  Serial.println("Khong cap phat duoc hardware timer!");
  while (true) {
    delay(1000);
  }
}
timerStop(sw);      // Phải dừng trước nếu chưa muốn đếm ngay
timerWrite(sw, 0);  // Đặt sạch về 0 (vẫn đang dừng)

// Hoặc nạp sẵn mốc 5 000 000 tick (= 5,0 s ở 1 MHz) trước khi bấm chạy
timerWrite(sw, 5000000ULL);
timerStart(sw);     // Lúc này timer bắt đầu đếm tiếp từ 5,0 s trở đi
```

---

## 10.6. Đồng hồ bấm giờ phần cứng và đo thời gian thực thi

Khi tối ưu firmware, đoán mò "chỗ này chắc nhanh, chỗ kia chắc chậm" gần như lúc nào cũng sai. Với một `hw_timer_t` chạy ở **`10 MHz`** (`1 tick = 0,1 µs` — mịn gấp 10 lần `micros()`), bạn có ngay một thước đo thời gian thực thi chính xác tới từng phần mười microgiây trên **cả bốn board** mà không cần dao động ký hay logic analyzer.

### Reusable snippet — Bộ đo thời gian thực thi `0,1 µs` (`HwStopwatch`)

Đặt `struct` này phía trên `setup()` (chỉ cần `#include <Arduino.h>`). Vì chạy ở `10 000 000 Hz`, mỗi `10` tick bằng đúng `1,0 µs` — ta tách phần nguyên `ticks / 10` và phần thập phân `ticks % 10` bằng số nguyên `uint64_t` nên không tốn phép tính dấu phẩy động khi đo.

```cpp
// Reusable snippet — Đồng hồ bấm giờ phần cứng độ phân giải 0,1 µs (10 MHz)
struct HwStopwatch {
  hw_timer_t *handle = nullptr;
  bool running = false;

  // Khởi tạo ở trạng thái ĐANG DỪNG tại mốc 0. Trả false nếu hết timer.
  bool begin() {
    if (handle != nullptr) {
      return true;
    }
    handle = timerBegin(10000000);  // 10 MHz -> 1 tick = 0,1 us (an toàn cho cả 4 board)
    if (handle == nullptr) {
      return false;
    }
    timerStop(handle);
    timerWrite(handle, 0);
    running = false;
    return true;
  }

  void start() {
    if (handle != nullptr && !running) {
      timerStart(handle);
      running = true;
    }
  }

  void stop() {
    if (handle != nullptr && running) {
      timerStop(handle);
      running = false;
    }
  }

  // Đặt về 0 nhưng giữ nguyên trạng thái đang chạy hoặc đang dừng
  void reset() {
    if (handle != nullptr) {
      timerWrite(handle, 0);
    }
  }

  // Đọc số tick (đơn vị: 0,1 µs). Chia 10 lấy µs nguyên, lấy dư 10 được phần thập phân.
  uint64_t readTenthsUs() const {
    return (handle != nullptr) ? timerRead(handle) : 0ULL;
  }

  void end() {
    if (handle != nullptr) {
      timerEnd(handle);
      handle = nullptr;
      running = false;
    }
  }
};
```

### Ví dụ 2 — Đồng hồ bấm giờ phần cứng & đo hiệu năng `sinf()` vs `SINE_LUT` (Complete example)

Ví dụ này chạy trên **cả bốn board mục tiêu**, **không cần lắp thêm bất kỳ linh kiện nào ngoài cáp USB** (dùng đúng cấu hình `platformio.ini` của board ở Chương 02, Serial Monitor `115200 baud`).

Ngoài chức năng đồng hồ bấm giờ đầy đủ vòng đời (`s` chạy, `p` tạm dừng, `r` về 0, `t` đọc mọi đơn vị, `q` giải phóng `timerEnd()`, `n` cấp phát lại `timerBegin()`), gửi lệnh **`'b'`** sẽ kích hoạt bài đo thực tế nối thẳng với **Chương 09**: đo chính xác thời gian chạy của:
1. `100` lần gọi hàm lượng giác số thực `sinf()`,
2. `100` lần tra bảng `SINE_LUT[32]` từ Chương 09,
3. `1` lời gọi `Serial.println()` — thủ phạm số một thường làm trễ nhịp `loop()`.

```cpp
// Complete example — Chương 10, Ví dụ 2: Đồng hồ bấm giờ phần cứng 10 MHz & micro-benchmark
#include <Arduino.h>
#include <cmath>

// Bảng tra 32 mẫu sóng sin 8-bit từ Chương 09 (dùng để so sánh tốc độ với sinf())
constexpr uint8_t SINE_LUT[32] = {
  128, 148, 166, 184, 199, 211, 220, 226,
  228, 226, 220, 211, 199, 184, 166, 148,
  128, 108,  90,  72,  57,  45,  36,  30,
   28,  30,  36,  45,  57,  72,  90, 108
};

struct HwStopwatch {
  hw_timer_t *handle = nullptr;
  bool running = false;

  bool begin() {
    if (handle != nullptr) {
      return true;
    }
    handle = timerBegin(10000000);  // 10 MHz -> 0,1 us/tick
    if (handle == nullptr) {
      return false;
    }
    timerStop(handle);
    timerWrite(handle, 0);
    running = false;
    return true;
  }

  void start() {
    if (handle != nullptr && !running) {
      timerStart(handle);
      running = true;
    }
  }

  void stop() {
    if (handle != nullptr && running) {
      timerStop(handle);
      running = false;
    }
  }

  void reset() {
    if (handle != nullptr) {
      timerWrite(handle, 0);
    }
  }

  uint64_t readTenthsUs() const {
    return (handle != nullptr) ? timerRead(handle) : 0ULL;
  }

  void end() {
    if (handle != nullptr) {
      timerEnd(handle);
      handle = nullptr;
      running = false;
    }
  }
};

HwStopwatch stopwatch;

void printStopwatchReading() {
  if (stopwatch.handle == nullptr) {
    Serial.println("[Loi] Timer da giai phong. Gui 'n' de cap phat lai.");
    return;
  }
  uint64_t ticks = timerRead(stopwatch.handle);
  uint64_t us = timerReadMicros(stopwatch.handle);
  uint64_t ms = timerReadMillis(stopwatch.handle);
  double sec = timerReadSeconds(stopwatch.handle);

  Serial.printf("[Doc] Trang thai=%s | %llu.%llu us (ticks=%llu) | Micros=%llu | Millis=%llu | Sec=%.6f s\n",
                stopwatch.running ? "DANG CHAY" : "TAM DUNG",
                static_cast<unsigned long long>(ticks / 10ULL),
                static_cast<unsigned long long>(ticks % 10ULL),
                static_cast<unsigned long long>(ticks),
                static_cast<unsigned long long>(us),
                static_cast<unsigned long long>(ms),
                sec);
}

void runBenchmarks() {
  // Dùng một bộ timer tạm riêng cho benchmark rồi giải phóng ngay bằng end()
  // (an toàn cả trên ESP32-C3 chỉ có 2 timer: 1 cho stopwatch + 1 cho benchmark)
  HwStopwatch bench;
  if (!bench.begin()) {
    Serial.println("[Benchmark] Khong du hardware timer trong! Hay thu gui 'q' truoc.");
    return;
  }

  // Biến volatile ngăn trình biên dịch tối ưu bỏ mất vòng lặp tính toán
  volatile float floatSink = 0.0f;
  volatile uint8_t lutSink = 0;

  // 1. Đo 100 lần gọi sinf()
  bench.reset();
  bench.start();
  for (int i = 0; i < 100; i++) {
    floatSink = sinf(static_cast<float>(i) * 0.19634954f);
  }
  bench.stop();
  uint64_t sinfTenthsUs = bench.readTenthsUs();

  // 2. Đo 100 lần tra bảng SINE_LUT[32]
  bench.reset();
  bench.start();
  for (int i = 0; i < 100; i++) {
    lutSink = SINE_LUT[i & 31];
  }
  bench.stop();
  uint64_t lutTenthsUs = bench.readTenthsUs();

  // 3. Đo 1 lời gọi Serial.println() mẫu
  bench.reset();
  bench.start();
  Serial.println("[Do chi phi mot dong Serial.println 48 ky tu...]");
  bench.stop();
  uint64_t serialTenthsUs = bench.readTenthsUs();

  // Trả timer tạm về pool ngay sau khi đo xong
  bench.end();

  // Dùng nhẹ hai biến sink để tránh cảnh báo biến không dùng
  (void)floatSink;
  (void)lutSink;

  Serial.println("--- Ket qua benchmark (do phan giai 0,1 us) ---");
  Serial.printf("1) 100 lan sinf()       : %llu.%llu us\n",
                static_cast<unsigned long long>(sinfTenthsUs / 10ULL),
                static_cast<unsigned long long>(sinfTenthsUs % 10ULL));
  Serial.printf("2) 100 lan tra SINE_LUT : %llu.%llu us\n",
                static_cast<unsigned long long>(lutTenthsUs / 10ULL),
                static_cast<unsigned long long>(lutTenthsUs % 10ULL));
  Serial.printf("3) 1 dong Serial.println: %llu.%llu us\n",
                static_cast<unsigned long long>(serialTenthsUs / 10ULL),
                static_cast<unsigned long long>(serialTenthsUs % 10ULL));
}

void printMenu() {
  Serial.println("=== Chuong 10 - Vi du 2: Hardware Stopwatch 10 MHz ===");
  Serial.println("Lenh: s=Start | p=Stop | r=Reset ve 0 | t=Doc | b=Benchmark | q=timerEnd | n=timerBegin");
}

void setup() {
  Serial.begin(115200);
  delay(200);
  printMenu();

  if (!stopwatch.begin()) {
    Serial.println("[Loi] Khong khoi tao duoc hardware timer!");
    while (true) {
      delay(1000);
    }
  }
  Serial.printf("Da cap phat timer thanh cong. Tan so thuc te: %lu Hz (0,1 us/tick)\n",
                static_cast<unsigned long>(timerGetFrequency(stopwatch.handle)));
}

void loop() {
  while (Serial.available() > 0) {
    int ch = Serial.read();
    switch (ch) {
      case 's':
      case 'S':
        stopwatch.start();
        Serial.println("[Lenh] Start -> Dang dem.");
        break;
      case 'p':
      case 'P':
        stopwatch.stop();
        Serial.println("[Lenh] Stop -> Tam dung.");
        printStopwatchReading();
        break;
      case 'r':
      case 'R':
        stopwatch.reset();
        Serial.printf("[Lenh] Reset ve 0 (trang thai van la: %s).\n",
                      stopwatch.running ? "DANG CHAY" : "TAM DUNG");
        break;
      case 't':
      case 'T':
        printStopwatchReading();
        break;
      case 'b':
      case 'B':
        runBenchmarks();
        break;
      case 'q':
      case 'Q':
        stopwatch.end();
        Serial.println("[Lenh] Da goi timerEnd() va tra timer ve pool.");
        break;
      case 'n':
      case 'N':
        if (stopwatch.begin()) {
          Serial.printf("[Lenh] Da cap phat lai timer (%lu Hz).\n",
                        static_cast<unsigned long>(timerGetFrequency(stopwatch.handle)));
        } else {
          Serial.println("[Loi] Cap phat that bai (het timer trong).");
        }
        break;
      default:
        break;
    }
  }
  delay(1);  // Nhường CPU ngắn khi không có lệnh
}
```

**Những điểm kỹ thuật đáng chú ý trong Ví dụ 2:**
- **Kiểm chứng trực tiếp hành vi của `timerWrite(timer, 0)` khi đang dừng:** Gửi `'s'`, đợi vài giây, gửi `'p'` (tạm dừng), rồi gửi `'r'` (gọi `timerWrite(handle, 0)`), sau đó gửi `'t'` hai lần cách nhau 2 giây. Bạn sẽ thấy đồng hồ đứng im ở `0.0 us` — xác nhận tận mắt rằng ghi `0` vào thanh ghi (cũng như hàm tiện ích `timerRestart()`) không tự khởi động lại timer đang dừng.
- **Chênh lệch hiệu năng rõ rệt giữa các dòng chip:** Khi gửi `'b'`, bạn sẽ thấy `100` lần tra `SINE_LUT` chỉ tốn vài microgiây, nhanh hơn `sinf()` hàng chục lần (đặc biệt trên **ESP32-C3 SuperMini** không có bộ xử lý dấu phẩy động phần cứng FPU, `sinf()` phải mô phỏng bằng phần mềm nên chậm hơn Classic và S3 rất đáng kể!). Đồng thời, bạn cũng sẽ thấy ngay chi phí thực của `Serial.println()` — và nếu bộ đệm TX của Serial đầy, thời gian đó còn kéo dài hơn nữa.
- **Quản lý tài nguyên sạch cho ESP32-C3:** `runBenchmarks()` mượn bộ timer thứ hai, đo xong lập tức trả về pool bằng `bench.end()` — vì trên C3 SuperMini cả con chip chỉ có đúng 2 hardware timer.

---

## 10.7. Ranh giới của polling — và lúc phần cứng cần tự gọi CPU

Hãy nhìn lại cả hai công cụ không chặn bạn vừa làm chủ: `millis()`/`micros()` và `timerRead()` của Hardware Timer. Dù Hardware Timer đếm độc lập ở `10 MHz` với độ chính xác cực cao, chương trình trong `loop()` vẫn đang làm việc theo kiểu **thăm dò (*polling*)** — nghĩa là **CPU phải chủ động quay lại hỏi "đã tới giờ chưa?"**.

Chừng nào mọi nhánh trong `loop()` đều nhẹ (như Ví dụ 1 ở trạng thái bình thường, mỗi lượt dưới `100 µs`), polling bằng `millis()`/`micros()` vừa đơn giản, dễ gỡ lỗi, vừa hoàn toàn không có tranh chấp dữ liệu.

Nhưng ngay khi có một tác vụ không thể chia nhỏ hơn vài mili-giây (như ghi Flash, tính toán nặng, đọc cảm biến chậm hoặc chờ gói mạng), **polling bắt đầu chạm trần**: dù thanh ghi đếm bên trong Hardware Timer đã chạm đúng mốc `1 000,0 µs`, CPU vẫn không hay biết cho tới khi thoát khỏi đoạn code bận kia.

Để vượt qua bức tường đó — chẳng hạn để phát sóng sin 8-bit ra DAC (Chương 09) thật đều nhịp không bị rung, hay chụp chính xác thời điểm một xung ngắn đi qua chân GPIO (Chương 06) — ta cần đảo ngược vai trò: **phần cứng tự báo thức và cắt ngang CPU ngay tại khoảnh khắc sự kiện xảy ra**.

Trong `esp32-hal-timer.h` của Arduino-ESP32 `3.3.12`, bộ Hardware Timer bạn vừa học thực tế còn có thêm nhóm hàm báo thức và gắn ngắt (như `timerAttachInterrupt()`, `timerAlarm()`, `timerDetachInterrupt()`). Tuy nhiên, một hàm phục vụ ngắt (*ISR*) chạy trong ngữ cảnh hoàn toàn khác `loop()`: chỉ cần quên `IRAM_ATTR`, quên `volatile`, hay vô tình gọi `Serial.println()` bên trong là board sẽ **reset/crash ngay lập tức**. Vì thế, toàn bộ cơ chế **ngắt GPIO và ngắt Hardware Timer** cùng đầy đủ luật chơi an toàn và ví dụ nối tiếp trực tiếp từ Chương 10 sẽ được trình bày trọn vẹn ở **Chương 11 — Interrupt: khi phần cứng gọi chương trình**.

---

## 10.8. Chuyện thật — Khi một bộ đếm 32-bit khiến cả đội bay Boeing 787 phải khởi động lại

Nếu bạn từng tự hỏi liệu bài toán **tràn bộ đếm thời gian 32-bit** ở mục 10.3 có phải chỉ là chuyện lý thuyết trên giấy hay không, ngành hàng không thương mại đã có một câu trả lời cực kỳ đắt giá vào tháng 5 năm 2015.

![Máy bay Boeing 787 Dreamliner cất cánh trên bầu trời](images/10-10-boeing-787.jpg)

*Hình 10.10 — Boeing 787 Dreamliner trong chuyến bay. Một lỗi tràn bộ đếm thời gian 32-bit bên trong phần mềm bộ điều khiển máy phát điện (GCU) đã buộc Cục Hàng không Liên bang Hoa Kỳ (FAA) ban hành chỉ thị khẩn AD 2015-09-07 yêu cầu khởi động lại hệ thống điện định kì trước khi chạm mốc 248 ngày. Ảnh của Adrian, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Boeing_787_Dreamliner.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/).*

Trong các thử nghiệm phòng lab năm 2015, các kỹ sư phát hiện một lỗi phần mềm nghiêm trọng bên trong **bốn bộ điều khiển máy phát điện chính (GCU — *Generator Control Units*)** trên dòng máy bay Boeing 787 Dreamliner. Phần mềm bên trong mỗi GCU duy trì một bộ đếm thời gian hoạt động dạng **số nguyên 32-bit có dấu (`int32_t`)**, tăng thêm `1` đơn vị sau mỗi **`10 ms`** (một phần trăm giây).

Hãy nhân thử con số tối đa của một biến `int32_t` ($2^{31} - 1 = 2\,147\,483\,647$) với bước `0,01 giây`:

$$2\,147\,483\,647 \times 0{,}01\text{ s} \approx 21\,474\,836\text{ s} \approx \mathbf{248{,}55\text{ ngày}}$$

Nếu hệ thống điện của máy bay được cấp nguồn liên tục suốt **248 ngày** mà không lần nào tắt hẳn nguồn, bộ đếm 32-bit có dấu đó sẽ tràn sang số âm, khiến cả bốn GCU đồng loạt nhảy vào chế độ an toàn (*failsafe*) và **ngắt toàn bộ nguồn điện xoay chiều (AC) của máy bay cùng lúc** — kể cả khi máy bay đang bay trên không! (Trên Boeing 787, hệ thống điện đảm nhiệm vai trò cốt lõi cho điều khiển bay nên sự cố mất sạch nguồn AC là tình huống tối nguy hiểm.)

May mắn là lỗi được phát hiện trong phòng thí nghiệm trước khi xảy ra sự cố ngoài thực tế. Ngày 1 tháng 5 năm 2015, Cục Hàng không Liên bang Hoa Kỳ (FAA) lập tức ban hành chỉ thị khả phi khẩn cấp **AD 2015-09-07**: bắt buộc mọi hãng hàng không đang khai thác Boeing 787 phải **tắt hoàn toàn nguồn điện và khởi động lại máy bay ít nhất mỗi 120 ngày một lần** (để bộ đếm không bao giờ tiến gần mốc 248 ngày). Phải tới cuối năm 2018, sau khi Boeing phát hành bản vá phần mềm GCU mới, FAA mới ban hành chỉ thị thay thế **AD 2018-20-15** chấm dứt quy trình "tắt máy bật lại" định kì này.

Cùng một bản chất toán học đó từng gây ra lỗi treo mạng nổi tiếng sau **49,7 ngày** trên Windows 95/98 (bộ đếm mili-giây 32-bit không dấu $2^{32}\text{ ms}$ — y hệt `millis()` trên ESP32!). Bài học kỹ sư rút ra rất gọn: **bất cứ thiết bị nào có thể chạy liên tục nhiều giờ hay nhiều tháng đều phải thiết kế thời gian bằng phép trừ không dấu (hoặc bộ đếm 54/64-bit) ngay từ dòng code đầu tiên** — đừng bao giờ trông chờ rằng "chắc người dùng sẽ tắt nguồn trước khi tràn".

---

## 10.9. Tổng kết và tra cứu nhanh

### 1. Kiến thức cốt lõi và bản đồ tài nguyên 4 board

- **Bốn bài toán thời gian:** Tạm dừng ngắn (`delay` / `delayMicroseconds`), lập lịch định kì không chặn (`millis` / `micros` + trừ không dấu), hẹn giờ một lần / timeout (`OneShotTimer`), và đo thời gian / bấm giờ độc lập (`hw_timer_t`).
- **Quy tắc chống tràn 32-bit và giới hạn mất dấu chu kỳ:** `millis()` tràn sau **~49,71 ngày**; `micros()` tràn sau **~71,58 phút**. Luôn dùng kiểu `uint32_t` và biểu thức **`(uint32_t)(now - lastTime) >= interval`**. Tuyệt đối không viết `now >= nextTime` và không lưu mốc thời gian vào kiểu `int` có dấu. **Chú ý giới hạn cốt lõi:** ngay cả khi đã viết đúng phép trừ không dấu, nếu khoảng thời gian thực tế giữa hai lần kiểm tra **vượt quá một chu kỳ tràn đầy** (`> 49,71 ngày` với `millis()`, `> 71,58 phút` với `micros()`), phép trừ sẽ **mất dấu chu kỳ một cách âm thầm** (trả về số nhỏ sai mà không báo lỗi — xem Hình `10.5`). Thực hành an toàn: giữ khoảng đo thực tế nhỏ hơn nửa chu kỳ (`< 24,85 ngày` / `< 35,79 phút`); cần đo kéo dài trên `71,58 phút` ở bước microgiây thì dùng `hw_timer_t` (54/64-bit).
- **Chọn nhịp định kì:**
  - `last = now` (**nhịp trôi**): không bắn bù dồn khi `loop()` bị kẹt; dùng cho LED, log, thăm dò thông thường.
  - `last += interval` (**nhịp cố định**): giữ tần số trung bình dài hạn không trôi; kẹp về `now` nếu `elapsed >= 2 * interval` để tránh bắn bù dồn.
- **Tài nguyên Hardware Timer (GPTimer) trên 4 board (`arduino-esp32 3.3.12`):**

| Board mục tiêu | Tổng số timer | Độ rộng đếm | Dải `timerBegin(freq)` hợp lệ | Khuyến nghị an toàn |
|---|---|---|---|---|
| **ESP32 Classic** | **4** (`2×2`) | `64-bit` | `1 221 Hz – 40 MHz` *(chỉ APB 80 MHz)* | `1 000 000 Hz` (`1 µs`) hoặc `10 000 000 Hz` (`0,1 µs`) |
| **ESP32-S3 DevKit & SuperMini** | **4** (`2×2`) | `54-bit` | `611 Hz – 40 MHz` *(APB 80 / XTAL 40)* | `1 000 000 Hz` (`1 µs`) hoặc `10 000 000 Hz` (`0,1 µs`) |
| **ESP32-C3 SuperMini** | **2** (`2×1`) | `54-bit` | `611 Hz – 40 MHz` *(APB 80 / XTAL 40)* | `1 000 000 Hz` (`1 µs`) hoặc `10 000 000 Hz` (`0,1 µs`); luôn trả timer bằng `timerEnd()` |

### 2. Bảng tra cứu API (Arduino-ESP32 `3.3.12`, `#include <Arduino.h>`)

#### Nhóm hàm thời gian hệ thống

| API | Kiểu chờ & giá trị trả về | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `void delay(uint32_t ms)` | **Blocking (nhường CPU)** qua `vTaskDelay`. Không trả về giá trị. | Làm tròn theo ranh giới tick `1 ms` của FreeRTOS → **`delay(1)` có thể chỉ ngủ `< 1 ms`**. Vẫn chặn toàn bộ `loop()`; chỉ nên dùng trong `setup()` hoặc nghỉ ngắn `1–10 ms` nhường CPU. |
| `void delayMicroseconds(uint32_t us)` | **Blocking (busy-wait `NOP`)**. Không trả về giá trị. | **Đốt 100% CPU, không nhường cho Idle/Watchdog.** Dùng kéo dài hàng giây (nhất là trên C3 một lõi) có thể gây reset Watchdog. Thời gian thực luôn $\ge us$ (có thể dài hơn nếu bị ngắt chen ngang). |
| `unsigned long millis()` | **Non-blocking**. Trả về số `ms` (32-bit `uint32_t`) kể từ lúc khởi động. | Tràn về `0` sau **~49,71 ngày**. Luôn trừ không dấu `(uint32_t)(now - start)`. **Bẫy mất dấu chu kỳ:** nếu khoảng đo thực tế vượt quá `49,71 ngày`, phép trừ vẫn trả về số nhỏ sai âm thầm; thực hành an toàn giữ `< 24,85 ngày`. |
| `unsigned long micros()` | **Non-blocking**. Trả về số `µs` (32-bit `uint32_t`) kể từ lúc khởi động. | Tràn về `0` sau chỉ **~71,58 phút**! Phải dùng phép trừ không dấu `uint32_t`. **Bẫy mất dấu chu kỳ:** ngay cả khi trừ không dấu đúng, vượt quá `71,58 phút` sẽ mất trắng 1 chu kỳ mà không báo lỗi (an toàn `< 35,79 phút`; đo lâu hơn ở bước `µs` → dùng `hw_timer_t`). |

#### Nhóm hàm Hardware Timer (GPTimer — 10 hàm sử dụng không cần ngắt)

Tất cả các hàm điều khiển và đọc bên dưới đều **non-blocking** và trả về ngay lập tức.

| API | Công dụng & giá trị trả về | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `hw_timer_t *timerBegin(uint32_t frequency)` | Cấp phát 1 timer trống, cấu hình tần số `frequency` (Hz) và **tự bật + tự chạy ngay**. Trả con trỏ hoặc `NULL`. | **Bẫy đa board:** `timerBegin(1000)` **trả `NULL` trên ESP32 Classic** (vì `80 MHz / 1000 > 65 536`). Luôn kiểm tra `== nullptr` trước khi dùng. Dùng `1 000 000` hoặc `10 000 000` Hz để chạy đồng nhất trên cả 4 board. |
| `void timerEnd(hw_timer_t *timer)` | Dừng, hủy và trả hardware timer về pool. | Quan trọng nhất trên **ESP32-C3** (chỉ có 2 timer). **Luôn tự gán `timer = nullptr;`** ngay sau khi gọi để tránh truy cập vùng nhớ đã giải phóng. |
| `void timerStart(hw_timer_t *timer)` | Cho bộ đếm tiếp tục tăng từ giá trị hiện tại. | Không cần gọi ngay sau `timerBegin()` vì `timerBegin()` đã tự chạy sẵn. |
| `void timerStop(hw_timer_t *timer)` | Tạm dừng bộ đếm, giữ nguyên giá trị hiện có. | Muốn chuẩn bị đồng hồ bấm giờ ở trạng thái đứng yên tại `0`, phải gọi `timerStop(t); timerWrite(t, 0);` ngay sau `timerBegin()`. |
| `void timerWrite(hw_timer_t *timer, uint64_t val)` | Ghi trực tiếp giá trị `val` (đơn vị: tick) vào bộ đếm. Dùng `timerWrite(t, 0)` để đặt về `0`. | **Chỉ ghi thanh ghi, không làm đổi trạng thái đang chạy hoặc đang dừng** (nếu đang `Stop`, phải gọi thêm `timerStart()` để đếm lại). Hàm tiện ích `timerRestart(t)` trong `3.3.12` thực chất hoàn toàn giống `timerWrite(t, 0)`. |
| `uint64_t timerRead(hw_timer_t *timer)` | Đọc số tick thô 64-bit hiện tại (`0` nếu `timer == NULL`). | Nhanh nhất (không nhân chia đổi đơn vị). Ở `1 MHz`, kết quả là `µs`; ở `10 MHz`, `10` tick = `1,0 µs`. |
| `uint64_t timerReadMicros(hw_timer_t *timer)` | Đọc thời gian quy đổi sang `µs` (`uint64_t`). | Thực hiện `ticks * 1 000 000 / freq` (cắt phần lẻ nguyên). |
| `uint64_t timerReadMillis(hw_timer_t *timer)` | Đọc thời gian quy đổi sang `ms` (`uint64_t`). | Thực hiện `ticks * 1 000 / freq` (cắt phần lẻ nguyên). |
| `double timerReadSeconds(hw_timer_t *timer)` | Đọc thời gian quy đổi sang giây (`double`). | Phù hợp để in hiển thị; tránh dùng trong vòng lặp tốc độ cao. |
| `uint32_t timerGetFrequency(hw_timer_t *timer)` | Trả về tần số đếm thực tế (Hz) đang chạy (`0` nếu `NULL`). | Dùng để kiểm tra tần số thật khi truyền số không chia hết cho `80 MHz`. |

### 3. Bảng tra cứu snippet theo nhu cầu

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Kiểm tra hết khoảng thời gian an toàn qua mốc tràn `millis()`/`micros()` | `(uint32_t)(now - lastTime) >= INTERVAL` | Biến phải là `uint32_t`; khoảng đo nhỏ hơn nửa chu kỳ tràn. | 10.3 · API snippet phép trừ không dấu |
| Lặp tác vụ định kì không chặn (nháy LED, đọc cảm biến, gửi log) | `PeriodicTimer` (`readyDrift` hoặc `readyFixed`) | Dùng được cho cả `millis()` và `micros()`. `readyFixed` đã có chặn bắn bù dồn khi trễ quá 2 chu kỳ. | 10.4 · Reusable snippet `PeriodicTimer` |
| Hẹn giờ một lần hoặc đặt timeout (đèn tự tắt, chống treo chờ phản hồi) | `OneShotTimer` (`start`, `cancel`, `expired`) | Gọi `start()` lại sẽ tự gia hạn; `expired()` chỉ trả `true` đúng một lần. | 10.4 · Reusable snippet `OneShotTimer` |
| Chạy nhiều tác vụ song song trong `loop()` + đo độ trễ lớn nhất `maxLoopUs` | `PeriodicTimer` + `OneShotTimer` + `micros()` | Chương trình hoàn chỉnh trên cả 4 board (1 LED + 1 nút nhấn, có lệnh `'b'` thử chèn `delay(150)`). | 10.4 · Ví dụ 1 (Complete example) |
| Chuẩn bị Hardware Timer đứng yên sẵn sàng tại mốc `0` hoặc nạp sẵn mốc thời gian | `timerBegin(1000000)` + `timerStop()` + `timerWrite(t, 0)` / `timerWrite(t, val)` | Khắc phục việc `timerBegin()` tự chạy ngay; tương thích cả 4 board. | 10.5 · API snippet khởi tạo đứng yên |
| Bấm giờ dừng/chạy tiếp hoặc đo tốc độ đoạn code chính xác `0,1 µs` | `HwStopwatch` (`timerBegin(10000000)` + `timerRead()`) | Bộ đếm 54/64-bit không tràn sau 71 phút; không cần phần cứng ngoài. | 10.6 · Reusable snippet `HwStopwatch` |
| Chạy đồng hồ bấm giờ qua Serial và benchmark `sinf()` vs `SINE_LUT` | `HwStopwatch` + `timerRead*()` + `timerEnd()` | Chương trình hoàn chỉnh trên cả 4 board (chỉ cần cáp USB), quản lý tài nguyên an toàn cho cả C3 (2 timer). | 10.6 · Ví dụ 2 (Complete example) |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Firmware dùng `micros()` chạy ổn ~1 giờ rồi bỗng hoạt động loạn hoặc đứng yên | Dùng `micros() >= nextTime` hoặc lưu `micros()` vào biến `int` có dấu → gãy tại mốc tràn `71,58 phút` (hoặc `35,79 phút`). | Đổi toàn bộ biến mốc thời gian sang `uint32_t` và so sánh bằng `(uint32_t)(now - lastTime) >= interval`. |
| Đã viết đúng `(uint32_t)(now - start)` với `micros()`, nhưng đo khoảng thời gian dài trên `71,58 phút` bị hụt đúng bội số `71,58 phút` | **Mất dấu chu kỳ (*wrap-around aliasing*):** bộ đếm 32-bit đã quay trọn hơn một vòng đầy `2³² µs` giữa hai lần kiểm tra (Hình `10.5`). | Dùng `millis()` cho khoảng đo dài theo mili-giây, hoặc chuyển sang `hw_timer_t` (54/64-bit) nếu cần đo liên tục trên 71 phút ở độ phân giải `µs`. |
| `timerBegin(1000)` chạy tốt trên ESP32-S3/C3 nhưng trả `NULL` trên ESP32 Classic | Classic chỉ có nguồn `APB 80 MHz`, hệ số chia tối đa `65 536` nên tần số thấp nhất là `1 221 Hz`. | Chọn `timerBegin(1000000)` (`1 MHz`) hoặc `10000000` (`10 MHz`) cho cả 4 board và đọc mili-giây bằng `timerReadMillis()`. |
| Đã gọi `timerStop()` rồi `timerWrite(t, 0)` (hoặc hàm tiện ích `timerRestart(t)`), nhưng `timerRead()` mãi bằng `0` | Ghi `0` vào thanh ghi đếm chỉ đặt giá trị về `0`, không tự chuyển trạng thái sang chạy. | Gọi thêm `timerStart(t)` sau `timerWrite(t, 0)` khi muốn bắt đầu đếm lại. |
| Vừa gọi `timerBegin()` xong chưa kịp bấm chạy mà `timerRead()` đã nhảy hàng chục microgiây | Trong `3.3.12`, `timerBegin()` tự kích hoạt và cho timer chạy ngay lập tức. | Gọi `timerStop(t); timerWrite(t, 0);` ngay sau `timerBegin()` nếu muốn chờ sự kiện rồi mới đếm. |
| Chương trình cấp phát timer thứ 3 trên ESP32-C3 SuperMini trả về `NULL` | ESP32-C3 chỉ có tổng cộng **2 hardware timer** (Classic và S3 có 4). | Giải phóng timer không còn dùng bằng `timerEnd(t); t = nullptr;` hoặc dùng chung phần mềm `PeriodicTimer` cho các nhịp chậm. |
| Gọi `delayMicroseconds()` lặp dài làm board tự reset (Watchdog) hoặc mất phản hồi Wi-Fi/USB | `delayMicroseconds()` là vòng lặp bận không nhường CPU cho Idle task nuôi Watchdog. | Chỉ dùng `delayMicroseconds()` cho khoảng cực ngắn (vài chục đến vài trăm `µs`); khoảng từ vài `ms` trở lên dùng `delay()` hoặc `millis()`. |
| Nhịp định kì bằng `millis()`/`timerRead()` vẫn bị trễ mỗi khi có tác vụ nặng trong `loop()` | Kiểm tra trong `loop()` vẫn là polling — CPU chỉ biết đến hạn khi quay lại dòng kiểm tra. | Rút gọn/tách nhỏ tác vụ nặng trong `loop()`; với yêu cầu đánh thức đúng hạn không phụ thuộc `loop()`, dùng ngắt Hardware Timer ở **Chương 11**. |

---

Bạn đã nắm trọn cách giữ nhịp bằng phần mềm lẫn cách đo đạc bằng bộ đếm phần cứng độc lập. Nhưng cả nút nhấn ở Chương 06 lẫn đồng hồ ở Chương 10 đều dừng trước cùng một cánh cửa: chừng nào CPU còn phải tự đi hỏi theo vòng lặp (*polling*), độ trễ của chương trình chính vẫn luôn quyết định tốc độ phản ứng.

Đã đến lúc đảo ngược luật chơi — để phần cứng chủ động gõ cửa CPU đúng khoảnh khắc sự kiện xảy ra:

**Chương 11 — Interrupt: khi phần cứng gọi chương trình.**
