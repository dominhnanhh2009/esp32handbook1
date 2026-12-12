# GPIO Digital

*Để chương trình bước ra khỏi con chip*

---

Một bộ vi xử lý có thể thực hiện hàng triệu phép tính mỗi giây, nhưng nếu không có cách tác động lên thế giới bên ngoài, tất cả những phép tính ấy cũng chỉ nằm trong bộ nhớ.

Hãy nhìn vào một thiết bị điện tử bất kỳ: chiếc máy giặt cần biết cửa đã đóng chưa, máy in cần phát hiện còn giấy hay không, một bộ điều khiển cần bật quạt khi nhiệt độ vượt quá giới hạn. Những công việc này không nhất thiết cần đến một giao thức truyền thông phức tạp. Đôi khi, toàn bộ thông tin cần trao đổi chỉ là một bit.

Cửa đã đóng hay chưa?

Động cơ đang chạy hay đã dừng?

Thiết bị đã sẵn sàng nhận lệnh tiếp theo chưa?

Từ những nhu cầu tưởng chừng đơn giản ấy, GPIO trở thành một trong những thành phần cơ bản nhất của vi điều khiển.

<!-- Hình 1: vị trí chèn hình, chưa dựng. -->

*Hình 1. Vi điều khiển và thế giới vật lý. Những đường tín hiệu đơn giản nối quá trình tính toán với các công tắc, đèn báo và mạch điều khiển thiết bị. Minh họa phong cách điện tử cổ điển.*

GPIO là viết tắt của *General-Purpose Input/Output* — ngõ vào/ra đa dụng. Điểm thú vị nằm ở hai chữ *đa dụng*: cùng một chân vật lý có thể được dùng để đọc trạng thái nút nhấn, điều khiển đèn LED, phát tín hiệu xung hoặc đảm nhiệm một chức năng giao tiếp khác của vi điều khiển.

Phần lớn những gì quyết định một chân GPIO sẽ làm không nằm ở dây nối bên ngoài, mà nằm trong cách chúng ta cấu hình nó bằng phần mềm.

## 1. Hai mức logic, ba trạng thái điện

Máy tính làm việc với 0 và 1. Tuy nhiên, bên ngoài chip không có những con số 0 và 1 chạy dọc theo dây dẫn. Chỉ có điện áp và dòng điện.

ESP32 biểu diễn thông tin số bằng các mức điện áp. Trong điều kiện hoạt động thông thường với nguồn logic 3,3 V:

- **LOW:** mức logic thấp, thường gần 0 V.
- **HIGH:** mức logic cao, thường gần 3,3 V.

Cần phân biệt mức logic với giá trị điện áp chính xác. Một tín hiệu không nhất thiết phải đạt đúng 3,3 V mới được nhận là HIGH. Mạch đầu vào sử dụng các ngưỡng điện áp để phân biệt hai mức logic.

![Các vùng điện áp đầu vào LOW, không xác định và HIGH](assets/gpio-digital/fig02-logic-levels.svg)

*Hình 2. Điện áp và mức logic. VIL và VIH biểu diễn các giới hạn nhận mức thấp và mức cao được bảo đảm. Hình mang tính nguyên lý, không theo tỉ lệ điện áp của một chip cụ thể.*

Ở vùng giữa hai ngưỡng, chúng ta không được bảo đảm sẽ đọc được mức logic nào. Đó cũng là lý do một mạch digital được thiết kế tốt không nên để tín hiệu của nó lơ lửng quanh ngưỡng chuyển trạng thái.

### Bên trong một chân GPIO

Để hiểu cách ESP32 tạo ra tín hiệu, hãy hình dung bên trong chân GPIO có hai công tắc điện tử.

Một công tắc nối chân với nguồn 3,3 V. Công tắc còn lại nối chân với GND.

<!-- Hình 3: vị trí chèn hình, chưa dựng. -->

*Hình 3. Mô hình đơn giản hóa tầng xuất GPIO. Hai công tắc điện tử tương ứng với các transistor điều khiển đường ra; mạch nhận tín hiệu và bảo vệ chân không được vẽ trong hình.*

Khi công tắc phía trên đóng, GPIO được kéo lên nguồn. Nó ở mức HIGH và có thể cấp dòng điện cho tải bên ngoài (*source current*).

Khi công tắc phía dưới đóng, GPIO được kéo xuống GND. Nó ở mức LOW và có thể nhận dòng điện từ mạch bên ngoài (*sink current*).

Cách sử dụng hai transistor để chủ động tạo cả mức HIGH lẫn LOW được gọi là **push-pull**.

Còn nếu cả hai công tắc cùng mở thì sao?

Lúc này, tầng xuất không chủ động áp đặt mức điện áp lên chân GPIO. Chân ở trạng thái trở kháng cao, hay **High Impedance — Hi-Z**. Nếu mạch đầu vào được bật, ESP32 có thể quan sát điện áp do thiết bị bên ngoài đặt lên chân đó mà không cần chủ động điều khiển đường dây.

Hi-Z không phải mức logic thứ ba. Nó là trạng thái điện của tầng xuất. Một chân đang ở Hi-Z vẫn có thể được đọc thành HIGH hoặc LOW tùy điện áp bên ngoài.

Phân biệt được ba trạng thái này, chúng ta đã có nền tảng để hiểu không chỉ GPIO mà còn cả những giao thức như I²C, SPI và các đường dữ liệu dùng chung sau này.

## 2. Khi ESP32 lắng nghe thế giới

