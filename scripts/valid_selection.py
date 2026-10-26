"""LVL-FID-018 v1.4 §3.4.2 (1) (QD 142 / 143, CONS-044 P0-02 / r2-2 / r2-6) — manifest VALID_SELECTION chung EXP-054 / 055 / 056.
  - chi anh `train_fit` co `annotation_complete = true` theo ontology v1.5: lo tang mau (m0_rare_labels.json, task 41 / 42) +
    (sau task 44) khung co tag `da_ra_het` trong ra54_v1_5.json
  - TACH THEO VIDEO (`run`), khong theo group_id (V0: 112 anh mau / 106 group_id / 15 video); `old_defect_folder` = thu muc
    (khong phai video) -> chi vao train
  - chon video VALID: rang buoc GHI TRUOC (§RANG_BUOC) tren SO NHAN (khong nhin ket qua model) -> moi to hop 3 video thoa ->
    chon bang seed co dinh. Khong doi split vi ket qua xau.
  - kiem: khong giao GT3 · gan trung dHash valid <-> train (canh bao) · danh sach anh valid phai bo khoi anh mau khi cham ten
  - KHOA: tep da co -> khong ghi de (sua = tao v2 + ly do). Anh day du moi (task 44) sau khi khoa: thuoc video VALID -> loai ca
    hai phia (khong doi VALID); video khac -> train (lenh `extend`).
  PYTHONPATH=src python scripts/valid_selection.py build | show | extend"""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
import yaml  # noqa: E402

import exp041 as e41  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402

LAB = ROOT / "projects" / "linevue" / "data" / "labels"
OUT = ROOT / "projects" / "linevue" / "data" / "splits" / "valid_selection_v1.json"
GT3 = LAB / "gt3_v1_3.json"
SEED = 20261025
N_VIDEOS = 3
NOT_VIDEO = ("old_defect_folder",)
MAIN = ("crushed", "long_scratch", "mold", "deposit")
RANG_BUOC = {"anh_min": 10, "anh_max": 18, "vet_min_moi_lop_chinh": 10, "mold_min": 30, "mold_min_noi": 20}
DHASH_NEAR = 6
PROJ = yaml.safe_load((ROOT / "configs" / "projects" / "linevue.project.yaml").read_text(encoding="utf-8"))


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def complete_labels():
    """-> {image_id: [box]} anh day du + nguon. Lo tang mau: n_pending 0 (pull --confirm 25/10). ra54: chi khung co tag."""
    d = json.loads((LAB / "m0_rare_labels.json").read_text(encoding="utf-8"))
    if d.get("n_pending"):
        raise SystemExit(f"m0_rare_labels con {d['n_pending']} anh chua xet — khong dung")
    lab = {i: v for i, v in d["labels"].items()}
    src = {i: "m0_tangmau" for i in lab}
    ra = LAB / "ra54_v1_5.json"
    if ra.exists():
        r = json.loads(ra.read_text(encoding="utf-8"))
        for i, ok in r["annotation_complete"].items():
            if ok and i not in lab:
                lab[i] = r["labels"][i]
                src[i] = "ra54"
    return lab, src


def table(lab, mf):
    gt = s0.gt_from_labels(lab, PROJ)
    rows = {}
    for i in gt["images"]:
        c = Counter(b["lop"] for b in gt["boxes"][i] if b["kind"] == "defect")
        rows[i] = {"run": str(mf[i]["run"]), "role": mf[i]["role"], "n_defect": sum(c.values()), "by_class": dict(c),
                   "shadow": sum(1 for b in gt["boxes"][i] if b["kind"] == "nuisance"), "dhash": mf[i].get("dhash")}
    return rows


