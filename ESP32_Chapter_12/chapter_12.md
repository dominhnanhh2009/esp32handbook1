# CHƯƠNG 12
# Touch — Cảm nhận điện dung bằng ESP32

---

## 12.1. Chạm mà không cần công tắc: ngón tay làm đổi điện dung ra sao?

![Ba thế hệ máy nghe nhạc iPod sử dụng vòng cảm ứng điện dung Click Wheel](images/12-01-ipod-clickwheels.jpg)

*Hình 12.1 — Ba mẫu Apple iPod (5G, nano 2G và mini 2G) với vòng điều khiển Click Wheel phẳng liền khối: người dùng chỉ cần trượt ngón tay trên bề mặt nhựa mịn mà không cần bánh xe xoay cơ học dễ mòn. Ảnh: Victor Sween, CC BY 2.0.*

Ở Chương 06, muốn ESP32 biết có người bấm nút, ta nối một công tắc cơ học vào chân GPIO: hai lá kim loại ép vào nhau, mạch đóng kín, mức điện áp tụt từ `3,3 V` xuống `0 V`. Cách đó đơn giản và đáng tin, nhưng mọi công tắc cơ đều có nhược điểm vật lý: lá đồng lâu ngày oxy hóa, tiếp điểm bị dội (như ta vừa xử lý ở Chương 11), bụi và hơi ẩm lọt qua khe hở, còn vỏ thiết bị buộc phải khoét lỗ cho từng phím bấm.

Nếu bảng điều khiển của một chiếc bếp từ, màn hình máy giặt hay vòng cuộn của một chiếc máy nghe nhạc cần bề mặt phẳng kín hoàn toàn thì sao? Bạn không cần công tắc cơ học nữa — chính một miếng đồng mỏng đặt ngay sau lớp nhựa hoặc kính đã có thể trở thành nút nhấn. Cơ chế đứng sau nó là **cảm biến chạm điện dung** (*capacitive touch sensing*), và trên nhiều dòng ESP32, toàn bộ mạch đo đã nằm sẵn bên trong SoC.

### Ngón tay là một tụ điện mắc song song

Hãy nối một sợi dây đồng ngắn hoặc một miếng lá đồng nhỏ vào một chân hỗ trợ Touch của ESP32. Dù đầu kia của miếng đồng chẳng nối với linh kiện nào khác, giữa nó với mặt đất (`GND`) của bo mạch và môi trường xung quanh vẫn tự nhiên tồn tại một điện dung nhỏ, gọi là **điện dung ký sinh** ($C_p$, *parasitic capacitance*), thường vào cỡ vài picofarad đến vài chục picofarad ($1\text{ pF} = 10^{-12}\text{ F}$).

Cơ thể người chứa phần lớn là nước và chất điện giải nên dẫn điện yếu, đồng thời ghép điện dung về môi trường xung quanh và cực đất chung của bộ nguồn. Khi bạn đưa ngón tay lại gần hoặc đặt lên miếng đồng (kể cả qua một lớp băng keo, nhựa hay kính mỏng đóng vai trò lớp điện môi), một tụ điện thứ hai là điện dung cơ thể ($C_{\text{tay}}$) xuất hiện **mắc song song** với $C_p$.

![Mô hình điện dung ký sinh và tác động của ngón tay mắc song song](images/12-02-capacitive-finger-model.svg)

*Hình 12.2 — Khi chưa chạm, chân Touch chỉ gánh điện dung ký sinh $C_p$. Khi ngón tay áp vào qua lớp cách điện mỏng, $C_{\text{tay}}$ mắc song song làm tổng điện dung tăng lên thành $C_{\text{tổng}} = C_p + C_{\text{tay}}$, khiến mạch nạp và xả điện chậm hơn.*

Theo công thức ghép tụ song song cơ bản:

$$C_{\text{tổng}} = C_p + C_{\text{tay}}$$

Một miếng đồng không hề "biết" ngón tay bạn ấn mạnh hay nhẹ như nút cơ; điều duy nhất thay đổi ở chân ESP32 là **tổng điện dung tại chân đó tăng lên**. Mà tụ điện càng lớn thì với cùng một dòng nạp/xả bên trong chip, thời gian để điện áp trên tụ leo từ mức thấp lên mức cao (rồi xả ngược lại) sẽ **dài hơn**. Khối ngoại vi Touch bên trong ESP32 chỉ làm đúng một việc: nạp–xả lặp đi lặp lại điện cực này trong vùng điện áp an toàn bên trong chip và **đo tốc độ nạp–xả đó** để đổi thành một con số nguyên.

> **Chi tiết đáng nhớ:** Cảm biến điện dung **không đòi hỏi da tay phải chạm trực tiếp vào kim loại trần**. Phủ một lớp băng keo trong, miếng mica hay vỏ nhựa dày `0,1–2 mm` lên trên miếng đồng vẫn đo được sự thay đổi điện dung bình thường — thậm chí còn giúp nút bền và an toàn tĩnh điện hơn. Lớp phủ càng dày thì $C_{\text{tay}}$ càng nhỏ và độ nhạy càng giảm.

### Tại sao cùng một cú chạm mà ESP32 Classic cho số giảm còn ESP32-S3 cho số tăng?

Nếu từng xem ví dụ Touch trên mạng rồi chạy thử trên hai board khác nhau, bạn rất dễ bối rối: trên **ESP32 Classic**, đặt tay vào thì con số **tụt xuống**; sang **ESP32-S3**, đặt tay vào thì con số lại **vọt lên**. Hai chip không hề bị lỗi — chúng chỉ đổi đại lượng đem ra đếm:

- **ESP32 Classic (Touch phần cứng thế hệ 1 — `SOC_TOUCH_SENSOR_VERSION == 1`):** Giữ **cửa sổ thời gian đo cố định** (mặc định `5 ms` trong `arduino-esp32 3.3.12`) rồi đếm xem mạch nạp–xả kịp quay bao nhiêu chu kỳ trong cửa sổ đó. Khi chạm tay, điện dung tăng, mỗi chu kỳ dài ra → đếm được **ít chu kỳ hơn** → **số đọc giảm**.
- **ESP32-S3 (Touch phần cứng thế hệ 2 — `SOC_TOUCH_SENSOR_VERSION == 2`):** Giữ **số lần nạp–xả cố định** (mặc định `500` lần) rồi dùng bộ đếm xung clock đo xem mất bao lâu để hoàn tất từng ấy lần. Khi chạm tay, điện dung tăng, quá trình nạp–xả kéo dài hơn → đếm được **nhiều nhịp clock hơn** → **số đọc tăng**.

![So sánh nguyên lý đếm và chiều thay đổi số đo trên ESP32 Classic và ESP32-S3](images/12-03-v1-vs-v2-direction.svg)

*Hình 12.3 — Đổi góc nhìn giữa "đếm số vòng trong thời gian cố định" (Classic) và "đếm thời gian cho số vòng cố định" (S3) giải thích hoàn toàn việc hai dòng chip thay đổi ngược chiều khi chạm.*

Hiểu đúng quy luật này ngay từ đầu giúp ta né được sai lầm phổ biến nhất khi mang code từ ESP32 Classic sang ESP32-S3: viết cứng phép so sánh `val < 40` rồi ngạc nhiên vì trên S3 nút chạm chẳng bao giờ hoạt động (hoặc luôn dính chặt ở trạng thái đang chạm).

---

## 12.2. Bản đồ phần cứng 4 board và mối liên hệ với GPIO thông thường

Cũng giống như DAC ở Chương 09, **không phải SoC ESP32 nào cũng có khối cảm biến chạm điện dung tích hợp**. Trước khi cắm dây hay viết dòng code đầu tiên, hãy đối chiếu cả bốn board mục tiêu của cuốn sách (chi tiết pinout vật lý và `platformio.ini` tra tại Chương 02).

![Bản đồ chân Touch trên bốn board mục tiêu](images/12-04-boards-touch-map.svg)

*Hình 12.4 — Ba board dùng ESP32 Classic và ESP32-S3 hỗ trợ Touch với hai thế hệ phần cứng khác nhau; riêng ESP32-C3 SuperMini không có ngoại vi Touch tích hợp.*

| Board mục tiêu | Hỗ trợ Touch | Phiên bản phần cứng | Chân Touch khả dụng trên board | Hằng số Arduino | Chân mặc định của chương |
|---|---|---|---|---|---|
| **ESP32 Classic (D0WD-V3 · 30P)** | Có | v1 (chạm → **giảm**) | 9 chân trên header: `2, 4, 12, 13, 14, 15, 27, 32, 33` (`GPIO0/T1` nối nút BOOT) | `T0, T2–T9` (không trùng số GPIO!) | **`GPIO32`** (`T9`) |
| **ESP32-S3 DevKit N16R8** | Có | v2 (chạm → **tăng**) | 14 chân trên header: `GPIO1–GPIO14` | `T1–T14` (trùng số GPIO) | **`GPIO6`** (`T6`) |
| **ESP32-S3 SuperMini N4R2** | Có | v2 (chạm → **tăng**) | Header mặt trước: `GPIO1–GPIO13` (`GPIO14` ở solder pad mặt sau) | `T1–T14` (trùng số GPIO) | **`GPIO6`** (`T6`) |
| **ESP32-C3 SuperMini** | **Không** | — | Không có chân Touch | Không định nghĩa | Dùng nút GPIO (Ch. 06) hoặc IC chạm rời |

Hai chi tiết nhỏ nhưng rất hay gây nhầm lẫn khi chọn chân:

1. **Đừng đánh đồng tên `T*` với số GPIO trên ESP32 Classic:** Trên ESP32-S3, `T6` đúng bằng `6` (`GPIO6`), nhưng trên ESP32 Classic thì `T0` là `GPIO4`, `T7` là `GPIO27`, `T8` là `GPIO33`, còn `T9` là `GPIO32` (trong `variants/esp32/pins_arduino.h`). Để đọc code đỡ phải nhẩm bảng chuyển đổi, các ví dụ trong chương ghi thẳng **số GPIO** (`32` trên Classic, `6` trên hai board S3) và ghi chú tên `T*` kèm theo.
2. **Né các strapping pin khi còn nhiều chân rảnh:** Trên Classic, `GPIO2`, `GPIO12` và `GPIO15` là strapping pin (xem Chương 01 và Chương 02); gắn một miếng đồng lớn hoặc chạm tay vào `GPIO12` lúc khởi động có thể làm board boot lỗi. Trên S3, `GPIO3` là strapping pin, còn `GPIO8–13` trùng I²C/SPI mặc định. Chọn **`GPIO32` (`T9`)** trên Classic và **`GPIO6` (`T6`)** trên cả hai board S3 vừa tránh strapping pin, vừa không đụng cặp đèn LED mặc định của sách (`GPIO23` trên Classic, `GPIO4` trên hai board S3 từ Chương 06 và Chương 11).

