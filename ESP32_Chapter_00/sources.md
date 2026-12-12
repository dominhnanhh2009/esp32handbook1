# Chương 00 — Nguồn tham khảo và tư liệu ảnh

Ngày đối chiếu: 12/12/2026. Các hình SVG là sơ đồ minh họa được dựng riêng cho chương; không sao chép sơ đồ gốc của hãng, không dùng làm pinout hoặc schematic sản xuất.

## Tài liệu kỹ thuật và lịch sử

[1] Brian Benchoff, *New Chip Alert: The ESP8266 WiFi Module (It’s $5)*, Hackaday, 26/08/2014. https://hackaday.com/2014/08/26/new-chip-alert-the-esp8266-wifi-module-its-5/

[2] Brian Benchoff, *An SDK For The ESP8266 WiFi Chip*, Hackaday, 25/10/2014. https://hackaday.com/2014/10/25/an-sdk-for-the-esp8266-wifi-chip/

[3] Espressif Systems, *Espressif Announces the Launch of ESP32 Cloud on Chip and Funding by Fosun Group*, 07/09/2016 (sự kiện ngày 06/09/2016). https://www.espressif.com/en/node/1199

[4] Mikhail Svarichevsky (Zeptobars), *ESP32-Dieshot.jpg*, 05/02/2017. Thông tin die 2960 × 2850 µm. https://commons.wikimedia.org/wiki/File:ESP32-Dieshot.jpg

[5] Espressif Systems, *ESP32 Series Datasheet*, v5.3, đặc biệt Product Overview, CPU and Memory, Peripheral Interfaces, §1.1–1.2, §2.3, §4.8–4.10. https://documentation.espressif.com/ESP32_datasheet_en.pdf

[6] Espressif Systems, *ESP32-S3 Series Datasheet*, v2.2. https://documentation.espressif.com/esp32_s3_datasheet_en.pdf ; trang sản phẩm: https://www.espressif.com/en/products/socs/esp32-s3

[7] Espressif Systems, *ESP32-C3 Series Datasheet* và trang sản phẩm. https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf ; https://www.espressif.com/en/products/socs/esp32-c3

[8] Espressif Systems, *ESP32-WROOM-32E & ESP32-WROOM-32UE Datasheet*. https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf

[9] Espressif Systems, *ESP Hardware Design Guidelines — ESP32-S3 Schematic Checklist*. Phần Flash and PSRAM và GPIO. https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html

[10] Espressif Systems, danh mục SoC và ESP-Techpedia, *Board selection*. https://www.espressif.com/en/products/socs ; https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/get-started/board-selection.html

[11] Espressif Systems, *Chip Series Comparison*, ESP-IDF v5.0 documentation. Sử dụng bảng phần cứng làm nguồn đối chiếu, không hàm ý chọn ESP-IDF v5.0 làm phiên bản framework của sách. https://docs.espressif.com/projects/esp-idf/en/v5.0/esp32s3/hw-reference/chip-series-comparison.html

[12] Espressif Systems, *ESP32-S3-DevKitC-1 v1.1 User Guide*, đặc biệt Hardware Reference và Ordering Information. https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html

## Ảnh tư liệu dự kiến nhúng

**Trạng thái:** các trang nguồn và giấy phép dưới đây đã được xác định, nhưng môi trường tạo gói không tải được file ảnh từ Wikimedia. Chưa có ảnh raster thật trong gói này. Các vị trí chèn được đánh dấu bằng comment HTML `PHOTO:` trong Markdown; 13 hình SVG đã có sẵn và hoạt động offline. Có thể chạy `fetch_photos.py` từ máy có Internet để thử tải bốn ảnh, xác nhận ảnh mở được và chèn đường dẫn tương đối kèm credit vào bản Markdown. Không cần script để đọc chương hiện tại.

| Vị trí | Ảnh / tác giả | Giấy phép | Trang nguồn |
|---|---|---|---|
| 00.1 | ESP-01.jpg — SparkFun Electronics | CC BY 2.0 | https://commons.wikimedia.org/wiki/File:ESP-01.jpg |
| 00.2 | ESP32-Dieshot.jpg — Mikhail Svarichevsky (Zeptobars) | CC BY 3.0 | https://commons.wikimedia.org/wiki/File:ESP32-Dieshot.jpg |
| 00.3, Module | ESP32 Espressif ESP-WROOM-32 Shielded.jpg — Ubahnverleih | CC0 1.0 | https://commons.wikimedia.org/wiki/File:ESP32_Espressif_ESP-WROOM-32_Shielded.jpg |
| 00.3, Development board | ESP32 Espressif ESP-WROOM-32 Dev Board.jpg — Ubahnverleih | CC0 1.0 | https://commons.wikimedia.org/wiki/File:ESP32_Espressif_ESP-WROOM-32_Dev_Board.jpg |

Giấy phép: https://creativecommons.org/licenses/by/2.0/ ; https://creativecommons.org/licenses/by/3.0/ ; https://creativecommons.org/publicdomain/zero/1.0/ . Ảnh ESP-01 là ảnh minh họa loại module, không phải ảnh chụp sự kiện tháng 8/2014. Ảnh WROOM và board Classic là ảnh đại diện, không xác nhận cùng mã phần cứng với board mục tiêu. Ảnh board S3 và SuperMini chính xác nên lấy từ board thật của tác giả tại Chương 02, sau đó bổ sung nếu thích hợp.
