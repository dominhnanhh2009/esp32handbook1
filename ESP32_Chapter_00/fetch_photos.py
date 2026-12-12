"""Optional editor utility. Fetch openly licensed photo originals from Wikimedia Commons.
Run with Python 3 on an Internet-connected computer. Existing Markdown remains intact
if downloading fails. No dependencies; no images are used as external render URLs.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from hashlib import md5
import re

ROOT = Path(__file__).resolve().parent
DOC = ROOT / 'chapter_00.md'
PHOTOS = [
 ('ESP-01', 'ESP-01.jpg', 'esp01.jpg', 'Module ESP-01 sử dụng ESP8266', 'Ảnh: SparkFun Electronics, CC BY 2.0. Ảnh đại diện loại module.'),
 ('ESP32-Dieshot', 'ESP32-Dieshot.jpg', 'esp32-dieshot.jpg', 'Die silicon ESP32', 'Ảnh: Mikhail Svarichevsky (Zeptobars), CC BY 3.0. Die ESP32, 2017.'),
 ('ESP-WROOM-32', 'ESP32 Espressif ESP-WROOM-32 Shielded.jpg', 'esp-wroom32.jpg', 'Module ESP-WROOM-32 có lớp che chắn RF', 'Ảnh: Ubahnverleih, CC0 1.0. Module đại diện.'),
 ('ESP32-Dev-Board', 'ESP32 Espressif ESP-WROOM-32 Dev Board.jpg', 'esp32-devboard.jpg', 'Development board ESP32 Classic', 'Ảnh: Ubahnverleih, CC0 1.0. Board đại diện.'),
]
text = DOC.read_text(encoding='utf-8')
for key, filename, out, alt, credit in PHOTOS:
    marker = '<!-- PHOTO: ' + key + ' -->'
    if marker not in text:
        continue
    title = filename.replace(' ', '_')
    h = md5(title.encode()).hexdigest()
    url = f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{quote(title)}'
    dest = ROOT / 'images' / out
    try:
        if not dest.exists():
            req = Request(url, headers={'User-Agent': 'ESP32HandbookPhotoFetcher/1.0 (educational image attribution; editor tool)'})
            with urlopen(req, timeout=60) as response:
                data = response.read(60 * 1024 * 1024 + 1)
            if len(data) > 60 * 1024 * 1024 or not data.startswith(b'\xff\xd8\xff') or not data.endswith(b'\xff\xd9'):
                raise ValueError('Unexpected or incomplete JPEG')
            dest.write_bytes(data)
        elif not (dest.read_bytes().startswith(b'\xff\xd8\xff') and dest.read_bytes().endswith(b'\xff\xd9')):
            raise ValueError('Existing file is not a complete JPEG')
        page = 'https://commons.wikimedia.org/wiki/File:' + quote(title)
        text = text.replace(marker, f'![{alt}](images/{out})\n\n*{credit} [Nguồn ảnh]({page}).*')
        DOC.write_text(text, encoding='utf-8')
        print('OK:', out)
    except Exception as exc:
        print('NOT DOWNLOADED:', filename, '-', exc)
