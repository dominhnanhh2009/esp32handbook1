# CHƯƠNG 01
# Nguồn điện, reset và quá trình khởi động

*From Power-On to Execution*

---

## 01.1. Trước khi dòng code đầu tiên được thực thi

Khi cắm cáp USB vào một development board ESP32, chúng ta thường thấy một đèn LED sáng lên. Máy tính có thể phát hiện một thiết bị USB mới, còn ESP32 bắt đầu thực hiện chương trình đã được nạp từ trước.

Tất cả diễn ra gần như ngay lập tức.

Nhưng hãy thử đặt một câu hỏi: **Nếu bộ nhớ Flash của ESP32 hoàn toàn trống, làm thế nào chúng ta có thể nạp chương trình vào nó?**

Để nhận dữ liệu từ máy tính, ESP32 cần thực thi một chương trình giao tiếp. Để ghi dữ liệu vào Flash, nó cũng cần thực thi một chương trình biết cách điều khiển bộ nhớ Flash.

Nhưng chúng ta chưa nạp bất kỳ chương trình nào.

Vậy chương trình đầu tiên đến từ đâu?

Câu trả lời nằm trong một chuỗi hoạt động đã được các kỹ sư thiết kế sẵn bên trong con chip và trên development board. Chuỗi hoạt động ấy bắt đầu từ một sự kiện rất đơn giản: điện áp xuất hiện trên đường cấp nguồn.

![ESP32-DevKitC V4 với module ESP32-WROOM-32E](images/01-01-devkitc-v4-photo.png)