Giả sử chúng ta muốn ESP32 biết một nút nhấn đang được giữ hay đã được thả ra.

Cách nối dây đầu tiên có thể nghĩ đến là thế này:

<!-- Hình 4: vị trí chèn hình, chưa dựng. -->

*Hình 4. Một nút nhấn được nối trực tiếp với GPIO. Khi thả nút, không có thành phần nào xác định điện áp trên đường tín hiệu.*

Khi nút được nhấn, chân GPIO nhận điện áp 3,3 V. Mọi thứ diễn ra đúng như dự đoán.

Nhưng khi thả nút, đường dây không được nối với nguồn cũng chẳng được nối với GND. Nó đang *floating* — thả nổi.

Một chân đầu vào thả nổi có thể chịu ảnh hưởng từ điện tích còn lưu trên điện dung ký sinh, nhiễu điện từ hoặc thậm chí từ bàn tay đang đến gần dây dẫn. ESP32 có thể đọc được HIGH, LOW hoặc liên tục chuyển qua lại giữa hai trạng thái.

Muốn một tín hiệu đáng tin cậy, chúng ta phải xác định nó sẽ ở mức nào ngay cả khi không có thiết bị chủ động điều khiển.

### Pull-up và pull-down

Một điện trở nối đường tín hiệu với GND sẽ tạo ra mức LOW mặc định. Khi nút được nhấn, kết nối trực tiếp với 3,3 V sẽ đưa đường tín hiệu lên HIGH.

Điện trở này được gọi là **pull-down resistor**.

Nếu đảo vị trí nguồn và GND, chúng ta có một mạch **pull-up**: đường tín hiệu mặc định ở HIGH và được đưa xuống LOW khi nhấn nút.

<!-- Hình 5: vị trí chèn hình, chưa dựng. -->

*Hình 5. Hai cách tạo mức logic mặc định cho một đường tín hiệu.*

Tại sao không nối trực tiếp GPIO với GND thay vì sử dụng điện trở pull-down?

Bởi vì khi nhấn nút, chúng ta sẽ nối trực tiếp nguồn 3,3 V với GND. Điện trở vừa tạo mức logic mặc định, vừa giới hạn dòng điện khi có một kết nối khác thay đổi mức logic đó.

Với điện trở 10 kΩ và nguồn 3,3 V, dòng điện qua điện trở khi nhấn nút chỉ khoảng 0,33 mA.

ESP32 còn cung cấp các điện trở pull-up và pull-down bên trong nhiều chân GPIO. Chúng có giá trị tương đối lớn, thường ở mức vài chục kΩ, và có thể được bật bằng phần mềm. Với nút nhấn đặt gần board, điện trở bên trong thường đã đủ để sử dụng.

Điều này có nghĩa là một nút nhấn và hai sợi dây cũng có thể trở thành một thiết bị nhập liệu hoàn chỉnh.

### Active HIGH và Active LOW

Trong mạch pull-down, nút nhấn hoạt động khi tín hiệu lên HIGH. Ta gọi đó là tín hiệu **active HIGH**.

Trong mạch pull-up, nút nhấn hoạt động khi tín hiệu xuống LOW. Ta gọi đó là tín hiệu **active LOW**.

Đây là hai quy ước xuất hiện rất thường xuyên trên sơ đồ mạch và datasheet.

Các tín hiệu như `RESET_N`, `CS_N` hay `/RESET` thường được đặt tên để biểu thị chúng hoạt động ở mức LOW. Chẳng hạn, một chip có chân `/RESET` có thể được đưa vào trạng thái reset bằng cách kéo chân đó xuống GND.

Logic 0 không đồng nghĩa với tắt. Logic 1 cũng không nhất thiết có nghĩa là bật. Ý nghĩa của tín hiệu do người thiết kế hệ thống quyết định.

---

## 3. Những chân GPIO trên ESP32

<!-- Hình 6: vị trí chèn hình, chưa dựng. -->

*Hình 6. Minh họa cấu trúc một ESP32 development board. Đây không phải sơ đồ pinout.*

ESP32 có một kiến trúc GPIO khá linh hoạt. Thông qua IO MUX và GPIO Matrix, nhiều tín hiệu từ các khối ngoại vi bên trong chip có thể được định tuyến đến những chân phù hợp.

Nhưng linh hoạt không có nghĩa là mọi chân đều giống nhau.

Một số chân được dùng để kết nối bộ nhớ flash hoặc PSRAM. Một số tham gia quyết định chế độ khởi động. Một số kết nối với phần cứng có sẵn trên board, chẳng hạn LED, USB hoặc bộ chuyển đổi USB–UART. Một số chỉ có khả năng làm đầu vào.

Vì thế, trước khi chọn chân, cần phân biệt ba thứ thường được gọi chung là ESP32:

**Chip** là vi mạch ESP32 thực sự.

**Module** chứa chip cùng với những thành phần như flash, thạch anh và antenna.

**Development board** đưa các chân của module ra ngoài, bổ sung nguồn, USB, nút nhấn và những thành phần hỗ trợ phát triển.

Hai development board sử dụng cùng một dòng chip vẫn có thể có cách bố trí chân và phần cứng ngoại vi khác nhau.

### Chọn chân cho chương này

Chúng ta sẽ sử dụng ba chân GPIO thông thường, không cần đến các chức năng ngoại vi đặc biệt.