**Với ESP32-C3 SuperMini:** Vì SoC không có phần cứng Touch, các hàm `touchRead()` hay `touchAttachInterruptArg()` **không tồn tại khi biên dịch** cho mục tiêu C3. Trong mọi chương trình dùng chung nhiều board, luôn bọc phần Touch trong `#if SOC_TOUCH_SENSOR_SUPPORTED ... #endif`. Khi làm sản phẩm thật trên C3 mà vẫn muốn nút cảm ứng không tiếp điểm, giải pháp thực dụng nhất là gắn một module IC chạm điện dung rời (như họ **TTP223**) cho ra mức logic `HIGH`/`LOW` sạch rồi đọc bằng `digitalRead()` (Chương 06) hoặc ngắt GPIO (Chương 11).

### Liên hệ với GPIO thông thường: một chân, hai chế độ, không dùng chung một lúc

Mọi chân Touch của ESP32 đều **nằm chung trên các chân vật lý có chức năng GPIO số** (và cụm RTC/ADC). Không giống nút cơ ở Chương 06 cần gọi `pinMode(pin, INPUT_PULLUP)`, **với Touch bạn KHÔNG gọi `pinMode()` trước khi đọc**.

Trong `arduino-esp32 3.3.12`, lớp quản lý ngoại vi **Peripheral Manager (`periman`)** — cùng cơ chế ta đã thấy ở DAC (Chương 09) — nắm quyền điều phối chủ sở hữu của từng chân:

- Ngay lần đầu bạn gọi `touchRead(pin)` hoặc `touchAttachInterruptArg(pin, ...)`, `periman` tự động giải phóng chức năng cũ của chân đó (`perimanClearPinBus`) và gán chân sang chế độ `ESP32_BUS_TYPE_TOUCH`.
- Ngược lại, nếu sau đó bạn vô tình gọi `pinMode(pin, INPUT)` hay `digitalWrite(pin, LOW)` trên đúng chân ấy, `periman` sẽ gọi hàm dọn dẹp `touchDetachBus()` để **tự động gỡ kênh Touch khỏi chân đó** (và tắt luôn bộ điều khiển Touch nếu không còn chân nào dùng).

Vì thế, hãy giữ một nguyên tắc gọn gàng: **một chân đã chọn làm điện cực Touch thì dành riêng cho Touch**, đừng xen kẽ `pinMode()` trên cùng chân trừ khi bạn chủ ý đổi hẳn vai trò của nó.

![Cấu tạo điện cực thử an toàn và cơ chế chuyển quyền chân periman giữa GPIO và Touch](images/12-05-electrode-and-periman.svg)

*Hình 12.5 — (A) Cấu tạo một điện cực thử gọn trên bàn học có lớp băng keo cách điện mỏng. (B) Quyền sở hữu chân vật lý chuyển đổi qua lại giữa GPIO và Touch thông qua `periman` trong `arduino-esp32 3.3.12`.*

> **Cảnh báo an toàn phần cứng — Tĩnh điện (ESD) và cách ly nguồn trước khi dựng điện cực thử**
>
> Chân Touch nối trực tiếp vào mạch analog nhạy bên trong SoC (`3,3 V` tối đa, không chịu được xung áp cao).
> - **Không chạm tay trực tiếp vào đầu đồng trần** nếu bạn đang ở môi trường khô dễ tích tĩnh điện (mùa lạnh, ngồi ghế nhựa/thảm): một tia phóng tĩnh điện (ESD) nhẹ vài kilovolt đủ làm hỏng tầng vào của GPIO. Hãy **dán ít nhất một lớp băng keo trong hoặc đặt miếng đồng dưới một tờ bìa/nhựa mỏng** để tay chỉ chạm qua lớp cách điện.
> - **Tuyệt đối không** dùng nguồn cách ly kém, không nối điện cực gần đường `5 V` hay nguồn lưới AC. Cấp nguồn board từ cổng USB máy tính hoặc pin `5 V` ổn định; ngắt nguồn trước khi cắm/rút dây nối vào chân GPIO.
> - **Giữ dây nối từ chân header ra miếng đồng thật ngắn** (lý tưởng `< 10 cm`). Một sợi dây Dupont dài `20–30 cm` đặt vắt ngang bàn hoạt động như một ăng-ten thu nhiễu điện trường 50/60 Hz và có điện dung ký sinh rất lớn, làm tỉ lệ thay đổi khi chạm yếu đi rõ rệt.

---

## 12.3. Baseline, nhiễu, độ trôi và bài toán chọn ngưỡng (Threshold)

Sai lầm kinh điển nhất khi mới lập trình cảm biến chạm là thấy Serial in ra `950` lúc thả tay, `500` lúc chạm tay, rồi viết cứng `if (val < 700)` và nghĩ là xong. Hai tiếng sau, độ ẩm phòng thay đổi, hoặc bạn rút cáp USB cắm sang sạc dự phòng, hoặc chuyển bo mạch từ bàn gỗ sang mặt bàn gần khung kim loại — tự dưng mức thả tay tụt xuống `680` và nút chạm của bạn "tự bấm" liên tục dù chẳng ai đụng vào.

Để thiết kế một nút chạm dùng được ngoài đời thực, cần phân biệt đúng bốn đại lượng sau:

1. **Mức nền (`baseline`):** Giá trị đo được khi **không có ai chạm vào điện cực**. Mức nền phụ thuộc vào diện tích miếng đồng, độ dài dây, độ dày lớp cách điện, bề mặt đặt bo mạch và cả cách cấp nguồn (cắm USB máy tính có nối đất khác hẳn chạy bằng pin cầm tay). Vì vậy **không bao giờ hardcode một con số mức nền dùng chung cho mọi mạch**; hãy đo mức nền ngay lúc thiết bị khởi động.
2. **Nhiễu nền (`noise`):** Dao động ngẫu nhiên nhỏ xung quanh mức nền ngay cả khi điện cực nằm yên (do nguồn nuôi, hoạt động Wi-Fi/CPU bên trong chip và nhiễu điện trường 50/60 Hz quanh bàn học). Ta đánh giá nhanh biên độ nhiễu nền bằng hiệu `max − min` trong một nhóm mẫu lúc không chạm.
3. **Độ trôi môi trường (`drift`):** Hiện tượng mức nền **dịch chuyển rất chậm theo thời gian** (tính bằng phút hoặc giờ) do thay đổi nhiệt độ, độ ẩm không khí hoặc vị trí vật thể xung quanh. Đây chính là khái niệm *drift* ta từng gặp ở cần joystick trong mục `07.7` (Hình 07.45).
4. **Độ lệch chạm (`delta`):** Phần thay đổi đột ngột và đủ lớn khi ngón tay đặt lên điện cực so với mức nền hiện tại.

### Chuẩn hóa chiều đọc thành một độ lệch dương duy nhất

Vì ESP32 Classic **giảm** khi chạm còn ESP32-S3 **tăng** khi chạm, nếu viết thẳng các thuật toán lọc và ngưỡng trên giá trị thô thì chỗ nào cũng phải chia hai nhánh `if/else` dễ nhầm dấu. Cách gọn nhất là quy đổi ngay ở đầu vào sang một giá trị **độ lệch dương `delta`** (càng chạm rõ, `delta` càng dương lớn; khi chưa chạm, `delta` quanh `0`):

```cpp
// Reusable snippet — chuẩn hóa chiều đọc của Classic (v1) và S3 (v2) thành delta dương
// Đặt sau #include <Arduino.h>; gọi khi SOC_TOUCH_SENSOR_SUPPORTED được bật.
int32_t touchDelta(uint32_t raw, uint32_t baseline) {
#if SOC_TOUCH_SENSOR_VERSION == 1  // ESP32 Classic: chạm -> giá trị GIẢM
  return static_cast<int32_t>(baseline) - static_cast<int32_t>(raw);
#else                              // ESP32-S3 (v2): chạm -> giá trị TĂNG
  return static_cast<int32_t>(raw) - static_cast<int32_t>(baseline);
#endif
}
```

Khi mọi phép tính phía sau đều làm việc với `delta`, toàn bộ logic xử lý ngưỡng, hysteresis và trạng thái nút chạm sẽ **giống hệt nhau trên cả ESP32 Classic lẫn ESP32-S3**.

### Tái sử dụng công cụ xử lý số liệu từ Chương 07 (`07.8`) — cái nào dùng lại, cái nào cần thêm?

Ta đã xây một bộ công cụ làm sạch số đo rất gọn ở mục `07.8` của Chương 07. Mang bộ công cụ đó sang Chương 12, mọi thứ khớp đến bất ngờ — chỉ cần biết rõ giới hạn của từng món:

- **Đo nhóm `min / max / avg` (tư duy `GroupMv` & `readGroup()` ở `07.8 · Ví dụ 4`):** Cực kỳ hữu ích cho bước **khảo sát điện cực và đo `baseline` ban đầu trong `setup()`**. Thay `analogReadMilliVolts()` bằng `touchRead()` là bạn thấy ngay `baseline` lẫn độ rộng nhiễu nền (`spread = high - low`). Chỉ lưu ý hai điểm: (1) chỉ dùng bản có `delay()` này trong `setup()`, không chặn `loop()` (theo Chương 10); (2) tăng nhịp nghỉ giữa các mẫu lên khoảng `15–20 ms` (thay vì `5 ms`) vì bộ lọc `SMOOTH` mặc định của ESP32 Classic cập nhật mỗi `10 ms` — đọc nhanh hơn `10 ms` có thể nhận lại đúng mẫu cũ.
- **Hai ngưỡng chống nhấp nháy `pastMark()` (*hysteresis* ở `07.8`):** Đây là **vũ khí quan trọng nhất** cho nút chạm. Thay vì một ngưỡng đơn, ta đặt ngưỡng vào **`touchOn = mark + band`** cao hơn và ngưỡng ra **`touchOff = mark - band`** thấp hơn. Khi tay hơi nhấc nhẹ hoặc rung ở mép ngưỡng, trạng thái đầu ra vẫn giữ nguyên sạch sẽ.
- **Trung bình trượt `Mean4` (`07.8`):** Kiểu đầu vào `uint32_t` của `Mean4` khớp nguyên xi với `touch_value_t` của `3.3.12`. **Tuy nhiên, mặc định bạn KHÔNG cần chồng thêm `Mean4` ngay từ đầu**, vì `touchRead()` trong `3.3.12` đã tự đọc dữ liệu qua bộ lọc mượt nội bộ (`SMOOTH`). Chồng thêm trung bình trượt chỉ nên dành cho trường hợp dây quá dài hoặc môi trường nhiễu nặng, khi bạn chấp nhận đổi thêm vài chục mili-giây độ trễ để lấy số đọc êm hơn.
- **Loại mẫu ngoài biên cứng `readRoomMv()` (`07.8`):** **Không phù hợp cho Touch**, vì điện cực chạm không có một khoảng số tuyệt đối cố định như nhiệt kế NTC `10–40 °C`.

