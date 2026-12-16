# CHƯƠNG 06
# GPIO Digital — Từ mức điện áp đến bit logic

*Để chương trình bước ra khỏi con chip*

---

Trước khi in lớp nhựa đầu tiên, một chiếc máy in 3D cần biết đầu in đang ở đâu.

Trên nhiều máy in, bộ điều khiển tìm lại vị trí gốc của một trục bằng cách cho đầu in di chuyển dọc theo trục ấy, về phía một cảm biến hành trình. Trong lúc đầu in di chuyển, bộ điều khiển liên tục đặt cùng một câu hỏi.

*Đến nơi chưa?*

![Cảm biến hành trình quang học RepRap với khe nằm giữa hai nhánh màu đen](images/06-01-reprap.jpg)

*Hình 06.1 — RepRap Opto Endstop v2.1. Khi một lá chắn đi vào khe giữa bộ phát và bộ thu, nó cắt đường truyền ánh sáng. Ảnh của ッ Zach Hoeken ッ, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:RepRap_Opto_Endstop_v2.1.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).*

Cảm biến trong hình không cần cho biết đầu in còn cách vị trí gốc bao nhiêu milimét. Nó chỉ cần cho biết khe sáng có bị che hay chưa. Toàn bộ câu trả lời vừa vặn trong một bit.

Hãy nhìn quanh chúng ta. Một chiếc máy giặt, một máy in văn phòng hay một bộ điều khiển công nghiệp cũng có những câu hỏi tương tự.

Cửa đã đóng hay chưa?

Động cơ đang chạy hay đã dừng?

Thiết bị đã sẵn sàng nhận lệnh tiếp theo chưa?

Nếu đã có câu trả lời dưới dạng điện áp trên một sợi dây, làm thế nào để chương trình C++ đọc được nó?

GPIO là viết tắt của *General-Purpose Input/Output* — ngõ vào/ra đa dụng. Điểm thú vị nằm ở hai chữ *đa dụng*: cùng một chân vật lý có thể được dùng để đọc trạng thái nút nhấn, điều khiển đèn LED, phát tín hiệu xung hoặc đảm nhiệm một chức năng giao tiếp khác của vi điều khiển.

Trước khi viết code, chúng ta hãy thử nhìn sợi dây ấy từ cả hai phía.

## 06.1. Hai mức logic, ba trạng thái điện

Máy tính làm việc với 0 và 1. Tuy nhiên, bên ngoài chip không có những con số 0 và 1 chạy dọc theo dây dẫn. Chỉ có điện áp và dòng điện.

Điện áp trên dây được đo so với GND của mạch nhận, điểm tham chiếu chúng ta đã gặp ở mục 01.3. ESP32 biểu diễn thông tin số bằng các mức điện áp. Trong điều kiện hoạt động thông thường với nguồn logic 3,3 V:

- **LOW:** mức logic thấp, thường gần 0 V.
- **HIGH:** mức logic cao, thường gần 3,3 V.

Cần phân biệt mức logic với giá trị điện áp chính xác. Một tín hiệu không nhất thiết phải đạt đúng 3,3 V mới được nhận là HIGH. Mạch đầu vào sử dụng các ngưỡng điện áp để phân biệt hai mức logic.

![Các vùng điện áp đầu vào LOW, không xác định và HIGH](images/06-02-logic-levels.svg)

*Hình 06.2 — Điện áp và mức logic. VIL và VIH biểu diễn các giới hạn nhận mức thấp và mức cao được bảo đảm. Hình mang tính nguyên lý, không theo tỉ lệ điện áp của một chip cụ thể.*

Ở vùng giữa hai ngưỡng, chúng ta không được bảo đảm sẽ đọc được mức logic nào. Đó cũng là lý do một mạch digital được thiết kế tốt không nên để tín hiệu của nó lơ lửng quanh ngưỡng chuyển trạng thái.

### Bên trong một chân GPIO

Để hiểu cách ESP32 tạo ra tín hiệu, hãy hình dung bên trong chân GPIO có hai công tắc điện tử.

Một công tắc nối chân với nguồn 3,3 V. Công tắc còn lại nối chân với GND.

![Tầng xuất GPIO khi phát HIGH, phát LOW và khi ở Hi-Z](images/06-03-output.svg)

*Hình 06.3 — Mô hình đơn giản hóa tầng xuất GPIO. Hai công tắc điện tử tương ứng với các transistor điều khiển đường ra; mạch nhận tín hiệu và bảo vệ chân không được vẽ trong hình.*

Khi công tắc phía trên đóng, GPIO được kéo lên nguồn. Nó ở mức HIGH và có thể cấp dòng điện cho tải bên ngoài (*source current*).

Khi công tắc phía dưới đóng, GPIO được kéo xuống GND. Nó ở mức LOW và có thể nhận dòng điện từ mạch bên ngoài (*sink current*).

Cách sử dụng hai transistor để chủ động tạo cả mức HIGH lẫn LOW được gọi là **push-pull**.

Còn nếu cả hai công tắc cùng mở thì sao?

Lúc này, tầng xuất không chủ động áp đặt mức điện áp lên chân GPIO. Chân ở trạng thái trở kháng cao, hay **High Impedance — Hi-Z**. Nếu mạch đầu vào được bật, ESP32 có thể quan sát điện áp do thiết bị bên ngoài đặt lên chân đó mà không cần chủ động điều khiển đường dây.

Hi-Z không phải mức logic thứ ba. Nó là trạng thái điện của tầng xuất. Một chân đang ở Hi-Z vẫn có thể được đọc thành HIGH hoặc LOW tùy điện áp bên ngoài.

Phân biệt được ba trạng thái này, chúng ta đã có nền tảng để hiểu không chỉ GPIO mà còn cả những giao thức như I²C, SPI và các đường dữ liệu dùng chung sau này.

## 06.2. Khi ESP32 lắng nghe thế giới

Giả sử chúng ta muốn ESP32 biết một nút nhấn đang được giữ hay đã được thả ra.

![Nút giảm âm lượng trên mạch điều khiển của laptop Sony Vaio](images/06-04a-volume.jpg)

*Hình 06.4a — Nút giảm âm lượng trên một chiếc Sony Vaio. Dòng chữ Volume− cho biết tác dụng của nút. Phần tiếp điểm bên trong chỉ làm nhiệm vụ đóng và mở mạch. © Raimond Spekking / [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Tactile_switches_on_a_printed_circuit_board-9708.jpg)).*

