# CHƯƠNG 04
# Flash, RAM và PSRAM

*Where does your program live?*

---

## 04.1. Chương trình của chúng ta nằm ở đâu?

Ở chương trước, chúng ta đã nạp chương trình đầu tiên vào ESP32. Hãy ngắt nguồn điện, đợi một lúc rồi kết nối lại. ESP32 tiếp tục chạy chương trình đã được nạp mà không cần máy tính gửi lại firmware. Tuy nhiên, bộ đếm trong chương trình lại bắt đầu từ đầu.

Chương trình vẫn còn, nhưng trạng thái của chương trình đã mất. Hai hiện tượng này phản ánh hai nhu cầu khác nhau của một hệ thống máy tính: lưu trữ thông tin lâu dài và truy cập thông tin nhanh chóng trong quá trình hoạt động.

![ESP32-S3 SuperMini N4R2](images/04-photo-s3-supermini.jpg)

*Hình 04.1 — Board ESP32-S3 SuperMini N4R2 của cuốn sách. Flash và PSRAM có thể nằm trong cùng package với SoC mà không cần hai chip nhớ rời có thể nhìn thấy trên board.*

ESP32 sử dụng nhiều loại bộ nhớ để đáp ứng những nhu cầu ấy.

![Hệ thống bộ nhớ ESP32](images/04-02-memory-system.svg)

*Hình 04.2 — Các thành phần chính của hệ thống bộ nhớ. Flash và PSRAM là bộ nhớ ngoài xét từ silicon của SoC, kể cả khi chúng được đóng gói chung với SoC.*

| Bộ nhớ | Vai trò | Mất dữ liệu khi mất điện? |
|---|---|---|
| ROM | Mã chương trình tích hợp sẵn | Không |
| Flash | Firmware và dữ liệu lâu dài | Không |
| SRAM nội | Bộ nhớ làm việc tốc độ cao | Có |
| PSRAM | Mở rộng bộ nhớ làm việc | Có |

Nếu Flash có thể lưu hàng megabyte dữ liệu và không mất dữ liệu khi ngắt nguồn, tại sao không sử dụng Flash làm bộ nhớ cho mọi thứ? Và nếu SRAM nhanh hơn, tại sao không trang bị vài chục megabyte SRAM ngay bên trong ESP32?

Câu trả lời nằm ở cách mỗi loại bộ nhớ được chế tạo và truy cập.

## 04.2. Flash — Không chỉ là nơi lưu firmware

Flash là một loại **non-volatile memory** — bộ nhớ có khả năng giữ thông tin khi không được cấp điện. Trên các board ESP32 của cuốn sách, firmware được lưu trong SPI NOR Flash. Trong quá trình Upload ở Chương 03, dữ liệu firmware được ghi vào Flash. Sau đó, ESP32 có thể hoạt động độc lập với máy tính.

![Die của chip NOR Flash Winbond W25Q64FW](images/04-photo-flash-die.jpg)

*Ảnh tư liệu — Bề mặt silicon của chip NOR Flash Winbond W25Q64FW sau khi mở vỏ. Ảnh minh họa, không xác định mã chip trên các board của sách. [Cole L, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Winbond_W25Q64FW_%2849728159473%29.jpg), [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).*

### Tại sao không sử dụng Flash thay RAM?

Flash có mật độ lưu trữ cao, chi phí trên mỗi bit thấp và khả năng lưu dữ liệu lâu dài. Tuy nhiên, việc thay đổi nội dung Flash phức tạp hơn nhiều so với RAM.

Trong RAM, CPU có thể ghi giá trị mới thông qua thao tác ghi bộ nhớ thông thường. Với NOR Flash, khi lập trình trực tiếp các bit vật lý, thông thường chỉ có thể chuyển từ `1` sang `0`. Muốn đưa các bit trở về `1`, cần xóa một vùng nhớ. Một đơn vị xóa phổ biến trên SPI NOR Flash của ESP32 là sector 4 KiB. [1]

![Ghi RAM và lập trình/xóa NOR Flash](images/04-03-nor-flash.svg)

*Hình 04.3 — Khác biệt giữa ghi RAM và lập trình/xóa NOR Flash. Các bit trong hình là ví dụ; thao tác xóa áp dụng cho cả sector, không chỉ một byte.*

Thao tác ghi và xóa Flash có độ trễ lớn hơn truy cập SRAM. Ngoài ra, Flash chỉ chịu được một số hữu hạn chu kỳ lập trình/xóa. Vì vậy, Flash thích hợp để lưu chương trình, thông số cấu hình hoặc dữ liệu cần tồn tại lâu dài; không thích hợp để thay thế RAM cho những dữ liệu liên tục thay đổi.

