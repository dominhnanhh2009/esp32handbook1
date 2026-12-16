# ESP32 Handbook — Book Style Specification v1.5

**Trạng thái:** Bản đặc tả phong cách dựa trên mô tả trực tiếp của tác giả, cập nhật sau khi tác giả đọc thử và đánh giá tích cực chương GPIO Digital. Phiên bản v1.3 bổ sung chính sách cảnh báo và disclaimer sau khi duyệt Chương 02 (13/12/2026). Phiên bản v1.4 xác định kiến thức đầu vào của độc giả và nguyên tắc giới hạn phạm vi, độ dài chương (14/12/2026). Phiên bản v1.5 chốt phạm vi ba API của Chương 06, phân biệt nội dung đã dạy với nội dung dẫn sang chương sau và quy định cách đặt cảnh báo trước thao tác có thể làm hỏng phần cứng (16/12/2026). Dùng làm chuẩn cho AI biên soạn và tiếp tục hiệu chỉnh qua từng chương.
**Đối tượng sử dụng:** Codex/AI biên soạn, AI phản biện, tác giả/tổng biên tập.  
**Ngôn ngữ sách:** Tiếng Việt tự nhiên, giữ thuật ngữ tiếng Anh cần thiết và tên API nguyên bản.

## 1. Tinh thần cuốn sách

Viết một **handbook kỹ thuật có mạch dẫn dắt như một câu chuyện về công nghệ** (narrative-driven illustrated technical handbook; narrative technical writing, problem-driven exposition), không phải tài liệu API được dán vào PDF, cũng không phải truyện hư cấu để minh họa bài tập.

Người đọc phải thấy vì sao một công nghệ cần tồn tại, nó giải quyết bài toán gì, hoạt động ra sao, dùng nó trên ESP32 bằng phần cứng và API nào, và có thể tự ứng dụng nó vào tình huống khác. Đọc tuần tự thì học được; mở ngẫu nhiên đúng chương thì vẫn tra cứu được. Không phải thuộc hàng loạt API trước khi hiểu vấn đề.

Sách phục vụ người đọc bản in, không phục vụ quy trình nội bộ của AI hay repository. Các ví dụ, sơ đồ, cấu hình cần thiết để hiểu và thực hiện phải nằm trong sách. Link đến repo hoặc nguồn ngoài chỉ là bổ sung, không phải điều kiện để dùng nội dung cốt lõi.

**Simple API, deep understanding.** Không đánh giá độ sâu của một chương bằng số lượng API, độ phức tạp của code hay mức độ tiếp cận phần cứng cấp thấp. Một chương chỉ sử dụng vài API vẫn có thể có chiều sâu lớn nếu giúp người đọc hiểu bản chất công nghệ, khám phá những cách kết hợp API và tự thiết kế ứng dụng mới. Chiều sâu đến từ cơ chế, cách sử dụng, thiết kế hệ thống và các tình huống thực tế, không phải từ việc liệt kê thêm hàm.

### 1.1. Đối tượng độc giả và phạm vi giải thích

Cuốn sách hướng đến người đọc đã có nền tảng lập trình C++, nhưng không nhất thiết đã biết Arduino API, ESP32, hệ thống nhúng, vi điều khiển hoặc điện tử. Giả định người đọc có khả năng sử dụng IDE và terminal ở mức thông thường.

- Không dạy lại cú pháp, biến, kiểu dữ liệu, vòng lặp, hàm, con trỏ, tham chiếu, class và các kiến thức C++ phổ thông; không dành nội dung cho cách khắc phục lỗi lập trình C++ cơ bản. Chỉ giải thích lại đặc điểm của C/C++ khi chúng có ý nghĩa kỹ thuật đối với chủ đề ESP32 hoặc hệ thống nhúng, chẳng hạn `volatile`, alignment, lifetime, atomicity và concurrency.
- Hướng dẫn cài đặt và thao tác với công cụ phát triển ở mức ngắn gọn, thực dụng. Chỉ đi sâu khi có đặc thù của ESP32, PlatformIO, framework, board hoặc quy trình phát triển firmware mà người đọc cần biết. Phân biệt lỗi đặc thù của môi trường phát triển và phần cứng với lỗi lập trình C++ phổ thông.
- Dành chiều sâu cho cơ chế phần cứng, kiến trúc hệ thống, API, đặc thù firmware, kỹ thuật thiết kế và ứng dụng thực tế trên ESP32. Không giả định người đọc đã biết những kiến thức này chỉ vì họ đã biết C++.
- Không đặt độ dài, số trang hoặc số mục tối thiểu cho một chương. Một chương hướng dẫn thao tác có thể rất ngắn nếu đã đủ để người đọc thực hiện được; không kéo dài nội dung chỉ để đạt độ dài tương đương các chương chuyên sâu hoặc để hoàn thành mạch kể chuyện ở mục 3. Nếu kiến thức đã được giải thích đầy đủ ở chương khác, ưu tiên tham chiếu đúng mục và chỉ bổ sung phần mới, đồng thời giữ đủ thông tin cần thiết để thực hiện ví dụ và tra cứu theo tinh thần mục 1.

