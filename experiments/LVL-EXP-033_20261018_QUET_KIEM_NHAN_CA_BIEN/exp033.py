"""LVL-EXP-033 — FID-014 v1.2 buoc 0–3 (README v0.4, QD 50–52).
  python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --dry    # 1a–1c: in so, KHONG ghi
  python experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/exp033.py roles --lock   # ghi + khoa (khong ghi de)
Chi CPU, khong doc anh, khong doc diem model. Chi in so TONG; khong in metadata nhom / anh `hold` / `test` (CA-021 / CA-026).
Cham diem: score033.py. batch0 / collect0: sau khi cham diem niem phong (README v0.4).
@req SRS-CS-002 SRS-CS-003 SRS-CS-004"""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from lvl import label_audit as la  # noqa: E402

MANIFEST = ROOT / "projects/linevue/split/v4/manifest.json"
CABLE_MASK = ROOT / "data/clean/LineVue_v1_cable/mask"
EXP030 = ROOT / "experiments/LVL-EXP-030_20261017_P0_AUDIT_AUROC_TACH_CAP/results"
CALIB_FILE = EXP030 / "heldout_good.txt"
MANUAL_EXPOSED = Path(__file__).resolve().parent / "exposed_manual.txt"      # nguon 5: Andy bo sung tay (tuy chon)
OLD_SOURCES = ("old_video", "old_defect_folder")
QA_VIEWED = (ROOT / "data/clean/LineVue_v1_cable/cable_map_qa20.csv", ROOT / "runs/LVL-EXP-033/qa20_missing_ids.txt")
LOCK_DIR = ROOT / "projects/linevue/label_review"
SEED = 20261018
GOLD_FRAC = {"anomaly": 0.25, "good": 0.10}                                   # de xuat README §2.3
MAX_PER_GROUP = 5

RE_IMAGE_ID = re.compile(r"val_(?:anomaly|normal)_[A-Za-z0-9_]+?_f\d{8}_\d{6}")
RE_GROUP = re.compile(r"pu[:_]((?:new_)?inspection_\d+|old_video_\d_\d{8})[:_]([ag]\d{3})")
RE_RUN_FRAME = re.compile(r"(inspection_\d+)\b[^\n|]{0,40}?\bf0*(\d{2,8})\b")


def scan_text(text: str):
    """Tra (image_ids, group_ids, (run, frame)) nhac den trong mot doan van ban / ten tep."""
    ids = set(RE_IMAGE_ID.findall(text))
    groups = {f"pu:{run}:{g}" for run, g in RE_GROUP.findall(text)}
    run_frames = {(run, int(fr)) for run, fr in RE_RUN_FRAME.findall(text)}
    return ids, groups, run_frames


def resolve(rows, ids, groups, run_frames):
    """Doi mention -> image_id trong `rows` (chi phan train). Nhom -> moi anh cua nhom; (run, frame) -> moi anh trung."""
    by_id = {r["image_id"] for r in rows}
    out = {i for i in ids if i in by_id}
    out |= {r["image_id"] for r in rows if r["physical_unit_id"] in groups}
    out |= {r["image_id"] for r in rows if (r["run"], r["frame"]) in run_frames}
    return out