### Partition — Một bộ nhớ, nhiều nhiệm vụ

ESP32 không dành toàn bộ Flash cho firmware của chúng ta. Flash còn chứa bootloader, thông tin phân vùng, dữ liệu cấu hình và có thể chứa nhiều phiên bản firmware khác nhau. Các vùng có mục đích sử dụng riêng được gọi là **partition**; partition table mô tả vị trí và kích thước của chúng.

![Bố cục Flash với hai phân vùng ứng dụng](images/04-04-flash-partitions.svg)

*Hình 04.4 — Bố cục Flash minh họa theo `default.csv`. Bootloader và partition table nằm trước các partition; hình không biểu diễn theo tỉ lệ.*

Ở Chương 02, hai bảng phân vùng Arduino-ESP32 được chỉ định trong cấu hình các board S3 là: [2]

| Partition table | Flash | Mỗi vùng ứng dụng |
|---|---:|---:|
| `default.csv` | 4 MiB | 1,25 MiB |
| `default_16MB.csv` | 16 MiB | 6,25 MiB |

Điều này giải thích tại sao ESP32 có 16 MiB Flash không nhất thiết nạp được firmware 16 MiB. Với bảng phân vùng thứ hai, firmware phải vừa trong một vùng ứng dụng 6,25 MiB; giới hạn thực tế còn phụ thuộc vào định dạng firmware và công cụ build.

Chúng ta sẽ quay lại Flash khi cần lưu trạng thái ở Chương 34, sau đó tìm hiểu partition table và cập nhật firmware ở Chương 35.

## 04.3. SRAM — Bộ nhớ làm việc của ESP32

Khi ESP32 bắt đầu chạy chương trình, nó cần một nơi để lưu những dữ liệu có thể thay đổi liên tục mà không phải thực hiện các thao tác program và erase như trên Flash. Đó là SRAM (**Static Random Access Memory**) nội của SoC.

### Static RAM — Hai trạng thái ổn định

Một ô nhớ SRAM (Static RAM) thông dụng gồm hai inverter mắc hồi tiếp, tạo thành mạch có hai trạng thái ổn định, cùng hai transistor truy cập (6T). Khi được cấp nguồn, nó có thể giữ trạng thái mà không cần refresh định kỳ.

Vì không cần refresh định kỳ và được tích hợp ngay trong SoC, SRAM nội thích hợp cho các truy cập cần độ trễ thấp. Tuy nhiên, số transistor trên mỗi bit khiến nó tốn nhiều diện tích silicon. So với ô nhớ Dynamic RAM chỉ dùng một transistor và một tụ điện, SRAM có mật độ lưu trữ thấp hơn.

![Ô nhớ SRAM 6T và Dynamic RAM 1T1C](images/04-05-memory-cells.svg)

*Hình 04.5 — Mô hình ô nhớ SRAM 6T (hai inverter, hai transistor truy cập) và Dynamic RAM 1T1C. Hình là sơ đồ chức năng, không phải layout silicon; WL là word line, BL là bit line.*

Chúng ta sẽ tìm hiểu kỹ hơn về Dynamic RAM khi gặp PSRAM ở mục 04.5. Trước hết, hãy xem ESP32 phân bổ chính nguồn SRAM nội này như thế nào.

### IRAM, DRAM và cache — Chung một nguồn SRAM nội

IRAM (**Instruction RAM**) và DRAM (**Data RAM**) trên ESP32 không phải hai loại RAM vật lý khác nhau. Chúng sử dụng chung hệ thống SRAM nội trên cùng silicon của SoC, được tổ chức thành các khối vật lý với những đường truy cập khác nhau. Một phần tài nguyên SRAM nội cũng được dành cho cache — bộ nhớ đệm tốc độ cao, giữ tạm các khối mã và dữ liệu từ bộ nhớ ngoài. Phần này do phần cứng quản lý, không phải một vùng RAM mà chương trình có thể tự do cấp phát như heap. Cơ chế cache sẽ được giải thích ở mục 04.4.

Chữ **DRAM** ở đây có nghĩa là **Data RAM**, phân loại theo chức năng, không phải **Dynamic RAM**, tên công nghệ ô nhớ 1T1C vừa được giới thiệu trong Hình 04.5.

Có thể hình dung cách phân bổ SRAM khá giống partitioning: cùng một nguồn bộ nhớ được dùng cho nhiều nhiệm vụ. Tuy nhiên, không thể tùy ý chia mọi khối SRAM như chia Flash bằng partition table, vì mỗi khối có những đường truy cập, giới hạn và chức năng được phần cứng hỗ trợ riêng.

Hãy lấy ESP32-S3, SoC của hai board S3 trong sách, làm ví dụ. Nó có 512 KiB SRAM chính, tổ chức thành ba khối: [3]

