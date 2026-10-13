"""E6 hydro_sim — ghi quyet dinh "Good enough?" cua Andy cho 7 lop theo dung luong FID-002 / FID-005:
GOLD_READY -> DRAFTED (bang chung: nhap Qwen box -> SAM 3 tren gold, EXP-003 tang b, 2B + 4B)
-> SCORED (tep cham score_mask.write_evaluation, so lay tu EXP-002 / 003 / 004 da chay — KHONG cham lai model)
-> decide.record YES (tro toi tep cham 2B).
Andy #336 (2026-10-12): "cho e6 di tiep tat ca hien nay phai thu. khong chan gi het" -> YES ca 7 lop;
Andy #337: "Ghi ca hai, pilot so" -> tep cham cho ca 2B va 4B; quyet dinh tro 2B (EXP-002 C2: 4B khong hon 2B, 2B nhanh hon).
Chay tu goc repo ($env:PYTHONPATH='src'):
  python scripts/e6_record_hydro_sim.py --dry-run   # ban sao du an trong thu muc tam, khong dong kho that
  python scripts/e6_record_hydro_sim.py             # ghi that
@req SRS-CS-008 SRS-CS-009"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import decide, hydro_gold, score_mask  # noqa: E402
from lvl.store import ProjectStore, StateLog  # noqa: E402

CFG = ROOT / "configs" / "projects" / "hydro_sim.project.yaml"
E2 = ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "results"
E3 = ROOT / "experiments" / "LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO"
E4 = ROOT / "experiments" / "LVL-EXP-004_20261012_QWEN_POINT_HYDRO_GOLD" / "results"
MODELS = ("2b", "4b")
DECIDE_MODEL = "2b"
WHY = "Andy #336: 'toi muon cho e6 di tiep tat ca hien nay phai thu. khong chan gi het'"
BY_SYS = "Claude (E6 ghi so, Andy #336 / #337)"


def J(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def run(projects_root: Path):
    raw, pc, scfg, store, _ = hydro_gold._load(CFG, projects_root)
    sl = StateLog(store, pc)
    tb = J(E3 / "results" / "tier_b.json")
    m2 = {m: J(E2 / f"metrics_qwen3vl_{m}.json") for m in MODELS}
    m4 = {m: J(E4 / f"metrics_qwen3vl_{m}.json") for m in MODELS}
    sam_rev = J(E3 / "results" / "run1_manifest.json")["model_revision"]
    out = []
    for cl in pc["classes"]:
        cid, dv, name = cl["class_id"], cl["definition_version"], cl["name"]
        state = sl.state(cid, dv)
        if state != "GOLD_READY":
            raise SystemExit(f"{cid}: dang o {state}, can GOLD_READY — dung (khong ghi de)")
        drafts = {m: store.path("preds", cid, f"sam3_exp003_b_qwen3vl_{m}.jsonl") for m in MODELS}
        for m, p in drafts.items():
            if not p.exists():
                raise SystemExit(f"thieu nhap {p}")
        sl.transition(cid, dv, "DRAFTED", BY_SYS, reason="nhap Qwen3-VL box -> SAM 3 tren gold v1 (EXP-003 tang b, 2B + 4B)",
                      evidence=[drafts[m] for m in MODELS])
        # gold qua duong duy nhat (read_for_scoring, co ghi so doc) — chi lay meta, khong cham lai
        _, meta = score_mask.load_gold(store, cid, dv, "E6: ghi tep cham tu EXP-002/003/004 da chay (khong cham lai)", "e6_record")
        evs = {}
        for m in MODELS:
            b = tb[f"qwen3vl_{m}"]["per_class"][cid]
            raw_mo = b.get("mask_obb_fid005_raw", {})
            results = {"mask": raw_mo.get("mask", "khong co khung gold co mask"), "obb": raw_mo.get("obb", "khong co"),
                       "counts": raw_mo.get("counts"), "warning": raw_mo.get("warning")}
            perf = m2[m]["perf"]
            model = {"id": f"qwen3vl_{m}+sam3", "vlm": perf.get("hf_id"), "vlm_revision": perf.get("revision"),
                     "quant": perf.get("quant"), "segmenter": "facebook/sam3", "segmenter_revision": sam_rev}
            box = {"vlm_box_exp002": m2[m]["gold_v1"]["per_class"][name],
                   "box_from_sam3_mask_exp003b": b["sam_helps_box"],
                   "vlm_point_exp004": m4[m]["gold_v1"]["per_class"][name],
                   "note": "so lay tu tep ket qua EXP da chay; khong cham lai"}
            evs[m] = score_mask.write_evaluation(store, cl, meta, results=results, model=model, prompt=cl["prompts"][0],
                                                 selection_set="dev", draft_path=drafts[m], unit_fallback=pc["unit_fallback"],
                                                 box_results=box)
        sl.transition(cid, dv, "SCORED", BY_SYS, reason="tep cham EXP-002/003/004 (2B + 4B)",
                      evidence=[evs[m]["path"] for m in MODELS])
        f1 = m2[DECIDE_MODEL]["gold_v1"]["per_class"][name]
        dec = decide.record(sl, cid, dv, "YES", by="Andy Phan", reason=WHY,
                            basis={"note": "E6 YES ca 7 lop de thu (khong chan); lop nao nhap lam cham se ve gan tu dau theo "
                                           "FID-006 §3.4. Pilot so them 4B tren TRAIN (Andy #337). So theo lop chi mo ta (1-5 nhom don vi).",
                                   "primary_metric": "box F1 @ IoU 0,3 theo lop (EXP-002, 2B)", "value": f1["f1"],
                                   "ci95": f1.get("f1_ci95")},
                            evaluation_id=evs[DECIDE_MODEL]["evaluation_id"], model_id=f"qwen3vl_{DECIDE_MODEL}+sam3")
        out.append((cid, sl.state(cid, dv), evs["2b"]["evaluation_id"], evs["4b"]["evaluation_id"], dec["hash"][:12]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    real = ROOT / "projects"
    if a.dry_run:
        tmp = Path(tempfile.mkdtemp(prefix="e6_dry_"))
        shutil.copytree(real / "hydro_sim", tmp / "hydro_sim", ignore=shutil.ignore_patterns("cache"))
        root = tmp
    else:
        root = real
    for r in run(root):
        print(*r, sep=" | ")
    if a.dry_run:
        print("DRY-RUN tren", root, "(kho that khong doi)")
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
