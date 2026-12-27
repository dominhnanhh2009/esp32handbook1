# CHƯƠNG 11
# Interrupt — Khi phần cứng gọi chương trình

*Từ thăm dò liên tục sang phản ứng đúng khoảnh khắc sự kiện xảy ra*

---

Ở Chương 06, khi theo dõi một nút nhấn bằng `digitalRead()` trong `loop()`, ta đã thấy một kẽ hở quen thuộc: nếu chương trình chính đang bận chờ một tác vụ khác, một xung tín hiệu đủ ngắn có thể xuất hiện rồi biến mất trước khi `loop()` kịp quay lại hỏi. Sang Chương 10, dù bạn đã thay `delay()` bằng `millis()`, `micros()` và thậm chí một bộ **Hardware Timer** đếm độc lập ở `10 MHz`, luật chơi vẫn chưa thực sự đổi — CPU vẫn phải tự quay về dòng `if` trong `loop()` để hỏi *"đã tới hạn chưa?"*.

Chỉ cần một bước trong `loop()` kéo dài vài chục mili-giây — như ghi dữ liệu vào Flash, đọc một cảm biến phản hồi chậm, hay in một khối văn bản dài qua `Serial` — toàn bộ lịch thăm dò lập tức trượt nhịp. Với một công tắc hành trình bảo vệ máy cắt hoặc một bộ phát nhịp cần đều đặn từng mili-giây, chờ tới lượt quay lại của `loop()` là quá muộn.

![Mặt cắt bên trong một công tắc hành trình microswitch với cần gạt bánh xe, lá lò xo đồng và cặp tiếp điểm kim loại](images/11-01-microswitch.jpg)

