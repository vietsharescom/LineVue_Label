"""Andy #1033: tap trung bao cao tong du an ve thu muc RPT-019. CHEP (khong di chuyen / xoa) tep Word BAN MOI NHAT (so phien ban
lon nhat) cua cac bao cao tong cu vao bao_cao_tong_cu/ + ghi bao_cao_tong_cu/MANIFEST.md (nguon, sha256, kich thuoc).
Chep lai khi co ban moi hon; tep da co cung sha256 thi bo qua.
  python docs/records/reports/LVL-RPT-019_20261019_BAO_CAO_TONG_DU_AN/gom_bao_cao_cu.py"""
import hashlib
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "bao_cao_tong_cu"
REPORTS = ("001", "004", "011", "012", "014", "015", "016", "017")


def ver_key(p):
    m = re.search(r"_v(\d+)\.(\d+)", p.name)
    return (int(m.group(1)), int(m.group(2))) if m else (-1, -1)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for r in REPORTS:
        d = next((ROOT / "docs/records/reports").glob(f"LVL-RPT-{r}_*"))
        cands = [p for p in d.glob("*.docx") if "_EN" not in p.name and not p.name.startswith("~$") and re.search(r"_v\d+\.\d+\.docx$", p.name)]
        if not cands:
            rows.append((r, "(không có Word)", "", "", ""))
            continue
        src = max(cands, key=ver_key)
        dst = OUT / src.name
        if not dst.exists() or sha(dst) != sha(src):
            shutil.copy2(src, dst)
        rows.append((r, src.name, str(src.relative_to(ROOT)).replace("\\", "/"), sha(src)[:16], f"{src.stat().st_size // 1024:,}"))
    md = ["# Bản sao Word mới nhất của các báo cáo tổng cũ — tập trung tại RPT-019 (Andy #1033)",
          "> Bản **chép** (không di chuyển / xoá bản gốc). Nguồn chuẩn vẫn là thư mục gốc của từng báo cáo. Sinh bởi `gom_bao_cao_cu.py`.", "",
          "| Báo cáo | Tệp (bản số lớn nhất) | Nguồn gốc | sha256 (16) | KB |", "|---|---|---|---|---|"]
    md += [f"| RPT-{r} | {n} | `{s}` | {h} | {k} |" for r, n, s, h, k in rows]
    (OUT / "MANIFEST.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
