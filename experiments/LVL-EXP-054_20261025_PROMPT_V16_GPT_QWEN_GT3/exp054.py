"""LVL-EXP-054 v0.3 APPROVED (QD 136-139 / 142-144) — GPT chia doan + go cau loc ngam (2 x 2) — chon tren VALID_SELECTION.
Buoc da code (README §3):
  prep   [CPU]  kiem manifest VALID (sha) · khung cap · dung NGUYEN VAN prompt moi nhanh + prompt_hash + check_prompt (cau chi xet
                cap bat buoc) · bang so chu prompt (results/prompt_diff.md) · uoc so luot — KHONG goi API
  cable  [GPU]  khung cat cap cho anh VALID / train con thieu (scripts/linevue_cable_mask.py, nhu EXP-044 f85_cable.py) ->
                runs/LVL-EXP-054/cable/ (EXP-056 dung chung)
  gpt    [API]  --step B1 | B2 [--confirm-cost]: B1 = P1 ca dai vs T4-P1 (4 doan) tren VALID · B2 = 2 x 2 + P1v2 (cach cat thang
                B1) + P-Andy (ca dai) tren VALID — tran token ca EXP (config); khong co --confirm-cost -> chi in so luot
  score  [CPU]  --step B1 | B2: ghep tam 1-1, R@K, luat 2b -> results/selection_<buoc>.json (KHOA, khong ghi de)
  maps   [GPU]  maps_gpu.py s4 (.venv-ad, kho B0′ — QD 145) / s5 (.venv-aclip) -> runs/LVL-EXP-054/maps_S{4,5}_valid.npz
  props  [CPU]  de xuat ban do S4 + S5 tren VALID (MAP_LOCK = F85_LOCK EXP-044) -> runs/LVL-EXP-054/props_valid.json
  qwen   [GPU]  K-81b tai lap cau M -> Qwen NF4 cau M / M2 / N2 tren de xuat ban do + box RF-DETR R1-tile top 10 -> qwen_valid.jsonl
Chua code: score Qwen / N2 tren VALID · N3 tren VALID (can N1-P1 = gpt B1) · B3 · gt3 — viet sau, cung README.
  python scripts/run_exp.py LVL-EXP-054 -- python experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/exp054.py <buoc>"""
import argparse
import csv
import difflib
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-054"
RES = HERE / "results"

from lvl import gpt_region as gr  # noqa: E402
from lvl import stage0_e2e as s0  # noqa: E402

B1_ARMS = ("P1", "T4-P1")
B2_ARMS = ("P0", "P0-MR", "P1-NW", "P1v2")          # + P1 (tai dung B1) + P-Andy (ca dai)


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _write(p, obj, lock=False):
    p = Path(p)
    if lock and p.exists():
        raise SystemExit(f"{p.name} da khoa — khong ghi de")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def project():
    return yaml.safe_load((ROOT / C["project_config"]).read_text(encoding="utf-8"))


def manifest():
    return {r["image_id"]: r for r in _read(ROOT / C["data"]["manifest"])}


def valid():
    p = ROOT / C["valid"]["file"]
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if not sha.startswith(C["valid"]["sha256"]):
        raise SystemExit(f"DUNG: manifest VALID sha {sha[:16]} khac khoa {C['valid']['sha256']}")
    import valid_selection as vs
    d = vs.load()
    return d


def crops():
    out = {}
    for f in reversed(C["data"]["cable_maps"]):                       # tep dau danh sach uu tien (ghi de sau cung)
        p = ROOT / f
        if p.exists():
            for r in csv.DictReader(p.open(encoding="utf-8")):
                if r.get("crop_xyxy"):
                    out[r["image_id"]] = json.loads(r["crop_xyxy"])
    return out