## 2. Hình thức và trải nghiệm đọc

- Hướng tới cảm giác sách bỏ túi khổ A6: gọn, gần gũi, dễ cầm đọc. Điều này là định hướng thị giác, chưa khóa kích thước vật lý; giấy in thực tế có thể là A4. Nếu dàn trang A6 để in nhiều trang trên A4 thì phải kiểm tra khả năng đọc ở kích thước thật.
- Ưu tiên **một cột** cho văn xuôi, sơ đồ và code. Chỉ dùng bố cục khác khi bảng hoặc nội dung tra cứu thực sự hưởng lợi; một cột là mặc định đang được thử nghiệm, không phải quy tắc bất biến.
- Code phải là code block rõ ràng, có font monospace dễ đọc khi in, phân biệt với văn xuôi. Không bắt buộc một kiểu nền hay màu cụ thể trước khi duyệt trang mẫu.
- Bố cục phải cho người đọc theo dõi được mạch suy nghĩ. Không đưa disclaimer về quá trình biên tập hoặc trạng thái kiểm thử vào nội dung sách. Chỉ giữ cảnh báo và lưu ý có giá trị sử dụng hoặc kiến thức theo mục 7.3; tránh các hộp cảnh báo, bảng và danh sách xuất hiện dày đặc chỉ vì template yêu cầu.
- Chú thích hình, số mục, tham chiếu trang, mục lục và chỉ mục có ích cho sách giấy. Không nhắc đến file nội bộ, build pipeline hay hướng dẫn dùng repo trong nội dung chính nếu người đọc không cần.
- Kiểm tra code không bị cắt ở lề, không giảm cỡ chữ đến mức khó đọc; ưu tiên dòng ngắn, cách xuống dòng hợp lệ và phân đoạn có nghĩa. Không ép ảnh/code vào trang làm hỏng luồng đọc.

## 3. Mạch kể chuyện kỹ thuật

Một chương thường đi theo tiến trình dưới đây. Đây là **mạch tư duy**, không phải template cứng bắt buộc tất cả chương có cùng số mục, độ dài hoặc tiêu đề.

