# CHƯƠNG 7.1
# ADC Continuous · Khi cần ADC tự giữ nhịp

*Hai núm xoay vẫn được đo trong lúc chương trình bận in*

---

## 7.1.1. Hai núm xoay, hai kênh ADC1

Ở mục 07.7, mỗi vòng `loop()` gọi `analogReadMilliVolts()` hai lần, mỗi chân một lần, rồi in kết quả. Nếu việc in kéo dài, lần đo kế tiếp cũng bắt đầu muộn. Làm sao để ADC vẫn đo đều trong lúc ấy?

Ở chế độ **continuous**, ta giao cho ADC danh sách chân và nhịp đo. ADC tự đo lần lượt từng chân. Chương trình quay lại lấy kết quả khi cần. Các hàm `analogContinuous…` trong chương này thuộc **Arduino-ESP32 3.3.12**. Arduino gọi trình điều khiển ESP-IDF bên dưới. Ta chỉ cần `#include <Arduino.h>`.

### Nối hai biến trở

> **Trước khi nối dây**
>
> Ngắt nguồn. Nếu còn mạch nhiệt kế, tháo mạch ấy ra. Dùng hai biến trở tuyến tính 10 kΩ. Xác định đúng con chạy của mỗi biến trở để tránh nối tắt nguồn ở cuối hành trình. Chỉ dùng 3V3 và GND của board. Nếu chương trình cũ dùng một trong hai GPIO làm đầu ra, hãy nạp chương trình mới trước khi nối con chạy.
>
> **Với hai board S3**, mắc công tắc giữa 3V3 và đầu cấp nguồn chung Vs của hai biến trở. Gạt về OFF trước khi cấp nguồn, nhấn RESET hoặc nạp lại. Khi đã thấy các dòng số trên Serial Monitor, gạt sang ON. Cách mắc và lý do được minh họa ở Hình 07.22, [Chương 07, mục 07.5](../ESP32_Chapter_07/chapter_07.md).

Trên Classic và C3, nối Vs thẳng tới 3V3. Mỗi biến trở có một đầu ngoài nối Vs, đầu kia nối GND. Hai con chạy nối riêng tới **GPIO A** và **GPIO B**. Đây là tên gọi trong sách. Bảng ngay dưới hình cho biết số chân ứng với từng board.

API này chỉ nhận các chân thuộc **ADC1**. Hai núm dùng **hai kênh khác nhau** trên cùng bộ ADC1. Trên Classic, GPIO34 là kênh 6 và GPIO35 là kênh 7. Trong hình, `pins` là danh sách chân ta đưa vào, `data` là mảng kết quả ta nhận lại.

![Chọn lối vào bằng mảng pins và nhận lại hai phần tử theo đúng thứ tự](images/07_1-01-pair.svg)

*Hình 7.1.1 — Trên Classic, `pins[0]` là GPIO34 và `pins[1]` là GPIO35. Xoay núm thứ nhất, ta theo dõi `data[0]`. Xoay núm thứ hai, ta theo dõi `data[1]`.*

| Tham số của `analogContinuous()` | Giá trị | Ý nghĩa trong ví dụ |
|---|---|---|
| `pins` | `{34, 35}` | GPIO A rồi GPIO B trên Classic. Trên S3 dùng `{4, 5}`, trên C3 dùng `{0, 1}`. |
| `pins_count` | `2` | Số chân trong mảng `pins`. |
| `conversions_per_pin` | `128` | Số mẫu **mỗi chân** trong một nhóm, gọi là *frame*. |
| `sampling_freq_hz` | `20000` | Số lần chuyển đổi mỗi giây **cho cả hai chân cộng lại**. |
| `userFunc` | `nullptr` | Bỏ qua hàm thông báo khi đủ một nhóm. Chương trình chủ động lấy kết quả. |

**API hơi sida.** Muốn đo mỗi chân 10 000 lần một giây, ta phải tự nhân với số chân rồi truyền **20 000**. Thế còn 128 mẫu mỗi chân? Truyền nguyên **128**. Lần này Arduino nhân hộ.

Đây là bốn dòng khai báo trích từ chương trình ở mục 7.1.3. Ta chọn số mẫu và tốc độ của **một chân**. Dòng cuối tính tốc độ chung.

```cpp
constexpr uint32_t pinCount = 2;
constexpr uint32_t samplesPerPin = 128;
constexpr uint32_t ratePerPinHz = 10000;
constexpr uint32_t totalRateHz = ratePerPinHz * pinCount;
```

Hai tham số đứng cạnh nhau trong lời gọi `analogContinuous(pins, pinCount, samplesPerPin, totalRateHz, nullptr)`.

