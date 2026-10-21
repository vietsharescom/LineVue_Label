"""LVL-EXP-040 — ghi SO THAT du an `linevue` cho o 1-5 qua module co san (FID-002 store / FID-003 gold / FID-005 decide).
  init_gold : o 1 `pipeline init` (7 lop Hydro + other, QD 69) · o 2 `gold.freeze` + `confirm_gold_ready` tung lop CO vet
              trong Gold LineVue v1 (lop khong co gold -> o DEFINED, ghi la phat hien)
  scored    : o 3-4 tep nhap (du doan Qwen / SAM 3 vua goi o exp040 cold_qwen / cold_sam) -> DRAFTED; tep cham
              (results/cold_score.json, tro dung sha nhap + gold) -> SCORED
  decide    : o 5 — quyet dinh YES / NO cua ANDY tung lop (--decisions tep JSON {class_id: "YES" | "NO"}) -> decide.record
  python scripts/run_exp.py LVL-EXP-040 -- python experiments/LVL-EXP-040_.../exp040_ledger.py init_gold [--root <ban sao>]"""
import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import decide, gold  # noqa: E402
from lvl.pipeline import open_project  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
BY = "Andy Phan"
RUNS = ROOT / "runs" / "LVL-EXP-040"


def _gold():
    gd = ROOT / C["data"]["gold_dir"]
    man = json.loads((gd / "gold_manifest.json").read_text(encoding="utf-8"))
    ann = json.loads((gd / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    if man["annotation_hash"] != C["data"]["gold_hash"]:
        raise SystemExit("Gold LineVue hash khac — dung")
    return man, ann


def init_gold(root=None):
    pl = open_project("linevue", root)
    out = {"init": pl.init(BY)}
    man, ann = _gold()
    mf = {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}
    images = {i: mf[i]["sha256"] for i in man["images"]}
    by_c = defaultdict(list)
    for a in ann:
        by_c[a["class_id"]].append(a)
    out["gold"] = {}
    for c in pl.cfg["classes"]:
        cid, dv = c["class_id"], c["definition_version"]
        A = by_c.get(cid, [])
        if not A:
            out["gold"][cid] = "KHONG CO GOLD -> o DEFINED (phat hien: may trang thai khong cho DEFINED -> nhanh NO)"
            continue
        if pl.log.state(cid, dv) != "DEFINED":
            out["gold"][cid] = f"da o {pl.log.state(cid, dv)} — bo qua"
            continue
        pos = sorted({a["image_id"] for a in A})
        units = {"units": {i: [i] for i in man["images"]}, "unit_note": "don vi = anh (Gold LineVue chua co don vi loi)",
                 "n_units_with_class": len(pos), "n_negative_units": len(man["images"]) - len(pos)}
        n = gold.freeze(pl.store, cid, dv, annotations=A, units_doc=units, images=images, gold_role="decision",
                        provenance={"gold_assisted": True, "data_role": "gold_dev",              # FID-008 v1.2 §3.10f (ghi bo sung)
                                    "candidate_sources": {"S1-S2 GPT": "EXP-037 / 038", "S3-S5 vung nong": "DINOv2 / PatchCore / AnomalyCLIP"},
                                    "reviewed_fraction": 0.85, "reviewer_saw_suggestions": True,
                                    "shown_sources": [{"name": "GPT A-box / cat cap x2"}, {"name": "vung nong S3-S5"}],
                                    "n_good": 5},                                            # V0 EXP-038: Andy 45 Anomaly / 5 Good
                        source=f"Gold LineVue v1 ({C['data']['gold_dir']}, hash {C['data']['gold_hash'][:16]})",
                        annotator=man["annotator"],
                        checklist={k: True for k in gold.CHECKLIST}, checked_by="Andy Phan (CVAT task 33, 50 / 50 anh — QD 67)",
                        limitations={"n_units": f"{len(pos)} anh co vet lop nay / 50 anh; don vi = anh",
                                     "not_represented": "chi 50 anh train_dev; 186 / 188 vet tu ung vien may (EXP-038 §6)",
                                     "uncertain": "chua xem lai 15 % (Andy #1124)"},
                        reviewer="Andy Phan", review_notes="dang ky lai Gold LineVue v1 vao kho du an cho LVL-EXP-040 (QD 77)")
        gold.confirm_gold_ready(pl.log, pl.store, cid, dv, n, BY)
        out["gold"][cid] = f"v{n} GOLD_READY — {len(A)} vet / {len(pos)} anh"
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


def scored(root=None):
    pl = open_project("linevue", root)
    sc = json.loads((HERE / "results/cold_score.json").read_text(encoding="utf-8"))
    q = [json.loads(x) for x in (RUNS / "cold_qwen.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    s = [json.loads(x) for x in (RUNS / "cold_sam.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    out = {}
    for c in pl.cfg["classes"]:
        cid, dv = c["class_id"], c["definition_version"]
        if pl.log.state(cid, dv) != "GOLD_READY":
            out[cid] = f"bo qua (trang thai {pl.log.state(cid, dv)})"
            continue
        qc = [r for r in q if r["class_id"] == cid]
        dp = pl.store.write_json("preds", f"{cid}/exp040_cold_drafts.json", {
            "exp": "LVL-EXP-040", "model": C["models"][0]["hf_id"] + " (box, hoi theo lop) -> facebook/sam3 (box)",
            "asked": bool(qc), "note": "" if qc else "lop khong hoi Qwen (khong co dinh nghia chuyen gia — 'other') -> nhap rong",
            "qwen": [{k: r.get(k) for k in ("image_id", "called_at", "sec", "boxes_xywh")} for r in qc],
            "sam3": [r for r in s if r["class_id"] == cid]}, cid, dv)
        pl.log.transition(cid, dv, "DRAFTED", "Claude (EXP-040, goi model that)", reason="o 3-4 Qwen -> SAM 3 tren Gold LineVue",
                          evidence=[dp])
        res = sc["classes"].get(cid, {"asked": False, "note": "khong hoi Qwen — lop khong co dinh nghia chuyen gia"})
        prop = sc["decide"].get(cid, {"proposal": "NO", "why": "khong hoi Qwen (khong co dinh nghia) -> khong co nhap"})
        gman = pl.store.path("gold", f"{cid}/v1/gold_manifest.json", key=gold.GOLD_KEY)
        spath = pl.store.write_json("scores", f"{cid}/exp040_cold_score.json", {
            "exp": "LVL-EXP-040", "draft_sha256": hashlib.sha256(dp.read_bytes()).hexdigest(),
            "gold_sha256": hashlib.sha256(gman.read_bytes()).hexdigest(), "unit_fallback": False,
            "metric": "box P / R / F1 @ IoU 0,5 (E10, VLM khong diem) — 0,3 phu", "result": res,
            "proposal": prop}, cid, dv)
        pl.log.transition(cid, dv, "SCORED", "Claude (EXP-040)", reason="cham Gold LineVue v1 (results/cold_score.json)", evidence=[spath])
        out[cid] = {"proposal": prop, "score_file": str(spath)}
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


def do_decide(path, root=None):
    pl = open_project("linevue", root)
    dec = json.loads(Path(path).read_text(encoding="utf-8"))
    out = {}
    for cid, d in dec["decisions"].items():
        dv = next(c["definition_version"] for c in pl.cfg["classes"] if c["class_id"] == cid)
        sp = pl.store.path("scores", f"{cid}/exp040_cold_score.json")
        r = json.loads(sp.read_text(encoding="utf-8"))
        m = r["result"].get("iou_0.5") or {}
        ev = pl.store.path("scores", f"{cid}/exp040_cold_eval.json")      # decide.record can gold_role; tep SCORED khong sua (sha da vao so)
        if not ev.exists():
            pl.store.write_json("scores", f"{cid}/exp040_cold_eval.json", {
                **r, "gold_role": "decision", "scored_file": str(sp.relative_to(pl.store.root)).replace("\\", "/"),
                "scored_sha256": hashlib.sha256(sp.read_bytes()).hexdigest(),
                "note": "ban sao tep cham SCORED + gold_role cho decide.record (QD 79)"}, cid, dv)
        out[cid] = pl.decide(cid, d, dec["by"], dec["reason"],
                             {"note": f"LVL-EXP-040 o 5: {dec.get('note', '')} | so cham: {r['proposal']['why']}",
                              "primary_metric": "precision @ IoU 0,5",
                              "value": m.get("precision")}, "exp040_cold_eval")
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["init_gold", "scored", "decide"])
    ap.add_argument("--root")
    ap.add_argument("--decisions", help="tep JSON {by, reason, decisions: {class_id: YES|NO}} (o 5, Andy)")
    a = ap.parse_args()
    if a.step == "init_gold":
        init_gold(a.root)
    elif a.step == "scored":
        scored(a.root)
    else:
        do_decide(a.decisions, a.root)
