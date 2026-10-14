"""CT-018 (#298, FID-007 v1.3 §3.7b buoc 4): hydro_sim chuyen 7 lop sang definition_version 2 (`type` [box, point], FID-002 v1.1)
theo dung luong FID-002 / 003 / 005 — KHONG quyet lai E6:
  (1) hydro_gold.freeze: DEFINED dv 2 -> gold v2 tu CUNG nhan chuyen gia (kiem annotation_hash v2 == v1) -> GOLD_READY
  (2) e6_record_hydro_sim.run: DRAFTED -> SCORED (tep cham tu EXP-002 / 003 / 004 da chay) -> YES, ly do = KE THUA Andy #336
Andy #385 "Dong y toi lam buoc 4 (#298) ngay". Cau hinh `configs/projects/hydro_sim.project.yaml` phai da sua dv 2 + type truoc.
Chay tu goc repo:
  python scripts/ct018_dv2_hydro_sim.py --dry-run    # ban sao du an trong thu muc tam, kho that khong doi
  python scripts/ct018_dv2_hydro_sim.py              # ghi that (so su kien chi ghi them)
@req SRS-CS-001 SRS-CS-008"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import e6_record_hydro_sim as e6  # noqa: E402
from lvl import hydro_gold  # noqa: E402
from lvl.gold import GOLD_KEY  # noqa: E402
from lvl.store import ProjectStore, StateLog  # noqa: E402

CFG = ROOT / "configs" / "projects" / "hydro_sim.project.yaml"
DATA = ROOT / "data" / "raw" / "cableinspect_ad"
CHECKED_BY = "Andy Phan (#385; nhan chuyen gia da xac nhan #217, gold cach A #219 — cung nhan dv 1)"


def run(root: Path):
    raw, pc, _, store, _ = hydro_gold._load(CFG, root)
    if any(cl["definition_version"] != 2 or "point" not in (cl["type"] if isinstance(cl["type"], list) else [cl["type"]])
           for cl in pc["classes"]):
        raise SystemExit("cau hinh chua o dv 2 + type co point — sua yaml truoc")
    out = {"freeze": hydro_gold.freeze(CFG, DATA, root, CHECKED_BY)}
    same = {}
    for cl in pc["classes"]:
        c = cl["class_id"]
        m1 = json.loads(store.path("gold", f"{c}/v1/gold_manifest.json", key=GOLD_KEY).read_text(encoding="utf-8"))
        m2 = json.loads(store.path("gold", f"{c}/v2/gold_manifest.json", key=GOLD_KEY).read_text(encoding="utf-8"))
        same[c] = {"annotation_hash_equal": m1["annotation_hash"] == m2["annotation_hash"],
                   "dataset_manifest_hash_equal": m1["dataset_manifest_hash"] == m2["dataset_manifest_hash"],
                   "dv": [m1.get("definition_version"), m2.get("definition_version")]}
    if not all(v["annotation_hash_equal"] and v["dataset_manifest_hash_equal"] for v in same.values()):
        raise SystemExit(f"gold v2 KHAC v1 — dung: {same}")
    out["gold_v2_vs_v1"] = same
    e6.WHY = ("KE THUA Andy #336 ('toi muon cho e6 di tiep tat ca hien nay phai thu. khong chan gi het') cho definition_version 2 "
              "(#298 / CT-018, Andy #385): chi doi type -> [box, point]; cung nhan, cung gold, E6 #336 da xet box + point (EXP-004) "
              "— khong quyet lai (Andy #381)")
    e6.BY_SYS = "Claude (CT-018 ghi so dv 2, Andy #385)"
    out["e6"] = e6.run(root)
    sl = StateLog(store, pc)
    out["state"] = {cl["class_id"]: {"dv1": sl.state(cl["class_id"], 1), "dv2": sl.state(cl["class_id"], 2)} for cl in pc["classes"]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    real = ROOT / "projects"
    if a.dry_run:
        tmp = Path(tempfile.mkdtemp(prefix="ct018_dry_"))
        shutil.copytree(real / "hydro_sim", tmp / "hydro_sim", ignore=shutil.ignore_patterns("cache", "models", "preds_big"))
        root = tmp
    else:
        root = real
    try:
        r = run(root)
        print(json.dumps({k: r[k] for k in ("freeze", "gold_v2_vs_v1", "state")}, ensure_ascii=False, indent=1))
        for x in r["e6"]:
            print(*x, sep=" | ")
    finally:
        if a.dry_run:
            print("DRY-RUN tren", root, "(kho that khong doi)")
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    main()