| Development board | LED | Tín hiệu A | Tín hiệu B |
|---|---|---|---|
| ESP32-DevKitC V4, WROOM-32 | 23 | 18 | 19 |
| ESP32-S3-DevKitC-1 | 4 | 5 | 6 |
| ESP32-C3-DevKitM-1 | 3 | 10 | 1 |

Đây là các lựa chọn cho thí nghiệm trong chương, không phải chân LED hay nút nhấn mặc định của những board trên.

Với ESP32 classic, các GPIO từ 34 đến 39 chỉ có khả năng làm đầu vào và không có pull-up/pull-down nội bộ. Chúng phù hợp với một số ứng dụng đọc tín hiệu nhưng không thể dùng để trực tiếp điều khiển LED.

Trên ESP32-S3, GPIO46 cũng chỉ có khả năng làm đầu vào.

Những chân ảnh hưởng đến chế độ khởi động cần được chú ý hơn khi nối với thiết bị bên ngoài.

| Dòng chip | Strapping pins |
|---|---|
| ESP32 classic | GPIO0, 2, 5, 12, 15 |
| ESP32-S3 | GPIO0, 3, 45, 46 |
| ESP32-C3 | GPIO2, 8, 9 |

*Strapping pins* là những chân được chip đọc trong quá trình khởi động để lựa chọn một số cấu hình phần cứng. Chúng vẫn có thể được sử dụng như GPIO sau khi khởi động, nhưng mạch bên ngoài không được vô tình ép chúng vào trạng thái khởi động không mong muốn.

Một nguyên tắc quan trọng khác: GPIO của ESP32 sử dụng logic 3,3 V. Không đưa trực tiếp tín hiệu 5 V vào chân GPIO chỉ vì development board có chân cấp nguồn mang nhãn `5V` hoặc `VIN`.

Điện áp cấp nguồn cho board và điện áp logic của chip là hai chuyện khác nhau.

### Chuẩn bị môi trường lập trình

Các chương trình trong chương sử dụng Arduino framework. Hãy xem mục cấu hình PlatformIO và pin map dành cho development board tương ứng ở phần đầu sách. Các ví dụ bên dưới dùng số GPIO của ESP32 classic; nếu sử dụng ESP32-S3 hoặc ESP32-C3, thay số GPIO theo bảng ở trên.

Khi dùng Serial Monitor, đặt tốc độ 115200 baud; với những board có nhiều cổng USB, sử dụng cổng USB–UART cho các ví dụ này.

---

## 4. Điều khiển chân GPIO bằng Arduino

Chúng ta đã biết một GPIO có thể chủ động tạo điện áp hoặc quan sát điện áp từ bên ngoài. Arduino cung cấp ba hàm cơ bản để thực hiện những công việc ấy.

Hãy bắt đầu với một nhiệm vụ đơn giản: bật một LED.

### `pinMode()` — quyết định vai trò của chân

```cpp
pinMode(23, OUTPUT);
```

Hàm này cấu hình GPIO23 thành ngõ ra.

Ngược lại:

```cpp
pinMode(23, INPUT);
```

GPIO23 được cấu hình để nhận tín hiệu.

Ngoài hai chế độ cơ bản, Arduino-ESP32 còn hỗ trợ một số lựa chọn hữu ích:

| Mode | Hoạt động |
|---|---|
| `INPUT` | Đọc tín hiệu, không bật điện trở kéo nội bộ. |
| `INPUT_PULLUP` | Đầu vào có pull-up nội bộ. |
| `INPUT_PULLDOWN` | Đầu vào có pull-down nội bộ. |
| `OUTPUT` | Đầu ra push-pull. |
| `OUTPUT_OPEN_DRAIN` | Đầu ra open-drain. |

Các chế độ phải phù hợp với khả năng phần cứng của chân được chọn.

`pinMode()` không trả về giá trị. Nó thay đổi cách phần cứng của GPIO hoạt động.

### `digitalWrite()` — thay đổi mức logic

Sau khi cấu hình chân thành `OUTPUT`, chúng ta có thể yêu cầu nó tạo ra một mức logic:

```cpp
digitalWrite(23, HIGH);
```

Hoặc:

```cpp
digitalWrite(23, LOW);
```

Trong chế độ push-pull, hai lệnh tương ứng với việc chủ động kéo đầu ra lên nguồn hoặc xuống GND.

Điều đáng chú ý là ESP32 sẽ duy trì trạng thái đầu ra đó sau khi hàm kết thúc. CPU không cần liên tục thực thi `digitalWrite()` để giữ LED sáng.

### `digitalRead()` — quan sát mức logic

Để đọc điện áp từ một chân đã được cấu hình làm đầu vào:

```cpp
int level = digitalRead(18);
```

Giá trị trả về là `HIGH` hoặc `LOW`, tương ứng với mức logic mà mạch đầu vào nhận được tại thời điểm đọc.

```cpp
if (digitalRead(18) == LOW) {
    // Xử lý tín hiệu mức thấp
}
```

`digitalRead()` không cho biết điện áp chính xác trên chân là bao nhiêu. Nếu mục tiêu là phân biệt 1,2 V với 1,5 V, chúng ta cần đến ADC — bộ chuyển đổi analog sang digital.

### 4.1. Ví dụ: Hello, physical world!

Trong lập trình máy tính, chương trình đầu tiên thường in ra dòng chữ `Hello, World!`.

Trong thế giới vi điều khiển, lời chào ấy thường xuất hiện dưới dạng một LED nhấp nháy.

![Mạch LED active HIGH nối GPIO23 qua điện trở 330 ohm](assets/gpio-digital/fig07-led.svg)

