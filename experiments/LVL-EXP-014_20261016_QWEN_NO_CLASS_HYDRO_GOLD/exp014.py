"""LVL-EXP-014 — Qwen3-VL 2B / 4B hoi KHONG LOP ("defect on the cable"), box + point, 289 khung gold v1 hydro_sim.
Dung lai lvl.vlm_run.run / score (phan cham GOP = khong xet lop). Thang toa do lay tu EXP-002 (box) / EXP-004 (point):
cung model, cung dang dau ra -> khong chay lai B4.
  python scripts/run_exp.py LVL-EXP-014 -- python experiments/LVL-EXP-014_20261016_QWEN_NO_CLASS_HYDRO_GOLD/exp014.py
  --limit N (thu kho N luot dau / model / dang) · --form box|point"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402
from lvl.bench import cfg_load  # noqa: E402

RES = HERE / "results"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--form", choices=["box", "point"], action="append")
    a = ap.parse_args(argv)
    base = cfg_load(HERE / "config.yaml")
    tag = "dry_" if a.limit else ""
    for form in a.form or ["box", "point"]:
        f = base["forms"][form]
        c = dict(base, exp=f"LVL-EXP-014/{tag}{form}", prompt_template=f["prompt_template"])
        for m in c["models"]:
            k = m["key"]
            src = ROOT / "experiments" / f["coord_from"] / "results" / f"coord_check_{k}.json"
            cc = json.loads(src.read_text(encoding="utf-8"))
            cc["copied_from"] = src.relative_to(ROOT).as_posix()
            (RES / f"coord_check_{k}.json").write_text(json.dumps(cc, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"== {form} {k}: thang toa do {cc['chosen']} (tu {f['coord_from'][:11]})", flush=True)
            vlm_run.run(c, k, a.limit)
            vlm_run.score(c, k, a.limit)
            (RES / f"metrics_{k}.json").replace(RES / f"{tag}metrics_{form}_{k}.json")
            (RES / f"coord_check_{k}.json").replace(RES / f"coord_check_{form}_{k}.json")


if __name__ == "__main__":
    main()