Hãy nhìn mạch ở Hình 06.4b. Một đầu nút nhấn nối với 3,3 V, đầu còn lại nối với một chân GPIO đã cấu hình làm đầu vào. Tạm thời, chúng ta chưa bật các điện trở kéo bên trong.

![Nút nhấn hở để đầu vào thả nổi, nút đóng nối đầu vào với 3,3 V](images/06-04-floating.svg)

*Hình 06.4b — Một nút nhấn được nối trực tiếp với GPIO. Khi thả nút, không có thành phần nào xác định điện áp trên đường tín hiệu.*

Khi nút được nhấn, chân GPIO nhận điện áp 3,3 V. Mọi thứ diễn ra đúng như dự đoán.

Nhưng khi thả nút, đường dây không được nối với nguồn cũng chẳng được nối với GND. Nó đang *floating* — thả nổi.

Một chân đầu vào thả nổi có thể chịu ảnh hưởng từ điện tích còn lưu trên điện dung ký sinh, nhiễu điện từ hoặc thậm chí từ bàn tay đang đến gần dây dẫn. ESP32 có thể đọc được HIGH, LOW hoặc liên tục chuyển qua lại giữa hai trạng thái.

Muốn một tín hiệu đáng tin cậy, chúng ta phải xác định nó sẽ ở mức nào ngay cả khi không có thiết bị chủ động điều khiển.

### Pull-up và pull-down

Một điện trở nối đường tín hiệu với GND sẽ tạo ra mức LOW mặc định. Khi nút được nhấn, kết nối trực tiếp với 3,3 V sẽ đưa đường tín hiệu lên HIGH.

Điện trở này được gọi là **pull-down resistor**.

Nếu đảo vị trí nguồn và GND, chúng ta có một mạch **pull-up**: đường tín hiệu mặc định ở HIGH và được đưa xuống LOW khi nhấn nút.

![So sánh điện trở kéo xuống và kéo lên](images/06-05-pull.svg)

*Hình 06.5 — Hai cách tạo mức logic mặc định cho một đường tín hiệu.*

Tại sao không nối trực tiếp GPIO với GND thay vì sử dụng điện trở pull-down?

Bởi vì khi nhấn nút, chúng ta sẽ nối trực tiếp nguồn 3,3 V với GND. Điện trở vừa tạo mức logic mặc định, vừa giới hạn dòng điện khi có một kết nối khác thay đổi mức logic đó.

Theo định luật Ohm, dòng điện qua điện trở bằng điện áp giữa hai đầu nó chia cho điện trở. Khi nhấn nút, gần như toàn bộ 3,3 V đặt lên điện trở 10 kΩ. Dòng điện khi ấy chỉ khoảng 3,3 V / 10 000 Ω = 0,33 mA.

ESP32 còn cung cấp các điện trở pull-up và pull-down bên trong nhiều chân GPIO. Chúng có giá trị tương đối lớn, thường ở mức vài chục kΩ, và có thể được bật bằng phần mềm. Với nút nhấn đặt gần board, điện trở bên trong thường đã đủ để sử dụng.

Điều này có nghĩa là một nút nhấn và hai sợi dây cũng có thể trở thành một thiết bị nhập liệu hoàn chỉnh.

### Active HIGH và Active LOW

Trong mạch pull-down, nút nhấn hoạt động khi tín hiệu lên HIGH. Ta gọi đó là tín hiệu **active HIGH**.

Trong mạch pull-up, nút nhấn hoạt động khi tín hiệu xuống LOW. Ta gọi đó là tín hiệu **active LOW**.

Đây là hai quy ước xuất hiện rất thường xuyên trên sơ đồ mạch và datasheet.

Các tín hiệu như `RESET_N`, `CS_N` hay `/RESET` thường được đặt tên để biểu thị chúng hoạt động ở mức LOW. Chẳng hạn, một chip có chân `/RESET` có thể được đưa vào trạng thái reset bằng cách kéo chân đó xuống GND.

Logic 0 không đồng nghĩa với tắt. Logic 1 cũng không nhất thiết có nghĩa là bật. Ý nghĩa của tín hiệu do người thiết kế hệ thống quyết định.

---

## 06.3. Những chân GPIO trên ESP32

![Bốn kiểu board ESP32 trong Board Atlas](images/06-06-boards.jpg)

*Hình 06.6 — Bốn kiểu development board của Chương 02. Hãy tìm chân mang cùng số GPIO trên hai board khác nhau. Ảnh của tác giả.*

Giả sử chúng ta muốn bật một LED bằng GPIO23. Trên ESP32 Classic 30P, bạn sẽ tìm thấy chân này ngay cạnh mép board. Bây giờ hãy thử tìm GPIO23 trên ESP32-S3 DevKit 44P.

Bạn có thể đếm lại cả hai hàng chân cho chắc. ESP32-S3 có nhiều chân hơn, nhưng số GPIO của nó nhảy từ 21 sang 26.

Thông qua IO MUX và GPIO Matrix, nhiều tín hiệu từ các khối ngoại vi bên trong chip có thể được định tuyến đến những chân phù hợp. Tuy vậy, để điều khiển được LED, trước hết chân đó phải tồn tại trên chip, được đưa ra ngoài module, có mặt trên board và có khả năng làm đầu ra.

Chẳng hạn, trên ESP32 Classic 30P, GPIO34, 35, 36 và 39 có mặt trên hai hàng chân nhưng chỉ làm được đầu vào. Chúng cũng không có điện trở kéo nội bộ. Nếu dùng một trong các chân ấy để đọc nút nhấn, chúng ta cần tự mắc điện trở như ở Hình 06.5.

### Chọn chân cho chương này

| Board và mục tra cứu | LED ngoài | Nút nhấn hoặc REQ | ACK |
|---|---:|---:|---:|
| ESP32 Classic 30P (§02.4) | 23 | 18 | 19 |
| ESP32-S3 DevKit N16R8 (§02.5) | 4 | 5 | 6 |
| ESP32-S3 SuperMini N4R2 (§02.6) | 4 | 5 | 6 |
| ESP32-C3 SuperMini (§02.7) | 3 | 10 | 1 |

Các con số trong bảng là **số GPIO**. Chúng ta sẽ dùng LED rời và nút nhấn rời để cùng một mạch có thể hoạt động trên cả bốn board. Đến mục 06.7, chúng ta tháo nút nhấn và dùng lại chân ấy cho tín hiệu `REQ`.

