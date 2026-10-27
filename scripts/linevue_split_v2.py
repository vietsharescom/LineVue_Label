#!/usr/bin/env python3
"""LVL-FID-019 v1.0 §3.2b E1 (QD 149 / 150 / 151, CONS-046 / 047) — chia `inspection_14` (vai tro `test`) THEO KHOI thanh
I-gold (gold `decision` o 16 + gold_final) va I-handover (`handover50_v2`, test ban giao EXP-060). CHI DOC manifest v4 —
KHONG mo anh, KHONG chay model.
  - khoi = gop `algorithmic_cluster` (physical_unit_id) lien ke co khoang khung < GAP (120)
  - 8 khoi anomaly-thu-muc chia 4 / 4 · I-gold >= 15 khoi (4 anomaly + >= 11 good), 2 anh / khoi (2 khung xa nhat) neu
    khoi >= 2 anh, thieu thi them khoi -> >= 30 anh · I-handover = khoi con lai, 25 anomaly + 25 good, vong tron theo cluster
  - trong I-handover: chon truoc 10 anh VE MU (5 anomaly / 5 good, khac khoi neu duoc) + 5 anh CHAM LAI sau >= 1 ngay
    (ngoai 10 anh mu) — EXP-060 v1.0 §2.3
  - khong kha thi -> SPLIT_INFEASIBLE (exit 2), KHONG noi luat
  - KHOA: tep da co -> khong ghi de. `handover50_v1` (QD 65) giu nguyen, chi ghi "superseded_by" trong tep v2.
  python scripts/linevue_split_v2.py dry | build"""
import hashlib
import json
import random
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAN = ROOT / "projects/linevue/split/v4/manifest.json"
V1 = ROOT / "projects/linevue/handover/handover50_v1.json"
OUT_HO = ROOT / "projects/linevue/handover/handover50_v2.json"
OUT_GOLD = ROOT / "projects/linevue/data/splits/igold_v1.json"
SEED, GAP, ROLE = 20261026, 120, "test"
N_AN_BLOCKS_EACH, GOLD_MIN_BLOCKS, GOLD_MIN_IMGS, HO_PER_LABEL = 4, 15, 30, 25
N_BLIND_PER_LABEL, N_RECHECK = 5, 5


class SplitInfeasible(Exception):
    pass


def unit(r):
    return r.get("physical_unit_id") or r.get("group_id") or r["image_id"]


def blocks_of(rows, gap=GAP):
    """Gop cluster lien ke (theo khung) co khoang < gap thanh khoi. Tra list khoi, moi khoi = list anh theo khung."""
    t = sorted(rows, key=lambda r: (int(r["frame"]), r["image_id"]))
    if not t:
        return []
    bl = [[t[0]]]
    for a, b in zip(t, t[1:]):
        if unit(a) != unit(b) and int(b["frame"]) - int(a["frame"]) >= gap:
            bl.append([])
        bl[-1].append(b)
    return bl


def is_anomaly(block):
    return any(r["folder"] == "anomaly" for r in block)


def two_far(block):
    fr = sorted(block, key=lambda r: (int(r["frame"]), r["image_id"]))
    return [fr[0], fr[-1]] if len(fr) >= 2 else fr