Và để nút chạm chạy bền qua nhiều giờ mà không tự lệch ngưỡng, ta bổ sung thêm đúng **một mảnh ghép mới đặc thù của Touch**: **bám trôi nền chậm (*slow baseline tracking*)**.

![Baseline trôi chậm, nhiễu nền và vai trò của hai ngưỡng Hysteresis](images/12-06-baseline-drift-hysteresis.svg)

*Hình 12.6 — Khi quy về độ lệch dương `delta`, vùng đệm hysteresis (dải vàng) chặn hoàn toàn hiện tượng nhấp nháy lúc tay dao động sát ngưỡng. Ở trạng thái `OFF`, `baseline` được cập nhật rất chậm để bám theo độ trôi môi trường; khi đang `ON`, ta đóng băng `baseline` để cú chạm giữ lâu không bị "nuốt" mất.*

Công thức bám trôi nền chậm gọn chỉ một dòng, chỉ chạy khi **chưa chạm (`!touched`)** và `delta` nằm sát vùng nghỉ (chưa có dấu hiệu tay đang đặt vào):

```cpp
// Reusable snippet — bám trôi nền chậm bằng lọc mũ số nguyên (trọng số 1/32 mỗi chu kỳ)
// Chỉ gọi khi trạng thái nút đang OFF và abs(delta) nhỏ hơn ngưỡng vào.
baseline = baseline + (static_cast<int32_t>(raw) - static_cast<int32_t>(baseline)) / 32;
```

Ở nhịp đọc `20 ms` mỗi mẫu, hằng số chia `32` tạo ra hằng số thời gian xấp xỉ $32 \times 20\text{ ms} \approx 0,64\text{ s}$ — đủ chậm để không làm tụt độ nhạy của một cú chạm bình thường, nhưng đủ linh hoạt để theo kịp sự thay đổi chậm của độ ẩm, nhiệt độ hay mặt bàn. *(Lưu ý nhỏ về số nguyên: nếu hiệu `raw - baseline` nhỏ hơn `32` đơn vị — điều dễ xảy ra trên ESP32 Classic khi số đọc cỡ vài trăm đến hơn nghìn — phép chia nguyên `/ 32` sẽ bị làm tròn về `0`. Khi triển khai thực tế ở Ví dụ 1, ta lưu `baseline` bằng `float` để bước dịch nhỏ hơn `1` đơn vị vẫn tích lũy chính xác mà không cần phức tạp hóa công thức.)*

---

## 12.4. Bộ API Touch trong `arduino-esp32 3.3.12`

Trên bộ toolchain đã khóa của cuốn sách (`arduino-esp32 3.3.12`, dựng trên `ESP-IDF 5.5.5`), toàn bộ API cảm biến chạm đều nằm sẵn trong `#include <Arduino.h>` thông qua driver thế hệ mới `esp32-hal-touch-ng.h` (kích hoạt tự động khi `ESP_IDF_VERSION >= 5.5.0`). Bạn không cần cài thư viện ngoài.

> **Lưu ý cho người từng đọc tài liệu Arduino-ESP32 cũ (bản 2.x hoặc 3.0–3.2):** Từ bản `3.3.x` chạy trên ESP-IDF `5.5`, kiểu `touch_value_t` đã thống nhất thành `uint32_t` cho cả Classic lẫn S3; hàm cũ `touchSetCycles()` được thay bằng `touchSetTiming()` và `touchSetConfig()`; hàm `touchInterruptGetLastStatus()` dùng được trên cả hai dòng chip; và framework bổ sung `touchSetDefaultThreshold()` để tự tính ngưỡng theo phần trăm mức nền.

### 1. Đọc giá trị cảm biến: `touchRead(pin)`

```cpp
touch_value_t val = touchRead(pin);  // touch_value_t là uint32_t; trả 0 nếu chân không hỗ trợ Touch
```

Hành vi thực thi của `touchRead()` có sự khác biệt rất quan trọng giữa **lần gọi đầu tiên** và **các lần gọi sau**:

![Vòng đời khởi tạo và đọc dữ liệu của touchRead trên arduino-esp32 3.3.12](images/12-07-touchread-lifecycle-3312.svg)

*Hình 12.7 — Lần gọi `touchRead()` đầu tiên trên một chân sẽ chiếm quyền chân qua `periman`, đo 3 lượt để chốt mức nền (benchmark) rồi khởi động quét liên tục ngầm. Từ lần thứ hai trở đi, hàm đọc ngay kết quả đã lọc mượt (`SMOOTH`) và trả về tức thì.*

Hãy nhìn kỹ bốn hệ quả trực tiếp từ sơ đồ trên (theo câu hỏi *"khi chạy qua dòng lệnh này, việc gì đã xong và việc gì vẫn đang chạy?"*):

1. **Lần gọi đầu tiên là hàm chặn ngắn và tự chốt benchmark:** Bên trong `__touchChannelInit()`, driver tạo kênh, bật bộ lọc mượt mặc định (`TOUCH_SENSOR_DEFAULT_FILTER_CONFIG()`), chạy **3 lượt đo oneshot** để chốt giá trị nền ban đầu (`benchmark`), tự tính ngưỡng kích hoạt mặc định (`1,5%` benchmark) rồi mới bật chế độ quét liên tục ngầm (`touch_sensor_start_continuous_scanning`). **Tuyệt đối không chạm tay vào điện cực lúc board vừa khởi động**, nếu không driver sẽ nhận nhầm trạng thái "đang chạm" làm mức nền!
2. **Các lần gọi sau rất nhanh và đọc dữ liệu đã lọc mượt:** Từ lần thứ hai trở đi, `touchRead(pin)` **không chờ** một chu kỳ nạp–xả mới mà đọc thẳng bộ đệm `TOUCH_CHAN_DATA_TYPE_SMOOTH` được phần cứng/driver cập nhật liên tục ở nền.
   - Trên **ESP32 Classic (v1):** Một bộ lọc phần mềm IIR chạy định kỳ mỗi **`10 ms`** (theo `esp_timer` trong `ESP-IDF 5.5.5`, trộn $1/4$ mẫu mới với $3/4$ giá trị mượt cũ).
   - Trên **ESP32-S3 (v2):** Bộ lọc IIR và cơ chế bám benchmark chạy trực tiếp trong phần cứng Touch v2.
3. **Đừng gọi `touchRead()` sát nhau ở mức micro-giây rồi tưởng là các mẫu độc lập:** Nếu bạn đọc `touchRead()` liên tục 10 lần trong `1 ms`, phần lớn kết quả sẽ lặp lại cùng một giá trị `SMOOTH` trước khi chu kỳ lọc tiếp theo hoàn tất. Nhịp polling hợp lý trong `loop()` là **`15–25 ms`** (vừa kịp cập nhật mẫu mới, vừa mượt cảm giác người dùng).
4. **Chân không hỗ trợ Touch:** `touchRead(pin)` kiểm tra `digitalPinToTouchChannel(pin)`; nếu chân không có Touch, hàm trả về `0` mà không làm treo chương trình.

### 2. Ngưỡng tự động theo phần trăm và Ngắt chạm phần cứng

Cũng như Chương 11 đã chuẩn hóa chiến lược ưu thế (*dominant strategy*) dùng nhóm `*Arg` để truyền trạng thái qua con trỏ mà không cần lạm dụng biến toàn cục, với ngắt Touch ta dùng bộ ba hàm cốt lõi sau:

```cpp
void touchSetDefaultThreshold(float percentage);
void touchAttachInterruptArg(uint8_t pin, void (*userFunc)(void *), void *arg, touch_value_t threshold);
void touchDetachInterrupt(uint8_t pin);
```

*(Hàm `touchAttachInterrupt(pin, userFunc, threshold)` là dạng tiện ích rút gọn khi không cần truyền `arg`. Khác với ngắt GPIO/Timer ở Chương 11 vốn có bẫy kiểm tra `if (isr->arg)`, driver Touch `3.3.12` lưu riêng cờ `callWithArgs`, nhưng truyền `&state` cho `*Arg` vẫn là thói quen C++ sạch nhất.)*

> **Lưu ý vai trò của `touchSetDefaultThreshold()`:** Hàm này **chỉ phục vụ cơ chế ngắt** (cấu hình ngưỡng `abs_active_thresh` trên Classic và `active_thresh` trên S3 khi kênh khởi tạo). Nếu bạn chỉ dùng polling bằng `touchRead()`, driver chỉ trả về dòng giá trị `SMOOTH` liên tục (tương tự đọc ADC ở Chương 07) và hoàn toàn không dùng đến ngưỡng này.

**Cách thức callback được gọi trong `3.3.12`:**

- Driver đăng ký cả hai sự kiện `on_active` (khi bắt đầu chạm) và `on_inactive` (khi nhả tay) vào **cùng một hàm `userFunc`**. Nhờ vậy callback chỉ bắn khi trạng thái đổi (không spam liên tục suốt lúc bạn giữ ngón tay), nhưng cũng đồng nghĩa hàm `userFunc` được gọi ở **cả hai cạnh** (chạm vào lẫn nhả ra).
- **Quy tắc ngữ cảnh ISR (kế thừa Chương 11):** Trên ESP32-S3, callback chạy trực tiếp trong ngữ cảnh ngắt phần cứng (ISR); trên ESP32 Classic, callback do timer lọc phần mềm gọi. Để code chạy an toàn trên **mọi board**, hãy luôn tuân thủ trọn 5 quy tắc ISR ở Chương 11: gắn `IRAM_ATTR` lên callback, dùng `volatile` + `portMUX_TYPE`, giữ callback siêu ngắn (chỉ dựng cờ + tăng biến đếm).
- *(Mở rộng)* Driver `3.3.12` cũng có sẵn hàm `touchInterruptGetLastStatus(pin)` trả về cờ nội bộ `true`/`false` của sự kiện gần nhất (nhưng hàm này không gắn `IRAM_ATTR`). Trong Ví dụ 2 ở mục `12.6`, ta không cần dùng thêm hàm này mà tự theo dõi trạng thái bằng biến kết hợp `touchRead()` ở `loop()` để giữ tập API gọn tối đa.

### Rủi ro drift và nhiễu khi dùng ngắt: khác biệt rõ giữa ESP32 Classic và ESP32-S3