1. **Mở bằng bối cảnh và nhu cầu.** Bài toán xuất hiện vì sao? Trước đó làm thế nào? Giải pháp đang giới thiệu mang lại điều gì? Nếu phù hợp, dùng bối cảnh lịch sử, ảnh tư liệu hoặc minh họa retro phong cách công nghệ thế kỷ XX. Lịch sử không bắt buộc ở mọi chương.
2. **Dẫn đến ý tưởng cốt lõi.** Trình bày cơ chế tối thiểu cần biết, mô hình hệ thống và từ khóa quan trọng; so sánh với lựa chọn liên quan khi hữu ích. Đưa hình vào ngay vị trí cần hình. Không mở rộng thành giáo trình độc lập về giao thức hoặc vi điện tử nếu không phục vụ ESP32.
3. **Chuyển sang phần cứng thực tế.** Sơ đồ nối dây, vai trò chân, cấu hình phổ biến theo dòng chip và board, các giới hạn thật sự cần chú ý. Dẫn người đọc đến pin map và phần cấu hình phù hợp trong sách. Đề xuất lựa chọn mặc định phổ biến trong tài liệu và cộng đồng cho từng board.
4. **Ánh xạ cơ chế sang API.** Giới thiệu các hàm đúng lúc câu chuyện kỹ thuật cần chúng. Nêu đối tượng, thư viện/header, chữ ký hoặc tham số có ích, giá trị trả về, trạng thái và luồng gọi. Giải thích mối liên hệ với hoạt động phần cứng thực tế, không gán một hàm cho một tín hiệu bus nếu không đúng.
5. **Ví dụ tối thiểu nhưng sử dụng được.** Trước code nói rõ thiết lập và mục tiêu. Trong code có comment phân đoạn để người đọc nhận ra phần setup, gửi/nhận, xử lý lỗi, v.v. Sau code nói rõ kết quả mong đợi và vì sao. Khi cần hai ESP32 thì in chương trình của cả hai, kèm cấu hình và sơ đồ đủ để thực hiện.
6. **Ví dụ có ý nghĩa hơn.** Có thể dựng một module giả tưởng với giao diện và đặc tả rõ ràng, rồi triển khai một phần của module trên ESP32 để người đọc hiểu thiết bị thật hoạt động ở cấp giao thức. Sau đó cho ESP32 điều khiển module bằng các hàm đã học. Chỉ ra hành vi khi dữ liệu hợp lệ, sai định dạng, sai địa chỉ, lỗi giao tiếp hoặc các edge case có ý nghĩa. Phân biệt rõ mô hình giả tưởng với thiết bị có thật.
7. **Chốt kiến thức.** Tổng kết ngắn các khái niệm, keyword, hàm, thứ tự thao tác và lỗi thiết yếu để tra cứu nhanh. Phần tra cứu nhanh chỉ liệt kê những thao tác và API đã được giải thích đủ để người đọc tự dùng. Khái niệm chỉ được nhắc để dẫn sang chương sau không đưa vào bảng API hoặc danh sách từ khóa đã học. Không kể lại toàn bộ chương.
8. **Mở rộng và liên hệ.** Nếu có giá trị, nêu biến thể nâng cao, tiêu chuẩn kế tiếp hoặc những ứng dụng có thật. Khuyến khích tìm trên mạng một ứng dụng hoặc câu chuyện kỹ thuật có thật, ưu tiên thiết bị hay sản phẩm cụ thể của một hãng. Dùng nó để khép lại mạch kể chuyện một cách tự nhiên. Không bắt buộc phần mở rộng hoặc mục chuyện bên lề ở mọi chương.

## 4. Giọng văn và hài hước

- Tự nhiên, thông minh, có chất kỹ sư, hơi dí dỏm khi đúng chỗ. Dẫn dắt bằng logic kỹ thuật: nhu cầu → giải pháp → cách vận hành → cách dùng.
- Không dựng nhân vật An/Bình hoặc các câu chuyện giả tạo kiểu đề thi lập trình/IOI. Không dùng dẫn nhập sáo rỗng kiểu AI, lời động viên lặp lại hay meme/brainrot.
- Hài hước nhẹ có cơ sở kỹ thuật được khuyến khích. Ví dụ trên hình bus I²C có thể thêm một ESP32 với nhãn "spy" để gợi ý thiết bị quan sát thụ động.
- Phân biệt câu đùa trong lúc tác giả phác thảo ý tưởng với giọng hài hước có chủ đích trong sách. Khi tác giả gợi ý một câu chuyện ứng dụng, hãy phát triển thành ví dụ thực tế thú vị thay vì sao chép câu đùa trong bản nháp.
- Có thể liên hệ/cà khịa nhẹ giữa các chương khi dựa trên khác biệt có thật, chẳng hạn SPI có thể truyền full-duplex trên các dây dữ liệu riêng, trong khi SDA của I²C dùng chung cho hai chiều theo lượt. Không biến so sánh thành nhận định rằng một giao thức luôn tốt hơn giao thức khác.

## 5. Hình ảnh là một phần của bản sắc cuốn sách

Hình không chỉ để minh họa mà còn tạo không khí (vibe). Không coi ảnh là phần trang trí có thể bỏ hết để tiết kiệm trang.