| Khối SRAM | Dung lượng | Chức năng |
|---|---:|---|
| SRAM0 | 32 KiB | Instruction RAM hoặc I-cache (16/32 KiB) |
| SRAM1 | 416 KiB | Truy cập qua instruction bus và data bus; có thể chia thành vùng mã và dữ liệu |
| SRAM2 | 64 KiB | Data RAM hoặc D-cache (32/64 KiB) |

![Tổ chức SRAM và ví dụ phân bổ ESP32-S3](images/04-06-sram-organization.svg)

*Hình 04.6 — Phía trên: ba khối SRAM vật lý chính của ESP32-S3 (không tính RTC SRAM). Phía dưới: một ví dụ minh họa phân bổ 32 KiB I-cache, 64 KiB D-cache và chia 416 KiB SRAM1 thành 96 KiB cho mã, 320 KiB cho dữ liệu. Đây là số giả định để thấy sự chia sẻ dung lượng, không phải cấu hình mặc định của Arduino-ESP32.*

Đặc biệt, SRAM1 có thể xuất hiện trong cả không gian địa chỉ lệnh lẫn không gian địa chỉ dữ liệu. Hai cách truy cập này không tạo ra hai khối nhớ độc lập 416 KiB. Khi ứng dụng sử dụng nhiều SRAM1 hơn cho IRAM, dung lượng có thể dành cho DRAM và heap sẽ giảm. [3][5]

### Chương trình C++ được bố trí ở đâu?

| Thành phần | Vùng nhớ thường sử dụng |
|---|---|
| Phần lớn mã máy | IROM — Flash được ánh xạ (xem mục 04.4) |
| Mã cần thực thi từ RAM | IRAM — Instruction RAM |
| Dữ liệu chỉ đọc | DROM — Flash được ánh xạ |
| `.data`, `.bss` | DRAM — Data RAM nội |
| Stack của task | RAM nội theo mặc định |
| Heap | RAM nội và có thể cả PSRAM |

Giá trị khởi tạo của `.data` được lưu trong firmware rồi đưa vào RAM khi khởi động; `.bss` thông thường được khởi tạo về 0. Vị trí cụ thể của các vùng nhớ do linker, cấu hình framework và thuộc tính của mã/dữ liệu quyết định.

Điều quan trọng là tăng dung lượng Flash không đồng nghĩa với tăng dung lượng dành cho stack, dữ liệu có thể thay đổi hoặc heap.

Vậy nếu phần lớn mã máy và dữ liệu chỉ đọc nằm trong Flash, CPU truy cập chúng như thế nào mà không cần dành SRAM để chứa toàn bộ firmware?

## 04.4. CPU thực thi chương trình như thế nào?

Như chúng ta vừa thấy, SRAM phải chia sẻ cho nhiều nhiệm vụ. ESP32 Classic có 520 KiB SRAM nội, nhưng với bảng phân vùng thích hợp, nó có thể chạy firmware lớn hơn đáng kể so với dung lượng SRAM ấy. Nếu toàn bộ firmware phải được sao chép vào SRAM trước khi thực thi, điều này sẽ không thể thực hiện được.

Ở mục 01.8, chúng ta đã gặp một phần lời giải: CPU có thể truy cập chương trình từ Flash thông qua cơ chế ánh xạ và cache.

### Memory mapping

CPU truy cập bộ nhớ thông qua địa chỉ. Tuy nhiên, không phải mọi địa chỉ trong không gian địa chỉ của CPU đều tương ứng với một ô SRAM vật lý.

Một số vùng địa chỉ được ánh xạ tới bộ nhớ Flash thông qua một thành phần phần cứng gọi là **Memory Management Unit (MMU)**. [3]

![Ánh xạ địa chỉ CPU tới SRAM và Flash](images/04-07-memory-mapping.svg)

*Hình 04.7 — Hai cửa sổ địa chỉ cho mã và dữ liệu được ánh xạ vào Flash; vùng SRAM có đường truy cập riêng. Các địa chỉ chỉ mang tính khái niệm.*

Nhờ cơ chế này, CPU có thể đọc nội dung Flash đã được ánh xạ bằng các thao tác truy cập bộ nhớ thông thường mà chương trình không phải tự thực hiện từng transaction SPI.

### Execute-in-Place — XIP

Khi mã máy nằm trong một vùng Flash được ánh xạ cho truy cập lệnh, CPU có thể thực thi mã mà không cần sao chép toàn bộ vùng mã ấy vào SRAM trước. Cơ chế này được gọi là **Execute-in-Place (XIP)**.