Code và sơ đồ bên dưới dùng ESP32 Classic 30P. Nếu dùng board khác, hãy đổi cả dây nối lẫn các hằng `LED_PIN`, `BUTTON_PIN`, `REQ_PIN` và `ACK_PIN` tương ứng. Chẳng hạn, trên C3 SuperMini, LED nối GPIO3 và nút nhấn nối GPIO10. GPIO18 và GPIO19 của board này đang phục vụ native USB.

Giữ cấu hình PlatformIO ở mục tương ứng trong bảng. Mỗi chương trình hoàn chỉnh thay thế nội dung `src/main.cpp` trong project ở Chương 03. Khi cần xem Serial Monitor, dùng đúng cổng đã chạy được ví dụ *Hello, ESP32!* và đặt tốc độ 115200 baud.

Trước khi cắm dây, hãy nhớ lại mục 01.4. Chân `5V` trên board thuộc mạch cấp nguồn. GPIO dùng logic 3,3 V. Không đưa trực tiếp tín hiệu 5 V vào GPIO.

---

## 06.4. Điều khiển chân GPIO bằng Arduino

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

Sau khi cấu hình GPIO18 làm đầu vào, chúng ta có thể đọc mức logic trên chân này.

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

### Hello, physical world!

Ở mục 03.3, ESP32 đã gửi lời chào đến chúng ta qua Serial Monitor.

Trong thế giới vi điều khiển, lời chào ấy thường xuất hiện dưới dạng một LED nhấp nháy.

![Mạch LED active HIGH nối GPIO23 qua điện trở 330 ohm](images/06-07-led.svg)

*Hình 06.7 — LED đỏ thông thường mắc nối tiếp với điện trở 330 Ω. Anode hướng về GPIO, cathode hướng về GND.*

Ngắt nguồn trước khi lắp mạch. Với LED đỏ dạng chân cắm chưa cắt ngắn, chân dài thường là anode (A). Chân ngắn, ở phía vành nhựa có cạnh phẳng, thường là cathode (K). Nối K với GND và nối A qua điện trở 330 Ω đến GPIO23.

Tại sao lần này lại là 330 Ω? Giả sử khi LED sáng, điện áp giữa hai chân LED là 2 V và GPIO xuất được 3,3 V. Trên điện trở còn lại khoảng 1,3 V. Dòng qua điện trở cũng là dòng qua LED, xấp xỉ 1,3 V / 330 Ω ≈ 3,9 mA.

Nếu chuyển điện trở sang phía cathode thì sao? Miễn là dòng điện vẫn phải đi qua cả hai linh kiện nối tiếp, điện trở vẫn làm đúng công việc của nó.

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

![Hai chu kỳ nhấp nháy LED](images/06-08-blink.svg)

*Hình 06.8 — Dạng tín hiệu lý tưởng trên GPIO23. Chu kỳ khoảng 1 giây, tần số khoảng 1 Hz.*

Thực ra, chúng ta vừa tạo ra một tín hiệu xung vuông. LED chỉ là phương tiện giúp mắt người quan sát tín hiệu đó.

Nếu cùng giảm thời gian sáng và thời gian tắt xuống 5 ms, chu kỳ danh định chỉ còn 10 ms. Mắt người khó nhận ra từng lần bật tắt, mặc dù LED vẫn sáng trong khoảng một nửa thời gian. Muốn thay đổi phần thời gian LED sáng trong mỗi chu kỳ, chúng ta có thể thử giữ nguyên chu kỳ 10 ms nhưng chỉ bật LED trong 2 ms.

Tuy nhiên, với những tín hiệu cần tần số và độ chính xác cao, ESP32 có các khối ngoại vi chuyên dụng để tạo xung mà không cần CPU gọi `digitalWrite()` liên tục. Chúng ta sẽ gặp chúng khi tìm hiểu PWM và timer.

## 06.5. Từ một mức logic đến một sự kiện

Hãy ngắt nguồn và bổ sung một nút nhấn vào mạch LED vừa thực hiện.

Thay vì sử dụng thêm một điện trở bên ngoài, lần này chúng ta sẽ sử dụng pull-up có sẵn bên trong ESP32.

![Mạch nút nhấn sử dụng pull-up nội bộ và LED](images/06-09-button-led.svg)

*Hình 06.9 — Nút nhấn nối GPIO18 với GND. Điện trở pull-up nét đứt nằm bên trong ESP32, không cần mắc thêm trên breadboard.*

Nếu dùng nút nhấn bốn chân, hãy tìm hai chân chỉ thông nhau khi nhấn. Có thể kiểm tra bằng chế độ đo thông mạch của đồng hồ trước khi lắp. Nếu chọn nhầm hai chân vốn đã nối với nhau bên trong nút, ESP32 sẽ thấy nút luôn được nhấn.

Cấu hình đầu vào bằng lệnh sau.

```cpp
pinMode(18, INPUT_PULLUP);
```

Lúc này, chúng ta có thể diễn đạt câu hỏi “Nút đang được nhấn hay không?” bằng một biểu thức.

```cpp
bool pressed = (digitalRead(18) == LOW);
```

Nếu muốn LED sáng trong suốt thời gian giữ nút, mỗi vòng lặp chỉ việc cập nhật đầu ra theo kết quả vừa đọc.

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

![Cạnh lên và cạnh xuống của tín hiệu số](images/06-10-edges.svg)

*Hình 06.10 — Cạnh lên (rising edge) và cạnh xuống (falling edge).*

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

![Ảnh máy hiện sóng ghi lại nhiều lần đóng mở của tiếp điểm](images/06-11a-bounce.jpg)

*Hình 06.11a — Dội tiếp điểm trên máy hiện sóng HP 54501A. Đây là phép đo riêng với một công tắc và nguồn 12 V, không nối với ESP32. Ảnh của Tomoldbury, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Switch_bounce.JPG), phạm vi công cộng.*

Hãy nhìn đoạn đầu của vệt sáng. Điện áp vừa tăng đã sụt xuống, rồi lại tăng lên. Với nút nhấn active LOW của chúng ta, lần chuyển mức đầu tiên khi nhấn đi theo chiều ngược lại.

![Tín hiệu lý tưởng, dội tiếp điểm và kết quả debounce](images/06-11-debounce.svg)

*Hình 06.11b — Tín hiệu từ nút nhấn cơ khí và tín hiệu sau khi debounce. Hình không theo tỉ lệ thời gian.*

Để xử lý hiện tượng này, chúng ta sẽ chỉ công nhận một trạng thái mới nếu nó được quan sát là ổn định liên tục trong ít nhất 20 ms.

