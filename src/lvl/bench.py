"""Chay LVL-EXP-001 / 002 theo config.yaml (LVL-FID-001 §3.3 bench/run). Goi qua scripts/run_exp.py de tu ghi RUN_INFO.
  python -m lvl.bench calibrate|rescore|coordcheck|run|score --config <config.yaml> [--model KEY]
@req SRS-P1-002 SRS-P1-003 SRS-P1-004"""
import argparse
import json
import sys
import time
from pathlib import Path

import yaml

from .data import load_cableinspect, read_ids
from .score import evaluate, evaluate_per_class
from .stored import as_agg, load_all

ROOT = Path(__file__).resolve().parents[2]


def cfg_load(p):
    from .project import validate
    c = yaml.safe_load(Path(p).read_text(encoding="utf-8"))
    c["_dir"] = Path(p).resolve().parent
    c["_project"] = validate(c, c["_dir"])          # dung ngay neu khai bao sai (LVL-FID-001 v1.2)
    return c


def _ds(c, gt):
    return load_cableinspect(ROOT / c["data"]["root"], gt=gt)


def _frames(ds):
    return {k: v.group for k, v in ds.frames.items()}


def _brief(r):
    return {k: r[k] for k in ("cutoff", "tp", "fp", "fn", "precision", "recall", "f1", "f1_ci95", "f1_iou0.5", "f1_iou0.7",
                              "n_frames", "n_gt", "n_pred", "image", "units_found", "n_units", "f1_crossfit")}