Tuy nhiên, Flash được kết nối thông qua giao tiếp nối tiếp và có độ trễ truy cập lớn hơn SRAM nội. Nếu CPU phải chờ một transaction đọc Flash hoàn chỉnh mỗi khi cần một lệnh, hiệu năng hệ thống sẽ bị ảnh hưởng đáng kể.

Đây là lúc cache xuất hiện.

### Cache — Không phải lúc nào cũng cần đọc Flash

Cache có hai thành phần: **cache controller**, mạch phần cứng quản lý các khối dữ liệu đang được giữ và điều phối việc đọc bộ nhớ ngoài; và **cache memory**, vùng bộ nhớ tốc độ cao dùng để lưu tạm các khối đó.

Như đã thấy ở mục 04.3, cache memory sử dụng một phần tài nguyên SRAM nội của SoC. Cache controller và cache memory thuộc hệ thống truy cập bộ nhớ của SoC, phục vụ CPU; cache không phải một chip nhớ thứ ba ở bên ngoài SoC. [3]

Khi CPU yêu cầu một địa chỉ đã có trong cache, dữ liệu có thể được cung cấp mà không cần một lượt đọc mới từ Flash. Đó là **cache hit**. Nếu dữ liệu chưa có trong cache, hệ thống phải lấy khối dữ liệu thích hợp từ bộ nhớ ngoài. Đó là **cache miss**.

![Cache hit và cache miss](images/04-08-cache-flow.svg)

*Hình 04.8 — Luồng đọc Flash qua cache. MMU cung cấp ánh xạ địa chỉ; cache giữ tạm nội dung, không thay thế Flash.*

Việc lấy cả một khối thay vì chỉ lấy đúng một lệnh có lợi vì chương trình thường thực thi các lệnh gần nhau hoặc quay lại những đoạn mã vừa thực thi. Nhờ đó, firmware có thể nằm chủ yếu trong Flash mà CPU vẫn đạt hiệu năng tốt.

### Khi cache không khả dụng

Trong một số thao tác ghi hoặc xóa Flash, hệ thống có thể phải tạm thời vô hiệu hóa đường truy cập bộ nhớ ngoài qua cache. Khi đó, mã lệnh và dữ liệu trong Flash được ánh xạ thông thường không thể được truy cập qua đường này; PSRAM cũng có thể không truy cập được. [4]

Những đoạn mã cần tiếp tục hoạt động trong điều kiện ấy phải dùng vùng nhớ thích hợp, chẳng hạn mã trong IRAM và dữ liệu trong DRAM nội, đồng thời tránh gọi những đoạn mã hoặc đọc những dữ liệu không còn truy cập được. Chúng ta sẽ gặp lại vấn đề này khi làm việc với interrupt ở Chương 11.

Cơ chế ánh xạ và cache không chỉ hữu ích đối với Flash. ESP32 cũng sử dụng chúng để mở rộng không gian RAM bằng một loại bộ nhớ ngoài khác: PSRAM.

## 04.5. PSRAM — Khi SRAM nội không còn đủ

Hãy thử tính dung lượng cần thiết để lưu một khung hình có độ phân giải 640 × 480 pixel. Nếu mỗi pixel sử dụng định dạng RGB565, tức 2 byte:

**640 × 480 × 2 = 614.400 byte = 600 KiB**

Chỉ riêng một khung hình đã lớn hơn toàn bộ 512 KiB SRAM chính của ESP32-S3. Chúng ta chưa tính đến mã đặt trong RAM, stack, heap đang dùng, buffer giao tiếp và các thành phần khác của hệ thống.

Có thể giảm độ phân giải, xử lý từng phần hoặc sử dụng định dạng nén. Nhưng nếu ứng dụng thực sự cần một vùng RAM lớn, ESP32 còn có một giải pháp khác: **PSRAM**.

### Pseudo Static RAM

Một ô nhớ DRAM (**Dynamic RAM**) thông dụng sử dụng một transistor truy cập và một tụ điện (1T1C). Bit được biểu diễn bằng điện tích trên tụ. Do rò điện, điện tích cần được phục hồi định kỳ bằng cơ chế refresh; việc đọc ô nhớ cũng cần mạch cảm nhận và phục hồi điện tích (xem Hình 04.5).

Vì sử dụng ít linh kiện hơn cho mỗi bit, Dynamic RAM có thể đạt mật độ lưu trữ cao hơn SRAM. Nhưng nó cần mạch điều khiển bổ sung để quản lý refresh.

PSRAM, viết tắt của **Pseudo Static Random Access Memory**, thường sử dụng cấu trúc lưu trữ Dynamic RAM bên trong nhưng tích hợp mạch điều khiển refresh và giao tiếp nhằm che giấu phần lớn sự phức tạp ấy khỏi thiết bị sử dụng bộ nhớ.

![Bên trong PSRAM](images/04-09-psram-internal.svg)