Vì cảm biến điện dung nhạy với độ ẩm, nhiệt độ, mặt bàn và nguồn nuôi, giao hoàn toàn quyết định "có chạm hay không" cho ngắt phần cứng luôn đi kèm **rủi ro drift và nhiễu** — và mức rủi ro giữa hai dòng chip rất khác nhau:

- **Trên ESP32 Classic (Touch v1):** Phần cứng **không có** bộ tự bám trôi mức nền và bộ lọc phần mềm mặc định (`10 ms`) chỉ so sánh với **một ngưỡng tuyệt đối cố định** (`smooth_data < abs_thresh`, không có dải hysteresis). Nếu chạy liên tục nhiều giờ rồi môi trường trôi khiến mức nền tự tụt xuống dưới `abs_thresh`, ngắt dễ **dính kích hoạt giả** (hoặc ngược lại, mức nền trôi lên cao quá làm nút bị "điếc"); khi tay đặt sát mép ngưỡng cũng dễ bắn nhiều cặp sự kiện chạm/nhả liên tiếp.
- **Trên ESP32-S3 (Touch v2):** Phần cứng **tích hợp sẵn** bộ lọc tự bám trôi benchmark (`TOUCH_BM_IIR_FILTER_4`), giảm nhiễu (`denoise_lvl`), `active_hysteresis` và bộ đếm chống dội (`debounce_cnt`). Nhờ ngưỡng là độ tăng tương đối trên benchmark tự cập nhật, ngắt trên S3 chịu drift chậm tốt hơn Classic đáng kể — nhưng vẫn có rủi ro kích giả nếu giữ mặc định `1,5%` quá nhạy hoặc gặp xung nhiễu điện trường đột ngột.

Chính vì vậy, với đa số ứng dụng chạy liên tục (đặc biệt trên **ESP32 Classic**), **polling bằng `touchRead()` kết hợp tự bám trôi nền và hysteresis** (Ví dụ 1) thường ổn định và dễ kiểm soát hơn dùng ngắt.

### Cạm bẫy lớn nhất: tham số `threshold` trên Classic và S3 mang hai ý nghĩa khác nhau!

Đây là chi tiết cực kỳ dễ gây lỗi âm thầm (chương trình biên dịch trơn tru, chạy không báo lỗi, nhưng nút không bao giờ kích hoạt hoặc kích hoạt sai). Hãy nhìn thẳng vào cơ chế bên trong `esp32-hal-touch-ng.c`:

![Khác biệt ngữ nghĩa tham số threshold giữa ESP32 Classic và ESP32-S3](images/12-08-threshold-classic-vs-s3.svg)

*Hình 12.8 — Truyền `threshold = 0` kích hoạt ngưỡng phần trăm tự động từ `touchSetDefaultThreshold()` (đồng nhất cả Classic và S3). Truyền `threshold > 0` sẽ được hiểu là ngưỡng tuyệt đối trên Classic, nhưng lại là độ tăng tương đối trên S3.*

| Giá trị truyền vào `threshold` | Hành vi trên ESP32 Classic (v1) | Hành vi trên ESP32-S3 (v2) |
|---|---|---|
| **`threshold = 0`** *(Khuyến nghị mặc định)* | Giữ nguyên ngưỡng tự tính lúc khởi tạo kênh: $\text{abs} = \text{benchmark} \times (1 - \text{pct}/100)$. | Giữ nguyên ngưỡng tự tính lúc khởi tạo kênh: $\text{delta} = \text{benchmark} \times (\text{pct}/100)$. |
| **`threshold > 0`** *(Tự nhập thủ công)* | Ghi vào `abs_active_thresh`: kích hoạt khi số đo **tụt xuống dưới `threshold`** (giá trị **tuyệt đối**). | Ghi vào `active_thresh`: kích hoạt khi số đo **tăng thêm ít nhất `threshold`** so với benchmark (độ tăng **tương đối**). |

**Lưu ý thêm về `touchSetDefaultThreshold(percentage)`:**
- Mặc định của framework là **`1,5%`** (`0.015f`) — mức này rất nhạy, với dây Dupont trên bàn học dễ bị kích giả khi đưa tay lại gần hoặc khi nguồn dao động. Trong thực tế, đặt khoảng **`10,0f` đến `20,0f`** (10–20%) cho nút chạm qua băng keo sẽ ổn định hơn nhiều.
- **Thứ tự gọi bắt buộc:** Vì ngưỡng mặc định chỉ được áp dụng trong bước `__touchChannelInit()` (lần đầu kênh được tạo), bạn **phải gọi `touchSetDefaultThreshold(15.0f)` TRƯỚC lần `touchRead(pin)` hoặc `touchAttachInterruptArg(pin, ...)` đầu tiên**! Nếu đã gọi `touchRead(pin)` trước đó rồi mới gọi `touchSetDefaultThreshold()`, ngưỡng mặc định của kênh đó sẽ **không tự cập nhật lại** (lúc đó bạn buộc phải truyền một `threshold > 0` rõ ràng, hoặc đổi thứ tự gọi lên đầu `setup()`).

### 3. Các hàm tinh chỉnh nâng cao và liên kết sang chương sau

Trong đa số ứng dụng cơ bản, bộ hàm trên đã đủ dùng. Ba hàm dưới đây chỉ cần biết ranh giới sử dụng để không gọi sai thứ tự:

- **`touchSetTiming(float measure, uint32_t sleep)`** và **`touchSetConfig(...)`:** Cho phép chỉnh chu kỳ quét và thời gian nạp–xả (Classic nhận `duration_ms`, S3 nhận số lần nạp `chg_times`, cùng hai mức điện áp biên `volt_low`, `volt_high`). **Ràng buộc cứng:** cả hai hàm đều kiểm tra `if (initialized) return;` — nghĩa là **bắt buộc gọi trước lần `touchRead()` / `touchAttachInterruptArg()` đầu tiên**, nếu gọi sau sẽ bị bỏ qua im lặng (chỉ ghi `log_e`).
- **`touchInterruptSetThresholdDirection(bool mustbeLower)`** *(chỉ có trên ESP32 Classic, `SOC_TOUCH_SENSOR_VERSION == 1`):* Chọn chiều kích ngắt khi thấp hơn ngưỡng (`true`, mặc định) hay cao hơn ngưỡng (`false`). Phải gọi trước khi khởi tạo Touch.
- **Đánh thức chip khỏi chế độ ngủ bằng chạm tay:** ESP32 hỗ trợ hàm `touchSleepWakeUpEnable(pin, threshold)` để chạm vào điện cực là đánh thức chip từ *light sleep* hoặc *deep sleep*. Cơ chế giữ miền nguồn RTC và thiết kế chu kỳ ngủ–thức thuộc phạm vi **Chương 36 — Sleep, wake-up và quản lý năng lượng**; ở Chương 12 ta tập trung làm chủ cảm biến khi chip đang hoạt động bình thường.

---

## 12.5. Ví dụ 1 — Trạm khảo sát điện cực & nút chạm tự bám baseline bằng Polling *(Complete example)*

### Mục tiêu và thiết lập phần cứng

Chương trình này thực hiện cùng lúc hai việc thiết thực:

1. **Khảo sát nhanh điện cực trong `setup()`:** Tái sử dụng đúng tư duy đo nhóm của `GroupMv` / `readGroup()` (Chương 07, mục `07.8`) để đo `20` mẫu khi thả tay, in ra `min`, `max`, `spread` (độ rộng nhiễu nền) và `baseline` ban đầu.
2. **Nút chạm ổn định trong `loop()`:** Đọc `touchRead()` không chặn theo lịch `millis()` (Chương 10) mỗi `20 ms`, quy đổi sang độ lệch dương `touchDelta()`, áp dụng hai ngưỡng hysteresis `pastMark()` (Chương `07.8`), bám trôi nền chậm khi đang `OFF`, bật/tắt `LED_PIN` theo trạng thái chạm và in số liệu lên Serial Monitor (`115200 baud`).

**Chuẩn bị phần cứng (chọn đúng cấu hình PlatformIO ở Chương 02):**
- Nối một đoạn dây ngắn (`< 10 cm`) gắn miếng lá đồng / giấy bạc đã **phủ băng keo cách điện** vào **`TOUCH_PIN`**: `GPIO32` (`T9`) trên **ESP32 Classic**, hoặc `GPIO6` (`T6`) trên **ESP32-S3 DevKit N16R8** và **ESP32-S3 SuperMini N4R2**.
- *(Tùy chọn)* Nối LED + điện trở hạn dòng `220–330 Ω` vào **`LED_PIN`** đúng như Chương 06 & Chương 11 (`GPIO23` trên Classic, `GPIO4` trên hai board S3) để thấy phản hồi trực quan không cần nhìn màn hình.
- **Không chạm tay vào điện cực** trong 1 giây đầu sau khi nhấn RESET để chương trình chốt `baseline` sạch.

Chép trọn chương trình sau vào `src/main.cpp` và nạp (mã nguồn tự biên dịch an toàn trên cả ESP32-C3 bằng nhánh `#else`):

