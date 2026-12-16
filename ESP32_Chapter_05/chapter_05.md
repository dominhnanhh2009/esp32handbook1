# CHƯƠNG 05
# Cuộc đời của một chương trình Arduino

*The life of an Arduino program*

---

Một chiếc máy in 3D có thể hoạt động liên tục trong hàng chục giờ. Trong suốt thời gian đó, nó phải điều khiển các động cơ, duy trì nhiệt độ đầu in, theo dõi cảm biến, cập nhật màn hình và tiếp nhận thao tác của người dùng.

Ngay cả khi không có vật thể nào đang được in, bộ điều khiển vẫn phải hoạt động để chờ đợi những yêu cầu tiếp theo.

![Máy in 3D Prusa i3 đang in một chiếc lọ](images/05-01-prusa-i3.jpg)

*Hình 05.1 — Máy in 3D Prusa i3 thuộc dự án RepRap đang hoạt động, năm 2013. Ảnh: John Abella. [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:Prusa_i3_-_RepRap_3D_printer_printing.jpg).*

Đây là một đặc điểm phổ biến của chương trình dành cho hệ thống nhúng: chương trình thường không được viết để hoàn thành một công việc rồi kết thúc, mà để duy trì hoạt động của một thiết bị.

Một chương trình tính toán có thể trả về kết quả rồi thoát. Firmware của một chiếc máy in, đồng hồ điện tử hay bộ điều khiển nhiệt độ thì thường không có điểm kết thúc như vậy.

Arduino cung cấp một mô hình lập trình rất phù hợp với đặc điểm này, chỉ với hai hàm quen thuộc:

```cpp
void setup();

void loop();
```

## 05.1. Hai hàm, một vòng đời

Quay trở lại chương trình đầu tiên ở Chương 03.

```cpp
#include <Arduino.h>

uint32_t count = 0;

void setup() {
    Serial.begin(115200);
}

void loop() {
    Serial.print("Hello, ESP32! #");
    Serial.println(count++);
    delay(1000);
}
```

Khi ESP32 khởi động firmware, Arduino gọi `setup()` một lần. Sau khi hàm này kết thúc, Arduino bắt đầu gọi `loop()` liên tục.

![Vòng đời của chương trình Arduino](images/05-02-arduino-lifecycle.svg)

*Hình 05.2 — Vòng đời cơ bản của một chương trình Arduino.*

`setup()` thường được dùng để chuẩn bị các tài nguyên cần thiết cho chương trình: cấu hình GPIO, khởi tạo các bus giao tiếp, thiết lập trạng thái ban đầu của thiết bị hoặc cấp phát bộ nhớ.

`loop()` đảm nhiệm những công việc cần được thực hiện trong suốt thời gian thiết bị hoạt động.

Một firmware điển hình có thể được tổ chức như sau:

```cpp
void setup() {
    initializeHardware();
    loadSettings();
}

void loop() {
    readInputs();
    updateState();
    controlOutputs();
}
```

Các hàm trong ví dụ trên đại diện cho những thành phần do người lập trình xây dựng, không phải các API có sẵn của Arduino.

Điểm đáng chú ý là mỗi lần `loop()` kết thúc, firmware không kết thúc theo. Framework sẽ tiếp tục gọi nó.

Ngay cả một lệnh `return` bên trong `loop()` cũng chỉ kết thúc lượt gọi hiện tại.

Nếu `setup()` không bao giờ kết thúc, Arduino sẽ không tiến đến bước gọi `loop()`. Tương tự, nếu chương trình mắc kẹt trong một vòng lặp vô hạn bên trong `loop()`, framework sẽ không thể bắt đầu lượt gọi tiếp theo.

## 05.2. Under the hood — Ai gọi `loop()`?

Trong một project C++ thông thường, chúng ta đã quen với hàm `main()`.

Nhưng từ đầu cuốn sách đến giờ, chúng ta chưa từng phải viết hàm này.