- **Ảnh bối cảnh:** ảnh tư liệu, ảnh thiết bị thực tế, hoặc minh họa retro có chủ đích — bảng mạch, thiết bị điện tử, phòng kỹ thuật, máy tính đời cũ. Có thể dùng hình nhân vật lịch sử liên quan hoặc minh họa phong cách cổ điển để tạo không khí; ưu tiên hình phù hợp với mạch kể chuyện.
- **Hình kỹ thuật:** sơ đồ mạch, topology, waveform/timing, luồng transaction, kiến trúc hệ thống, sơ đồ khối, pinout, thumbnail module thật hoặc minh họa rõ ràng. Các nhãn nên đủ ngắn và đọc được trên bản in.
- **Vị trí:** hình xuất hiện gần đoạn văn đang cần nó; ảnh đầu chương nên tạo bối cảnh thay vì chỉ minh họa cho tên chương.
- **Kiểm định:** không để AI vẽ sai chân, nối sai dây, đặt sai hướng tín hiệu hoặc bịa hình sản phẩm. Sơ đồ kỹ thuật phải được kiểm tra riêng với ảnh tạo vibe. Kiểm tra khả năng đọc khi in, kể cả khi in trắng đen.
- Không buộc mỗi chương phải có cùng số lượng hoặc loại hình. Chọn hình theo ý nghĩa của nội dung.
- Lưu hình ảnh và sơ đồ được sử dụng trong bản thảo dưới dạng tài nguyên cục bộ, ưu tiên SVG cho sơ đồ kỹ thuật và PNG/JPEG cho ảnh raster khi phù hợp. Markdown tham chiếu ảnh bằng đường dẫn tương đối; tài nguyên phải đi cùng bản thảo để có thể xem và dựng sách không cần Internet. Không dùng URL ảnh bên ngoài làm điều kiện để hiển thị nội dung cốt lõi. Phân biệt hình đã dựng với vị trí dự kiến chèn hình; không coi một chú thích hình là hình đã hoàn thành.

## 6. Mẫu định hướng (golden outline): chương I²C

Đây là ví dụ chủ đạo để hiểu phong cách mong muốn, không phải chương hoàn chỉnh hoặc template bắt buộc.

### 6.1. Mở chuyện: các mạch cần giao tiếp với nhau

[Ảnh tư liệu hoặc minh họa retro về những thiết bị/mạch tích hợp trao đổi thông tin]

Nêu nhu cầu nối nhiều IC trên cùng một thiết bị mà không cần quá nhiều dây. Dẫn vào I²C do Philips phát triển vào đầu thập niên 1980. So sánh ngắn với SPI và UART: I²C tiết kiệm đường tín hiệu và có địa chỉ trên bus; SPI thường có tốc độ cao hơn và có thể truyền hai chiều đồng thời với MOSI/MISO riêng; UART thông thường là giao tiếp nối tiếp không đồng hồ dùng chung.

### 6.2. Bus I²C nhìn như thế nào?

[Hình open-drain và pull-up] [Hình waveform/sampling tối giản]

- Hai đường SCL và SDA thường dùng ngõ ra open-drain/open-collector với pull-up; thiết bị kéo đường xuống LOW hoặc nhả đường, không chủ động ép HIGH theo kiểu push-pull thông thường. Mỗi đường có pull-up phù hợp cho toàn bus; nhiều module có sẵn pull-up thì phải xét điện trở tương đương.
- SCL là đường đồng hồ; SDA là đường dữ liệu hai chiều dùng chung. **HALF-DUPLEX** là keyword quan trọng: hai hướng truyền dữ liệu dùng cùng SDA theo lượt, không thể truyền hai luồng payload độc lập ngược chiều đồng thời như SPI full-duplex thông thường. ACK/NACK cũng được truyền trên SDA theo quy tắc đổi bên điều khiển đường dây. Nêu rõ đây là cách mô tả tính chất truyền dữ liệu, không phải tên một mode cấu hình riêng của I²C.
- [Hình một controller/master và nhiều target/slave, mỗi target có địa chỉ; thumbnail OLED/cảm biến/EEPROM; có thể thêm nhãn "spy" cho một thiết bị quan sát thụ động nếu phù hợp.] Giới thiệu từ vựng controller/target (master/slave trong tài liệu cũ), bus, địa chỉ, và vai trò các đường tín hiệu.
- Nói vừa đủ về cách lấy mẫu dữ liệu, điều kiện START/STOP, bit dữ liệu ổn định khi SCL HIGH (trừ điều kiện START/STOP), và bên truyền/nhận. Không đi sâu timing điện chi tiết nếu chưa cần.

### 6.3. Một cuộc trao đổi xảy ra ra sao?

[Hình luồng transaction: START → address + R/W → ACK/NACK → data byte(s) + ACK/NACK → STOP hoặc repeated START]

Giải thích theo dòng hoạt động gần giống cách người học hình dung một giao thức/socket: gửi địa chỉ cho đúng thiết bị, xác định hướng, truyền các byte và phản hồi, kết thúc hoặc chuyển sang đọc. Đây chỉ là phép liên hệ tư duy, không khẳng định I²C có socket hoặc kết nối như TCP.

