"""LVL-DS-002 — nhom vat ly `physical_unit_id` co ca anh good lan anomaly (phat hien khi thu kho label_audit, Andy #833).
Chi ve nhom thuoc train_fit / train_dev; nhom thuoc hold / test KHONG doc anh (FID-014 §0, §2.6 — RoleGuard).
Moi nhom: cap good <-> anomaly co dHash trung (ly do union-find gop nhom, manifest.physical_units bits = 0).
Chay tu goc repo: python docs/records/datasets/LVL-DS-002/fig_mixed_groups.py
-> figs/ds002_mixed_<nhom>.jpg + mixed_groups.json (danh sach anh = anh da lo, QD 45 b)."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from lvl import label_audit as la  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = ROOT / "data" / "clean" / "LineVue_v1"
OK_SPLIT = {"train_fit", "train_dev"}
W = 640                                     # be rong moi o (anh thu nho)
MAX_PAIRS = 4


def tile(path, text):
    im = cv2.imread(str(path))
    im = cv2.resize(im, (W, int(im.shape[0] * W / im.shape[1])), interpolation=cv2.INTER_AREA)
    cv2.rectangle(im, (0, 0), (W, 26), (0, 0, 0), -1)
    cv2.putText(im, text, (6, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return im


def main():
    m = json.loads((ROOT / "projects/linevue/split/v4/manifest.json").read_text(encoding="utf-8"))
    groups = la.group_table(m)
    mixed = {g: d for g, d in groups.items() if d["mixed_label"]}
    by_g = defaultdict(list)
    for r in m:
        if r["physical_unit_id"] in mixed:
            by_g[r["physical_unit_id"]].append(r)
    out, figs = [], HERE / "figs"
    figs.mkdir(exist_ok=True)
    for gid in sorted(mixed):
        rows = by_g[gid]
        split = mixed[gid]["split_role"]
        rec = {"group": gid, "split_role": split, "run": mixed[gid]["run"],
               "n_good": sum(r["label"] == "good" for r in rows), "n_anomaly": sum(r["label"] == "anomaly" for r in rows)}
        if split not in OK_SPLIT:
            rec["note"] = "tap khoa — khong doc anh, khong ve (FID-014 §0)"
            out.append(rec)
            continue
        goods = sorted((r for r in rows if r["label"] == "good"), key=lambda r: r["frame"])
        anoms = [r for r in rows if r["label"] == "anomaly"]
        pairs = []
        for g in goods:
            same = sorted((a for a in anoms if a["dhash"] == g["dhash"]), key=lambda a: abs(a["frame"] - g["frame"]))
            if same:
                pairs.append((g, same[0]))
        rec["pairs_dhash0"] = [{"good": g["image_id"], "anomaly": a["image_id"], "dhash": g["dhash"],
                                "frame_gap": abs(a["frame"] - g["frame"])} for g, a in pairs]
        rec["images"] = sorted(r["image_id"] for r in rows)
        shown = pairs[:MAX_PAIRS]
        if shown:
            rows_img = [np.hstack([tile(DATA / g["path"], f"GOOD f{g['frame']} {g['group_id']}"),
                                   tile(DATA / a["path"], f"ANOMALY f{a['frame']} {a['group_id']}")]) for g, a in shown]
            name = f"ds002_mixed_{gid.replace(':', '_')}.jpg"
            cv2.imwrite(str(figs / name), np.vstack(rows_img), [cv2.IMWRITE_JPEG_QUALITY, 85])
            rec["fig"] = f"figs/{name}"
        out.append(rec)
    (HERE / "mixed_groups.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in out:
        print(r["group"], r["split_role"], r["n_good"], r["n_anomaly"], len(r.get("pairs_dhash0", [])), r.get("fig", r.get("note")))


if __name__ == "__main__":
    main()