# ----------------------------------------------------------------------------- prompt cac nhanh
def base_cfgs(P):
    """P0 (A-box, tu ban ghi S2 EXP-038) + P1 vong 2 (Class Card + CABLE_ROI — CA-060) + cac nhanh B1 / B2. -> {nhanh: cfg}"""
    G = C["gpt"]
    e37 = yaml.safe_load((ROOT / G["exp037_dir"] / "config.yaml").read_text(encoding="utf-8"))
    e38 = yaml.safe_load((ROOT / G["exp038_config"]).read_text(encoding="utf-8"))
    rows = [json.loads(ln) for ln in (ROOT / G["run_rows"]).read_text(encoding="utf-8").splitlines() if ln.strip()]
    p0 = gr.config_from_run(rows, e37, e38)
    fmt = e37["prompts"]["A_box"].split("may need repair.", 1)[1].strip().replace("{{", "{").replace("}}", "}")
    A = C["arms"]
    p1_old = f"{' '.join(P['domain'].split())} {' '.join(P['detect_prompt'].split())} {fmt}"
    if A["p1_roi_anchor"] not in p1_old:
        raise SystemExit("DUNG: khong thay cau neo de chen CABLE_ROI vao P1")
    p1 = p1_old.replace(A["p1_roi_anchor"], f"{A['p1_roi_anchor']} {gr.CABLE_ROI}", 1)
    if A["p0_mr_remove"] not in p0["prompt"] or A["p1_nw_old"] not in p1:
        raise SystemExit("DUNG: cum can bo khong co nguyen van trong P0 / P1")
    ctx = p0["prompt"].split(gr.CABLE_ROI)[0].strip()                 # cau ngu canh A-box (truoc cau chi xet cap)
    texts = {"P0": p0["prompt"], "P0-MR": p0["prompt"].replace(A["p0_mr_remove"], "", 1), "P1": p1,
             "P1-NW": p1.replace(A["p1_nw_old"], A["p1_nw_new"], 1), "P1v2": " ".join(A["p1v2"].split()),
             "P-Andy": f"{ctx} {gr.CABLE_ROI} {A['p_andy_core']} {A['p_andy_shadow']} {fmt}"}
    texts["T4-P1"] = texts["P1"]
    cfgs = {}
    for arm, text in texts.items():
        gr.check_prompt(text, arm=arm, approved_arms=set(A["approved"]))
        tiles = C["gpt"]["tiles"] if arm == "T4-P1" else 1
        prep = {**p0["prep"], **({"tiles": tiles, "tile_overlap": C["gpt"]["tile_overlap"]} if tiles > 1 else {})}
        c = {**p0, "version": f"S2.v2-EXP054-{arm}", "prompt": text, "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
             "prep": prep, "source": {**p0["source"], "note": f"EXP-054 nhanh {arm} (README §2.2 / §2.3)"}}
        c["config_hash"] = gr.config_hash(c)
        cfgs[arm] = c
    return cfgs, p1_old


def with_cut(cfg, tiles):
    """Nhanh B2 o cach cat thang B1 (tiles = 1 ca dai / 4 doan)."""
    prep = {k: v for k, v in cfg["prep"].items() if k not in ("tiles", "tile_overlap")}
    if tiles > 1:
        prep.update({"tiles": tiles, "tile_overlap": C["gpt"]["tile_overlap"]})
    c = {**cfg, "prep": prep, "version": cfg["version"] + (f"-T{tiles}" if tiles > 1 else "")}
    c["config_hash"] = gr.config_hash(c)
    return c


def prompt_diff(cfgs, p1_old):
    pairs = [("P0", "P0-MR", "chi cum \"may need repair\""), ("P1", "P1-NW", "chi chu \"Natural wear\""),
             ("P0", "P1", "domain + mo ta loi + cau bong + bo \"may need repair\" (GOP — W6)"),
             ("P1-NW", "P1v2", "3 y them: ke ca vet nho / vi du lop / liet ke tung vet (GOP)"),
             ("P-Andy", "P1v2", "3 y them (cung cat ca dai thi so duoc)"),
             ("P1 (EXP-053)", "P1", "+ cau chi xet cap (CA-060) — KHONG phai ablation mot yeu to so voi EXP-053")]
    texts = {**{k: v["prompt"] for k, v in cfgs.items()}, "P1 (EXP-053)": p1_old}
    md = ["# EXP-054 — bang so chu prompt (sinh tu nguyen van, truoc khi goi API)", "",
          "| Nhanh | prompt_hash | config_hash | so doan |", "|---|---|---|---|"]
    md += [f"| {k} | `{c['prompt_sha256'][:12]}` | `{c['config_hash'][:12]}` | {c['prep'].get('tiles', 1)} |" for k, c in cfgs.items()]
    for a, b, note in pairs:
        wa, wb = texts[a].split(), texts[b].split()
        ops = [(t, " ".join(wa[i1:i2]), " ".join(wb[j1:j2])) for t, i1, i2, j1, j2 in difflib.SequenceMatcher(a=wa, b=wb).get_opcodes()
               if t != "equal"]
        md += ["", f"## {a} → {b} — {note}", "", f"{len(ops)} doan khac:", ""]
        md += [f"- **{t}**: `{x[:160]}` → `{y[:160]}`" for t, x, y in ops]
    md += ["", "## Nguyen van", ""] + [f"### {k}\n\n```text\n{v}\n```\n" for k, v in texts.items()]
    return "\n".join(md)


