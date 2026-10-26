"""LVL-EXP-053 v0.3 (APPROVED — QD 130 / 131) — Stage 0 tron vong tren GT3 v1.3 (FID-018 v1.2).
  python scripts/run_exp.py LVL-EXP-053 -- python experiments/LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/exp053.py <buoc>
Buoc (README §7):
  prep                 [CPU] kiem sha256 thuoc + Class Card hash · dung anh mau A-cu / A-moi · bang ro · nap N2 (EXP-044)
  gpt --confirm-cost   [API] N1-P0 (S2.v1 = A-box) + N1-P1 (domain + detect_prompt) tren 24 anh — can gia token
                       (--price-in / --price-out USD / 1M token, hoac config nguon.N1.price); tran 1 USD tong
  merge                [CPU] N3 = N1-P1 ∪ N2 (luat §3)
  sam3                 [GPU] mask + OBB (SAM 3 M0, QD 87) tu box moi nguon + box Andy
  name                 [GPU] vector DINOv2-small E-crop0 cho box anh mau + box Andy + box nhap
  score                [CPU] MOT LAN -> results/score.json + score.md (box tam / IoU 0,3 · KTC · hieu cap · ten C0 / C1 ·
                       duong K · predicted-box · o 5 de xuat)
  record --by --reason [so] ghi o 5 thoi diem A (decide.record_signal) — chi sau khi Andy xem ket qua
Chua co (ghi ro): N0 Qwen A11_vote2 (HOAN — QD 131) · push_mark / pull_mark CVAT danh dau mask / OBB (viet sau buoc sam3).
@req SRS-CS-001 SRS-CS-005 SRS-CS-009 SRS-CS-010 SRS-P1-004"""
import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-053"
RES = HERE / "results"

from lvl import stage0_e2e as s0  # noqa: E402