Vậy chương trình Arduino thực sự bắt đầu từ đâu?

### Trước khi `setup()` được gọi

Như đã tìm hiểu ở Chương 01 và Chương 04, sau khi ESP32 được cấp nguồn hoặc reset, CPU thực hiện mã khởi động từ ROM. Bootloader tiếp tục chuẩn bị firmware và chuyển quyền thực thi sang chương trình ứng dụng.

ESP32 chạy Arduino trên nền tảng ESP-IDF của Espressif. Bên trong nền tảng này có một hệ điều hành thời gian thực nhỏ mang tên **FreeRTOS**.

Một trong những công việc của FreeRTOS là tổ chức việc thực thi các task trên CPU.

Có thể hình dung một task là một luồng thực thi có trạng thái riêng, có thể được hệ điều hành tạm dừng và tiếp tục khi thích hợp.

Trước khi chương trình Arduino bắt đầu, FreeRTOS đã được khởi động. Một task hệ thống (`main_task`) sẽ gọi hàm có tên `app_main()`. [1]

Với Arduino-ESP32, hàm này được framework cung cấp sẵn.

### `app_main()` và `loopTask`

Bên trong `app_main()`, Arduino thực hiện những bước khởi tạo cần thiết rồi tạo một FreeRTOS task có tên `loopTask`.

Chính task này sẽ thực thi `setup()` và `loop()` của chúng ta. [2]

Có thể biểu diễn phần cốt lõi của `loopTask` bằng đoạn mã giản lược sau:

```cpp
void loopTask() {
    setup();

    for (;;) {
        loop();
    }
}
```

Mã nguồn thực tế còn thực hiện một số công việc của framework giữa các lượt gọi, chẳng hạn xử lý Serial event, watchdog khi được bật và cơ chế nhường CPU định kỳ trên cấu hình FreeRTOS một core.

![Từ khởi động ESP32 đến loopTask](images/05-03-startup-loop-task.svg)

*Hình 05.3 — Từ quá trình khởi động ESP32 đến luồng thực thi chương trình Arduino. Sơ đồ đã giản lược các bước khởi tạo hệ thống.*

Như vậy, `setup()` và `loop()` không phải những hàm đặc biệt được CPU nhận diện trực tiếp. Chúng là những hàm mà Arduino framework gọi theo quy ước.

Và quan trọng hơn, chương trình Arduino của chúng ta không nhất thiết là công việc duy nhất đang diễn ra trên ESP32.

Các task hệ thống khác vẫn có thể hoạt động bên cạnh `loopTask`. Trên ESP32 Classic và ESP32-S3, hệ thống còn có thể khai thác hai CPU core. ESP32-C3 chỉ có một CPU core nhưng vẫn có thể thực thi nhiều task bằng cơ chế lập lịch.

Chúng ta sẽ trở lại với FreeRTOS, task và scheduler ở Chương 22.

## 05.3. Khi chương trình phải chờ đợi

Hãy xem lại một dòng rất quen thuộc:

```cpp
delay(1000);
```

Hàm này làm cho luồng thực thi hiện tại chờ một khoảng thời gian tương ứng với khoảng 1.000 mili giây.

Trong thời gian đó, các câu lệnh tiếp theo của chương trình chưa được thực hiện.

Nhưng CPU đang làm gì?

### Busy waiting

Một cách đơn giản để tạo khoảng thời gian chờ là liên tục kiểm tra một đồng hồ cho đến khi đủ thời gian.

![Luồng busy waiting](images/05-04a-busy-waiting.svg)

*Hình 05.4a — Busy waiting: kiểm tra đồng hồ liên tục cho đến khi đủ thời gian.*

Cách chờ này được gọi là **busy waiting**.

Luồng thực thi liên tục sử dụng thời gian CPU để kiểm tra điều kiện, mặc dù chưa có công việc hữu ích nào khác cần thực hiện.