# ----------------------------------------------------------------------------- prep [CPU]
def prep():
    P = project()
    v = valid()
    cr = crops()
    need = sorted(set(v["valid"]) | set(v["train"]))
    miss_v = [i for i in v["valid"] if i not in cr]
    miss_t = [i for i in v["train"] if i not in cr]
    cfgs, p1_old = base_cfgs(P)
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "prompt_diff.md").write_text(prompt_diff(cfgs, p1_old), encoding="utf-8")
    nV, t = len(v["valid"]), C["gpt"]["tiles"]
    est = {"B1": nV * (1 + t), "B2_neu_doan": nV * (4 * t + 1), "B2_neu_ca_dai": nV * 5}
    rec = {"at": _now(), "valid_sha256": C["valid"]["sha256"], "n_valid": nV, "n_train": len(v["train"]),
           "valid_videos": v["valid_videos"], "khung_cap": {"co": len(need) - len(miss_v) - len(miss_t), "thieu_valid": miss_v,
                                                           "thieu_train": miss_t},
           "nhanh": {k: {"version": c["version"], "prompt_sha256": c["prompt_sha256"], "config_hash": c["config_hash"],
                         "tiles": c["prep"].get("tiles", 1), "prompt": c["prompt"]} for k, c in cfgs.items()},
           "uoc_luot": est, "uoc_usd_xau_nhat_B1_B2": round((est["B1"] + est["B2_neu_doan"]) * C["gpt"]["est_usd_per_call"], 2),
           "token_cap": C["gpt"]["token_cap"]}
    _write(RES / "prep.json", rec)
    print(json.dumps({k: rec[k] for k in ("n_valid", "n_train", "valid_videos", "uoc_luot", "uoc_usd_xau_nhat_B1_B2")}, ensure_ascii=False))
    print("thieu khung cap: valid", len(miss_v), "· train", len(miss_t), "-> chay `cable` (GPU)" if (miss_v or miss_t) else "")
    for k, c in cfgs.items():
        print(f"{k:7s} tiles={c['prep'].get('tiles', 1)} prompt={c['prompt_sha256'][:12]} cfg={c['config_hash'][:12]}")


# ----------------------------------------------------------------------------- cable [GPU]
def cable():
    v = valid()
    have = crops()
    ids = sorted(i for i in set(v["valid"]) | set(v["train"]) if i not in have)
    if not ids:
        print("du khung cap — khong can chay")
        return
    sp = importlib.util.spec_from_file_location("lc", ROOT / "scripts" / "linevue_cable_mask.py")
    lc = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(lc)
    rows = [r for r in json.loads(lc.MANIFEST.read_text(encoding="utf-8")) if r["image_id"] in set(ids)]
    if len(rows) != len(ids):
        raise SystemExit(f"DUNG: {len(ids) - len(rows)} anh khong co trong manifest cable")
    lc.OUT = RUNS / "cable"                                           # khong ghi data/clean
    lc.rows_for = lambda a: rows
    lc.main([])


# ----------------------------------------------------------------------------- gpt [API]
def _client():
    sys.path.insert(0, str(ROOT / C["gpt"]["exp037_dir"]))
    import exp037
    exp037.load_key()
    from openai import OpenAI
    return OpenAI()


def _budget():
    used = 0
    p = RUNS / "gpt_cache.jsonl"
    if p.exists():
        for ln in p.read_text(encoding="utf-8").splitlines():
            if ln.strip():
                r = json.loads(ln)
                used += r["tokens_in"] + r["tokens_out"]
    return used


def step_arms(step):
    P = project()
    cfgs, _ = base_cfgs(P)
    if step == "B1":
        return {a: cfgs[a] for a in B1_ARMS}
    sel = RES / "selection_B1.json"
    if not sel.exists():
        raise SystemExit("DUNG: chua co selection_B1.json (chay score --step B1 truoc)")
    tiles = _read(sel)["cut_tiles"]
    out = {a: with_cut(cfgs[a], tiles) for a in B2_ARMS}
    out["P1@cut"] = cfgs["T4-P1"] if tiles > 1 else cfgs["P1"]
    out["P-Andy"] = cfgs["P-Andy"]
    return out