```cpp
// Complete example — Khảo sát điện cực & nút chạm tự bám baseline (Polling)
// Áp dụng: arduino-esp32 3.3.12 · ESP32 Classic (GPIO32/T9), ESP32-S3 (GPIO6/T6)
// Trên ESP32-C3: biên dịch sạch và thông báo SoC không hỗ trợ Touch.

#include <Arduino.h>
#include <cstdint>

#if SOC_TOUCH_SENSOR_SUPPORTED

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t TOUCH_PIN = 32;  // T9 — không strapping, không trùng LED23
constexpr uint8_t LED_PIN   = 23;  // Đèn LED chuẩn của sách (Chương 06, 11)
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t TOUCH_PIN = 6;   // T6 — có trên header cả S3 DevKit & S3 SuperMini
constexpr uint8_t LED_PIN   = 4;   // Đèn LED chuẩn của sách (Chương 06, 11)
#endif

// --- Tham số người dùng dễ tinh chỉnh ---
constexpr uint32_t SAMPLE_INTERVAL_MS = 20;    // Chu kỳ đọc (>= 10 ms để qua bộ lọc SMOOTH)
constexpr uint32_t PRINT_INTERVAL_MS  = 200;   // Chu kỳ in trạng thái lên Serial
constexpr float    MARK_RATIO         = 0.15f; // Ngưỡng giữa = 15% baseline
constexpr float    BAND_RATIO         = 0.04f; // Nửa dải hysteresis = 4% baseline (vào 19%, ra 11%)
constexpr float    DRIFT_ALPHA        = 0.03f; // Tốc độ bám trôi nền khi OFF (~1/33 mỗi mẫu)

struct TouchGroup {
  uint32_t low;
  uint32_t high;
  uint32_t spread;
  float    mean;
};

// Reusable snippet — chuẩn hóa chiều đọc Classic (giảm) và S3 (tăng) thành delta dương
int32_t touchDelta(uint32_t raw, uint32_t baseline) {
#if SOC_TOUCH_SENSOR_VERSION == 1  // ESP32 Classic
  return static_cast<int32_t>(baseline) - static_cast<int32_t>(raw);
#else                              // ESP32-S3 (Touch v2)
  return static_cast<int32_t>(raw) - static_cast<int32_t>(baseline);
#endif
}

// Reusable snippet — kế thừa pastMark() ở Chương 07.8 cho độ lệch dương
bool pastTouchMark(int32_t delta, int32_t mark, int32_t band, bool wasTouched) {
  if (wasTouched) {
    return delta > (mark - band);
  }
  return delta >= (mark + band);
}

// Chỉ gọi trong setup() khi tay KHÔNG chạm điện cực (kế thừa GroupMv ở Chương 07.8)
TouchGroup measureTouchBaseline(uint8_t pin, int samples = 20) {
  TouchGroup g = {UINT32_MAX, 0, 0, 0.0f};
  uint64_t sum = 0;

  // Lần đọc đầu khởi tạo kênh & lấy benchmark trong driver; bỏ qua rồi chờ ổn định
  (void)touchRead(pin);
  delay(50);

  for (int i = 0; i < samples; ++i) {
    uint32_t v = touchRead(pin);
    if (v < g.low)  g.low  = v;
    if (v > g.high) g.high = v;
    sum += v;
    delay(15);  // >= 10 ms để tránh đọc lặp cùng một mẫu SMOOTH
  }

  g.spread = (g.high >= g.low) ? (g.high - g.low) : 0;
  g.mean   = static_cast<float>(sum) / static_cast<float>(samples);
  return g;
}

// Trạng thái chạy trong loop()
float    baseline       = 0.0f;
int32_t  markDelta      = 0;
int32_t  bandDelta      = 0;
bool     isTouched      = false;
uint32_t touchCount     = 0;
uint32_t lastSampleMs   = 0;
uint32_t lastPrintMs    = 0;

void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  Serial.println("\n=== Chuong 12 - Vi du 1: Touch Polling & Baseline ===");
  Serial.printf("Board Touch v%d | TOUCH_PIN=GPIO%u | LED_PIN=GPIO%u\n",
                SOC_TOUCH_SENSOR_VERSION, TOUCH_PIN, LED_PIN);
  Serial.println("Khong cham vao dien cuc trong luc do muc nen...");

  TouchGroup initGroup = measureTouchBaseline(TOUCH_PIN, 20);
  baseline = initGroup.mean;

  // Chọn ngưỡng theo tỷ lệ mức nền, đồng thời đảm bảo lớn hơn hẳn biên độ nhiễu nền
  int32_t minMarkFromNoise = static_cast<int32_t>(initGroup.spread * 3U) + 10;
  int32_t markFromRatio    = static_cast<int32_t>(baseline * MARK_RATIO);
  markDelta = (markFromRatio > minMarkFromNoise) ? markFromRatio : minMarkFromNoise;

  bandDelta = static_cast<int32_t>(baseline * BAND_RATIO);
  if (bandDelta < 5) {
    bandDelta = 5;
  }
  if (bandDelta >= markDelta / 2) {
    bandDelta = markDelta / 3;
  }

  Serial.printf("Baseline=%.1f | min=%lu max=%lu spread=%lu\n",
                baseline,
                (unsigned long)initGroup.low,
                (unsigned long)initGroup.high,
                (unsigned long)initGroup.spread);
  Serial.printf("Hysteresis: touchOn=%ld | touchOff=%ld\n",
                (long)(markDelta + bandDelta),
                (long)(markDelta - bandDelta));
}

void loop() {
  uint32_t now = millis();
  if (now - lastSampleMs < SAMPLE_INTERVAL_MS) {
    return;
  }
  lastSampleMs = now;

  uint32_t raw   = touchRead(TOUCH_PIN);
  int32_t  delta = touchDelta(raw, static_cast<uint32_t>(baseline + 0.5f));

  bool nextTouched = pastTouchMark(delta, markDelta, bandDelta, isTouched);
  bool changed     = (nextTouched != isTouched);

  if (changed) {
    isTouched = nextTouched;
    digitalWrite(LED_PIN, isTouched ? HIGH : LOW);
    if (isTouched) {
      ++touchCount;
    }
  } else if (!isTouched && delta < (markDelta - bandDelta)) {
    // Chỉ bám trôi nền chậm khi chắc chắn đang thả tay (xa ngưỡng chạm)
    baseline += (static_cast<float>(raw) - baseline) * DRIFT_ALPHA;
  }

  if (changed || (now - lastPrintMs >= PRINT_INTERVAL_MS)) {
    lastPrintMs = now;
    Serial.printf("raw=%6lu | base=%7.1f | delta=%6ld | %-8s | count=%lu\n",
                  (unsigned long)raw,
                  baseline,
                  (long)delta,
                  isTouched ? "TOUCHED" : "RELEASED",
                  (unsigned long)touchCount);
  }
}

#else

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("SoC nay (vi du ESP32-C3) khong co ngoai vi Touch tich hop.");
  Serial.println("Hay dung nut nhan GPIO (Chuong 06) hoac module cham roi nhu TTP223.");
}

void loop() {
  delay(1000);
}

#endif
```

### Kết quả mong đợi và ba phép thử nhỏ đáng quan sát

Khi mở Serial Monitor, bạn sẽ thấy bảng đo nền lúc khởi động và các dòng cập nhật mượt mỗi `200 ms` (cùng dòng in ngay lập tức mỗi khi trạng thái đổi). Trên ESP32-S3, kết quả minh họa có dạng:

```text
=== Chuong 12 - Vi du 1: Touch Polling & Baseline ===
Board Touch v2 | TOUCH_PIN=GPIO6 | LED_PIN=GPIO4
Khong cham vao dien cuc trong luc do muc nen...
Baseline=31240.5 | min=31198 max=31284 spread=86
Hysteresis: touchOn=5935 | touchOff=3436
raw= 31252 | base=31241.0 | delta=    11 | RELEASED | count=0
raw= 44810 | base=31241.0 | delta= 13569 | TOUCHED  | count=1
raw= 31295 | base=31242.6 | delta=    52 | RELEASED | count=1
```

Trên ESP32 Classic, `raw` và `base` nằm ở thang nhỏ hơn (thường vài trăm đến hơn một nghìn) và khi chạm `raw` sẽ giảm xuống, nhưng nhờ `touchDelta()`, cột `delta` vẫn bật dương lên tương tự và toàn bộ trạng thái `TOUCHED / RELEASED` hoạt động y hệt.

Hãy thử ba thao tác đơn giản ngay với chương trình này để tự kiểm chứng lý thuyết ở mục `12.1–12.3`:

1. **Dán thêm một lớp bìa mỏng lên trên miếng băng keo:** Bạn sẽ thấy `delta` lúc chạm nhỏ lại rõ rệt — vì khoảng cách giữa ngón tay và bản đồng tăng khiến $C_{\text{tay}}$ giảm. Nếu lớp vỏ dày quá mà `delta` không vượt nổi `touchOn`, chỉ cần giảm `MARK_RATIO` (nhưng vẫn phải lớn hơn ít nhất 3 lần `spread`).
2. **Thay đoạn dây ngắn bằng dây Dupont `20–30 cm`:** Quan sát cột `spread` lúc khởi động và `baseline` tăng lên đáng kể (trên S3) hoặc giảm xuống (trên Classic), còn độ sâu tương đối của cú chạm bị co lại.
3. **Giữ ngón tay lì trên điện cực suốt 10 giây:** Quan sát cột `base` **đứng yên hoàn toàn** trong suốt lúc `TOUCHED` (vì điều kiện `else if (!isTouched ...)` đã khóa cập nhật nền). Nếu bỏ điều kiện khóa đó đi, sau vài giây mức nền sẽ tự trôi lên ôm lấy ngón tay và nút sẽ tự nhảy về `RELEASED` dù bạn chưa nhấc tay!

---

## 12.6. Ví dụ 2 — Phản ứng chạm bằng Ngắt phần cứng *(Complete example)*

### Khi nào nên chuyển từ Polling sang Interrupt?

Ví dụ 1 rất mạnh khi bạn muốn quan sát số liệu thô, tự chủ hoàn toàn thuật toán bám trôi nền hoặc đo nhiều mức độ áp sát. Nhưng giống hệt câu chuyện ở Chương 11: nếu `loop()` của bạn đôi lúc phải xử lý tác vụ nặng mất `150–300 ms` (in log dài, tính toán, chờ một thiết bị ngoại vi), một cú chạm nhanh `80 ms` có thể bị bỏ lỡ nếu chỉ dựa vào polling trong `loop()`.

Khi chuyển sang **`touchAttachInterruptArg()`**, phần cứng/driver tự giám sát kênh ở nền và lập tức gọi callback ngay khi phát hiện chuyển trạng thái *chạm* hoặc *nhả*.

### Mục tiêu và kiến trúc an toàn ISR (nối mạch Chương 11)

Chương trình dưới đây áp dụng trọn 5 quy tắc ISR từ Chương 11, giữ tập API tối giản (không cần dùng `touchInterruptGetLastStatus()`) và né hoàn toàn bẫy ngưỡng Classic/S3 ở Hình 12.8:

1. Gọi **`touchSetDefaultThreshold(15.0f)`** **đầu tiên trong `setup()`**, rồi đo `baseline` qua `touchRead()` (lần đọc đầu này đồng thời khởi tạo kênh và khóa sẵn ngưỡng `15%` vào driver), sau đó gắn ngắt với **`threshold = 0`** bằng `touchAttachInterruptArg()`. Nhờ vậy cùng một đoạn mã chạy đúng trên cả ESP32 Classic lẫn ESP32-S3.
2. Callback `onTouchChangeISR(void *arg)` gắn `IRAM_ATTR`, dùng con trỏ thực thể `TouchIrqState *st`, chỉ dựng cờ `pending = true`, tăng `edgeCount` và ghi `lastEdgeMs` bên trong vùng khóa `portMUX_TYPE` — **không** đảo mù biến `isPressed = !isPressed` trong ISR (vì `3.3.12` gọi chung một callback cho cả chạm lẫn nhả; chỉ cần bỏ lỡ một cạnh hoặc chạm lúc gắn lại ngắt là biến tự đảo sẽ ngược pha mãi mãi).
3. Trong `loop()`, snapshot dữ liệu dưới `portENTER_CRITICAL`, rồi tự gọi `touchRead(TOUCH_PIN)` đối chiếu với `baseline` (qua `touchDelta()` và hysteresis của Ví dụ 1) để cập nhật biến `isPressed`, bật/tắt `LED_PIN` và in log. Ngoài ra, gõ **`d`** trên Serial Monitor để gọi `touchDetachInterrupt()` và gõ **`a`** để gắn lại.