*Hình 04.9 — PSRAM tự điều phối refresh cho mảng ô nhớ Dynamic RAM. ESP32 không phải tự gửi từng lệnh refresh.*

Một lần nữa, đừng nhầm DRAM (Dynamic RAM) trong Hình 04.5 và Hình 04.9 với DRAM (Data RAM) ở mục 04.3. Một thuật ngữ nói về cách lưu bit, thuật ngữ còn lại nói về vai trò trong kiến trúc ESP32.

### PSRAM xuất hiện trong không gian địa chỉ CPU

Một đặc điểm quan trọng của ESP32-S3 là PSRAM có thể được ánh xạ vào không gian địa chỉ của CPU. Sau khi cấp phát thành công một vùng PSRAM, chương trình có thể sử dụng con trỏ để đọc và ghi tương tự vùng RAM thông thường. Không cần gọi một hàm giao tiếp SPI riêng cho mỗi lần truy cập.

Đường truy cập PSRAM đi qua hệ thống cache và giao tiếp bộ nhớ ngoài, khác với đường truy cập SRAM nội (xem Hình 04.2). [4]

### Quad SPI và Octal SPI

Hai board ESP32-S3 trong sách sử dụng hai cấu hình PSRAM khác nhau (xem Chương 02): [6]

| Board | PSRAM | Giao tiếp |
|---|---:|---|
| S3 SuperMini N4R2 | 2 MiB | Quad SPI |
| S3 DevKit N16R8 | 8 MiB | Octal SPI |

Quad SPI sử dụng bốn đường dữ liệu, trong khi Octal SPI sử dụng tám đường dữ liệu.

![Quad SPI và Octal SPI](images/04-10-quad-octal.svg)

*Hình 04.10 — Số đường dữ liệu giữa bộ điều khiển và PSRAM. Hình không biểu diễn các đường clock, chip select hoặc DQS.*

Nhiều đường dữ liệu hơn cho phép truyền nhiều bit hơn song song trong mỗi nhịp truyền. Tuy nhiên, băng thông thực tế còn phụ thuộc vào tần số clock, chế độ truyền SDR hoặc DDR, overhead của giao thức, cache và mức độ tranh chấp giao tiếp bộ nhớ. Không thể chỉ dựa vào số đường dữ liệu để kết luận rằng Octal SPI luôn nhanh gấp đôi Quad SPI.

Việc lựa chọn đúng chế độ giao tiếp cũng là lý do chúng ta phải sử dụng cấu hình riêng cho N16R8 và N4R2 ở Chương 02.

### Tại sao PSRAM không thay thế hoàn toàn SRAM?

Dung lượng lớn không phải đặc tính duy nhất của bộ nhớ. SRAM nội có đường truy cập trực tiếp hơn và độ trễ thấp hơn, ít phụ thuộc vào giao tiếp bộ nhớ ngoài. PSRAM thông thường được truy cập qua cache. Khi dữ liệu đã có trong cache, việc truy cập có thể nhanh. Nhưng nếu chương trình đọc hoặc ghi liên tục những vùng dữ liệu lớn, hệ thống sẽ phải thường xuyên giao tiếp với chip PSRAM.

Trên ESP32-S3, PSRAM còn chia sẻ tài nguyên cache với Flash. Truy cập các vùng PSRAM lớn có thể đẩy nội dung Flash đang được giữ ra khỏi cache, làm giảm hiệu năng thực thi chương trình. [4]

### PSRAM và DMA

DMA — Direct Memory Access — cho phép phần cứng truyền dữ liệu mà không yêu cầu CPU thực hiện từng thao tác sao chép. Tuy nhiên, không phải vùng nhớ nào cũng phù hợp với mọi bộ điều khiển DMA.

ESP32-S3 hỗ trợ DMA với PSRAM trong những trường hợp nhất định, nhưng vẫn có giới hạn về băng thông, driver và vị trí DMA descriptor: descriptor phải nằm ngoài PSRAM. Do đó, không nên giả định một buffer có thể được sử dụng trực tiếp cho mọi ngoại vi chỉ vì nó được cấp phát thành công trong PSRAM. [4]

| Nhu cầu | Vùng nhớ thường phù hợp |
|---|---|
| Buffer hình ảnh lớn | PSRAM |
| Buffer âm thanh lớn | PSRAM nếu phương thức truy cập phù hợp |
| Dữ liệu xử lý thông thường | SRAM hoặc PSRAM |
| Dữ liệu cần độ trễ thấp | SRAM |
| Stack của task | RAM nội theo mặc định |
| Mã và dữ liệu cần truy cập khi cache tắt | RAM nội thích hợp |
| Buffer DMA | Vùng nhớ ngoại vi và driver hỗ trợ |

