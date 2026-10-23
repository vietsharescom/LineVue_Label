"""LVL-EXP-048 §1c — kiem tinh hop ly cua ket qua audit (Andy #1498 "82 box sai ... nghe phi ly"). CPU, chi doc tep.
  ti trong box "sai" tren 50 anh gold_dev · co box (dien tich, canh dai) · phu tren dai cap · so voi vung ngau nhien
  · ty le "vet that" theo co box -> results/plausibility.json + .md
  python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/plaus048.py"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO")]
import exp041 as e41  # noqa: E402

from lvl import region_score as rs  # noqa: E402

E45 = ROOT / "runs" / "LVL-EXP-045"


def main():
    ims, images, _, gold = e41._ladder_ctx()
    gb = {i: [{"bbox": g["bbox"]} for g in v] for i, v in gold.items()}
    bacs = e41._ladder_bacs(ims, images)
    heat = e41._heat_preds(ims)
    S = {"qwen_a11_vote2": bacs["A11_vote2"]["preds"], "gpt_s2": e41._s2_preds(ims),
         "map_top3": {i: e41._nms([p for s in e41.HEAT for p in heat[s][i]], key=lambda p: -p["rank_pct"])[:3] for i in ims}}
    cab = {i: e41._cable_mask(i) for i in ims}
    cab_area = {i: int(cab[i].sum()) for i in ims}
    out = {"n_images": len(ims), "gold_boxes": sum(len(v) for v in gb.values()),
           "cable_area_px_median": int(np.median(list(cab_area.values()))), "sources": {}}
    items = json.loads((E45 / "audit_items.json").read_text(encoding="utf-8"))["items"]
    res = json.loads((E45 / "audit_result.json").read_text(encoding="utf-8"))["items"]
    for name, P in S.items():
        tot = fp = 0
        fp_area, tp_area, fp_imgs, cover = [], [], Counter(), []
        for i in ims:
            Pi = [p for p in P.get(i, []) if p["box"][2] > 0 and p["box"][3] > 0]
            m = {a for a, _, _ in rs._match(Pi, gb.get(i, []), rs.IOU_MAIN)}
            tot += len(Pi)
            mask = np.zeros_like(cab[i])
            for k, p in enumerate(Pi):
                x, y, w, h = [int(round(v)) for v in p["box"]]
                (tp_area if k in m else fp_area).append(w * h)
                if k not in m:
                    fp += 1
                    fp_imgs[i] += 1
                    mask[max(0, y):y + h, max(0, x):x + w] = True
            cover.append(float((mask & cab[i]).sum()) / max(1, cab_area[i]))
        out["sources"][name] = {"boxes": tot, "fp": fp, "fp_share_of_boxes": round(fp / tot, 3) if tot else None,
                                "fp_per_image": round(fp / len(ims), 2), "images_with_fp": len(fp_imgs),
                                "fp_box_area_median_px": int(np.median(fp_area)) if fp_area else None,
                                "tp_box_area_median_px": int(np.median(tp_area)) if tp_area else None,
                                "fp_cover_of_cable_mean": round(float(np.mean(cover)), 4)}
    g_area = [int(g["bbox"][2] * g["bbox"][3]) for v in gb.values() for g in v]
    out["gold_box_area_median_px"] = int(np.median(g_area))
    gm = np.zeros(1)
    cov = []
    for i in ims:
        m = np.zeros_like(cab[i])
        for g in gb.get(i, []):
            x, y, w, h = [int(round(v)) for v in g["bbox"]]
            m[max(0, y):y + h, max(0, x):x + w] = True
        cov.append(float((m & cab[i]).sum()) / max(1, cab_area[i]))
    out["gold_cover_of_cable_mean"] = round(float(np.mean(cov)), 4)
    # ty le vet that theo co box (muc audit)
    by = {}
    for t in items:
        a = t["box"][2] * t["box"][3]
        b = "nho <1.500 px²" if a < 1500 else ("vua 1.500–6.000" if a < 6000 else "lon ≥ 6.000")
        src = "random" if t["sources"] == ["random"] else ("co Qwen" if "qwen_a11_vote2" in t["sources"] else "khac")
        by.setdefault((src, b), Counter())[res[t["audit_id"]]["verdict"]] += 1
    out["real_rate_by_size"] = {f"{s}|{b}": {"n": sum(c.values()), "real": c["real_defect"],
                                             "rate": round(c["real_defect"] / sum(c.values()), 3)} for (s, b), c in sorted(by.items())}
    rnd = [t for t in items if t["sources"] == ["random"]]
    out["random_box_area_median_px"] = int(np.median([t["box"][2] * t["box"][3] for t in rnd]))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/plausibility.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                                    newline="\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