```cpp
// Complete example — Nút chạm dùng Ngắt phần cứng (touchAttachInterruptArg)
// Áp dụng: arduino-esp32 3.3.12 · ESP32 Classic (GPIO32/T9), ESP32-S3 (GPIO6/T6)
// Kế thừa 5 quy tắc an toàn ISR từ Chương 11; tự theo dõi trạng thái bằng biến + touchRead().

#include <Arduino.h>
#include <cstdint>

#if SOC_TOUCH_SENSOR_SUPPORTED

#if defined(CONFIG_IDF_TARGET_ESP32)
constexpr uint8_t TOUCH_PIN = 32;  // T9
constexpr uint8_t LED_PIN   = 23;
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
constexpr uint8_t TOUCH_PIN = 6;   // T6
constexpr uint8_t LED_PIN   = 4;
#endif

// Ngưỡng % cho ngắt phần cứng (15% ít nhiễu giả hơn mặc định 1,5%)
constexpr float    TOUCH_THRESHOLD_PCT = 15.0f;
constexpr float    MARK_RATIO          = 0.13f;  // Ngưỡng kiểm chứng lại trong loop()
constexpr float    BAND_RATIO          = 0.03f;  // Nửa dải hysteresis
constexpr uint32_t MIN_PRESS_GAP_MS    = 50;     // Khoảng cách tối thiểu giữa hai lần đếm chạm

struct TouchIrqState {
  portMUX_TYPE      mux        = portMUX_INITIALIZER_UNLOCKED;
  volatile bool     pending    = false;
  volatile uint32_t edgeCount  = 0;
  volatile uint32_t lastEdgeMs = 0;
};

TouchIrqState touchState;
uint32_t      baseline    = 0;
int32_t       markDelta   = 0;
int32_t       bandDelta   = 0;
bool          irqAttached = false;
bool          isPressed   = false;

int32_t touchDelta(uint32_t raw, uint32_t base) {
#if SOC_TOUCH_SENSOR_VERSION == 1  // ESP32 Classic: chạm -> giảm
  return static_cast<int32_t>(base) - static_cast<int32_t>(raw);
#else                              // ESP32-S3: chạm -> tăng
  return static_cast<int32_t>(raw) - static_cast<int32_t>(base);
#endif
}

bool pastTouchMark(int32_t delta, int32_t mark, int32_t band, bool wasPressed) {
  return wasPressed ? (delta > mark - band) : (delta >= mark + band);
}

uint32_t measureInitialBaseline(uint8_t pin) {
  (void)touchRead(pin);  // Khởi tạo kênh với ngưỡng đã đặt ở touchSetDefaultThreshold()
  delay(50);
  uint64_t sum = 0;
  for (int i = 0; i < 16; ++i) {
    sum += touchRead(pin);
    delay(15);
  }
  return static_cast<uint32_t>(sum / 16U);
}

// ISR cực ngắn: chỉ "chụp và báo", tuân thủ trọn 5 quy tắc Chương 11
void IRAM_ATTR onTouchChangeISR(void *arg) {
  auto *st = static_cast<TouchIrqState *>(arg);
  uint32_t now = millis();

  portENTER_CRITICAL_ISR(&st->mux);
  st->pending    = true;
  st->edgeCount  = st->edgeCount + 1U;  // Tránh toán tử ++ trên volatile (C++20)
  st->lastEdgeMs = now;
  portEXIT_CRITICAL_ISR(&st->mux);
}

void attachTouchHandler() {
  if (irqAttached) {
    return;
  }
  // threshold = 0: giữ nguyên ngưỡng % đã cài bằng touchSetDefaultThreshold()
  touchAttachInterruptArg(TOUCH_PIN, onTouchChangeISR, &touchState, 0);
  irqAttached = true;
  Serial.println("[Touch IRQ] Da gan ngat cham.");
}

void detachTouchHandler() {
  if (!irqAttached) {
    return;
  }
  touchDetachInterrupt(TOUCH_PIN);
  irqAttached = false;
  isPressed   = false;
  digitalWrite(LED_PIN, LOW);
  Serial.println("[Touch IRQ] Da go ngat cham (go 'a' de gan lai).");
}

void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);

  Serial.println("\n=== Chuong 12 - Vi du 2: Touch Interrupt ===");
  Serial.printf("Board Touch v%d | TOUCH_PIN=GPIO%u | LED_PIN=GPIO%u\n",
                SOC_TOUCH_SENSOR_VERSION, TOUCH_PIN, LED_PIN);
  Serial.println("Khong cham dien cuc luc khoi dong! Go 'd' de go ngat, 'a' de gan lai.");

  // BẮT BUỘC gọi TRƯỚC lần touchRead() / touchAttachInterruptArg() đầu tiên!
  touchSetDefaultThreshold(TOUCH_THRESHOLD_PCT);

  baseline  = measureInitialBaseline(TOUCH_PIN);
  markDelta = static_cast<int32_t>(static_cast<float>(baseline) * MARK_RATIO);
  if (markDelta < 15) markDelta = 15;
  bandDelta = static_cast<int32_t>(static_cast<float>(baseline) * BAND_RATIO);
  if (bandDelta < 5) bandDelta = 5;
  if (bandDelta >= markDelta / 2) bandDelta = markDelta / 3;

  Serial.printf("Baseline=%lu | loop check: on=%ld off=%ld\n",
                (unsigned long)baseline,
                (long)(markDelta + bandDelta),
                (long)(markDelta - bandDelta));

  attachTouchHandler();
}

void loop() {
  // Xử lý lệnh bật/tắt ngắt qua Serial
  while (Serial.available() > 0) {
    char cmd = static_cast<char>(Serial.read());
    if (cmd == 'd' || cmd == 'D') {
      detachTouchHandler();
    } else if (cmd == 'a' || cmd == 'A') {
      attachTouchHandler();
    }
  }

  // Snapshot an toàn cờ từ ISR ra ngoài vùng khóa rồi mới đọc lại và in Serial
  bool     hasEvent = false;
  uint32_t edges    = 0;
  uint32_t edgeMs   = 0;

  portENTER_CRITICAL(&touchState.mux);
  if (touchState.pending) {
    hasEvent           = true;
    touchState.pending = false;
    edges              = touchState.edgeCount;
    edgeMs             = touchState.lastEdgeMs;
  }
  portEXIT_CRITICAL(&touchState.mux);

  if (hasEvent) {
    static bool     hasPressedBefore = false;
    static uint32_t lastPressMs      = 0;
    static uint32_t pressTotal       = 0;

    uint32_t raw        = touchRead(TOUCH_PIN);
    int32_t  delta      = touchDelta(raw, baseline);
    bool     nowPressed = pastTouchMark(delta, markDelta, bandDelta, isPressed);

    if (nowPressed != isPressed) {
      if (nowPressed && (!hasPressedBefore || (edgeMs - lastPressMs >= MIN_PRESS_GAP_MS))) {
        hasPressedBefore = true;
        lastPressMs      = edgeMs;
        ++pressTotal;
      }
      isPressed = nowPressed;
      digitalWrite(LED_PIN, isPressed ? HIGH : LOW);
      Serial.printf("[%7lu ms] %-8s | pressTotal=%lu | isrEdges=%lu | delta=%ld\n",
                    (unsigned long)edgeMs,
                    isPressed ? "TOUCHED" : "RELEASED",
                    (unsigned long)pressTotal,
                    (unsigned long)edges,
                    (long)delta);
    } else {
      // Cú chạm-nhả ngắn đã kết thúc trước khi loop() kịp quay lại đọc touchRead()
      Serial.printf("[%7lu ms] PULSE    | isrEdges=%lu | delta=%ld (tay da nhac truoc khi loop doc)\n",
                    (unsigned long)edgeMs,
                    (unsigned long)edges,
                    (long)delta);
    }
  }
}

#else

void setup() {
  Serial.begin(115200);
  delay(500);
  Serial.println("SoC nay (vi du ESP32-C3) khong ho tro Touch Interrupt.");
}

void loop() {
  delay(1000);
}

#endif
```

> **Lưu ý quan trọng khi `loop()` quay lại không kịp (nối tiếp Chương 11, mục `11.4`):** Cách kết hợp "ISR dựng cờ → `loop()` đọc lại `touchRead()`" loại bỏ được lỗi đảo pha và không cần thêm API phụ, nhưng mang đúng một giới hạn ta từng phân tích ở *phương pháp lấy mẫu 2 điểm* trong Chương 11: nếu `loop()` đang bị chặn lâu (`delay(200)` hoặc tác vụ nặng) hơn thời gian của một cú chạm nhanh (`80 ms`), lúc CPU quay lại đọc `touchRead()` thì ngón tay đã nhấc ra khỏi điện cực. Khi đó biến `isPressed` vẫn giữ đúng trạng thái hiện tại (không bị kẹt `HIGH`), còn nhánh `else` (`PULSE`) dựa vào `isrEdges` vẫn cho bạn biết vừa có sự kiện chạm đi qua. Vì vậy, muốn phản ứng tin cậy nhất, hãy luôn giữ `loop()` không bị chặn — và như đã phân tích ở mục `12.4`, trên ESP32 Classic (không có bộ bám benchmark phần cứng), polling ở Ví dụ 1 vẫn là phương án chống drift bền bỉ hơn khi chạy dài ngày.

**Nếu bạn muốn tự nhập `threshold > 0` từ kết quả khảo sát của Ví dụ 1:** Chỉ cần tách rõ hai dòng theo phiên bản phần cứng ngay trước lệnh `touchAttachInterruptArg()` (đừng dùng chung một con số cho cả Classic lẫn S3):

```cpp
// API snippet — tự đặt ngưỡng thủ công sau khi đã khảo sát bằng Ví dụ 1
#if SOC_TOUCH_SENSOR_VERSION == 1
constexpr touch_value_t CUSTOM_THRESH = 700;   // Classic: ngưỡng TUYỆT ĐỐI (kích khi < 700)
#else
constexpr touch_value_t CUSTOM_THRESH = 5000;  // ESP32-S3: độ tăng TƯƠNG ĐỐI (+5000 trên nền)
#endif
touchAttachInterruptArg(TOUCH_PIN, onTouchChangeISR, &touchState, CUSTOM_THRESH);
```

### Chọn phương án nào cho dự án thực tế?

