"""P0' lam sach LineVue (FID-011 v2.2, LVL-RPT-014 §1): data/raw/LineVue data -> data/clean/LineVue_v1 (KHONG sua raw).
- Trung tuyet doi: giu 1 anh / bo (so khung nho nhat; khong co khung -> so thu tu nho nhat), bo phan con lai.
- PNG mang duoi .jpg (old_defect_folder): bo kenh alpha (toan 255) -> JPEG RGB chat luong 95, GIU CO GOC (khong phong to / dem vien).
- Anh khac: hardlink (cung o dia, khong ton dung luong, byte giong het).
Ghi clean_map.csv (raw -> clean, sha256 hai phia, hanh dong). Khong ghi de neu thu muc dich da co.
Chay: python scripts/linevue_clean.py
@req D-07 D-08"""
import csv
import hashlib
import os
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import manifest as mf  # noqa: E402

RAW = ROOT / "data" / "raw" / "LineVue data"
OUT = ROOT / "data" / "clean" / "LineVue_v1"


def sha(p):
    return mf.sha256_file(p)


def main():
    if OUT.exists():
        sys.exit(f"{OUT} da ton tai — bo sach v1 khong sinh lai; doi ten v2 neu that su can")
    files = sorted(f for f in RAW.rglob("*") if f.is_file())
    info = []
    for f in files:
        p = mf.parse_name(f.stem)
        info.append({"f": f, "sha": sha(f), "frame": p["frame"], "idx": p["idx"]})
    by_sha = defaultdict(list)
    for r in info:
        by_sha[r["sha"]].append(r)
    keep_of = {}
    for rs in by_sha.values():
        rs.sort(key=lambda r: (r["frame"] if r["frame"] is not None else -1, r["idx"] if r["idx"] is not None else -1, r["f"].name))
        for r in rs:
            keep_of[r["f"]] = rs[0]["f"]
    rows = []
    for r in info:
        f = r["f"]
        rel = f.relative_to(RAW)
        row = {"raw_path": rel.as_posix(), "raw_sha256": r["sha"], "clean_path": "", "clean_sha256": "", "action": "",
               "duplicate_of": ""}
        if keep_of[f] != f:
            row["action"], row["duplicate_of"] = "drop_duplicate", keep_of[f].relative_to(RAW).as_posix()
            rows.append(row)
            continue
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(f) as im:
            fmt, mode = im.format, im.mode
            if fmt != "JPEG" or mode != "RGB":
                if mode == "RGBA":
                    lo, _ = im.getchannel("A").getextrema()
                    if lo != 255:
                        sys.exit(f"{rel}: alpha khong toan 255 — dung lai, can quyet dinh")
                im.convert("RGB").save(dst, "JPEG", quality=95, subsampling=0)
                row["action"] = f"convert_{fmt}_{mode}_to_JPEG_RGB_q95"
            else:
                os.link(f, dst)
                row["action"] = "hardlink"
        row["clean_path"], row["clean_sha256"] = rel.as_posix(), sha(dst)
        rows.append(row)
    with (OUT / "clean_map.csv").open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter(r["action"] for r in rows))
    print("anh sach:", sum(1 for r in rows if r["clean_path"]), "->", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