Kỹ thuật này gọi là **debouncing**. Mỗi lần mẫu đọc được đổi giá trị, chúng ta lại bắt đầu tính 20 ms từ đầu. Khoảng thời gian này được chọn cho ví dụ và có thể điều chỉnh theo nút nhấn thực tế.

### Công tắc điện tử

Sử dụng mạch ở Hình 06.9, mỗi lần nhấn nút sẽ đảo trạng thái của LED đúng một lần.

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

Hãy thử lần theo một lần nhấn. Ở mili giây thứ 100, ESP32 đọc được LOW. Đến 103 ms, chân lại lên HIGH. Ở 105 ms, chân xuống LOW và giữ nguyên.

Nếu `loop()` quan sát được cả ba lần thay đổi, `changedAt` lần lượt nhận các giá trị 100, 103 và 105. Lần đọc đầu tiên từ mốc 125 ms trở đi mới đủ điều kiện để cập nhật `stableState` và đảo LED.

Đó chính là cách đếm thời gian ở mục 05.5. Trong lúc chờ nút ổn định, vòng lặp vẫn có thể làm việc khác. Tất nhiên, nếu một việc khác giữ chân `loop()` quá lâu, cả một lần nhấn rồi thả có thể lọt giữa hai lần đọc.

### Nếu không muốn liên tục đọc chân GPIO?

Từ đầu đến giờ, cứ mỗi vòng `loop()`, chương trình lại hỏi GPIO một lần. Cách chủ động kiểm tra như vậy gọi là *polling*.

Giả sử ở cả hai lần đọc liên tiếp, chân tín hiệu của một cảm biến đều ở HIGH. Chúng ta có thể kết luận rằng giữa hai lần đọc ấy, tín hiệu luôn ở HIGH không?

Một xung LOW đủ ngắn có thể lọt trọn vào khoảng trống đó. Với **ngắt** (*interrupt*), chúng ta có thể cấu hình phần cứng để báo cho CPU khi phát hiện một cạnh tín hiệu. Cạnh do dội tiếp điểm cũng có thể gây ngắt, nên nút nhấn vẫn cần được xử lý dội. Chúng ta sẽ tìm hiểu cơ chế này ở Chương 11.

---

## 06.6. Không phải lúc nào HIGH cũng có nghĩa là kéo lên nguồn

> **CẢNH BÁO — Có thể làm hỏng cả hai chân GPIO**
>
> Chỉ phân tích Hình 06.12 trên giấy. Không nối trực tiếp hai đầu ra push-pull với nhau. Nếu một bên phát HIGH trong khi bên kia phát LOW, dòng điện qua hai tầng xuất có thể vượt giới hạn cho phép.

ESP32 thứ nhất cấu hình chân là `OUTPUT` và đưa nó lên HIGH. ESP32 thứ hai cũng cấu hình chân là `OUTPUT`, nhưng lại kéo nó xuống LOW.

![Hai đầu ra đối nghịch gây dòng điện lớn, không đấu thử](images/06-12-conflict.svg)

*Hình 06.12 — Hai đầu ra push-pull áp đặt hai mức logic đối nghịch lên cùng một đường dây.*

Bây giờ, thay vì giao tiếp với nhau, hai ESP32 đang cố gắng biến nhau thành tải điện.

Hãy lần theo đường màu đậm trong hình. Từ nguồn 3,3 V của A, dòng điện đi qua transistor phía trên của A, chạy dọc dây tín hiệu rồi qua transistor phía dưới của B xuống GND. Hai transistor đều đang đóng.

Bây giờ, hãy bỏ công tắc phía trên ở cả hai đầu ra. Mỗi ESP32 chỉ còn hai lựa chọn, kéo dây xuống GND hoặc nhả nó ra. Khi cả hai cùng nhả, ai sẽ đưa đường dây lên HIGH?

Chúng ta đã gặp linh kiện làm được việc đó ở mạch nút nhấn. Chỉ cần thêm một điện trở pull-up lên 3,3 V.

Đó là nguyên lý của **open-drain**.

![Hai đầu ra open-drain với điện trở kéo lên dùng chung](images/06-13-drain.svg)

*Hình 06.13 — Một đường tín hiệu open-drain dùng chung. Chỉ cần một thiết bị kéo xuống, toàn bộ đường tín hiệu sẽ ở LOW. Các GND trong hình được nối chung.*

Giả sử chúng ta đã tháo mạch LED và dùng GPIO23 cho đường tín hiệu có điện trở pull-up lên 3,3 V như Hình 06.13. Trên Arduino-ESP32, ta chọn chế độ này bằng lệnh sau.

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

Nếu một thiết bị khác vẫn kéo LOW, đường tín hiệu tiếp tục ở LOW. Đó chính là tình huống của A trong Hình 06.13. A vừa ghi `HIGH` nhưng nếu đọc lại đường dây ngay lúc này, nó sẽ thấy `LOW`.

| ESP32 A | ESP32 B | Đường tín hiệu |
|---|---|---|
| Nhả | Nhả | HIGH |
| Nhả | Kéo LOW | LOW |
| Kéo LOW | Nhả | LOW |
| Kéo LOW | Kéo LOW | LOW |

Quy ước nhả là 1 và kéo xuống là 0, ta có đúng bảng chân trị của phép AND. Cách mắc này được gọi là *wired-AND*.

Hãy nhìn lại hàng cuối. Cả hai transistor cùng đóng, nhưng lần này dòng từ nguồn vẫn phải đi qua điện trở 10 kΩ. Với nguồn 3,3 V, tổng dòng qua điện trở chỉ khoảng 0,33 mA. Hai bên có thể cùng kéo LOW mà không tạo ra đường dẫn trực tiếp từ nguồn xuống GND như ở Hình 06.12.

Thế còn hàng thứ hai? Nếu A muốn gửi bit 1 đúng lúc B muốn gửi bit 0, bên đọc sẽ thấy 0. Chỉ quan sát mức LOW, nó cũng chẳng thể biết đang có một hay hai thiết bị kéo xuống.

**Open-drain giải quyết xung đột giữa hai tầng xuất về mặt điện.** Để giữ đúng thông tin, hai bên còn phải thống nhất ai được phát vào lúc nào và làm gì khi mức đọc về khác với bit định gửi. Đó là công việc của giao thức. Chúng ta sẽ gặp lại câu hỏi này khi học I²C ở Chương 14.

## 06.7. Khi hai ESP32 cần làm việc cùng nhau