def gpt(step, confirm, price=None):
    from PIL import Image
    v = valid()
    mf, cr = manifest(), crops()
    ids = v["valid"]
    miss = [i for i in ids if i not in cr]
    if miss:
        raise SystemExit(f"DUNG: thieu khung cap {len(miss)} anh VALID — chay `cable` truoc")
    arms = step_arms(step)
    cache = RUNS / "gpt_cache.jsonl"
    cached = set()
    if cache.exists():
        cached = {json.loads(ln)["key"] for ln in cache.read_text(encoding="utf-8").splitlines() if ln.strip()}

    def keys(cfg, i):
        n = int(cfg["prep"].get("tiles", 1))
        sh = mf[i]["sha256"]
        ks = [sh] if n == 1 else [f"{sh}:t{t}/{n}" for t in range(n)]
        return [hashlib.sha256(f"{k}:{cfg['config_hash']}".encode()).hexdigest() for k in ks]
    todo = sum(1 for c in arms.values() for i in ids for k in keys(c, i) if k not in cached)
    used = _budget()
    est = todo * C["gpt"]["est_tokens_per_call"]
    print(f"{step}: {len(arms)} nhanh x {len(ids)} anh VALID -> can goi {todo} luot · da dung {used} token · uoc them {est} / tran {C['gpt']['token_cap']}")
    if used + est > C["gpt"]["token_cap"]:
        raise SystemExit("DUNG: uoc vuot tran token ca EXP — bao Andy")
    if todo and not confirm:
        raise SystemExit("them --confirm-cost de goi API (Andy duyet chi phi — QD 144)")
    client = _client() if todo else None
    st = {"tok": used, "max_call": C["gpt"]["est_tokens_per_call"]}

    def capped(cfg, jpeg):
        if st["tok"] + st["max_call"] > C["gpt"]["token_cap"]:
            raise SystemExit(f"DUNG: {st['tok']} + {st['max_call']} > tran {C['gpt']['token_cap']} token")
        r = gr.call_openai(client, cfg, jpeg)
        t = r["tokens_in"] + r["tokens_out"]
        st["tok"] += t
        st["max_call"] = max(st["max_call"], t)
        return r
    items = [{"image_id": i, "image_sha256": mf[i]["sha256"], "path": str(ROOT / C["data"]["root"] / mf[i]["path"]), "crop_xyxy": cr[i]}
             for i in ids]
    roles = {i: mf[i]["role"] for i in ids}
    out = {}
    for arm, cfg in arms.items():
        run = gr.Runner(cfg, cache, (lambda jpeg, cfg=cfg: capped(cfg, jpeg)), price=price or {"in_per_mtok": 0, "out_per_mtok": 0},
                        est_call_usd=C["gpt"]["est_usd_per_call"], cost_cap_usd=C["gpt"]["cost_cap_usd"])
        res = gr.run_batch(run, items, mode="TRAIN_DRAFT", roles=roles, load_image=lambda p: Image.open(p))
        if res["blocked"]:
            raise SystemExit(f"DUNG: {len(res['blocked'])} anh bi chan quyen ({res['blocked'][:1]})")
        preds = {i: [] for i in ids}
        for d in res["drafts"]:
            preds[d["image_id"]].append({"box": d["box"], "proposal_rank": d["proposal_rank"], "label": d["gpt_label"]})
        for i in preds:
            preds[i].sort(key=lambda p: p["proposal_rank"])
        out[arm] = {"preds": preds, "counts": res["counts"], "config": cfg}
        _write(RUNS / f"{step}_{arm}.json", out[arm])
        print(f"{arm}: {sum(len(x) for x in preds.values())} box · {res['counts']}", flush=True)
    _write(RES / f"gpt_{step}.json", {"at": _now(), "token_dung": st["tok"], **{a: o["counts"] for a, o in out.items()}})


# ----------------------------------------------------------------------------- score [CPU]
def _gt_valid(v):
    lab = _read(ROOT / C["data"]["labels_train"])["labels"]
    return s0.gt_from_labels({i: lab[i] for i in v["valid"]}, project(), images=v["valid"])