PSRAM giải quyết những bài toán mà SRAM nội không đủ dung lượng. Nhưng nó không loại bỏ nhu cầu sử dụng SRAM nội.

## 04.6. ESP32 thực sự có bao nhiêu bộ nhớ?

Bốn board của cuốn sách có cấu hình bộ nhớ mục tiêu như sau (xem Chương 02): [6]

| Board | Flash | SRAM nội chính | PSRAM |
|---|---:|---:|---:|
| Classic 30P | 4 MiB | 520 KiB | — |
| S3 DevKit N16R8 | 16 MiB | 512 KiB | 8 MiB |
| S3 SuperMini N4R2 | 4 MiB | 512 KiB | 2 MiB |
| C3 SuperMini | 4 MiB | 400 KiB | — |

*1 KiB = 1.024 byte; 1 MiB = 1.048.576 byte. Trong tên sản phẩm và tài liệu phần cứng, các dung lượng này thường được ghi là KB và MB. Bảng không cộng thêm bộ nhớ RTC hoặc ROM.*

Những con số trên mô tả dung lượng vật lý, không phải dung lượng mà chương trình có thể cấp phát tùy ý. Một phần SRAM đã được dành cho cache, mã lệnh, dữ liệu tĩnh và các thành phần hệ thống. Khi `setup()` được gọi, ESP32 cũng đã thực hiện nhiều công việc khởi tạo trước đó.

### Bốn con số khác nhau về heap

Giả sử một chương trình có các thông số sau:

| Thông số | Giá trị minh họa |
|---|---:|
| Total heap | 300 KiB |
| Free heap | 200 KiB |
| Minimum free heap | 120 KiB |
| Largest free block | 80 KiB |

Chương trình còn 200 KiB heap trống, nhưng không thể cấp phát một buffer liên tục 100 KiB từ heap đang xét nếu khối trống lớn nhất chỉ có 80 KiB. Lý do là bộ nhớ trống có thể nằm rải rác hoặc thuộc các vùng heap vật lý khác nhau.

![Tổng heap trống và khối trống lớn nhất](images/04-11-heap-fragmentation.svg)

*Hình 04.11 — Ba khối trống 60 + 80 + 60 KiB tạo thành tổng 200 KiB, nhưng không có khối liên tục 100 KiB.*

Hiện tượng **heap fragmentation** có thể khiến việc cấp phát các buffer lớn trở nên khó khăn ngay cả khi tổng heap trống vẫn còn nhiều. ESP32 còn có nhiều vùng heap với những đặc tính khác nhau; khả năng cấp phát thực tế cũng phụ thuộc vào yêu cầu đối với vùng nhớ cần dùng. [7]

Chúng ta sẽ tìm hiểu sâu hơn về quản lý bộ nhớ của các task ở Chương 25.

## 04.7. Hỏi ESP32 về bộ nhớ của chính nó

Arduino-ESP32 cung cấp đối tượng `ESP`, cho phép truy vấn nhiều thông tin về hệ thống đang chạy. Các API trong mục này sử dụng thông qua:

```cpp
#include <Arduino.h>
```

### Flash

```cpp
ESP.getFlashChipSize();
```

Hàm trả về dung lượng Flash theo byte, xác định từ thông tin nhận dạng chip Flash. Giá trị này không phải dung lượng tối đa của firmware hay dung lượng còn trống trong filesystem. [8]

### Internal heap

```cpp
ESP.getHeapSize();
ESP.getFreeHeap();
ESP.getMinFreeHeap();
ESP.getMaxAllocHeap();
```

| API | Ý nghĩa |
|---|---|
| `getHeapSize()` | Tổng dung lượng heap thuộc bộ nhớ nội |
| `getFreeHeap()` | Dung lượng heap nội còn trống |
| `getMinFreeHeap()` | Chỉ số mức heap nội trống thấp nhất |
| `getMaxAllocHeap()` | Kích thước khối trống lớn nhất trong heap nội |

Các hàm trên trả về giá trị theo byte. Arduino-ESP32 truy vấn các vùng heap có đặc tính bộ nhớ nội. Các giá trị không bao gồm heap PSRAM; chúng cũng không nhất thiết phản ánh một vùng nhớ liên tục hoặc phù hợp với mọi yêu cầu cấp phát. [8]

### PSRAM

```cpp
psramFound();

ESP.getPsramSize();
ESP.getFreePsram();
ESP.getMinFreePsram();
ESP.getMaxAllocPsram();
```

`psramFound()` trả về trạng thái phát hiện và khởi tạo PSRAM của Arduino core. Bốn phương thức còn lại của đối tượng `ESP` truy vấn heap PSRAM, tương tự các phương thức internal heap. Nếu PSRAM không được nhận diện, chúng trả về 0. `getPsramSize()` là tổng dung lượng heap PSRAM mà bộ cấp phát quản lý, không phải phép đo độc lập dung lượng vật lý của chip. [8][9]

