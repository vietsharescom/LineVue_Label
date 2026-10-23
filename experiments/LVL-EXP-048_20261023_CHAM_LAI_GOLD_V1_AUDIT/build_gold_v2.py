"""Dung gold_linevue v2 = GT2 (QD 103, Andy #1501): gold_linevue v1 (188 vet, GIU NGUYEN) + 59 vet Andy xac nhan
`real_defect` / `loi_chua_ghi` trong audit mu F8.4 (EXP-045, CVAT task 37). Box vet them = box CUA NGUON (khong phai Andy ve),
lop `missed_defect` (co san trong danh sach lop v1), khong mask. Moi vet them mang provenance day du + co `inside_gold_box`
(19 vet nam trong box gold — dung de loc ra thuoc A_sens). Khong ghi de neu v2 da co.
  python experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/build_gold_v2.py"""
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import gold  # noqa: E402

V1 = ROOT / "projects" / "linevue" / "gold_linevue" / "v1"
V2 = ROOT / "projects" / "linevue" / "gold_linevue" / "v2"
E45 = ROOT / "runs" / "LVL-EXP-045"
F45 = ROOT / "experiments" / "LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1" / "results" / "f84.json"
V1_HASH = "b1467104c4ed2d1ea5b1cd124a6aed506efbec1cda5c1913d7f82bede92d6f96"
NAME = {"qwen_a11_vote2": "qwen_a11_vote2 (EXP-041)", "gpt_s2": "gpt_s2 (EXP-038)", "map_top3": "map_top3 (EXP-031/038)",
        "random": "random_cable_patch (EXP-045)"}


def main():
    if V2.exists():
        raise SystemExit(f"{V2} da co — khong ghi de (doi ten hoac xoa co duyet Andy)")
    a1 = json.loads((V1 / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    if gold.annotation_hash(a1) != V1_HASH:
        raise SystemExit("hash gold v1 khac — dung")
    m1 = json.loads((V1 / "gold_manifest.json").read_text(encoding="utf-8"))
    items = {t["audit_id"]: t for t in json.loads((E45 / "audit_items.json").read_text(encoding="utf-8"))["items"]}
    res = json.loads((E45 / "audit_result.json").read_text(encoding="utf-8"))["items"]
    task = json.loads((E45 / "cvat_task.json").read_text(encoding="utf-8"))
    incons = set(json.loads(F45.read_text(encoding="utf-8"))["consistency"]["loi_chua_ghi_inside_gold_box_ioa_0.5"])
    add = []
    for n, (k, t) in enumerate(sorted(items.items())):
        if not (res[k]["verdict"] == "real_defect" and res[k]["real_kind"] == "loi_chua_ghi"):
            continue
        add.append({"image_id": t["image_id"], "code": f"G2-{len(add) + 1:03d}", "class_id": "missed_defect",
                    "bbox": [round(float(v), 2) for v in t["box"]], "box_source": "audit_source_box", "mask": None,
                    "uncertain": False, "note": "vet gold v1 bo sot — Andy xac nhan (chi gan nhan, khong ve lai box)",
                    "shape_type": "rectangle",
                    "provenance": {"from_audit": k, "audit": "EXP-045 F8.4, CVAT task %d" % task["task_id"],
                                   "verdict": "real_defect", "real_kind": "loi_chua_ghi",
                                   "proposed_by": [NAME[s] for s in t["sources"]], "source_ids": t["source_ids"],
                                   "inside_gold_v1_box_ioa_0.5": k in incons, "box_drawn_by": "source (not Andy)",
                                   "decided_by": "Andy Phan"}})
    a2 = a1 + add
    V2.mkdir(parents=True)
    shutil.copyfile(V1 / "images.json", V2 / "images.json")
    (V2 / "annotations.json").write_text(json.dumps({"annotations": a2}, ensure_ascii=False, indent=1), encoding="utf-8")
    m2 = {**m1, "name": "Gold LineVue", "gold_version": "2", "parent": {"version": "1", "annotation_hash": V1_HASH},
          "decisions": ["QD 67", "QD 68", "QD 69", "QD 103"],
          "source": ("v1 (188 vet: AI de xuat GPT S1 / S2 + vung nong DINOv2 / PatchCore / AnomalyCLIP, SAM 3 mask, Andy xac minh "
                     "CVAT task 33) + 59 vet `missed_defect` tu audit mu F8.4 (EXP-045, CVAT task %d): box 'sai' cua Qwen A11_vote2 / "
                     "GPT S2 / ban do top 3 + 20 vung ngau nhien, an ten nguon, Andy gan real_defect + loi_chua_ghi" % task["task_id"]),
          "frozen_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "annotation_hash": gold.annotation_hash(a2),
          "n_annotations": len(a2), "n_added_from_audit": len(add),
          "added_inside_v1_box": sum(1 for x in add if x["provenance"]["inside_gold_v1_box_ioa_0.5"]),
          "added_small_lt_1500px2": sum(1 for x in add if x["bbox"][2] * x["bbox"][3] < 1500),
          "status": "TAM CHAP NHAN de di tiep (Andy #1501) — dev, khong doc lap; GT3 (ngau nhien, ve mu) se thay",
          "limitations": list(m1.get("limitations") or []) + [
              "59 vet them = box CUA NGUON (chu yeu Qwen, 46 / 59), Andy chi gan nhan — khong ve lai; 44 / 59 < 1.500 px²",
              "chi them duoc vet ma 3 nguon da audit de xuat -> nghieng ve Qwen A11_vote2 / GPT S2 / ban do",
              "19 vet them nam trong box v1 (IoA >= 0,5) — co the dem trung; loc bang provenance.inside_gold_v1_box_ioa_0.5",
              "chua co quy uoc co toi thieu 1 vet (cau hoi James V7)"]}
    (V2 / "gold_manifest.json").write_text(json.dumps(m2, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"v2": str(V2), "n": len(a2), "added": len(add), "hash": m2["annotation_hash"][:16]}), flush=True)


if __name__ == "__main__":
    main()