Phân biệt địa chỉ 7 bit với byte address+R/W trên bus; giải thích ACK là phản hồi ở bit thứ chín, bên nhận điều khiển SDA; khi đọc, controller ACK các byte cần đọc tiếp và thường NACK byte cuối. Không diễn giải ACK thành cơ chế đảm bảo toàn bộ dữ liệu hay giá trị ứng dụng đã đúng.

### 6.4. Hardware setup trên ESP32

[Sơ đồ hai bus rail SDA/SCL, mỗi rail có pull-up lên nguồn logic phù hợp, các thiết bị nối song song vào đúng rail; chung GND]

Lựa chọn chân SDA/SCL dựa trên board cụ thể (ESP32 classic, S3, C3...), sơ đồ chân, Arduino core/board variant đang sử dụng, khả năng GPIO và phần cứng khác trên board. Nêu các lựa chọn phổ biến trong tài liệu/cộng đồng và giải thích cách chọn chân khác khi phù hợp. Cảnh báo đúng chỗ về điện áp logic 3.3 V, pull-up và những chân bị phần cứng chiếm dụng. Dẫn tới pin map và mục cấu hình PlatformIO của đúng board. Không tự đặt con số chân cho mọi board cùng một họ chip.

### 6.5. Arduino/Wire biến transaction thành các hàm

[Hình ánh xạ từng đoạn code sang transaction vật lý]

Giới thiệu `#include <Wire.h>`, đối tượng `Wire`, và cách Arduino-ESP32 cung cấp các API quen thuộc. Không gọi nhầm đây là chức năng của `Arduino.h` thay vì thư viện Wire.

Giới thiệu hàm theo trình tự cần sử dụng: `Wire.begin(...)` để khởi tạo, `Wire.beginTransmission(address)` để chuẩn bị địa chỉ đích và bộ đệm, `Wire.write(...)` để đưa dữ liệu vào bộ đệm, `Wire.endTransmission(...)` để thực hiện truyền và trả trạng thái; `Wire.requestFrom(...)`, `Wire.available()`, `Wire.read()` cho luồng nhận. **`beginTransmission()` không đồng nghĩa START hoặc ACK đã xuất hiện trên bus**; transaction vật lý được thực hiện ở thao tác truyền phù hợp. Giải thích repeated START, trạng thái lỗi, overload và hành vi target mode phù hợp với phiên bản Arduino-ESP32 và board đang dùng.

### 6.6. Ví dụ: hai ESP32 giao tiếp

[Sơ đồ ESP32 A và B, địa chỉ đích, nguồn logic, dây]

In cả hai code block, chú thích các phần chức năng, cấu hình tối thiểu, nối dây, cách chạy và kết quả mong đợi. Có thể dùng A gửi giá trị, B phản hồi hoặc ghi nhận; ví dụ phải phù hợp với khả năng I²C target của dòng chip/core lựa chọn.

### 6.7. Ví dụ nâng cấp: module OLED giả tưởng

Xây dựng một thiết bị giả tưởng với một tập lệnh nhỏ được công bố ngay trong ví dụ (địa chỉ, command, dữ liệu, hành vi và điều kiện lỗi). Có thể minh họa module được triển khai bằng ESP32 ở vai trò target, rồi trình bày code ESP32 controller điều khiển theo spec. Đây là spec đơn giản của một module OLED giả tưởng, dùng để hiểu cách một thiết bị giao tiếp qua I²C.

Người đọc phải thấy vì sao thư viện của một module cuối cùng cũng chuyển yêu cầu của họ thành các transaction I²C. Cho ví dụ các lệnh khác nhau, trường hợp hợp lệ/không hợp lệ, kết quả dự kiến và lỗi thực tế đáng biết.

### 6.8. Tổng kết và mở rộng

- Keyword: bus, controller/target, address, SDA/SCL, open-drain, pull-up, **half-duplex**, START/STOP, ACK/NACK, transaction.
- Chuỗi hàm khởi tạo, gửi và nhận; cách kiểm tra kết quả. Tổng kết cô đọng có thể tra cứu khi mở sách.
- Mở rộng khi phù hợp: multi-controller, arbitration, clock stretching, repeated START, tốc độ và tải bus. Giới thiệu **MIPI I3C** như một tiêu chuẩn phát triển tiếp nối, có khả năng tương thích với nhiều thiết bị I²C cũ trong điều kiện phù hợp.
### 6.9. Chuyện thật — I²C trong thiết bị điện tử