Có một cách rất đơn giản để hai thiết bị khỏi phải tranh nhau quyền điều khiển một sợi dây. Hãy dành cho mỗi bên một đường phát riêng. Trên từng đường, chúng ta có thể dùng lại đầu ra push-pull thông thường.

Giả sử ESP32 A cần yêu cầu ESP32 B thực hiện một công việc mất khoảng 600 ms.

A có thể đưa một chân lên HIGH để ra lệnh cho B bắt đầu. Nhưng làm thế nào để A biết B đã hoàn thành?

Chờ đúng 600 ms bằng `delay()` là một giải pháp có vẻ hợp lý, cho đến ngày B cần nhiều thời gian hơn dự kiến.

Thay vì phỏng đoán, tại sao không để B tự báo lại?

### Digital Task Module — DTM-01

![ESP32 A gửi yêu cầu, DTM-01 trả lời khi đã xong](images/06-14-module.svg)

*Hình 06.14 — DTM-01, một module giả tưởng được xây dựng để minh họa giao tiếp bằng GPIO. Chúng ta sẽ sử dụng một ESP32 thứ hai để mô phỏng module này.*

DTM-01 có hai đường tín hiệu điều khiển:

| Chân | Hướng đối với module | Chức năng |
|---|---|---|
| `REQ` | Input | Request — yêu cầu bắt đầu công việc. |
| `ACK` | Output | Acknowledge — báo công việc đã hoàn thành. |
| `GND` | — | Mass chung. |
| `3V3` | — | Nguồn logic của module giả tưởng. |

Chân `3V3` trong bảng thuộc về module giả tưởng. Khi dùng hai development board để thực hành, chúng ta sẽ chọn cách cấp nguồn cho từng board ở phần nối mạch bên dưới.

Công việc bên trong module có thể là bất cứ thứ gì: thu thập dữ liệu, kiểm tra cảm biến hoặc xử lý một phép tính. Để dễ quan sát, DTM-01 của chúng ta sẽ bật LED trong 600 ms để biểu thị nó đang làm việc.

### Đặc tả hoạt động

Khi không có yêu cầu, `REQ` và `ACK` đều ở LOW.

Khi bộ điều khiển đưa `REQ` lên HIGH, module bắt đầu công việc. Sau khi hoàn thành, module đưa `ACK` lên HIGH và giữ nguyên trạng thái đó.

Bộ điều khiển nhận được `ACK`, đưa `REQ` xuống LOW. Module nhận ra yêu cầu đã được thu hồi và đưa `ACK` xuống LOW.

Cả hai trở về trạng thái ban đầu, sẵn sàng cho một yêu cầu mới.

![Thứ tự thay đổi của REQ, LED và ACK trong một giao dịch](images/06-15-timing.svg)

*Hình 06.15 — Quá trình trao đổi yêu cầu và phản hồi giữa hai ESP32. Các khoảng thời gian phản hồi ngắn được kéo dài trong hình để dễ quan sát.*

Quá trình hai thiết bị xác nhận trạng thái của nhau được gọi là **handshake**.

Điểm hay của cách này là module có thể làm việc trong 600 ms, 800 ms hay lâu hơn mà không cần sửa bộ điều khiển, miễn là nó hoàn thành trong khoảng thời gian chờ được quy định.

### Nối hai board

> **CẢNH BÁO — Nạp đúng chương trình trước khi lắp lên breadboard**
>
> Khi hai board còn tách rời, nạp *controller* cho A và *module* cho B bằng hai chương trình bên dưới. Đánh dấu A và B ngay sau khi nạp. **Không nối hai đầu ra push-pull với nhau.**
>
> Nếu cả hai cùng chạy *controller*, hai đầu `REQ` đều là đầu ra. Nếu cả hai cùng chạy *module*, lỗi tương tự xảy ra trên `ACK`. Chỉ cần chúng phát hai mức trái ngược là mạch ở Hình 06.12 xuất hiện ngay trên bàn của bạn. Hai điện trở 10 kΩ kéo xuống GND **không hạn dòng giữa hai đầu ra**.

Ngắt nguồn cả hai board, tháo nút nhấn và chuyển mạch LED ở Hình 06.7 sang B. Chúng ta cần thêm hai điện trở 10 kΩ, hai dây tín hiệu và một đường GND chung. Hãy chọn chân theo mục 06.3 cho từng board trước khi cắm dây.

Nếu cấp nguồn bằng hai cáp USB riêng, **tạm để hở đầu dây `REQ` phía A và đầu dây `ACK` phía B**. Chúng ta sẽ nối chúng theo trình tự ở phần *Bật và tắt nguồn*.

![Hai ESP32 Classic. A xuất REQ vào B, B xuất ACK vào A. Hai đầu vào có điện trở kéo xuống GND](images/06-16-wiring.svg)

*Hình 06.16 — Mỗi đường đi từ một OUTPUT đến một INPUT. Chấm đen đánh dấu mối nối. Đoạn dây uốn vòng qua ACK không nối với ACK. Mạch LED của B và đường cấp nguồn được vẽ riêng.*

Hãy lần theo hai mũi tên. `REQ` đi từ A sang B, còn `ACK` đi từ B về A. Nối GND của hai board với nhau để cả hai cùng có một mốc điện áp. Mỗi điện trở 10 kΩ nối từ **đầu vào** xuống GND, giữ đầu vào ở LOW khi bên phát nhả dây trong lúc reset hoặc khi dây bị rút ra.

Hai board không nhất thiết phải giống nhau. Nếu A là Classic 30P và B là C3 SuperMini, sơ đồ trên sẽ được nối như sau.

| Tín hiệu | Đầu phát | Đầu nhận có điện trở 10 kΩ xuống GND |
|---|---|---|
| `REQ` | GPIO18 của A | GPIO10 của B |
| `ACK` | GPIO1 của B | GPIO19 của A |

LED lúc này nối với GPIO3 của B qua điện trở 330 Ω. Hãy đổi cả các hằng số trong chương trình của B theo đúng ba chân vừa chọn.

### Một máy tính, hai ESP32

Sau khi nạp chương trình cho từng board, máy tính còn cần kết nối với cả hai không?

A in kết quả lên Serial Monitor. B trả lời A qua `ACK` và cho chúng ta biết nó đang làm việc bằng chiếc LED. **Chỉ A cần kết nối dữ liệu với máy tính.** Bạn có thể nạp lần lượt hai board bằng cùng một sợi cáp.