def score(step):
    v = valid()
    gt = _gt_valid(v)
    units = {i: v["units"][i] for i in v["valid"]}
    K, nb, seed = C["cham"]["k"], C["cham"]["n_boot"], C["seed"]
    rule = C["cham"]["rule_2b"]
    arms = list(step_arms(step))
    sc = {}
    for a in arms:
        d = _read(RUNS / f"{step}_{a}.json")["preds"]
        sc[a] = s0.score_at_k(d, gt, units, ks=tuple(range(1, K + 1)), n_boot=nb, seed=seed)
    out = {"at": _now(), "step": step, "valid_sha256": C["valid"]["sha256"], "k": K,
           "score": {a: {x: y for x, y in r.items() if x != "per_image"} for a, r in sc.items()}}
    if step == "B1":
        r2 = s0.rule_2b(sc["T4-P1"], sc["P1"], units, rule=rule, n_boot=nb, seed=seed)
        out["rule_2b_T4P1_vs_P1"] = r2
        out["cut_tiles"] = C["gpt"]["tiles"] if r2["label"] == "PROVISIONAL_WINNER" else 1
        out["ket_luan"] = ("chia doan PROVISIONAL_WINNER -> B2 cat doan" if out["cut_tiles"] > 1
                           else "INCONCLUSIVE -> B2 giu ca dai (re hon)")
    else:
        base = "P1@cut"
        out["rule_2b_vs_P1"] = {a: s0.rule_2b(sc[a], sc[base], units, rule=rule, n_boot=nb, seed=seed) for a in sc if a != base}
        win = [a for a, r in out["rule_2b_vs_P1"].items() if r["label"] == "PROVISIONAL_WINNER"]
        out["winners"] = sorted(win, key=lambda a: -sc[a]["main"]["r"])
        best = out["winners"][0] if out["winners"] else base
        m = sc[best]["recall_by_class"].get("mold", {})
        G3 = C["cham"]["b3_gate"]
        out["b3"] = {"best": best, "mold": m,
                     "mo_B3": (m.get("n", 0) >= G3["mold_n_min"] and m.get("r") is not None and m["r"] <= G3["mold_r_max"]),
                     "ly_do": "R mold 1-1 <= 0,10 voi >= 30 vet tren VALID" if m.get("n", 0) >= G3["mold_n_min"] else "< 30 vet mold -> INCONCLUSIVE"}
    out["productivity"] = "PRODUCTIVITY_NOT_VERIFIED"
    _write(RES / f"selection_{step}.json", out, lock=True)
    for a, r in sc.items():
        print(a, json.dumps(r["main"], ensure_ascii=False))
    print(json.dumps({k: out[k] for k in out if k.startswith("rule") or k in ("cut_tiles", "ket_luan", "winners", "b3")},
                     ensure_ascii=False)[:2000])


# ----------------------------------------------------------------------------- props [CPU] (README §2.6 a — F85_LOCK EXP-044)
MAP_LOCK = {"sources": ["S4", "S5"], "max_regions_per_source": 3, "nms_iou": 0.5, "top_saved": 10, "n2_top_k": 5,
            "bank_S4": "B0′ = B0 bo 3 video VALID (QD 145) — maps_gpu.py", "rank_pct_pool": "anh VALID, tung nguon",
            "v1": "(rank_pct + hang phan vi s Qwen trong de xuat VALID) / 2 (= EXP-053 n2_from_exp044)"}
RFDETR_ARM = "R1-tile"                                                # EXP-056 pilot tot nhat (checkpoint best — CT-080 chua doi)
RFDETR_TOP = 10


def _e41():
    sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
    import exp041
    return exp041


def _cable_mask(i, mf, from54):
    import numpy as np
    from PIL import Image
    d = RUNS / "cable" / "mask" if i in from54 else ROOT / "data" / "clean" / "LineVue_v1_cable" / "mask"
    return np.asarray(Image.open(d / Path(mf[i]["path"]).with_suffix(".png"))) > 0


def props(s4=None, out=None, res=None, bank=None):
    """Mac dinh EXP-054 (S4 kho B0′). EXP-055 goi voi `s4` = ban do kho B1-vung, S5 giu (khong kho)."""
    import numpy as np

    from lvl import anomaly_region as ar
    e41 = _e41()
    v = valid()
    ids, mf = sorted(v["valid"]), manifest()
    from54 = set(_read(RES / "valid_s4_check.json")["cable_from_exp054"])
    L = {**MAP_LOCK, **({"bank_S4": bank} if bank else {})}
    files = {"S4": Path(s4) if s4 else RUNS / "maps_S4_valid.npz", "S5": RUNS / "maps_S5_valid.npz"}
    maps = {}
    for s in L["sources"]:
        z = np.load(files[s], allow_pickle=True)
        maps[s] = dict(zip(list(z["ids"]), z["maps"]))
        if sorted(maps[s]) != ids:
            raise SystemExit(f"DUNG: ban do {s} khong khop danh sach VALID")
    per = {}
    for s in L["sources"]:
        per[s] = {i: [{**b, "src": s} for b in ar.legacy_boxes(maps[s][i], _cable_mask(i, mf, from54), mf[i]["width"], mf[i]["height"],
                                                                max_regions=L["max_regions_per_source"])] for i in ids}
        sc = sorted(p["score"] for x in per[s].values() for p in x)
        for x in per[s].values():
            for p in x:
                p["rank_pct"] = float(np.searchsorted(sc, p["score"], side="right")) / len(sc)
    P = {i: e41._nms([p for s in L["sources"] for p in per[s][i]], thr=L["nms_iou"], key=lambda p: -p["rank_pct"])[:L["top_saved"]]
         for i in ids}
    _write(out or RUNS / "props_valid.json", {"at": _now(), "lock": L, "maps": {s: str(f.relative_to(ROOT)) for s, f in files.items()},
                                              "proposals": P})
    rec = {"at": _now(), "n_images": len(ids), "n_props": sum(len(x) for x in P.values()),
           "n_images_with_props": sum(1 for x in P.values() if x), "per_image": {i: len(P[i]) for i in ids}}
    _write(res or RES / "props_valid.json", rec)
    print(json.dumps({k: rec[k] for k in ("n_images", "n_props", "n_images_with_props")}), flush=True)