Cảm biến chạm điện dung nhìn gọn và hiện đại, nhưng **không phải lúc nào cũng thay thế được nút cơ**. Giọt nước đọng trên bề mặt có điện dung giống ngón tay người và dễ gây kích giả; người dùng đeo găng tay cách điện dày không chạm được; còn thao tác cần độ chắc chắn tuyệt đối (như nút dừng khẩn cấp hay bấm không cần nhìn) vẫn thuộc về công tắc cơ học.

![Cây quyết định chọn nút cơ GPIO, Touch Polling hay Touch Interrupt](images/12-09-polling-vs-interrupt-vs-gpio.svg)

*Hình 12.9 — Quy tắc chọn nhanh giữa nút cơ GPIO (Chương 06), Touch Polling (Ví dụ 1) và Touch Interrupt (Ví dụ 2) tùy theo dòng chip, môi trường sử dụng và cấu trúc `loop()`.*

---

## 12.7. Chuyện thật — Từ cây đàn không chạm Theremin (1920) đến vòng cuộn iPod Click Wheel

![Léon Theremin cùng chiếc đàn etherphone mở nắp khoe các bóng đèn điện tử năm 1928](images/12-10-leon-theremin-1928.jpg)

*Hình 12.10 — Nhà vật lý người Nga Léon Theremin bên chiếc đàn "etherphone" (Theremin) trên ấn phẩm báo giấy tháng 1/1928, với ăng-ten kim loại dựng thẳng ở góc phải cảm nhận khoảng cách bàn tay bằng điện dung cơ thể. Ảnh tư liệu (bản in halftone báo giấy): The New York Times, Public Domain.*

Chuyện biến cơ thể con người thành một bản tụ điện trong mạch điện tử thực ra đã ra đời trước thời đại vi điều khiển cả nửa thế kỷ. Năm 1920, khi đang nghiên cứu cảm biến đo hằng số điện môi của chất khí bằng mạch dao động cao tần tại Petrograd, nhà vật lý trẻ **Léon Theremin** (Lev Termen) nhận ra một "nhiễu" kỳ lạ: chỉ cần ông đưa bàn tay lại gần đầu dò, tần số dao động lập tức thay đổi và tiếng rít phát ra từ tai nghe đổi cao độ theo từng milimet chuyển động trong không trung.

Thay vì tìm cách khử "nhiễu" đó, ông biến nó thành một nhạc cụ điện tử chưa từng có: **Theremin** (ban đầu gọi là *etherphone*). Cây đàn có hai ăng-ten kim loại — một thanh thẳng đứng điều khiển cao độ, một vòng uốn ngang điều khiển âm lượng (nhìn rõ trên phiên bản hiện đại ở Hình 12.11). Tay nghệ sĩ không hề chạm vào ăng-ten; khoảng không giữa da tay và thanh kim loại tạo thành một tụ điện biến thiên vài picofarad, kéo lệch tần số của một mạch dao động LC nội bộ để trộn với mạch dao động chuẩn tạo ra âm thanh nghe được. Khi mang sang biểu diễn tại Mỹ cuối thập niên 1920, chiếc hộp gỗ đầy bóng đèn điện tử ấy đã khiến khán giả sửng sốt vì "kéo ra âm nhạc từ không khí".

![Đàn Moog Etherwave Theremin hiện đại thấy rõ ăng-ten dọc điều khiển cao độ và ăng-ten vòng ngang điều khiển âm lượng](images/12-11-etherwave-theremin.jpg)

*Hình 12.11 — Một chiếc Moog Etherwave Theremin lắp ráp hoàn chỉnh: thanh kim loại dựng đứng bên phải cảm nhận khoảng cách tay phải (cao độ), vòng uốn ngang bên trái cảm nhận tay trái (âm lượng) — cả hai đều hoạt động thuần túy nhờ thay đổi vài picofarad điện dung cơ thể. Ảnh: Hutschi, CC BY-SA 3.0.*

Hơn tám mươi năm sau, chính nguyên lý ghép điện dung cơ thể đó đi vào túi áo hàng trăm triệu người theo một hình hài tối giản hơn nhiều. Chiếc **Apple iPod thế hệ đầu tiên (2001)** dùng một bánh xe xoay cơ học có ổ bi thật để cuộn danh sách bài hát; sang thế hệ thứ hai (2002) và đặc biệt là dòng **iPod mini / iPod 4G–5G–Classic với Click Wheel (2004)** (Hình 12.1), Apple bỏ hẳn bánh xe xoay có khớp cơ chuyển động. Ẩn ngay bên dưới vòng nhựa nhẵn là một mảng các điện cực đồng nhỏ xếp thành vòng tròn, nối vào chip đo cảm biến điện dung do Synaptics phát triển. Khi ngón tay cái lướt quanh vòng, vi điều khiển đo sự thay đổi điện dung lần lượt giữa các điện cực lân cận để tính góc quay và tốc độ cuộn — không còn trục xoay mòn, không còn khe hở lọt bụi, và kết hợp thêm 5 công tắc vòm mỏng đặt ngay dưới vòng để giữ lại cú "click" xúc giác khi nhấn chọn.

Từ chiếc ăng-ten đồng của Léon Theremin, mảng điện cực hình tròn dưới lớp nhựa của iPod Click Wheel, cho tới miếng lá đồng dán băng keo nối vào `GPIO32` hay `GPIO6` trên bàn học của bạn hôm nay, vật lý phía sau không đổi: **ngón tay làm thay đổi vài picofarad điện dung, còn firmware biến vài picofarad ấy thành tương tác có ý nghĩa.**

---

## 12.8. Tổng kết và tra cứu nhanh

Phần này tổng hợp trọn vẹn quy trình thực hành, API lõi và khung code chép nhanh của Chương 12 để bạn tra cứu trực tiếp mà không cần đọc lại cả chương.

### 1. Quy trình chuẩn 3 bước, kiến thức cốt lõi và bản đồ 4 board

- **Quy trình chuẩn 3 bước khi làm nút chạm điện dung:**
  1. **Phần cứng & chân an toàn:** Dán lớp cách điện mỏng (`0,1–2 mm`) lên miếng đồng/giấy bạc để tránh ESD, giữ dây `< 10 cm`, chọn chân Touch không strapping (**`GPIO32`/`T9`** trên Classic, **`GPIO6`/`T6`** trên hai board S3), **không** gọi `pinMode()` trên chân Touch.
  2. **Chọn luồng xử lý:**
     - **Đường Polling *(khuyến nghị mặc định — ổn định nhất cả Classic lẫn S3)*:** Đo `baseline` lúc `setup()` (tay không chạm) → mỗi `20 ms` đọc `touchRead()` → quy đổi về `delta` dương → xét hai ngưỡng hysteresis → chỉ bám trôi nền chậm khi đang thả tay.
     - **Đường Interrupt *(khi `loop()` hay bị chặn / ưu tiên S3)*:** Gọi `touchSetDefaultThreshold(15.0f)` **trước** → `touchAttachInterruptArg(pin, isr, &st, 0)` → ISR dựng cờ theo 5 quy tắc Chương 11 → `loop()` kiểm chứng lại bằng `touchRead()` → gọi `touchDetachInterrupt(pin)` khi ngừng dùng.
  3. **Kiểm chứng nhiễu nền:** Chạy Ví dụ 1 kiểm tra biên độ nhiễu `spread = max − min` lúc thả tay để đảm bảo ngưỡng vào `touchOn` lớn hơn ít nhất `3 × spread`.
- **Nguyên lý & chiều số đọc trên 4 board mục tiêu:**
  - **ESP32 Classic (`SOC_TOUCH_SENSOR_VERSION == 1`):** 9 chân ra header (`2, 4, 12, 13, 14, 15, 27, 32, 33`; tránh strapping `2, 12, 15`, `GPIO0/T1` nối BOOT). Chạm → số đo **giảm** (`delta = baseline − raw`). Ngắt dùng ngưỡng tuyệt đối cố định (không tự bám drift).
  - **ESP32-S3 DevKit N16R8 (`GPIO1–14`) & S3 SuperMini N4R2 (`GPIO1–13` trên header, `GPIO14` mặt sau) (`SOC_TOUCH_SENSOR_VERSION == 2`):** Chạm → số đo **tăng** (`delta = raw − baseline`). Ngắt có phần cứng tự bám benchmark, hysteresis và debounce.
  - **ESP32-C3 SuperMini:** **Không có** phần cứng Touch — luôn bọc code trong `#if SOC_TOUCH_SENSOR_SUPPORTED ... #endif`; dùng nút GPIO (Chương 06) hoặc module chạm rời (TTP223).
- **Quan hệ với GPIO (`periman`):** Gọi `touchRead()` / `touchAttachInterruptArg()` lần đầu tự chuyển chân sang `ESP32_BUS_TYPE_TOUCH`; nếu sau đó gọi `pinMode()` trên cùng chân thì kênh Touch bị tự động gỡ bỏ.

### 2. Bảng tra cứu API lõi (`arduino-esp32 3.3.12`, `#include <Arduino.h>`, `SOC_TOUCH_SENSOR_SUPPORTED`)

Sắp xếp theo thứ tự từ hàm lõi dùng thường xuyên nhất đến hàm phụ trợ cho ngắt:

| API lõi | Tham số & giá trị trả về | Hành vi thực thi | Ràng buộc dễ gây lỗi âm thầm & cách tránh |
|---|---|---|---|
| **`touchRead(pin)`** | `uint8_t pin` → `touch_value_t` (`uint32_t`). Trả `0` nếu chân không có Touch. | **Lần đầu:** chặn ngắn để init + đo 3 lượt benchmark + bật quét liên tục nền. **Các lần sau:** trả ngay giá trị đã lọc mượt (`SMOOTH`). | **Không chạm tay lúc gọi lần đầu** (làm sai benchmark). Không gọi dồn dập `< 10 ms` rồi kỳ vọng mẫu độc lập (bộ lọc SW Classic chạy mỗi `10 ms`). |
| **`touchAttachInterruptArg(pin, fn, arg, threshold)`** | `uint8_t pin`, `void (*fn)(void *)`, `void *arg`, `touch_value_t threshold` → `void`. | Chặn ngắn nếu phải init/reconfig kênh; callback bắn khi chuyển trạng thái chạm/nhả. | **Bẫy lớn nhất:** `threshold = 0` dùng ngưỡng `%` tự động (chạy tốt mọi board). `threshold > 0` là **ngưỡng tuyệt đối** trên Classic nhưng là **độ tăng tương đối (`delta`)** trên S3! Callback gọi chung cho cả chạm lẫn nhả; phải gắn `IRAM_ATTR` và giữ siêu ngắn (Chương 11). Trên Classic có rủi ro drift vì ngưỡng cứng. |
| **`touchDetachInterrupt(pin)`** | `uint8_t pin` → `void`. | Trả về ngay; xóa con trỏ callback của kênh. | Không gỡ kênh khỏi `periman`; vẫn có thể gọi lại `touchAttachInterruptArg()` hoặc `touchRead()`. |
| **`touchSetDefaultThreshold(pct)`** | `float percentage` (`0`–`100`, mặc định `1.5f`) → `void`. | Trả về ngay; lưu tỷ lệ ngưỡng **chỉ phục vụ ngắt** (polling `touchRead()` không dùng). | **Phải gọi TRƯỚC** lần `touchRead()` hoặc `touchAttachInterruptArg()` đầu tiên; gọi sau không tự đổi ngưỡng của kênh đã khởi tạo. Mặc định `1,5%` rất nhạy, nên đặt `10–20%`. |