Bốn hình tiếp theo chỉ vẽ phần nguồn và kết nối USB. Hai đường `REQ`, `ACK` vẫn theo Hình 06.16. Hãy chọn **một** phương án trước khi cấp điện. Lần đầu thực hành, nên chọn **A1 hoặc A2**.

#### A1 và A2 — Mỗi board có một cáp USB

> **A1 và A2 — Không nối hai chân 5V hoặc hai chân 3V3 với nhau.**
>
> Giữa hai board chỉ có GND, REQ và ACK. Hai đường nguồn cùng ghi 5 V vẫn có thể lệch điện áp. Tùy mạch nguồn, dòng điện có thể chạy ngược từ board này sang board kia.

Nếu máy tính có hai cổng USB, hãy dùng một cổng cho mỗi board. Khi nạp A, ghi lại tên cổng serial của nó để mở đúng Serial Monitor sau này. Nếu cần, dùng `pio device list` như ở mục 03.4.

![A1. Máy tính nối hai cổng USB đến A và B, hai board nối chung GND](images/06-16a-usb.svg)

*Hình 06.16a — A1. Cả hai board lấy điện từ máy tính. Chỉ mở Serial Monitor của A.*

Nếu máy tính chỉ còn một cổng USB trống, hãy dành nó cho A. Một bộ sạc USB 5 V phù hợp có thể cấp điện cho B.

![A2. Máy tính nối USB đến A, bộ sạc USB 5 V cấp điện cho B, GND nối chung](images/06-16b-charger.svg)

*Hình 06.16b — A2. Một cổng USB trên máy tính là đủ cho cả bài thực hành.*

#### B — Một cáp USB cấp điện cho cả hai board

Nếu B không cắm USB, liệu có thể lấy 5 V từ A để cấp cho B không?

Điều đó phụ thuộc vào đường đi của dòng điện trên **cả hai** board.

> **Chỉ dùng phương án B khi đã kiểm tra đường nguồn.**
>
> Tài liệu hoặc sơ đồ mạch phải xác nhận chân 5V của A có thể cấp điện ra khi A dùng USB và chân 5V của B nhận được nguồn ngoài. Kiểm tra cả khả năng cấp dòng cho hai board. Nếu chưa rõ, hãy dùng A1 hoặc A2.

![B. Một cáp USB vào A. Chân 5V của A cấp cho đầu vào 5V của B, hai board chung GND, B không cắm USB](images/06-16c-pass.svg)

*Hình 06.16c — B. Chỉ A cắm USB. Trước khi cắm lại USB vào B, ngắt nguồn chung và tách hai board.*

Khác biệt nằm ở số nguồn đang cấp điện. Bây giờ cả hai board lấy điện từ cùng một cổng. Mỗi board vẫn có IC ổn áp riêng, nhưng cổng USB, cáp và đường 5 V trên A phải chịu tổng dòng, kể cả những đỉnh dòng ngắn. Một board chạy ổn chưa đủ để kết luận cổng ấy cấp được cho hai board.

Nếu lấy 3,3 V từ A cấp thẳng cho B, IC ổn áp 3,3 V trên A còn phải gánh thêm tải của B. Chúng ta cũng cần biết IC ổn áp trên B có chịu được điện áp đặt vào đầu ra khi đầu vào chưa có nguồn hay không. Vì vậy, đừng thay dây 5V trong hình bằng một dây nối hai chân 3V3.

#### C — Một nguồn ngoài cho cả mạch

Khi tách mạch khỏi máy tính, bạn có thể đưa một nguồn 5 V ổn áp đủ dòng lên hai thanh nguồn của breadboard. Cách này áp dụng khi cả hai board đều hỗ trợ cấp nguồn qua chân 5V. Kiểm tra cực tính và xem thanh nguồn có bị ngắt ở giữa hay không trước khi cấp điện.

![C. Nguồn 5 V ngoài cấp song song tới chân 5V và GND của hai board, cả hai cổng USB để trống](images/06-16d-rail.svg)

*Hình 06.16d — C. Mỗi board lấy điện trực tiếp từ cùng một cặp thanh nguồn. Hai đầu GND đã nối chung qua thanh âm.*

Vậy muốn xem log của A, ta cứ cắm thêm cáp USB vào máy tính?

> **Không cắm thêm USB khi đang cấp nguồn ngoài**, trừ khi tài liệu của board cho phép kết hợp hai đường cấp nguồn. Cáp USB thông thường mang cả dây nguồn. Chẳng hạn, trên ESP32-DevKitC V4 của Espressif, cấp qua USB và cấp qua chân 5V là hai phương án loại trừ nhau.

Nguồn ngoài không làm UART ngừng hoạt động. Điều cần kiểm tra là đường từ board về máy tính. Ở mục 02.5, chúng ta cũng đã thấy `Serial` có thể đi qua UART hoặc USB CDC tùy cấu hình. Với phương án C như hình, bạn vẫn quan sát được LED trên B. Để xem log trong bài này, cách đơn giản nhất là ngắt và tháo nguồn ngoài rồi chuyển về A1 hoặc A2.

### Bật và tắt nguồn

Hãy nhớ lại Hình 01.6. Nếu A đã chạy và đưa `REQ` lên HIGH trong lúc B chưa có nguồn, dòng có thể đi qua chân nhận vào mạch nguồn của B. Cấu hình `INPUT` chỉ cho biết cách chân hoạt động khi chip đang chạy. Nó không ngăn được hiện tượng *back-powering* khi chip mất nguồn.

Với hai cáp USB riêng, hãy nối GND trước và **để hở hai đường tín hiệu** tại hai đầu phát. Giữ nguyên các điện trở kéo xuống ở đầu nhận. Cấp nguồn cho B rồi A liền nhau. Khi cả hai đã chạy, nối `ACK` trước rồi nối `REQ` vào đúng chân đã xác định. Nếu A đã gửi yêu cầu lúc dây còn hở, bạn có thể thấy một lần báo lỗi. Hãy quan sát lượt kế tiếp.

Khi tắt mạch dùng hai cáp USB, tháo `REQ` và `ACK` trước khi rút cáp, giữ GND đến cuối. Với phương án B hoặc C, lắp mạch khi đã ngắt nguồn rồi bật và tắt cả hai board bằng nguồn chung. Khi cần nạp lại chương trình, hãy tách hai board như lúc đầu.

### Chương trình ESP32 B — module

Module có ba trạng thái hoạt động:

![State machine của module DTM-01](images/06-17-dtm-state-machine.svg)

*Hình 06.17 — State machine của DTM-01.*

