# Chương 07 — Ghi chú biên tập

Chương gồm chín mục theo [đặc tả v1.7](../book_style_spec_v1.7.md). Phần đo liên tục được tách thành [Chương 7.1](../ESP32_Chapter_07_1/chapter_07_1.md) theo [đề cương Volume I](../ESP32_Handbook_Volume_I_Outline.md). Giữ nguyên [khóa môi trường](../development_environment_lock.md).

## Các quyết định đã áp dụng

| Vị trí | Điều cần kiểm tra khi đọc lại |
|---|---|
| 07.1–07.2 | Từ đầu in đến điện áp. Phân biệt số mã, độ rộng của một bước trên thước lý tưởng và vị trí thật của núm. Mạch lấy mẫu và giữ ở Hình 07.6 được dùng lại ở 07.8. |
| 07.3 | Giới thiệu Uno R3 trước khi chọn thang. Câu so sánh chỉ áp dụng cho việc đo từ GND tới hết nguồn board. Tách giới hạn vùng đo và độ rộng không đều của bước mã. Mỗi chip có một đồ thị với bốn thang. Giữ nguyên tọa độ khi các đường trùng nhau. |
| 07.4 | Phân biệt biến thang chung trong phần mềm, thang phần cứng từng kênh và hiệu chuẩn theo bộ ADC. Đặt cảnh báo ngay sau thứ tự gọi hàm. Bốn cấu hình dùng GPIO34/35 trên Classic, GPIO4/5 trên hai S3 và GPIO0/1 trên C3. |
| 07.5 | Ví dụ 1 đọc mV, Ví dụ 2 so với hai vạch. Phân biệt mất thông tin do bão hòa và do chương trình chỉ in ba trạng thái. Mạch 4,7 kΩ dành riêng cho núm xoay C3. |
| 07.6 | Ví dụ 3 tính nhiệt độ từ đúng một mẫu. Điều kiện trước khi chia và lấy logarit vẫn cần thiết. |
| 07.7 | Đọc lần lượt hai chân, mỗi chân một mẫu. Phân biệt điện áp ở chân và độ lệch so với tâm. |
| 07.8 | Hình 07.39 xét hai nguồn DC đứng yên. Hình 07.41 so sánh hai phương pháp cùng độ dài bốn mẫu. Ví dụ 4 thống kê tám mẫu. Tách làm mượt, chống đổi trạng thái sát vạch, kiểm tra từng mẫu của nhiệt kế và vùng chết một trục. Các bản thay thế đều xuất phát từ ví dụ gốc. |
| 07.9 | Sáu mục, bảng năm hàm và bảng chín nhu cầu. Nhắc lại lý do bỏ qua mã thô trong các ứng dụng của chương. |

**Riêng hai board S3.** Công tắc ở nhánh 3V3 → Vs dùng được cho mạch một núm, hai núm và NTC khi nhánh xuống GND nguyên vẹn. Cách xoay về đầu GND chỉ dành cho biến trở. Cả hai cách đều giả thiết người dùng kiểm soát từng lần khởi động. Thiết bị tự khởi động lại cần kiểm soát nguồn tự động. Không coi việc trì hoãn đọc trong firmware là cách thay đổi điện áp đã có trên chân lúc reset.

## Bản thảo và tài nguyên

[Bản thảo](chapter_07.md) có 41 SVG và 4 ảnh. Các hình 07.12–07.14 cho phép tra bốn thang trên cùng một hệ trục cho mỗi dòng chip. Kết quả trả về trên đồ thị bão hòa là của `analogReadMilliVolts(pinA)`. Nguồn và quy ước dựng hình ở [sources.md](sources.md).

Bảng ở mục 07.3 có bốn lựa chọn để chép vào `setup()`. Chín khối C++ gồm bốn chương trình độc lập và năm đoạn thay thế. Tất cả phép đo trong code đều dùng `analogReadMilliVolts()`. Các ứng dụng ban đầu đọc một mẫu mV mỗi lần trước khi thêm kỹ thuật lọc ở 07.8.