def split(bl, seed=SEED):
    rng = random.Random(seed)
    an = [i for i, b in enumerate(bl) if is_anomaly(b)]
    gd = [i for i, b in enumerate(bl) if not is_anomaly(b)]
    if len(an) < 2 * N_AN_BLOCKS_EACH:
        raise SplitInfeasible(f"chi {len(an)} khoi anomaly < {2 * N_AN_BLOCKS_EACH}")
    rng.shuffle(an)
    rng.shuffle(gd)
    gold_b = an[:N_AN_BLOCKS_EACH]
    ho_an = an[N_AN_BLOCKS_EACH:2 * N_AN_BLOCKS_EACH]
    gold = [r for i in gold_b for r in two_far(bl[i])]
    gd_order = [i for i in gd if len(bl[i]) >= 2] + [i for i in gd if len(bl[i]) < 2]
    k = 0
    while (len(gold_b) < GOLD_MIN_BLOCKS or len(gold) < GOLD_MIN_IMGS) and k < len(gd_order):
        i = gd_order[k]
        k += 1
        gold_b.append(i)
        gold += two_far(bl[i])
    ho_b = ho_an + [i for i in gd if i not in gold_b]
    ho = []
    for lab in ("anomaly", "good"):
        by_c = defaultdict(list)
        for i in ho_b:
            for r in bl[i]:
                if r["folder"] == lab:
                    by_c[unit(r)].append(r)
        cs = sorted(by_c)
        rng.shuffle(cs)
        pick = []
        while len(pick) < HO_PER_LABEL and any(by_c[c] for c in cs):
            for c in cs:
                if len(pick) >= HO_PER_LABEL:
                    break
                if by_c[c]:
                    imgs = sorted(by_c[c], key=lambda r: r["image_id"])
                    pick.append(imgs.pop(rng.randrange(len(imgs))))
                    by_c[c] = imgs
        ho += pick
    return gold_b, gold, ho_b, ho


def pick_blind_recheck(ho, bi, seed=SEED):
    rng = random.Random(seed + 1)
    blind = []
    for lab in ("anomaly", "good"):
        cand = sorted([r for r in ho if r["folder"] == lab], key=lambda r: r["image_id"])
        rng.shuffle(cand)
        used_b, sel = set(), []
        for r in cand:                       # khac khoi truoc
            if bi[r["image_id"]] not in used_b:
                sel.append(r)
                used_b.add(bi[r["image_id"]])
            if len(sel) == N_BLIND_PER_LABEL:
                break
        for r in cand:                       # thieu khoi -> lay them trong khoi da co
            if len(sel) == N_BLIND_PER_LABEL:
                break
            if r not in sel:
                sel.append(r)
        blind += sel
    rest = sorted([r for r in ho if r not in blind], key=lambda r: r["image_id"])
    rng.shuffle(rest)
    return blind, rest[:N_RECHECK]


def check(bl, gold_b, gold, ho_b, ho, blind, recheck):
    bi = {r["image_id"]: i for i, b in enumerate(bl) for r in b}
    an_b = {i for i, b in enumerate(bl) if is_anomaly(b)}
    gb, hb = {bi[r["image_id"]] for r in gold}, {bi[r["image_id"]] for r in ho}
    gf = [int(r["frame"]) for r in gold]
    hf = [int(r["frame"]) for r in ho]
    res = {"gold_blocks": len(gb), "gold_imgs": len(gold), "gold_anomaly_blocks": len(gb & an_b),
           "gold_imgs_anomaly": sum(r["folder"] == "anomaly" for r in gold),
           "ho_blocks": len(hb), "ho_imgs": len(ho), "ho_anomaly_blocks": len(hb & an_b),
           "ho_imgs_anomaly": sum(r["folder"] == "anomaly" for r in ho),
           "block_overlap": len(gb & hb),
           "img_overlap": len({r["image_id"] for r in gold} & {r["image_id"] for r in ho}),
           "min_frame_gap_gold_ho": min(abs(a - b) for a in gf for b in hf) if gf and hf else None,
           "blind": len(blind), "blind_anomaly": sum(r["folder"] == "anomaly" for r in blind),
           "recheck": len(recheck), "recheck_in_blind": len({r["image_id"] for r in recheck} & {r["image_id"] for r in blind})}
    ok = (res["gold_blocks"] >= GOLD_MIN_BLOCKS and res["gold_imgs"] >= GOLD_MIN_IMGS
          and res["gold_anomaly_blocks"] == N_AN_BLOCKS_EACH and res["ho_anomaly_blocks"] == N_AN_BLOCKS_EACH
          and res["ho_imgs"] == 2 * HO_PER_LABEL and res["ho_imgs_anomaly"] == HO_PER_LABEL
          and res["block_overlap"] == 0 and res["img_overlap"] == 0
          and (res["min_frame_gap_gold_ho"] or 0) >= GAP
          and res["blind"] == 2 * N_BLIND_PER_LABEL and res["blind_anomaly"] == N_BLIND_PER_LABEL
          and res["recheck"] == N_RECHECK and res["recheck_in_blind"] == 0)
    res["status"] = "OK" if ok else "SPLIT_INFEASIBLE"
    return res