Hãy nhớ lại state machine ở mục 05.5. Lần này có hai cách rời khỏi `WORKING`. Hết 600 ms thì module báo hoàn thành. Nếu thấy `REQ` xuống LOW trước đó, module hủy công việc, tắt LED và trở về `IDLE` mà không phát `ACK`.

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

Bạn có nhận ra hai cách chờ đợi ở Chương 05 không? B ghi nhớ thời điểm bắt đầu rồi tiếp tục chạy các vòng `loop()` tiếp theo. Còn A vẫn ở trong `waitLevel()` cho đến khi đọc được mức mong muốn hoặc hết thời gian chờ. Dù có timeout, A vẫn **blocking**. Timeout chỉ giới hạn thời gian chờ của mỗi lần gọi.

Nếu đã nối A với máy tính theo A1, A2 hoặc B, hãy mở Serial Monitor của A ở 115200 baud. Không cần mở thêm một cửa sổ cho B.

Khi hệ thống hoạt động bình thường, LED trên ESP32 B sẽ sáng trong khoảng 600 ms rồi tắt. Serial Monitor của A hiển thị:

```text
Starting task...
Task completed.

Starting task...
Task completed.
```

Chúng ta vừa xây dựng một giao diện điều khiển thiết bị bằng hai chân GPIO, không cần UART, SPI hay I²C.

### Thử làm cho module gặp lỗi

Hãy thử từng thay đổi riêng rẽ, sau đó khôi phục mạch và chương trình ban đầu. Khi thử ngắt một dây, giữ nguyên điện trở ở phía nhận. Mỗi lần đổi mạch hoặc nạp lại chương trình, thực hiện theo trình tự bật và tắt nguồn ở trên. Để giữ `REQ` ở HIGH, có thể thêm `delay(10000);` ngay trước dòng thu hồi yêu cầu trong `runModule()` của A.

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

## 06.8. Từ hai đường GPIO đến giao tiếp nối tiếp

Giả sử DTM-01 vừa đo xong nhiệt độ. LED đã tắt, `ACK` đã lên HIGH. A biết phép đo đã hoàn thành.

Nhưng bao nhiêu độ?

Chúng ta có thể thêm một chân để B báo nhiệt độ đã vượt ngưỡng hay chưa. Nếu muốn gửi về một số nguyên từ 0 đến 255, một cách khác là dùng tám chân, mỗi chân mang một bit. A đọc cả tám chân khi thấy `ACK` lên HIGH.

Bây giờ, hãy giữ lại đúng một đường từ B về A. Thay vì đặt tám bit lên tám dây cùng lúc, B có thể đưa chúng lên **cùng một dây, lần lượt theo thời gian**. Đó là ý tưởng của truyền dữ liệu nối tiếp.

### Nhìn thấy bao nhiêu bit?

Thử gửi bốn bit `1 0 0 1`. Hai bit 0 nằm cạnh nhau nên khi chuyển từ bit thứ hai sang bit thứ ba, B vẫn giữ nguyên mức LOW. A sẽ không thấy một cạnh tín hiệu nào ở ranh giới đó.

![Bốn khoảng thời gian bằng nhau mang các bit 1, 0, 0, 1. Giữa hai bit 0 không có cạnh tín hiệu](images/06-18-bit-time.svg)

*Hình 06.18 — Giả sử hai bên đã biết thời điểm bắt đầu. Các đường nét đứt chia thời gian thành từng khoảng một bit. Mỗi chấm tròn là một lần A đọc dây ở giữa khoảng.*

Chỉ đếm cạnh như ở mục 06.5 sẽ không đủ. Muốn biết đoạn LOW kéo dài bao nhiêu bit, A cần biết mỗi bit chiếm bao nhiêu thời gian.

Trong DTM-01, nếu A bận thêm vài mili giây, B vẫn giữ `ACK` để đợi A. Còn ở Hình 06.18, đến giờ phát bit tiếp theo thì B cứ phát. Lúc A quay lại đọc, bit nó cần có thể đã đi qua từ lâu.

### Bit-banging

Giả sử mỗi bit kéo dài 100 µs. B dùng `digitalWrite()` đặt mức của bit đầu tiên, đến mốc 100 µs đặt mức của bit thứ hai, rồi tiếp tục ở các mốc 200 µs và 300 µs. A dùng `digitalRead()` ở các mốc 50, 150, 250 và 350 µs tính từ cùng thời điểm bắt đầu.

Khi phần mềm trực tiếp điều khiển GPIO và canh thời điểm phát hoặc lấy mẫu từng bit để thực hiện giao tiếp nối tiếp, kỹ thuật đó được gọi là **bit-banging**.

Cách này rất hữu ích khi một linh kiện đòi hỏi dạng xung đặc biệt mà các khối ngoại vi có sẵn không tạo được. Đổi lại, CPU phải dành thời gian phục vụ đường truyền. Nếu A định đọc ở 250 µs nhưng bận đến 320 µs mới đọc, nó vừa lấy nhầm bit thứ tư cho vị trí thứ ba.

### Vẫn hai đường tín hiệu, mỗi chiều một đường

Hãy nhìn lại Hình 06.14. Từ A sang B có một đường, từ B về A cũng có một đường. Nếu cho cả hai chiều lần lượt truyền các bit như trên, A có thể gửi lệnh đo và B có thể gửi về cả kết quả.

Một giao diện rất quen thuộc có cách nối như vậy là **UART** (*Universal Asynchronous Receiver/Transmitter*). Ở mỗi đầu, chân phát mang tên `TX`, chân nhận mang tên `RX`. Với hai thiết bị dùng cùng mức logic, `TX` của A đi đến `RX` của B và ngược lại. Hai bên vẫn cần GND chung.

Hai đường truyền hoạt động độc lập. Khi A vừa gửi xong một ký tự, UART của B không tự gửi lại một lời xác nhận rằng B đã đo xong nhiệt độ. Nếu A cần biết điều đó, chương trình của chúng ta vẫn phải quy định B sẽ trả lời thế nào.

UART phần cứng đảm nhiệm việc phát và lấy mẫu các bit. Hai đầu thống nhất tốc độ truyền, còn bên nhận tìm mốc bắt đầu của mỗi ký tự ngay trên đường tín hiệu. Không cần thêm một dây clock giữa A và B. Nhưng nếu đồng hồ ở một đầu bỗng chạy nhanh hơn thì sao?

### Chuyện thật — Khi Raspberry Pi đổi nhịp