# ----------------------------------------------------------------------------- qwen [GPU] (README §2.6 — QD 136)
_Q_ASK = ("any visible defect, deterioration, contamination (such as mold, dirt, paint or tape), discoloration or structural "
          "damage of the cable? Shadows and light reflections are not defects. Answer YES, NO, or UNCERTAIN.")   # RPT-031 §7.4


def q_prompts(e41):
    """M (cu, EXP-041 — khong doi chuoi) · M2 / N2 (RPT-031 §7.4 + cau chi xet cap QD 134). Dinh nghia o day, KHONG them vao
    exp041.Q0_PROMPTS (exp041 lap qua moi khoa -> them khoa doi hanh vi EXP-041 khi chay lai). -> {bien the: (cau, kieu ve)}"""
    ctx = e41.Q0_CTX + gr.CABLE_ROI + " "
    return {"M": (e41.Q0_PROMPTS["M"], "M"),
            "M2": (ctx + "Does the marked region contain " + _Q_ASK, "M"),
            "N2": (ctx + "Does the center of this image contain " + _Q_ASK, "N")}


def q_items(props_file=None, rfdetr=True):
    """De xuat ban do VALID (props) + box RF-DETR R1-tile top 10 / anh -> [{src, image_id, k, box}]."""
    P = _read(props_file or RUNS / "props_valid.json")["proposals"]
    R = _read(ROOT / "runs" / "LVL-EXP-056" / f"preds_{RFDETR_ARM}_valid.json")["preds"] if rfdetr else {}
    out = []
    for i in sorted(P):
        out += [{"src": "maps", "image_id": i, "k": k, "box": p["box"]} for k, p in enumerate(P[i])]
        out += [{"src": "rfdetr", "image_id": i, "k": k, "box": p["box"], "det_score": p["score"]}
                for k, p in enumerate(s0.rank_by_score(R.get(i, []))[:RFDETR_TOP])]
    return [x for x in out if x["box"][2] > 0 and x["box"][3] > 0]


def qwen(props_file=None, out=None, variants=("M", "M2", "N2"), rfdetr=True, res=None):
    import math

    from PIL import Image

    from lvl import qwen_verify as qv
    from lvl import vlm_run
    e41 = _e41()
    mf = manifest()
    Q = {k: x for k, x in q_prompts(e41).items() if k in variants}
    items = q_items(props_file, rfdetr)
    out = Path(out) if out else RUNS / "qwen_valid.jsonl"
    res = Path(res) if res else RES
    done = {json.loads(x)["key"] for x in out.read_text(encoding="utf-8").splitlines() if x.strip()} if out.exists() else set()
    model, proc, _ = vlm_run.load(e41.C, e41.C["models"][0]["key"])

    def s_of(im, it, text, draw):
        lp, _, sec = e41._yesno_fast(model, proc, e41._q0_image(im, it, draw), text)
        ly = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["yes"]))
        ln = math.log(sum(math.exp(lp[c]) for c in e41.Q0_CAND["no"]))
        return qv.yes_no_score(ly, ln), sec
    try:
        q0 = _read(e41.RUNS / e41.Q0_ITEMS)["items"][:20]                 # K-81b: tai lap s cau M (= exp044.qwen_gpu)
        old = {r["key"]: r["s"] for r in e41._jl(e41.RUNS / e41.Q0Q) if r["variant"] == "M" and e41._qnorm(r.get("quant")) == "nf4"}
        rep = []
        for it in q0:
            im = Image.open(ROOT / e41.C["data"]["root"] / mf[it["image_id"]]["path"]).convert("RGB")
            rep.append(abs(s_of(im, it, Q["M"][0], "M")[0] - old[it["key"]]))
        k81b = {"n": len(rep), "max_abs": round(max(rep), 6), "pass": max(rep) <= 1e-3}
        print("K-81b", k81b, flush=True)
        _write(res / "qwen_k81b.json", k81b)
        if not k81b["pass"]:
            raise SystemExit("K-81b FAIL: s cau M khong tai lap — dung")
        cur, im = None, None
        with out.open("a", encoding="utf-8") as fh:
            for it in sorted(items, key=lambda x: x["image_id"]):
                if it["image_id"] != cur:
                    cur = it["image_id"]
                    im = Image.open(ROOT / C["data"]["root"] / mf[cur]["path"]).convert("RGB")
                W, H = im.size
                q = {"box": it["box"], "crop": list(qv.square_crop(it["box"], W, H, mult=4.0, lo=128, hi=640))}
                for var, (text, draw) in Q.items():
                    key = f"{it['src']}:{var}:{it['image_id']}:{it['k']}"
                    if key in done:
                        continue
                    s, sec = s_of(im, q, text, draw)
                    fh.write(json.dumps({"key": key, **it, "variant": var, "s": s, "sec": sec, "quant": "nf4",
                                         "model": e41.C["models"][0]["hf_id"], "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
                                         "at": _now()}, ensure_ascii=False) + "\n")
                    fh.flush()
    finally:
        del model, proc
        vlm_run.release()
    _write(res / "qwen_prompts.json", {v: {"text": t, "draw": d, "sha256": hashlib.sha256(t.encode()).hexdigest()} for v, (t, d) in Q.items()})
    print("qwen xong", len(items), "muc x", len(Q), "cau", flush=True)