*Hình 7. LED đỏ thông thường mắc nối tiếp với điện trở 330 Ω. Anode hướng về GPIO, cathode hướng về GND.*

Điện trở 330 Ω giới hạn dòng điện qua LED xuống mức vài miliampe, phù hợp với một đèn báo nhỏ.

Không mắc động cơ, cuộn relay hoặc tải công suất lớn trực tiếp theo cách này. GPIO là chân tín hiệu với khả năng cấp và hút dòng giới hạn, không phải một cổng cấp nguồn công suất.

`main.cpp`

```cpp
#include <Arduino.h>

constexpr int LED_PIN = 23;

// Cấu hình phần cứng
void setup() {
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, LOW);
}

// Nhấp nháy LED
void loop() {
    digitalWrite(LED_PIN, HIGH);
    delay(500);

    digitalWrite(LED_PIN, LOW);
    delay(500);
}
```

Sau khi nạp chương trình, LED sẽ sáng trong 500 ms và tắt trong 500 ms, lặp đi lặp lại.

<!-- Hình 8: vị trí chèn hình, chưa dựng. -->

*Hình 8. Dạng tín hiệu lý tưởng trên GPIO23. Chu kỳ khoảng 1 giây, tần số khoảng 1 Hz.*

Thực ra, chúng ta vừa tạo ra một tín hiệu xung vuông. LED chỉ là phương tiện giúp mắt người quan sát tín hiệu đó.

Nếu thay khoảng thời gian 500 ms thành 1 ms, LED sẽ nhấp nháy khoảng 500 lần mỗi giây và mắt người khó nhận ra từng lần bật tắt. Một tín hiệu như vậy có thể được sử dụng để điều khiển độ sáng hoặc làm đầu vào cho một mạch điện tử khác.

Tuy nhiên, với những tín hiệu cần tần số và độ chính xác cao, ESP32 có các khối ngoại vi chuyên dụng để tạo xung mà không cần CPU gọi `digitalWrite()` liên tục. Chúng ta sẽ gặp chúng khi tìm hiểu PWM và timer.

## 5. Từ một mức logic đến một sự kiện

Hãy bổ sung một nút nhấn vào mạch LED vừa thực hiện.

Thay vì sử dụng thêm một điện trở bên ngoài, lần này chúng ta sẽ sử dụng pull-up có sẵn bên trong ESP32.

![Mạch nút nhấn sử dụng pull-up nội bộ và LED](assets/gpio-digital/fig09-button-led.svg)

*Hình 9. Nút nhấn nối GPIO18 với GND. Điện trở pull-up nét đứt nằm bên trong ESP32, không cần mắc thêm trên breadboard.*

Cấu hình đầu vào:

```cpp
pinMode(18, INPUT_PULLUP);
```

Đọc nút nhấn:

```cpp
bool pressed = (digitalRead(18) == LOW);
```

Và nếu muốn LED sáng trong suốt thời gian giữ nút, chỉ cần:

```cpp
digitalWrite(23, pressed ? HIGH : LOW);
```

Nhưng nếu muốn mỗi lần nhấn nút sẽ đảo trạng thái của LED thì sao?

Thoạt nhìn, đoạn code sau có vẻ hợp lý:

```cpp
if (digitalRead(18) == LOW) {
    ledOn = !ledOn;
    digitalWrite(23, ledOn);
}
```

Vấn đề là `loop()` không đợi chúng ta thả tay ra.

Trong khoảng thời gian giữ nút, chương trình có thể thực hiện đoạn code này hàng nghìn lần. LED sẽ bị đảo trạng thái liên tục, và trạng thái cuối cùng gần như không thể đoán trước bằng mắt.

Điều chúng ta thực sự muốn phát hiện không phải là nút *đang được nhấn*, mà là thời điểm nút *bắt đầu được nhấn*.

### Edge detection

Một tín hiệu digital có hai loại chuyển trạng thái:

![Cạnh lên và cạnh xuống của tín hiệu số](assets/gpio-digital/fig10-edges.svg)

*Hình 10. Cạnh lên (rising edge) và cạnh xuống (falling edge).*

Đối với nút nhấn active LOW, nhấn nút tạo cạnh xuống, thả nút tạo cạnh lên.

Để phát hiện một cạnh, chúng ta chỉ cần ghi nhớ trạng thái ở lần đọc trước rồi so sánh với trạng thái hiện tại.

```cpp
if (previous == HIGH && current == LOW) {
    // Vừa xuất hiện cạnh xuống
}

previous = current;
```

Bằng cách này, một trạng thái LOW kéo dài sẽ không bị hiểu thành nhiều sự kiện riêng biệt.

Kỹ thuật phát hiện cạnh xuất hiện ở khắp nơi trong điện tử số: đếm xung encoder, đọc tín hiệu cảm biến tốc độ, nhận tín hiệu báo hoàn thành từ thiết bị ngoại vi và đồng bộ hoạt động giữa các mạch.

Tuy nhiên, nút nhấn cơ khí còn một món quà nhỏ dành cho chúng ta.

### Contact bounce — khi một lần nhấn trở thành nhiều lần nhấn

Các tiếp điểm kim loại bên trong nút nhấn không phải lúc nào cũng tiếp xúc ổn định ngay lập tức. Khi va vào nhau, chúng có thể đóng rồi mở lại nhiều lần trong một khoảng thời gian rất ngắn.

Đối với ngón tay, đó là một lần nhấn.

