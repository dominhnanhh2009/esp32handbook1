# Chương 04 — Nguồn tham khảo và tư liệu ảnh

Đối chiếu theo Development Environment Lock của Volume I: PlatformIO `espressif32@8.0.0`, Arduino-ESP32 3.3.12, ESP-IDF 5.5.5. Các sơ đồ SVG do biên soạn viên dựng mới, không sao chép hình của hãng.

## Tài liệu kỹ thuật

[1] Espressif Systems, *SPI Flash API*, ESP-IDF 5.5.5. https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-reference/peripherals/spi_flash/index.html ; Winbond, *W25Q32V Serial Flash Memory* datasheet: https://cdn.ozdisan.com/public/product/assets/W25Q32V-WINBOND.pdf . Cơ chế program/erase của NOR Flash, sector 4 KiB. Datasheet Winbond là ví dụ loại chip, không xác định linh kiện trên board mục tiêu.

[2] Arduino-ESP32 3.3.12, `tools/partitions/default.csv` và `default_16MB.csv`: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/tools/partitions/default.csv ; https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/tools/partitions/default_16MB.csv . Đối chiếu trực tiếp kích thước app 0x140000 và 0x640000.

[3] Espressif Systems, *ESP32-S3 Memory map*, trang 1: https://dl.espressif.com/public/esp32s3-mm.pdf ; *ESP32-S3 Technical Reference Manual*, các phần System and Memory, Permission Control: https://documentation.espressif.com/esp32-s3_technical_reference_manual_en.pdf ; *ESP32 family Memory Map 101*: https://developer.espressif.com/blog/2024/08/esp32-memory-map-101/ . Cơ sở cho các khối SRAM0/1/2 (32/416/64 KiB), chức năng cache, hai bus của SRAM1. Số phân bổ 96/320 KiB là ví dụ giả định do biên soạn viên chọn, không phải kết quả đo hoặc cấu hình mặc định.

[4] Espressif Systems, *Support for External RAM*, ESP-IDF 5.5.5, ESP32-S3: https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-guides/external-ram.html . PSRAM mapping, chia sẻ cache, giới hạn DMA và stack.

[5] Espressif Systems, *Memory Types*, ESP-IDF 5.5.5, ESP32-S3: https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-guides/memory-types.html ; ESP32 Classic: https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32/api-guides/memory-types.html . Phân biệt IRAM/DRAM, IROM/DROM và việc sử dụng bộ nhớ của linker.

[6] Hồ sơ bốn board và cấu hình của Chương 02 trong gói nguồn tác giả cung cấp; Espressif *ESP32 Series Datasheet*: https://documentation.espressif.com/ESP32_datasheet_en.pdf ; *ESP32-S3 Series Datasheet*: https://documentation.espressif.com/esp32_s3_datasheet_en.pdf ; *ESP32-C3 Series Datasheet*: https://www.espressif.com/en/products/socs/esp32-c3 (mục tài liệu). Dùng dung lượng SRAM chính công bố, không cộng bộ nhớ RTC. N4R2 và N16R8 theo cấu hình sách.

[7] Espressif Systems, *Heap Memory Allocation*, ESP-IDF 5.5.5: https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32s3/api-reference/system/mem_alloc.html . Heap capabilities, largest block, minimum free heap.

[8] Arduino-ESP32 3.3.12, `cores/esp32/Esp.cpp`: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/Esp.cpp . Đối chiếu các phương thức `getHeap*`, `get*Psram`, `getFlashChipSize`.

[9] Arduino-ESP32 3.3.12, `cores/esp32/esp32-hal-psram.c`: https://raw.githubusercontent.com/espressif/arduino-esp32/3.3.12/cores/esp32/esp32-hal-psram.c . Đối chiếu `psramFound`, `ps_malloc`, `ps_calloc`, `ps_realloc`, kể cả nhánh không hỗ trợ PSRAM.

## Ảnh thật trong chương

- `images/04-photo-s3-supermini.jpg`: ảnh của tác giả, lấy từ `ESP32_Chapter_02/images/02-14-s3-mini.jpg` trong ZIP nguồn; thu nhỏ giữ nguyên tỉ lệ. Chèn ở mục 04.1, Hình 04.1. Không dùng ảnh AI làm ảnh phần cứng.

## Ảnh tư liệu ngoài dự kiến bổ sung

**04-P01 — ảnh die chip NOR Flash Winbond W25Q64FW**. Đã xác định và xem ảnh nguồn, nhưng không tải được file ảnh vào môi trường tạo gói (lỗi DNS/tải). Không có liên kết ảnh hỏng trong Markdown; vị trí được đánh dấu bằng comment HTML `PHOTO: 04-P01` ngay sau đoạn mở đầu mục 04.2, trước tiêu đề “Tại sao không sử dụng Flash thay RAM?”. Đây là ảnh bối cảnh tùy chọn, không phải điều kiện để hiểu chương.

- Tác giả: Cole L (Flickr), 29/03/2020; Wikimedia Commons, *Winbond W25Q64FW (49728159473).jpg*.
- Trang ảnh: https://commons.wikimedia.org/wiki/File:Winbond_W25Q64FW_(49728159473).jpg
- URL bản 960 px đã xem: https://thumb.wikimedia.org/wikipedia/commons/thumb/7/72/Winbond_W25Q64FW_%2849728159473%29.jpg/960px-Winbond_W25Q64FW_%2849728159473%29.jpg
- Giấy phép CC BY-SA 2.0: https://creativecommons.org/licenses/by-sa/2.0/ . Giữ credit và giấy phép cho ảnh, ghi rõ thay đổi nếu chỉnh sửa.
- Tên lưu cục bộ: `images/04-photo-flash-die.jpg`.
- Chèn thay comment HTML bằng đoạn sau khi đã tải và kiểm tra ảnh:

```markdown
![Ảnh die của chip NOR Flash Winbond W25Q64FW](images/04-photo-flash-die.jpg)

*Ảnh tư liệu — Bề mặt silicon của chip Flash Winbond W25Q64FW sau khi mở package, quan sát dưới kính hiển vi. Ảnh: Cole L, Wikimedia Commons, CC BY-SA 2.0. Đây là chip minh họa, không xác định chip nhớ trên các board của sách.*
```