Trong `setup()`, hàm `startSampling()` dùng lời gọi trên để cấu hình. ADC chưa thu ở bước này. Khi `analogContinuousStart()` thành công, chương trình **đi tiếp ngay, không phải đợi đủ 128 mẫu**.

---

## 7.1.2. Đủ 128 mẫu mỗi chân rồi thì sao?

![Một frame gồm 128 cặp đo rồi ADC bắt đầu ngay frame tiếp theo](images/07_1-02-frames.svg)

*Hình 7.1.2 — Đi từ trái qua phải. Mỗi cặp gồm một lần đo GPIO A rồi một lần đo GPIO B. Ngay sau cặp thứ 128 là cặp đầu của frame kế tiếp.*

Đủ một frame, ngoại vi chuyển dữ liệu vào vùng nhớ chờ chương trình đến lấy, gọi là **bộ đệm**. ADC vẫn đo tiếp, kể cả khi chương trình đang bận in.

| Khoảng thời gian | Với tốc độ đã yêu cầu |
|---|---|
| Khoảng 12,8 ms | Đủ 128 mẫu GPIO A và 128 mẫu GPIO B. Tổng cộng 256 lượt, vừa một frame. |
| Một giây | Mỗi chân có 10 000 mẫu. Cứ gom 128 mẫu mỗi chân thành một frame, ta được khoảng 78 frame trọn vẹn. Các mẫu còn lại thuộc frame kế tiếp. |

**Đọc thành công một frame, ta nhận một mã trung bình cho mỗi chân.** Nếu lấy kịp, ta có khoảng 78 cặp số trung bình mỗi giây. Tốc độ 20 000 lượt/s là do ta chọn trong ví dụ này. Có thể chọn tốc độ khác trong giới hạn của chip.

Muốn biết một xung đến sớm hay muộn trong frame? Arduino chỉ trả kết quả trung bình của mỗi chân. Dù đọc đủ mọi frame, ta vẫn không biết đỉnh nằm ở mẫu thứ mấy bên trong frame ấy.

### Vậy chương trình chờ ở đâu?

Ta gọi hàm đọc lần đầu sau 3,2 ms. Frame đầu tiên còn đang thu. Hai hàng dưới đây là hai lần chạy riêng.

![Cùng gọi đọc ở 3,2 ms, timeout 0 trả false ngay và timeout 20 ms chờ đến 12,8 ms](images/07_1-03-timeout.svg)

*Hình 7.1.3 — Hàng trên, chương trình có thể làm việc khác ngay. Hàng dưới, chương trình đợi thêm khoảng 9,6 ms thì có dữ liệu. ADC vẫn thu như nhau ở cả hai hàng.*

| Lệnh đọc | Nếu bộ đệm còn trống |
|---|---|
| `analogContinuousRead(&data, 0)` | Trả `false` ngay, không chờ dữ liệu mới (*non-blocking*). |
| `analogContinuousRead(&data, 20)` | Có thể chặn luồng gọi (*blocking*) để chờ dữ liệu tối đa 20 ms. Có sớm thì lấy ngay. |

Khi đã có sẵn một frame, cả hai cách đều có thể lấy ngay. **20 ms chỉ giới hạn thời gian chờ dữ liệu.** Hàm còn cần thời gian tính trung bình và đổi sang mV. Chỉ dùng `data` khi nhận `true`. Giá trị `false` có thể do hết thời gian chờ hoặc do lỗi khác.

Đọc thành công, `data[0]` thuộc GPIO A, `data[1]` thuộc GPIO B. Trong mỗi phần tử, `avg_read_raw` là mã trung bình lấy phần nguyên, còn `avg_read_mvolts` là số mV đổi từ mã trung bình đó. Muốn giữ kết quả, chép các trường cần dùng trước khi đọc tiếp hoặc giải phóng ADC.

---

## 7.1.3. Đọc hai núm xoay và in mã trung bình

Chọn cấu hình board ở [Chương 02](../ESP32_Chapter_02/chapter_02.md). Chép trọn chương trình sau vào `src/main.cpp`. Chạy riêng ví dụ này để tránh trường hợp một lệnh đọc đơn đã chiếm ADC1.

Mở Serial Monitor ở 115200 baud. Xoay từng núm, cột mang tên GPIO tương ứng sẽ thay đổi. Chương trình chờ dữ liệu tối đa 20 ms mỗi lượt và chỉ in khoảng bốn dòng mỗi giây.