Đối với ESP32, đó có thể là cả một chuỗi xung.

![Tín hiệu lý tưởng, dội tiếp điểm và kết quả debounce](assets/gpio-digital/fig11-debounce.svg)

*Hình 11. Tín hiệu từ nút nhấn cơ khí và tín hiệu sau khi debounce. Hình không theo tỉ lệ thời gian.*

Để xử lý hiện tượng này, chúng ta sẽ chỉ công nhận một trạng thái mới nếu nó được quan sát là ổn định liên tục trong ít nhất 20 ms.

Kỹ thuật này gọi là **debouncing**.

### 5.1. Ví dụ: công tắc điện tử

Sử dụng mạch ở Hình 9, mỗi lần nhấn nút sẽ đảo trạng thái của LED đúng một lần.

```cpp
#include <Arduino.h>

constexpr int LED_PIN = 23;
constexpr int BUTTON_PIN = 18;

constexpr uint32_t DEBOUNCE_MS = 20;

bool ledOn = false;

int lastRaw;
int stableState;
uint32_t changedAt;

// Cấu hình phần cứng
void setup() {
    pinMode(LED_PIN, OUTPUT);
    pinMode(BUTTON_PIN, INPUT_PULLUP);

    digitalWrite(LED_PIN, LOW);

    lastRaw = digitalRead(BUTTON_PIN);
    stableState = lastRaw;
    changedAt = millis();
}

void loop() {
    int raw = digitalRead(BUTTON_PIN);
    uint32_t now = millis();

    // Phát hiện thay đổi tín hiệu thô
    if (raw != lastRaw) {
        lastRaw = raw;
        changedAt = now;
    }

    // Chỉ chấp nhận trạng thái đã ổn định
    if (raw != stableState &&
        now - changedAt >= DEBOUNCE_MS) {

        stableState = raw;

        // Cạnh xuống: nút vừa được nhấn
        if (stableState == LOW) {
            ledOn = !ledOn;
            digitalWrite(LED_PIN, ledOn);
        }
    }
}
```

Giữ nút trong 5 giây hay 50 giây cũng chỉ làm LED đổi trạng thái một lần. Khi thả nút, chương trình ghi nhận sự thay đổi nhưng không đảo LED. Lần nhấn tiếp theo sẽ đảo trạng thái một lần nữa.

Nếu giữ nút ngay từ lúc ESP32 khởi động, chương trình coi đó là trạng thái ban đầu và đợi lần nhấn mới.

Ở đây, `millis()` cho biết thời gian tính bằng mili giây kể từ khi chương trình bắt đầu hoạt động. Thay vì dừng chương trình bằng `delay(20)`, chúng ta sử dụng nó để xác định tín hiệu đã ổn định trong bao lâu.

ESP32 vẫn có thể thực hiện những công việc khác trong thời gian chờ.

### Nếu không muốn liên tục đọc chân GPIO?

Những ví dụ trên sử dụng phương pháp *polling*: CPU chủ động kiểm tra trạng thái chân theo từng vòng lặp.

Đối với một nút nhấn, polling thường đủ nhanh. Nhưng nếu tín hiệu đến từ một cảm biến phát ra những xung rất ngắn, cạnh tín hiệu có thể xuất hiện rồi biến mất giữa hai lần đọc.

ESP32 hỗ trợ cơ chế **interrupt** — ngắt phần cứng — để xử lý những tình huống như vậy.

Arduino-ESP32 cho phép đăng ký một hàm xử lý khi GPIO xuất hiện cạnh tín hiệu:

```cpp
attachInterrupt(pin, handler, FALLING);
```

`handler` là hàm được gọi khi sự kiện xảy ra. Ba lựa chọn thường gặp là `RISING`, `FALLING` và `CHANGE`.

Có thể hủy đăng ký bằng:

```cpp
detachInterrupt(pin);
```

Hàm xử lý ngắt nên thực hiện công việc ngắn gọn, chẳng hạn ghi nhận một sự kiện để chương trình chính xử lý sau. Không nên đặt các thao tác chờ dài hay in Serial trực tiếp trong hàm ngắt.

Interrupt giúp CPU phát hiện sự kiện mà không cần liên tục polling, nhưng không tự giải quyết contact bounce. Một nút nhấn có nhiều cạnh giả vẫn có thể tạo ra nhiều ngắt.

---

## 6. Không phải lúc nào HIGH cũng có nghĩa là kéo lên nguồn

Hãy tưởng tượng hai ESP32 cùng kết nối vào một đường tín hiệu.

ESP32 thứ nhất cấu hình chân là `OUTPUT` và đưa nó lên HIGH. ESP32 thứ hai cũng cấu hình chân là `OUTPUT`, nhưng lại kéo nó xuống LOW.

<!-- Hình 12: vị trí chèn hình, chưa dựng. -->

*Hình 12. Hai đầu ra push-pull áp đặt hai mức logic đối nghịch lên cùng một đường dây.*

Bây giờ, thay vì giao tiếp với nhau, hai ESP32 đang cố gắng biến nhau thành tải điện.

Một transistor nối đường dây với 3,3 V, transistor còn lại nối đường dây với GND. Dòng điện có thể vượt quá giới hạn cho phép của tầng xuất và làm hỏng chân GPIO.

Để nhiều thiết bị có thể dùng chung một đường tín hiệu, một giải pháp là chỉ cho phép chúng chủ động kéo đường xuống LOW. Khi muốn tạo HIGH, tất cả thiết bị sẽ nhả đường dây và để điện trở pull-up làm phần việc còn lại.

