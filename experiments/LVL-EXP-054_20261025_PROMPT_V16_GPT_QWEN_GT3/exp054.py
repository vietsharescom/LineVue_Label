"""LVL-EXP-054 v0.3 APPROVED (QD 136-139 / 142-144) — GPT chia doan + go cau loc ngam (2 x 2) — chon tren VALID_SELECTION.
Buoc da code (README §3):
  prep   [CPU]  kiem manifest VALID (sha) · khung cap · dung NGUYEN VAN prompt moi nhanh + prompt_hash + check_prompt (cau chi xet
                cap bat buoc) · bang so chu prompt (results/prompt_diff.md) · uoc so luot — KHONG goi API
  cable  [GPU]  khung cat cap cho anh VALID / train con thieu (scripts/linevue_cable_mask.py, nhu EXP-044 f85_cable.py) ->
                runs/LVL-EXP-054/cable/ (EXP-056 dung chung)
  gpt    [API]  --step B1 | B2 [--confirm-cost]: B1 = P1 ca dai vs T4-P1 (4 doan) tren VALID · B2 = 2 x 2 + P1v2 (cach cat thang
                B1) + P-Andy (ca dai) tren VALID — tran token ca EXP (config); khong co --confirm-cost -> chi in so luot
  score  [CPU]  --step B1 | B2: ghep tam 1-1, R@K, luat 2b -> results/selection_<buoc>.json (KHOA, khong ghi de)
Chua code: maps (S4 + S5 tren VALID) / qwen / N3 tren VALID / B3 / gt3 — viet sau, cung README.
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("buoc", choices=["prep", "cable", "gpt", "score"])
    ap.add_argument("--step", choices=["B1", "B2"], default="B1")
    ap.add_argument("--confirm-cost", action="store_true")
    A = ap.parse_args()
    {"prep": prep, "cable": cable, "gpt": lambda: gpt(A.step, A.confirm_cost), "score": lambda: score(A.step)}[A.buoc]()