```cpp
#include <Arduino.h>

#if defined(CONFIG_IDF_TARGET_ESP32)
const uint8_t pins[] = {34, 35};
#elif defined(CONFIG_IDF_TARGET_ESP32S3)
const uint8_t pins[] = {4, 5};
#elif defined(CONFIG_IDF_TARGET_ESP32C3)
const uint8_t pins[] = {0, 1};
#endif

constexpr uint32_t pinCount = 2;
constexpr uint32_t samplesPerPin = 128;
constexpr uint32_t ratePerPinHz = 10000;
constexpr uint32_t totalRateHz = ratePerPinHz * pinCount;
constexpr uint32_t waitMs = 20;
constexpr uint32_t printMs = 250;

bool running = false;

bool startSampling() {
  if (!analogContinuous(pins, pinCount, samplesPerPin,
                        totalRateHz, nullptr)) {
    Serial.println("ADC init failed");
    return false;
  }
  if (analogContinuousStart()) return true;

  Serial.println("ADC start failed");
  if (!analogContinuousDeinit())
    Serial.println("ADC release failed");
  return false;
}

void showPair(const adc_continuous_result_t* data) {
  Serial.print("GPIO A=");
  Serial.print(data[0].avg_read_raw);
  Serial.print("  GPIO B=");
  Serial.println(data[1].avg_read_raw);
}

void readAndDisplay() {
  static uint32_t lastPrint = 0;
  adc_continuous_result_t* data = nullptr;
  bool ok = analogContinuousRead(&data, waitMs);

  // Đã đọc xong. Chỉ giới hạn nhịp in.
  uint32_t now = millis();
  if (now - lastPrint < printMs) return;
  lastPrint = now;

  if (ok) showPair(data);
  else Serial.println("No ADC result");
}

void setup() {
  Serial.begin(115200);
  running = startSampling();
}

void loop() {
  if (running) readAndDisplay();
  else delay(100);
}
```

### Vì sao chỉ thấy bốn dòng mỗi giây?

`analogContinuousRead()` nằm **trước** dòng kiểm tra thời gian. Đến lúc xét `now - lastPrint < printMs`, việc đọc của lượt này đã xong. Nếu chưa đủ 250 ms kể từ dòng vừa in, ta bỏ qua việc in và quay lại lấy nhóm mới.

Khác biệt sẽ lộ ra ngay nếu thay đoạn kiểm tra này bằng `delay(250)`. Trong lúc chương trình nghỉ, gần 20 nhóm mới có thể tới. Bộ đệm của cấu hình này chỉ có chỗ cho hai nhóm. Chương trình có thể mất dữ liệu.

---

## 7.1.4. Tạm dừng hay đổi cấu hình?

Trong Arduino-ESP32 3.3.12, khi cấu hình cũ còn tồn tại, gọi lại `analogContinuous()` sẽ trả `false`. Việc đổi số 128 thành 64 trong lần gọi thứ hai không thay thế cấu hình cũ.

| Việc cần làm | Thứ tự |
|---|---|
| Tạm dừng rồi tiếp tục với cấu hình cũ | `analogContinuousStop()` rồi `analogContinuousStart()`. |
| Đổi chân, tốc độ hoặc số mẫu mỗi nhóm | Nếu đang chạy thì gọi `analogContinuousStop()`. Sau đó gọi `analogContinuousDeinit()`, cấu hình lại bằng `analogContinuous(...)` rồi `analogContinuousStart()`. |
| Đã dừng, muốn đổi cấu hình | Bắt đầu từ `analogContinuousDeinit()`. Riêng `analogContinuousStop()` vẫn giữ cấu hình. |

Chỉ chuyển sang bước kế tiếp khi bước vừa rồi trả `true`. Nếu chỉ muốn đổi thông số cho lần nạp chương trình tiếp theo, sửa hằng số ở đầu ví dụ là đủ.

---

## 7.1.5. Ba cách sửa nhanh chương trình

Mỗi đoạn dưới đây dùng chương trình gốc ở mục 7.1.3 làm điểm xuất phát.

### Đọc mà không chờ

Thay **riêng hàm** `readAndDisplay()` bằng hàm dưới đây và bỏ khai báo `waitMs`. Đặt công việc khác của bạn ngay sau lời gọi `readAndDisplay()` trong `loop()`.

```cpp
void readAndDisplay() {
  static uint32_t lastPrint = 0;
  adc_continuous_result_t* data = nullptr;
  if (!analogContinuousRead(&data, 0)) return;

  uint32_t now = millis();
  // Vẫn lấy từng frame, chỉ hạn chế số dòng in.
  if (now - lastPrint < printMs) return;
  lastPrint = now;
  showPair(data);
}
```