SOURCES = ("N1-P0", "N1-P1", "N2", "N3")


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _write(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def project():
    return yaml.safe_load((ROOT / C["project_config"]).read_text(encoding="utf-8"))


def manifest():
    return {r["image_id"]: r for r in _read(ROOT / C["data"]["manifest"])}


def thuoc(which, P=None):
    t = C["thuoc"][which]
    return s0.load_gt3(ROOT / t["file"], P or project(), expect_sha256=t["sha256"])


def card_hash(P):
    cc = P["class_card"]
    body = {"ontology_version": cc.get("ontology_version"), "classes": P["classes"], "non_defect": P.get("non_defect")}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def crops():
    return {r["image_id"]: json.loads(r["crop_xyxy"]) for r in csv.DictReader((ROOT / C["data"]["cable_map"]).open(encoding="utf-8"))}


def image_path(mf, i):
    return ROOT / C["data"]["root"] / mf[i]["path"]


# ----------------------------------------------------------------------------- prep [CPU]
def anchors_from_register(mf, gt_ids):
    """Anh mau tu so muc dich QD 118 (chi train_fit, khong anh thuoc). -> {bo: [{anchor_id, image_id, box, lop}]}."""
    A = C["anh_mau"]
    items = [x for x in _read(ROOT / A["so"])["items"] if x["muc_dich"] == A["muc_dich"]]
    imgs = {"A-cu": {x["image_id"] for x in items if x["nguon_bo"] in A["bo_cu"]},
            "A-moi": {x["image_id"] for x in items if x["nguon_bo"] in A["bo_moi"]}}
    boxes = [b for b in _jl(ROOT / A["box"]) if b["set"] in A["bo_box"] and b.get("lop_v15") not in (None, "chua_gan_lop")]
    out, bad = {}, []
    for name, ims in imgs.items():
        rows = []
        for k, b in enumerate(boxes):
            i = b["image_id"]
            if i not in ims:
                continue
            if mf.get(i, {}).get("role") != "train_fit" or i in gt_ids:
                bad.append(i)
                continue
            rows.append({"anchor_id": f"{b['set']}:{i}:{k}", "image_id": i, "box": b["bbox"], "lop": b["lop_v15"], "set": b["set"]})
        out[name] = rows
    if bad:
        raise SystemExit(f"DUNG: {len(set(bad))} anh mau khong phai train_fit hoac nam trong thuoc (vd {sorted(set(bad))[:2]})")
    return out


def n2_from_exp044(ids):
    """EXP-044 §4d 'P1 V1-rank top3' (S4 + S5, Qwen xep hang — QD 112 / 113) — dung lai, khong chay lai."""
    N = C["nguon"]["N2"]
    props = _read(ROOT / N["props"])["proposals"]
    S = {r["key"]: r["s"] for r in _jl(ROOT / N["qwen"])}
    srt = sorted(S.values())
    out = {}
    for i in ids:
        L = [{"box": p["box"], "rank_pct": p["rank_pct"], "s": S[f"{i}:{k}"],
              "v1": (p["rank_pct"] + float(np.searchsorted(srt, S[f"{i}:{k}"], side="right")) / len(srt)) / 2}
             for k, p in enumerate(props.get(i, [])) if f"{i}:{k}" in S]
        out[i] = sorted(L, key=lambda p: -p["v1"])[:N["top_k"]]
    return out


def prep():
    P = project()
    mf = manifest()
    g13, g12 = thuoc("chinh", P), thuoc("kem", P)
    if g13["images"] != g12["images"]:
        raise SystemExit("DUNG: v1.3 va v1.2 khac danh sach anh")
    ids = g13["images"]
    common = s0.common_box_ids(g12, g13)
    anch = anchors_from_register(mf, set(ids))
    leak = {}
    for name, rows in anch.items():
        ai = {r["image_id"] for r in rows}
        leak[name] = {"chung_anh": len(ai & set(ids)),
                      "chung_group_id": len({mf[i]["group_id"] for i in ai} & {mf[i]["group_id"] for i in ids}),
                      "chung_video": f"{len({mf[i]['run'] for i in ai} & {mf[i]['run'] for i in ids})} / {len({mf[i]['run'] for i in ids})}"}
    by = {name: {} for name in anch}
    for name, rows in anch.items():
        for r in rows:
            by[name].setdefault(r["lop"], {"box": 0, "anh": set()})
            by[name][r["lop"]]["box"] += 1
            by[name][r["lop"]]["anh"].add(r["image_id"])
    n2 = n2_from_exp044(ids)
    kinds = {}
    for v in g13["boxes"].values():
        for b in v:
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
    rec = {"at": _now(), "thuoc": {"chinh": {"sha256": g13["sha256"], "n_box": sum(len(v) for v in g13["boxes"].values()), "kinds": kinds},
                                  "kem": {"sha256": g12["sha256"], "box_id_chung_giu_nguyen": len(common)}},
           "n_images": len(ids), "n_units_group_id": len({mf[i]["group_id"] for i in ids}),
           "class_card": {"ontology_version": P["class_card"].get("ontology_version"), "config_hash": card_hash(P)},
           "anh_mau": {name: {"n_anh": len({r["image_id"] for r in rows}), "n_box": len(rows),
                              "theo_lop": {k: {"box": v["box"], "anh": len(v["anh"])} for k, v in sorted(by[name].items())}}
                       for name, rows in anch.items()},
           "ro": leak, "N2": {"n_box": sum(len(v) for v in n2.values()), "nguon": C["nguon"]["N2"]}}
    _write(RUNS / "anchors.json", {"at": rec["at"], "anchors": anch})
    _write(RUNS / "n2.json", {"at": rec["at"], "preds": n2})
    _write(RUNS / "common_box_ids.json", common)
    _write(RES / "prep.json", rec)
    print(json.dumps(rec, ensure_ascii=False, indent=1))


# ----------------------------------------------------------------------------- gpt [API]
def gpt_cfgs(P):
    from lvl import gpt_region as gr
    e37 = yaml.safe_load((ROOT / C["nguon"]["N1"]["exp037_dir"] / "config.yaml").read_text(encoding="utf-8"))
    e38 = yaml.safe_load((ROOT / "experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/config.yaml").read_text(encoding="utf-8"))
    p0 = gr.config_from_run(_jl(ROOT / "runs/LVL-EXP-038/gpt_crop.jsonl"), e37, e38)
    fmt = e37["prompts"]["A_box"].split("may need repair.", 1)[1].strip()          # cau dinh dang dau ra cua A-box, nguyen van
    text = f"{' '.join(P['domain'].split())} {' '.join(P['detect_prompt'].split())} {fmt}".replace("{{", "{").replace("}}", "}")
    p1 = {**p0, "version": "S2.v1-P1-classcard", "prompt": text, "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
          "source": {**p0["source"], "note": "N1-P1 EXP-053: chi doi prompt = domain + detect_prompt (yaml) + cau dinh dang A-box"}}
    p1["config_hash"] = gr.config_hash(p1)
    return {"N1-P0": p0, "N1-P1": p1}


def gpt(price, confirm):
    from PIL import Image

    from lvl import gpt_region as gr
    P = project()
    cfgs = gpt_cfgs(P)
    ids, mf, cr = thuoc("chinh", P)["images"], manifest(), crops()
    miss = [i for i in ids if i not in cr]
    if miss:
        raise SystemExit(f"DUNG: thieu khung cat cap {miss[:2]}")
    cache = RUNS / "gpt_cache.jsonl"
    cached = {r["key"] for r in _jl(cache)}
    todo = sum(1 for arm, cfg in cfgs.items() for i in ids
               if hashlib.sha256(f"{mf[i]['sha256']}:{cfg['config_hash']}".encode()).hexdigest() not in cached)
    print(json.dumps({arm: {"version": c["version"], "config_hash": c["config_hash"][:12], "prompt": c["prompt"]} for arm, c in cfgs.items()},
                     ensure_ascii=False, indent=1))
    print(f"can goi API: {todo} luot (da cache {2 * len(ids) - todo})", flush=True)
    if todo and not confirm:
        raise SystemExit("them --confirm-cost de goi API (tran tong N1 = %.2f USD)" % C["nguon"]["N1"]["cost_cap_usd"])
    tok_cap = int(C["nguon"]["N1"]["token_cap"])
    if todo and not price:
        # khong doan gia (gpt_region): tran theo TOKEN thay USD (Andy #1771 "DUYET NHIEU LA DU") — chi phi that doc o hoa don
        print(f"khong co gia token -> tran {tok_cap} token tong (vao + ra); usd trong ban ghi = 0 (chua quy doi)", flush=True)
    client = None
    if todo:
        sys.path.insert(0, str(ROOT / C["nguon"]["N1"]["exp037_dir"]))
        import exp037
        exp037.load_key()
        from openai import OpenAI
        client = OpenAI()
    cap, spent, out = float(C["nguon"]["N1"]["cost_cap_usd"]), 0.0, {}
    used = {"tok": 0, "max_call": int(C["nguon"]["N1"]["est_tokens_per_call"])}

    def capped(cfg, jpeg):
        if used["tok"] + used["max_call"] > tok_cap:            # dung TRUOC luot goi (uoc luot toi = lon nhat da gap)
            raise SystemExit(f"DUNG: da dung {used['tok']} + uoc {used['max_call']} > tran {tok_cap} token")
        r = gr.call_openai(client, cfg, jpeg)
        t = r["tokens_in"] + r["tokens_out"]
        used["tok"] += t
        used["max_call"] = max(used["max_call"], t)
        return r
    for arm, cfg in cfgs.items():
        run = gr.Runner(cfg, cache, (lambda jpeg, cfg=cfg: capped(cfg, jpeg)), price=price or {"in_per_mtok": 0, "out_per_mtok": 0},
                        est_call_usd=0.006, cost_cap_usd=max(cap - spent, 1e-9))
        preds, unread = {}, 0
        for i in ids:
            crop = cr[i]
            r = run.ask(mf[i]["sha256"], lambda i=i, crop=crop: gr.prepare_image(Image.open(image_path(mf, i)), crop, cfg["prep"])[0],
                        meta={"image_id": i, "arm": arm})
            items = gr.parse_answer(r["raw"])
            if items is None:
                unread += 1
                items = []
            pp = gr.postprocess(gr.to_image(items, crop), crop)
            preds[i] = [{"box": b["box"], "label": b["label"], "proposal_rank": b["proposal_rank"]} for b in pp["boxes"]]
        spent += run.spent
        out[arm] = {"preds": preds, "unreadable": unread, "spent_usd": round(run.spent, 4), "n_api": run.n_api, "config": cfg}
        _write(RUNS / f"{arm.lower().replace('-', '_')}.json", out[arm])
        print(f"{arm}: {sum(len(v) for v in preds.values())} box · khong doc {unread} · {run.n_api} luot API · {run.spent:.4f} USD", flush=True)
    toks = [r for r in _jl(cache)]
    _write(RES / "gpt.json", {"at": _now(), **{a: {k: v for k, v in o.items() if k not in ("preds", "config")} for a, o in out.items()},
                              "tong_usd": round(spent, 4) if price else None,
                              "token": {"vao": sum(r["tokens_in"] for r in toks), "ra": sum(r["tokens_out"] for r in toks),
                                        "tran": tok_cap, "luot_cache": len(toks)},
                              "ghi_chu": None if price else "khong co gia token — tran theo token; chi phi that xem hoa don OpenAI"})


# ----------------------------------------------------------------------------- merge [CPU]
def load_source(name):
    f = {"N1-P0": "n1_p0.json", "N1-P1": "n1_p1.json", "N2": "n2.json", "N3": "n3.json"}[name]
    p = RUNS / f
    return _read(p)["preds"] if p.exists() else None


def merge():
    n1, n2 = load_source("N1-P1"), load_source("N2")
    if n1 is None or n2 is None:
        raise SystemExit("DUNG: can n1_p1.json (buoc gpt) + n2.json (buoc prep)")
    n3 = s0.merge_n3(n1, n2, C["nguon"]["merge_iou"])
    cnt = {}
    for v in n3.values():
        for p in v:
            cnt[p["source"]] = cnt.get(p["source"], 0) + 1
    _write(RUNS / "n3.json", {"at": _now(), "rule": f"tam hai chieu hoac IoU >= {C['nguon']['merge_iou']}, giu hinh hoc N1-P1",
                              "preds": n3, "source_counts": cnt})
    print(json.dumps(cnt))


# ----------------------------------------------------------------------------- sam3 [GPU]
def _bkey(i, b):
    return f"{i}:" + ",".join(f"{v:.1f}" for v in b)


def all_boxes():
    """Moi box can mask / vector: nhap moi nguon co san + box Andy (loi + shadow)."""
    g = thuoc("chinh")
    out = {}
    for i in g["images"]:
        out.setdefault(i, {})
        for b in g["boxes"][i]:
            out[i][_bkey(i, b["bbox"])] = b["bbox"]
    for s in SOURCES:
        P = load_source(s)
        for i, v in (P or {}).items():
            for p in v:
                out.setdefault(i, {})[_bkey(i, p["box"])] = p["box"]
    return out


def sam3():
    from PIL import Image

    from lvl import sam3_mode as sm
    from lvl.geometry import encode_rle, mask_obb
    sys.path.insert(0, str(ROOT / C["sam3"]["exp042_dir"]))
    import exp042 as e42
    mf, todo = manifest(), all_boxes()
    out = RUNS / "sam3.jsonl"
    done = {r["key"] for r in _jl(out)}
    rest = [(i, k, b) for i, d in todo.items() for k, b in d.items() if k not in done]
    print(f"SAM 3 {C['sam3']['mode']}: con {len(rest)} box", flush=True)
    if not rest:
        return
    seg, lic = e42._seg()
    try:
        with out.open("a", encoding="utf-8") as fh:
            cur = im = None
            for n, (i, k, b) in enumerate(rest):
                if i != cur:
                    im, cur = Image.open(image_path(mf, i)).convert("RGB"), i
                mk, o, meta = sm.segment_box(seg, im, [b[0], b[1], b[0] + b[2], b[1] + b[3]], C["sam3"]["mode"])
                obb = mask_obb(mk) if mk.any() else None
                fh.write(json.dumps({"key": k, "image_id": i, "box": b, "mask_rle": encode_rle(mk) if mk.any() else None,
                                     "obb": obb, "scores": [round(s, 4) for s in o["scores"]], "meta": meta,
                                     "model_revision": lic["model_revision_checked"], "at": _now()}, ensure_ascii=False, default=float) + "\n")
                fh.flush()
                if n % 50 == 0:
                    print(f"({n + 1}/{len(rest)})", flush=True)
    finally:
        seg.unload()


# ----------------------------------------------------------------------------- name [GPU]
def load_emb(p=None):
    p = Path(p or RUNS / "emb.npz")
    if not p.exists():
        return {}
    z = np.load(p, allow_pickle=False)
    return {str(k): v for k, v in zip(z["keys"], z["vecs"])}


def save_emb(d, p=None):
    p = Path(p or RUNS / "emb.npz")
    p.parent.mkdir(parents=True, exist_ok=True)
    ks = sorted(d)
    np.savez(p, keys=np.array(ks), vecs=np.stack([d[k] for k in ks]).astype(np.float32))


def name():
    from PIL import Image

    from lvl import anchors as A
    sys.path.insert(0, str(ROOT / C["goi_ten"]["exp034_dir"]))
    import exp034 as e34
    ecfg = yaml.safe_load((ROOT / C["goi_ten"]["exp034_dir"] / "config.yaml").read_text(encoding="utf-8"))["encoder"]
    mf = manifest()
    want = all_boxes()
    for rows in _read(RUNS / "anchors.json")["anchors"].values():
        for r in rows:
            want.setdefault(r["image_id"], {})[_bkey(r["image_id"], r["box"])] = r["box"]
    have = load_emb()
    rest = {i: {k: b for k, b in d.items() if k not in have} for i, d in want.items()}
    n = sum(len(d) for d in rest.values())
    print(f"vector {C['goi_ten']['embedding']}: con {n} box", flush=True)
    if not n:
        return
    enc = e34.make_encoder(ecfg)
    m = C["goi_ten"]["embedding"]
    for j, (i, d) in enumerate(sorted(rest.items())):
        if not d:
            continue
        img = np.asarray(Image.open(image_path(mf, i)).convert("RGB"))
        keys = list(d)
        cls, _ = enc.forward([A.crop_square(img, d[k], A.CROP_MARGIN[m])[0] for k in keys])
        have.update({k: cls[t].astype(np.float32) for t, k in enumerate(keys)})
        if j % 20 == 0:
            save_emb(have)
            print(f"anh {j + 1}/{len(rest)}", flush=True)
    save_emb(have)


# ----------------------------------------------------------------------------- push_mark / pull_mark [CVAT]
MARK_TASK, MARK = RUNS / "mark_task.json", RUNS / "mark.json"
DAT = ["chua_xet", "dat", "khong_dat"]


def _cvat_mask(m):
    """mask numpy -> points shape 'mask' CVAT (RLE theo hang trong bbox + [l, t, r, b]) — nhu scripts/cvat_roundtrip.py (T4 PASS)."""
    ys, xs = np.nonzero(m)
    l, t, r, b = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    flat = m[t:b + 1, l:r + 1].astype(np.uint8).ravel()
    ch = np.flatnonzero(np.diff(flat)) + 1
    edges = np.concatenate([[0], ch, [len(flat)]])
    runs = list(np.diff(edges))
    if flat[0] == 1:
        runs = [0] + runs
    return [float(x) for x in runs] + [float(l), float(t), float(r), float(b)]


def mark_items():
    """Andy #1771 (chon cach 1): moi box nhap (N1-P0 / N1-P1 / N2, khac nhau) CHAM vet + 48 box Andy chon ngau nhien trai lop (seed)."""
    g = thuoc("chinh")
    items, seen = [], {}
    for s in ("N1-P0", "N1-P1", "N2"):
        for i, v in (load_source(s) or {}).items():
            D = [b for b in g["boxes"][i] if b["kind"] == "defect"]
            for p in v:
                k = _bkey(i, p["box"])
                if k in seen:
                    seen[k]["nguon"].append(s)
                elif any(s0.touch(p["box"], b["bbox"]) for b in D):
                    seen[k] = {"key": k, "image_id": i, "box": p["box"], "nguon": [s]}
                    items.append(seen[k])
    rng = np.random.default_rng(C["seed"])
    by = {}
    for i in g["images"]:
        for b in g["boxes"][i]:
            if b["kind"] == "defect":
                by.setdefault(b["lop"], []).append({"key": _bkey(i, b["bbox"]), "image_id": i, "box": b["bbox"], "nguon": ["ANDY"], "lop": b["lop"]})
    for c in by:
        by[c] = [by[c][t] for t in rng.permutation(len(by[c]))]
    pick, n = [], int(C["danh_dau"]["mau_box_andy"])
    while len(pick) < n and any(by.values()):                       # vong tron theo lop -> lop it van co mat
        for c in sorted(by):
            if by[c] and len(pick) < n:
                pick.append(by[c].pop())
    return items + [x for x in pick if x["key"] not in seen]


def push_mark():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    if MARK_TASK.exists():
        raise SystemExit("da co task danh dau — khong tao lai")
    sam = {r["key"]: r for r in _jl(RUNS / "sam3.jsonl")}
    items = mark_items()
    miss = [x["key"] for x in items if x["key"] not in sam]
    if miss:
        raise SystemExit(f"DUNG: {len(miss)} box chua co mask (chay lai sam3)")
    mf, ids = manifest(), thuoc("chinh")["images"]
    fr = {i: f for f, i in enumerate(ids)}
    client, org, ver = connect()
    sel = lambda n: models.AttributeRequest(name=n, mutable=True, input_type="select", default_value="chua_xet", values=DAT)  # noqa: E731
    mid = models.AttributeRequest(name="mid", mutable=False, input_type="text", default_value="", values=[""])
    labs = [models.PatchedLabelRequest(name="kiem", type="mask", attributes=[mid, sel("mask_dat"), sel("obb_dat")]),
            models.PatchedLabelRequest(name="obb", type="rectangle", attributes=[
                models.AttributeRequest(name="mid", mutable=False, input_type="text", default_value="", values=[""])])]
    name = f"linevue-exp053-danh-dau-mask-obb-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, labels=labs), resource_type=ResourceType.LOCAL,
                                         resources=[str(image_path(mf, i)) for i in ids],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    L = {l.name: l for l in task.get_labels()}
    A = {(l.name, a.name): a.id for l in L.values() for a in l.attributes}
    shapes, auto = [], {}
    for n, x in enumerate(items):
        x["mid"] = f"m{n:03d}"
        r = sam[x["key"]]
        if not r["mask_rle"]:
            auto[x["key"]] = {"mask_ok": False, "obb_ok": False, "ly_do": "mask rong"}
            continue
        m = decode_rle(r["mask_rle"])
        shapes.append(models.LabeledShapeRequest(type="mask", frame=fr[x["image_id"]], label_id=L["kiem"].id, points=_cvat_mask(m),
                                                 attributes=[models.AttributeValRequest(spec_id=A[("kiem", "mid")], value=x["mid"])]))
        o = r["obb"]
        shapes.append(models.LabeledShapeRequest(type="rectangle", frame=fr[x["image_id"]], label_id=L["obb"].id, rotation=o["theta"],
                                                 points=[o["cx"] - o["w"] / 2, o["cy"] - o["h"] / 2, o["cx"] + o["w"] / 2, o["cy"] + o["h"] / 2],
                                                 attributes=[models.AttributeValRequest(spec_id=A[("obb", "mid")], value=x["mid"])]))
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    rec = {"at": _now(), "org": org, "cvat_server": ver, "task_id": task.id, "task": name, "frame_images": ids,
           "n_items": len(items), "n_nhap": sum(x["nguon"] != ["ANDY"] for x in items), "n_andy": sum(x["nguon"] == ["ANDY"] for x in items),
           "auto": auto, "items": items, "shapes_dat": len(shapes)}
    _write(MARK_TASK, rec)
    print(json.dumps({k: rec[k] for k in ("task_id", "task", "n_items", "n_nhap", "n_andy", "shapes_dat")}, ensure_ascii=False))


def pull_mark(confirm):
    from lvl import stage1
    from lvl.cvat_client import connect
    if not confirm:
        raise SystemExit("can --confirm (Andy bao da danh dau xong)")
    t = _read(MARK_TASK)
    client, _, _ = connect()
    tk = client.tasks.retrieve(t["task_id"])
    got = stage1.pull_task(client, t["task_id"])
    by_mid = {s["attributes"].get("mid"): s["attributes"] for s in got["shapes"] if s["label"] == "kiem"}
    out = dict(t["auto"])
    for x in t["items"]:
        if x["key"] in out:
            continue
        a = by_mid.get(x["mid"]) or {}
        out[x["key"]] = {"mask_ok": {"dat": True, "khong_dat": False}.get(a.get("mask_dat")),
                         "obb_ok": {"dat": True, "khong_dat": False}.get(a.get("obb_dat")), "mid": x["mid"]}
    n_unrev = sum(v["mask_ok"] is None or v["obb_ok"] is None for v in out.values())
    _write(MARK, {"pulled_at": _now(), "cvat_updated": str(tk.updated_date), "task_id": t["task_id"], "n": len(out),
                  "chua_xet": n_unrev, "marks": out})
    print(json.dumps({"n": len(out), "chua_xet": n_unrev, "cvat_updated": str(tk.updated_date)}))


def mask_obb_stats(marks, items):
    """% dat tach mask / OBB, tach box Andy (tran) / nhap moi nguon. Chua xet -> khong tinh (bao so)."""
    out = {}
    for grp in ("ANDY", "N1-P0", "N1-P1", "N2"):
        ks = [x["key"] for x in items if grp in x["nguon"]]
        row = {"n": len(ks)}
        for f in ("mask_ok", "obb_ok"):
            v = [marks[k][f] for k in ks if k in marks and marks[k][f] is not None]
            row[f.replace("_ok", "_dat")] = round(sum(v) / len(v), 4) if v else None
            row[f.replace("_ok", "_n_xet")] = len(v)
        out["tran (box Andy)" if grp == "ANDY" else grp] = row
    return out


# ----------------------------------------------------------------------------- score [CPU]
def _knn(Q, bank):
    from lvl.anchors import l2n
    cls = sorted(bank)
    Qn = l2n(Q)
    S = np.stack([(Qn @ l2n(bank[c]).T).max(1) for c in cls], 1)
    return cls, S


def naming(emb, anch_rows, queries, K="all", seed=0, method="knn"):
    """queries [(key, lop_that)] -> du doan top-3 cho moi query. anch_rows [{image_id, box, lop}] chi train_fit (prep)."""
    from collections import defaultdict
    rng = np.random.default_rng(seed)
    by = defaultdict(list)
    for r in anch_rows:
        k = _bkey(r["image_id"], r["box"])
        if k in emb:
            by[r["lop"]].append(k)
    if K != "all":
        by = {c: [ks[t] for t in rng.permutation(len(ks))[:K]] for c, ks in by.items()}
    by = {c: ks for c, ks in by.items() if ks}
    Q = np.stack([emb[k] for k, _ in queries]) if queries else np.zeros((0, 1))
    if method == "knn":
        cls, S = _knn(Q, {c: np.stack([emb[k] for k in ks]) for c, ks in by.items()})
    else:
        from sklearn.linear_model import LogisticRegression

        from lvl.anchors import l2n
        X = l2n(np.stack([emb[k] for ks in by.values() for k in ks]))
        y = [c for c, ks in by.items() for _ in ks]
        lc = C["goi_ten"]["logistic"]
        clf = LogisticRegression(C=lc["C"], class_weight=lc["class_weight"], max_iter=lc["max_iter"], random_state=seed).fit(X, y)
        cls, S = list(clf.classes_), clf.predict_proba(l2n(Q))
    top = np.argsort(-S, 1)[:, :3]
    return [{"key": k, "lop": t, "top3": [cls[j] for j in top[n]], "supported": t in by} for n, (k, t) in enumerate(queries)]


def name_metrics(rows):
    import collections as Co
    sup = [r for r in rows if r["supported"]]
    by = Co.defaultdict(lambda: [0, 0])
    for r in sup:
        by[r["lop"]][0] += r["top3"][0] == r["lop"]
        by[r["lop"]][1] += 1
    per = {c: round(a / b, 4) for c, (a, b) in sorted(by.items())}
    return {"n": len(rows), "n_unsupported_class": len(rows) - len(sup),
            "top1": round(sum(r["top3"][0] == r["lop"] for r in sup) / len(sup), 4) if sup else None,
            "top3": round(sum(r["lop"] in r["top3"] for r in sup) / len(sup), 4) if sup else None,
            "macro_top1": round(float(np.mean(list(per.values()))), 4) if per else None, "top1_by_class": per,
            "confusion": dict(Co.Counter(f"{r['lop']}->{r['top3'][0]}" for r in sup if r["top3"][0] != r["lop"]))}


def score():
    from lvl.class_card import normalize_name
    from lvl.decide import stage0_signal
    P = project()
    mf = manifest()
    g13, g12 = thuoc("chinh", P), thuoc("kem", P)
    g12c = s0.restrict(g12, _read(RUNS / "common_box_ids.json"))
    ids = g13["images"]
    units = {i: mf[i]["group_id"] for i in ids}
    nb, seed = C["cham"]["n_boot"], C["seed"]
    srcs = {s: load_source(s) for s in SOURCES}
    srcs = {s: v for s, v in srcs.items() if v is not None}
    box = {s: {"v1.3": s0.score_source(v, g13, units, nb, seed), "v1.2_chung": s0.score_source(v, g12c, units, nb, seed)}
           for s, v in srcs.items()}
    pairs = {f"{b} - {a}": s0.paired_delta(box[a]["v1.3"]["per_image"], box[b]["v1.3"]["per_image"], units, ids, nb, seed)
             for k, a in enumerate(sorted(box)) for b in sorted(box)[k + 1:]}
    out = {"scored_at": _now(), "prep": _read(RES / "prep.json"), "box": {s: {t: {k: v for k, v in r.items() if k != "per_image"}
                                                                              for t, r in d.items()} for s, d in box.items()},
           "pairs": pairs, "N0": "HOAN (QD 131)"}
    # ten — oracle-box (box Andy) + predicted-box (nhap moi nguon)
    emb = load_emb()
    if emb:
        anch = _read(RUNS / "anchors.json")["anchors"]
        q = [(_bkey(i, b["bbox"]), b["lop"]) for i in ids for b in g13["boxes"][i] if b["kind"] == "defect" and _bkey(i, b["bbox"]) in emb]
        orc = {}
        for bo, rows in anch.items():
            for meth in ("knn", "logistic"):
                for K in C["goi_ten"]["K"]:
                    if meth == "logistic" and K != "all":
                        continue
                    orc[f"{bo} {meth} K={K}"] = name_metrics(naming(emb, rows, q, K, seed, meth))
            shuf = [dict(r, lop=l) for r, l in zip(rows, np.random.default_rng(seed).permutation([r["lop"] for r in rows]))]
            orc[f"{bo} knn K=all XAO NHAN (sanity)"] = name_metrics(naming(emb, shuf, q, "all", seed, "knn"))
        import collections as Co
        maj = Co.Counter(t for _, t in q).most_common(1)[0]
        out["ten_oracle"] = {"n_box_andy": len(q), "moc_lop_dong_nhat": {"lop": maj[0], "top1": round(maj[1] / len(q), 4)}, "cau_hinh": orc}
        marks = _read(MARK)["marks"] if MARK.exists() else {}
        if marks:
            out["mask_obb"] = mask_obb_stats(marks, _read(MARK_TASK)["items"])
            out["mask_obb_chua_xet"] = _read(MARK)["chua_xet"]
        named = {}
        for s, v in srcs.items():
            qs = [(_bkey(i, p["box"]), "_") for i in ids for p in v.get(i, []) if _bkey(i, p["box"]) in emb]
            pred = {r["key"]: r["top3"][0] for r in naming(emb, anch["A-moi"], qs, "all", seed, "knn")}
            pv = {i: [dict(p, class_id=pred.get(_bkey(i, p["box"])), **{f: (marks.get(_bkey(i, p["box"])) or {}).get(f)
                                                                         for f in ("mask_ok", "obb_ok")}) for p in v.get(i, [])] for i in ids}
            named[s] = s0.score_named(pv, g13)
        out["ten_predicted_box"] = named
    # ten tu do N1 -> quy alias (tang 1, QD 131)
    for s in ("N1-P0", "N1-P1"):
        if s in srcs:
            import collections as Co
            st = Co.Counter(normalize_name(p.get("label", ""), P["classes"], P.get("non_defect") or [])[0] for v in srcs[s].values() for p in v)
            out.setdefault("ten_tu_do_N1", {})[s] = dict(st)
    sig_in = {s: {"p": d["v1.3"]["tam"]["p"], "r": d["v1.3"]["tam"]["r"], "drafts_per_image": d["v1.3"]["drafts_per_image"]["mean"]}
              for s, d in box.items()}
    dl = {}
    for k, v in pairs.items():
        b, a = k.split(" - ")
        dl[(a, b)] = v
    out["o5_de_xuat"] = stage0_signal(sig_in, dl, C["o5"]["manual_p"], C["o5"]["manual_r"]) if sig_in else None
    _write(RES / "score.json", out)
    md = ["| Nguồn | thước | P tâm [KTC] | R tâm [KTC] | F1 tâm | F1 IoU 0,3 | nháp / ảnh | FP trên bóng |", "|---|---|---|---|---|---|---|---|"]
    for s, d in box.items():
        for t, r in d.items():
            m = r["tam"]
            md.append(f"| {s} | {t} | {m['p']} {m['p_ci95']} | {m['r']} {m['r_ci95']} | {m['f1']} | {r['iou03']['f1']} | "
                      f"{r['drafts_per_image']['mean']} | {m['fp_on_shadow']} |")
    md += ["", f"**Ô 5 đề xuất (tín hiệu sớm trên thước dev khoá — người quyết):** {out['o5_de_xuat']}"]
    (RES / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md))