Busy waiting có thể hữu ích trong một số tình huống cần khoảng trễ rất ngắn, nhưng sẽ gây lãng phí tài nguyên nếu dùng để chờ hàng giây.

### `delay()` trên ESP32

Arduino-ESP32 có một cách khác.

Bên dưới `delay()` là hàm `vTaskDelay()` của FreeRTOS. [3]

Thay vì liên tục kiểm tra xem đã hết thời gian hay chưa, task hiện tại được đưa vào trạng thái chờ nếu khoảng trễ tương ứng với ít nhất một tick (đơn vị thời gian lập lịch) của FreeRTOS. Trong thời gian đó, scheduler có thể phân phối CPU cho những task khác đang sẵn sàng thực thi.

![Trạng thái loopTask và hoạt động CPU trong delay](images/05-04b-delay-scheduling.svg)

*Hình 05.4b — Trong thời gian `loopTask` chờ, CPU có thể phục vụ những task khác. Khi hết khoảng chờ, task trở lại trạng thái sẵn sàng; thời điểm chạy tiếp còn tùy scheduler.*

Khi khoảng thời gian chờ kết thúc, `loopTask` trở lại trạng thái sẵn sàng thực thi. Nó sẽ tiếp tục từ vị trí sau lời gọi `delay()` khi được scheduler cấp CPU.

Do cơ chế lập lịch và độ phân giải thời gian của hệ điều hành, `delay()` không phải một công cụ tạo khoảng trễ chính xác tuyệt đối.

Điều cần ghi nhớ ở đây là:

**`delay()` chặn luồng thực thi hiện tại, nhưng không nhất thiết chặn toàn bộ ESP32.**

Tuy nhiên, nếu mọi chức năng của ứng dụng đều nằm trong `loopTask`, thì việc đưa task này vào trạng thái chờ vẫn có thể khiến toàn bộ phần ứng dụng do chúng ta viết tạm ngừng xử lý công việc.

## 05.4. Blocking và non-blocking

Giả sử chúng ta muốn xây dựng bộ điều khiển cho một thiết bị có chức năng đếm ngược.

Khi nhận được lệnh bắt đầu, thiết bị phải chờ ba giây rồi báo hoàn thành. Trong thời gian đếm ngược, người dùng vẫn có thể gửi lệnh hủy.

Để tập trung vào cấu trúc firmware, chúng ta sẽ mô phỏng thiết bị này bằng ESP32 và Serial Monitor, chưa cần kết nối linh kiện bên ngoài.

Sử dụng cấu hình board ở Chương 02 và quy trình build, upload, Serial Monitor ở Chương 03.

Quy ước hai lệnh:

| Lệnh | Chức năng |
|---|---|
| `s` | Start — bắt đầu đếm ngược |
| `x` | Cancel — hủy đếm ngược |

Để đọc lệnh từ Serial Monitor, chúng ta tạm sử dụng hai phương thức:

- `Serial.available()` kiểm tra số byte đang có sẵn để đọc.
- `Serial.read()` lấy một byte từ bộ đệm nhận.

Cơ chế giao tiếp Serial sẽ được tìm hiểu đầy đủ ở Chương 13.

### Phiên bản blocking

```cpp
#include <Arduino.h>

void setup() {
    Serial.begin(115200);
}

void loop() {
    if (Serial.available() > 0) {
        int command = Serial.read();

        if (command == 's') {
            Serial.println("START");

            delay(3000);

            Serial.println("DONE");
        }

        if (command == 'x') {
            Serial.println("Nothing to cancel");
        }
    }

    delay(10);
}
```

Mở Serial Monitor và gửi ký tự `s`.

```text
START
```

Khoảng ba giây sau:

```text
DONE
```

Chức năng đếm ngược hoạt động đúng. Tuy nhiên, nếu gửi ký tự `x` trong thời gian chờ, chương trình không thể xử lý nó ngay.

Nếu ký tự vẫn còn trong bộ đệm nhận, kết quả sẽ là:

```text
START
DONE
Nothing to cancel
```

Lệnh hủy có thể đã đến ESP32 từ trước, nhưng `loopTask` vẫn đang mắc kẹt tại bước chờ. Khi nó quay lại xử lý lệnh, quá trình đếm ngược đã hoàn thành.

Đó là vấn đề của thiết kế **blocking**: một thao tác chưa hoàn thành ngăn luồng thực thi tiếp tục xử lý những công việc khác.

Để giải quyết vấn đề, chúng ta không nhất thiết phải tạo thêm task hay sử dụng một CPU core khác.

Chúng ta có thể thay đổi cách tổ chức chương trình.

## 05.5. Đừng chờ — hãy ghi nhớ

Thay vì yêu cầu chương trình dừng lại trong ba giây, chúng ta có thể ghi nhớ rằng thiết bị đang đếm ngược và để chương trình tiếp tục làm những việc khác.

Mỗi lần `loop()` chạy, nó sẽ kiểm tra:

- Có lệnh mới từ người dùng không?
- Thiết bị có đang đếm ngược không?
- Đã đến lúc hoàn thành chưa?

Nếu chưa hết thời gian, chương trình không cần làm gì thêm với bộ đếm ngược trong lượt gọi đó. Nó sẽ kiểm tra lại ở lượt tiếp theo.

Để thực hiện điều này, chúng ta cần hai thành phần: **trạng thái của thiết bị** và **mốc thời gian bắt đầu**.

### State machine

Thiết bị có hai trạng thái:

| Trạng thái | Ý nghĩa |
|---|---|
| `IDLE` | Không có công việc đang diễn ra |
| `RUNNING` | Đang đếm ngược |

Những sự kiện khác nhau sẽ làm thiết bị chuyển từ trạng thái này sang trạng thái khác.

![State machine của bộ đếm ngược](images/05-05-countdown-state-machine.svg)

*Hình 05.5 — State machine của thiết bị đếm ngược.*

Mô hình tổ chức hành vi của hệ thống bằng các trạng thái và điều kiện chuyển trạng thái được gọi là **state machine**, hay máy trạng thái.

Một state machine không cần CPU dành riêng cho nó. Chừng nào trạng thái được lưu lại giữa các lượt gọi, chương trình có thể tạm rời khỏi công việc đang thực hiện, xử lý công việc khác rồi quay lại sau.

### Phiên bản non-blocking

Arduino cung cấp hàm `millis()`, cho phép lấy số mili giây đã trôi qua kể từ khi hệ thống bắt đầu hoạt động, dưới dạng bộ đếm thời gian.

Ở đây, chúng ta chỉ sử dụng nó để xác định khoảng thời gian đã trôi qua. Cơ chế bộ đếm, độ chính xác và xử lý tràn sẽ được giải thích ở Chương 10.

```cpp
#include <Arduino.h>

enum class State {
    IDLE,
    RUNNING
};

State state = State::IDLE;

unsigned long startedAt = 0;

constexpr unsigned long DURATION = 3000;

void setup() {
    Serial.begin(115200);
}
```

Thay vì viết tất cả hành vi của thiết bị trong `loop()`, chúng ta tách chúng thành hai công việc.

Công việc thứ nhất tiếp nhận và xử lý lệnh:

```cpp
void serviceCommands() {
    if (Serial.available() <= 0) {
        return;
    }

    int command = Serial.read();

    if (command == 's' &&
        state == State::IDLE) {

        startedAt = millis();
        state = State::RUNNING;

        Serial.println("START");
    }

    if (command == 'x') {
        if (state == State::RUNNING) {
            state = State::IDLE;

            Serial.println("CANCELLED");
        } else {
            Serial.println("Nothing to cancel");
        }
    }
}
```

Công việc thứ hai kiểm tra tiến độ đếm ngược:

```cpp
void serviceCountdown() {
    if (state == State::RUNNING &&
        millis() - startedAt >= DURATION) {

        state = State::IDLE;

        Serial.println("DONE");
    }
}
```

Cuối cùng:

```cpp
void loop() {
    serviceCommands();
    serviceCountdown();

    delay(10);
}
```

Ghép bốn đoạn mã trên theo thứ tự vào `src/main.cpp` để tạo thành một chương trình hoàn chỉnh.

Lần này, nếu gửi `s` rồi gửi `x` trước khi quá trình đếm ngược hoàn thành, kết quả sẽ là:

```text
START
CANCELLED
```

Nếu không có lệnh hủy, chương trình vẫn báo `DONE` khi hết thời gian. Hãy gửi `x` đủ sớm để vòng lặp có thể xử lý lệnh trước khi báo `DONE`.

Khoảng `delay(10)` ở cuối vòng lặp tạo một khoảng nghỉ ngắn giữa các lượt kiểm tra. Nó không phải thành phần tạo thời gian đếm ngược và có thể được điều chỉnh theo yêu cầu về tốc độ phản hồi.

Điểm khác biệt quan trọng là chương trình không còn phải chờ hết ba giây mới tiếp tục xử lý lệnh.

## 05.6. Một vòng lặp, nhiều công việc

Kỹ thuật vừa sử dụng có thể mở rộng cho nhiều thành phần của một thiết bị.

```cpp
void loop() {
    serviceButtons();
    serviceSensors();
    serviceDisplay();
    serviceMotor();
    serviceCommunication();
}
```

Mỗi thành phần kiểm tra xem mình có công việc cần thực hiện hay không. Nếu có, nó thực hiện một bước phù hợp rồi trả quyền điều khiển cho vòng lặp chính.

Đây là một dạng tổ chức firmware theo mô hình **superloop**.

![Các công việc trong một superloop](images/05-06-superloop.svg)

*Hình 05.6 — Nhiều thành phần cùng được phục vụ trong một vòng lặp.*

Nhìn từ bên ngoài, thiết bị có thể đang thực hiện nhiều chức năng đồng thời. Nhưng trong luồng thực thi này, CPU vẫn lần lượt xử lý từng thành phần.

Tốc độ phản hồi của toàn bộ hệ thống phụ thuộc vào thời gian cần thiết để hoàn thành một lượt vòng lặp.

Giả sử các thành phần có thời gian thực thi như sau:

| Công việc | Thời gian |
|---|---:|
| Kiểm tra nút nhấn | 10 µs |
| Đọc cảm biến | 100 µs |
| Cập nhật màn hình | 2.000 µs |
| Điều khiển động cơ | 20 µs |
| Xử lý giao tiếp | 50 µs |
| Tổng | 2.180 µs |

Trong mô hình đơn giản này, chương trình có thể quay lại kiểm tra nút nhấn sau mỗi khoảng 2,18 ms, chưa tính các chi phí thực thi khác.

Nhưng nếu việc cập nhật màn hình bất ngờ mất 500 ms, các thành phần còn lại cũng sẽ phải chờ.

Một state machine không tự động biến mọi thao tác thành non-blocking. Nếu bên trong một trạng thái vẫn tồn tại lời gọi hàm mất quá nhiều thời gian, vấn đề blocking vẫn còn đó.

Mô hình superloop đòi hỏi các thành phần phối hợp với nhau bằng cách sớm trả quyền điều khiển.

Đối với nhiều ứng dụng nhúng nhỏ, đây là tất cả những gì chúng ta cần.

Khi thiết bị có những yêu cầu khắt khe hơn, chẳng hạn tạo xung chính xác, phản ứng nhanh với tín hiệu bên ngoài hoặc thực thi nhiều công việc độc lập, ESP32 còn cung cấp những công cụ khác: các ngoại vi phần cứng, interrupt và FreeRTOS task.

Chúng ta sẽ lần lượt tìm hiểu chúng trong những phần tiếp theo.