Lúc bộ đệm trống, hàm trở về ngay. Hỏi liên tục khi chưa có dữ liệu vẫn tốn thời gian CPU và có thể sinh nhiều thông báo nếu bật log lỗi của core. Nếu không có việc khác để làm, dùng bản chờ 20 ms ở trên. Không gọi cả hai bản để đọc cùng một frame. Lượt đọc thành công đã lấy dữ liệu ra khỏi bộ đệm.

### In mV

Muốn hiển thị mV, thay riêng hàm `showPair()` bằng hàm sau.

```cpp
void showPair(const adc_continuous_result_t* data) {
  Serial.print("GPIO A=");
  Serial.print(data[0].avg_read_mvolts);
  Serial.print(" mV  GPIO B=");
  Serial.print(data[1].avg_read_mvolts);
  Serial.println(" mV");
}
```

Core lấy trung bình mã rồi mới đổi sang mV. Nếu đường hiệu chuẩn cong, kết quả có thể khác đôi chút so với đổi từng mẫu sang mV rồi mới lấy trung bình.

### Dừng sau 30 giây

Chương trình gốc chạy liên tục. Muốn kết thúc một phiên, thay từ `void setup()` tới hết tệp của ví dụ gốc bằng đoạn dưới. `started` ghi mốc bắt đầu sau khi khởi động thành công. Chương trình kiểm tra hạn giữa các lượt đọc, nên có thể dừng muộn thêm một lượt đang chờ hoặc đang in.

```cpp
uint32_t started;

void stopSampling() {
  running = false;
  if (!analogContinuousStop()) {
    Serial.println("ADC stop failed");
    return;
  }
  if (!analogContinuousDeinit()) {
    Serial.println("ADC release failed");
    return;
  }
  Serial.println("Done");
}

void setup() {
  Serial.begin(115200);
  running = startSampling();
  if (running) started = millis();
}

void loop() {
  if (!running) {
    delay(100);
    return;
  }
  if (millis() - started >= 30000) {
    stopSampling();
    return;
  }
  readAndDisplay();
}
```

`analogContinuousStop()` trả `true` khi đã dừng thu. Lúc đó có thể giữ cấu hình để bắt đầu lại. Ở đây ta dùng xong nên gọi tiếp `analogContinuousDeinit()` để giải phóng. Chỉ khi cả hai bước thành công mới in `Done`. Nếu dừng thất bại, chương trình ngừng yêu cầu đọc nhưng chưa thể kết luận phần cứng đã ngừng thu.

---

## 7.1.6. Tra cứu nhanh

| Cần làm gì? | Lời gọi | Khi chạy đến dòng tiếp theo |
|---|---|---|
| Cấu hình hai kênh ADC1 | `analogContinuous(...)` · 7.1.1 | Nếu thành công, đã có cấu hình. ADC chưa thu. |
| Bắt đầu hoặc tiếp tục | `analogContinuousStart()` | Nếu thành công, ADC đang thu. Không cần đợi đủ frame đầu. |
| Lấy kết quả sẵn có | `analogContinuousRead(&data, 0)` | Không chờ dữ liệu mới. Khi bộ đệm trống, hàm trả `false`. |
| Cho phép chờ | `analogContinuousRead(&data, 20)` | Có frame thì lấy ngay. Nếu chưa có, chờ dữ liệu tối đa 20 ms. |
| Tạm dừng | `analogContinuousStop()` | Nếu thành công, đã ngừng thu và vẫn giữ cấu hình. |
| Giải phóng | `analogContinuousDeinit()` | Nếu thành công, có thể cấu hình lại. Mảng kết quả cũ hết hiệu lực. |

Kiểm tra giá trị `bool` sau mỗi lời gọi. Chỉ dùng `data` khi hàm đọc trả `true`.

| Hiện tượng | Kiểm tra trước |
|---|---|
| `ADC init failed` | Hai chân có thuộc ADC1 không? Đã dùng ADC1 để đọc đơn hoặc gọi cấu hình hai lần chưa? Xem mục 7.1.4. |
| `No ADC result` | Hàm đọc trả `false`. Đối chiếu thời gian thu một frame với thời gian chờ ở mục 7.1.2. Hết thời gian chờ chỉ là một khả năng. |
| Chỉ thấy khoảng bốn dòng mỗi giây | `printMs` giới hạn nhịp in. Muốn đổi nhịp đo mỗi chân, xem `ratePerPinHz` ở mục 7.1.1. |
| Mất dữ liệu khi bận in | Kiểm tra khoảng nghỉ giữa hai lần đọc. Bộ đệm ở mục 7.1.3 chỉ chứa được hai frame. |
| Không thấy một xung ngắn | Kiểm tra nhịp lấy mẫu trên từng chân và ảnh hưởng của việc lấy trung bình trong mỗi frame. |