*Hình 01.1 — ESP32-DevKitC V4 với module ESP32-WROOM-32E và các linh kiện hỗ trợ cấp nguồn, khởi động và nạp firmware. Ảnh của [Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [9]

Trước khi CPU có thể thực thi chương trình ứng dụng, một số công việc cần được thực hiện.

![boot flow](images/01-02-boot-flow.svg)

*Hình 01.2 — Hành trình từ lúc cấp nguồn đến khi chương trình ứng dụng được thực thi, trong chế độ khởi động thông thường.*

Trong chương này, chúng ta sẽ đi theo hành trình đó.

---

## 01.2. Hành trình của dòng điện

### Từ 5 V đến 3,3 V

Hãy quan sát các chân nguồn trên một development board ESP32.

Chúng ta thường bắt gặp ba ký hiệu:

| Ký hiệu | Ý nghĩa |
|---|---|
| `5V` hoặc `VIN` | Đường cấp nguồn đầu vào trên nhiều development board |
| `3V3` | Đường nguồn 3,3 V |
| `GND` | Điểm tham chiếu điện áp và đường dòng điện trở về |

Cổng USB thông thường cung cấp điện áp danh định 5 V. Trong khi đó, module ESP32 trên development board thường được cấp nguồn 3,3 V.

Giữa hai đường nguồn ấy cần có một thành phần thực hiện công việc chuyển đổi điện áp.

Thành phần đó là **voltage regulator — bộ ổn áp**.

![power path](images/01-03-power-path.svg)

*Hình 01.3 — Đường cấp nguồn điển hình trên development board. Một số linh kiện phụ trợ có thể được cấp nguồn theo cách khác tùy thiết kế.*

Một loại IC ổn áp rất phổ biến trên các development board ESP32 Classic là **AMS1117-3.3**. Chẳng hạn, schematic chính thức của ESP32-DevKitC V4, phiên bản ngày 25 tháng 2 năm 2020, sử dụng AMS1117-3.3 để tạo đường nguồn VDD33. [4]

AMS1117 là một bộ ổn áp tuyến tính thuộc nhóm **LDO — Low-Dropout Regulator**. Trên board, nhiệm vụ của nó là chuyển điện áp đầu vào 5 V thành nguồn 3,3 V ổn định cho ESP32.

Không nên tùy tiện cấp 9 V hoặc 12 V vào chân mang nhãn `VIN`: điện áp đầu vào cho phép phụ thuộc vào thiết kế cụ thể của board.

### Ba cách cấp nguồn cho development board

Trên ESP32-DevKitC chính thức và nhiều board có thiết kế tương tự, chúng ta có thể cấp nguồn theo ba cách.

**Cách 1 — Sử dụng cổng USB**

![power usb](images/01-u01-power-usb.svg)

Đây là lựa chọn thuận tiện nhất trong quá trình phát triển firmware.

Cổng USB vừa có thể cung cấp năng lượng, vừa tạo đường giao tiếp với máy tính nếu cáp và board hỗ trợ truyền dữ liệu.

**Cách 2 — Cấp nguồn vào chân 5V**

![power 5v](images/01-u02-power-5v.svg)

Nguồn 5 V đi qua mạch ổn áp có sẵn trên board.

Cách này hữu ích khi ESP32 hoạt động độc lập với máy tính.

**Cách 3 — Cấp nguồn trực tiếp vào chân 3V3**

![power 3v3](images/01-u03-power-3v3.svg)

Với cách này, chúng ta cấp điện trực tiếp vào đường nguồn 3,3 V, không sử dụng IC ổn áp 5 V xuống 3,3 V trên board để thực hiện việc chuyển đổi.

Nguồn bên ngoài phải có điện áp phù hợp, ổn định và đáp ứng được dòng tiêu thụ của hệ thống.

Đối với ESP32-DevKitC V4 và ESP32-S3-DevKitC-1 chính thức, Espressif quy định các phương án cấp nguồn ngoài và cấp nguồn USB là những lựa chọn loại trừ nhau, ngoại trừ việc hai cổng USB trên DevKitC S3 được phép sử dụng theo thiết kế của board. Với những board SuperMini hoặc board của nhà sản xuất khác, cần kiểm tra mạch nguồn cụ thể trước khi kết hợp nhiều nguồn. [9, 12]

### Chân 3V3 là đầu vào hay đầu ra?

Cả hai, nếu thiết kế board cho phép.

Khi board được cấp điện qua USB, chân 3V3 thường nối với đầu ra của IC ổn áp. Chúng ta có thể lấy điện từ đó để cấp cho một số linh kiện bên ngoài.

Khi board được cấp điện trực tiếp qua chân 3V3, chính chân này lại đóng vai trò đầu vào cấp nguồn.

Một chân nguồn không nhất thiết có hướng truyền năng lượng cố định như một chân tín hiệu.

Tuy nhiên, việc lấy nguồn từ chân 3V3 không có nghĩa là chúng ta được sử dụng toàn bộ dòng định mức của IC ổn áp. ESP32 và các linh kiện trên board cũng đang sử dụng nguồn điện đó.

---

## 01.3. GND — Điểm mà các thiết bị cần thống nhất với nhau

Điện áp không phải là một đại lượng tuyệt đối tại một điểm. Nó biểu diễn sự chênh lệch điện thế giữa hai điểm.

Khi nói một chân GPIO đang ở mức 3,3 V, chúng ta thường có ý rằng điện áp của chân đó cao hơn GND của hệ thống 3,3 V.

Hãy xét hai ESP32 được cấp nguồn từ hai bộ nguồn độc lập.

![ground missing](images/01-u04-ground-missing.svg)

ESP32 A đưa chân GPIO lên 3,3 V so với GND của nó.

Nhưng ESP32 B lại xác định mức điện áp nhận được so với GND của chính nó.

Nếu hai điểm GND không có một quan hệ điện thế xác định, ESP32 B không có cơ sở để nhận tín hiệu một cách đáng tin cậy. Đồng thời, mạch cũng thiếu đường dòng điện trở về thích hợp cho giao tiếp.

Giải pháp thông thường là nối chung GND.

![ground common](images/01-04-ground-common.svg)

*Hình 01.4 — Hai thiết bị sử dụng chung điểm tham chiếu điện áp khi giao tiếp bằng tín hiệu đơn đầu (single-ended).*

Bây giờ, khi ESP32 A tạo ra mức 3,3 V, ESP32 B có thể diễn giải mức điện áp đó trên cùng một hệ tham chiếu.

Điều thú vị là đôi khi một mạch vẫn hoạt động dù chúng ta quên nối dây GND.

Chẳng hạn, hai ESP32 có thể cùng được cắm vào các cổng USB của một máy tính. Trong trường hợp này, đường GND có thể đã được nối với nhau thông qua máy tính.

Sự kết nối ấy tồn tại, chỉ là chúng ta không nhìn thấy nó trên breadboard.

### Common ground không có nghĩa là common power supply

Hai thiết bị có thể sử dụng hai nguồn dương khác nhau nhưng vẫn nối chung GND.

![ground independent](images/01-u05-ground-independent.svg)

Không cần nối đường 5 V với đường 3,3 V. Trên thực tế, nối trực tiếp hai đường nguồn đó có thể gây hỏng mạch.

Chúng ta chỉ cần một điểm tham chiếu chung thích hợp cho tín hiệu, đồng thời bảo đảm điện áp tín hiệu tương thích với thiết bị nhận.

Các hệ thống cách ly điện hoặc sử dụng phương thức truyền tín hiệu khác có thể không cần nối chung GND theo cách này. Tuy nhiên, với những mạch ESP32 trên breadboard trong cuốn sách, common ground là lựa chọn thông thường.

---

## 01.4. Điện áp nguồn không phải điện áp logic

Một development board ESP32 nhận nguồn 5 V từ USB.

Vậy có thể đưa tín hiệu 5 V vào GPIO của nó không?

**Không.**

Điện áp mà development board chấp nhận tại đầu vào cấp nguồn và điện áp mà GPIO của chip chấp nhận là hai thông số khác nhau.

![logic vs power](images/01-05-logic-vs-power.svg)

*Hình 01.5 — Bộ ổn áp trên development board bảo vệ đường cấp nguồn theo thiết kế của nó, không chuyển đổi điện áp cho các chân GPIO.*

Các GPIO thông thường của những ESP32 được sử dụng trong cuốn sách hoạt động với logic 3,3 V. Không nên coi chúng là các chân đầu vào chịu được logic 5 V.

### Level shifting — Chuyển đổi mức logic

Để đưa tín hiệu digital 5 V vào ESP32, chúng ta cần chuyển nó về mức logic phù hợp, chẳng hạn bằng cầu chia áp hoặc mạch chuyển mức logic (*level shifter*). Cách lựa chọn và sử dụng sẽ được đề cập khi tìm hiểu GPIO và các bus giao tiếp.

Còn theo chiều ngược lại, tín hiệu 3,3 V từ ESP32 có được thiết bị 5 V nhận thành HIGH hay không phụ thuộc vào ngưỡng logic của thiết bị nhận.

Chỉ biết điện áp nguồn của thiết bị là chưa đủ.

### Khi GPIO vô tình trở thành chân cấp nguồn

Hãy tưởng tượng hai thiết bị được nối với nhau, nhưng chỉ một thiết bị đang được cấp điện.

![backpower devices](images/01-u06-backpower-devices.svg)

Một câu hỏi thú vị xuất hiện: chuyện gì xảy ra nếu thiết bị A đưa điện áp lên GPIO của ESP32 B khi chính ESP32 B chưa có nguồn?

Trong nhiều thiết kế IC, chân tín hiệu có các cấu trúc bảo vệ điện áp. Khi điện áp đầu vào vượt quá đường nguồn nội bộ, dòng điện có thể đi qua những cấu trúc bảo vệ hoặc các đường dẫn bán dẫn bên trong.

![backpower path](images/01-06-backpower-path.svg)

*Hình 01.6 — Mô hình khái niệm về khả năng dòng điện đi từ GPIO vào hệ thống nguồn nội bộ. Cấu trúc bảo vệ thực tế phụ thuộc vào thiết kế từng IC và từng chân.*

Kết quả có thể là ESP32 được cấp một lượng năng lượng ngoài ý muốn thông qua chân GPIO, dù dây cấp nguồn chính đã bị ngắt.

Hiện tượng này thường được gọi là **back-powering** hoặc **phantom powering**.

Nó có thể khiến một phần mạch hoạt động không đúng trạng thái, làm xuất hiện điện áp bất thường trên đường nguồn, hoặc gây hư hỏng linh kiện nếu dòng điện vượt giới hạn cho phép.

Vì vậy, ngoài việc lựa chọn đúng mức logic, thiết kế hệ thống còn cần quan tâm đến thứ tự bật và tắt nguồn của các thiết bị kết nối với nhau.

---

## 01.5. Khi nguồn điện không hoàn hảo

Trong các sơ đồ mạch, đường 3,3 V thường được biểu diễn bằng một đường thẳng với nhãn `3V3`.

Trong thế giới thực, điện áp trên đường đó có thể thay đổi liên tục.

ESP32 không tiêu thụ một dòng điện cố định trong suốt quá trình hoạt động. Khi CPU thay đổi khối lượng công việc, ngoại vi được bật hoặc radio bắt đầu truyền dữ liệu, dòng tiêu thụ có thể thay đổi đáng kể.

Đặc biệt, việc truyền tín hiệu vô tuyến có thể tạo ra những đợt tăng dòng điện rất nhanh. Espressif lưu ý hiện tượng này trong hướng dẫn thiết kế nguồn cho ESP32. [1]

### Một nguồn 5 V có thực sự cung cấp 5 V?

Giả sử ESP32 được cấp nguồn qua một dây USB.

Nguồn điện, dây dẫn, đầu nối và đường mạch PCB đều có điện trở nhất định.

Chúng ta có thể gộp ảnh hưởng đó thành một điện trở tương đương.

![source resistance](images/01-u07-source-resistance.svg)

Có thể hình dung đường cấp nguồn và tải tương đương của ESP32 như một cầu chia áp, trong đó tải thay đổi theo từng thời điểm hoạt động. **Khi ESP32 cần nhiều dòng điện hơn, phần điện áp sụt trên đường cấp nguồn tăng lên, khiến điện áp đến board có thể giảm xuống.**

### Những khoảng thời gian rất ngắn

Giả sử dòng tiêu thụ của ESP32 biến đổi theo dạng sau:

![load dips](images/01-07-load-dips.svg)

*Hình 01.7 — Minh họa sự sụt áp có thể xuất hiện khi dòng tải tăng đột ngột. Dạng sóng mang tính nguyên lý, không phải kết quả đo thực tế.*

Nếu hiện tượng chỉ kéo dài vài microsecond hoặc millisecond, đồng hồ vạn năng thông thường có thể không hiển thị được mức điện áp thấp nhất.

Chúng ta vẫn nhìn thấy 3,3 V trên màn hình đồng hồ, trong khi ESP32 đã trải qua một khoảng thời gian mà nguồn điện không đủ ổn định.

Để quan sát những biến đổi nhanh như vậy, oscilloscope — máy hiện sóng — là công cụ phù hợp hơn.

### Decoupling capacitor — Kho năng lượng đặt cạnh tải

Có một cách giúp nguồn điện đáp ứng tốt hơn với những thay đổi dòng điện nhanh: đặt tụ điện gần linh kiện tiêu thụ năng lượng.

![decoupling](images/01-08-decoupling.svg)

*Hình 01.8 — Tụ decoupling được mắc song song giữa đường nguồn và GND, đặt gần tải.*

Khi nguồn điện ổn định, tụ điện được nạp. Khi ESP32 đột ngột cần nhiều dòng điện hơn, tụ cấp bù một phần dòng điện trong thời gian ngắn, giúp hạn chế sụt áp.

### Tại sao trên PCB lại có nhiều tụ điện khác nhau?

Nếu một tụ 100 µF có thể lưu trữ nhiều điện tích hơn một tụ 0,1 µF, tại sao chúng ta không thay tất cả các tụ nhỏ bằng tụ lớn?

Bởi vì tụ điện thực tế không chỉ có điện dung.

Nó còn có điện trở nối tiếp tương đương — ESR — và điện cảm nối tiếp tương đương — ESL. Những đặc tính này ảnh hưởng đến khả năng đáp ứng với các biến đổi dòng điện ở những dải tần số khác nhau.

Các tụ gốm nhỏ đặt sát chân cấp nguồn của chip thường rất hữu ích đối với các biến đổi nhanh. Những tụ có điện dung lớn hơn thường hỗ trợ các biến đổi tải kéo dài hơn.

![decoupling placement](images/01-09-decoupling-placement.svg)

*Hình 01.9 — Các tụ có điện dung khác nhau có thể phối hợp để cải thiện đặc tính của hệ thống nguồn.*

Đối với ESP32, ESP32-S3 và ESP32-C3, Espressif khuyến nghị nguồn đơn 3,3 V có khả năng cung cấp ít nhất 500 mA, đồng thời sử dụng các tụ phù hợp tại đầu nguồn và gần những chân cấp nguồn của SoC. Tụ 10 µF và tụ 0,1 µF xuất hiện thường xuyên trong các thiết kế tham chiếu. [1–3]

Thông số 500 mA là khả năng cấp dòng được khuyến nghị của nguồn, không có nghĩa ESP32 luôn tiêu thụ 500 mA. Nếu hệ thống còn sử dụng màn hình, cảm biến hoặc những tải khác, nguồn phải đáp ứng cả phần dòng điện bổ sung của chúng.

### Brownout — Khi điện áp không còn đủ để tin tưởng CPU

Các mạch digital chỉ hoạt động đáng tin cậy trong một phạm vi điện áp nhất định.

Khi nguồn điện giảm xuống quá thấp, transistor bên trong chip có thể không chuyển trạng thái đúng tốc độ. Các phép tính, hoạt động giao tiếp hoặc truy cập bộ nhớ có thể không còn đáng tin cậy.

Thay vì để CPU tiếp tục thực thi trong điều kiện đó, ESP32 có một cơ chế phát hiện nguồn điện thấp:

**Brownout detector.**

![brownout block](images/01-10-brownout-block.svg)

*Hình 01.10 — Mô hình chức năng của brownout detector. Mạch giám sát nguồn có thể yêu cầu reset hệ thống khi phát hiện điện áp xuống dưới ngưỡng.*

Khi điện áp giảm xuống dưới ngưỡng được thiết lập, brownout detector có thể yêu cầu hệ thống reset.

Một thông báo thường gặp trong quá trình phát triển firmware là:

```text
Brownout detector was triggered
```

Thông báo này cho biết cơ chế phát hiện sụt áp đã được kích hoạt. Nếu điện áp giảm quá nhanh, thông báo có thể bị cắt ngang trước khi được truyền hết. [10]

![brownout wave](images/01-11-brownout-wave.svg)

*Hình 01.11 — Minh họa nguồn điện giảm xuống dưới ngưỡng brownout rồi phục hồi. Ngưỡng và timing thực tế phụ thuộc vào SoC và cấu hình hệ thống.*

Nếu nguồn điện không đủ, ESP32 có thể rơi vào một vòng lặp khá thú vị:

![brownout loop](images/01-u08-brownout-loop.svg)

Điều khiến lỗi này khó phát hiện là ESP32 có thể chạy hoàn toàn bình thường với một chương trình nhấp nháy LED, nhưng lại liên tục reset khi sử dụng Wi-Fi.

Chúng ta có thể dành hàng giờ tìm lỗi trong chương trình mạng, trong khi thủ phạm thực sự chỉ là một sợi cáp USB.

---

## 01.6. EN — Công tắc đánh thức con chip

Nguồn điện đã đạt 3,3 V.

Liệu CPU có nên bắt đầu chạy ngay khi điều đó xảy ra?

Không nhất thiết.

Khi một hệ thống vừa được cấp điện, các đường nguồn cần thời gian để ổn định. Một số điện áp bên trong chip cũng cần được thiết lập trước khi các khối xử lý có thể hoạt động chính xác.

Để kiểm soát thời điểm bắt đầu hoạt động, ESP32 có một chân đặc biệt thường được ghi trên development board là:

**EN — Enable.**

Trong tài liệu kỹ thuật, chân tương ứng được gọi là `CHIP_PU` trên ESP32 Classic và S3, hoặc `CHIP_EN` trên ESP32-C3.

| Trạng thái EN | Hoạt động |
|---|---|
| LOW | Chip bị vô hiệu hóa, được giữ trong trạng thái reset |
| HIGH | Cho phép chip hoạt động khi các điều kiện khác được đáp ứng |

EN không phải một GPIO đa dụng. Nó là một tín hiệu điều khiển phần cứng của chip.

### Chờ nguồn ổn định rồi mới khởi động

Development board có thể sử dụng mạch tạo trễ bằng tụ điện (RC) hoặc IC giám sát nguồn chuyên dụng (*voltage supervisor*) để giữ EN ở trạng thái LOW trong lúc nguồn chưa ổn định, rồi cho EN chuyển lên HIGH.

![en timing](images/01-12-en-timing.svg)

*Hình 01.12 — Độ trễ của EN giúp nguồn có thêm thời gian ổn định trước khi chip được kích hoạt.*

Theo Espressif, trên cả Classic, S3 và C3, cần dành ít nhất 50 µs cho nguồn ổn định trước khi enable chip; khi reset bằng EN, cần giữ tín hiệu dưới ngưỡng reset ít nhất 50 µs. Đây là yêu cầu tối thiểu, không phải độ trễ cố định của mọi board. [1–3]

Nút RESET thường kéo EN xuống LOW khi nhấn và cho EN trở lại HIGH khi thả.

### Reset không giống với ngắt nguồn

Khi nhấn nút RESET trên development board, IC ổn áp thường vẫn hoạt động.

Đèn báo nguồn có thể vẫn sáng. Các cảm biến và module bên ngoài lấy điện từ đường 3,3 V cũng có thể tiếp tục hoạt động.

Chúng ta đang reset ESP32, không nhất thiết reset toàn bộ hệ thống điện tử.

Điều này có một hệ quả quan trọng.

Giả sử ESP32 đang giao tiếp với một thiết bị bên ngoài. Giữa quá trình giao tiếp, ESP32 bị reset. Sau khi khởi động lại, nó bắt đầu với trạng thái chương trình mới, trong khi thiết bị bên ngoài vẫn có thể giữ nguyên trạng thái cũ.

Hai thiết bị không còn thống nhất với nhau về những việc đã diễn ra trước đó.

Một firmware tốt cần có khả năng khởi tạo lại giao tiếp trong tình huống này, thay vì mặc định mọi linh kiện khác cũng vừa được bật nguồn.

---

## 01.7. Strapping pins — Những chân GPIO có hai cuộc đời

ESP32 đã có nguồn điện ổn định.

EN đã chuyển lên HIGH.

Bây giờ con chip cần đưa ra một số quyết định.

Nó sẽ chạy chương trình đã lưu trong Flash, hay chờ máy tính gửi chương trình mới?

Một số cấu hình phần cứng ban đầu sẽ được lựa chọn như thế nào?

Những quyết định này cần được đưa ra trước khi chương trình ứng dụng có cơ hội cấu hình GPIO.

Vậy làm thế nào để người thiết kế mạch truyền những thông tin đó cho chip?

Một giải pháp rất đơn giản: sử dụng mức điện áp của một số chân vật lý như những bit cấu hình.

Các chân đó được gọi là **strapping pins**, đôi khi còn được gọi là bootstrap pins.

### Một bit cấu hình phần cứng

Hãy hình dung một chân có hai đường xử lý bên trong chip.

![strap latch](images/01-13-strap-latch.svg)

*Hình 01.13 — Mô hình khái niệm của một strapping pin. Trạng thái logic được chốt vào phần cứng khi khởi động, đồng thời chân vẫn có thể phục vụ những chức năng khác sau đó.*

Trong quá trình khởi động, phần cứng đọc mức logic của chân và lưu trạng thái vào các bit cấu hình tương ứng.

Sau giai đoạn lấy mẫu, chân có thể được sử dụng cho những mục đích khác mà nó hỗ trợ.

Điểm thú vị nằm ở việc cùng một chân vật lý có hai vai trò khác nhau tại hai thời điểm khác nhau.

![strap roles](images/01-u09-strap-roles.svg)

Đối với quá trình chọn chế độ boot, việc thay đổi mức điện áp sau giai đoạn lấy mẫu không làm ESP32 lập tức chuyển sang một chế độ khởi động khác.

Muốn áp dụng cấu hình boot mới, thông thường chúng ta phải thực hiện một lần khởi động hoặc reset chip thích hợp.

### Những strapping pin trên ba dòng ESP32

Khi lựa chọn GPIO để nối thiết bị ngoài, hãy ưu tiên các chân không phải strapping pin. Nếu cần sử dụng strapping pin, tránh để mạch ngoài ép chân sang mức không mong muốn trong lúc cấp nguồn hoặc reset.

| SoC | Strapping pins | Lưu ý khi boot |
|---|---|---|
| ESP32 Classic | GPIO0, GPIO2, GPIO5, GPIO12, GPIO15 | Không kéo GPIO0 xuống LOW khi muốn chạy firmware; để vào Download Mode, GPIO0 và GPIO2 phải LOW. Tránh kéo GPIO12 lên HIGH nếu board dùng cấu hình nguồn Flash 3,3 V do strap chọn. |
| ESP32-S3 | GPIO0, GPIO3, GPIO45, GPIO46 | Không kéo GPIO0 xuống LOW khi muốn chạy firmware; để vào Download Mode thông thường, GPIO0 và GPIO46 phải LOW. Tránh ép GPIO45 HIGH nếu board dùng cấu hình nguồn bộ nhớ 3,3 V do strap chọn. |
| ESP32-C3 | GPIO2, GPIO8, GPIO9 | Không kéo GPIO9 xuống LOW khi muốn chạy firmware; để vào Download Mode, GPIO9 phải LOW và GPIO8 HIGH. Espressif khuyến nghị GPIO2 HIGH khi boot. |

*Bảng 01.1 — Các strapping pin của ba dòng SoC mục tiêu. Không phải mọi chân trong bảng đều được đưa ra ngoài trên tất cả development board.* [1–3, 5–7]

Với các chân strapping còn lại, nên để nguyên trạng thái mặc định của board trong lúc khởi động nếu không có lý do cụ thể để thay đổi cấu hình. Chương 02 sẽ chỉ rõ các chân này trên từng board.

### Nếu không có gì kết nối với strapping pin thì sao?

Một số strapping pin đã có pull-up hoặc pull-down nội bộ để xác định mức logic mặc định. Chẳng hạn, GPIO0 trên Classic và S3, GPIO9 trên C3 có pull-up nội. Mạch ngoài vẫn có thể lấn át các điện trở kéo yếu này và làm thay đổi cấu hình khởi động.

### Tại sao mạch chạy tốt sau khi nối dây, nhưng không khởi động được nếu nối dây trước?

Giả sử chúng ta đang sử dụng GPIO0 của ESP32 Classic để đọc một nút nhấn.

Trong quá trình hoạt động, chương trình có thể đọc nút bình thường.

Nhưng nếu nút được giữ tại thời điểm reset, nó có thể kéo GPIO0 xuống LOW và khiến ESP32 chọn Download Boot.

![strap context](images/01-u10-strap-context.svg)

Cùng một tín hiệu điện áp, nhưng ý nghĩa của nó phụ thuộc vào thời điểm xuất hiện.

Không có lỗi nào trong hàm đọc GPIO của chương trình.

Vấn đề là chương trình có thể chưa bao giờ được thực thi.

### Setup time và hold time

Strapping pin không chỉ cần đạt đúng mức logic. Nó còn phải đạt đúng mức logic vào đúng thời điểm.

![strap timing](images/01-14-strap-timing.svg)

*Hình 01.14 — Minh họa thời gian thiết lập và giữ tín hiệu strapping quanh thời điểm giải phóng reset. Mức HIGH trong hình chỉ là một ví dụ; mức cần giữ phụ thuộc cấu hình mong muốn.*

Hai khái niệm thường gặp trong các hệ thống digital là:

**Setup time:** khoảng thời gian tín hiệu cần ổn định trước thời điểm tham chiếu của việc lấy mẫu.

**Hold time:** khoảng thời gian tín hiệu cần tiếp tục được giữ ổn định sau thời điểm tham chiếu đó.

Hướng dẫn thiết kế của Espressif cho các SoC mục tiêu quy định thời gian hold tối thiểu 3 ms đối với strapping sau khi chân enable được đưa lên HIGH. [1–3]

Điều này giải thích tại sao việc thêm một tụ điện vào strapping pin đôi khi làm thay đổi cách ESP32 khởi động.

Tụ điện có thể giữ điện áp của chân ở LOW lâu hơn dự kiến. Nếu khoảng thời gian ấy trùng với giai đoạn lấy mẫu cấu hình boot, chip sẽ nhận một giá trị khác với giá trị ổn định cuối cùng của mạch.

Tụ điện không biết rằng đây là một GPIO đặc biệt. Nó chỉ đang thực hiện đúng những gì một tụ điện thường làm.

---

## 01.8. ROM bootloader — Chương trình có trước mọi chương trình

Quay trở lại câu hỏi ở đầu chương.

Nếu Flash hoàn toàn trống, chương trình đầu tiên của ESP32 đến từ đâu?

Câu trả lời là **ROM**.

Trong Chương 00, chúng ta đã phân biệt ROM với Flash. Cả hai đều có khả năng giữ dữ liệu khi mất điện, nhưng ROM bên trong ESP32 chứa mã đã được tích hợp khi sản xuất chip.

Trong quá trình khởi động thông thường sau reset, CPU bắt đầu thực thi mã từ một vị trí được xác định sẵn, gọi là **reset vector**.

Vị trí này dẫn đến chương trình khởi động nằm trong ROM.

![rom cpu](images/01-15-rom-cpu.svg)

*Hình 01.15 — CPU bắt đầu thực thi mã khởi động có sẵn trong ROM.*

ROM boot code đã tồn tại ngay cả khi:

- ESP32 chưa từng được người dùng lập trình.
- Bộ nhớ Flash đã bị xóa hoàn toàn.
- Chương trình ứng dụng bị lỗi hoặc không thể khởi động.

Đây là nền tảng giúp ESP32 có thể được lập trình mà không cần người dùng cài đặt trước một chương trình nạp firmware vào Flash.

### Hai con đường từ ROM

Sau khi thực hiện những bước khởi tạo cần thiết, ROM bootloader xác định chế độ khởi động dựa trên trạng thái cấu hình của phần cứng.

![rom branches](images/01-16-rom-branches.svg)

*Hình 01.16 — Hai nhánh hoạt động chính của quá trình boot.*

Nếu chọn SPI Boot, ESP32 bắt đầu quá trình đọc và thực thi firmware được lưu trong Flash.

Nếu chọn Download Boot, ROM cung cấp cơ chế giao tiếp để công cụ trên máy tính có thể trao đổi dữ liệu với chip và thực hiện những thao tác cần thiết để nạp firmware.

Classic thông thường được nạp qua UART. S3 và C3 còn có thể sử dụng những đường giao tiếp USB được hỗ trợ trực tiếp bởi SoC.

### Tại sao cần hai bootloader?

Trong hệ thống phần mềm thông thường của ESP32, chúng ta không chuyển trực tiếp từ ROM sang chương trình ứng dụng.

Giữa hai thành phần còn có một chương trình khởi động khác.

![two bootloaders](images/01-17-two-bootloaders.svg)

*Hình 01.17 — Chuỗi khởi động firmware thông thường trên ESP32.*

**First-stage bootloader** nằm trong ROM. Nó thực hiện các bước khởi động cơ bản và cung cấp nền tảng để tải giai đoạn tiếp theo.

**Second-stage bootloader** thường nằm trong Flash. Vì có thể được xây dựng và nạp lại, nó linh hoạt hơn mã đã được tích hợp cố định trong ROM.

Bootloader giai đoạn hai có thể thực hiện những công việc như đọc bảng phân vùng, lựa chọn firmware cần chạy, thiết lập việc truy cập bộ nhớ, kiểm tra tính hợp lệ của chương trình và chuyển quyền điều khiển sang ứng dụng. [8]

Để hiểu tại sao cần có bước lựa chọn ứng dụng, hãy tưởng tượng một ESP32 lưu hai phiên bản firmware trong Flash.

![flash layout](images/01-18-flash-layout.svg)

*Hình 01.18 — Một bố cục Flash minh họa có hai vùng lưu firmware. Không biểu diễn vị trí và kích thước phân vùng cụ thể.*

Khi cập nhật chương trình qua mạng, hệ thống có thể lưu firmware mới vào một vùng khác thay vì lập tức ghi đè phiên bản đang chạy.

Ở lần khởi động tiếp theo, bootloader sẽ lựa chọn ứng dụng dựa trên thông tin phân vùng và trạng thái cập nhật.

Chúng ta sẽ quay lại cơ chế này trong Chương 35 khi tìm hiểu OTA — *Over-the-Air Update*.

### Một khác biệt nhỏ giữa Classic, S3 và C3

ROM bootloader cần biết nơi tìm bootloader giai đoạn hai trong Flash.

Trong bố cục firmware thông thường được Espressif sử dụng:

| SoC | Địa chỉ second-stage bootloader trong Flash |
|---|---:|
| ESP32 Classic | `0x1000` |
| ESP32-S3 | `0x0000` |
| ESP32-C3 | `0x0000` |

Đây là một trong những lý do không nên giả định các file firmware đã biên dịch hoặc các địa chỉ nạp Flash có thể được sử dụng giống nhau trên mọi dòng ESP32. [8]

### Firmware có được sao chép toàn bộ vào RAM không?

Không nhất thiết.

Một ESP32 có thể sở hữu vài megabyte Flash nhưng chỉ có vài trăm kilobyte SRAM nội.

Nếu chương trình luôn phải được sao chép toàn bộ từ Flash vào SRAM trước khi thực thi, điều đó sẽ tạo ra một giới hạn rất lớn.

ESP32 có cơ chế cho phép ánh xạ những vùng thích hợp của Flash vào không gian địa chỉ của CPU và truy cập chúng thông qua cache. Một số phần khác của chương trình được sao chép vào RAM trong quá trình khởi động.

![flash cache](images/01-19-flash-cache.svg)

*Hình 01.19 — Hai cách chương trình có thể sử dụng dữ liệu từ Flash: nạp các phần cần thiết vào RAM hoặc truy cập các vùng được ánh xạ thông qua cache.*

Đây là một trong những cơ chế quan trọng giúp ESP32 tận dụng bộ nhớ Flash lớn hơn nhiều so với SRAM nội.

Chúng ta sẽ nghiên cứu chi tiết hơn trong Chương 04.

---

## 01.9. Hai nút BOOT và RESET

Đến đây, chúng ta đã có đủ kiến thức để hiểu hai nút nhấn thường xuất hiện trên development board ESP32.

| Nút | Tác động phần cứng |
|---|---|
| RESET hoặc EN | Kéo chân enable xuống LOW |
| BOOT | Kéo strapping pin chọn chế độ boot xuống LOW |

Nút BOOT thường kết nối với GPIO0 trên Classic và S3, hoặc GPIO9 trên C3.

![boot button](images/01-20-boot-button.svg)

*Hình 01.20 — Mạch nút BOOT. Điện trở pull-up có thể là điện trở nội, điện trở ngoài hoặc sự kết hợp của cả hai.*

### Tự đưa ESP32 vào Download Mode

Chúng ta có thể thực hiện việc này mà không cần viết một dòng chương trình nào.

Với development board có nút BOOT và RESET, đồng thời các strapping pin khác đang ở điều kiện phù hợp:

1. Nhấn và giữ nút BOOT.
2. Nhấn nút RESET.
3. Thả nút RESET, tiếp tục giữ BOOT.
4. Thả nút BOOT sau khi chip đã có thời gian lấy mẫu cấu hình khởi động.

Hãy quan sát ý nghĩa của từng thao tác.

![boot manual flow](images/01-u11-boot-manual-flow.svg)

Dưới góc nhìn phần cứng, toàn bộ thao tác có thể được biểu diễn bằng hai tín hiệu.

![boot manual timing](images/01-21-boot-manual-timing.svg)

*Hình 01.21 — Trình tự tín hiệu khi đưa ESP32 vào Download Mode bằng hai nút nhấn.*

Thao tác này không tự xóa Flash.

Nó chỉ khiến ESP32 đi vào một chế độ khởi động khác, nơi công cụ nạp firmware có thể giao tiếp với chip.

Để trở lại chế độ chạy chương trình thông thường, chỉ cần thả BOOT và nhấn RESET một lần nữa, nếu Flash đã có firmware hợp lệ.

### Tại sao thông thường chúng ta không cần nhấn BOOT?

Khi sử dụng một development board có hỗ trợ nạp firmware tự động, chúng ta thường chỉ cần yêu cầu máy tính thực hiện việc upload.

ESP32 tự reset, chuyển sang Download Mode, nhận firmware, rồi khởi động lại.

Nhưng nút BOOT và RESET đều là những linh kiện vật lý trên board.

Làm thế nào máy tính điều khiển được chúng?

---

## 01.10. Auto-reset — Khi máy tính tự nhấn nút BOOT

Trong Chương 00, chúng ta đã gặp chip USB-to-UART như CP2102 và CH340.

Ngoài việc chuyển đổi dữ liệu giữa USB và UART, nhiều chip loại này còn có một số đường tín hiệu điều khiển kế thừa từ chuẩn giao tiếp nối tiếp.

Hai tín hiệu đặc biệt hữu ích đối với ESP32 là:

| Tín hiệu | Tên đầy đủ |
|---|---|
| DTR | Data Terminal Ready |
| RTS | Request To Send |

Tên gọi ban đầu của chúng liên quan đến việc điều khiển giao tiếp nối tiếp giữa các thiết bị.

Tuy nhiên, trên nhiều development board ESP32, chúng được tận dụng cho một mục đích khác.

Máy tính có thể thay đổi trạng thái của DTR và RTS thông qua USB-to-UART bridge. Nếu kết nối thích hợp hai tín hiệu này với GPIO boot và EN, máy tính sẽ có khả năng điều khiển chế độ khởi động của ESP32.

![autoreset block](images/01-22-autoreset-block.svg)

*Hình 01.22 — USB-to-UART bridge vừa truyền dữ liệu, vừa điều khiển quá trình khởi động thông qua mạch auto-reset.*

Trên ESP32 Classic, khối **auto-reset** nhận hai tín hiệu DTR/RTS và điều khiển EN cùng GPIO0 theo trình tự thích hợp để chip vào Download Mode. Sau khi nạp firmware, nó có thể đưa ESP32 trở lại chế độ khởi động thông thường. Các board S3/C3 sử dụng USB-to-UART bridge cũng có thể dùng mạch tương tự. Cấu trúc mạch thực tế của ESP32 Classic được phân tích trong phần Đọc thêm ở cuối chương. [5–7]

### Nếu board không có USB-to-UART bridge thì sao?

ESP32 Classic không có ngoại vi USB tích hợp để thực hiện giao tiếp USB trực tiếp theo cách của S3 và C3.

Nhưng ESP32-S3 và ESP32-C3 có bộ điều khiển **USB Serial/JTAG** bên trong SoC.

![native usb](images/01-23-native-usb.svg)

*Hình 01.23 — Hai con đường nạp firmware qua USB: sử dụng bridge bên ngoài hoặc ngoại vi USB Serial/JTAG tích hợp.*

Bộ điều khiển USB Serial/JTAG trên S3 và C3 có khả năng hỗ trợ chuyển sang Download Mode tự động mà không cần sử dụng mạch DTR/RTS bằng transistor bên ngoài theo cách trên. [11]

Tuy nhiên, trong một số tình huống — chẳng hạn chương trình ứng dụng đã cấu hình lại các chân USB — kết nối USB có thể không còn hoạt động như mong muốn.

Khi đó, hai nút BOOT và RESET vẫn là một phương tiện quan trọng để khôi phục khả năng nạp chương trình.

Chúng không phụ thuộc vào việc chương trình ứng dụng của chúng ta có chạy đúng hay không.

---

## 01.11. Một vài thí nghiệm trước khi viết code

Trong chương này, chúng ta chưa cần cài đặt môi trường lập trình.

Tất cả những thí nghiệm sau đều có thể thực hiện với một development board ESP32, cáp USB và một đồng hồ vạn năng.

### Thí nghiệm 1 — Theo dấu nguồn điện

Cấp nguồn cho ESP32 qua cổng USB.

Chuyển đồng hồ vạn năng sang chế độ đo điện áp một chiều DC, kết nối đúng cổng đo điện áp, sau đó đặt que đen tại GND của board.

Dùng que đỏ lần lượt đo chân 5V và 3V3 đã được xác định đúng theo ký hiệu của board.

![meter](images/01-u12-meter.svg)

| Điểm đo | Kết quả mong đợi trên thiết kế điển hình |
|---|---|
| 5V | Khoảng 5 V, có thể thấp hơn do mạch nguồn |
| 3V3 | Khoảng 3,3 V |

Không để que đo chạm đồng thời hai chân liền kề.

Nếu chân 5V đo được gần 4,7–4,9 V thay vì đúng 5,00 V, điều này chưa nhất thiết có nghĩa board bị lỗi.

Trên một số thiết kế, đường nguồn USB đi qua diode bảo vệ hoặc những linh kiện khác trước khi đến chân 5V.

Chẳng hạn, ESP32-DevKitC V4 sử dụng diode BAT760-7 giữa đường VBUS từ USB và đường EXT_5V. [4]

### Thí nghiệm 2 — Quan sát chân EN

Nếu board có đưa chân EN hoặc RST ra ngoài, đặt đồng hồ đo điện áp giữa chân đó và GND.

| Thao tác | Điện áp mong đợi |
|---|---|
| Không nhấn RESET | Gần 3,3 V |
| Nhấn và giữ RESET | Gần 0 V |
| Thả RESET | Trở về gần 3,3 V |

Trong lúc giữ RESET, hãy đo lại điện áp trên chân 3V3.

Trên thiết kế thông thường, chúng ta vẫn đo được khoảng 3,3 V.

Điều này xác nhận rằng nút RESET đang điều khiển trạng thái của chip, chứ không nhất thiết ngắt đường cấp nguồn của development board.

Đồng hồ vạn năng không đủ nhanh để mô tả đầy đủ đường cong nạp của tụ EN. Muốn quan sát đường cong đó, chúng ta cần sử dụng oscilloscope.

### Thí nghiệm 3 — Khởi động mà không chạy firmware

Nếu board đã có một chương trình hoạt động từ trước, chẳng hạn nhấp nháy LED điều khiển được hoặc phát dữ liệu serial, chúng ta có thể dùng chương trình đó để quan sát sự khác biệt giữa hai chế độ boot.

Thực hiện trình tự giữ BOOT, nhấn rồi thả RESET, sau đó thả BOOT.

Chương trình ứng dụng thông thường sẽ không được thực thi khi chip đang ở Download Mode.

Tiếp theo, nhấn RESET mà không giữ BOOT.

Nếu bộ nhớ Flash có firmware hợp lệ và hệ thống không gặp lỗi khác, chương trình sẽ hoạt động trở lại.

![experiment boot](images/01-u13-experiment-boot.svg)

Điều quan trọng ở thí nghiệm này là cả hai quá trình đều sử dụng cùng một bộ nhớ Flash.

Chúng ta không thay đổi bất kỳ dòng code nào.

Chúng ta chỉ thay đổi con đường mà hệ thống lựa chọn khi khởi động.

---

## 01.12. Chuyện thật — Một tụ điện làm ESP32 vào nhầm chế độ khởi động

Các lỗi liên quan đến strapping pin không chỉ xuất hiện trên những mạch thử nghiệm được nối bằng dây Dupont.

Chính các development board được thiết kế chuyên nghiệp cũng có thể gặp chúng.

Trong tài liệu hướng dẫn ESP32-DevKitC V4, Espressif có một mục riêng dành cho linh kiện mang ký hiệu **C15**.

![Vị trí C15 trên PCB ESP32-DevKitC V4](images/01-24-c15-location.png)

*Hình 01.24 — Vị trí C15 được tô vàng trên bản vẽ PCB của ESP32-DevKitC V4. Hình của [Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).* [9]

Trên một số phiên bản board trước đây, linh kiện này có thể khiến ESP32 khởi động vào Download Mode ngoài ý muốn hoặc ảnh hưởng đến tín hiệu clock khi GPIO0 được sử dụng làm đầu ra clock.

Trong schematic ngày 25 tháng 2 năm 2020, C15 có giá trị thiết kế 0,1 µF, nối giữa GPIO0 và GND, nhưng được đánh dấu **NC — Not Connected**, tức không lắp linh kiện tại vị trí đó. [9]

![c15 circuit](images/01-25-c15-circuit.svg)

*Hình 01.25 — Cấu trúc vị trí C15 trên đường GPIO0.*

Đến đây, chúng ta có thể hiểu được vấn đề về mặt cơ chế.

Nếu tụ điện chưa được nạp, nó có thể làm chậm quá trình GPIO0 chuyển lên HIGH. Trong một số điều kiện timing, GPIO0 vẫn chưa đạt mức logic cần thiết vào lúc ESP32 đọc cấu hình khởi động.

ROM bootloader nhận được một lựa chọn khác với dự định của người thiết kế.

Tụ điện vốn được sử dụng rất hiệu quả trên đường EN để tạo độ trễ. Nhưng khi xuất hiện trên một đường strapping, chính đặc tính tạo độ trễ ấy lại có thể gây lỗi.

Một linh kiện không tốt hay xấu một cách tuyệt đối. Điều quan trọng là nó được đặt ở đâu và hệ thống đang kỳ vọng điều gì từ nó.

---

## 01.13. Khi ESP32 không chịu khởi động

Sau những gì đã tìm hiểu, chúng ta có thể xây dựng một quy trình chẩn đoán board ESP32 từ phần cứng đến phần mềm.

Thay vì bắt đầu bằng việc nạp lại firmware, hãy xác định ESP32 đang gặp vấn đề ở giai đoạn nào của chuỗi khởi động.

![troubleshoot](images/01-26-troubleshoot.svg)

*Hình 01.26 — Quy trình chẩn đoán theo thứ tự khởi động của hệ thống.*

### Board không có dấu hiệu hoạt động

Hãy kiểm tra nguồn trước tiên.

Đo điện áp đường 3V3. Xác định chân EN có bị giữ ở LOW hay không.

Đèn báo nguồn, nếu có, chỉ cho chúng ta biết một phần của trạng thái hệ thống. Trên một số board, LED báo nguồn kết nối với đường 5 V chứ không phải đường 3,3 V.

Vì vậy, LED sáng không nhất thiết chứng minh ESP32 đang nhận nguồn phù hợp hoặc CPU đang thực thi chương trình.

### Máy tính không phát hiện cổng serial

Một cáp USB có thể cấp nguồn cho ESP32 nhưng không có dây truyền dữ liệu.

Hãy thử một cáp đã biết chắc có khả năng truyền dữ liệu.

Nếu board sử dụng USB-to-UART bridge, cần kiểm tra bridge, driver và cổng USB. Việc máy tính phát hiện bridge cũng không nhất thiết chứng minh ESP32 chính đang hoạt động.

Nếu board sử dụng USB Serial/JTAG tích hợp, chương trình chạy trên SoC hoặc cấu hình USB cũng có thể ảnh hưởng đến khả năng nhận diện thiết bị.

### Board chỉ lỗi khi kết nối Wi-Fi

Nguồn điện là một trong những thành phần đầu tiên cần kiểm tra.

Hãy thử một cáp USB khác, nguồn có khả năng cung cấp dòng điện tốt hơn và ngắt các tải ngoài không cần thiết.

Nếu hiện tượng biến mất, chúng ta đã thu hẹp được phạm vi tìm kiếm nguyên nhân. Điều đó vẫn chưa chứng minh tuyệt đối nguyên nhân là brownout; thông báo reset hoặc phép đo điện áp sẽ cung cấp thêm bằng chứng.

### Board chạy bình thường khi tháo linh kiện ngoài

Kiểm tra xem linh kiện ngoài có tác động vào strapping pin, EN, đường nguồn hoặc chân dành cho bộ nhớ hay USB hay không.

Cũng cần kiểm tra tải tiêu thụ dòng điện từ board.

Một chương trình từng hoạt động tốt có thể ngừng khởi động chỉ vì phần cứng kết nối với ESP32 đã thay đổi.

### Board có thể vào Download Mode nhưng không chạy chương trình

Đây là một dấu hiệu chẩn đoán hữu ích.

Nếu ROM bootloader vẫn giao tiếp được với máy tính, ít nhất một phần quan trọng của hệ thống CPU, nguồn, reset và giao tiếp nạp firmware vẫn đang hoạt động.

Khi đó, những nguyên nhân cần xem xét bao gồm nội dung Flash, loại firmware, địa chỉ nạp, cấu hình bộ nhớ, chế độ boot và khả năng chương trình bị lỗi sau khi bắt đầu thực thi.

### Bảng tra cứu nhanh

| Triệu chứng | Thành phần nên kiểm tra trước |
|---|---|
| Không có nguồn 3,3 V | Nguồn USB, regulator, ngắn mạch |
| Có nguồn nhưng chip không hoạt động | EN, reset, boot mode |
| Reset khi bật Wi-Fi | Nguồn, cáp USB, brownout |
| Không xuất hiện cổng USB | Cáp dữ liệu, bridge, driver hoặc native USB |
| Không thể tự động upload | Auto-reset, DTR/RTS, tụ EN |
| Phải giữ BOOT mới upload được | Mạch chọn boot mode tự động |
| Nối module ngoài thì không boot | Strapping pin, nguồn, chân dành riêng |
| Vào Download Mode ngoài ý muốn | GPIO0/GPIO9, nút BOOT, timing |
| Download Mode hoạt động nhưng ứng dụng không chạy | Flash, firmware, cấu hình boot |

Không phải mọi lần reset đều do nguồn điện. ESP32 còn có thể reset do watchdog, lỗi chương trình hoặc yêu cầu chủ động từ phần mềm.

Các cơ chế này sẽ được nghiên cứu trong những chương tiếp theo, đặc biệt là Chương 37 về debugging.

---

## 01.14. Tổng kết

Từ lúc cấp điện cho đến khi chương trình của người dùng được thực thi, ESP32 trải qua một chuỗi hoạt động có sự phối hợp giữa mạch điện bên ngoài, phần cứng bên trong SoC và các chương trình khởi động.

![summary flow](images/01-27-summary-flow.svg)

*Hình 01.27 — Bản đồ tổng hợp quá trình khởi động ESP32.*

| Keyword | Ý nghĩa |
|---|---|
| Voltage regulator | Duy trì điện áp đầu ra phù hợp |
| LDO | Bộ ổn áp tuyến tính có dropout thấp |
| Common ground | Điểm tham chiếu điện áp chung |
| Logic level | Mức điện áp biểu diễn thông tin số |
| Level shifting | Chuyển đổi mức logic giữa các hệ thống |
| Decoupling | Hỗ trợ ổn định đường nguồn tại tải |
| Brownout | Hiện tượng nguồn giảm xuống dưới mức yêu cầu |
| EN | Tín hiệu enable và reset chip |
| Strapping pin | Chân được lấy mẫu để xác định cấu hình khởi động |
| Setup/Hold time | Yêu cầu thời gian ổn định của tín hiệu quanh thời điểm lấy mẫu |
| ROM bootloader | Chương trình khởi động tích hợp sẵn trong chip |
| Second-stage bootloader | Chương trình khởi động tiếp theo, thường nằm trong Flash |
| Download Mode | Chế độ hỗ trợ nạp firmware |
| Auto-reset | Cơ chế tự động điều khiển quá trình reset và lựa chọn boot mode |

Ba nguyên tắc đặc biệt quan trọng cần ghi nhớ:

**Nguồn 5 V của development board không đồng nghĩa với GPIO chịu được 5 V.**

**Một GPIO có thể mang ý nghĩa hoàn toàn khác trước và sau khi chip khởi động.**

**Chương trình của chúng ta không phải chương trình đầu tiên được CPU thực thi.**

Trong hai chương đầu tiên, chúng ta đã nhìn ESP32 từ góc độ của một hệ thống điện tử hoàn chỉnh. Chúng ta biết những thành phần bên trong chip, cách development board hỗ trợ chúng và điều gì xảy ra trước khi chương trình ứng dụng bắt đầu.

Bây giờ là lúc tìm hiểu những development board mà chúng ta sẽ thực sự sử dụng trong suốt cuốn sách.

**Chương 02 — Board Atlas: Pinout và cấu hình bốn board.**

---

## Đọc thêm — Bên trong mạch auto-reset của ESP32 Classic

Phần này phân tích mạch auto-reset trên ESP32-DevKitC V4 sử dụng ESP32 Classic và USB-to-UART bridge. Các board S3/C3 có USB-to-UART bridge cũng có thể dùng mạch tương tự; đây không phải mạch cần thiết cho đường USB Serial/JTAG tích hợp. [4–7]

### Tại sao không nối trực tiếp?

Có thể nghĩ đến một thiết kế đơn giản hơn:

![autoreset direct](images/01-u14-autoreset-direct.svg)

Về nguyên tắc, cách này có thể cho phép máy tính điều khiển hai đường tín hiệu.

Tuy nhiên, DTR và RTS không được tạo ra chỉ để nạp firmware cho ESP32. Một số chương trình hoặc driver giao tiếp nối tiếp có thể tự động kích hoạt cả hai khi mở cổng serial.

Hai tín hiệu này thường là active LOW. Nếu RTS nối trực tiếp với EN và bị giữ LOW, ESP32 sẽ bị giữ trong trạng thái reset.

Chúng ta cần một mạch có hành vi thông minh hơn.

### Hai transistor và một bảng chân trị

Hãy quan sát schematic của ESP32-DevKitC V4 do Espressif công bố năm 2020.

Trong phần *Micro USB 5V & USB-UART*, hai transistor NPN SS8050-G cùng hai điện trở 10 kΩ được sử dụng để tạo mạch auto-program. [4]

![autoreset schematic](images/01-28-autoreset-schematic.svg)

*Hình 01.28 — Ví dụ về cấu trúc auto-reset sử dụng hai transistor NPN điều khiển tín hiệu reset và GPIO0 trên một thiết kế ESP32.*

Thay vì nối emitter của cả hai transistor xuống GND, mạch sử dụng chính DTR và RTS làm các mức điện áp tại emitter.

Cấu trúc tương đương của hai nhánh có thể được mô tả như sau:

![autoreset branches](images/01-29-autoreset-branches.svg)

*Hình 01.29 — Hai nhánh transistor của mạch auto-reset. Các điện trở pull-up trên EN và GPIO0 không được vẽ trong hình để tập trung vào cơ chế điều khiển transistor.*

Xét Q1.

Nếu DTR ở HIGH và RTS ở LOW, base của Q1 có thể nhận dòng điện qua điện trở, trong khi emitter ở mức thấp.

Q1 dẫn điện và kéo EN xuống gần mức LOW của RTS.

Ngược lại, nếu DTR và RTS cùng ở LOW, base và emitter không có chênh lệch điện áp đủ để mở Q1.

Q1 ngắt.

Q2 hoạt động theo nguyên tắc tương tự nhưng hai tín hiệu điều khiển được hoán đổi vị trí.

Kết quả là mạch có bảng chân trị ở trạng thái ổn định như sau.

| DTR | RTS | EN | GPIO0 |
|:---:|:---:|:---:|:---:|
| HIGH | HIGH | HIGH | HIGH |
| LOW | LOW | HIGH | HIGH |
| HIGH | LOW | LOW | HIGH |
| LOW | HIGH | HIGH | LOW |

*Bảng 01.2 — Bảng chân trị của mạch auto-reset tham chiếu, với mức điện áp vật lý HIGH/LOW và giả định các đường đầu ra có pull-up thích hợp. Các trạng thái quá độ còn phụ thuộc vào tụ điện và timing.*

Điểm đáng chú ý nhất nằm ở hàng thứ hai.

Khi DTR và RTS cùng ở LOW, cả EN lẫn GPIO0 đều được nhả ra và trở về HIGH.

Mạch không vô tình giữ ESP32 trong trạng thái reset chỉ vì phần mềm giao tiếp nối tiếp kích hoạt đồng thời hai đường điều khiển.

### Tụ điện trên EN có thêm một công việc

Hãy xem hai trạng thái mà mạch auto-reset có thể tạo ra.

![autoreset states](images/01-u15-autoreset-states.svg)

Khi chuyển từ trạng thái A sang trạng thái B, chúng ta muốn GPIO0 đã đạt LOW trước khi EN thực sự giải phóng reset.

Nhưng thời điểm thay đổi của hai tín hiệu không nhất thiết hoàn toàn đồng thời. Transistor, chip USB-to-UART và phần mềm điều khiển đều có đặc tính thời gian riêng.

Tụ điện trên EN giúp kéo dài quá trình chuyển từ LOW lên HIGH.

![autoreset timing](images/01-30-autoreset-timing.svg)

*Hình 01.30 — Tụ điện trên EN có thể hỗ trợ việc thiết lập GPIO0 trước khi chip được giải phóng khỏi reset. Waveform minh họa một trình tự chuyển trạng thái thích hợp, không phải dạng sóng đo thực tế.*

Đây là một ứng dụng rất thú vị của mạch RC: hỗ trợ bảo đảm thứ tự xuất hiện của các sự kiện trong hệ thống digital.

Espressif cũng lưu ý rằng một số development board của nhà sản xuất khác có mạch auto-reset nhưng thiếu tụ điện thích hợp trên EN, khiến quá trình tự động vào Download Mode kém tin cậy. [5]

---

*Tài liệu tham khảo: các nguồn [1]–[12] được liệt kê trong [Nguồn chương 01](sources.md), để tập hợp vào Phụ lục E khi dàn trang toàn sách.*