![Mặt trên Raspberry Pi 3 Model B+ với hàng chân GPIO dọc mép trên](images/06-19-pi-3b-plus.jpg)

*Hình 06.19 — Raspberry Pi 3 Model B+. Hai hàng chân ở mép trên ảnh cũng đưa các tín hiệu UART ra ngoài. Ảnh của Apefred, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Raspberry_Pi_3_B%2B.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).*

Trên Raspberry Pi 3, hai khối UART có tên là PL011 và mini UART. Trong cấu hình mặc định, PL011 phục vụ Bluetooth. Công việc giao tiếp nối tiếp trên GPIO14 và GPIO15 được giao cho mini UART.

Mini UART lấy xung nhịp từ lõi VPU của chip. Nếu tần số ấy thay đổi mà bộ chia xung vẫn giữ nguyên, tốc độ truyền (*baud rate*) của mini UART cũng thay đổi theo. Chiếc máy tính đang nhận dữ liệu ở đầu kia hoàn toàn không biết chuyện đó. Nó vẫn lấy mẫu theo tốc độ cũ.

Hãy thử thu ngắn mỗi bit trong Hình 06.18 từ 100 µs xuống 80 µs nhưng giữ nguyên các chấm tròn. Bit thứ tư bây giờ bắt đầu ở 240 µs. Đến 250 µs, bên nhận vẫn tưởng mình đang đọc bit thứ ba, trong khi trên dây đã là bit thứ tư. Chỉ một lần đọc lệch như vậy cũng đủ làm thay đổi ký tự.

Đó là lý do khi bật mini UART làm cổng nối tiếp chính, Raspberry Pi OS giữ cố định tần số lõi VPU. Một thiết lập tưởng chỉ liên quan đến xung nhịp bên trong chip lại quyết định liệu máy tính ở đầu kia sợi dây có đọc đúng ký tự hay không.

Đến Chương 13, chúng ta sẽ quay lại với hai ESP32 để xem UART tìm điểm bắt đầu của một ký tự như thế nào và dùng hai đường tín hiệu ấy để truyền cả một thông điệp.

---

## 06.9. Chuyện bên lề — Chiếc nút BOOT trên ESP32

![Hai board ESP32 Classic 30P có hai nút hai bên cổng USB](images/06-20-classic.jpg)

*Hình 06.20 — Hai nút nhấn nằm hai bên cổng USB trên ESP32 Classic 30P. Ảnh của tác giả.*

Nếu đã có sẵn một nút nhấn trên board, tại sao từ đầu chúng ta lại mất công đi tìm một nút khác?

Hãy nhìn lại mạch BOOT ở mục 01.9. Trên ESP32 Classic 30P, nhấn BOOT kéo GPIO0 xuống GND. Sau khi firmware đã chạy, đó chính là một nút nhấn active LOW.

Hãy tách hai board theo hướng dẫn ở mục 06.7. Dùng một ESP32 Classic 30P với mạch LED ngoài ở Hình 06.7, không lắp nút rời. Trong chương trình công tắc điện tử ở mục 06.5, chỉ cần đổi một dòng.

```cpp
constexpr int BUTTON_PIN = 0;
```

Thả BOOT khi khởi động. Đợi chương trình chạy rồi nhấn BOOT. LED đổi trạng thái. Nhấn lần nữa, LED đổi trở lại.

Nhưng nếu giữ nguyên ngón tay trên BOOT trong lúc nhấn rồi thả EN, kết quả sẽ khác. Với cấu hình khởi động thông thường của board, ESP32 vào chế độ nạp chương trình. Lúc ấy, dù bạn nhấn BOOT thêm bao nhiêu lần, chương trình công tắc điện tử cũng chưa chạy để đọc nút. Thả BOOT rồi nhấn và thả EN để trở về chương trình cũ.

Cùng một tiếp điểm, cùng một mức LOW. Điều thay đổi là **ai đang đọc nó và đọc vào lúc nào**.

Đó cũng là lý do chúng ta bắt đầu với một nút rời trên GPIO18. Bạn có thể giữ nút ấy trong lúc reset để kiểm tra cách khởi tạo `stableState` mà không làm thay đổi chế độ boot của ESP32 Classic.

---

## 06.10. Tổng kết và tra cứu nhanh

| Hàm | Chức năng |
|---|---|
| `pinMode(pin, mode)` | Cấu hình chức năng của chân. |
| `digitalWrite(pin, value)` | Điều khiển mức logic đầu ra. |
| `digitalRead(pin)` | Đọc mức logic đầu vào. |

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

**Từ khóa**

`HIGH` · `LOW` · `Hi-Z` · `Push-pull` · `Open-drain` · `Pull-up` · `Pull-down` · `Active LOW` · `Floating` · `Rising edge` · `Falling edge` · `Debounce` · `Polling` · `Wired-AND` · `Handshake` · `Timeout` · `Bit-banging`

**Những điều cần nhớ**

- GPIO dùng logic 3,3 V. Đầu vào cần có mức xác định cả khi nút được thả hoặc thiết bị bên kia nhả dây.
- Với push-pull, ghi `HIGH` chủ động kéo lên. Với open-drain, ghi `HIGH` nhả đường dây. Không nối trực tiếp hai đầu ra push-pull với nhau.
- Khi đọc nút nhấn, phân biệt mức đang đọc, cạnh vừa xuất hiện và trạng thái đã ổn định sau khi lọc dội.
- Với DTM-01, mỗi đường có một bên phát. Hai bên giữ mức để đợi nhau. Khi truyền nối tiếp bằng bit-banging, phần mềm còn phải canh thời điểm của từng bit.

---

Một chân GPIO có thể bật LED. Hai chân GPIO có thể tạo nên một giao diện điều khiển thiết bị. Chỉ cần thay đổi quy ước về thời gian, cùng một đường dây có thể mang cả một chuỗi bit.

Nhưng hãy quay lại với chiếc máy in 3D. Để biết đầu in đã về đến vị trí gốc hay chưa, một bit có thể là đủ. Còn để biết đầu in đang ở 25 °C, 180 °C hay 210 °C thì sao?

Giả sử chúng ta đã có một mạch cảm biến cho ra điện áp thay đổi theo nhiệt độ. Nếu nhiều nhiệt độ khác nhau đều cho điện áp nằm trong vùng HIGH, `digitalRead()` sẽ trả về cùng một kết quả.

Lần này, chúng ta muốn biết điện áp trên chân ấy là bao nhiêu.

**Chương 07 — ADC: biến điện áp thành con số.**
