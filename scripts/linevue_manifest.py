"""S0-A LineVue: manifest + nhom ung vien + phep chia FID-009 — LVL-FID-011 v1.0.
Chay: python scripts/linevue_manifest.py [--no-hash]
Ghi (ngoai git): projects/linevue/manifest.json, projects/linevue/split/v1/{events.jsonl, split_report.json}, s0a_summary.json
@req D-06 D-07 D-08 SRS-CS-003 SRS-CS-012"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import manifest as mf  # noqa: E402
from lvl.split import EventLog, SplitConfig, Splitter  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-hash", action="store_true", help="bo sha256 / dHash (thu nhanh, KHONG dung cho phep chia that)")
    ap.add_argument("--dry", action="store_true", help="so su kien trong bo nho, KHONG ghi gi (xem truoc mien giu lai / so luong)")
    ap.add_argument("--good-hold-frac", type=float, default=None, help="chi dung voi --dry: thu ti le don vi good vao hold")
    ap.add_argument("--holdout", default=None, help="chi dung voi --dry: thu mien giu lai lam de thi")
    a = ap.parse_args()
    cfg_y = yaml.safe_load((ROOT / "configs/projects/linevue.project.yaml").read_text(encoding="utf-8"))
    if (a.good_hold_frac is not None or a.holdout) and not a.dry:
        sys.exit("--good-hold-frac / --holdout chi dung voi --dry; ban that doc tu yaml")
    if a.holdout:
        cfg_y["split"]["holdout_domain"] = a.holdout
    src = ROOT / cfg_y["data_dir"]
    out = ROOT / "projects" / cfg_y["project_id"]
    split_dir = out / "split" / f"v{cfg_y['split']['split_version']}"
    events = split_dir / "events.jsonl"
    if events.exists():
        sys.exit(f"{events} da ton tai — phep chia v1 khong tu sinh lai (FID-009); doi split_version neu that su can")

    rows = mf.build(src, with_hash=not a.no_hash)
    summ = mf.summary(rows)
    near = mf.near_duplicates(rows) if not a.no_hash else []
    print(json.dumps(summ, ensure_ascii=False, indent=1))

    if a.no_hash:
        return
    unit_field = cfg_y["split"].get("unit_field", "group_id")
    pu_pairs = mf.physical_units(rows) if unit_field == "physical_unit_id" else []
    sp = Splitter(cfg_y["project_id"], SplitConfig.from_dict(cfg_y["split"]), EventLog(None if a.dry else events))
    ghf = cfg_y.get("good_hold_frac")
    if a.good_hold_frac is not None:
        ghf = a.good_hold_frac
    sp.ingest("linevue_b1", mf.splitter_images(rows, unit_field, cfg_y.get("good_pool", ""), cfg_y["split"]["salt"], ghf,
                                               cfg_y.get("no_run_frame_pool", "")))
    sp.assert_no_leaks()
    split_of = {i: s for i, s in sp.s.image_split.items() if i not in sp.s.excluded}
    for r in rows:
        r["split"] = "group_unknown" if r["group_unknown"] else (
            f"excluded:{sp.s.excluded[r['image_id']]}" if r["image_id"] in sp.s.excluded else split_of.get(r["image_id"], ""))
    roles = mf.train_roles(rows, split_of, cfg_y["split"]["salt"], unit_field) if cfg_y["split"]["split_version"] >= 3 else split_of
    for r in rows:
        r["role"] = roles.get(r["image_id"], r["split"])
    fit = mf.ad_fit_images(rows, roles)
    assert all(split_of[i] == "train" for i in fit)
    if a.dry:
        by = Counter((r["role"], r["label"]) for r in rows)
        dom = Counter((r["run"], r["role"]) for r in rows)
        units = {}
        for r in rows:
            units.setdefault(f"{r['role']}:{r['label']}", set()).add(r[unit_field])
        print(json.dumps({"holdout_run": sp.s.plan.get("holdout_domain"), "n_domains": sp.s.plan.get("n_domains"),
                          "roles": {f"{k[0]}:{k[1]}": v for k, v in sorted(by.items())},
                          "units": {k: len(v) for k, v in sorted(units.items())},
                          "runs_x_role": {f"{k[0]}:{k[1]}": v for k, v in sorted(dom.items())}}, ensure_ascii=False, indent=1))
        return

    rep = sp.write_report(ROOT / "projects")
    # v1 ghi projects/linevue/manifest.json (giu lam ho so); tu v2 manifest nam trong thu muc phien ban chia
    man = out / "manifest.json" if cfg_y["split"]["split_version"] == 1 else split_dir / "manifest.json"
    man.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    by = Counter((r["role"], r["label"]) for r in rows)
    grp = {}
    for r in rows:
        grp.setdefault(f"{r['role']}:{r['label']}", set()).add(r[unit_field])
    pu = Counter(r["label"] for r in {r[unit_field]: r for r in rows if not r["group_unknown"]}.values())
    s0a = {**summ, "unit_field": unit_field, "manifest": str(man.relative_to(ROOT)),
           "physical_unit_merge_pairs": len(pu_pairs), "units_main_by_label": dict(pu),
           "near_duplicate_pairs_cross_group": len(near), "near_duplicate_examples": near[:20],
           "holdout_run": sp.s.plan.get("holdout_domain"), "split_images": {f"{k[0]}:{k[1]}": v for k, v in sorted(by.items())},
           "split_groups": {k: len(v) for k, v in sorted(grp.items())}, "ad_fit_good_images": len(fit),
           "split_report": str(rep.relative_to(ROOT)), "events_snapshot_id": sp.log.snapshot_id(),
           "config_hash": sp.cfg.config_hash(), "warnings": sp.warnings[:5], "n_warnings": len(sp.warnings)}
    (split_dir / "s0a_summary.json").write_text(json.dumps(s0a, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: s0a[k] for k in ("unit_field", "physical_unit_merge_pairs", "units_main_by_label", "holdout_run",
                                          "split_images", "split_groups", "ad_fit_good_images",
                                          "near_duplicate_pairs_cross_group")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