def n2_from(props_file, qwen_file, variant="M", k=None):
    """N2 = de xuat ban do xep V1-rank (= EXP-053 n2_from_exp044): v1 = (rank_pct + hang phan vi s Qwen trong moi de xuat VALID) / 2
    -> top k (MAP_LOCK n2_top_k). -> {image_id: [{box, rank_pct, s, v1}]} (anh khong de xuat -> [])."""
    import numpy as np
    k = k or MAP_LOCK["n2_top_k"]
    P = _read(props_file)["proposals"]
    S = {}
    for ln in Path(qwen_file).read_text(encoding="utf-8").splitlines():
        if ln.strip():
            r = json.loads(ln)
            if r["src"] == "maps" and r["variant"] == variant:
                S[f"{r['image_id']}:{r['k']}"] = r["s"]
    srt = sorted(S.values())
    out = {}
    for i, L in P.items():
        rows = [{"box": p["box"], "rank_pct": p["rank_pct"], "s": S[f"{i}:{j}"],
                 "v1": (p["rank_pct"] + float(np.searchsorted(srt, S[f"{i}:{j}"], side="right")) / len(srt)) / 2}
                for j, p in enumerate(L) if f"{i}:{j}" in S]
        out[i] = sorted(rows, key=lambda p: (-p["v1"], -p["box"][2] * p["box"][3], p["box"][0], p["box"][1]))[:k]
    return out


