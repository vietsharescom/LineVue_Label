"""LVL-EXP-052 v1.0 (APPROVED — QD 156) — goi ten bang anh mau tren BOX NHAP RF-DETR (ban gon D2').
Buoc (README §3):
  data   [CPU] anh mau = so muc dich nhan_train+anh_mau (box loi, ontology v1.5) BO anh VALID · kiem ro · dem theo lop / video
  embed  [GPU] vector DINOv2-small E-crop0 (encoder + crop cua EXP-034 / 053) cho box anh mau + box Andy VALID + nhap R1-tile VALID
  cv     [CPU] bo-mot-video C0 kNN vs C1 logistic tren anh mau -> chon -> KHOA results/selection.json (khong nhin VALID)
  score  [CPU] cau hinh khoa: (a) nhap R1-tile dung cho (ghep tam 1-1 @ K 10) · (b) box Andy VALID — MOT lan
  python scripts/run_exp.py LVL-EXP-052 -- python experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/exp052.py <buoc>"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
E53_DIR = ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"
E56_DIR = ROOT / "experiments" / "LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2"
sys.path.insert(0, str(E53_DIR))
import exp053 as E53  # noqa: E402  (naming / name_metrics / _bkey / encoder cfg)

from lvl import stage0_e2e as s0  # noqa: E402

RUNS, RES, FIGS = ROOT / "runs" / "LVL-EXP-052", HERE / "results", HERE / "figs"
EMB = RUNS / "emb_ecrop0_dinov2s.npz"
LAB = ROOT / "projects" / "linevue" / "data" / "labels"
DRAFTS = ROOT / "runs" / "LVL-EXP-056" / "chinh_thuc" / "preds_R1-tile_last_valid.json"
RFDETR_TOP1 = 0.427           # EXP-056 §4h (6b) V0: R1-tile cuoi tu goi ten tren cung cap (38 / 89)
N_BOOT, SEED = 2000, 0
ANCH_SETS = ("s1b002", "B1_task39", "m0_tangmau", "ra54")


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _write(p, o):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def _now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def proj():
    return yaml.safe_load((ROOT / "configs/projects/linevue.project.yaml").read_text(encoding="utf-8"))


def valid_set():
    import valid_selection as vs
    return vs.load()


def anchors():
    """-> [{image_id, box, lop, video}] box loi tu so muc dich nhan_train+anh_mau, bo anh VALID; 53 anh ra54 chi lay ban task 44."""
    P = proj()
    defect = {c["class_id"] for c in P["classes"]}
    ip = _read(LAB / "image_purpose.json")
    ok_img = {x["image_id"] for x in ip["items"] if x["muc_dich"] == "nhan_train+anh_mau"}
    bad_img = {x["image_id"] for x in ip["items"] if x["muc_dich"] in ("thuoc_doc_lap", "thuoc_igold", "thuoc_dev", "do_bao_nham_gold")}
    v = valid_set()
    vimg = set(v["valid"])
    hb = [json.loads(l) for l in (LAB / "human_labels_all.jsonl").open(encoding="utf-8")]
    ra = {b["image_id"] for b in hb if b["set"] == "ra54"}
    mf = E53.manifest()
    rows = []
    for b in hb:
        i = b["image_id"]
        if b["set"] not in ANCH_SETS or i not in ok_img or i in vimg or i in bad_img:
            continue
        if i in ra and b["set"] != "ra54":
            continue
        if b["lop_v15"] not in defect:
            continue
        rows.append({"image_id": i, "box": [float(x) for x in b["bbox"]], "lop": b["lop_v15"], "video": str(mf[i]["run"]), "set": b["set"]})
    return rows, vimg


def queries():
    """(a) nhap R1-tile dung cho: [(key, lop_that, image_id, box)] · (b) box Andy VALID."""
    v = valid_set()
    sys.path.insert(0, str(E56_DIR))
    import report_figs as F  # noqa: E402
    gt = F.sets()["VALID"][0]
    pr = _read(DRAFTS)["preds"]
    qa, qb = [], []
    for i in v["valid"]:
        D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
        top = s0._valid(pr.get(i, []))[:10]
        for pi, gi in s0.one_to_one(top, D):
            qa.append((E53._bkey(i, top[pi]["box"]), D[gi]["lop"], i, top[pi]["box"], str(top[pi].get("cls"))))
        for g in D:
            qb.append((E53._bkey(i, g["bbox"]), g["lop"], i, g["bbox"], None))
    return qa, qb, {i: v["units"][i] for i in v["valid"]}


# ----------------------------------------------------------------------------- data [CPU]
def data():
    rows, vimg = anchors()
    g3 = set(_read(LAB / "gt3_v1_3.json")["gt3"])
    ig = set(_read(LAB / "igold_v1_labels.json")["labels"])
    imgs = {r["image_id"] for r in rows}
    out = {"at": _now(), "n_anh": len(imgs), "n_box": len(rows), "theo_lop": dict(Counter(r["lop"] for r in rows).most_common()),
           "anh_theo_lop": dict(Counter(l for _, l in {(r["image_id"], r["lop"]) for r in rows}).most_common()),
           "theo_video": dict(Counter(r["video"] for r in rows).most_common()), "theo_bo": dict(Counter(r["set"] for r in rows)),
           "ro": {"chung_VALID": len(imgs & vimg), "chung_GT3": len(imgs & g3), "chung_Igold": len(imgs & ig)}}
    assert not any(out["ro"].values()), f"RO: {out['ro']}"
    _write(RES / "data.json", out)
    print(json.dumps({k: out[k] for k in ("n_anh", "n_box", "theo_lop", "ro")}, ensure_ascii=False))


# ----------------------------------------------------------------------------- embed [GPU]
def embed():
    from PIL import Image

    from lvl import anchors as A
    C53 = yaml.safe_load((E53_DIR / "config.yaml").read_text(encoding="utf-8"))["goi_ten"]
    sys.path.insert(0, str(ROOT / C53["exp034_dir"]))
    import exp034 as e34
    ecfg = yaml.safe_load((ROOT / C53["exp034_dir"] / "config.yaml").read_text(encoding="utf-8"))["encoder"]
    m = C53["embedding"]
    assert m == "E-crop0", m
    rows, _ = anchors()
    qa, qb, _ = queries()
    want = defaultdict(dict)
    for r in rows:
        want[r["image_id"]][E53._bkey(r["image_id"], r["box"])] = r["box"]
    for k, _, i, b, _ in qa + qb:
        want[i][k] = b
    have = E53.load_emb(EMB)
    rest = {i: {k: b for k, b in d.items() if k not in have} for i, d in want.items()}
    n = sum(len(d) for d in rest.values())
    print(f"vector {m} DINOv2 ({ecfg.get('model', ecfg)}): con {n} box / {len(rest)} anh", flush=True)
    if n:
        enc = e34.make_encoder(ecfg)
        mf = E53.manifest()
        for j, (i, d) in enumerate(sorted(rest.items())):
            if not d:
                continue
            img = np.asarray(Image.open(E53.image_path(mf, i)).convert("RGB"))
            keys = list(d)
            cls, _ = enc.forward([A.crop_square(img, d[k], A.CROP_MARGIN[m])[0] for k in keys])
            have.update({k: cls[t].astype(np.float32) for t, k in enumerate(keys)})
        E53.save_emb(have, EMB)
    print("xong", len(have), "vector", flush=True)


# ----------------------------------------------------------------------------- cv [CPU]
def _name(emb, anch, q, method, seed=SEED):
    return E53.naming(emb, [{"image_id": r["image_id"], "box": r["box"], "lop": r["lop"]} for r in anch],
                      [(k, t) for k, t, *_ in q], K="all", seed=seed, method=method)


def cv():
    sel = RES / "selection.json"
    if sel.exists():
        raise SystemExit("selection.json da khoa — khong chon lai")
    emb = E53.load_emb(EMB)
    rows, _ = anchors()
    vids = sorted({r["video"] for r in rows})
    out = {}
    for meth in ("knn", "logistic"):
        per_v = {}
        for v in vids:
            tr = [r for r in rows if r["video"] != v]
            te = [(E53._bkey(r["image_id"], r["box"]), r["lop"]) for r in rows if r["video"] == v]
            if not te:
                continue
            m = E53.name_metrics(_name(emb, tr, te, meth))
            per_v[v] = {"n": m["n"], "top3": m["top3"], "top1": m["top1"], "macro_top1": m["macro_top1"]}
        t3 = [x["top3"] for x in per_v.values() if x["top3"] is not None]
        mac = [x["macro_top1"] for x in per_v.values() if x["macro_top1"] is not None]
        out[meth] = {"top3_tb_video": round(float(np.mean(t3)), 4), "macro_top1_tb_video": round(float(np.mean(mac)), 4),
                     "top3_video_thap_nhat": round(float(min(t3)), 4), "theo_video": per_v}
    a, b = out["knn"], out["logistic"]
    if abs(a["top3_tb_video"] - b["top3_tb_video"]) >= 0.02:
        pick = "knn" if a["top3_tb_video"] > b["top3_tb_video"] else "logistic"
        why = "top-3 TB video cao hon >= 0,02"
    elif abs(a["macro_top1_tb_video"] - b["macro_top1_tb_video"]) > 1e-9:
        pick = "knn" if a["macro_top1_tb_video"] > b["macro_top1_tb_video"] else "logistic"
        why = "hoa top-3 -> top-1 macro cao hon"
    else:
        pick, why = "knn", "hoa -> C0 (re hon)"
    _write(RES / "cv.json", {"at": _now(), "luat": "README §2.2", "ket_qua": out})
    _write(sel, {"at": _now(), "method": pick, "ly_do": why, "embedding": "E-crop0", "backbone": "DINOv2-small (EXP-034 encoder)",
                 "anh_mau_n_box": len(rows), "khoa_truoc_khi_cham_VALID": True})
    print(json.dumps({m: {k: out[m][k] for k in ("top3_tb_video", "macro_top1_tb_video", "top3_video_thap_nhat")} for m in out}),
          "-> CHON", pick, f"({why})")


# ----------------------------------------------------------------------------- score [CPU]
def _boot(rows, units, n=N_BOOT, seed=SEED):
    """KTC 95 % top-3 bootstrap theo video."""
    rng = np.random.default_rng(seed)
    by = defaultdict(list)
    for r in rows:
        by[units[r["image_id"]]].append(r)
    us = sorted(by)
    vals = []
    for _ in range(n):
        s = [r for u in rng.choice(us, size=len(us), replace=True) for r in by[u]]
        vals.append(np.mean([r["lop"] in r["top3"] for r in s]) if s else 0)
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


def score():
    out_p = RES / "score_valid.json"
    if out_p.exists():
        raise SystemExit("da cham VALID — khong cham lai")
    sel = _read(RES / "selection.json")
    emb = E53.load_emb(EMB)
    rows, _ = anchors()
    qa, qb, units = queries()
    res = {}
    for name, q in (("a_nhap_R1tile", qa), ("b_box_Andy", qb)):
        pred = _name(emb, rows, q, sel["method"])
        for p, (_, _, i, _, cls_rf) in zip(pred, q):
            p["image_id"], p["cls_rfdetr"] = i, cls_rf
        m = E53.name_metrics(pred)
        sup = [p for p in pred if p["supported"]]
        cnt = Counter(p["lop"] for p in sup)
        top3_cls = [c for c, _ in Counter(r["lop"] for r in rows).most_common(3)]       # moc doan 3 lop dong nhat ANH MAU (khong nhin VALID)
        maj1 = Counter(r["lop"] for r in rows).most_common(1)[0][0]
        base3 = sum(cnt[c] for c in top3_cls) / max(1, len(sup))
        base1 = cnt[maj1] / max(1, len(sup))
        sh = []
        rng = np.random.default_rng(SEED)
        for s in range(20):
            lab = [r["lop"] for r in rows]
            rng.shuffle(lab)
            shuf = [{**r, "lop": l} for r, l in zip(rows, lab)]
            mm = E53.name_metrics(_name(emb, shuf, q, sel["method"], seed=s))
            sh.append((mm["top1"], mm["top3"]))
        res[name] = {**m, "top3_ci95_video": _boot(sup, units), "moc_doan_3_lop_dong_nhat_top3": round(base3, 4),
                     "moc_doan_1_lop_top1": round(base1, 4), "lop_dong_nhat_anh_mau": top3_cls,
                     "xao_nhan_top1_tb": round(float(np.mean([x[0] for x in sh])), 4), "xao_nhan_top3_tb": round(float(np.mean([x[1] for x in sh])), 4)}
        if name == "a_nhap_R1tile":
            res[name]["rfdetr_tu_goi_top1"] = round(sum(p["cls_rfdetr"] == p["lop"] for p in sup) / max(1, len(sup)), 4)
    a = res["a_nhap_R1tile"]
    dat1 = a["top3"] is not None and a["top3"] >= 0.80 and a["top3_ci95_video"][0] > a["moc_doan_3_lop_dong_nhat_top3"]
    dat2 = a["top1"] is not None and a["top1"] > a.get("rfdetr_tu_goi_top1", RFDETR_TOP1) and a["top1"] > a["xao_nhan_top1_tb"]
    nhan = "DAT" if dat1 and dat2 else ("KHONG_DAT" if (a["top3"] or 0) < 0.70 else "INCONCLUSIVE")
    _write(out_p, {"at": _now(), "selection": sel, "ket_qua": res, "tieu_chi": {"top3_ge_080_va_ktc_tren_moc": dat1,
                                                                                 "top1_hon_rfdetr_va_xao": dat2}, "nhan": nhan})
    for k, r in res.items():
        print(k, {x: r.get(x) for x in ("n", "n_unsupported_class", "top1", "top3", "top3_ci95_video", "macro_top1",
                                         "moc_doan_3_lop_dong_nhat_top3", "moc_doan_1_lop_top1", "xao_nhan_top1_tb", "xao_nhan_top3_tb",
                                         "rfdetr_tu_goi_top1")})
        print("   theo lop", r["top1_by_class"], "| nham", dict(sorted(r["confusion"].items(), key=lambda t: -t[1])[:5]))
    print("NHAN:", nhan)


if __name__ == "__main__":
    {"data": data, "embed": embed, "cv": cv, "score": score}[sys.argv[1]]()