## 05.7. Chuyện thật — Bên trong firmware của một máy in 3D

![Arduino Mega 2560 với board RAMPS 1.4](images/05-07-ramps-mega.jpg)

*Hình 05.7 — Arduino Mega 2560 và RAMPS 1.4, một tổ hợp bo mạch điều khiển từng được sử dụng phổ biến trong cộng đồng máy in 3D RepRap. Ảnh: Adanzinho. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:RampsyArduinoMega.JPG).*

Marlin là một firmware mã nguồn mở được phát triển cho máy in 3D. Nó điều khiển động cơ bước, bộ gia nhiệt, cảm biến, quạt, màn hình và nhiều thành phần khác của máy in.

Điều thú vị là trong mã nguồn Marlin, chúng ta cũng có thể tìm thấy hai hàm rất quen thuộc:

```cpp
void setup();
void loop();
```

Trong kiến trúc của Marlin, vòng lặp chính phối hợp hai công việc quan trọng: duy trì các hoạt động thường xuyên của máy và xử lý những lệnh G-code tiếp theo. [4]

Một hàm mang tên `idle()` được dùng để phục vụ nhiều chức năng của máy, ngay cả trong lúc một lệnh dài đang được thực hiện.

Chẳng hạn, khi máy đang chờ đầu in đạt đến nhiệt độ yêu cầu, những chức năng khác như điều khiển nhiệt độ, đọc thao tác người dùng và cập nhật giao diện vẫn cần được duy trì.

Những công việc đòi hỏi định thời chính xác hơn, chẳng hạn phát xung cho động cơ bước, được giao cho các cơ chế khác, bao gồm interrupt.

Một firmware phức tạp không nhất thiết bắt đầu bằng một kiến trúc phức tạp.

Nó có thể bắt đầu bằng một vòng lặp, sau đó mở rộng dần khi những yêu cầu thực tế vượt quá khả năng của vòng lặp đó.

## 05.8. Tổng kết và tra cứu nhanh

Arduino framework cung cấp mô hình `setup()` và `loop()` để tổ chức vòng đời của firmware. Trên ESP32, hai hàm này được thực thi bên trong một FreeRTOS task có tên `loopTask`.

Việc tổ chức ứng dụng thành những công việc ngắn và lưu lại trạng thái giữa các lượt gọi giúp một vòng lặp duy nhất phục vụ nhiều chức năng của thiết bị.

### Keywords

| Keyword | Ý nghĩa |
|---|---|
| Firmware | Chương trình điều khiển thiết bị |
| Task | Đơn vị thực thi được hệ điều hành quản lý |
| Scheduler | Thành phần lập lịch thực thi các task |
| `loopTask` | Task thực thi chương trình Arduino |
| Blocking | Chặn luồng thực thi trong khi chờ |
| Non-blocking | Không giữ luồng thực thi chờ thao tác hoàn thành |
| Busy waiting | Liên tục kiểm tra điều kiện trong khi chờ |
| State machine | Mô hình hành vi dựa trên trạng thái |
| Superloop | Vòng lặp chính phục vụ các thành phần của hệ thống |

### Quick reference

| Hàm | Vai trò |
|---|---|
| `setup()` | Được Arduino gọi một lần khi bắt đầu chương trình |
| `loop()` | Được Arduino gọi lặp lại |
| `delay(ms)` | Tạm dừng luồng thực thi hiện tại |
| `millis()` | Đọc bộ đếm thời gian theo mili giây |

---

Đến đây, chúng ta đã biết cách tổ chức những công việc bên trong ESP32. Tuy nhiên, một hệ thống nhúng không chỉ thực hiện các phép tính — nó còn phải tương tác với thế giới vật lí.

Hãy bắt đầu với giao diện phần cứng cơ bản nhất của vi điều khiển: GPIO.

**Chương 06 — GPIO Digital: từ mức điện áp đến bit logic.**