def exposed_sources(train_rows):
    """README §2.2 nguon 1–5 -> {nguon: set(image_id)} — chi anh phan train (train_fit + train_dev)."""
    src = defaultdict(set)
    for base in ("docs", "experiments"):
        for p in (ROOT / base).rglob("*.md"):
            src["1_md"] |= resolve(train_rows, *scan_text(p.read_text(encoding="utf-8", errors="ignore")))
    for d in list((ROOT / "docs").rglob("figs")) + list((ROOT / "experiments").rglob("figs")):
        if d.is_dir():
            names = "\n".join(f.name for f in d.rglob("*") if f.is_file())
            src["2_figs"] |= resolve(train_rows, *scan_text(names))
    lists = [EXP030 / "p0s_review.csv", ROOT / "docs/records/datasets/LVL-DS-002/mixed_groups.json",
             ROOT / "docs/records/reports/LVL-RPT-012_20261017_LINEVUE_DATASET_PIPELINE_DE_XUAT/figs/linevue_good_suspects.json"]
    for p in lists:
        if p.exists():
            src["3_lists"] |= resolve(train_rows, *scan_text(p.read_text(encoding="utf-8", errors="ignore")))
    rub = Path(__file__).resolve().parent / "rubric_v1.0.md"
    src["4_rubric"] |= resolve(train_rows, *scan_text(rub.read_text(encoding="utf-8")))
    if MANUAL_EXPOSED.exists():
        src["5_manual"] |= resolve(train_rows, *scan_text(MANUAL_EXPOSED.read_text(encoding="utf-8")))
    # QD 51 (1): anh ghep RPT-012 chua TOAN BO old_video + old_defect (ma chi trong pixel — phan bien #896 C1)
    src["6_contact_sheets_old"] |= {r["image_id"] for r in train_rows if r["source"] in OLD_SOURCES}
    for p in QA_VIEWED:                                   # luoi QA20 nguoi da xem (EXP-022 + S0 missing EXP-033)
        if p.exists():
            src["7_qa_grids"] |= resolve(train_rows, *scan_text(p.read_text(encoding="utf-8", errors="ignore")))
    return src