- **Hàm tiện ích rút gọn:** `touchAttachInterrupt(pin, fn, threshold)` bỏ qua tham số `arg` khi dùng biến toàn cục (mọi ràng buộc của `touchAttachInterruptArg()` giữ nguyên).
- **Các hàm mở rộng không dùng trong ví dụ chính (chỉ tham khảo khi có nhu cầu đặc thù):** `touchInterruptGetLastStatus(pin)` (đọc cờ Active/Inactive gần nhất từ driver, không gắn `IRAM_ATTR` nên chỉ gọi ngoài ISR); `touchSetTiming(measure, sleep)` và `touchSetConfig(...)` (tinh chỉnh chu kỳ/điện áp nạp–xả, bắt buộc gọi trước lần khởi tạo Touch đầu tiên); `touchInterruptSetThresholdDirection(mustbeLower)` (chỉ có trên ESP32 Classic v1); và `touchSleepWakeUpEnable(pin, threshold)` dùng để đánh thức chip ngủ (trình bày tại **Chương 36**).

### 3. Khung chép nhanh `TouchButton` và bảng tra cứu snippet theo nhu cầu

Nếu bạn chỉ cần nhanh một nút chạm ổn định (hỗ trợ cả ESP32 Classic lẫn ESP32-S3, tự đo nền, có hysteresis và bám trôi nền chậm, tạo được nhiều nút độc lập), chép thẳng khối tự chứa sau vào ứng dụng:

```cpp
// Reusable snippet — Khung nút chạm tự bám nền + hysteresis (chép thẳng vào ứng dụng)
// Cần #include <Arduino.h> và board có SOC_TOUCH_SENSOR_SUPPORTED.
struct TouchButton {
  uint8_t pin      = 0;
  float   baseline = 0.0f;
  int32_t mark     = 0;
  int32_t band     = 0;
  bool    pressed  = false;

  void begin(uint8_t touchPin, float markRatio = 0.15f, float bandRatio = 0.04f) {
    pin = touchPin;
    (void)touchRead(pin);  // Khởi tạo kênh (KHÔNG chạm tay lúc này)
    delay(50);
    uint64_t sum = 0;
    for (int i = 0; i < 16; ++i) {
      sum += touchRead(pin);
      delay(15);
    }
    baseline = static_cast<float>(sum) / 16.0f;
    mark     = static_cast<int32_t>(baseline * markRatio);
    if (mark < 15) mark = 15;
    band     = static_cast<int32_t>(baseline * bandRatio);
    if (band < 5) band = 5;
    if (band >= mark / 2) band = mark / 3;
  }

  bool update() {  // Gọi định kỳ mỗi ~20 ms trong loop(); trả true khi đang chạm
    uint32_t raw  = touchRead(pin);
    uint32_t base = static_cast<uint32_t>(baseline + 0.5f);
#if SOC_TOUCH_SENSOR_VERSION == 1  // ESP32 Classic: chạm -> giảm
    int32_t delta = static_cast<int32_t>(base) - static_cast<int32_t>(raw);
#else                              // ESP32-S3: chạm -> tăng
    int32_t delta = static_cast<int32_t>(raw) - static_cast<int32_t>(base);
#endif
    pressed = pressed ? (delta > mark - band) : (delta >= mark + band);
    if (!pressed && delta < mark - band) {
      baseline += (static_cast<float>(raw) - baseline) * 0.03f;
    }
    return pressed;
  }
};
```

Cách gọi tối giản trong chương trình:

```cpp
// API snippet — dùng TouchButton không chặn vòng lặp
TouchButton btn;
uint32_t lastTouchMs = 0;

// Trong setup():
btn.begin(TOUCH_PIN);  // Classic: 32 (T9) · S3: 6 (T6)

// Trong loop():
if (millis() - lastTouchMs >= 20) {
  lastTouchMs = millis();
  bool touched = btn.update();
  digitalWrite(LED_PIN, touched ? HIGH : LOW);
}
```

| Tôi cần làm gì? | Dùng gì? | Điều kiện và kết quả | Chép ở đâu? |
|---|---|---|---|
| **Chép nhanh khung nút chạm gọn cho 1 hoặc nhiều nút** | `struct TouchButton` | Tự đo nền trong `setup()`, gọi `update()` mỗi `20 ms`; chạy cả Classic & S3, có hysteresis + bám drift. | `12.8 · Mục 3` *(ngay phía trên)* |
| Khảo sát nhiễu nền (`min/max/spread`) và xem trực tiếp `raw/base/delta` trên Serial | `TouchGroup` + `measureTouchBaseline()` + Polling | Gọi đo nền trong `setup()` (tay không chạm); in bảng chuẩn đoán lên Serial để tinh chỉnh điện cực. | `12.5 · Ví dụ 1` |
| Quy đổi số đọc Classic (giảm) và S3 (tăng) về chung độ lệch dương | `touchDelta(raw, baseline)` | Chỉ cần `SOC_TOUCH_SENSOR_SUPPORTED`. Trả `int32_t` dương khi chạm, quanh `0` khi thả. | `12.3` hoặc `12.5 · Ví dụ 1` |
| Bắt biến động chạm bằng Ngắt an toàn ISR (không cần `touchInterruptGetLastStatus`) | `touchSetDefaultThreshold()` + `touchAttachInterruptArg(..., 0)` + tự đọc lại `touchRead()` | Áp dụng trọn 5 quy tắc ISR (Chương 11); chạy nhất quán Classic/S3; có lệnh `'a'`/`'d'` gắn/gỡ ngắt. | `12.6 · Ví dụ 2` |
| Đặt ngưỡng ngắt thủ công (`threshold > 0`) sau khi đã khảo sát | Nhánh `#if SOC_TOUCH_SENSOR_VERSION == 1` | Classic truyền ngưỡng tuyệt đối; S3 truyền độ tăng `delta` trên nền. | `12.6 · API snippet` |
| Làm mượt thêm khi dây dài / môi trường nhiễu nặng | `Mean4` *(từ Chương 07)* | Nạp trực tiếp `touch_value_t` (`uint32_t`) vào `Mean4::add()`; chỉ dùng khi lọc `SMOOTH` mặc định chưa đủ vì tăng thêm độ trễ. | `07.8 · Muốn có kết quả sau mỗi mẫu` |

### 4. Lỗi thường gặp và cách nhận biết

| Triệu chứng | Nguyên nhân phổ biến | Cách khắc phục |
|---|---|---|
| Biên dịch báo `touchRead was not declared in this scope` | Đang build cho **ESP32-C3** (không có phần cứng Touch). | Bọc code Touch trong `#if SOC_TOUCH_SENSOR_SUPPORTED ... #endif`; trên C3 dùng nút GPIO (Ch. 06) hoặc module chạm rời (TTP223). |
| Nút chạm vừa khởi động đã báo ngược hoặc cực khó kích hoạt | Tay chạm vào điện cực lúc board boot, làm 3 lượt đo benchmark đầu tiên ghi nhầm mức đang chạm làm mức nền. | Nhấn RESET khi tay cách xa điện cực; chừa `delay(500)` đầu `setup()` nếu cần. |
| Trên ESP32-S3, truyền `threshold = 35000` (lớn hơn nền `30000`) nhưng ngắt không bao giờ bắn | Nhầm lẫn ngữ nghĩa: trên S3, `threshold > 0` là **độ tăng tương đối (`delta`)** chứ không phải ngưỡng tuyệt đối (phải đạt `65000` mới bắn!). | Gọi `touchSetDefaultThreshold(15.0f)` trước rồi truyền `threshold = 0`, hoặc chỉ truyền phần tăng thêm (ví dụ `5000`). |
| Gọi `touchSetDefaultThreshold(15.0f)` mà ngưỡng ngắt vẫn quá nhạy như mặc định `1,5%` | Đã gọi `touchRead()` hoặc `touchAttachInterruptArg()` trước đó khiến kênh Touch đã khởi tạo xong. | Đưa `touchSetDefaultThreshold()` lên **trước** lần gọi Touch đầu tiên trong `setup()`. |
| Nút chạm dùng ngắt trên ESP32 Classic chạy vài giờ tự kích giả hoặc dần bị "điếc" | Classic không có phần cứng tự bám benchmark; môi trường trôi làm mức nền vượt/rời xa `abs_active_thresh` cố định. | Chuyển sang **Polling tự bám trôi nền** (`TouchButton` ở `12.8` hoặc Ví dụ 1), hoặc dùng ESP32-S3 nếu bắt buộc dùng ngắt dài ngày. |
| Trong Ví dụ 2 (ngắt + đọc lại ở `loop()`), thỉnh thoảng in `PULSE` thay vì `TOUCHED` | `loop()` bị chặn lâu hơn thời gian của cú chạm nhanh nên lúc CPU quay lại đọc `touchRead()` thì tay đã nhấc ra. | Giữ `loop()` không bị chặn (tránh `delay()` dài, xem Chương 10); kiểm tra lại biên độ `delta` bằng Ví dụ 1. |
| Đang dùng Touch bình thường, gọi `pinMode(TOUCH_PIN, INPUT)` xong thì Touch ngừng chạy | `periman` đã giải phóng quyền `ESP32_BUS_TYPE_TOUCH` để chuyển chân về GPIO số. | Không gọi `pinMode()` trên chân đang dùng cho Touch. |
| Chương trình polling chạy ổn lúc mới nạp, nhưng giữ ngón tay 5–10 giây tự nhảy về `RELEASED` | Vòng lặp vẫn cập nhật `baseline` trong lúc đang chạm nên mức nền tự trôi theo ngón tay. | Khóa hoàn toàn việc cập nhật `baseline` khi `pressed == true` (như `TouchButton` và Ví dụ 1). |
| ESP32 Classic không khởi động được hoặc treo lúc nạp khi nối miếng đồng | Nối điện cực vào strapping pin (`GPIO2`, `GPIO12`, `GPIO15`). | Chuyển sang chân Touch không strapping như **`GPIO32` (`T9`)**, `GPIO33` (`T8`) hoặc `GPIO27` (`T7`). |