def _write(c, name, obj):
    d = c["_dir"] / "results"
    d.mkdir(exist_ok=True)
    (d / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print("ghi", d / name)


def calibrate(c):
    """B3 / FID T1: dap an CU, gop, G579 -> phai ra lai so Auto_Label (+- dung sai)."""
    ds = _ds(c, "old").subset(read_ids(c["_dir"] / "frames_val579.txt"))
    exp, tol = c["calibration"]["expect_f1_old_gt"], c["calibration"]["tolerance_f1_points"]
    key = {"gpt6_astra": "GPT-6 Astra", "gpt4o": "GPT-4o", "qwen25vl_3b_v2": "Qwen2.5-VL-3B", "internvl3_2b": "InternVL3-2B",
           "rfdetr_7cls_full": "RF-DETR 7cls full", "yolo_7cls_full": "YOLO11n 7cls full"}
    stored = load_all(ROOT / "runs" / c.get("stored_runs", "LVL-EXP-001") / "stored", ds.frames)
    out, ok = {"n_frames": len(ds.frames), "n_gt": len(ds.gts)}, True
    for k, name in key.items():
        r = evaluate(_frames(ds), as_agg(stored[name][1]), ds.gts, n_boot=200)
        d = 100 * r["f1"] - exp[k]
        out[name] = {"f1": 100 * r["f1"], "expect": exp[k], "diff": d, "ok": abs(d) <= tol, "cutoff": r["cutoff"]}
        ok &= abs(d) <= tol
        print(f"{name:20s} F1 {100 * r['f1']:6.2f}  Auto_Label {exp[k]:5.1f}  lech {d:+.2f}  {'OK' if abs(d) <= tol else 'LECH'}")
    out["calibration_ok"] = ok
    _write(c, "calibration.json", out)
    return ok


def rescore(c):
    """Du doan da luu, dap an DUNG goc xoay, G579: gop (moi model) + theo lop (model co lop)."""
    ds = _ds(c, "rotation_correct").subset(read_ids(c["_dir"] / "frames_val579.txt"))
    classes = sorted(c["class_prompts"])
    res = {"gold": "G579", "n_frames": len(ds.frames), "n_gt": len(ds.gts), "models": {}}
    for name, (has_cls, preds) in load_all(ROOT / "runs" / c.get("stored_runs", "LVL-EXP-001") / "stored", ds.frames).items():
        fr = _frames(ds)
        row = {"aggregate": _brief(evaluate(fr, as_agg(preds), ds.gts)),
               "aggregate_by_group": {grp: evaluate({k: v for k, v in fr.items() if v == grp}, as_agg(preds), ds.gts, n_boot=200)["f1"]
                                      for grp in sorted(set(fr.values()))}}
        if has_cls:
            row["per_class"] = {k: _brief(v) for k, v in evaluate_per_class(_frames(ds), preds, ds.gts, classes).items()}
        res["models"][name] = row
        print(f"{name:26s} gop F1 {100 * row['aggregate']['f1']:6.2f}")
    _write(c, "stored_rescored.json", res)


def t3_accept(cc, scale, andy_ok):
    """Ngoai le T3 do Andy quyet: dung thang `scale` (phai co trong ket qua DEV va trung >= 1) — giu nguyen ket qua luat goc."""
    if scale not in cc["scales"] or cc["scales"][scale]["hit_iou03"] < 1:
        raise SystemExit(f"--t3-accept {cc['model']}={scale}: thang khong co / 0 trung tren DEV -> khong chap nhan")
    return {**cc, "t3_rule": {"chosen": cc["chosen"], "t3_ok": cc["t3_ok"]}, "chosen": scale, "t3_ok": True,
            "t3_override": {"scale": scale, "andy_ok": andy_ok}}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["all", "scoreonly", "calibrate", "rescore", "coordcheck", "run", "score"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--model", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--t3-accept", action="append", default=[], metavar="MODEL=THANG",
                    help="ngoai le T3 do Andy quyet (vd EXP-004 diem: luat T3 viet cho box); bat buoc kem --andy-ok")
    ap.add_argument("--andy-ok", default="", help="loi Andy nguyen van cho --t3-accept (ghi vao coord_check)")
    a = ap.parse_args(argv)
    accept = dict(x.split("=", 1) for x in a.t3_accept)
    if accept and not a.andy_ok.strip():
        ap.error("--t3-accept can --andy-ok \"<loi Andy>\"")
    c = cfg_load(a.config)
    t = time.time()
    if a.step == "all":                             # mot lenh = mot RUN_INFO (run_exp.py ghi de moi lan chay)
        if not calibrate(c):
            print("B3 hieu chuan LECH -> DUNG (EXP-001 §2.1)")
            sys.exit(2)
        rescore(c)
        from . import vlm_run
        for m in c["models"]:
            k = m["key"]
            vlm_run.coordcheck(c, k, 0)
            p = c["_dir"] / "results" / f"coord_check_{k}.json"
            cc = json.loads(p.read_text(encoding="utf-8"))
            if not cc["t3_ok"] and k in accept:
                cc = t3_accept(cc, accept[k], a.andy_ok)
                p.write_text(json.dumps(cc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
                print(f"{k}: T3 khong dat theo luat -> Andy chap nhan thang {accept[k]} ({a.andy_ok})")
            if not cc["t3_ok"]:
                print(f"{k}: T3 khong dat (khong doc duoc toa do) -> bo qua model nay")
                continue
            vlm_run.run(c, k, a.limit)
            vlm_run.score(c, k, a.limit)
            if c.get("agg_run"):                    # Andy #75 (A)
                vlm_run.run_agg(c, k, a.limit)
                vlm_run.score_agg(c, k, a.limit)
        print(f"[{time.time() - t:.0f}s]")
        return
    if a.step == "scoreonly":                       # KHONG goi model: hieu chuan + cham lai du doan da luu + cham du lieu tho da co
        if not calibrate(c):
            print("B3 hieu chuan LECH -> DUNG")
            sys.exit(2)
        rescore(c)
        from . import vlm_run
        for m in c["models"]:
            k = m["key"]
            if (vlm_run._runs(c) / f"pred_{k}.jsonl").exists() and (c["_dir"] / "results" / f"coord_check_{k}.json").exists():
                vlm_run.score(c, k)
            else:
                print(f"{k}: chua co du lieu tho / coord_check -> bo qua (khong chay model)")
        print(f"[{time.time() - t:.0f}s]")
        return
    if a.step == "calibrate":
        ok = calibrate(c)
        print(f"[{time.time() - t:.0f}s]")
        sys.exit(0 if ok else 2)
    if a.step == "rescore":
        rescore(c)
    else:
        from . import vlm_run                       # nap torch / transformers chi khi can
        getattr(vlm_run, a.step)(c, a.model, a.limit)
    print(f"[{time.time() - t:.0f}s]")


if __name__ == "__main__":
    main()