def score_qwen():
    """[CPU] README §2.6 / §2.7 tren VALID: (a) N2 (ban do top 5, xep V1) theo cau M / M2 / N2 + ban do khong Qwen ·
    (b) Qwen kiem lan hai tren box RF-DETR R1-tile: AUROC, phan vi diem theo lop, R / F1 @ 10 truoc / sau loai box
    s < t (t = trung vi s tren box RF-DETR VALID cua cau do — luat ghi truoc nhu EXP-044 gate), so TP bi loai ·
    (c) N3 tren VALID = N1-P1 (B1) ∪ N2 (M) (luat merge_n3 EXP-053) -> runs/LVL-EXP-054/n3_valid.json (moc cong A)."""
    import statistics

    import numpy as np

    from lvl import qwen_verify as qv
    v = valid()
    gt = _gt_valid(v)
    units = {i: v["units"][i] for i in v["valid"]}
    nb, seed, rule, K = C["cham"]["n_boot"], C["seed"], C["cham"]["rule_2b"], C["cham"]["k"]
    ks = tuple(range(1, K + 1))
    sc = lambda P: s0.score_at_k(P, gt, units, ks=ks, n_boot=nb, seed=seed)   # noqa: E731
    rows = [json.loads(x) for x in (RUNS / "qwen_valid.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    props = _read(RUNS / "props_valid.json")["proposals"]
    out = {"at": _now(), "valid_sha256": C["valid"]["sha256"], "k": K, "n2": {}, "rfdetr": {}, "class_pct": {}}
    out["n2"]["ban_do_top5"] = {x: y for x, y in sc({i: L[:MAP_LOCK["n2_top_k"]] for i, L in props.items()}).items() if x != "per_image"}
    n2s = {}
    for var in ("M", "M2", "N2"):
        n2s[var] = n2_from(RUNS / "props_valid.json", RUNS / "qwen_valid.jsonl", var)
        out["n2"][var] = {x: y for x, y in sc(n2s[var]).items() if x != "per_image"}

    def lab(i, box):
        D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
        hit = [g for g in D if s0.touch(box, g["bbox"])]
        sh = any(g["kind"] == "nuisance" and s0.touch(box, g["bbox"]) for g in gt["boxes"][i])
        return (1 if hit else 0), (hit[0]["lop"] if hit else ("shadow" if sh else "khong_vet"))
    R = _read(ROOT / "runs" / "LVL-EXP-056" / f"preds_{RFDETR_ARM}_valid.json")["preds"]
    base = {i: s0.rank_by_score(R.get(i, []))[:RFDETR_TOP] for i in v["valid"]}
    out["rfdetr"]["khong_qwen"] = {x: y for x, y in sc(base).items() if x != "per_image"}
    for var in ("M", "M2", "N2"):
        S = {(r["image_id"], r["k"]): r["s"] for r in rows if r["src"] == "rfdetr" and r["variant"] == var}
        t = statistics.median(S.values())
        items, keep, removed_tp = [], {}, 0
        for i, L in base.items():
            keep[i] = []
            for k, p in enumerate(L):
                s = S.get((i, k))
                y, _ = lab(i, p["box"])
                items.append((units[i], y, s))
                if s is not None and s >= t:
                    keep[i].append(p)
                elif y:
                    removed_tp += 1
        r = sc(keep)
        out["rfdetr"][var] = {"t_trung_vi": round(t, 6), "auroc": qv.auroc_ci(items, seed=seed),
                              "sau_loc": {x: y for x, y in r.items() if x != "per_image"},
                              "box_chua_tam_vet_bi_loai": removed_tp, "n_box_truoc": sum(len(x) for x in base.values()),
                              "n_box_sau": sum(len(x) for x in keep.values())}
        # phan vi diem theo lop (de xuat ban do + box RF-DETR, chung mot thang trong cau do)
        allr = [r2 for r2 in rows if r2["variant"] == var]
        srt = sorted(r2["s"] for r2 in allr)
        by = {}
        for r2 in allr:
            _, c = lab(r2["image_id"], r2["box"])
            by.setdefault(c, []).append(float(np.searchsorted(srt, r2["s"], side="right")) / len(srt))
        out["class_pct"][var] = {c: {"n": len(x), "pv_tb": round(float(np.mean(x)), 3)} for c, x in sorted(by.items())}
    n1 = _read(RUNS / "B1_P1.json")["preds"]
    n3 = s0.merge_n3({i: n1.get(i, []) for i in v["valid"]}, {i: n2s["M"].get(i, []) for i in v["valid"]})
    _write(RUNS / "n3_valid.json", {"at": _now(), "rule": "merge_n3 EXP-053 (N1-P1 B1 ca dai ∪ N2 cau M top 5, kho B0′)", "preds": n3})
    out["n3_valid"] = {x: y for x, y in sc(n3).items() if x != "per_image"}
    out["rule_2b_rfdetr_vs_n3"] = s0.rule_2b(sc(base), sc(n3), units, rule=rule, n_boot=nb, seed=seed)
    out["productivity"] = "PRODUCTIVITY_NOT_VERIFIED"
    _write(RES / "score_qwen_valid.json", out)
    m = lambda d: {k: d["main"][k] for k in ("p", "r", "f1", "fp_per_image", "tp", "p_n")}   # noqa: E731
    for k, d in out["n2"].items():
        print("N2", k, m(d), "mold", d["recall_by_class"].get("mold"))
    print("RF-DETR khong Qwen", m(out["rfdetr"]["khong_qwen"]))
    for var in ("M", "M2", "N2"):
        d = out["rfdetr"][var]
        print("RF-DETR loc", var, "t", d["t_trung_vi"], "AUROC", d["auroc"]["auroc"], d["auroc"]["ci95"], m(d["sau_loc"]),
              "TP loai", d["box_chua_tam_vet_bi_loai"], d["n_box_truoc"], "->", d["n_box_sau"])
        print("  phan vi", {c: x["pv_tb"] for c, x in out["class_pct"][var].items()})
    print("N3 VALID", m(out["n3_valid"]), "mold", out["n3_valid"]["recall_by_class"].get("mold"))
    r = out["rule_2b_rfdetr_vs_n3"]
    print("RF-DETR vs N3:", r["label"], r["checks"], r["d_recall"], r["units_better"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("buoc", choices=["prep", "cable", "gpt", "score", "props", "qwen", "score_qwen"])
    ap.add_argument("--step", choices=["B1", "B2"], default="B1")
    ap.add_argument("--confirm-cost", action="store_true")
    A = ap.parse_args()
    {"prep": prep, "cable": cable, "gpt": lambda: gpt(A.step, A.confirm_cost), "score": lambda: score(A.step),
     "props": props, "qwen": qwen, "score_qwen": score_qwen}[A.buoc]()