def _ham(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1") if a and b else 99


def pick(rows):
    vids = sorted({r["run"] for r in rows.values() if r["run"] not in NOT_VIDEO})
    by = {v: [i for i, r in rows.items() if r["run"] == v] for v in vids}

    def stat(combo):
        ims = [i for v in combo for i in by[v]]
        c = Counter()
        for i in ims:
            c.update(rows[i]["by_class"])
        return len(ims), c

    feas, mold_rule = [], RANG_BUOC["mold_min"]
    for mm in (RANG_BUOC["mold_min"], RANG_BUOC["mold_min_noi"]):
        feas = []
        for combo in itertools.combinations(vids, N_VIDEOS):
            n, c = stat(combo)
            if RANG_BUOC["anh_min"] <= n <= RANG_BUOC["anh_max"] and all(c[k] >= RANG_BUOC["vet_min_moi_lop_chinh"] for k in MAIN) \
                    and c["mold"] >= mm:
                feas.append(combo)
        if feas:
            mold_rule = mm
            break
    if not feas:
        raise SystemExit("khong to hop 3 video nao thoa rang buoc — bao Andy (khong tu noi them)")
    combo = random.Random(SEED).choice(sorted(feas))
    return list(combo), len(feas), mold_rule, stat


def build():
    if OUT.exists():
        raise SystemExit(f"{OUT.name} da khoa — khong ghi de (sua = v2 + ly do)")
    mf = e41.manifest()
    lab, src = complete_labels()
    assert all(mf[i]["role"] == "train_fit" for i in lab), "anh khong phai train_fit"
    rows = table(lab, mf)
    vids, n_feas, mold_rule, stat = pick(rows)
    valid = sorted(i for i, r in rows.items() if r["run"] in vids)
    train = sorted(i for i in rows if i not in set(valid))
    gt3 = set(json.loads(GT3.read_text(encoding="utf-8"))["gt3"])
    assert not (gt3 & set(lab)), "anh GT3 lot vao nhan train"
    near = sorted({(v, t, _ham(rows[v]["dhash"], rows[t]["dhash"])) for v in valid for t in train
                   if _ham(rows[v]["dhash"], rows[t]["dhash"]) <= DHASH_NEAR}, key=lambda x: x[2])
    cv, ct = Counter(), Counter()
    for i in valid:
        cv.update(rows[i]["by_class"])
    for i in train:
        ct.update(rows[i]["by_class"])
    mold_by_video = {v: sum(rows[i]["by_class"].get("mold", 0) for i in valid if rows[i]["run"] == v) for v in vids}
    out = {"version": "valid_selection_v1", "at": _now(), "fid": "LVL-FID-018 v1.4 §3.4.2 (1) · QD 142 / 143 / 144",
           "seed": SEED, "n_videos_valid": N_VIDEOS, "rang_buoc": RANG_BUOC, "mold_min_dung": mold_rule, "n_to_hop_thoa": n_feas,
           "ontology_version": PROJ["class_card"]["ontology_version"], "unit": "run (video)", "not_video_train_only": list(NOT_VIDEO),
           "valid_videos": vids, "valid": valid, "train": train,
           "n": {"valid": len(valid), "train": len(train), "complete_total": len(rows)},
           "vet_valid": dict(cv), "vet_train": dict(ct), "mold_valid_by_video": mold_by_video,
           "shadow_valid": sum(rows[i]["shadow"] for i in valid), "near_duplicates_valid_train": near,
           "gt3_overlap": 0, "anchors_exclude_when_scoring_names_on_valid": valid,
           "complete_source": {i: src[i] for i in sorted(rows)},
           "units": {i: rows[i]["run"] for i in sorted(rows)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    OUT.write_bytes(raw)
    print(json.dumps({k: out[k] for k in ("valid_videos", "n", "vet_valid", "vet_train", "mold_valid_by_video", "mold_min_dung",
                                         "n_to_hop_thoa", "shadow_valid")}, ensure_ascii=False))
    print("near-dup valid<->train:", len(near), "· sha256", hashlib.sha256(raw).hexdigest())


def show():
    d = json.loads(OUT.read_text(encoding="utf-8"))
    print(json.dumps({k: d[k] for k in ("valid_videos", "n", "vet_valid", "vet_train", "mold_valid_by_video")}, ensure_ascii=False),
          "sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())


def extend():
    """Sau task 44: anh day du moi -> train neu video khong thuoc VALID; thuoc video VALID -> loai (VALID khong doi). Ghi tep
    bo sung *_ext.json (tep khoa khong doi)."""
    d = json.loads(OUT.read_text(encoding="utf-8"))
    mf = e41.manifest()
    lab, src = complete_labels()
    new = sorted(set(lab) - set(d["valid"]) - set(d["train"]))
    add = [i for i in new if str(mf[i]["run"]) not in set(d["valid_videos"])]
    drop = [i for i in new if i not in set(add)]
    ext = {"at": _now(), "base_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(), "train_add": add, "excluded_valid_video": drop,
           "units": {i: str(mf[i]["run"]) for i in new}}
    p = OUT.with_name(OUT.stem + "_ext.json")
    p.write_text(json.dumps(ext, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"train_add": len(add), "excluded_valid_video": len(drop)}))


def load(with_ext=True):
    """Cho EXP: -> {valid, train, units, ...} (train them anh tu _ext neu co)."""
    d = json.loads(OUT.read_text(encoding="utf-8"))
    p = OUT.with_name(OUT.stem + "_ext.json")
    if with_ext and p.exists():
        e = json.loads(p.read_text(encoding="utf-8"))
        d["train"] = sorted(set(d["train"]) | set(e["train_add"]))
        d["units"].update(e["units"])
    return d


if __name__ == "__main__":
    {"build": build, "show": show, "extend": extend}[sys.argv[1]]()