### Cấp phát từ PSRAM

Arduino-ESP32 cung cấp ba hàm mở rộng: [9]

```cpp
void* ps_malloc(size_t size);

void* ps_calloc(size_t n, size_t size);

void* ps_realloc(void* ptr, size_t size);
```

Chúng tương ứng với `malloc()`, `calloc()` và `realloc()`, nhưng yêu cầu vùng nhớ thuộc PSRAM và có khả năng truy cập theo byte. Khi cấp phát thất bại hoặc PSRAM không khả dụng, hàm trả về `nullptr`. Bộ nhớ được giải phóng bằng `free()` thông thường.

Một điểm đáng chú ý: `malloc()` trên ESP32 cũng có thể cấp phát từ PSRAM, tùy cấu hình framework và chính sách của bộ cấp phát. Vì vậy, `malloc()` không nhất thiết luôn cấp phát từ SRAM nội; `ps_malloc()` yêu cầu PSRAM một cách rõ ràng và không tự chuyển sang SRAM nội nếu không đủ PSRAM.

### Thực hành — Cấp phát một framebuffer

Quay lại bài toán khung hình RGB565 640 × 480 pixel. Ví dụ này chưa cần camera hoặc màn hình. Mục tiêu là kiểm tra khả năng cấp phát một buffer đủ lớn và quan sát sự thay đổi của heap.

Sử dụng cấu hình tương ứng với board ở Chương 02 và quy trình build, upload, Serial Monitor ở Chương 03. Chỉ cần thay nội dung `src/main.cpp` bằng chương trình sau:

```cpp
#include <Arduino.h>

constexpr size_t FRAME_SIZE =
    640 * 480 * 2;

void printMemory() {
    Serial.println("--- Internal ---");
    Serial.printf("Total:   %u\n",
        (unsigned) ESP.getHeapSize());
    Serial.printf("Free:    %u\n",
        (unsigned) ESP.getFreeHeap());
    Serial.printf("Minimum: %u\n",
        (unsigned) ESP.getMinFreeHeap());
    Serial.printf("Largest: %u\n",
        (unsigned) ESP.getMaxAllocHeap());

    Serial.println("--- PSRAM ---");
    Serial.printf("Total:   %u\n",
        (unsigned) ESP.getPsramSize());
    Serial.printf("Free:    %u\n",
        (unsigned) ESP.getFreePsram());
    Serial.printf("Minimum: %u\n",
        (unsigned) ESP.getMinFreePsram());
    Serial.printf("Largest: %u\n",
        (unsigned) ESP.getMaxAllocPsram());
}

void setup() {
    Serial.begin(115200);
}

void loop() {
    Serial.printf("\nFlash: %u bytes\n",
        (unsigned) ESP.getFlashChipSize());
    Serial.println(psramFound()
        ? "PSRAM detected"
        : "PSRAM unavailable");

    // Before allocation
    printMemory();

    // Allocate a framebuffer
    void* frame = ps_malloc(FRAME_SIZE);

    if (frame != nullptr) {
        Serial.println("\nFramebuffer allocated");
        printMemory();

        // Release framebuffer
        free(frame);
        Serial.println("\nFramebuffer released");
        printMemory();
    } else {
        Serial.println("\nAllocation failed");
    }

    delay(5000);
}
```

Chương trình thực hiện phép thử sau mỗi 5 giây, cho phép quan sát kết quả kể cả khi Serial Monitor được mở sau khi ESP32 bắt đầu chạy. Đơn vị của các thông số là byte. Ví dụ kiểm tra cấp phát, không phải benchmark băng thông hay phép kiểm tra từng ô nhớ.

### Kết quả mong đợi

Với ESP32-S3 DevKit N16R8 và ESP32-S3 SuperMini N4R2 được cấu hình đúng, PSRAM sẽ được nhận diện và việc cấp phát buffer 614.400 byte thông thường có thể thành công trong chương trình tối giản này. Dạng rút gọn của kết quả:

```text
PSRAM detected

--- PSRAM ---
Total:   ...
Free:    ...
Minimum: ...
Largest: ...

Framebuffer allocated
...
Framebuffer released
...
```

Quan sát những thay đổi sau:

| Thông số PSRAM | Sau cấp phát | Sau giải phóng |
|---|---|---|
| Total | Không đổi | Không đổi |
| Free | Giảm | Tăng trở lại |
| Minimum | Có thể giảm | Không tăng theo Free |
| Largest | Có thể giảm | Có thể tăng |

