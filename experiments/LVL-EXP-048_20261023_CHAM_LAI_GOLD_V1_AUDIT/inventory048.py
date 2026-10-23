"""LVL-EXP-048 §1b — bang nguon goc du lieu (Andy #1496), CPU, chi doc tep. -> results/inventory.json + inventory.md
  (1) phep chia LineVue v4 + vai tro F0 · (2) gold_andy v1 chi tiet · (3) 59 vet them (thuoc A) theo nguon de xuat
  python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/inventory048.py"""
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = ROOT / "projects" / "linevue"


def main():
    mf = json.loads((P / "split/v4/manifest.json").read_text(encoding="utf-8"))
    gm = json.loads((P / "gold_linevue/v1/gold_manifest.json").read_text(encoding="utf-8"))
    ann = json.loads((P / "gold_linevue/v1/annotations.json").read_text(encoding="utf-8"))["annotations"]
    imgs = json.loads((P / "gold_linevue/v1/images.json").read_text(encoding="utf-8"))
    imgs = imgs if isinstance(imgs, dict) else {x["image_id"]: x for x in imgs}
    gd = set(gm["images"])
    roles = {}
    for r in mf:
        role = "gold_dev (⊂ train_dev)" if r["image_id"] in gd else r["role"]
        roles.setdefault(role, []).append(r)
    split = {k: {"images": len(v), "anomaly_khach": sum(r["label"] == "anomaly" for r in v),
                 "good_khach": sum(r["label"] == "good" for r in v), "runs": len({r["run"] for r in v}),
                 "units": len({r["physical_unit_id"] for r in v})} for k, v in sorted(roles.items())}
    f0 = json.loads((P / "f0/f0_report.json").read_text(encoding="utf-8")) if (P / "f0/f0_report.json").exists() else {}
    src = Counter()
    for a in ann:
        s = set(a["provenance"].get("candidate_sources") or [])
        gpt, mp, other = bool(s & {"S1", "S2"}), bool(s & {"S3", "S4", "S5"}), bool(s & {"S6", "S7"})
        src["chỉ GPT (S1/S2)" if gpt and not mp else "chỉ bản đồ (S3–S5)" if mp and not gpt else
            "GPT + bản đồ" if gpt and mp else "RF-DETR / M2F (S6/S7)" if other else "Andy tự vẽ"] += 1
    gold = {"images": len(gd), "andy_good": sum(str(imgs.get(i, {}).get("andy_label")).lower() == "good" for i in gd),
            "images_with_box": len({a["image_id"] for a in ann}), "boxes": len(ann),
            "by_class": dict(Counter(a["class_id"] for a in ann).most_common()), "by_source": dict(src),
            "from_candidate": sum(bool(a["provenance"].get("from_candidate")) for a in ann),
            "hash": gm.get("annotation_hash") or None}
    E = ROOT / "runs/LVL-EXP-045"
    items = {t["audit_id"]: t for t in json.loads((E / "audit_items.json").read_text(encoding="utf-8"))["items"]}
    res = json.loads((E / "audit_result.json").read_text(encoding="utf-8"))["items"]
    name = {"qwen_a11_vote2": "Qwen A11_vote2", "gpt_s2": "GPT S2", "map_top3": "bản đồ top 3", "random": "ngẫu nhiên"}
    added, verdict = Counter(), {}
    for k, t in items.items():
        srcs = " + ".join(sorted(name[s] for s in t["sources"]))
        verdict.setdefault(srcs, Counter())[(res[k]["verdict"], res[k]["real_kind"])] += 1
        if res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi":
            added[srcs] += 1
    out = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "split_v4": split,
           "f0_roles": f0.get("check", {}).get("roles") or None, "gold_andy_v1": gold,
           "audit_items_by_source": {k: sum(v.values()) for k, v in verdict.items()},
           "audit_verdict_by_source": {k: {f"{a}|{b}": n for (a, b), n in v.items()} for k, v in verdict.items()},
           "added_59_by_source": dict(added), "n_added": sum(added.values())}
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/inventory.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                                                 newline="\n")
    L = ["| Vai trò (v4) | Ảnh | anomaly / good (nhãn khách) | Lượt quay | Đơn vị vật lý |", "|---|---|---|---|---|"]
    L += [f"| {k} | {v['images']} | {v['anomaly_khach']} / {v['good_khach']} | {v['runs']} | {v['units']} |" for k, v in split.items()]
    L += ["", f"gold_andy v1: {gold['images']} ảnh ({gold['andy_good']} Andy gắn Good) · {gold['boxes']} box trên "
              f"{gold['images_with_box']} ảnh · theo lớp {gold['by_class']} · theo nguồn ứng viên {gold['by_source']}", "",
          "| Nguồn đề xuất của mục audit | Mục | → vết thêm (loi_chua_ghi) |", "|---|---|---|"]
    L += [f"| {k} | {sum(v.values())} | {added.get(k, 0)} |" for k, v in sorted(verdict.items(), key=lambda x: -sum(x[1].values()))]
    (HERE / "results/inventory.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