Ý tưởng của tác giả: Nokia đã dùng I²C để giao tiếp với các module trong điện thoại, chẳng hạn giữa SoC và camera, bàn phím, màn hình hoặc phần điều khiển âm thanh.

**Khuyến khích AI tìm một ví dụ thực tế trên mạng** từ Nokia hoặc một hãng điện tử khác. Chọn một sản phẩm, hệ thống hoặc sơ đồ mạch cụ thể có sử dụng I²C, rồi kể ngắn gọn nó được dùng ở đâu, giao tiếp với linh kiện nào và giải quyết việc gì. Có thể lấy ảnh thiết bị, sơ đồ khối hoặc ảnh bo mạch để tạo vibe. Nếu có cả đường cấu hình/điều khiển và đường truyền dữ liệu chính, đây cũng là một chi tiết thú vị để giải thích.

Nokia là gợi ý tìm kiếm của tác giả, không phải giới hạn về hãng hay sản phẩm. Điều quan trọng là có một câu chuyện ứng dụng thật để người đọc thấy những thứ vừa học đang tồn tại trong thiết bị ngoài đời. Không biến đoạn này thành một chuỗi disclaimer hoặc báo cáo quá trình tìm kiếm.

### 6.10. Liên hệ với chương khác
- Ở chương SPI, tham chiếu trở lại phần half-duplex của SDA để so sánh với các đường MOSI/MISO truyền đồng thời trong SPI thông thường. Lưu ý SPI cũng có các biến thể half-duplex (chẳng hạn dùng chung một đường data), không đánh đồng mọi mode SPI.

## 7. Tiêu chuẩn cho ví dụ và cấu hình

### 7.1. Phạm vi framework và API

- Arduino-ESP32 là framework chính của cuốn sách; PlatformIO là môi trường phát triển được sử dụng. Ưu tiên API công khai của Arduino và các thư viện Arduino-ESP32 phù hợp với chủ đề. Dùng đúng header/thư viện cung cấp API.
- Không tự mở rộng sang ESP-IDF, FreeRTOS API cấp thấp, HAL, LL hay lập trình trực tiếp thanh ghi chỉ để tăng độ sâu hoặc số lượng hàm. Có thể giải thích kiến trúc phần cứng và cơ chế bên dưới API khi điều đó giúp người đọc hiểu công nghệ.
- Chỉ giới thiệu API cấp thấp khi chủ đề có nhu cầu thực tế mà Arduino API không đáp ứng được, hoặc khi tác giả chủ động yêu cầu. Nếu cần mở rộng phạm vi chương, nêu rõ lý do và xin quyết định trước khi đưa nội dung ngoài phạm vi vào bản chính.
- Chọn một tập API cốt lõi đủ để giải quyết bài toán của chương. Chương 06 dùng ba API GPIO trong `Arduino.h` là `pinMode()`, `digitalWrite()` và `digitalRead()`. Phần polling chỉ giới thiệu ngắt như một cách phát hiện sự kiện. Cách đăng ký, xử lý và gỡ ngắt thuộc Chương 11. Có thể dùng `millis()`, `delay()` và Serial để ví dụ chạy độc lập.
- Số lượng API của mỗi chương phụ thuộc vào chủ đề, nhu cầu của người đọc và phạm vi đã được tác giả duyệt.

### 7.2. Cấu hình board và PlatformIO

- Tập trung pin map, cấu hình `platformio.ini` và các thiết lập riêng của từng development board tại phần đầu sách. Người đọc chọn đúng mục tương ứng với board của mình trước khi thực hiện các ví dụ.
- Các chương sau mặc định người đọc đã thiết lập môi trường theo phần đầu sách. Không lặp lại `platformio.ini` hay toàn bộ cấu hình board chỉ vì một ví dụ sử dụng ESP32. Tham chiếu trực tiếp đến mục tương ứng ở phần đầu sách.
- Chỉ trình bày phần cấu hình bổ sung hoặc thay đổi khi chủ đề thực sự yêu cầu (chẳng hạn thư viện hoặc một tùy chọn build riêng); nêu rõ vị trí và cách áp dụng thay đổi vào cấu hình gốc.
- Các chân dùng riêng cho thí nghiệm, sơ đồ nối dây, linh kiện, điều kiện chạy và code cần thiết vẫn phải xuất hiện trong chương. Không dựa vào file header hay helper nội bộ mà sách không cung cấp. Người đọc không cần truy cập repository để thực hiện nội dung cốt lõi.
- Nêu phần cứng giả định, phạm vi board, version API khi chúng ảnh hưởng đến kết quả. Phân biệt chip, module, dev board, board variant và mặc định của framework.
- Tập trung giải thích cơ chế thực sự có ích. Cảnh báo an toàn hoặc ràng buộc quan trọng đặt ngay nơi người đọc cần, không xóa cảnh báo thiết yếu chỉ để tăng mật độ chữ.