*Hình 11.1 — Bên trong một công tắc hành trình (microswitch). Ngay khoảnh khắc cần gạt chạm vật cản, lá lò xo đồng bật lẫy đóng tiếp điểm kim loại. Sự kiện vật lý này đòi hỏi CPU phản ứng tức thì thay vì chờ vòng lặp quay tới — nhưng chính lực bật đàn hồi của lá kim loại cũng gây ra hiện tượng dội tiếp điểm (*bounce*) mà phần mềm xử lý ngắt phải đối mặt. Ảnh của Benjamin D. Esham (bdesham), [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Microswitch.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

**Ngắt (*interrupt*)** đảo ngược hoàn toàn mối quan hệ giữa CPU và thế giới bên ngoài. Thay vì chương trình liên tục đi hỏi phần cứng, ta giao cho mạch phần cứng đứng gác sẵn. Khi đúng sự kiện cần chờ xuất hiện — một cạnh điện áp trên chân GPIO hoặc một bộ Hardware Timer chạm mốc báo thức — phần cứng lập tức gõ cửa cắt ngang CPU, ép nó tạm gác công việc đang làm dở để chạy một đoạn mã đặc biệt ngắn gọn gọi là **ISR** (*Interrupt Service Routine*), rồi quay lại tiếp tục đúng dòng lệnh vừa tạm dừng.

Chương này giải thích trọn vẹn cơ chế ngắt trên ESP32, năm quy tắc an toàn bắt buộc khi viết ISR, cách dùng toàn bộ API **ngắt GPIO** và **ngắt Hardware Timer** trong Arduino-ESP32 `3.3.12`, cùng ranh giới rõ ràng để biết khi nào nên dùng ngắt và khi nào nên nhường chỗ cho polling hoặc ngoại vi chuyên dụng.

---

## 11.1. Vì sao CPU không nên tự đi hỏi mãi?

Trong thiết kế firmware trên ESP32, có ba chiến lược cơ bản để thu nhận sự kiện từ phần cứng bên ngoài hoặc theo thời gian. Hiểu đúng vị trí của từng chiến lược giúp bạn không lạm dụng ngắt ở chỗ không cần thiết, cũng không cố ép polling ở chỗ nó chắc chắn thất bại.

1. **Thăm dò (*Polling* trong `loop()`):** CPU chủ động đọc `digitalRead()`, `millis()` hoặc `timerRead()` mỗi vòng lặp. Cách này cực kỳ an toàn, không có tranh chấp dữ liệu đồng thời, dễ đọc và dễ gỡ lỗi — nhưng độ trễ phản ứng bị trói chặt vào thời gian lâu nhất của một lượt `loop()`.
2. **Ngắt phần cứng (*Interrupt*):** Phần cứng tự theo dõi chân GPIO hoặc thanh ghi so sánh của Hardware Timer. Ngay khi điều kiện khớp, CPU bị cắt ngang trong vài microgiây để chạy ISR — kể cả khi `loop()` đang bận hay đang ngủ trong `delay()`. Cách này lý tưởng cho các **sự kiện rời rạc không được bỏ lỡ** (xung ngắn, nút dừng khẩn, cạnh đồng bộ) và **nhịp định kì yêu cầu jitter thấp** (từ vài chục hertz tới vài kilohertz).
3. **Lấy mẫu liên tục và ngoại vi chuyên dụng (DMA / bộ đếm phần cứng):** Mỗi lần vào và thoát ISR đều tốn vài microgiây chi phí lưu/khôi phục ngữ cảnh CPU. Nếu tín hiệu đến quá dày — chẳng hạn chuỗi xung vài chục kilohertz tới hàng megahertz từ encoder tốc độ cao, hay hàng chục nghìn mẫu analog mỗi giây — việc bắt CPU nhảy vào ISR cho từng xung riêng lẻ sẽ nhanh chóng đốt sạch thời gian xử lý (*interrupt storm*). Lúc đó, ta giao hẳn công việc cho phần cứng tự thu theo lô vào bộ đệm như **ADC Continuous / DMA** (Chương 7.1), **I²S** (Chương 16), **RMT** (Chương 18) hoặc bộ đếm xung phần cứng **PCNT** (Chương 19).

![So sánh ba chiến lược thu nhận sự kiện trên ESP32: Polling, Interrupt và Ngoại vi phần cứng / DMA](images/11-02-polling-vs-interrupt-vs-dma.svg)

*Hình 11.2 — Ba chiến lược thu nhận sự kiện trên cùng một trục thời gian. (1) Polling bỏ lỡ xung ngắn rơi đúng vào lúc `loop()` đang bận. (2) Ngắt phần cứng cắt ngang `loop()` ngay tại cạnh xung để chạy ISR cực ngắn rồi trả CPU về chỗ cũ. (3) Khi xung quá dày đặc, ngoại vi chuyên dụng hoặc DMA thu gom độc lập rồi mới báo CPU đọc theo lô.*

| Chiến lược | Phản ứng khi `loop()` bận | Chi phí CPU khi tần suất cao | Rủi ro đồng bộ dữ liệu | Bài toán phù hợp nhất |
|---|---|---|---|---|
| **Polling (`millis()`)** | Trễ theo độ dài `loop()`, dễ lọt xung ngắn | Thấp, cố định | Không có | Nút nhấn giao diện bình thường, đèn, log khi `loop()` nhẹ (Chương 06 & 10) |
| **Interrupt (GPIO / Timer)** | **Tức thì** (vài microgiây), không phụ thuộc `loop()` | Tăng tuyến tính theo số ngắt/giây — dễ quá tải nếu > vài chục kHz | **Có** (cần `volatile`, `IRAM_ATTR`, vùng khóa) | Xung ngắn, sự kiện bất ngờ, nhịp timer chính xác, đánh thức nhẹ (Chương 11) |
| **Ngoại vi & DMA** | **Tức thì** ở tầng phần cứng, CPU không bị cắt từng xung | Rất thấp (đọc theo lô) | Quản lý theo bộ đệm | Dòng mẫu ADC tốc độ cao (Chương 7.1), audio I²S (16), chuỗi xung RMT/PCNT (18–19) |

---

## 11.2. Bên trong một cú ngắt: từ tín hiệu phần cứng đến ISR và Latency

Khi một cạnh tín hiệu đi qua chân GPIO đã đăng ký ngắt, hoặc bộ đếm của Hardware Timer chạm giá trị báo thức `alarm_value`, mạch phần cứng không thể "chen thẳng" vào giữa hai lệnh C++ như phép màu. Quá trình diễn ra theo bốn bước nối tiếp rất cụ thể bên trong lõi CPU:

1. **Bật cờ ngắt phần cứng:** Ngoại vi (GPIO hoặc GPTimer) đặt bit trạng thái ngắt tương ứng và gửi yêu cầu tới bộ điều khiển ngắt (*Interrupt Controller*) của lõi CPU.
2. **Tạm dừng và lưu ngữ cảnh (*Context Save*):** CPU hoàn tất lệnh máy đang dở, tự động cất địa chỉ lệnh kế tiếp cùng các thanh ghi đang làm việc của `loopTask` lên ngăn xếp ngắt.
3. **Nhảy vào hàm phục vụ ngắt (ISR):** Bộ điều phối ngắt của ESP-IDF xóa cờ trạng thái (với ngắt cạnh/timer) rồi gọi đúng hàm ISR bạn đã đăng ký.
4. **Khôi phục ngữ cảnh (*Context Restore*):** Khi ISR kết thúc (`return`), CPU nạp lại toàn bộ thanh ghi cũ và quay về thực thi tiếp dòng lệnh đang dở trong `loop()` như thể chưa từng bị gián đoạn.

Toàn bộ khoảng thời gian tính từ khoảnh khắc sự kiện vật lý xuất hiện trên phần cứng ($t_0$) cho tới khi **lệnh đầu tiên trong thân ISR của bạn thực sự bắt đầu chạy** gọi là **Interrupt Latency** (độ trễ ngắt). Trên ESP32 chạy ở tần số mặc định (`240 MHz` trên Classic/S3, `160 MHz` trên C3), độ trễ này thường chỉ vào khoảng vài microgiây khi CPU rảnh.

Tuy nhiên, độ trễ đó **không phải hằng số tuyệt đối**. Ở lần ngắt thứ nhất, CPU có thể rảnh và nhảy vào ISR sau `~1,5 µs`. Ở lần ngắt thứ hai, đúng lúc $t_0$ xảy ra, CPU lại đang phục vụ một ngắt khác ưu tiên cao hơn, đang nằm trong một vùng khóa tắt ngắt tạm thời, hoặc phải chờ nạp lệnh từ SPI Flash do *cache miss* — khiến ISR chạy trễ hơn vài microgiây. Hiệu giữa độ trễ lớn nhất và nhỏ nhất (**$\text{Jitter} = L_{\max} - L_{\min}$**) chính là **độ rung pha (*jitter*)**.

![Diễn tiến một cú ngắt phần cứng, Interrupt Latency và nguyên nhân gây Jitter](images/11-03-isr-timeline-latency-jitter.svg)

*Hình 11.3 — (A) Diễn tiến của một cú ngắt từ mốc phần cứng $t_0$ qua bước lưu ngữ cảnh, thân ISR và khôi phục về đúng dòng lệnh đang dở trong `loopTask`. (B) Khi bị một ngắt khác, vùng khóa hoặc lỗi trượt cache cản đường, thời điểm bắt đầu ISR dịch chậm lại — tạo ra jitter.*

> [!NOTE]
> **ISR không phải là một `task` thông thường.** Trên ESP32 chạy FreeRTOS, chương trình `loop()` của bạn thực thi trong một **tác vụ (*task*)** bình thường (`loopTask`) do bộ lập lịch (*scheduler*) quản lý. Ngược lại, **ISR chạy trong ngữ cảnh ngắt (*interrupt context*) của riêng phần cứng CPU**: nó không có cấu trúc quản lý task, dùng một ngăn xếp ngắt (*ISR stack*) nhỏ riêng biệt, **không thể đi ngủ (`Blocked`)** để chờ thời gian hay chờ khóa, và luôn có quyền cắt ngang mọi task thường bất kể độ ưu tiên. Khái niệm **task**, bộ lập lịch (*scheduler*) và cách nhiều task vận hành song song trên ESP32 sẽ được trình bày đầy đủ ở **Chương 22 — Task, scheduler và CPU core**.

### Lõi CPU nào sẽ chạy ISR trên bốn board mục tiêu?

Trong mã nguồn `ESP-IDF 5.5.5` (`gpio.c` và `gptimer.c`), dịch vụ ngắt GPIO (`gpio_install_isr_service()`) và ngắt Hardware Timer (`esp_intr_alloc_intrstatus()`) gắn ngắt lên **chính lõi CPU đang thực thi lời gọi đăng ký** (`attachInterrupt()` hoặc `timerAttachInterrupt()`). Vì hàm `setup()` của Arduino-ESP32 chạy trên lõi được cấu hình bởi `ARDUINO_RUNNING_CORE`, cách phân bổ lõi trên bốn board mục tiêu như sau:

| Board mục tiêu | Kiến trúc & số lõi | Lõi chạy `setup()`/`loop()` và ISR đăng ký trong `setup()` | Lưu ý vận hành thực tế |
|---|---|---|---|
| **ESP32 Classic 30P** | 2 lõi Xtensa LX6 (`240 MHz`) | **Core 1** | Tách biệt khỏi ngăn xếp Wi-Fi/BT chạy trên **Core 0** → jitter thấp hơn rõ rệt khi bật mạng. Tuy vậy vẫn là hệ hai lõi, nên **không** dùng `noInterrupts()` để bảo vệ dữ liệu dùng chung. |
| **ESP32-S3 DevKit N16R8** & **S3 SuperMini N4R2** | 2 lõi Xtensa LX7 (`240 MHz`) | **Core 1** | Tương tự Classic: `setup()`, `loop()` và ISR mặc định cùng chạy Core 1, tách khỏi tác vụ radio trên Core 0. |
| **ESP32-C3 SuperMini** | 1 lõi RISC-V (`160 MHz`) | **Core 0** (duy nhất) | Mọi tác vụ hệ thống (Wi-Fi, USB Serial/JTAG, FreeRTOS, `loop()`) và ISR đều chia sẻ chung 1 lõi → giữ thân ISR càng ngắn càng tốt và đặc biệt cẩn thận với vùng khóa. |

---

## 11.3. Năm quy tắc sinh tử khi viết ISR trên ESP32

Một chương trình có ngắt thường chạy rất mượt trên bàn thí nghiệm suốt năm phút đầu, rồi đột ngột **treo cứng hoặc in ra `Guru Meditation Error` và tự reset** ngay khi bạn thêm Wi-Fi hay lưu cài đặt vào Flash. Phần lớn những cú crash ấy đều vi phạm một trong năm quy tắc dưới đây.

### Quy tắc 1 — Giữ ISR cực ngắn: chỉ "chụp và báo", đẩy việc nặng về `loop()`

Khi ISR đang chạy, mọi tác vụ thông thường (kể cả `loop()`, FreeRTOS scheduler và các ngắt cùng hoặc thấp ưu tiên hơn trên lõi đó) đều bị chặn lại. Một ISR chuẩn kỹ sư thường chỉ làm đúng 2–3 việc trong vài microgiây:

- Chụp ngay thông tin nhạy thời gian (dấu thời gian `micros()`, mức chân `digitalRead()`, hoặc tăng biến đếm).
- Dựng một cờ báo hiệu hoặc cập nhật cấu trúc dữ liệu chia sẻ.
- Thoát ngay để `loop()` lo phần tính toán phức tạp, định dạng chuỗi, in `Serial` hay gọi các ngoại vi chậm. Mô hình này gọi là **xử lý trì hoãn (*deferred processing*)**.

### Quy tắc 2 — Gắn `IRAM_ATTR` lên hàm ISR

ESP32 lưu phần lớn mã chương trình trong chip **SPI Flash ngoài** và đọc lên chạy dần thông qua **Flash Cache** (như bạn đã học ở Chương 04). Khi hệ thống thực hiện một thao tác xóa hoặc ghi vào Flash (chẳng hạn lưu dữ liệu vào NVS/`Preferences` ở Chương 34 hoặc cập nhật OTA ở Chương 35), ESP32 buộc phải **tạm tắt Flash Cache** trong khoảnh khắc ghi.

Nếu đúng lúc Flash Cache đang tắt mà một ngắt phần cứng (chạy ở chế độ an toàn cache) bắn vào một hàm ISR nằm trong Flash, CPU không đọc được lệnh máy và lập tức báo lỗi chết máy:

`Guru Meditation Error: Core 1 panic'ed (Cache disabled but cached memory region accessed)`

Ngay cả khi bạn chưa đụng tới ghi Flash, nếu mã ISR nằm trong Flash và bị đẩy khỏi cache, CPU phải chờ nạp lại từ bus SPI — làm tăng vọt *latency* và *jitter*. Để mã máy của ISR luôn nằm thường trực trong SRAM lệnh nội bộ (**IRAM**), hãy luôn gắn thuộc tính **`IRAM_ATTR`** ngay trước tên hàm ISR:

```cpp
void IRAM_ATTR onButtonEdge() {
  // Mã máy của hàm này được nạp sẵn trong IRAM nội bộ, không phụ thuộc Flash Cache
}
```

> [!NOTE]
> **`IRAM_ATTR` và `ARDUINO_ISR_ATTR` trong `arduino-esp32 3.3.12`:** Trong mã nguồn `esp32-hal.h`, bạn có thể bắt gặp macro `ARDUINO_ISR_ATTR`. Ở cấu hình biên dịch mặc định (`CONFIG_ARDUINO_ISR_IRAM = n`), `ARDUINO_ISR_ATTR` khai triển thành rỗng (chỉ đổi thành `IRAM_ATTR` khi người dùng tự bật cờ build đặc biệt), trong khi lớp bọc ngắt timer (`timerFnWrapper` ở `esp32-hal-timer.c`) và bộ điều phối GPIO (`gpio_intr_service`) lại đặt cứng trong IRAM. Vì vậy, viết trực tiếp **`IRAM_ATTR`** lên các hàm ISR cực ngắn của riêng bạn là thực hành an toàn và nhất quán nhất trên cả bốn board. Đừng gắn `IRAM_ATTR` bừa bãi lên hàm thường hay hàm lớn — dung lượng IRAM nội bộ rất hữu hạn (Chương 04).

### Quy tắc 3 — Biết rõ hàm nào bị cấm và hàm nào dùng được trong ISR

Mọi lời gọi bên trong ISR đều phải nằm trong vùng an toàn, không được chặn chờ (*blocking*), không được cấp phát bộ nhớ động và không được gọi vào các cơ chế khóa của FreeRTOS dành cho task thông thường.

> [!CAUTION]
> **Counterexample — Đừng bao giờ viết ISR như thế này!** Đoạn mã dưới đây minh họa bốn sai lầm phổ biến nhất khiến ESP32 báo `Guru Meditation Error`, kích hoạt `Interrupt wdt timeout` hoặc hỏng heap ngay lập tức.

```cpp
// COUNTEREXAMPLE — MÃ LỖI ĐỂ NHẬN DIỆN, KHÔNG CHÉP VÀO DỰ ÁN!
void IRAM_ATTR badIsr() {
  Serial.println("Nut da nhan!"); // LỖI 1: Serial dùng bộ đệm, khóa và nằm trong Flash
  delay(50);                      // LỖI 2: delay() gọi vTaskDelay() — cấm tuyệt đối trong ISR!
  String msg = "Event";           // LỖI 3: cấp phát heap (malloc/new) không an toàn trong ISR
  // dacWrite(25, 128);           // LỖI 4: esp32-hal-dac.c gọi periman không IRAM-safe
}
```

Bảng dưới đây phân tách rạch ròi những gì bạn **nên** và **tuyệt đối không** gọi bên trong ISR trên Arduino-ESP32 `3.3.12`:

| Dùng được trong ISR (khi giữ thân ISR cực ngắn) | Cấm tuyệt đối trong ISR |
|---|---|
| Đọc/ghi biến toàn cục hoặc biến qua con trỏ `void *arg` nằm trong RAM nội | `delay()` (gọi `vTaskDelay()` — crash ngay) |
| `micros()`, `millis()` (đọc trực tiếp `esp_timer_get_time()` trong IRAM) | `Serial.print()` / `Serial.println()` / `Serial.printf()` |
| `digitalRead()`, `digitalWrite()` (lưu ý: không dùng với `RGB_BUILTIN` qua RMT) | `malloc()`, `calloc()`, `free()`, `new`, `delete`, đối tượng `String` |
| `timerRead()`, `timerWrite()`, `timerStart()`, `timerStop()`, `timerAlarm()` | `Wire` (I²C), `SPI`, `analogRead()`, `dacWrite()`, `WiFi`, `Preferences` |
| `disableInterrupt(pin)` (chỉ ghi thanh ghi tắt ngắt chân) | `delayMicroseconds()` kéo dài (giữ CPU quá lâu → Interrupt Watchdog) |
| `portENTER_CRITICAL_ISR(&mux)` / `portEXIT_CRITICAL_ISR(&mux)` | `portENTER_CRITICAL(&mux)` (bản dành cho task) hoặc khóa mutex FreeRTOS |

### Quy tắc 4 — Đánh dấu biến dùng chung bằng `volatile`

Giả sử bạn có một biến cờ `bool buttonPressed = false;` được ISR đặt thành `true`, còn `loop()` kiểm tra liên tục `while (!buttonPressed) { ... }`. Ở góc nhìn của trình biên dịch C++ khi tối ưu hóa mã máy, hàm `loop()` không hề gọi ISR và không có dòng nào bên trong vòng `while` sửa biến `buttonPressed`. Trình biên dịch hoàn toàn có quyền đọc `buttonPressed` đúng **một lần duy nhất** vào thanh ghi CPU, rồi kiểm tra mãi giá trị cũ trong thanh ghi đó — khiến `loop()` treo vĩnh viễn dù ISR đã đổi biến trong RAM thành `true`!

Từ khóa **`volatile`** thông báo cho trình biên dịch: *"giá trị ở ô nhớ này có thể bị thay đổi bất ngờ từ bên ngoài luồng lệnh hiện tại (như ISR hoặc phần cứng) — mỗi lần đọc hoặc ghi, bắt buộc phải truy cập trực tiếp RAM, không được cache trong thanh ghi hay tối ưu bỏ đi."*

```cpp
volatile bool buttonPressed = false;
```

### Quy tắc 5 — `volatile` là cần, nhưng CHƯA ĐỦ: dùng `portMUX_TYPE` cho nhiều biến và thao tác đọc-xóa

Nhiều lập trình viên C++ mới bước sang nhúng tin rằng chỉ cần thêm `volatile` là đã an toàn tuyệt đối giữa ISR và `loop()`. Trên thực tế, `volatile` **chỉ tắt tối ưu hóa của trình biên dịch**, nó **không làm một chuỗi nhiều thao tác trở thành nguyên tử (*atomic*)**.

Hãy xem hai lỗi âm thầm rất dễ gặp khi chỉ dùng `volatile`:

1. **Mất xung khi đọc-rồi-xóa (*read-then-clear race*):** Trong `loop()`, bạn viết hai dòng: `uint32_t n = pulseCount;` rồi `pulseCount = 0;`. Giả sử `pulseCount` đang là `5`. `loop()` vừa đọc được `n = 5`, thì đúng khoảnh khắc giữa hai dòng lệnh, ISR cắt ngang và tăng `pulseCount` lên `6`. Ngay khi ISR thoát ra, `loop()` chạy tiếp dòng `pulseCount = 0;` — **xung thứ 6 biến mất không dấu vết!**
2. **Đọc rách cấu trúc nhiều trường (*torn read*):** ISR cập nhật cùng lúc hai biến `pulseCount` và `lastEdgeUs`. Nếu `loop()` đọc `pulseCount` trước khi ISR bắn, rồi đọc `lastEdgeUs` sau khi ISR bắn, cặp dữ liệu bạn nhận được là sự chắp vá sai lệch giữa hai sự kiện khác nhau.

Ở thế giới Arduino AVR 8-bit một lõi, người ta thường bọc đoạn đọc bằng `noInterrupts()` và `interrupts()`. **Trên ESP32, cách đó là một cái bẫy.** Trong `Arduino.h` của `3.3.12`, `noInterrupts()` chỉ tắt ngắt trên **lõi hiện tại** (`portDISABLE_INTERRUPTS()`), hoàn toàn không ngăn được lõi kia trên ESP32 Classic hoặc ESP32-S3 (hai lõi) truy cập cùng dữ liệu — và chính mã nguồn `Arduino.h` cũng ghi thẳng lời cảnh báo rằng tắt ngắt kiểu AVR dễ gây Watchdog Timeout trên FreeRTOS.

Giải pháp chuẩn mực, ngắn gọn và có sẵn ngay trong `#include <Arduino.h>` (chưa cần đụng tới task, mutex hay queue của FreeRTOS ở Chương 23–24) là **vùng tới hạn siêu ngắn bằng `portMUX_TYPE`**:

![So sánh bộ nhớ IRAM với Flash và cơ chế vùng khóa portMUX_TYPE giữa ISR với loop()](images/11-04-isr-memory-and-portmux.svg)

*Hình 11.4 — (A) Vì sao hàm ISR cần đặt trong IRAM nội bộ để tránh cache miss và lỗi crash khi Flash Cache bị tắt. (B) Vì sao `volatile` đơn lẻ vẫn gây mất xung khi đọc-rồi-xóa, và cách cặp macro `portENTER_CRITICAL_ISR` / `portENTER_CRITICAL` với `portMUX_TYPE` đồng bộ an toàn trên cả ESP32 hai lõi (Classic, S3) lẫn một lõi (C3).*

#### API snippet — Mẫu đồng bộ chuẩn ISR ↔ `loop()` bằng `portMUX_TYPE`

Khai báo biến chia sẻ và khóa ở phạm vi toàn cục (hoặc thành viên `struct` toàn cục):

```cpp
#include <Arduino.h>

struct EventState {
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  volatile uint32_t count = 0;
  volatile uint32_t lastUs = 0;
};

EventState sharedEvent;

void IRAM_ATTR onHardwareEvent(void *arg) {
  auto *ev = static_cast<EventState *>(arg);
  const uint32_t nowUs = micros();

  portENTER_CRITICAL_ISR(&ev->mux);
  ev->count = ev->count + 1U;
  ev->lastUs = nowUs;
  portEXIT_CRITICAL_ISR(&ev->mux);
}

// Gọi trong loop() để lấy bản sao nhất quán và xóa bộ đếm mà không mất xung
void readAndClearEvent(EventState &ev, uint32_t &outCount, uint32_t &outLastUs) {
  portENTER_CRITICAL(&ev.mux);
  outCount = ev.count;
  outLastUs = ev.lastUs;
  ev.count = 0;
  portEXIT_CRITICAL(&ev.mux);
}
```

Để dùng cặp macro này mà không gặp lỗi âm thầm, hãy nhớ đúng bốn điểm sau:

- **Dùng đúng bản có/không có hậu tố `_ISR`:** Trong **ISR**, luôn dùng `portENTER_CRITICAL_ISR` / `portEXIT_CRITICAL_ISR`. Trong **`loop()`**, dùng `portENTER_CRITICAL` / `portEXIT_CRITICAL`.
- **Vì sao viết `ev->count = ev->count + 1U` thay vì `ev->count++`?** Về mặt thực thi bên trong vùng khóa `portMUX`, `a++` và `a = a + 1` sinh ra mã máy giống hệt nhau và **an toàn như nhau 100%**. Ta viết dạng tường minh `a = a + 1U` (giống mẫu chính thức `RepeatTimer.ino` của Arduino-ESP32 `3.3.12`) chỉ để tránh cảnh báo `deprecated` (`-Wvolatile`) của chuẩn C++20 trở lên khi dùng toán tử `++`/`+=` lên biến `volatile`.
- **`portENTER_CRITICAL` làm gì bên dưới — và phân biệt *giữ khóa lâu* với *ISR chạy lâu*:**
  - Khi gọi `portENTER_CRITICAL(&mux)`, CPU **tạm tắt ngắt trên chính lõi hiện tại**, đồng thời trên chip 2 lõi (Classic/S3) nó chiếm một **spinlock** (vòng lặp `while` bằng lệnh phần cứng liên tục hỏi xem lõi kia đã nhả khóa chưa; trên C3 một lõi thì phần spinlock tự triệt tiêu, chỉ còn bước tắt ngắt).
  - Bởi vậy, dù **bản thân ISR chạy lâu** (thực tế ngay cả `1 ms` trong ISR đã là quá đáng vì nó đóng băng `loop()` và làm mất xung mới) hay **ISR rất ngắn nhưng `loop()` giữ khóa `portENTER_CRITICAL` lâu** (vẫn bịt kín ngắt trên lõi đó, làm phình jitter, mất xung và có thể kéo một ISR trên lõi kia đứng `while` chờ spinlock theo), cả hai đều gây tổn hại trực tiếp tới thời gian thực (Hình 11.5). Luôn chép dữ liệu ra biến cục bộ rồi gọi `portEXIT_CRITICAL` trong dưới `1 µs`, **trước khi** in `Serial` hoặc tính toán.
- **Lưới an toàn cuối cùng — Interrupt Watchdog:** Trên ESP32, FreeRTOS chạy ngầm như một "hệ điều hành nền" luôn đi cùng chương trình Arduino: cứ mỗi `1 ms`, ngắt tick hệ thống bắn lên để bộ lập lịch điều phối tác vụ (*preemption*) và đồng thời reset **Interrupt Watchdog** *(khác với Task Watchdog nuôi bởi Idle task mà bạn gặp ở Chương 10)*. Nếu một đoạn mã giữ vùng khóa tắt ngắt hoặc mắc kẹt trong ISR quá lâu khiến ngắt tick không thể chạy (vượt ngưỡng mặc định ~`300 ms`), Interrupt Watchdog sẽ lập tức cắt cầu chì và reset board — nên không ai có thể giữ khóa vô hạn được. Chi tiết sâu hơn về bộ lập lịch FreeRTOS, đồng bộ đa task và các loại Watchdog sẽ được trình bày đầy đủ ở **Chương 22, Chương 23 và Chương 37**.

![Hậu quả khi giữ vùng khóa portENTER_CRITICAL quá lâu so với khóa siêu ngắn dưới 1 microgiây](images/11-05-critical-section-too-long.svg)

*Hình 11.5 — (A) Giữ vùng khóa `portENTER_CRITICAL` lâu (như in `Serial` bên trong khóa) làm bịt kín ngắt cục bộ, gây mất xung, kẹt spinlock trên lõi kia và dễ kích hoạt Interrupt Watchdog reset. (B) Cách viết đúng: khóa dưới `1 µs` chỉ để chép bản sao cục bộ, mở khóa ngay rồi mới in log.*

---

## 11.4. Ngắt GPIO: chọn chế độ kích hoạt và xử lý chống dội

### Phần cứng ngắt GPIO trên bốn board mục tiêu

Khác với Arduino Uno chỉ cho phép gắn ngắt ngoài trên hai chân D2 và D3, **mọi chân GPIO hợp lệ trên ESP32 Classic, ESP32-S3 và ESP32-C3 đều hỗ trợ ngắt phần cứng** (`EXTERNAL_NUM_INTERRUPTS = SOC_GPIO_PIN_COUNT`). Macro chuẩn Arduino `digitalPinToInterrupt(pin)` (trong `Arduino.h`) trên ESP32 đơn giản trả về chính số `pin` nếu chân hợp lệ, hoặc `NOT_AN_INTERRUPT` (`-1`) nếu sai số chân.

Khi nối mạch thực tế, chỉ cần chú ý hai đặc thù phần cứng đã khóa từ **Chương 02** và **Chương 06**:

- **Các chân chỉ-vào (*input-only*) `GPIO34, 35, 36, 39` trên ESP32 Classic:** Vẫn gắn ngắt GPIO bình thường, **nhưng không có điện trở kéo nội** (`INPUT_PULLUP` / `INPUT_PULLDOWN` không có tác dụng trên 4 chân này). Nếu nối nút nhấn hay cảm biến open-drain vào các chân này, bắt buộc phải mắc điện trở pull-up `10 kΩ` bên ngoài lên `3,3 V`.
- **Cụm chân an toàn thống nhất của sách** (tránh toàn bộ strapping pin, Flash, PSRAM và native USB — xem hồ sơ pinout và `platformio.ini` tương ứng từng board ở **Chương 02**):

| Board mục tiêu | `LED_PIN` | `BTN_PIN` (nút nhấn `INPUT_PULLUP`) | `PULSE_PIN` (chân xuất xung Ví dụ 2) |
|---|---|---|---|
| **ESP32 Classic 30P** | `GPIO23` | `GPIO18` | `GPIO19` |
| **ESP32-S3 DevKit N16R8** | `GPIO4` | `GPIO5` | `GPIO6` |
| **ESP32-S3 SuperMini N4R2** | `GPIO4` | `GPIO5` | `GPIO6` |
| **ESP32-C3 SuperMini** | `GPIO3` | `GPIO10` | `GPIO4` |

### Bảy chế độ kích hoạt ngắt GPIO

Trong `esp32-hal-gpio.h` (`arduino-esp32 3.3.12`), tham số `mode` của `attachInterrupt()` chấp nhận bảy chế độ hoạt động (ngoài hằng `DISABLED = 0x00`), chia thành hai nhóm bản chất rất khác nhau:

- **Kích hoạt theo cạnh (*Edge-triggered* — lựa chọn mặc định cho đa số bài toán):**
  - `RISING` (`0x01`): bắn ISR **đúng 1 lần** khi tín hiệu chuyển từ `LOW` lên `HIGH`.
  - `FALLING` (`0x02`): bắn ISR **đúng 1 lần** khi tín hiệu chuyển từ `HIGH` xuống `LOW` (phổ biến nhất cho nút nhấn active LOW dùng `INPUT_PULLUP`).
  - `CHANGE` (`0x03`): bắn ISR ở **cả hai cạnh** lên và xuống (dùng khi đo độ rộng xung, bắt cả nhấn lẫn nhả, hoặc đọc encoder tốc độ chậm).
- **Kích hoạt theo mức (*Level-triggered* — chỉ dùng trong tình huống đặc thù):**
  - `ONLOW` (`0x04`): bắn ISR **liên tục chừng nào chân còn ở mức `LOW`**.
  - `ONHIGH` (`0x05`): bắn ISR **liên tục chừng nào chân còn ở mức `HIGH`**.
  - `ONLOW_WE` (`0x0C`) và `ONHIGH_WE` (`0x0D`): hoạt động giống `ONLOW` / `ONHIGH` nhưng tự gọi thêm `gpio_wakeup_enable()` để đánh thức chip khỏi chế độ **light-sleep** (phần cứng ESP32 chỉ hỗ trợ đánh thức GPIO theo mức, không hỗ trợ đánh thức theo cạnh — chi tiết sẽ học ở **Chương 36**).

![So sánh thời điểm kích hoạt của các chế độ ngắt GPIO theo cạnh và theo mức](images/11-06-gpio-interrupt-modes.svg)

*Hình 11.6 — Cùng một dạng sóng đầu vào nhưng hành vi hoàn toàn khác nhau giữa ngắt cạnh (`RISING`, `FALLING`, `CHANGE`) và ngắt mức (`ONLOW`, `ONHIGH`). Ngắt mức bắn lại liên tiếp không ngừng chừng nào mức logic chưa đổi.*

#### Giới hạn cờ trạng thái 1-bit của phần cứng GPIO

Trong `ESP-IDF 5.5.5` (`gpio.c`), mỗi chân GPIO chỉ có đúng **1 bit cờ trạng thái ngắt** (*pending bit*) trong thanh ghi phần cứng. Với ngắt theo cạnh, driver xóa bit này về `0` **ngay trước khi vào thân ISR** (`isr_clr_on_entry_mask`). Điều đó tạo ra hai hệ quả rất cụ thể (Hình 11.7):

- Nếu có **đúng 1 cạnh mới** đến trong lúc ISR #1 đang chạy, cờ 1-bit bật `0 → 1`; ngay khi ISR #1 thoát ra, phần cứng lập tức gọi thêm ISR #2 — **không mất sự kiện**.
- Nhưng nếu có **từ 2 cạnh trở lên** đến dồn dập trước khi ISR #1 kịp thoát (hoặc khi ngắt đang bị che bởi một vùng khóa quá dài), cờ 1-bit đã bão hòa ở mức `1` nên **không thể đếm thêm được** — mọi cạnh dư đều bị gộp thành một lần gọi duy nhất và **mất vĩnh viễn**. Đây là lý do trực tiếp về mặt phần cứng buộc bạn phải giữ ISR ngắn hơn khoảng cách tối thiểu giữa hai xung (và chuyển sang bộ đếm phần cứng PCNT ở Chương 19 khi gặp xung tần số cao).

![Giới hạn cờ trạng thái ngắt 1-bit của phần cứng GPIO khi có nhiều cạnh đến lúc ISR chưa thoát](images/11-07-gpio-1bit-pending-flag.svg)

*Hình 11.7 — Cờ trạng thái ngắt 1-bit của phần cứng GPIO. (A) Một cạnh đến chồng lúc ISR #1 đang chạy được chốt lại và phục vụ ngay sau đó. (B) Khi hai hay nhiều cạnh đến trước khi ISR #1 thoát, bit cờ đã ở mức `1` không thể đếm dồn nên các cạnh dư bị mất.*

> [!WARNING]
> **Ưu tiên ngắt theo cạnh — và tránh bẫy bão ngắt (*Interrupt Storm*) với `ONLOW`/`ONHIGH`:**
> Trong đa số bài toán thực tế (kể cả khi nhận chân báo ngắt `INT` từ một IC cảm biến/mở rộng chân đơn lẻ), **ngắt theo cạnh (`FALLING` hoặc `RISING`) đã đủ dùng và an toàn nhất**; nếu lo có sự kiện mới đến chồng lúc đang đọc IC, chỉ cần lặp `while (digitalRead(INT_PIN) == LOW)` trong `loop()` để xử lý hết trước khi rời đi.
> Ngược lại, nếu dùng `ONLOW`/`ONHIGH` (vốn chủ yếu chỉ cần cho đánh thức light-sleep `_WE` ở Chương 36 hoặc đường `INT` open-drain dùng chung kiểu wired-AND giữa nhiều IC), ngay khi chân giữ mức kích hoạt, ISR thoát ra sẽ bị gọi lại **hàng trăm nghìn lần mỗi giây** → chiếm 100% CPU và kích hoạt **Interrupt Watchdog reset**! Khi bắt buộc dùng ngắt mức, bạn **phải gọi `disableInterrupt(pin)` ngay bên trong ISR**, xử lý xong trong `loop()`, rồi mới gọi `enableInterrupt(pin)` lại từ `loop()`.

### Bộ API ngắt GPIO trong `arduino-esp32 3.3.12`

Để giảm số hàm phải nhớ và viết firmware gọn sạch (tránh rải biến toàn cục), **chiến lược chuẩn khuyến nghị của chương này là luôn dùng `attachInterruptArg()`** làm hàm đăng ký chính, truyền thẳng con trỏ tới biến hoặc `struct` chứa trạng thái của chân. Toàn bộ các hàm dưới đây đều nằm sẵn trong `#include <Arduino.h>` (`esp32-hal-gpio.h`) và đều **non-blocking**:

```cpp
// 1. Hàm đăng ký chính (khuyến nghị): gắn ISR kèm con trỏ dữ liệu (tránh nullptr!)
void attachInterruptArg(uint8_t pin, void (*userFunc)(void *), void *arg, int mode);

// 2. Gỡ bỏ hoàn toàn ISR và tắt ngắt của chân
void detachInterrupt(uint8_t pin);

// 3. Tạm tắt / bật lại ngắt của chân mà KHÔNG gỡ hàm ISR đã đăng ký
void disableInterrupt(uint8_t pin); // Nhẹ (chỉ ghi thanh ghi), gọi được trong ISR
void enableInterrupt(uint8_t pin);  // Dùng spinlock nội bộ -> chỉ gọi trong setup()/loop()

// 4. Macro tương thích Arduino chuẩn (trên ESP32 trả về chính pin nếu hợp lệ, -1 nếu sai)
digitalPinToInterrupt(pin)

// Hàm tiện ích rút gọn khi viết ISR không nhận tham số (void IRAM_ATTR isr()):
void attachInterrupt(uint8_t pin, void (*userFunc)(void), int mode);
```

Ba chi tiết thực thi quan trọng đối chiếu trực tiếp từ `esp32-hal-gpio.c` (`3.3.12`):

1. **Luôn gọi `pinMode()` trước `attachInterruptArg()`:** Hàm gắn ngắt tự bật mạch nhận đầu vào (`gpio_hal_input_enable`), **nhưng không bật điện trở kéo pull-up hay pull-down**. Nếu gắn ngắt trước khi đặt `INPUT_PULLUP`, chân đang thả nổi (Hi-Z) có thể tạo hàng loạt ngắt nhiễu ngay lập tức.
2. **Bẫy `arg == nullptr` ở `attachInterruptArg()`:** Wrapper `__onPinInterrupt()` trong `esp32-hal-gpio.c` kiểm tra `if (isr->arg)` rồi mới gọi `((voidFuncPtrArg)isr->fn)(isr->arg)`; nếu bạn truyền `arg = nullptr`, nó nhảy sang nhánh `else` gọi `isr->fn()` **không truyền tham số** — khiến con trỏ `arg` bên trong hàm `void (*)(void *)` chứa giá trị rác còn sót trong thanh ghi chứ **không phải `nullptr`**! Vì vậy:
   - Khi dùng `attachInterruptArg()`, **luôn truyền một con trỏ hợp lệ khác `nullptr`** (ví dụ `&btn`, `&flag` hoặc `this`).
   - Nếu thật sự muốn viết hàm không tham số `void IRAM_ATTR onEdge()`, hãy dùng **hàm tiện ích rút gọn** `attachInterrupt(pin, onEdge, mode)` thay vì truyền `nullptr` vào `attachInterruptArg()`.
3. **Không cần `FunctionalInterrupt.h` (`std::function`/lambda):** Arduino-ESP32 có cung cấp thêm một overload `attachInterrupt` nhận `std::function<void(void)>` (trong `FunctionalInterrupt.h`), nhưng lớp bọc đó cấp phát động trên heap (`new InterruptArgStructure`) và làm khó việc kiểm soát mã trong IRAM. Với firmware nhúng ổn định, hàm thường / hàm `static` kết hợp `attachInterruptArg()` gọn, không tốn heap và kiểm soát hoàn toàn `IRAM_ATTR`.

### Chống dội nút nhấn (Debounce) khi dùng ngắt

Như ta đã nhìn thấy tận mắt bên trong công tắc ở Hình 11.1, khi tiếp điểm cơ học đóng xuống, lá kim loại bật nảy nhiều lần trong khoảng `5–15 ms` trước khi nằm yên. Nếu bạn gắn trực tiếp nút nhấn vào `attachInterruptArg(BTN_PIN, onPress, &state, FALLING)`, **một cú nhấn tay duy nhất có thể kích hoạt ISR từ 3 đến 8 lần liên tiếp!**

Trong thực tế có hai chiến lược chống dội gọn gàng khi dùng ngắt, mỗi cách có đánh đổi rõ ràng (Hình 11.8):

![So sánh hai chiến lược chống dội nút nhấn với ngắt FALLING: khóa biên 50 ms trong ISR và lấy mẫu 2 điểm 30 ms trong loop()](images/11-08-gpio-debounce-two-methods.svg)

*Hình 11.8 — Hai chiến lược chống dội nút nhấn với ngắt `FALLING`. Cách 1 (khóa biên `50 ms` trong ISR) bắt ngay cạnh đầu và chống chịu `loop()` bị kẹt, nhưng dễ dính gai nhiễu đơn. Cách 2 (lấy mẫu 2 điểm cách nhau `30 ms`) lọc được gai đơn lẻ, nhưng để lộ hai nhược điểm: dễ mất nhấn nếu `loop()` đến quá trễ, và có thể bị đánh lừa nếu hai gai nhiễu rơi đúng 2 mốc lấy mẫu dù tín hiệu đã lên `HIGH` ở giữa.*

- **Cách 1 — Khóa biên thời gian (*Lockout / Blanking `50 ms`*) ngay trong ISR bằng `micros()`:**
  Ngay khi cạnh `FALLING` đầu tiên tới, ISR ghi nhận cú nhấn và lưu `lastAcceptedUs = nowUs`. Mọi cạnh dội đến sau trong vòng `50 000 µs` (`50 ms`) đều bị bỏ qua bằng phép trừ không dấu `(uint32_t)(nowUs - lastAcceptedUs) < lockoutUs` (Chương 10).
  - *Ưu điểm:* phản ứng tức thì ngay ở cạnh đầu tiên; bắt trọn mọi cú nhấn kể cả khi `loop()` đang bị kẹt vài trăm mili-giây.
  - *Nhược điểm:* nếu dây nút nhấn dài và bị dính một **gai nhiễu âm đơn lẻ cực ngắn** (vài chục microgiây) do động cơ/rơ-le gần đó, cạnh đầu tiên của gai nhiễu vẫn bị tính là một lần nhấn.
- **Cách 2 — Lấy mẫu 2 điểm cách nhau `30 ms` (cờ ISR tại $t_0$ + đọc `digitalRead()` trong `loop()` tại $t_0 + 30\text{ ms}$):**
  ISR chỉ làm đúng 1 dòng dựng cờ (`*flag = true;`). Khi `loop()` thấy cờ đó, nó hẹn `30 ms` (tư duy `OneShotTimer` ở mục `10.4`) rồi gọi `digitalRead(BTN_PIN)`: chỉ khi chân **vẫn đang là `LOW`**, cú nhấn mới được xác nhận.
  - *Ưu điểm:* loại bỏ sạch dội cơ học lẫn gai nhiễu điện đơn lẻ, thân ISR chỉ còn đúng 1 lệnh gán.
  - *Hai nhược điểm cần cân nhắc kỹ:* (1) **`loop()` phải quay lại kịp lúc** — nếu `loop()` bị kẹt lâu hơn thời gian người dùng nhấn thả nút, lúc đọc lại chân đã về `HIGH` nên bỏ lỡ lần nhấn thật; (2) **hiệu ứng đánh lừa 2 điểm (*2-point aliasing*)** — vì chỉ nhìn đúng hai mốc $t_0$ và $t_0 + 30\text{ ms}$ mà không quan sát quãng giữa, nếu tín hiệu đã nhảy lại lên `HIGH` sau một gai nhiễu nhưng tình cờ lại tụt xuống `LOW` đúng khoảnh khắc kiểm tra `30 ms`, hệ thống vẫn bị đánh lừa là nút đang giữ liên tục! (Khi `loop()` nhẹ và cần lọc tuyệt đối chắc chắn không bị đánh lừa ở giữa, hãy dùng cách theo dõi khoảng ổn định liên tục như Chương 06.)

#### Reusable snippet — Cách 1: `IrqButtonCounter` (đếm nút/xung có debounce lockout & đọc-xóa an toàn)

Đặt đoạn `struct` này ở đầu tệp (trước `setup()`). Nó dùng `attachInterruptArg()` nên bạn có thể tạo nhiều nút độc lập chỉ bằng cách khai báo nhiều biến `IrqButtonCounter`. Để đếm thêm cả số cạnh dội thô phục vụ chẩn đoán, struct giữ sẵn hai bộ đếm `validPresses` và `rawEdges`.

```cpp
#include <Arduino.h>

struct IrqButtonCounter {
  uint8_t pin = 0;
  uint32_t lockoutUs = 50000U; // Mặc định 50 ms
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;

  volatile uint32_t rawEdges = 0;
  volatile uint32_t validPresses = 0;
  volatile uint32_t lastAcceptedUs = 0;
  volatile bool hasAccepted = false;

  static void IRAM_ATTR isrTrampoline(void *arg) {
    auto *btn = static_cast<IrqButtonCounter *>(arg);
    const uint32_t nowUs = micros();

    portENTER_CRITICAL_ISR(&btn->mux);
    btn->rawEdges = btn->rawEdges + 1U;
    if (!btn->hasAccepted ||
        (uint32_t)(nowUs - btn->lastAcceptedUs) >= btn->lockoutUs) {
      btn->validPresses = btn->validPresses + 1U;
      btn->lastAcceptedUs = nowUs;
      btn->hasAccepted = true;
    }
    portEXIT_CRITICAL_ISR(&btn->mux);
  }

  void begin(uint8_t gpioPin,
             uint32_t debounceUs = 50000U,
             uint8_t inputMode = INPUT_PULLUP) {
    pin = gpioPin;
    lockoutUs = debounceUs;

    portENTER_CRITICAL(&mux);
    rawEdges = 0;
    validPresses = 0;
    lastAcceptedUs = 0;
    hasAccepted = false;
    portEXIT_CRITICAL(&mux);

    pinMode(pin, inputMode); // Luôn cấu hình pinMode trước attachInterruptArg
    attachInterruptArg(digitalPinToInterrupt(pin), &isrTrampoline, this, FALLING);
  }

  void pause() { disableInterrupt(pin); }
  void resume() { enableInterrupt(pin); }
  void end() { detachInterrupt(digitalPinToInterrupt(pin)); }

  // Đọc toàn bộ sự kiện mới và xóa sạch bộ đếm delta trong một vùng khóa nguyên tử
  bool takeDelta(uint32_t &outPresses, uint32_t &outRawEdges, uint32_t &outLastUs) {
    portENTER_CRITICAL(&mux);
    outPresses = validPresses;
    outRawEdges = rawEdges;
    outLastUs = lastAcceptedUs;
    validPresses = 0;
    rawEdges = 0;
    portEXIT_CRITICAL(&mux);
    return (outPresses > 0) || (outRawEdges > 0);
  }
};
```

#### Reusable snippet — Cách 2: Lấy mẫu 2 điểm `30 ms` bằng cờ ISR + kiểm tra lại trong `loop()`

Dùng khi môi trường có nhiễu gai đơn lẻ và `loop()` của bạn luôn quay nhanh hơn thời gian giữ nút:

```cpp
// Chèn vào chương trình đã khai báo BTN_PIN và pinMode(BTN_PIN, INPUT_PULLUP)
volatile bool btnEdgeSeen = false;
bool confirmActive = false;
uint32_t confirmStartMs = 0;
constexpr uint32_t CONFIRM_DELAY_MS = 30;

void IRAM_ATTR onBtnFallingFlag(void *arg) {
  auto *flag = static_cast<volatile bool *>(arg);
  *flag = true; // Thân ISR chỉ đúng 1 lệnh gán!
}

// Gọi trong setup():
// attachInterruptArg(digitalPinToInterrupt(BTN_PIN),
//                    onBtnFallingFlag, (void *)&btnEdgeSeen, FALLING);

// Gọi mỗi lượt trong loop(): trả true đúng 1 lần khi vượt qua kiểm tra 2 điểm 30 ms
bool pollConfirmedButtonPress() {
  if (btnEdgeSeen) {
    btnEdgeSeen = false;
    if (!confirmActive) {
      confirmActive = true;
      confirmStartMs = millis();
    }
  }
  if (confirmActive && (uint32_t)(millis() - confirmStartMs) >= CONFIRM_DELAY_MS) {
    confirmActive = false;
    btnEdgeSeen = false; // Xóa sạch mọi cạnh dội vừa chốt sát cuối cửa sổ 30 ms
    return (digitalRead(BTN_PIN) == LOW); // Chỉ xác nhận nếu vẫn đang giữ LOW!
  }
  return false;
}
```

### Ví dụ 1 — Trạm bắt nút nhấn bằng ngắt GPIO: quan sát hiện tượng dội và vượt qua `loop()` bị kẹt (Complete example)

**Phần cứng và thiết lập:** Dùng lại đúng mạch **1 LED (qua trở `330 Ω`) + 1 nút nhấn nối xuống GND** ở Chương 06 và Chương 10. Chọn môi trường `platformio.ini` tương ứng board của bạn ở **Chương 02**, rồi chỉnh hai hằng `LED_PIN` và `BTN_PIN` đầu chương trình theo đúng board đang cầm trên tay (`23/18` cho Classic, `4/5` cho hai board S3, `3/10` cho C3 SuperMini).

**Mục tiêu:**
- Quan sát trực tiếp sự khác biệt giữa **số cạnh dội thô (`rawEdges`)** và **số lần nhấn hợp lệ (`validPresses`)** sau bộ lọc lockout `50 ms`.
- Gửi lệnh `'b'` qua Serial Monitor để cố tình làm kẹt `loop()` suốt `400 ms` — rồi nhấn thả nút thật nhanh ngay trong lúc `loop()` đang kẹt để kiểm chứng ISR vẫn bắt trọn sự kiện cùng đúng dấu thời gian `micros()`.
- Gửi lệnh `'p'` để tạm dừng / bật lại ngắt nút nhấn bằng `disableInterrupt()` / `enableInterrupt()`.

```cpp
#include <Arduino.h>

// Đổi 2 chân dưới đây theo board của bạn (Chương 02 & Chương 06):
// - ESP32 Classic 30P:            LED_PIN = 23, BTN_PIN = 18
// - ESP32-S3 DevKit / SuperMini:  LED_PIN = 4,  BTN_PIN = 5
// - ESP32-C3 SuperMini:           LED_PIN = 3,  BTN_PIN = 10
constexpr uint8_t LED_PIN = 23;
constexpr uint8_t BTN_PIN = 18;
constexpr uint32_t DEBOUNCE_US = 50000U; // 50 ms lockout

struct IrqButtonCounter {
  uint8_t pin = 0;
  uint32_t lockoutUs = 50000U;
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;

  volatile uint32_t rawEdges = 0;
  volatile uint32_t validPresses = 0;
  volatile uint32_t lastAcceptedUs = 0;
  volatile bool hasAccepted = false;

  static void IRAM_ATTR isrTrampoline(void *arg) {
    auto *btn = static_cast<IrqButtonCounter *>(arg);
    const uint32_t nowUs = micros();

    portENTER_CRITICAL_ISR(&btn->mux);
    btn->rawEdges = btn->rawEdges + 1U;
    if (!btn->hasAccepted ||
        (uint32_t)(nowUs - btn->lastAcceptedUs) >= btn->lockoutUs) {
      btn->validPresses = btn->validPresses + 1U;
      btn->lastAcceptedUs = nowUs;
      btn->hasAccepted = true;
    }
    portEXIT_CRITICAL_ISR(&btn->mux);
  }

  void begin(uint8_t gpioPin,
             uint32_t debounceUs = 50000U,
             uint8_t inputMode = INPUT_PULLUP) {
    pin = gpioPin;
    lockoutUs = debounceUs;

    portENTER_CRITICAL(&mux);
    rawEdges = 0;
    validPresses = 0;
    lastAcceptedUs = 0;
    hasAccepted = false;
    portEXIT_CRITICAL(&mux);

    pinMode(pin, inputMode);
    attachInterruptArg(digitalPinToInterrupt(pin), &isrTrampoline, this, FALLING);
  }

  void pause() { disableInterrupt(pin); }
  void resume() { enableInterrupt(pin); }
  void end() { detachInterrupt(digitalPinToInterrupt(pin)); }

  bool takeDelta(uint32_t &outPresses, uint32_t &outRawEdges, uint32_t &outLastUs) {
    portENTER_CRITICAL(&mux);
    outPresses = validPresses;
    outRawEdges = rawEdges;
    outLastUs = lastAcceptedUs;
    validPresses = 0;
    rawEdges = 0;
    portEXIT_CRITICAL(&mux);
    return (outPresses > 0) || (outRawEdges > 0);
  }
};

IrqButtonCounter button;
bool ledState = false;
bool irqPaused = false;
uint32_t totalValid = 0;

void setup() {
  Serial.begin(115200);
  delay(300);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  button.begin(BTN_PIN, DEBOUNCE_US, INPUT_PULLUP);

  Serial.println("=== Chuong 11 - Vi du 1: Ngat GPIO & Debounce ===");
  Serial.println("Nhan nut vat ly hoac go lenh:");
  Serial.println("  b -> gia lap loop() bi ket 400 ms (hay bam nut ngay luc nay!)");
  Serial.println("  p -> tam tat / bat lai ngat nut nhan (disableInterrupt/enableInterrupt)");
}

void loop() {
  // 1. Xử lý sự kiện từ ISR (deferred processing ngoài ngữ cảnh ngắt)
  uint32_t newPresses = 0;
  uint32_t newRaw = 0;
  uint32_t lastUs = 0;
  if (button.takeDelta(newPresses, newRaw, lastUs)) {
    if (newPresses > 0) {
      totalValid += newPresses;
      if (newPresses % 2U == 1U) {
        ledState = !ledState;
        digitalWrite(LED_PIN, ledState ? HIGH : LOW);
      }
      Serial.printf("[ISR->loop] Hop le +%lu (tong=%lu) | Canh tho=%lu | Moc=%lu us | LED=%s\n",
                    (unsigned long)newPresses,
                    (unsigned long)totalValid,
                    (unsigned long)newRaw,
                    (unsigned long)lastUs,
                    ledState ? "ON" : "OFF");
    } else {
      // Các cạnh dội rơi hoàn toàn trong cửa sổ lockout 50 ms
      Serial.printf("[Bounce bi loc] +%lu canh doi bo qua\n", (unsigned long)newRaw);
    }
  }

  // 2. Xử lý lệnh tương tác từ Serial Monitor
  while (Serial.available() > 0) {
    const char cmd = static_cast<char>(Serial.read());
    if (cmd == 'b' || cmd == 'B') {
      const uint32_t startUs = micros();
      Serial.printf(">> Bat dau lam ket loop() 400 ms tai %lu us — bam nut nhanh!\n",
                    (unsigned long)startUs);
      delay(400);
      Serial.printf("<< Het ket loop() tai %lu us.\n", (unsigned long)micros());
    } else if (cmd == 'p' || cmd == 'P') {
      irqPaused = !irqPaused;
      if (irqPaused) {
        button.pause();
        Serial.println("!! Da tam tat ngat nut nhan (disableInterrupt).");
      } else {
        button.resume();
        Serial.println("++ Da bat lai ngat nut nhan (enableInterrupt).");
      }
    }
  }
}
```

**Kết quả mong đợi và điều cần rút ra:**
- Khi nhấn nút bình thường, nhiều nút nhấn tact switch cơ học sẽ in ra kiểu `Hop le +1 | Canh tho=3` hoặc `Canh tho=5` — bằng chứng sống động rằng nếu không lọc dội, bộ đếm của bạn đã bị sai ngay từ lần nhấn đầu tiên.
- Khi bạn gõ `b`, `loop()` đứng yên suốt `400 ms`. Nếu bạn nhấn thả nút thật nhanh trong khoảng đó, LED chưa đổi ngay tại mili-giây bạn nhấn (vì ta giao việc điều khiển LED và in log cho `loop()`), **nhưng sự kiện không hề bị mất**: ngay khi hết `400 ms`, `loop()` nhận trọn cú nhấn từ `button.takeDelta()` với dấu thời gian `Moc=... us` nằm chính xác ở giữa hai mốc `startUs` và `endUs`!
- Khi gõ `p`, `disableInterrupt()` ngắt đường báo của chân ngay lập tức mà không phải hủy đăng ký handler; bấm nút lúc này không làm tăng bất kỳ bộ đếm nào cho tới khi gõ `p` lần nữa để gọi `enableInterrupt()`.

---

## 11.5. Ngắt Hardware Timer: đánh thức định kì với jitter cực thấp

Ở mục `10.5` của Chương 10, bạn đã học cách cấp phát và điều khiển bộ **Hardware Timer (GPTimer)** của ESP32 với 10 hàm thuần đo đếm (`timerBegin()`, `timerEnd()`, `timerStart()`, `timerStop()`, `timerWrite()`, `timerRead*()`, `timerGetFrequency()`). Ta cũng đã nhớ bảng tài nguyên phần cứng của bốn board:

- **ESP32 Classic** và **ESP32-S3 (DevKit & SuperMini):** có **4** hardware timer (bộ đếm 64-bit trên Classic, 54-bit trên S3).
- **ESP32-C3 SuperMini:** chỉ có **2** hardware timer (bộ đếm 54-bit) — luôn phải trả timer bằng `timerEnd()` khi không còn dùng.
- **Tần số đếm khuyến nghị cho cả bốn board:** `timerBegin(1000000)` (`1 MHz`, tức **`1 tick = 1 µs`**) — tránh hoàn toàn lỗi `timerBegin(1000)` trả `NULL` trên ESP32 Classic.

Bây giờ, ta mở khóa nhóm hàm ngắt Hardware Timer trong `esp32-hal-timer.h` (`arduino-esp32 3.3.12`) đã bàn giao từ Chương 10. Khác với ngắt GPIO gắn vào một chân vật lý bên ngoài, **Hardware Timer là bộ đếm nội bộ nằm hoàn toàn bên trong chip** (không có chân GPIO để cắm) nên mọi thao tác gắn/gỡ đều đi qua con trỏ quản lý `hw_timer_t *`. Tương tự ngắt GPIO, ta lấy **`timerAttachInterruptArg()`** làm hàm đăng ký chính để thống nhất một kiểu gọi duy nhất:

```cpp
// 1. Hàm đăng ký chính (khuyến nghị): gắn ISR kèm con trỏ dữ liệu (tránh nullptr!)
void timerAttachInterruptArg(hw_timer_t *timer, void (*userFunc)(void *), void *arg);

// 2. Tắt alarm và gỡ hàm ISR (KHÔNG dừng counter, KHÔNG giải phóng timer!)
void timerDetachInterrupt(hw_timer_t *timer);

// 3. Cài mốc báo thức alarm_value (đơn vị: tick), chế độ tự nạp lại và giá trị nạp lại
void timerAlarm(hw_timer_t *timer, uint64_t alarm_value, bool autoreload, uint64_t reload_count);

// Hàm tiện ích rút gọn khi viết ISR không nhận tham số (void IRAM_ATTR onTimer()):
void timerAttachInterrupt(hw_timer_t *timer, void (*userFunc)(void));
```

*(Tương tự GPIO, wrapper `timerFnWrapper()` trong `esp32-hal-timer.c` kiểm tra `if (isr->arg)` — nên với `timerAttachInterruptArg()` luôn truyền con trỏ hợp lệ khác `nullptr`; nếu muốn viết hàm không tham số thì dùng hàm tiện ích `timerAttachInterrupt()`.)*

### Vạch trần hai cái bẫy âm thầm của `timerAlarm()` trong `arduino-esp32 3.3.12`

Đây là hai điểm mà chỉ khi đọc thẳng mã nguồn `esp32-hal-timer.c` (`3.3.12`) và `gptimer.c` (`ESP-IDF 5.5.5`) ta mới nhìn rõ — và tránh được hàng giờ gỡ lỗi vô ích:

#### Bẫy 1 — `reload_count` KHÔNG PHẢI "số lần lặp"!

Trong một số tài liệu hướng dẫn (thậm chí cả mô tả cũ của `timer.rst`), tham số thứ tư `reload_count` bị hiểu nhầm là *"số lần lặp lại báo thức (0 = vô hạn)"*. Thực tế trong `esp32-hal-timer.c` (`3.3.12`), hàm `timerAlarm()` truyền thẳng tham số đó vào trường `gptimer_alarm_config_t.reload_count` của ESP-IDF:

- **`reload_count` là GIÁ TRỊ BỘ ĐẾM mà phần cứng tự nạp lại sau mỗi lần chạm `alarm_value`!**
- Khi bạn viết `timerAlarm(timer, 1000, true, 0)` (với timer `1 MHz`): bộ đếm chạy `0 → 1000`, bắn ISR, phần cứng lập tức nạp lại thanh ghi đếm về **`0`** và lặp mãi vô hạn với chu kỳ đúng `1 000 µs`.
- Nếu bạn lỡ tưởng `reload_count` là số lần lặp và viết `timerAlarm(timer, 1000, true, 300)` để mong chạy 300 lần: lần đầu tiên timer đếm `0 → 1000` (`1 000 µs`), nhưng từ lần thứ hai trở đi phần cứng nạp lại thanh ghi về **`300`**, nên mọi chu kỳ sau bị rút ngắn còn **`700 µs`** — và nó **lặp vô hạn chứ không hề dừng sau 300 lần!**
- Tệ hơn nữa, trong `gptimer.c` (`ESP-IDF 5.5.5`), khi `autoreload == true`, driver kiểm tra điều kiện `alarm_count != reload_count`. Nếu bạn truyền `timerAlarm(timer, 1000, true, 1000)`, hàm trả lỗi âm thầm `ESP_ERR_INVALID_ARG` và **alarm không hề được bật**.
- Nếu thực sự muốn bắn **đúng 1 lần** (*one-shot*), hãy truyền `autoreload = false` (`timerAlarm(timer, 1000, false, 0)`). Còn nếu muốn bắn đúng $N$ lần rồi dừng, hãy tự đếm trong ISR và gọi `timerStop(timer)` khi đủ $N$.

![Cơ chế alarm_value, autoreload và bẫy hiểu nhầm reload_count trong timerAlarm()](images/11-09-gptimer-alarm-reload.svg)

*Hình 11.9 — Ba kịch bản hoạt động của thanh ghi đếm GPTimer với `timerAlarm()`. (A) Định kì chuẩn: `autoreload = true, reload_count = 0`. (B) Bắn một lần: `autoreload = false`. (C) Bẫy `reload_count = 300`: thanh ghi chỉ rơi về `300`, làm chu kỳ từ lần hai trở đi bị co ngắn còn `700` tick và lặp mãi.*

#### Bẫy 2 — Trượt mốc alarm vì `timerBegin()` tự chạy ngay lập tức

Ở Chương 10, bạn đã biết `timerBegin(1000000)` vừa cấp phát xong là **tự bật và tự cho bộ đếm chạy ngay**. Giả sử bạn gọi `timerBegin(1000000)`, làm vài thao tác thiết lập hết `200 µs`, rồi mới gọi `timerAlarm(timer, 100, true, 0)`: lúc này thanh ghi đếm đã vọt lên `200`, lớn hơn `alarm_value = 100`! Vì GPTimer đếm tăng tiến (`GPTIMER_COUNT_UP`), bộ đếm sẽ chạy tuốt lên đỉnh 54/64-bit mà **không bao giờ chạm `100` nữa**.

Cách phòng tránh triệt để rất đơn giản — hãy luôn tuân thủ **chuỗi khởi tạo 5 bước chuẩn** sau đây:

#### API snippet — Chuỗi khởi tạo 5 bước an toàn cho ngắt Hardware Timer

```cpp
// Ví dụ biến trạng thái chia sẻ (truyền địa chỉ vào timerAttachInterruptArg)
volatile bool timerTickFlag = false;

void IRAM_ATTR onTimerTick(void *arg) {
  auto *flag = static_cast<volatile bool *>(arg);
  *flag = true;
}

// Trong setup(): khởi tạo ngắt định kì 1 000 µs (1 kHz) tương thích cả 4 board
hw_timer_t *timer = timerBegin(1000000);                     // 1. Cấp phát 1 MHz (1 tick = 1 µs)
if (timer != nullptr) {
  timerStop(timer);                                          // 2. Dừng ngay và đưa bộ đếm về đúng 0
  timerWrite(timer, 0);
  timerAttachInterruptArg(timer, &onTimerTick,               // 3. Gắn hàm ISR (IRAM_ATTR) kèm tham số
                          (void *)&timerTickFlag);
  timerAlarm(timer, 1000, true, 0);                          // 4. Báo thức tại 1000 µs, tự nạp lại về 0
  timerStart(timer);                                         // 5. Bắt đầu chạy đồng bộ từ mốc 0!
}
```

#### API snippet — Bắn báo thức một lần (One-shot) và tái sử dụng lại

Khi muốn phần cứng gọi ISR đúng một lần sau `250 000 µs` (`250 ms`), rồi tự dừng báo thức:

```cpp
// Lần đầu hoặc mỗi lần muốn hẹn lại một phát mới:
timerStop(timer);
timerWrite(timer, 0);
timerAlarm(timer, 250000, false, 0); // autoreload = false -> bắn đúng 1 lần
timerStart(timer);
```

Cũng cần phân biệt rõ hai lệnh kết thúc:
- **`timerDetachInterrupt(timer)`**: tắt alarm (`gptimer_set_alarm_action(..., NULL)`) và xóa con trỏ ISR, **nhưng không dừng bộ đếm và không giải phóng hardware timer** (bạn vẫn có thể dùng tiếp làm đồng hồ bấm giờ hoặc gắn ISR mới).
- **`timerEnd(timer)`**: dừng counter, tắt driver và **trả hardware timer về pool** (luôn gán lại `timer = nullptr;` ngay sau khi gọi — đặc biệt quan trọng trên ESP32-C3 chỉ có 2 timer).

---

## 11.6. Nối mạch từ Chương 09 & 10: tạo nhịp chính xác bất chấp `loop()` bận

Ở cuối Chương 09 và mục `10.7` Chương 10, ta đặt ra một bài toán còn bỏ ngỏ: làm sao giữ một nhịp đều đặn `1 000 µs` (`1 kHz`) ngay cả khi `loop()` bất ngờ bị kẹt hàng trăm mili-giây?

Hình 11.10 tóm gọn chuỗi khởi tạo 5 bước vừa học cùng bức tranh đối chiếu trực tiếp giữa lập lịch polling (Chương 10) và ngắt Hardware Timer (Chương 11) dưới cùng một cú nghẽn `200 ms` trong `loop()`.

![Chuỗi khởi tạo 5 bước của ngắt Hardware Timer và so sánh jitter với polling khi loop() bị kẹt](images/11-10-timer-init-order-vs-jitter.svg)

*Hình 11.10 — (A) Năm bước khởi tạo bảo đảm bộ đếm luôn xuất phát từ `0` khi mở báo thức. (B) Khi `loop()` bị kẹt `200 ms`, polling mất trắng hàng trăm nhịp, còn Hardware Timer vẫn cắt ngang đều đặn từng `1 000 µs` với jitter chỉ vài microgiây.*

> [!NOTE]
> **Vì sao ở đây ta không gọi thẳng `dacWrite()` của Chương 09 bên trong ISR?**
> Khi đối chiếu mã nguồn `esp32-hal-dac.c` của `arduino-esp32 3.3.12`, hàm `dacWrite()` không gắn thuộc tính IRAM mà gọi qua trình quản lý ngoại vi `perimanGetPinBus()` (và có thể cấp phát kênh DAC lần đầu). Gọi thẳng `dacWrite()` trong ISR vi phạm Quy tắc 3 và có thể gây crash khi Flash Cache bị tắt. Hơn nữa, ESP32-S3 và ESP32-C3 không có bộ DAC tích hợp. Vì thế, Ví dụ 2 dưới đây dùng **chân xuất xung `digitalWrite()` + bộ đo jitter trực tiếp bằng `micros()` trong ISR** để chạy nhất quán trên **cả bốn board mục tiêu**; còn khi thực sự cần phát dòng mẫu âm thanh liên tục ở hàng chục kilohertz không phụ thuộc CPU, ta sẽ dùng **I²S với DMA ở Chương 16**.

#### Reusable snippet — `HwPeriodicTicker`: bộ tạo nhịp Hardware Timer có đo jitter và quản lý tài nguyên sạch

Đặt `struct HwPeriodicTicker` này trước `setup()`. Bạn chỉ cần gọi `begin(periodUs, pulsePin)` (truyền `pulsePin = 255` nếu không cần xuất sóng vuông ra chân GPIO), gọi `takeWindowStats()` định kì trong `loop()` để đọc số tick và jitter thực tế, và gọi `end()` khi muốn trả lại hardware timer.

```cpp
#include <Arduino.h>
#include <climits>

struct HwPeriodicTicker {
  struct Stats {
    uint32_t ticks = 0;
    uint32_t minDtUs = 0;
    uint32_t maxDtUs = 0;
    uint32_t jitterUs() const {
      return (ticks >= 2U && maxDtUs >= minDtUs) ? (maxDtUs - minDtUs) : 0U;
    }
  };

  static constexpr uint8_t NO_PIN = 255;

  hw_timer_t *timer = nullptr;
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  uint8_t pulsePin = NO_PIN;
  uint32_t periodUs = 1000U;

  volatile uint32_t winTicks = 0;
  volatile uint32_t prevIsrUs = 0;
  volatile uint32_t minDtUs = UINT32_MAX;
  volatile uint32_t maxDtUs = 0;
  volatile bool hasPrev = false;
  volatile bool pinLevel = false;

  static void IRAM_ATTR isrTrampoline(void *arg) {
    auto *ticker = static_cast<HwPeriodicTicker *>(arg);
    const uint32_t nowUs = micros();

    bool nextLevel = false;
    bool toggleOut = false;

    portENTER_CRITICAL_ISR(&ticker->mux);
    ticker->winTicks = ticker->winTicks + 1U;
    if (ticker->hasPrev) {
      const uint32_t dt = (uint32_t)(nowUs - ticker->prevIsrUs);
      if (dt < ticker->minDtUs) ticker->minDtUs = dt;
      if (dt > ticker->maxDtUs) ticker->maxDtUs = dt;
    } else {
      ticker->hasPrev = true;
    }
    ticker->prevIsrUs = nowUs;

    if (ticker->pulsePin != NO_PIN) {
      ticker->pinLevel = !ticker->pinLevel;
      nextLevel = ticker->pinLevel;
      toggleOut = true;
    }
    portEXIT_CRITICAL_ISR(&ticker->mux);

    if (toggleOut) {
      digitalWrite(ticker->pulsePin, nextLevel ? HIGH : LOW);
    }
  }

  bool begin(uint32_t intervalUs, uint8_t outPin = NO_PIN) {
    if (intervalUs == 0U) return false;
    end(); // Bảo đảm không rò rỉ timer cũ nếu gọi begin() lại

    timer = timerBegin(1000000); // 1 MHz (1 tick = 1 µs) — tương thích cả 4 board
    if (timer == nullptr) {
      return false;
    }

    periodUs = intervalUs;
    pulsePin = outPin;
    if (pulsePin != NO_PIN) {
      pinMode(pulsePin, OUTPUT);
      digitalWrite(pulsePin, LOW);
    }

    timerStop(timer);
    timerWrite(timer, 0);

    portENTER_CRITICAL(&mux);
    winTicks = 0;
    prevIsrUs = 0;
    minDtUs = UINT32_MAX;
    maxDtUs = 0;
    hasPrev = false;
    pinLevel = false;
    portEXIT_CRITICAL(&mux);

    timerAttachInterruptArg(timer, &isrTrampoline, this);
    timerAlarm(timer, periodUs, true, 0); // Auto-reload về 0
    timerStart(timer);
    return true;
  }

  Stats takeWindowStats() {
    Stats s{};
    portENTER_CRITICAL(&mux);
    s.ticks = winTicks;
    s.minDtUs = (minDtUs == UINT32_MAX) ? 0U : minDtUs;
    s.maxDtUs = maxDtUs;
    winTicks = 0;
    minDtUs = UINT32_MAX;
    maxDtUs = 0;
    portEXIT_CRITICAL(&mux);
    return s;
  }

  void end() {
    if (timer != nullptr) {
      timerDetachInterrupt(timer);
      timerEnd(timer);
      timer = nullptr;
      if (pulsePin != NO_PIN) {
        digitalWrite(pulsePin, LOW);
      }
    }
  }

  bool isRunning() const { return timer != nullptr; }
};
```

### Ví dụ 2 — Trạm phát nhịp `1 kHz` và đo Jitter thực tế dưới tải nặng trong `loop()` (Complete example)

**Phần cứng và thiết lập:** Chạy độc lập trên **cả bốn board mục tiêu** chỉ cần cáp USB (cấu hình `platformio.ini` tại **Chương 02**). Nếu muốn quan sát thêm bằng mắt thường hoặc máy hiện sóng/logic analyzer, nối LED vào `LED_PIN` và kẹp que đo vào `PULSE_PIN` (sóng vuông `500 Hz`, chu kỳ `2 000 µs` cực đều).

**Mục tiêu:**
- Hardware Timer bắn ngắt đều đặn mỗi `1 000 µs` (`1 kHz`).
- Mỗi `1 000 ms`, `loop()` in cạnh nhau hai chỉ số: **`loopMaxUs`** (khoảng trễ lớn nhất mà vòng `loop()` bị kẹt trong cửa sổ 1 giây) và **`ISR ticks / minDt / maxDt / jitter`** của Hardware Timer.
- Gõ `'b'` để chèn `delay(200)` (ngủ chặn), gõ `'h'` để chạy vòng lặp tính `sinf()` nặng (~50 ms đốt 100% CPU trong `loop()`), gõ `'s'` / `'r'` để giải phóng và khởi động lại timer.

```cpp
#include <Arduino.h>
#include <climits>
#include <cmath>

// Đổi 2 chân theo board của bạn (Chương 02):
// - ESP32 Classic 30P:            LED_PIN = 23, PULSE_PIN = 19
// - ESP32-S3 DevKit / SuperMini:  LED_PIN = 4,  PULSE_PIN = 6
// - ESP32-C3 SuperMini:           LED_PIN = 3,  PULSE_PIN = 4
constexpr uint8_t LED_PIN = 23;
constexpr uint8_t PULSE_PIN = 19;
constexpr uint32_t TICK_PERIOD_US = 1000U; // 1 kHz (đảo chân -> sóng vuông 500 Hz)
constexpr uint32_t REPORT_MS = 1000U;

struct HwPeriodicTicker {
  struct Stats {
    uint32_t ticks = 0;
    uint32_t minDtUs = 0;
    uint32_t maxDtUs = 0;
    uint32_t jitterUs() const {
      return (ticks >= 2U && maxDtUs >= minDtUs) ? (maxDtUs - minDtUs) : 0U;
    }
  };

  static constexpr uint8_t NO_PIN = 255;

  hw_timer_t *timer = nullptr;
  portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
  uint8_t pulsePin = NO_PIN;
  uint32_t periodUs = 1000U;

  volatile uint32_t winTicks = 0;
  volatile uint32_t prevIsrUs = 0;
  volatile uint32_t minDtUs = UINT32_MAX;
  volatile uint32_t maxDtUs = 0;
  volatile bool hasPrev = false;
  volatile bool pinLevel = false;

  static void IRAM_ATTR isrTrampoline(void *arg) {
    auto *ticker = static_cast<HwPeriodicTicker *>(arg);
    const uint32_t nowUs = micros();

    bool nextLevel = false;
    bool toggleOut = false;

    portENTER_CRITICAL_ISR(&ticker->mux);
    ticker->winTicks = ticker->winTicks + 1U;
    if (ticker->hasPrev) {
      const uint32_t dt = (uint32_t)(nowUs - ticker->prevIsrUs);
      if (dt < ticker->minDtUs) ticker->minDtUs = dt;
      if (dt > ticker->maxDtUs) ticker->maxDtUs = dt;
    } else {
      ticker->hasPrev = true;
    }
    ticker->prevIsrUs = nowUs;

    if (ticker->pulsePin != NO_PIN) {
      ticker->pinLevel = !ticker->pinLevel;
      nextLevel = ticker->pinLevel;
      toggleOut = true;
    }
    portEXIT_CRITICAL_ISR(&ticker->mux);

    if (toggleOut) {
      digitalWrite(ticker->pulsePin, nextLevel ? HIGH : LOW);
    }
  }

  bool begin(uint32_t intervalUs, uint8_t outPin = NO_PIN) {
    if (intervalUs == 0U) return false;
    end();

    timer = timerBegin(1000000);
    if (timer == nullptr) {
      return false;
    }

    periodUs = intervalUs;
    pulsePin = outPin;
    if (pulsePin != NO_PIN) {
      pinMode(pulsePin, OUTPUT);
      digitalWrite(pulsePin, LOW);
    }

    timerStop(timer);
    timerWrite(timer, 0);

    portENTER_CRITICAL(&mux);
    winTicks = 0;
    prevIsrUs = 0;
    minDtUs = UINT32_MAX;
    maxDtUs = 0;
    hasPrev = false;
    pinLevel = false;
    portEXIT_CRITICAL(&mux);

    timerAttachInterruptArg(timer, &isrTrampoline, this);
    timerAlarm(timer, periodUs, true, 0);
    timerStart(timer);
    return true;
  }

  Stats takeWindowStats() {
    Stats s{};
    portENTER_CRITICAL(&mux);
    s.ticks = winTicks;
    s.minDtUs = (minDtUs == UINT32_MAX) ? 0U : minDtUs;
    s.maxDtUs = maxDtUs;
    winTicks = 0;
    minDtUs = UINT32_MAX;
    maxDtUs = 0;
    portEXIT_CRITICAL(&mux);
    return s;
  }

  void end() {
    if (timer != nullptr) {
      timerDetachInterrupt(timer);
      timerEnd(timer);
      timer = nullptr;
      if (pulsePin != NO_PIN) {
        digitalWrite(pulsePin, LOW);
      }
    }
  }

  bool isRunning() const { return timer != nullptr; }
};

HwPeriodicTicker ticker;
uint32_t lastReportMs = 0;
uint32_t lastLoopUs = 0;
uint32_t maxLoopGapUs = 0;
bool ledState = false;
volatile float computeSink = 0.0f; // Tránh trình biên dịch tối ưu hóa bỏ vòng tính nặng

void runHeavyCpuBurst(uint32_t iterations) {
  float acc = 0.0f;
  for (uint32_t i = 0; i < iterations; ++i) {
    acc += sinf(static_cast<float>(i) * 0.01f);
  }
  computeSink = acc;
}

void setup() {
  Serial.begin(115200);
  delay(300);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  if (!ticker.begin(TICK_PERIOD_US, PULSE_PIN)) {
    Serial.println("LOI: Khong cap phat duoc Hardware Timer!");
    return;
  }

  lastReportMs = millis();
  lastLoopUs = micros();

  Serial.println("=== Chuong 11 - Vi du 2: Ngat Hardware Timer 1 kHz & Do Jitter ===");
  Serial.println("Go lenh qua Serial:");
  Serial.println("  b -> bom delay(200) vao loop()");
  Serial.println("  h -> bom vong tinh sinf() nang vao loop()");
  Serial.println("  s -> dung va giai phong timer (timerEnd)");
  Serial.println("  r -> khoi dong lai timer 1 kHz");
}

void loop() {
  // Đo độ trễ lớn nhất của chính vòng lặp loop()
  const uint32_t nowUs = micros();
  const uint32_t loopGap = (uint32_t)(nowUs - lastLoopUs);
  lastLoopUs = nowUs;
  if (loopGap > maxLoopGapUs) {
    maxLoopGapUs = loopGap;
  }

  // Nhận lệnh bơm tải nặng hoặc dừng/chạy timer
  while (Serial.available() > 0) {
    const char cmd = static_cast<char>(Serial.read());
    if (cmd == 'b' || cmd == 'B') {
      Serial.println(">> Dang chan loop() bang delay(200)...");
      delay(200);
    } else if (cmd == 'h' || cmd == 'H') {
      Serial.println(">> Dang dot CPU trong loop() bang 20 000 lan sinf()...");
      runHeavyCpuBurst(20000U);
    } else if (cmd == 's' || cmd == 'S') {
      ticker.end();
      digitalWrite(PULSE_PIN, LOW);
      Serial.println("!! Da dung va tra Hardware Timer ve pool.");
    } else if (cmd == 'r' || cmd == 'R') {
      if (ticker.begin(TICK_PERIOD_US, PULSE_PIN)) {
        Serial.println("++ Da khoi dong lai Hardware Timer 1 kHz.");
      } else {
        Serial.println("LOI: Khong the khoi dong lai timer.");
      }
    }
  }

  // Báo cáo mỗi 1 000 ms
  const uint32_t nowMs = millis();
  if ((uint32_t)(nowMs - lastReportMs) >= REPORT_MS) {
    lastReportMs = nowMs;
    ledState = !ledState;
    digitalWrite(LED_PIN, ledState ? HIGH : LOW);

    if (ticker.isRunning()) {
      const HwPeriodicTicker::Stats st = ticker.takeWindowStats();
      Serial.printf("[1s] loopMax=%6lu us | ISR ticks=%4lu | dt=[%lu..%lu] us | jitter=%lu us\n",
                    (unsigned long)maxLoopGapUs,
                    (unsigned long)st.ticks,
                    (unsigned long)st.minDtUs,
                    (unsigned long)st.maxDtUs,
                    (unsigned long)st.jitterUs());
    } else {
      Serial.printf("[1s] loopMax=%6lu us | Timer dang dung (go 'r' de chay lai)\n",
                    (unsigned long)maxLoopGapUs);
    }
    maxLoopGapUs = 0;
  }
}
```

**Kết quả mong đợi:**
- Ở trạng thái rảnh, mỗi giây Serial in ra gần đúng `ISR ticks=1000` với `dt=[997..1003] us`, `jitter` chỉ vài microgiây.
- Ngay khi bạn gõ `b` (`delay(200)`) hoặc `h` (`20 000` lần `sinf()`), con số `loopMax` vọt lên khoảng `200 000 µs` (hoặc hàng chục nghìn microgiây với `sinf()`), **nhưng `ISR ticks` vẫn giữ đúng `~1000` và `jitter` của Hardware Timer hầu như không đổi**! Nếu bạn kẹp logic analyzer vào `PULSE_PIN`, sóng vuông `500 Hz` vẫn đều tăm tắp không hề sứt mẻ một chu kỳ nào trong suốt lúc `loop()` đang bị kẹt.

---

## 11.7. Nghịch lý tầng ngắt — và khi nào KHÔNG nên dùng Interrupt?

### Từ máy tính chưa có ngắt đến nguyên lý Dirichlet bên trong tầng ngắt

Ở thuở sơ khai của máy tính điện tử — từ ENIAC, EDSAC cho tới những cỗ máy thương mại đầu tiên đầu thập niên 1950 — **ngắt phần cứng chưa hề tồn tại**. Khi đó, **polling là cách gần như duy nhất**: CPU chạy một luồng thực thi phẳng duy nhất và phải tự quay vòng liên tục hỏi đầu đọc băng giấy, máy in hay cảm biến xem *"đã có dữ liệu chưa?"*. Mọi phần việc tính toán đều bị kẹt theo nhịp chậm chạp của thiết bị ngoại vi.

Bước ngoặt đến vào năm **1956** trên chiếc **UNIVAC 1103A** (*UNIVAC Scientific*): để thu nhận dữ liệu đo thời gian thực từ hầm gió hàng không mà không bỏ lỡ mẫu trong lúc máy tính đang bận tính toán, Ủy ban Cố vấn Hàng không Quốc gia Hoa Kỳ (NACA — tiền thân của NASA) đã yêu cầu bổ sung một cơ chế phần cứng cho phép tín hiệu bên ngoài cắt ngang CPU ngay lập tức. Đó là một trong những hệ thống ngắt I/O phần cứng đầu tiên trong lịch sử.

![Phòng máy tính UNIVAC 1103 (UNIVAC Scientific) thập niên 1950](images/11-11-univac-1103.jpg)

*Hình 11.11 — Một hệ thống máy tính UNIVAC 1103 (*UNIVAC Scientific*) thập niên 1950. Phiên bản kế tiếp UNIVAC 1103A (1956) đã đưa vào hệ thống ngắt I/O phần cứng để thu dữ liệu hầm gió thời gian thực cho NACA — mở ra kiến trúc chèn một tầng ngắt nằm phía trên luồng thực thi thông thường. Ảnh tư liệu U.S. Army Ballistic Research Laboratory (1961), Public Domain, qua [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:UNIVAC-1103-BRL61-0905.jpg).*

Về mặt kiến trúc, điều các kỹ sư đã làm rất gọn gàng: họ chèn thêm một **tầng ngắt (*interrupt layer*)** — gồm bộ điều khiển ngắt và các hàm ISR — nằm **phía trên** luồng thực thi thông thường (`loop()` hay các *task*). Luồng thường bị đẩy xuống một bậc; bất cứ khi nào có sự kiện phần cứng, tầng ngắt đánh chặn CPU và điều hướng thẳng vào ISR.

Thú vị ở chỗ, nếu bóc tới tận cấp độ mạch CPU, **ngắt phần cứng không phải một phép màu tách rời khỏi polling — nó chính là một phép polling do chính phần cứng CPU làm hộ bạn** ở ranh giới giữa các lệnh máy (*instruction boundary*). Mấu chốt khiến phép "polling hộ" này nhanh gọn và bắt kịp xung hơn hẳn polling viết tay nằm ở hai thiết kế đi cặp: ngoại vi tự **chốt sự kiện vào cờ 1-bit** và mạch phần cứng gộp (**OR**) các cờ đó thành một đường báo chung về lõi CPU. Nhờ vậy, CPU chỉ còn một phép kiểm tra cực nhanh ở cấp 1 bit sau mỗi lệnh, hoàn toàn tự động mà không phụ thuộc vào việc lập trình viên có nhớ đặt câu `if` đúng chỗ hay không.

Nhưng chính bản chất đó cũng kéo theo một nghịch lý rất thực tế: **mô hình hướng sự kiện (*event-driven*) không hề tự nhân bản thêm lõi CPU**. Khi đặt một ISR cạnh một tác vụ thường trong `loop()`, đúng là có sự "phân chia giai cấp" rõ rệt để ISR cắt ngang và chạy ngay. Nhưng ngay khi tại cùng một khoảnh khắc nhiều nguồn sự kiện cùng trở thành ISR, nhìn vào **bên trong chính tầng ngắt** trên ESP32, hệ thống lại đối mặt đúng bài toán kinh điển của thời kỳ chưa có ngắt (Hình 11.12):

- **Phép polling thu nhỏ ngay trong tầng ngắt:** Trong bộ điều phối GPIO của ESP-IDF (`gpio_intr_service()`), phần cứng gộp (**OR**) cờ trạng thái 1-bit của hàng chục chân GPIO vào thanh ghi trạng thái (`GPIO_STATUS_REG`), rồi chính bộ điều phối lại phải chạy vòng lặp `while (status)` duyệt qua từng bit để hỏi *"chân nào vừa giơ tay?"*.
- **Giới hạn bất biến từ nguyên lý Dirichlet và bài toán xếp hàng:** Số lõi CPU trên chip là hữu hạn (`1` lõi trên ESP32-C3, `2` lõi trên ESP32 Classic và ESP32-S3), trong khi số chân GPIO và ngoại vi có thể tạo ngắt lên tới hàng chục. Theo **nguyên lý Dirichlet**, tại cùng một khoảnh khắc CPU chỉ chạy song song tối đa bằng số lõi; hễ có nhiều hơn 1–2 sự kiện ập tới cùng lúc, hệ thống buộc phải quay lại đúng câu hỏi lập lịch thuở sơ khai: **tạm treo ISR hiện tại để chạy ngắt mới quan trọng hơn** (nếu phần cứng phân mức ưu tiên ngắt *interrupt priority level* hoặc NMI), **hay bắt ngắt mới đứng xếp hàng chờ**? Với các ISR cùng mức ưu tiên, ISR trước chạy xong thì bộ điều phối mới kiểm tra cờ và gọi tiếp ISR kế tiếp — và mọi công việc tính toán nặng vẫn không tự biến mất mà vẫn phải chờ CPU rảnh để xử lý.

![Tiến hóa từ hệ thống chỉ có polling sang tầng ngắt và bài toán xếp hàng theo nguyên lý Dirichlet bên trong tầng ngắt ESP32](images/11-12-interrupt-layer-dirichlet.svg)

*Hình 11.12 — (1) Thời chưa có ngắt: một tầng phẳng duy nhất tự polling. (2) Chèn tầng ngắt đẩy `loop()`/task xuống tầng dưới. (3) Soi vào chính tầng ngắt trên ESP32: phần cứng OR cờ 1-bit vào `GPIO_STATUS_REG`, `gpio_intr_service()` duyệt `while (status)` như một phép polling thu nhỏ, và do số lõi CPU hữu hạn (nguyên lý Dirichlet), các ISR cùng mức lại phải xếp hàng chờ nhau.*

Nhìn thấy sự tương đồng này giúp mọi quy tắc bạn học từ đầu chương bỗng khớp vào nhau như các mảnh ghép: chính vì bên trong tầng ngắt các ISR vẫn phải xếp hàng trên số lõi hữu hạn, nên **mỗi ISR bắt buộc phải chạy xong trong vài microgiây** — và khi tín hiệu đến quá dày đặc, lời giải không phải là cố nhồi thêm tầng ngắt nữa, mà là giao hẳn việc cho mạch phần cứng chuyên dụng chạy độc lập bên ngoài CPU.

### Khi nào KHÔNG nên dùng Interrupt?

Biết dùng ngắt là một bước tiến lớn, nhưng **kỹ sư dày kinh nghiệm còn biết lúc nào nên từ chối ngắt**. Mỗi cú ngắt đều mang theo chi phí ẩn: độ phức tạp đồng bộ dữ liệu, rủi ro crash nếu đụng hàm không an toàn, và gánh nặng chuyển ngữ cảnh CPU.

![Cây quyết định chọn công cụ phù hợp theo đặc điểm sự kiện trên ESP32](images/11-13-interrupt-decision-tree.svg)

*Hình 11.13 — Cây quyết định nhanh: đặt ngắt GPIO/Timer đúng vào vùng phát huy sức mạnh nhất, tránh ép ngắt gánh việc của polling hay ngoại vi phần cứng chuyên dụng.*

Hãy dừng lại chọn giải pháp khác trong bốn tình huống sau:

1. **Nút nhấn giao diện thông thường trong firmware không bị chặn:** Nếu `loop()` của bạn luôn quay dưới vài mili-giây, một đoạn polling bằng `millis()` ở Chương 06 và Chương 10 đã đủ mượt, hoàn toàn không lo race condition hay lỗi `IRAM_ATTR`.
2. **Tín hiệu quá dày đặc (từ vài chục kilohertz tới hàng megahertz):** Giả sử mỗi cú vào/ra ISR tốn `3 µs`. Ở tần số `100 kHz` (cứ `10 µs` một xung), riêng việc nhảy vào ISR đã ngốn ít nhất **30% toàn bộ CPU** trước khi kịp làm việc hữu ích nào; lên `300 kHz` thì hệ thống gần như tê liệt. Để đếm xung tốc độ cao hay đọc encoder động cơ, hãy dùng bộ đếm xung phần cứng **PCNT (Chương 19)** hoặc thu/phát chuỗi xung bằng **RMT (Chương 18)**.
3. **Dòng mẫu analog hoặc âm thanh liên tục:** Đừng cố bắn ngắt timer `44,1 kHz` để gọi `analogRead()` hay `dacWrite()` từng mẫu một. Đó là lãnh địa của **ADC Continuous / DMA (Chương 7.1)** và **I²S (Chương 16)**.
4. **Cần đánh thức một FreeRTOS task đang ngủ hoặc đẩy cả gói dữ liệu cấu trúc:** Khi firmware bước sang mô hình đa tác vụ (Phần V), việc đọc cờ trong `loop()` sẽ được thay bằng `xSemaphoreGiveFromISR()`, `xQueueSendFromISR()` và `vTaskNotifyGiveFromISR()` ở **Chương 23–24**.

---

## 11.8. Chuyện thật — Bão ngắt và báo động 1202 khi Apollo 11 hạ cánh xuống Mặt Trăng

Nếu khái niệm **bão ngắt (*interrupt storm*)** và ngân sách CPU cho ISR nghe có vẻ xa vời trên chiếc breadboard nhỏ bé, hãy quay ngược về ngày 20 tháng 7 năm 1969 — đúng bảy phút trước khi con người lần đầu đặt chân xuống Mặt Trăng.

![Máy tính dẫn đường Apollo (AGC) đặt cạnh bảng điều khiển hiển thị DSKY](images/11-14-apollo-agc-dsky.jpg)

*Hình 11.14 — Máy tính dẫn đường Apollo (Apollo Guidance Computer — AGC, bên trái) cùng bảng hiển thị và bàn phím DSKY (bên phải), nơi đèn cảnh báo `PROG` và `RESTART` đã bật sáng cùng mã lỗi `1202` trong pha hạ cánh của tàu Eagle. Ảnh tư liệu NASA (Public Domain), qua [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Agc_view.jpg).*

Khi tàu đổ bộ Mặt Trăng *Eagle* của sứ mệnh Apollo 11 chỉ còn cách bề mặt vài nghìn mét, chiếc máy tính dẫn đường **AGC** (*Apollo Guidance Computer* — một hệ thống nhúng thời gian thực với bộ nhớ chỉ 74 KB ROM lõi dây và 4 KB RAM lõi từ) đột ngột bật sáng đèn `PROG` trên bảng DSKY và nhấp nháy mã cảnh báo chưa từng thấy trong nhiều buổi diễn tập: **`1202`**, rồi tiếp sau đó là **`1201`** (*Executive Overflow* — tràn hàng đợi tác vụ).

Nguyên nhân không phải lỗi động cơ hay sai quỹ đạo, mà là một **cơn bão ngắt phần cứng** kinh điển. Trước đó, phi hành đoàn đã giữ công tắc **radar ghép nối** (*rendezvous radar* — vốn chỉ dùng khi bay lên hội ngộ lại tàu mẹ, không cần lúc hạ cánh) ở vị trí `SLEW` để dự phòng trường hợp phải hủy hạ cánh khẩn cấp. Do sai lệch pha điện nguồn 800 Hz giữa bộ định thời tàu và radar, phần cứng giao diện radar đã liên tục gửi khoảng **12 800 yêu cầu ngắt mỗi giây** (cơ chế *cycle stealing* cập nhật thanh ghi góc quay) thẳng vào CPU của AGC.

Riêng luồng yêu cầu phần cứng vô ích đó đã chiếm mất khoảng **15% tổng năng lực xử lý** của chiếc máy tính vốn đã chạy gần chạm ngưỡng 85% tải để tính toán lực đẩy và giữ thăng bằng tàu hạ cánh. Tổng tải vượt qua 100%, khiến các tác vụ phần mềm dồn ứ không kịp giải tỏa.

Điều cứu cả sứ mệnh nằm ở kiến trúc phần mềm do đội ngũ của **Margaret Hamilton** tại Phòng thí nghiệm Thiết bị đo đạc MIT (*MIT Instrumentation Laboratory*) xây dựng. Thay vì để cơn bão ngắt làm treo chết toàn bộ máy tính, hệ điều hành thời gian thực của AGC lập tức kích hoạt cơ chế **khởi động lại có ưu tiên (*bailout restart*)**: hủy các tác vụ ưu tiên thấp đang tắc nghẽn (như cập nhật hiển thị phụ), giữ nguyên toàn bộ các tác vụ tối quan trọng cho điều khiển động cơ và dẫn đường hạ cánh, rồi chạy tiếp chỉ trong tích tắc. Kỹ sư hướng dẫn Jack Garman tại trung tâm điều khiển Houston nhận diện ngay mã `1202` và báo **"GO"** — miễn là lỗi không xảy ra liên tục không dứt. Nhờ vậy, Neil Armstrong và Buzz Aldrin đã hạ cánh an toàn xuống Biển Tĩnh Lặng khi nhiên liệu chỉ còn vài chục giây.

Hơn nửa thế kỷ sau, bài học dành cho người viết firmware ESP32 vẫn giữ nguyên giá trị: **phần cứng luôn có quyền cắt ngang CPU bất cứ lúc nào — vì vậy trách nhiệm của kỹ sư là kiểm soát tần suất ngắt, giới hạn tuyệt đối thời gian chạy của mỗi ISR, và không bao giờ đặt niềm tin mù quáng rằng phần cứng ngoài sẽ luôn cư xử lịch sự.**

---

## 11.9. Tổng kết và tra cứu nhanh

### 1. Quy trình chuẩn 3 bước, 5 quy tắc ISR và bản đồ ngắt 4 board

- **Bản chất của ngắt:** Đảo ngược vai trò từ *CPU đi hỏi* (polling) sang *phần cứng gọi CPU* (interrupt). ISR chạy trong **ngữ cảnh ngắt (*interrupt context*)** riêng, không phải một FreeRTOS task (xem thêm **Chương 22**). Phù hợp cho sự kiện rời rạc không được lỡ và nhịp thời gian cần jitter thấp; **không** dùng cho xung dày chục kHz–MHz (nhường PCNT/RMT) hay dòng mẫu liên tục (nhường ADC Continuous / I²S).
- **Quy trình khuyến nghị 3 bước cho cả ngắt GPIO lẫn ngắt Hardware Timer:**
  1. **Chuẩn bị ISR theo 5 quy tắc vàng:** gắn `IRAM_ATTR`, giữ thân cực ngắn (*deferred processing* đẩy việc nặng về `loop()`), tuyệt đối không gọi hàm cấm (`delay`, `Serial`, `malloc`/`String`, `dacWrite`, `Wire`/`SPI`), dùng `volatile` cho biến chia sẻ và bọc đọc-xóa/nhiều trường bằng `portMUX_TYPE` giữ khóa `< 1 µs` (tránh `noInterrupts()` trên chip 2 lõi; viết `x = x + 1U` trong khóa để tránh cảnh báo `-Wvolatile` của C++20).
  2. **Đăng ký & kích hoạt (ưu tiên nhóm có `Arg` kèm con trỏ hợp lệ khác `nullptr`):**
     - **Ngắt GPIO** *(gắn lên chân vật lý bên ngoài)*: gọi `pinMode()` trước → `attachInterruptArg(digitalPinToInterrupt(pin), isr, &ctx, mode)` (ưu tiên `FALLING`/`RISING`/`CHANGE`).
     - **Ngắt Hardware Timer** *(bộ đếm nội bộ trong chip không lộ ra chân GPIO nên quản lý qua con trỏ `hw_timer_t *`)*: `timerBegin(1000000)` → `timerStop(t); timerWrite(t, 0);` → `timerAttachInterruptArg(t, isr, &ctx)` → `timerAlarm(t, us, true, 0)` → `timerStart(t)`.
  3. **Tạm dừng hoặc gỡ khi không dùng nữa:**
     - **Ngắt GPIO:** tạm tắt/bật bằng `disableInterrupt(pin)` / `enableInterrupt(pin)`; gỡ hẳn bằng `detachInterrupt(pin)`.
     - **Ngắt Hardware Timer:** tạm dừng/chạy lại bằng `timerStop(t)` / `timerStart(t)`; gỡ ISR & tắt alarm bằng `timerDetachInterrupt(t)`; giải phóng hẳn timer về pool bằng `timerEnd(t); t = nullptr;` (bắt buộc để ý trên C3 chỉ có 2 timer).
- **Giới hạn phần cứng cốt lõi cần nhớ:** Mỗi chân GPIO chỉ có **1 bit cờ trạng thái ngắt** (Hình `11.7` — bắt được 1 cạnh đến chồng lúc ISR đang chạy, nhưng mất cạnh thừa nếu có $\ge 2$ cạnh đến trước khi ISR thoát). Giữ vùng khóa `portENTER_CRITICAL` lâu làm bịt ngắt cục bộ, kẹt spinlock lõi kia và có thể kích **Interrupt Watchdog reset** (Hình `11.5`).
- **Đặc thù ngắt trên 4 board mục tiêu (`arduino-esp32 3.3.12`):**

| Board mục tiêu | Ngắt GPIO | Số Hardware Timer | Lõi chạy ISR mặc định (đăng ký trong `setup()`) | Lưu ý phần cứng đặc thù |
|---|---|---|---|---|
| **ESP32 Classic 30P** | Mọi GPIO hợp lệ | **4** (`64-bit`) | **Core 1** (tách Wi-Fi ở Core 0) | `GPIO34, 35, 36, 39` gắn ngắt được nhưng **không có pull-up/down nội** → cần trở ngoài. |
| **ESP32-S3 DevKit N16R8** & **S3 SuperMini N4R2** | Mọi GPIO hợp lệ | **4** (`54-bit`) | **Core 1** (tách Wi-Fi ở Core 0) | Tránh chân OPI PSRAM (`35–37` trên N16R8) và native USB (`19, 20`). |
| **ESP32-C3 SuperMini** | Mọi GPIO hợp lệ | **2** (`54-bit`) | **Core 0** (duy nhất) | Chia sẻ chung 1 lõi với Wi-Fi/USB/`loop()`; luôn trả timer bằng `timerEnd()`. |

### 2. Bảng tra cứu API (Arduino-ESP32 `3.3.12`, `#include <Arduino.h>`)

Tất cả các hàm cấu hình, điều khiển và vùng khóa dưới đây đều **non-blocking**.

#### Nhóm ngắt GPIO (`esp32-hal-gpio.h`, `Arduino.h`)

| API / Hằng số | Công dụng & tham số | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `attachInterruptArg(pin, isr, arg, mode)` | **Hàm đăng ký chính (khuyến nghị).** Gắn `void IRAM_ATTR isr(void *arg)` vào chân `pin` kèm con trỏ ngữ cảnh `arg`. | **Luôn gọi `pinMode()` trước.** **Bẫy `arg == nullptr` trong `3.3.12`:** nếu truyền `nullptr`, wrapper gọi `isr()` không tham số khiến `arg` chứa giá trị rác! Luôn truyền con trỏ hợp lệ (`&btn`, `&flag`, `this`). Với nút cơ học, `FALLING` vẫn bắt nhiều cạnh dội → cần debounce. |
| `detachInterrupt(pin)` | Gỡ handler, tắt wakeup và đặt kiểu ngắt về `DISABLED`. | Gọi khi ngừng dùng hẳn ngắt trên chân đó. |
| `disableInterrupt(pin)` | Tạm tắt ngắt trên chân `pin` (giữ nguyên handler đã gắn). | Chỉ ghi thanh ghi tắt ngắt → **gọi được ngay bên trong ISR** (bắt buộc để chặn bão ngắt khi dùng `ONLOW`/`ONHIGH`). |
| `enableInterrupt(pin)` | Bật lại ngắt trên chân `pin` sau khi đã tạm tắt. | Dùng spinlock nội bộ → **chỉ gọi từ `setup()` / `loop()`, không gọi trong ISR**. |
| `digitalPinToInterrupt(pin)` | Macro trả số ngắt của chân (chính `pin` nếu hợp lệ, `-1` nếu sai). | Giữ thói quen bọc chân qua macro này để rõ ý định và tương thích hệ sinh thái Arduino. |
| `RISING` / `FALLING` / `CHANGE` | Kích hoạt theo cạnh lên / cạnh xuống / cả hai cạnh. | **Lựa chọn mặc định cho đa số bài toán** (kể cả chân `INT` từ IC ngoài). Cờ 1-bit được xóa trước khi vào ISR; $\ge 2$ cạnh đến chồng trước khi ISR thoát sẽ mất cạnh thừa (Hình `11.7`). |
| `ONLOW` / `ONHIGH` (`_WE`) | Kích hoạt theo mức `LOW` / `HIGH` (bản `_WE` bật thêm đánh thức light-sleep). | Chủ yếu chỉ cần cho đánh thức light-sleep (Chương 36) hoặc đường `INT` wired-AND nhiều IC. **Bẫy bão ngắt & Watchdog reset:** chừng nào mức chưa đổi, thoát ISR là bắn lại ngay → bắt buộc gọi `disableInterrupt(pin)` trong ISR rồi bật lại từ `loop()`. |

#### Nhóm ngắt Hardware Timer (`esp32-hal-timer.h` — nối tiếp 10 hàm ở Chương 10)

| API | Công dụng & tham số | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `timerAttachInterruptArg(timer, isr, arg)` | **Hàm đăng ký chính (khuyến nghị).** Gắn `void IRAM_ATTR isr(void *arg)` kèm con trỏ `arg` cho `hw_timer_t *timer`. | Gọi sau `timerBegin(1000000)` + `timerStop()` + `timerWrite(t, 0)` và kiểm tra `timer != nullptr`. **Cùng bẫy `arg == nullptr`:** luôn truyền con trỏ hợp lệ khác `nullptr`. |
| `timerAlarm(timer, alarm_val, autoreload, reload_count)` | Đặt mốc báo thức `alarm_val` (tick), bật/tắt tự nạp lại và **giá trị thanh ghi nạp lại** `reload_count`. | **Bẫy tài liệu `3.3.12`:** `reload_count` là **giá trị đếm nạp lại**, KHÔNG phải số lần lặp! Định kì chuẩn luôn truyền **`(t, period, true, 0)`**; bắn 1 lần truyền **`(t, delay, false, 0)`**. Nếu `autoreload == true` và `alarm_val == reload_count`, driver trả lỗi âm thầm và không chạy alarm! |
| `timerDetachInterrupt(timer)` | Tắt alarm và gỡ hàm ISR khỏi `timer`. | **Không dừng bộ đếm và không giải phóng hardware timer.** Muốn trả timer về pool (đặc biệt trên C3), phải gọi thêm `timerEnd(timer); timer = nullptr;`. |

#### Nhóm thuộc tính & đồng bộ ISR ↔ `loop()` (`Arduino.h`)

| Macro / Kiểu | Công dụng | Điều kiện & ràng buộc dễ gây lỗi âm thầm |
|---|---|---|
| `IRAM_ATTR` | Đặt mã máy hàm ISR vào SRAM lệnh nội bộ (IRAM). | Chỉ gắn lên hàm ISR cực ngắn; không gắn bừa bãi lên hàm lớn để tránh cạn IRAM. |
| `volatile` | Ngăn trình biên dịch tối ưu cache biến vào thanh ghi. | **Cần nhưng chưa đủ** cho thao tác đọc-xóa hoặc struct nhiều trường — phải ghép với `portMUX_TYPE`. |
| `portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;` | Đối tượng khóa vùng tới hạn giữa ISR và `loop()`. | Hoạt động an toàn trên cả chip 2 lõi (Classic/S3) lẫn 1 lõi (C3), thay thế hoàn toàn `noInterrupts()`. |
| `portENTER_CRITICAL_ISR(&mux)` / `portEXIT_CRITICAL_ISR(&mux)` | Khóa và mở khóa vùng tới hạn **bên trong ISR**. | Chỉ dùng bản có hậu tố `_ISR` bên trong ISR; giữ thân vùng khóa `< 1 µs` (chỉ vài phép gán/cộng). |
| `portENTER_CRITICAL(&mux)` / `portEXIT_CRITICAL(&mux)` | Khóa và mở khóa vùng tới hạn **bên trong `loop()`**. | Chép dữ liệu ra biến cục bộ rồi gọi `portEXIT_CRITICAL` ngay trước khi in `Serial` hoặc tính toán; giữ lâu sẽ mất xung, kẹt spinlock và kích Watchdog (Hình `11.5`). |

> [!NOTE]
> **Hàm tiện ích rút gọn khi không truyền tham số:** Khi bạn viết hàm ISR không nhận con trỏ dữ liệu (`void IRAM_ATTR myIsr()`), Arduino-ESP32 `3.3.12` có hai bản rút gọn tương đương là `attachInterrupt(pin, myIsr, mode)` (cho GPIO) và `timerAttachInterrupt(timer, myIsr)` (cho Hardware Timer). Không dùng `nullptr` với nhóm `*Arg` để thay cho hai hàm tiện ích này.

### 3. Bảng tra cứu snippet theo nhu cầu

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| Truyền đồng bộ nhiều biến hoặc đọc-và-xóa bộ đếm giữa ISR ↔ `loop()` không mất xung | `EventState` + `portMUX_TYPE` (`portENTER_CRITICAL_ISR` / `portENTER_CRITICAL`) | An toàn trên cả 4 board (1 lõi & 2 lõi); khóa `< 1 µs`, tránh rách dữ liệu và mất xung. | 11.3 · API snippet đồng bộ `portMUX_TYPE` |
| Đếm số lần nhấn nút / xung cảm biến bằng ngắt GPIO có chống dội khóa biên `50 ms` | `IrqButtonCounter` (`attachInterruptArg` + `micros()` + `portMUX_TYPE`) | Tự gọi `pinMode()` trước khi gắn ngắt; hỗ trợ nhiều nút độc lập; bắt trọn kể cả khi `loop()` kẹt (không lọc gai nhiễu đơn). | 11.4 · Reusable snippet `IrqButtonCounter` |
| Chống dội nút nhấn bằng ngắt kiểu lấy mẫu 2 điểm `30 ms` (lọc gai nhiễu đơn lẻ) | `attachInterruptArg` + cờ `volatile bool` + `pollConfirmedButtonPress()` | Thân ISR 1 dòng; yêu cầu `loop()` đến kịp lúc trước khi thả nút và lưu ý giới hạn đánh lừa 2 điểm (Hình `11.8`). | 11.4 · Reusable snippet `pollConfirmedButtonPress()` |
| Chạy thí nghiệm bắt nút nhấn khi `loop()` bị kẹt `400 ms` + thử tạm tắt/bật ngắt | `IrqButtonCounter` + `disableInterrupt()` / `enableInterrupt()` | Chương trình hoàn chỉnh trên cả 4 board (1 LED + 1 nút nhấn, có lệnh `'b'` và `'p'`). | 11.4 · Ví dụ 1 (Complete example) |
| Khởi tạo ngắt Hardware Timer định kì đúng thứ tự không bao giờ trượt mốc alarm | Chuỗi 5 bước (`timerBegin` → `Stop` → `Write(0)` → `AttachArg` → `Alarm` → `Start`) | Chạy ở `1 MHz` (`1 µs/tick`), tương thích cả 4 board, dùng `reload_count = 0`. | 11.5 · API snippet khởi tạo 5 bước |
| Hẹn ngắt Hardware Timer bắn đúng một lần (*one-shot*) và tái sử dụng | `timerStop` + `timerWrite(t, 0)` + `timerAlarm(t, us, false, 0)` + `timerStart` | Phần cứng tự tắt alarm sau 1 lần bắn; muốn hẹn phát tiếp chỉ cần gọi lại 4 dòng này. | 11.5 · API snippet báo thức một lần |
| Tạo nhịp phần cứng `1 kHz` chính xác, xuất xung vuông và đo jitter thực tế | `HwPeriodicTicker` (`timerAttachInterruptArg` + `timerAlarm` + `portMUX_TYPE`) | Chạy độc lập trên cả 4 board; có `end()` trả timer sạch cho ESP32-C3. | 11.6 · Reusable snippet `HwPeriodicTicker` |
| Kiểm chứng ngắt Hardware Timer giữ jitter vài `µs` dù `loop()` bị `delay(200)` hay `sinf()` nặng | `HwPeriodicTicker` + đo `maxLoopGapUs` + lệnh Serial `'b'`, `'h'`, `'s'`, `'r'` | Chương trình hoàn chỉnh trên cả 4 board (chỉ cần cáp USB; tùy chọn thêm LED & que đo). | 11.6 · Ví dụ 2 (Complete example) |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| Board crash `Guru Meditation Error` hoặc `Interrupt wdt timeout` ngay khi sự kiện ngắt xảy ra | Gọi `Serial.print()`, `delay()`, `malloc()`/`String`, `dacWrite()` bên trong ISR; giữ `portENTER_CRITICAL` quá lâu (Hình `11.5`); hoặc quên `IRAM_ATTR` khi hệ thống ghi Flash/NVS. | Rút gọn ISR còn vài dòng gán/đếm có `IRAM_ATTR`; đẩy toàn bộ `Serial`, tính toán và ngoại vi chậm ra ngoài vùng khóa và về `loop()`. |
| Đếm xung nhanh bằng ngắt GPIO bị hụt xung dù đã có `portMUX_TYPE` | Có $\ge 2$ cạnh đến trước khi ISR kịp thoát (hoặc trong lúc vùng khóa giữ lâu) khiến cờ trạng thái 1-bit phần cứng bão hòa (Hình `11.7`). | Rút ngắn thân ISR và thời gian giữ khóa `< 1 µs`; nếu xung dày hàng chục kHz–MHz thì chuyển sang bộ đếm phần cứng **PCNT (Chương 19)**. |
| Dùng `ONLOW` hoặc `ONHIGH` làm board treo cứng rồi tự reset liên tục | Ngắt theo mức bắn lại không ngừng chừng nào chân còn giữ mức `LOW`/`HIGH` (*interrupt storm*). | Chuyển sang `FALLING`/`RISING` (đủ cho đa số bài toán); nếu bắt buộc dùng ngắt mức, gọi `disableInterrupt(pin)` ngay trong ISR và chỉ gọi `enableInterrupt(pin)` lại từ `loop()` khi mức đã nhả. |
| Nhấn nút vật lý 1 lần nhưng biến đếm tăng 3–7 lần | Hiện tượng dội tiếp điểm cơ học tạo nhiều cạnh `FALLING` liên tiếp trong `5–15 ms`. | Dùng lọc khóa biên `50 ms` bằng `micros()` (`IrqButtonCounter`) hoặc lấy mẫu 2 điểm `30 ms` (`pollConfirmedButtonPress()`, lưu ý giới hạn ở Hình `11.8`). |
| ISR đã đặt cờ thành `true` nhưng vòng kiểm tra trong `loop()` không bao giờ thấy | Quên từ khóa `volatile` → trình biên dịch tối ưu cache biến vào thanh ghi CPU. | Khai báo `volatile` cho mọi biến chia sẻ giữa ISR và `loop()`. |
| Đếm xung nhanh thỉnh thoảng bị hụt xung hoặc hai biến `{count, timestamp}` lệch nhau | Đã có `volatile` nhưng `loop()` đọc rồi gán `= 0` không nguyên tử, hoặc dùng `noInterrupts()` trên chip 2 lõi (Classic/S3). | Bọc đoạn đọc-xóa trong `portENTER_CRITICAL(&mux)` / `portEXIT_CRITICAL(&mux)` (và bản `_ISR` tương ứng trong ISR). |
| Truyền `timerAlarm(t, 1000, true, 5)` mong lặp 5 lần nhưng lại chạy mãi và nhanh hơn dự kiến (hoặc `reload_count == alarm_val` không chạy gì cả) | Hiểu nhầm `reload_count` là số lần lặp thay vì giá trị thanh ghi nạp lại sau mỗi báo thức (Hình `11.9`). | Với nhịp định kì, luôn truyền `reload_count = 0`; với 1 lần dùng `autoreload = false`; muốn đúng $N$ lần thì tự đếm trong ISR rồi gọi `timerStop()`. |
| Đã gọi `timerBegin(1000000)` và `timerAlarm(t, 50, true, 0)` nhưng ISR không bao giờ chạy | `timerBegin()` tự cho bộ đếm chạy ngay → trước khi tới dòng `timerAlarm()`, bộ đếm đã vượt quá `50`. | Thực hiện đúng chuỗi 5 bước: `timerStop()` và `timerWrite(t, 0)` trước khi gọi `timerAlarm()` và `timerStart()` (Hình `11.10`). |
| Dùng `attachInterruptArg()` hoặc `timerAttachInterruptArg()` với `arg = nullptr` bị lỗi lạ hoặc crash | Wrapper trong `3.3.12` kiểm tra `if (isr->arg)` — nếu `NULL` sẽ gọi hàm không tham số khiến `arg` chứa rác. | Luôn truyền con trỏ hợp lệ khác `nullptr` khi dùng `*Arg`; nếu không cần tham số thì dùng hàm tiện ích `attachInterrupt()` / `timerAttachInterrupt()`. |
| Nối nút nhấn vào `GPIO34–39` trên ESP32 Classic và gọi `pinMode(pin, INPUT_PULLUP)` nhưng ngắt bắn loạn xạ | Các chân chỉ-vào `34–39` trên Classic không có điện trở kéo nội → chân bị thả nổi Hi-Z. | Mắc điện trở pull-up `10 kΩ` ngoài lên `3,3 V` hoặc đổi sang chân có pull-up nội như `GPIO18`. |

---

Bạn vừa làm chủ cơ chế để phần cứng chủ động đánh thức CPU — từ cạnh tín hiệu trên bất kỳ chân GPIO nào cho tới nhịp báo thức chính xác microgiây của Hardware Timer, cùng đầy đủ kỷ luật an toàn để firmware không bao giờ sập vì ngắt.

Trước khi khép lại Phần II (*The Core API*), vẫn còn một cảm giác vật lý thú vị nữa được tích hợp sẵn ngay trong silicon của nhiều dòng ESP32: nhận biết một cú chạm nhẹ của ngón tay mà không cần tới nút nhấn cơ học hay tiếp điểm kim loại nào.

**Chương 12 — Touch: cảm nhận điện dung bằng ESP32.**