def item(r, block, roles=()):
    return {"image_id": r["image_id"], "sha256": r["sha256"], "label_khach": r["folder"], "unit": unit(r),
            "group_id": r.get("group_id"), "run": r["run"], "frame": int(r["frame"]), "path": r["path"],
            "block": f"b{block:02d}", **({"roles": list(roles)} if roles else {})}


def run(rows, seed=SEED):
    t = [r for r in rows if r.get("role") == ROLE]
    bl = blocks_of(t)
    bi = {r["image_id"]: i for i, b in enumerate(bl) for r in b}
    gold_b, gold, ho_b, ho = split(bl, seed)
    blind, recheck = pick_blind_recheck(ho, bi, seed)
    res = check(bl, gold_b, gold, ho_b, ho, blind, recheck)
    return bl, bi, gold, ho, blind, recheck, res


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "dry"
    raw = MAN.read_bytes()
    m = json.loads(raw)
    rows = m["images"] if isinstance(m, dict) and "images" in m else m
    bl, bi, gold, ho, blind, recheck, res = run(rows)
    sha = hashlib.sha256(raw).hexdigest()
    print(json.dumps({"manifest_sha256": sha, "n_blocks": len(bl), "gap": GAP, "seed": SEED, **res}, indent=1))
    if res["status"] != "OK":
        print("SPLIT_INFEASIBLE — khong ghi, khong noi luat")
        return 2
    if cmd != "build":
        return 0
    for p in (OUT_HO, OUT_GOLD):
        if p.exists():
            print(f"DA KHOA: {p.relative_to(ROOT)} da co — khong ghi de (sua = tao ban moi + ly do)")
            return 1
    v1_sha = hashlib.sha256(V1.read_bytes()).hexdigest() if V1.exists() else None
    blind_ids, re_ids = {r["image_id"] for r in blind}, {r["image_id"] for r in recheck}
    common = {"qd": "QD 149 / 150 / 151 (Andy #1908 / #1911 / #1919)", "fid": "LVL-FID-019 v1.0 §3.2b E1",
              "nguon": "projects/linevue/split/v4/manifest.json role=test (inspection_14)", "manifest_sha256": sha,
              "seed": SEED, "gap_khung": GAP, "n_khoi": len(bl),
              "cach_chon": "mu: chi doc manifest (role / thu muc khach / cluster / khung / sha256) — khong mo anh, khong chay model",
              "chon_luc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "nguoi_duyet": "Andy Phan", "kiem": res}
    ho_items = [item(r, bi[r["image_id"]], [x for x, s in (("blind_first", blind_ids), ("recheck", re_ids))
                                             if r["image_id"] in s]) for r in ho]
    gold_items = [item(r, bi[r["image_id"]]) for r in gold]
    ho_doc = {**common, "srs": "SRS-P1-001", "exp": "LVL-EXP-060 v1.0", "muc_dich": "test ban giao — chi chay mot lan",
              "supersedes": {"file": "projects/linevue/handover/handover50_v1.json", "sha256": v1_sha,
                             "ly_do": "CA-065: v1 chiem ca 8 cluster anomaly cua inspection_14 -> I-gold khong con anomaly; "
                                      "v1 chua tung mo anh / chay model"},
              "n": len(ho_items), "n_khoi": len({i["block"] for i in ho_items}), "items": ho_items}
    gold_doc = {**common, "exp": "LVL-EXP-059 v1.0 (o 16) + gold_final", "muc_dich": "I-gold — Andy ve mu nhieu lop + unsure",
                "n": len(gold_items), "n_khoi_gold": len({i["block"] for i in gold_items}), "items": gold_items}
    for p, d in ((OUT_HO, ho_doc), (OUT_GOLD, gold_doc)):
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(p)
        print(f"da ghi {p.relative_to(ROOT)} sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:16]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