### 7.3. Cảnh báo và disclaimer phục vụ người đọc

**Sách là handbook kỹ thuật dành cho người đọc bản in, không phải báo cáo kiểm định hay nhật ký làm việc của AI.** Mọi cảnh báo, lưu ý hoặc điều kiện kèm theo phải có giá trị kiến thức hoặc giúp người đọc đưa ra quyết định kỹ thuật đúng.

- Không chèn vào bản sách các thông báo về trạng thái kiểm thử hoặc biên tập như code chưa được build, chưa thử trên phần cứng thật, chưa kiểm chứng bằng phép đo, hoặc một kết nối mới được xác định qua ảnh PCB hay schematic tham chiếu. Trao đổi những thông tin này với tác giả trong chat khi bàn giao; không lặp lại chúng trong văn xuôi, bảng, chú thích hình hay hộp cảnh báo dành cho độc giả.
- Không vì bỏ disclaimer mà giảm tiêu chuẩn kiểm chứng. Đối chiếu nguồn, rà soát code, kiểm tra build và thử nghiệm khi có điều kiện. Không tuyên bố hoặc ngụ ý đã thực hiện phép đo, build hay thử nghiệm nếu chưa làm. Nếu một điểm chưa xác minh có khả năng ảnh hưởng đến độ đúng, an toàn hoặc khả năng thực hành, báo tác giả để xử lý trước khi xuất bản; không biến giả định chưa đủ căn cứ thành sự thật.
- Giữ các lưu ý mang lại kiến thức: khác biệt giữa chip, module và các biến thể board; chân hoặc ngoại vi không có sẵn; xung đột GPIO với USB, Flash, PSRAM hoặc linh kiện trên PCB; khác biệt API, cấu hình và hành vi thực tế có ảnh hưởng đến ví dụ.
- Giữ các cảnh báo cần thiết về phần cứng: giới hạn điện áp và dòng điện, cách cấp nguồn, nối dây, strapping pin, trạng thái khởi động và những điều kiện có thể gây lỗi hoặc hư hỏng. Nêu rõ nguyên nhân và cách xử lý khi phù hợp.
- Giải thích phạm vi áp dụng của mô hình, sơ đồ hoặc số liệu khi điều đó cần thiết để hiểu đúng (ví dụ: waveform minh họa không phải dữ liệu đo, pinout chỉ áp dụng cho một biến thể cụ thể). Đây là thông tin kỹ thuật, không phải báo cáo trạng thái kiểm định.
- Nếu thao tác có thể làm hỏng phần cứng, đặt cảnh báo thành khối riêng có tiêu đề nổi bật **trước** bước thao tác hoặc sơ đồ mà người đọc có thể làm theo. Nêu cụ thể việc cần tránh, hậu quả và cách làm đúng. Cảnh báo phải nhận ra được cả khi in trắng đen. Chẳng hạn, trước khi nối hai ESP32, nhắc người đọc nạp đúng chương trình cho từng board và kiểm tra mỗi đường chỉ có một đầu ra push-pull.
- Với lưu ý thông thường, ưu tiên lồng vào mạch giải thích. Khi tham chiếu sang chương khác, vẫn giữ chỉ dẫn thiết yếu ngay tại bước thực hành.

## 8. Quy trình cộng tác với AI

- Tác giả là người quyết định phong cách và phê duyệt từng chương. AI không tự suy ra đã được phép viết hoặc viết lại toàn bộ tập sách.
- Chốt kiến trúc phần/chương và phạm vi trước; biên soạn một chương tại một thời điểm. Cung cấp bản chương và ảnh trang in mẫu để tác giả đọc thật.
- Tách việc viết, kiểm tra kỹ thuật và kiểm tra bản in; sửa lỗi có chủ đích, không thay đổi tự phát phần đã duyệt. Nếu có vấn đề liên chương, báo cáo và xin quyết định trước khi đổi phần đã khóa.
- Duy trì golden examples, rejected examples và decision log. Phản hồi của tác giả trên đoạn văn hoặc trang thực tế quan trọng hơn mô tả chung chung; dùng chúng để hiệu chỉnh bản đặc tả.
- Không biến toàn bộ tài liệu thành các checklist, khuôn chương cứng hoặc danh sách API vì thuận tiện cho AI. Các tiêu chuẩn là phương tiện giữ chất lượng, không phải nội dung độc giả phải đọc.

