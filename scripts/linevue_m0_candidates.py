"""Loc anh LineVue cho Andy tang mau lop hiem (discoloration · bong_ram · deposit son / keo · spaced) — FID-018 §3.1 D4 / lo M0.
Chi lay `train_fit` CHUA nguoi xet (khong co trong so muc dich QD 118) -> moi group_id (cum khung) 1 anh, seed co dinh ->
tam anh nho danh so de Andy luot nhanh. KHONG dung model chon anh, KHONG dong vao thuoc / gold / hold / test.
  python scripts/linevue_m0_candidates.py [--per-sheet 16] [--seed 20261024]
Ra (ngoai git): projects/linevue/data/m0_candidates/{candidates.csv, sheet_NN.jpg, README.txt}"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import exp041 as e41  # noqa: E402

OUT = ROOT / "projects" / "linevue" / "data" / "m0_candidates"
PURPOSE = ROOT / "projects" / "linevue" / "data" / "labels" / "image_purpose.json"
TW, TH, COLS = 192, 580, 10            # dai cap (crop_xyxy cua ban do cap) phong ~0,54x — thay o mau / son ro hon ca khung
FALLBACK = (780, 0, 1140, 1080)        # anh chua co trong ban do cap: dai giua khung (cap LineVue thuong o x ~ 800-1150)


def cable_crops():
    """image_id -> crop_xyxy dai cap (LVL-DS-002 cable_map_full.csv); thieu -> None (dung ca khung)."""
    p = ROOT / e41.C["data"]["cable_map"]
    with p.open(encoding="utf-8") as fh:
        return {r["image_id"]: json.loads(r["crop_xyxy"]) for r in csv.DictReader(fh) if r.get("crop_xyxy")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-sheet", type=int, default=20)
    ap.add_argument("--seed", type=int, default=20261024)
    ap.add_argument("--role", default="train_fit", choices=["train_fit", "train_dev"])   # chi vai tro train — khong bao gio hold / test
    ap.add_argument("--all", action="store_true", help="moi anh (khong 1 / cum) — cho lop rat hiem nhu spaced")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    global OUT
    if a.out:
        OUT = ROOT / a.out
    mf = e41.manifest()
    seen = {r["image_id"] for r in json.loads(PURPOSE.read_text(encoding="utf-8"))["items"]}
    pool = [r for r in mf.values() if r["role"] == a.role and r["image_id"] not in seen]
    rng = random.Random(a.seed)
    by_g = {}
    for r in sorted(pool, key=lambda r: r["image_id"]):
        by_g.setdefault(r["group_id"], []).append(r)
    pick = [r for _, v in sorted(by_g.items()) for r in v] if a.all else [rng.choice(v) for _, v in sorted(by_g.items())]
    pick.sort(key=lambda r: (r["run"], r["frame"]))                     # theo video -> Andy thay boi canh lien tuc
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    crops = cable_crops()
    rows, n_sheet = [], 0
    for s in range(0, len(pick), a.per_sheet):
        n_sheet += 1
        part = pick[s:s + a.per_sheet]
        sheet = Image.new("RGB", (COLS * TW, -(-len(part) // COLS) * TH), "black")
        d = ImageDraw.Draw(sheet)
        for k, r in enumerate(part):
            no = s + k + 1
            im = Image.open(ROOT / e41.C["data"]["root"] / r["path"]).convert("RGB")
            im = im.crop(tuple(crops.get(r["image_id"], FALLBACK)))
            im = im.resize((TW, TH))
            x, y = (k % COLS) * TW, (k // COLS) * TH
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + 64, y + 32], fill="black")
            d.text((x + 6, y + 3), str(no), fill="yellow", font=font)
            d.rectangle([x, y, x + TW - 1, y + TH - 1], outline="gray")
            rows.append({"so": no, "sheet": f"sheet_{n_sheet:02d}.jpg", "image_id": r["image_id"], "run": r["run"],
                         "group_id": r["group_id"], "thu_muc_khach": r["folder"], "path": r["path"],
                         "cat_cap": r["image_id"] in crops})
        sheet.save(OUT / f"sheet_{n_sheet:02d}.jpg", quality=88)
    with (OUT / "candidates.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    runs = sorted({r["run"] for r in pick})
    (OUT / "README.txt").write_text(
        f"FID-018 lo M0 — ung vien tang mau lop hiem. {a.role} chua xet: {len(pool)} anh / {len(by_g)} cum -> {len(pick)} anh "
        f"({'moi anh' if a.all else '1 / cum'}, seed {a.seed}), {len(runs)} video, {n_sheet} tam x {a.per_sheet}.\n"
        "Andy: luot tam, ghi SO anh co: D = discoloration (o mau / oxy hoa / bong son) · B = bong ram dam · "
        "S = son / keo (deposit) · P = spaced strand. Vd: 12 D, 40 B S. So -> image_id o candidates.csv.\n",
        encoding="utf-8")
    print(json.dumps({"pool": len(pool), "groups": len(by_g), "picked": len(pick), "runs": len(runs), "sheets": n_sheet,
                      "by_folder": {f: sum(r["folder"] == f for r in pick) for f in ("anomaly", "good")}, "out": str(OUT)}))


if __name__ == "__main__":
    main()
