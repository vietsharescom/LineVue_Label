"""In metadata ben trong tep anh LineVue (EXIF, info, mode, kich thuoc, ngay tep) — kiem anh co ghi luot / khung / thoi gian khong.
Chay: python scripts/linevue_image_meta.py <ten_tep_tuong_doi_trong_data/raw/LineVue data> [...]
@req D-08"""
import sys
from datetime import datetime
from pathlib import Path

from PIL import ExifTags, Image

SRC = Path(__file__).resolve().parents[1] / "data" / "raw" / "LineVue data"
for rel in sys.argv[1:]:
    p = SRC / rel
    with Image.open(p) as im:
        exif = {ExifTags.TAGS.get(k, k): v for k, v in im.getexif().items()}
        print(rel)
        print("  format / mode / size:", im.format, im.mode, im.size)
        print("  info keys:", {k: (v if len(str(v)) < 80 else str(v)[:80] + "...") for k, v in im.info.items()})
        print("  exif:", exif or "(trong)")
        print("  ngay sua tep:", datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds"))
