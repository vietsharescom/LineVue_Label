"""LVL-EXP-048 §1d — bang GT chi tiet (Andy #1499): GT1 = gold_andy v1 (gold_dev) · GT2 = thuoc A sang nay (GT1 + vet them).
CPU, chi doc tep. -> results/gt_summary.json + results/gt2_added_list.csv (du 59 dong) + bang md in ra
  python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/gt_list048.py"""
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = ROOT / "projects" / "linevue" / "gold_linevue" / "v1"
E45 = ROOT / "runs" / "LVL-EXP-045"
F45 = ROOT / "experiments" / "LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1" / "results" / "f84.json"
BUCKETS = ((0, 1500, "rất nhỏ < 1.500 px² (< ~39 × 39)"), (1500, 6000, "vừa 1.500–6.000"), (6000, 30000, "lớn 6.000–30.000"),
           (30000, 10 ** 9, "rất lớn ≥ 30.000"))
NAME = {"qwen_a11_vote2": "Qwen", "gpt_s2": "GPT S2", "map_top3": "bản đồ", "random": "ngẫu nhiên"}


def bucket(a):
    return next(n for lo, hi, n in BUCKETS if lo <= a < hi)


def main():
    ann = json.loads((P / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    items = {t["audit_id"]: t for t in json.loads((E45 / "audit_items.json").read_text(encoding="utf-8"))["items"]}
    res = json.loads((E45 / "audit_result.json").read_text(encoding="utf-8"))["items"]
    incons = set(json.loads(F45.read_text(encoding="utf-8"))["consistency"]["loi_chua_ghi_inside_gold_box_ioa_0.5"])
    gt1 = [{"area": a["bbox"][2] * a["bbox"][3], "class": a["class_id"], "w": a["bbox"][2], "h": a["bbox"][3],
            "box_from": a.get("box_source"), "src": "+".join(sorted(a["provenance"].get("candidate_sources") or [])) or "Andy vẽ"}
           for a in ann]
    added = [{"audit_id": k, "image_id": t["image_id"], "box": [round(v, 1) for v in t["box"]], "w": round(t["box"][2]),
              "h": round(t["box"][3]), "area": round(t["box"][2] * t["box"][3]), "sources": "+".join(NAME[s] for s in t["sources"]),
              "inside_gold_box": k in incons} for k, t in sorted(items.items())
             if res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi"]
    summ = {"GT1_gold_andy": {"n": len(gt1), "by_size": dict(Counter(bucket(g["area"]) for g in gt1)),
                              "by_class": dict(Counter(g["class"] for g in gt1).most_common()),
                              "box_from": dict(Counter(g["box_from"] for g in gt1)),
                              "median_wh": [sorted(g["w"] for g in gt1)[len(gt1) // 2], sorted(g["h"] for g in gt1)[len(gt1) // 2]]},
            "GT2_added": {"n": len(added), "by_size": dict(Counter(bucket(g["area"]) for g in added)),
                          "by_source": dict(Counter(g["sources"] for g in added)), "inside_gold_box": sum(g["inside_gold_box"] for g in added),
                          "median_wh": [sorted(g["w"] for g in added)[len(added) // 2], sorted(g["h"] for g in added)[len(added) // 2]]},
            "rulers": {"GT1 = gold v1": len(gt1), "GT2 = A": len(gt1) + len(added),
                       "A_sens": len(gt1) + sum(not g["inside_gold_box"] for g in added),
                       "A_strict": len(gt1) + sum(not g["inside_gold_box"] and g["area"] >= 1500 for g in added)}}
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "gt_summary.json").write_text(json.dumps(summ, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    with (out / "gt2_added_list.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["audit_id", "image_id", "box", "w", "h", "area", "sources", "inside_gold_box"])
        w.writeheader()
        w.writerows(added)
    print(json.dumps(summ, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