def compute():
    """1a–1c trong bo nho (khong ghi): manifest, vai tro, exposed theo nguon, Gold du tru, kiem giao nhau."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for r in manifest:                                    # label_audit dung khoa `role`; hold / test / excluded theo `split`
        if r["split"] != "train":
            r["role"] = r["split"].split(":")[0]
    train = [r for r in manifest if r["split"] == "train"]
    calib = set(CALIB_FILE.read_text(encoding="utf-8").split())
    src = exposed_sources(train)
    exposed = set().union(*src.values()) if src else set()
    roles = la.assign_roles(manifest, calib_ids=calib, exposed_ids=exposed, gold_frac=GOLD_FRAC, seed=SEED)
    gimgs = la.gold_images(manifest, roles, max_per_group=MAX_PER_GROUP, seed=SEED)
    group_of = {r["image_id"]: r["physical_unit_id"] for r in train}
    dev = {r["image_id"] for r in train if r["role"] == "train_dev"}
    memory = {r["image_id"] for r in train if roles[r["physical_unit_id"]]["role"] == "audit-train" and r["label"] == "good"}
    la.check_disjoint(roles, manifest, memory_ids=memory, calib_ids=calib, exposed_ids=exposed, dev_ids=dev)
    return {"train": train, "calib": calib, "src": src, "exposed": exposed, "roles": roles, "gimgs": gimgs, "group_of": group_of}


def roles_dry():
    c = compute()
    train, calib, src, exposed, roles, gimgs, group_of = (c[k] for k in ("train", "calib", "src", "exposed", "roles", "gimgs", "group_of"))
    exp_groups = {group_of[i] for i in exposed}

    print(f"phan train: {len(train)} anh / {len({r['physical_unit_id'] for r in train})} nhom")
    print(f"calib: {len(calib)} anh / {len({group_of[i] for i in calib if i in group_of})} nhom")
    print("exposed theo nguon (anh / nhom, phan train):")
    for k in sorted(src):
        print(f"  {k}: {len(src[k])} / {len({group_of[i] for i in src[k]})}")
    print(f"  tong: {len(exposed)} anh / {len(exp_groups)} nhom")

    tr_roles = Counter((roles[g]["role"], roles[g]["side"]) for g in {r["physical_unit_id"] for r in train})
    print("vai tro nhom phan train (role, side): " + ", ".join(f"{k[0]}/{k[1]} {v}" for k, v in sorted(tr_roles.items())))
    elig = Counter(roles[g]["side"] for g in roles                      # quan the Gold = train_fit tru calib / exposed
                   if roles[g]["role"] == "gold" or roles[g]["reason"] == "quan the Gold, khong duoc rut")
    gold_g = Counter(roles[g]["side"] for g in roles if roles[g]["role"] == "gold")
    gold_i = Counter(roles[group_of[x["image_id"]]]["side"] for x in gimgs)
    for side in ("anomaly", "good"):
        print(f"Gold {side}: quan the {elig[side]} nhom → rut {gold_g[side]} nhom ({GOLD_FRAC[side]:.0%}) · {gold_i[side]} anh (≤ {MAX_PER_GROUP} / nhom)")
    zero = [g for g in roles if roles[g]["reason"] == "quan the Gold, khong duoc rut" and roles[g]["p_select"] == 0]
    print(f"nhom du dieu kien pi = 0: {len(zero)}")
    src_of = {r["physical_unit_id"]: r["source"] for r in train}
    print(f"Gold theo nguon anh: {dict(Counter(src_of[g] for g in roles if roles[g]['role'] == 'gold'))}")

    review = [r for r in train if roles[r["physical_unit_id"]]["role"] in ("audit-train", "dev-select")]
    pool0 = [r for r in review if r["physical_unit_id"] not in exp_groups]
    print(f"cham diem (audit-train + dev-select): {len(review)} anh — {dict(Counter(r['label'] for r in review))}")
    print(f"quan the dot 0 (tru exposed): {len(pool0)} anh / {len({r['physical_unit_id'] for r in pool0})} nhom — {dict(Counter(r['label'] for r in pool0))}")
    miss = [r for r in review if not (CABLE_MASK / Path(r["path"]).with_suffix(".png")).exists()]
    print(f"thieu mask cap S0 (anh can cham): {len(miss)} — {dict(Counter((r['role'], r['label']) for r in miss))}")
    mixed = [g for g in roles if roles[g]["mixed_label"] and roles[g]["role"] != "locked"]
    print(f"nhom lan nhan phan train: {len(mixed)} — vai tro {dict(Counter(roles[g]['role'] for g in mixed))}")


def _write_new(path: Path, text: str) -> str:
    if path.exists():
        raise la.AuditError(f"{path} da co — khoa roi, tao phien ban moi, khong ghi de")
    path.write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _csv(cols, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(cols)
    w.writerows(rows)
    return buf.getvalue()


def roles_lock():
    """Ghi group_role.csv + exposed.csv + gold_reserve.csv + targeted.csv + lock_manifest.json (sha256); tu choi ghi de."""
    c = compute()
    train, src, roles, gimgs, group_of = (c[k] for k in ("train", "src", "roles", "gimgs", "group_of"))
    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    if (LOCK_DIR / "lock_manifest.json").exists():
        raise la.AuditError("da khoa (lock_manifest.json co san) — khong ghi de")
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    by_id = {r["image_id"]: r for r in train}
    srcs = defaultdict(list)
    for k, ids in src.items():
        for i in ids:
            srcs[i].append(k)
    exp_rows = [[i, by_id[i]["sha256"], group_of[i], "+".join(sorted(srcs[i])), "exposed",
                 "da xuat hien truoc nguoi xem (README §2.2; QD 51)", ts] for i in sorted(srcs)]
    gold_rows = [[x["image_id"], x["group"], f"{x['pi_g']:.6f}", x["m_g"], x["N_g"], f"{x['p_image']:.6f}"] for x in gimgs]
    targeted = sorted(g for g in roles if roles[g]["mixed_label"] and roles[g]["role"] in ("audit-train", "dev-select"))
    tgt_rows = [[g, roles[g]["role"], roles[g]["run"], roles[g]["n_images"], "nhom lan nhan (DS-002 v0.6)"] for g in targeted]
    sha = {
        "group_role.csv": la.lock_roles(roles, LOCK_DIR / "group_role.csv"),
        "exposed.csv": _write_new(LOCK_DIR / "exposed.csv", _csv(
            ("image_id", "sha256", "physical_unit_id", "nguon", "trang_thai", "ly_do", "thoi_diem"), exp_rows)),
        "gold_reserve.csv": _write_new(LOCK_DIR / "gold_reserve.csv", _csv(
            ("image_id", "group", "pi_g", "m_g", "N_g", "p_image"), gold_rows)),
        "targeted.csv": _write_new(LOCK_DIR / "targeted.csv", _csv(("group_id", "role", "run", "n_images", "ly_do"), tgt_rows)),
    }
    git = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    man = {"created_utc": ts, "seed": SEED, "gold_frac": GOLD_FRAC, "max_per_group": MAX_PER_GROUP, "sampling": "systematic",
           "manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(), "git_commit": git, "git_dirty": dirty,
           "files_sha256": sha, "counts": {"exposed_images": len(exp_rows), "gold_images": len(gold_rows), "targeted_groups": len(tgt_rows)}}
    _write_new(LOCK_DIR / "lock_manifest.json", json.dumps(man, ensure_ascii=False, indent=1))
    print(f"da khoa {LOCK_DIR}: " + ", ".join(f"{k} {v[:12]}" for k, v in sha.items()))
    print(f"exposed {len(exp_rows)} anh · gold {len(gold_rows)} anh · targeted {len(tgt_rows)} nhom")


BATCH0_N, BATCH0_SEED = 50, 20261019                    # README §2.7: 50 anh, seed rieng (khac seed Gold)
CLEAN = ROOT / "data/clean/LineVue_v1"
CABLE_CROP = ROOT / "data/clean/LineVue_v1_cable/crop"


def sample_batch0(pool, n, seed):
    """§2.7 (v0.4): tang chinh = nhan goc (phan bo ti le), luot = phan tang ngam (xep theo luot -> rut he thong nhom),
    <= 1 anh / nhom (rut ngau nhien trong nhom). Tra list {row, pi} voi pi = (k / G) * (1 / N_g) (A10 — trong so dot 0)."""
    import random
    rng = random.Random(seed)
    by_label = defaultdict(lambda: defaultdict(list))
    for r in pool:
        by_label[r["label"]][r["physical_unit_id"]].append(r)
    n_img = {lab: sum(len(v) for v in g.values()) for lab, g in by_label.items()}   # ti le theo SO ANH (v1 sai: theo so nhom)
    total = sum(n_img.values())
    k = {lab: min(len(by_label[lab]), round(n * n_img[lab] / total)) for lab in by_label}
    k[max(k, key=k.get)] += n - sum(k.values())
    out = []
    for lab in sorted(by_label):
        groups = by_label[lab]
        order = sorted(groups, key=lambda g: (groups[g][0]["run"], g))
        for g in la._systematic(order, k[lab], rng):
            imgs = sorted(groups[g], key=lambda r: r["image_id"])
            out.append({"row": rng.choice(imgs), "pi": (k[lab] / len(order)) / len(imgs)})
    return out


def batch0():
    """README §2.7: rut 50 anh dot 0 (tru exposed + QA20 da xem), chia 25 hien / 25 an nhan goc phan tang theo nhan,
    ma trung tinh, chep anh goc (bo EXIF) + crop cap -> projects/linevue/label_review/batch_00/; cvat_map.csv NGOAI CVAT.
    Khong tai len CVAT (buoc --upload rieng, sau khi Andy sua rubric)."""
    import random
    from PIL import Image
    if not (LOCK_DIR / "lock_manifest.json").exists():
        raise la.AuditError("chua roles --lock")
    out_dir = LOCK_DIR / "batch_00_v2"      # batch_00 (v1) phan bo theo so nhom -> 7 anomaly / 43 good, bo (chua ai xem, chua tai len)
    if out_dir.exists():
        raise la.AuditError(f"{out_dir} da co — khong ghi de")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for r in manifest:
        if r["split"] != "train":
            r["role"] = r["split"].split(":")[0]
    train = [r for r in manifest if r["split"] == "train"]
    roles = {row["group_id"]: {"role": row["role"]} for row in csv.DictReader((LOCK_DIR / "group_role.csv").open(encoding="utf-8"))}
    exposed = {row["image_id"] for row in csv.DictReader((LOCK_DIR / "exposed.csv").open(encoding="utf-8"))}
    qa = ROOT / "runs/LVL-EXP-033/qa20_missing_ids.txt"
    if qa.exists():
        exposed |= set(qa.read_text(encoding="utf-8").split())
    exp_groups = {r["physical_unit_id"] for r in train if r["image_id"] in exposed}
    pool = [r for r in train if roles[r["physical_unit_id"]]["role"] in ("audit-train", "dev-select")
            and r["physical_unit_id"] not in exp_groups]
    guard = la.RoleGuard(roles, manifest, ROOT / "runs/LVL-EXP-033/audit_log.jsonl", by="exp033.batch0")
    picks = sample_batch0(pool, BATCH0_N, BATCH0_SEED)
    rng = random.Random(BATCH0_SEED + 1)
    arms = {}
    for lab in ("anomaly", "good"):                               # 25 / 25 phan tang theo nhan goc
        ids = sorted(p["row"]["image_id"] for p in picks if p["row"]["label"] == lab)
        rng.shuffle(ids)
        for j, i in enumerate(ids):
            arms[i] = "show" if (j + (lab == "good")) % 2 == 0 else "hide"
    nid_pool = rng.sample(range(16 ** 6), len(picks))
    rows = []
    for p, nid in zip(picks, nid_pool):
        r = p["row"]
        guard.check(r["image_id"], "review", "dot 0 — chep anh ma trung tinh")
        code = f"LV0-{nid:06x}"
        d = out_dir / arms[r["image_id"]]
        d.mkdir(parents=True, exist_ok=True)
        Image.open(CLEAN / r["path"]).convert("RGB").save(d / f"{code}.jpg", quality=95)        # bo EXIF / ten goc
        crop = CABLE_CROP / Path(r["path"]).with_suffix(".png")
        if crop.exists():
            Image.open(crop).convert("RGB").save(d / f"{code}_cap.jpg", quality=95)
        rows.append([code, arms[r["image_id"]], r["image_id"], r["label"], r["run"], r["physical_unit_id"], f"{p['pi']:.6f}"])
    for arm in ("show", "hide"):                                  # thu tu xao (seed), luu de tai lap
        sub = [x for x in rows if x[1] == arm]
        rng.shuffle(sub)
        for k, x in enumerate(sub):
            x.append(k)
    rows.sort(key=lambda x: (x[1], x[-1]))
    text = _csv(("ma", "nhanh", "image_id", "nhan_goc", "luot", "nhom", "pi", "thu_tu"), rows)
    sha = _write_new(LOCK_DIR / "cvat_map_batch_00_v2.csv", text)
    bad = [f.name for f in out_dir.rglob("*") if re.search(r"anomaly|normal|defect|unspecified|cable_deform", f.name, re.I)]
    if bad:
        raise la.AuditError(f"ten tep lo nhan: {bad[:3]}")
    print(f"dot 0: {len(rows)} anh · {dict(Counter((x[1], x[3]) for x in rows))} · ≤ 1 anh / nhom: "
          f"{len({x[5] for x in rows}) == len(rows)} · map sha256 {sha[:12]} (NGOAI CVAT) · {out_dir}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("roles")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry", action="store_true", help="chi in so, khong ghi")
    g.add_argument("--lock", action="store_true", help="ghi + khoa (khong ghi de)")
    sub.add_parser("batch0", help="rut 50 anh dot 0 + ma trung tinh (chua tai len CVAT)")
    a = ap.parse_args()
    if a.cmd == "roles":
        roles_lock() if a.lock else roles_dry()
    elif a.cmd == "batch0":
        batch0()


if __name__ == "__main__":
    main()