Đó là nguyên lý của **open-drain**.

<!-- Hình 13: vị trí chèn hình, chưa dựng. -->

*Hình 13. Một đường tín hiệu open-drain dùng chung. Chỉ cần một thiết bị kéo xuống, toàn bộ đường tín hiệu sẽ ở LOW. Các GND trong hình được nối chung.*

Trên Arduino-ESP32:

```cpp
pinMode(23, OUTPUT_OPEN_DRAIN);
```

Kéo đường tín hiệu xuống LOW:

```cpp
digitalWrite(23, LOW);
```

Nhả đường tín hiệu:

```cpp
digitalWrite(23, HIGH);
```

Lệnh cuối cùng khá thú vị. Mặc dù có chữ `HIGH`, trong chế độ open-drain, ESP32 không chủ động tạo điện áp 3,3 V. Nó chỉ ngừng kéo đường dây xuống GND.

Nếu một thiết bị khác vẫn kéo LOW, đường tín hiệu tiếp tục ở LOW.

| ESP32 A | ESP32 B | Đường tín hiệu |
|---|---|---|
| Nhả | Nhả | HIGH |
| Nhả | Kéo LOW | LOW |
| Kéo LOW | Nhả | LOW |
| Kéo LOW | Kéo LOW | LOW |

Nhìn bảng này, người đã học các cổng logic có thể nhận ra đặc điểm của phép AND theo quy ước logic dương. Vì vậy, cấu trúc này còn được gọi là *wired-AND*.

Đây cũng là một trong những ý tưởng phần cứng quan trọng đứng sau bus I²C. Chúng ta sẽ gặp lại nó khi nhiều chip cần thay phiên nhau điều khiển chung một đường dữ liệu.

## 7. Khi hai ESP32 cần làm việc cùng nhau

Cho đến đây, chúng ta đã sử dụng GPIO để điều khiển đèn và đọc nút nhấn. Nhưng một đường tín hiệu digital còn có thể mang một ý nghĩa lớn hơn nhiều so với bật hoặc tắt.

Giả sử ESP32 A cần yêu cầu ESP32 B thực hiện một công việc mất khoảng 600 ms.

A có thể đưa một chân lên HIGH để ra lệnh cho B bắt đầu. Nhưng làm thế nào để A biết B đã hoàn thành?

Chờ đúng 600 ms bằng `delay()` là một giải pháp có vẻ hợp lý, cho đến ngày B cần nhiều thời gian hơn dự kiến.

Thay vì phỏng đoán, tại sao không để B tự báo lại?

### Digital Task Module — DTM-01

<!-- Hình 14: vị trí chèn hình, chưa dựng. -->

*Hình 14. DTM-01, một module giả tưởng được xây dựng để minh họa giao tiếp bằng GPIO. Chúng ta sẽ sử dụng một ESP32 thứ hai để mô phỏng module này.*

DTM-01 có hai đường tín hiệu điều khiển:

| Chân | Hướng đối với module | Chức năng |
|---|---|---|
| `REQ` | Input | Request — yêu cầu bắt đầu công việc. |
| `ACK` | Output | Acknowledge — báo công việc đã hoàn thành. |
| `GND` | — | Mass chung. |
| `3V3` | — | Nguồn logic của module giả tưởng. |

Trong ví dụ mô phỏng, mỗi ESP32 được cấp nguồn riêng bằng USB, vì vậy không cần nối hai chân nguồn 3,3 V với nhau.

Công việc bên trong module có thể là bất cứ thứ gì: thu thập dữ liệu, kiểm tra cảm biến hoặc xử lý một phép tính. Để dễ quan sát, DTM-01 của chúng ta sẽ bật LED trong 600 ms để biểu thị nó đang làm việc.

### Đặc tả hoạt động

Khi không có yêu cầu, `REQ` và `ACK` đều ở LOW.

Khi bộ điều khiển đưa `REQ` lên HIGH, module bắt đầu công việc. Sau khi hoàn thành, module đưa `ACK` lên HIGH và giữ nguyên trạng thái đó.

Bộ điều khiển nhận được `ACK`, đưa `REQ` xuống LOW. Module nhận ra yêu cầu đã được thu hồi và đưa `ACK` xuống LOW.

Cả hai trở về trạng thái ban đầu, sẵn sàng cho một yêu cầu mới.

<!-- Hình 15: vị trí chèn hình, chưa dựng. -->

*Hình 15. Quá trình trao đổi yêu cầu và phản hồi giữa hai ESP32. Các khoảng thời gian phản hồi ngắn được kéo dài trong hình để dễ quan sát.*

Quá trình hai thiết bị xác nhận trạng thái của nhau được gọi là **handshake**.

Điểm hay của cách này là module có thể làm việc trong 600 ms, 800 ms hay lâu hơn mà không cần sửa bộ điều khiển, miễn là nó hoàn thành trong khoảng thời gian chờ được quy định.

### Hardware setup

<!-- Hình 16: vị trí chèn hình, chưa dựng. -->

*Hình 16. Kết nối hai ESP32 classic. Mỗi đường tín hiệu có điện trở pull-down 10 kΩ ở phía nhận. LED của ESP32 B sử dụng mạch GPIO23 ở Hình 7.*

Hai điện trở pull-down giữ đường tín hiệu ở LOW khi tầng xuất của board bên kia đang ở trạng thái trở kháng cao trong quá trình reset.