# ----------------------------------------------------------------------------- record [so]
def record(by, reason, signal, source):
    from lvl.decide import record_signal
    from lvl.pipeline import open_project
    if not (RES / "score.json").exists():
        raise SystemExit("chua co results/score.json")
    sc = _read(RES / "score.json")
    pl = open_project("linevue", ROOT)
    p = sc["prep"]
    basis = {"note": f"EXP-053 GT3 v1.3 ({p['thuoc']['chinh']['sha256'][:12]}) ontology {p['class_card']['ontology_version']} "
                     f"config_hash {p['class_card']['config_hash'][:12]}; de xuat may: {sc['o5_de_xuat']['signal']}"}
    e = record_signal(pl.log, signal, source, by, reason, basis, RES / "score.json", "LVL-EXP-053")
    print(json.dumps({k: e[k] for k in ("kind", "to", "source", "by", "hash")}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["prep", "gpt", "merge", "sam3", "name", "push_mark", "pull_mark", "score", "record"])
    ap.add_argument("--confirm-cost", action="store_true")
    ap.add_argument("--confirm", action="store_true", help="pull_mark: Andy bao da danh dau xong")
    ap.add_argument("--price-in", type=float, help="USD / 1M token vao (Andy cung cap)")
    ap.add_argument("--price-out", type=float, help="USD / 1M token ra")
    ap.add_argument("--by")
    ap.add_argument("--reason")
    ap.add_argument("--signal", choices=["PILOT_WITH_DRAFTS", "PILOT_MANUAL", "TECH_INCONCLUSIVE"])
    ap.add_argument("--source")
    a = ap.parse_args()
    if a.step == "gpt":
        pr = C["nguon"]["N1"].get("price") or ({"in_per_mtok": a.price_in, "out_per_mtok": a.price_out}
                                              if a.price_in is not None and a.price_out is not None else None)
        gpt(pr, a.confirm_cost)
    elif a.step == "pull_mark":
        pull_mark(a.confirm)
    elif a.step == "record":
        if not (a.by and a.reason and a.signal):
            raise SystemExit("record can --by --reason --signal (nguoi quyet)")
        record(a.by, a.reason, a.signal, a.source)
    else:
        {"prep": prep, "merge": merge, "sam3": sam3, "name": name, "push_mark": push_mark, "score": score}[a.step]()