### 8.1. Golden chapter: GPIO Digital

Tác giả đã đọc đầy đủ phần đầu và đọc ngẫu nhiên một số phần khác của chương GPIO Digital, đánh giá tích cực về độ chi tiết, giọng văn, sự hấp dẫn và mức độ phù hợp với đặc tả. Chọn [GPIO Digital](ESP32_Handbook_Style_v1.2_Golden_Chapter/golden_chapter_gpio_digital.md) làm mẫu tham chiếu chất lượng nội dung cùng với golden outline I²C ở mục 6. Đây là mẫu đã được đánh giá về trải nghiệm đọc; chưa phải bản đã kiểm định kỹ thuật, biên dịch code và duyệt bản in hoàn chỉnh.

Bản mẫu gốc được giữ để tham chiếu giọng văn và chiều sâu. [Chương 06 của Volume I](ESP32_Chapter_06/chapter_06.md) phát triển từ ba API GPIO đến mức logic, Hi-Z, push-pull, điện trở kéo, active LOW, phát hiện cạnh, debounce, polling, open-drain và wired-AND. Ví dụ DTM-01 kết hợp các thao tác đó với state machine để hai thiết bị trao đổi yêu cầu, xác nhận hoàn thành và xử lý timeout.

Giữ trọng tâm ở từng đường tín hiệu giữa hai thiết bị. Chỉ dẫn ngắn sang ngắt ở Chương 11. Có thể dùng bit-banging và câu chuyện UART để minh họa vai trò của thời gian. Dành cách tổ chức bus, chia sẻ đường truyền và phân xử cho các chương giao tiếp phù hợp.

Giữ chất lượng mạch kể, chiều sâu và khả năng tra cứu, nhưng không sao chép cấu trúc chương GPIO một cách máy móc sang chương khác. Không bắt buộc mọi chương phải có module giả tưởng, state machine, cùng số mục hoặc cùng số lượng hình. Khi dùng chương mẫu, áp dụng quy định không lặp lại `platformio.ini` ở mục 7.2.

## 9. Câu hỏi kiểm tra trước khi bàn giao chương

- Người đọc có hiểu tại sao cần chủ đề này trước khi gặp hàng loạt hàm không?
- Mạch giải thích có tự nhiên, đúng bản chất và đủ sâu cho nhu cầu ESP32 không?
- Hình ảnh vừa hữu ích vừa tạo bản sắc, có đúng kỹ thuật và đọc được khi in không?
- Code và phần cứng có đủ để sử dụng mà không phụ thuộc repo không? API có xuất hiện đúng lúc và được nối vào cơ chế thực tế không?
- Chương có ví dụ thực tế hoặc câu chuyện công nghệ đáng nhớ khi thích hợp không?
- Cuối chương có phần tổng kết đủ gọn để tra cứu? Có liên kết đến chương khác khi thực sự hữu ích?
- Nội dung nào thừa vì chỉ phục vụ template, pipeline hoặc quá trình tự kiểm tra của AI? Đã chuyển các ghi chú trạng thái kiểm thử/biên tập sang trao đổi với tác giả, đồng thời giữ đầy đủ cảnh báo kỹ thuật cần thiết theo mục 7.3 chưa?

## 10. Những điểm còn cần tác giả duyệt

- Kích thước trang thiết kế cuối cùng, cách bình trang A4, cỡ chữ, lề, khoảng dòng và thiết kế code block.
- Phong cách ảnh retro cụ thể, tỷ lệ ảnh bối cảnh so với sơ đồ kỹ thuật, khả năng in màu/trắng đen.
- Kiểm định kỹ thuật, biên dịch/thử nghiệm ví dụ, hoàn thiện hình còn thiếu và duyệt các trang in mẫu của golden chapter GPIO Digital để khóa chuẩn thị giác. Giọng văn và chiều sâu nội dung đã nhận được phản hồi tích cực từ tác giả.

Dùng bản đặc tả này làm định hướng biên soạn. Golden outline I²C và golden chapter GPIO Digital thể hiện sở thích về mạch kể chuyện, chất lượng nội dung và hình ảnh, không phải khuôn cố định cho mọi chương.