Cả hai board cần có GND chung và được cấp nguồn khi thực hiện thí nghiệm.

Nếu sử dụng ESP32-S3 hoặc C3, thay GPIO18 và GPIO19 bằng hai chân tín hiệu A, B trong bảng ở đầu chương.

### Chương trình ESP32 B — module

Module có ba trạng thái hoạt động:

![State machine của module DTM-01](assets/gpio-digital/fig17-dtm-state-machine.svg)

*Hình 17. State machine của DTM-01.*

Cách biểu diễn một thiết bị bằng các trạng thái và điều kiện chuyển trạng thái được gọi là *state machine*. Đối với những thiết bị có hành vi được xác định rõ ràng, đây là một cách rất tự nhiên để tổ chức chương trình.

```cpp
#include <Arduino.h>

constexpr int REQ_PIN = 18;
constexpr int ACK_PIN = 19;
constexpr int LED_PIN = 23;

constexpr uint32_t WORK_MS = 600;

enum State {
    IDLE,
    WORKING,
    DONE
};

State state = IDLE;
uint32_t startedAt;

// Cấu hình giao diện của module
void setup() {
    pinMode(REQ_PIN, INPUT);
    pinMode(ACK_PIN, OUTPUT);
    pinMode(LED_PIN, OUTPUT);

    digitalWrite(ACK_PIN, LOW);
    digitalWrite(LED_PIN, LOW);
}

void loop() {
    bool request =
        digitalRead(REQ_PIN) == HIGH;

    switch (state) {

        // Chờ yêu cầu mới
        case IDLE:
            if (request) {
                startedAt = millis();
                digitalWrite(LED_PIN, HIGH);
                state = WORKING;
            }
            break;

        // Thực hiện công việc
        case WORKING:
            if (!request) {
                digitalWrite(LED_PIN, LOW);
                state = IDLE;
            }
            else if (millis() - startedAt
                     >= WORK_MS) {
                digitalWrite(LED_PIN, LOW);
                digitalWrite(ACK_PIN, HIGH);
                state = DONE;
            }
            break;

        // Giữ ACK cho đến khi REQ về LOW
        case DONE:
            if (!request) {
                digitalWrite(ACK_PIN, LOW);
                state = IDLE;
            }
            break;
    }
}
```

Nếu `REQ` bị giữ ở HIGH trong 10 giây, module cũng chỉ thực hiện công việc một lần. Trạng thái `DONE` ngăn việc thực thi lại yêu cầu cũ.

Đây chính là lợi ích của việc xác định rõ trạng thái hoạt động thay vì chỉ viết một chuỗi lệnh bật tắt GPIO.

### Chương trình ESP32 A — controller

ESP32 A cần yêu cầu module thực hiện công việc, sau đó chờ `ACK`.

Nhưng chúng ta không muốn ESP32 A chờ mãi mãi nếu chẳng may dây tín hiệu bị tuột khỏi breadboard.

Hàm `waitLevel()` dưới đây sẽ chờ một chân đạt đến mức logic mong muốn trong một khoảng thời gian giới hạn.

```cpp
#include <Arduino.h>

constexpr int REQ_PIN = 18;
constexpr int ACK_PIN = 19;

constexpr uint32_t TIMEOUT_MS = 1500;

// Chờ một mức logic trong thời gian giới hạn
bool waitLevel(int pin, int level,
               uint32_t timeout) {

    uint32_t start = millis();

    while (digitalRead(pin) != level) {
        if (millis() - start >= timeout) {
            return false;
        }
        delay(1);
    }

    return true;
}

// Gửi yêu cầu tới module
bool runModule() {

    // Module phải đang ở trạng thái rảnh
    if (!waitLevel(ACK_PIN, LOW, 1000)) {
        return false;
    }

    // Bắt đầu công việc
    digitalWrite(REQ_PIN, HIGH);

    // Chờ module báo hoàn thành
    bool completed = waitLevel(
        ACK_PIN, HIGH, TIMEOUT_MS
    );

    // Thu hồi yêu cầu, kể cả khi timeout
    digitalWrite(REQ_PIN, LOW);

    // Chờ module trở về trạng thái rảnh
    bool idle = waitLevel(
        ACK_PIN, LOW, 1000
    );

    return completed && idle;
}

void setup() {
    Serial.begin(115200);

    pinMode(REQ_PIN, OUTPUT);
    pinMode(ACK_PIN, INPUT);

    digitalWrite(REQ_PIN, LOW);
}

void loop() {
    Serial.println("Starting task...");

    if (runModule()) {
        Serial.println("Task completed.");
    } else {
        Serial.println("Module error.");
    }

    delay(2000);
}
```

Nạp chương trình tương ứng vào từng ESP32. Sau đó mở Serial Monitor của ESP32 A.

Khi hệ thống hoạt động bình thường, LED trên ESP32 B sẽ sáng trong khoảng 600 ms rồi tắt. Serial Monitor của A hiển thị:

```text
Starting task...
Task completed.

Starting task...
Task completed.
```

Chúng ta vừa xây dựng một giao diện điều khiển thiết bị bằng hai chân GPIO, không cần UART, SPI hay I²C.

### Thử làm cho module gặp lỗi

Một module chỉ thực sự thú vị khi chúng ta biết nó sẽ làm gì trong những tình huống ngoài dự kiến.

