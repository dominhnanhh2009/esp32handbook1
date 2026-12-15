"""Tải ảnh Wikimedia Commons gốc và chèn vào chapter_05.md.

Chạy bằng Python 3 trên máy có Internet, hoặc lưu ảnh gốc thủ công vào
images/ rồi chạy lại. Không cần thư viện ngoài; kiểm tra SHA-1 của file gốc.
Không thay đổi Markdown nếu ảnh tương ứng chưa tải thành công.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from hashlib import sha1
from urllib.parse import quote
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parent
DOC = ROOT / "chapter_05.md"
IMAGES = ROOT / "images"
PHOTOS = [
    {
        "key": "05-P01", "title": "Prusa_i3_-_RepRap_3D_printer_printing.jpg",
        "url": "https://upload.wikimedia.org/wikipedia/commons/6/6c/Prusa_i3_-_RepRap_3D_printer_printing.jpg",
        "out": "05-01-prusa-i3.jpg",
        "sha1": "030844c68b2c895cb348572fe3376f7bfbe81a20",
        "alt": "Máy in 3D Prusa i3 đang in một chiếc lọ",
        "caption": "Hình 05.1 — Máy in 3D Prusa i3 thuộc dự án RepRap đang hoạt động, năm 2013. Ảnh: John Abella.",
        "license": "CC BY 2.0", "license_url": "https://creativecommons.org/licenses/by/2.0/",
    },
    {
        "key": "05-P02", "title": "RampsyArduinoMega.JPG",
        "url": "https://upload.wikimedia.org/wikipedia/commons/7/78/RampsyArduinoMega.JPG",
        "out": "05-07-ramps-mega.jpg",
        "sha1": "77632da3a0f4d250b6e77b951cfca833847b2f57",
        "alt": "Arduino Mega 2560 với board RAMPS 1.4",
        "caption": "Hình 05.7 — Arduino Mega 2560 và RAMPS 1.4, một tổ hợp bo mạch điều khiển từng được sử dụng phổ biến trong cộng đồng máy in 3D RepRap. Ảnh: Adanzinho.",
        "license": "CC BY-SA 4.0", "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
    },
]


def validate(data, expected):
    if not data.startswith(b"\xff\xd8\xff") or not data.endswith(b"\xff\xd9"):
        raise ValueError("Tệp không phải JPEG hoàn chỉnh")
    if sha1(data).hexdigest() != expected:
        raise ValueError("SHA-1 không khớp ảnh gốc Wikimedia Commons")


def main():
    IMAGES.mkdir(exist_ok=True)
    text = DOC.read_text(encoding="utf-8")
    failed = 0
    for p in PHOTOS:
        marker = f'<!-- PHOTO: {p["key"]} -->'
        dest = IMAGES / p["out"]
        try:
            if dest.exists():
                validate(dest.read_bytes(), p["sha1"])
            else:
                req = Request(p["url"], headers={"User-Agent": "ESP32HandbookPhotoFetcher/1.0 (educational image attribution; editor tool)"})
                with urlopen(req, timeout=45) as response:
                    data = response.read(30 * 1024 * 1024 + 1)
                if len(data) > 30 * 1024 * 1024:
                    raise ValueError("Tệp vượt giới hạn kích thước")
                validate(data, p["sha1"])
                with NamedTemporaryFile(dir=IMAGES, delete=False) as f:
                    f.write(data)
                    tmp = Path(f.name)
                tmp.replace(dest)
            if marker in text:
                page = "https://commons.wikimedia.org/wiki/File:" + quote(p["title"])
                image = f'![{p["alt"]}](images/{p["out"]})'
                credit = f'*{p["caption"]} [{p["license"]}]({p["license_url"]}). [Nguồn ảnh]({page}).*'
                text = text.replace(marker, image + "\n\n" + credit, 1)
                DOC.write_text(text, encoding="utf-8")
            print("OK:", dest.name)
        except Exception as exc:
            failed += 1
            print("CHUA TAI DUOC:", p["title"], "-", exc)
            print("URL goc:", p["url"])
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
