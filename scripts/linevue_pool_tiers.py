"""LVL — bang TANG KHO Stage 1 LineVue truoc D5 (QD 157 viec (e); CONS-049 GPT T2 / Q8; CA-070): tho -> du dieu kien ->
co khung cap -> lo. Moi tang ghi so anh + so bi loai + ly do, de cac bao cao dung CHUNG mot mau so (RPT-033 '902' vs
RPT-034 v0.1 '1.170 / 504'). Chi doc tep da co, khong chon lo:
  projects/linevue/data/linevue_data_inventory.json (linevue_data_report.py) · manifest v4 · image_purpose.json ·
  valid_selection_v1.json (video VALID) · khung cap (cable_map EXP-044 / 054 / 056 + data/clean/LineVue_v1_cable)
Ra: projects/linevue/data/stage1_pool_tiers.json (+ in bang).
  python scripts/linevue_pool_tiers.py"""
import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "projects" / "linevue" / "data"
CABLE_MAPS = ["data/clean/LineVue_v1_cable/cable_map_full.csv", "runs/LVL-EXP-044/cable/cable_map_full.csv",
              "runs/LVL-EXP-054/cable/cable_map_full.csv", "runs/LVL-EXP-056/chinh_thuc/cable/cable_map_full.csv"]
OUT = DATA / "stage1_pool_tiers.json"


def _j(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def crops():
    have = set()
    for f in CABLE_MAPS:
        p = ROOT / f
        if p.exists():
            have |= {r["image_id"] for r in csv.DictReader(p.open(encoding="utf-8")) if r.get("crop_xyxy")}
    return have


def tiers():
    inv = {r["image_id"]: r for r in _j(DATA / "linevue_data_inventory.json")}
    v = _j(DATA / "splits" / "valid_selection_v1.json")
    vvid = sorted(v["valid_videos"])                       # khong dung `units` (gom ca video train)
    cr = crops()
    steps = [
        ("T0 vai trò dùng = train_fit", lambda r: r["vai_tro_dung"] == "train_fit"),
        ("T1 chưa người xét (su_that_nguoi = chua_xet)", lambda r: r["su_that_nguoi"] == "chua_xet"),
        ("T2 không nằm trong bộ / task người nào (kể cả task 39 chưa xét, lô s1b001 chưa pull)", lambda r: not r["bo_nguoi_xet"]),
        ("T3 không thuộc sổ mục đích ảnh (ảnh mẫu, I-gold, dev, độc lập…)", lambda r: r["muc_dich"] == "chua_xet"),
        ("T4 không thuộc video VALID (lấy vào train sẽ rò VALID)", lambda r: r["luot"] not in vvid),
        ("T5 có khung cáp (S0) — sinh được nháp ngay", lambda r: r["image_id"] in cr),
    ]
    cur = list(inv.values())
    out = []
    for name, keep in steps:
        nxt = [r for r in cur if keep(r)]
        out.append({"tang": name, "n": len(nxt), "loai": len(cur) - len(nxt),
                    "theo_luot_top5": dict(Counter(r["luot"] for r in nxt).most_common(5)),
                    "thu_muc_khach": dict(Counter(r["thu_muc_khach"] for r in nxt))})
        cur = nxt
    return {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "video_valid": vvid,
            "nguon": ["linevue_data_inventory.json", "valid_selection_v1.json", *CABLE_MAPS], "tang": out,
            "ghi_chu": "T4 = kho đủ điều kiện lô Stage 1 (D4 / D5 lấy không trùng); T5 = phần sinh nháp được ngay, "
                       "phần còn lại cần bước S0 (Qwen khung cáp). Lô cụ thể chọn bằng `pipeline select` (QĐ 149)."}


if __name__ == "__main__":
    t = tiers()
    OUT.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"video VALID: {t['video_valid']}")
    for s in t["tang"]:
        print(f"{s['n']:>6}  (-{s['loai']:>5})  {s['tang']}  · {s['thu_muc_khach']}")
    print("->", OUT.relative_to(ROOT))