Mức thay đổi thực tế có thể không bằng chính xác 614.400 byte vì bộ cấp phát cần thêm thông tin quản lý và căn chỉnh vùng nhớ. Các hoạt động khác của hệ thống cũng có thể làm kết quả dao động.

`Minimum` là chỉ số lịch sử được tổng hợp từ mức trống thấp nhất của các vùng heap thành phần. Nó giúp quan sát áp lực bộ nhớ trong quá trình chương trình hoạt động, nhưng không nhất thiết là tổng heap trống ở đúng một thời điểm trong quá khứ. [7]

Với ESP32 Classic và ESP32-C3 SuperMini theo cấu hình của cuốn sách, kết quả sẽ khác:

```text
PSRAM unavailable

--- PSRAM ---
Total:   0
Free:    0
Minimum: 0
Largest: 0

Allocation failed
```

Không cần thay đổi mã nguồn để thực hiện phép thử trên cả bốn board.

### Khi board có PSRAM nhưng chương trình không nhận diện được

Nếu N16R8 hoặc N4R2 không nhận diện được PSRAM, hãy kiểm tra đúng cấu hình board tại Chương 02 trước khi thay đổi chương trình. Đặc biệt chú ý các thiết lập `board_build.psram_type`, `board_build.arduino.memory_type` và build flag `BOARD_HAS_PSRAM`.

Dung lượng bộ nhớ trên tên sản phẩm không đảm bảo framework đã được cấu hình đúng để sử dụng nó. Nếu PSRAM được nhận diện nhưng `ps_malloc()` vẫn thất bại, hãy kiểm tra `ESP.getFreePsram()` và `ESP.getMaxAllocPsram()`.

## 04.8. Tổng kết và tra cứu nhanh

Flash cung cấp khả năng lưu trữ lâu dài. SRAM nội cung cấp bộ nhớ làm việc tốc độ cao; các vùng IRAM, DRAM nội và cache chia sẻ nguồn tài nguyên SRAM tùy kiến trúc SoC. PSRAM mở rộng dung lượng RAM cho ứng dụng cần nhiều dữ liệu. Memory mapping và cache giúp CPU truy cập bộ nhớ ngoài mà chương trình không phải tự điều khiển từng transaction SPI.

### Keywords

| Keyword | Ý nghĩa |
|---|---|
| Flash | Bộ nhớ không mất dữ liệu khi mất điện |
| SRAM | Static RAM — công nghệ RAM không cần refresh |
| DRAM (Dynamic RAM) | Công nghệ ô nhớ cần refresh |
| PSRAM | RAM mở rộng, có cơ chế refresh tích hợp |
| IRAM | Instruction RAM — vùng RAM dành cho mã lệnh |
| DRAM (Data RAM) | Vùng RAM dành cho dữ liệu; trên ESP32 dùng SRAM nội |
| Partition | Phân vùng Flash |
| MMU | Thành phần quản lý ánh xạ địa chỉ |
| XIP | Execute-in-Place |
| Cache hit / miss | Đã có / chưa có khối cần đọc trong cache |
| Fragmentation | Sự phân mảnh bộ nhớ |

### API quick reference

| API | Công việc |
|---|---|
| `ESP.getFlashChipSize()` | Dung lượng chip Flash |
| `ESP.getHeapSize()` | Tổng heap nội |
| `ESP.getFreeHeap()` | Heap nội còn trống |
| `ESP.getMinFreeHeap()` | Chỉ số heap nội trống thấp nhất |
| `ESP.getMaxAllocHeap()` | Khối trống lớn nhất trong heap nội |
| `psramFound()` | Kiểm tra trạng thái PSRAM |
| `ESP.getPsramSize()` | Tổng heap PSRAM |
| `ESP.getFreePsram()` | PSRAM còn trống |
| `ESP.getMinFreePsram()` | Chỉ số PSRAM trống thấp nhất |
| `ESP.getMaxAllocPsram()` | Khối trống lớn nhất trong PSRAM |
| `ps_malloc()` | Cấp phát PSRAM |
| `ps_calloc()` | Cấp phát PSRAM, khởi tạo dữ liệu bằng 0 |
| `ps_realloc()` | Thay đổi kích thước vùng cấp phát với yêu cầu PSRAM |

---

Đến đây, chúng ta đã biết chương trình được nạp vào ESP32 như thế nào, nó được lưu ở đâu và CPU truy cập mã lệnh cũng như dữ liệu bằng cách nào.

Nhưng trong chương trình Arduino đầu tiên, chúng ta không hề viết hàm `main()`. Ai gọi `setup()`? Ai liên tục gọi `loop()`? Và trong lúc chương trình đang thực hiện `delay()`, CPU thực sự làm gì?

**Chương 05 — Cuộc đời của một chương trình Arduino.**