| Thí nghiệm | Kết quả dự kiến |
|---|---|
| Giữ `REQ` ở HIGH | Module thực hiện công việc một lần, giữ `ACK` ở HIGH. |
| Ngắt dây `REQ` | Module không nhận được yêu cầu. Controller timeout. |
| Ngắt dây `ACK` | Controller không nhận được phản hồi và báo lỗi. |
| Tăng `WORK_MS` lên 1000 | Hệ thống vẫn hoạt động. |
| Tăng `WORK_MS` lên 2000 | Controller timeout, thu hồi yêu cầu; module hủy công việc mô phỏng. |

Lưu ý rằng mất tín hiệu `ACK` không nhất thiết có nghĩa là module chưa thực hiện công việc. Nó có thể đã hoàn thành nhưng phản hồi không đến được controller. Vì thế, giao diện đơn giản này chưa có cơ chế bảo đảm một công việc chỉ được thực hiện đúng một lần khi xảy ra lỗi hoặc reset.

Đối với những ứng dụng như ghi dữ liệu hoặc điều khiển cơ cấu cơ khí, sự khác biệt ấy rất quan trọng.

Khi thiết kế các giao thức truyền thông phức tạp hơn, chúng ta sẽ gặp lại bài toán này dưới những hình thức khác: timeout, acknowledgment, retry và trạng thái đồng bộ giữa các thiết bị.

Tất cả đều có thể bắt đầu từ hai đường GPIO.

---

## 8. Chuyện bên lề: chiếc nút BOOT trên ESP32

<!-- Hình 18: vị trí chèn hình, chưa dựng. -->

*Hình 18. Minh họa hai nút EN và BOOT thường thấy trên các development board ESP32 classic.*

Có lẽ ngay trên bàn làm việc của bạn đã có một ứng dụng thực tế của những gì chúng ta vừa học.

Hãy nhìn vào nút `BOOT` trên ESP32-DevKitC sử dụng ESP32 classic.

Nút này được nối với GPIO0 theo kiểu active LOW. Khi nhấn nút, GPIO0 được kéo xuống GND.

Nhưng tại sao nó lại được đặt tên là BOOT chứ không phải BUTTON?

GPIO0 là một trong những strapping pins của ESP32. Trong quá trình reset, chip đọc trạng thái chân này để tham gia quyết định cách khởi động. Với cấu hình thông thường của development board, giữ GPIO0 ở LOW trong khi reset sẽ đưa ESP32 vào chế độ nạp chương trình qua serial bootloader.

Đó là lý do khi không thể upload chương trình tự động, người dùng thường giữ nút BOOT, nhấn EN rồi thả BOOT sau khi quá trình kết nối với bootloader bắt đầu.

Ở các board có mạch tự động nạp chương trình, những tín hiệu điều khiển như DTR và RTS từ chip USB–UART có thể thông qua mạch transistor để thực hiện việc điều khiển EN và GPIO0. Máy tính có thể làm thay thao tác nhấn nút của con người.

Điều thú vị là sau khi khởi động, GPIO0 có thể trở lại vai trò của một GPIO thông thường.

Cùng một chân vật lý, nhưng ý nghĩa tín hiệu của nó phụ thuộc vào thời điểm và cách hệ thống sử dụng.

---

## 9. GPIO Digital — Quick reference

| Hàm | Chức năng |
|---|---|
| `pinMode(pin, mode)` | Cấu hình chức năng của chân. |
| `digitalWrite(pin, value)` | Điều khiển mức logic đầu ra. |
| `digitalRead(pin)` | Đọc mức logic đầu vào. |
| `attachInterrupt(pin, handler, mode)` | Đăng ký xử lý sự kiện ngắt. |
| `detachInterrupt(pin)` | Hủy đăng ký ngắt. |

```cpp
// Đầu ra push-pull
pinMode(pin, OUTPUT);
digitalWrite(pin, HIGH);
digitalWrite(pin, LOW);

// Đầu vào active LOW
pinMode(pin, INPUT_PULLUP);
bool active = digitalRead(pin) == LOW;

// Đầu ra open-drain
pinMode(pin, OUTPUT_OPEN_DRAIN);
digitalWrite(pin, LOW);   // Kéo xuống
digitalWrite(pin, HIGH);  // Nhả
```

**Keywords**

`HIGH` · `LOW` · `Hi-Z` · `Push-pull` · `Open-drain` · `Pull-up` · `Pull-down` · `Active LOW` · `Floating` · `Rising edge` · `Falling edge` · `Debounce` · `Polling` · `Interrupt` · `Handshake`

**Những điều cần nhớ:** GPIO thông thường của ESP32 sử dụng logic 3,3 V. Đầu vào không nên bị thả nổi. Hai đầu ra push-pull không được áp đặt hai mức logic đối nghịch trên cùng một đường dây. Khi đọc thiết bị cơ khí, cần phân biệt trạng thái, sự kiện chuyển trạng thái và hiện tượng dội tiếp điểm.

---

Một chân GPIO có thể bật LED. Hai chân GPIO có thể tạo nên một giao diện điều khiển thiết bị. Nếu tiếp tục bổ sung những quy tắc về thời điểm thay đổi tín hiệu, thứ tự các bit và ý nghĩa của từng chuỗi bit, chúng ta có thể xây dựng cả một giao thức truyền thông.

Ở cấp độ phần cứng, nhiều giao thức số vẫn bắt đầu từ những thao tác rất quen thuộc: kéo một đường dây lên, kéo nó xuống, nhả nó ra hoặc đọc trạng thái của nó.

Thế giới digital được xây dựng từ những việc đơn giản như vậy.

---

*Hết chương.*
