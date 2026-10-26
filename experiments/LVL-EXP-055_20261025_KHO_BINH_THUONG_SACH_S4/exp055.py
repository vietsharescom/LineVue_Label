"""LVL-EXP-055 v0.3 APPROVED (QD 140 / 142 / 144) — kho "binh thuong" sach cho ban do S4.
Buoc da code:
  diag : [CPU, 0 USD] buoc 0 heatmap diagnostic (README §2.1) tren ban do S4 (kho B0) + S5 DA LUU cua 24 anh GT3
         (`runs/LVL-EXP-046/maps_S{4,5}_f85.npz`, luoi 23 x 42) — GT3 = DEV_DIAGNOSTIC, chi chan doan, KHONG chon cau hinh.
         Cach do = EXP-046 `t39_score`: o luoi trong box nguoi (theo lop) vs o cap ngoai moi box cung anh -> AUROC gop /
         theo anh / theo lop; shadow vs lanh bao rieng; o trong box `ignore` bo khoi ca hai phia.
         Doc (README §2.1, mo ta): mold / deposit AUROC <= 0,6 -> ban do khong thay -> dung kho sach dung huong;
         > 0,6 ma de xuat van truot -> loi o dung box.
  bank          [CPU] 2 kho tu phan train manifest VALID khoa: du (45 anh) · khacvideo (bo video GT3) -> dem, < 5 anh -> bao Andy
  s4_build <k>  [GPU .venv-ad] bo nho PatchCore kho B1-vung, BO patch cham box nguoi noi le 16 px (patch_keep)
  maps <k>      [GPU .venv-ad] ban do S4′ tren VALID (EXP-054 maps_gpu, cung kiem); S5 dung lai EXP-054 (khong kho)
  props <k>     [CPU] de xuat top 10 (= EXP-054 props, chi doi ban do S4) · qwen <k> [GPU] cau M (= EXP-054 qwen)
Buoc sau (score) viet tiep — chua co.
  python scripts/run_exp.py LVL-EXP-055 -- python experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/exp055.py diag"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"))
sys.path.insert(0, str(ROOT / "experiments" / "LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3"))
RES = HERE / "results"
MAPS = ROOT / "runs" / "LVL-EXP-046"
GRID = (23, 42)
READ_THR = 0.6                                         # nguong doc (mo ta) — README §2.1, ghi truoc


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def auroc(pos, neg):
    """Mann-Whitney (= EXP-046 t39_score). Hoa -> thu tu on dinh (mergesort)."""
    a = np.concatenate([pos, neg])
    rk = np.empty(len(a))
    rk[np.argsort(a, kind="mergesort")] = np.arange(1, len(a) + 1)
    return float((rk[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def cell_mask(box_xywh, cc, rr, cg):
    """o luoi co tam trong box (va tren cap); box nho hon 1 o -> o gan tam box nhat (= EXP-046)."""
    x, y, w, h = box_xywh
    mb = (cc >= x) & (cc <= x + w) & (rr >= y) & (rr <= y + h) & cg
    if not mb.any():
        mb = np.zeros(cg.shape, bool)
        mb[np.unravel_index(np.argmin((cc - (x + w / 2)) ** 2 + (rr - (y + h / 2)) ** 2), cg.shape)] = True
    return mb


CABLE_GT3 = ROOT / "runs" / "LVL-EXP-044" / "cable" / "mask"         # mask cap 24 anh GT3 (EXP-044 f85_cable.py) — ban do f85 dung mask nay


def cable_mask(i):
    from PIL import Image
    mp = next(CABLE_GT3.glob(f"*/{i}.png"), None)
    if mp is None:
        raise SystemExit(f"thieu mask cap {i} trong {CABLE_GT3}")
    return np.asarray(Image.open(mp).convert("L")) > 127


def diag():
    import exp053 as X

    from lvl import anomaly_region as ar
    mf = X.manifest()
    g = X.thuoc("chinh")
    out = {"at": _now(), "thuoc": "GT3 v1.3 (DEV_DIAGNOSTIC — khong chon cau hinh)", "grid": list(GRID), "read_thr": READ_THR,
           "maps": {}, "nguon": {}}
    for s in ("S4", "S5"):
        p = MAPS / f"maps_{s}_f85.npz"
        z = np.load(p, allow_pickle=True)
        M = dict(zip(list(z["ids"]), z["maps"]))
        out["maps"][s] = {"file": str(p.relative_to(ROOT)).replace("\\", "/"), "n": len(M)}
        P, N, per_img = [], [], []
        cls, sh = {}, ([], [])
        for i in g["images"]:
            if i not in M:
                continue
            m = M[i]
            W, H = mf[i]["width"], mf[i]["height"]
            cg = ar.cable_grid(cable_mask(i), m.shape)
            cc, rr = np.meshgrid((np.arange(GRID[1]) + 0.5) * W / GRID[1], (np.arange(GRID[0]) + 0.5) * H / GRID[0])
            any_box = np.zeros(GRID, bool)
            ign = np.zeros(GRID, bool)
            per = []
            for b in g["boxes"][i]:
                mb = cell_mask(b["bbox"], cc, rr, cg)
                any_box |= mb
                if b["kind"] == "ignore":
                    ign |= mb
                else:
                    per.append((b["kind"], b["lop"], mb))
            lanh = cg & ~any_box
            if not lanh.any():
                continue
            pout = m[lanh]
            dfx = np.zeros(GRID, bool)
            for kind, lop, mb in per:
                mb = mb & ~ign
                if not mb.any():
                    continue
                if kind == "defect":
                    dfx |= mb
                    cls.setdefault(lop, ([], []))
                    cls[lop][0].append(m[mb])
                    cls[lop][1].append(pout)
                else:
                    sh[0].append(m[mb])
                    sh[1].append(pout)
            if dfx.any():
                P.append(m[dfx])
                N.append(pout)
                per_img.append(auroc(m[dfx], pout))
        P, N = np.concatenate(P), np.concatenate(N)
        byc = {k: {"n_box": len(v[0]), "n_cell": int(sum(len(x) for x in v[0])),
                   "auroc": round(auroc(np.concatenate(v[0]), np.concatenate(v[1])), 4)} for k, v in sorted(cls.items())}
        for k, v in byc.items():
            v["doc"] = "thay (> 0,6)" if v["auroc"] > READ_THR else "khong thay (<= 0,6)"
        out["nguon"][s] = {"n_images": len(per_img), "n_cell_vet": int(len(P)), "n_cell_lanh": int(len(N)),
                           "auroc_pooled": round(auroc(P, N), 4), "auroc_per_image_mean": round(float(np.mean(per_img)), 4),
                           "auroc_per_image_min_max": [round(min(per_img), 4), round(max(per_img), 4)],
                           "by_class": byc,
                           "shadow_vs_lanh": round(auroc(np.concatenate(sh[0]), np.concatenate(sh[1])), 4) if sh[0] else None,
                           "n_shadow_box": len(sh[0])}
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "heatmap_diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for s, v in out["nguon"].items():
        print(s, json.dumps({k: v[k] for k in ("auroc_pooled", "auroc_per_image_mean", "shadow_vs_lanh", "n_images")}),
              json.dumps({k: (x["auroc"], x["n_box"]) for k, x in v["by_class"].items()}, ensure_ascii=False))


# ----------------------------------------------------------------------------- buoc 1 (README §2.2) — 2 kho B1-vung
RUNS = ROOT / "runs" / "LVL-EXP-055"
MARGIN = 16                                            # nới lề box người (px) — README §2.2
MIN_BANK_IMAGES = 5                                    # kho < 5 ảnh -> báo Andy, không dựng (README §2.2, V3)
BANKS = ("du", "khacvideo")
MANIFEST = ROOT / "projects" / "linevue" / "split" / "v4" / "manifest.json"
LABELS = ROOT / "projects" / "linevue" / "data" / "labels" / "m0_rare_labels.json"
GT3 = ROOT / "projects" / "linevue" / "data" / "labels" / "gt3_v1_3.json"
MAPS54 = ROOT / "experiments" / "LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3" / "maps_gpu.py"


def _maps54():
    import importlib.util
    sp = importlib.util.spec_from_file_location("maps_gpu", MAPS54)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def forbid_mask(boxes, W, H, margin=MARGIN):
    """Mask pixel khung goc (H, W): True = trong box nguoi (moi lop, ke ca ignore / shadow) noi le `margin`."""
    f = np.zeros((H, W), bool)
    for b in boxes:
        x, y, w, h = b["bbox"]
        x0, y0 = max(0, int(np.floor(x - margin))), max(0, int(np.floor(y - margin)))
        x1, y1 = min(W, int(np.ceil(x + w + margin))), min(H, int(np.ceil(y + h + margin)))
        f[y0:y1, x0:x1] = True
    return f


def patch_keep(forbid, crop_xyxy, rot90, tiles, gh, gw):
    """Ap DUNG phep cat / xoay dai cap (stage0.cable_strip) len mask cam -> moi o (tx, ty, s) -> luoi patch gh x gw:
    giu patch khong cham pixel cam nao. -> bool [n_o, gh, gw] (thu tu = net.reshape_embedding: o, hang, cot)."""
    import cv2

    from lvl import stage0 as st
    strip, _ = st.cable_strip(forbid.astype(np.float32), crop_xyxy, rot90)
    out = []
    for tx, ty, s, _ in tiles:
        sub = strip[int(ty):int(ty) + int(s), int(tx):int(tx) + int(s)]
        frac = cv2.resize(np.ascontiguousarray(sub), (gw, gh), interpolation=cv2.INTER_AREA)
        out.append(frac <= 0)
    return np.stack(out)


def bank():
    """[CPU] Danh sach anh 2 kho tu manifest VALID khoa (phan train, annotation_complete) — dem truoc (README §2.2)."""
    m54 = _maps54()
    v = m54.valid()
    mf = {r["image_id"]: r for r in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    lab = json.loads(LABELS.read_text(encoding="utf-8"))["labels"]
    gt3_runs = {mf[i]["run"] for i in json.loads(GT3.read_text(encoding="utf-8"))["gt3"]}
    train = sorted(v["train"])
    miss = [i for i in train if i not in lab]
    if miss:
        raise SystemExit(f"DUNG: {len(miss)} anh train khong co nhan day du")
    if set(train) & set(v["valid"]) or {mf[i]["run"] for i in train} & set(v["valid_videos"]):
        raise SystemExit("DUNG: kho giao VALID (anh / video)")
    sets = {"du": train, "khacvideo": [i for i in train if mf[i]["run"] not in gt3_runs]}
    out = {"at": _now(), "valid_sha256": m54.VALID_SHA, "margin_px": MARGIN, "gt3_videos": sorted(gt3_runs)}
    for name, ids in sets.items():
        nb = sum(len(lab[i]) for i in ids)
        out[name] = {"n_images": len(ids), "n_videos": len({mf[i]["run"] for i in ids}),
                     "videos": sorted({mf[i]["run"] for i in ids}), "n_box_forbid": nb,
                     "dung": len(ids) >= MIN_BANK_IMAGES, "images": ids}
    RUNS.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    (RUNS / "banks.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    (RES / "banks.json").write_text(json.dumps({k: ({x: y for x, y in v2.items() if x != "images"} if isinstance(v2, dict) else v2)
                                                for k, v2 in out.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    for name in BANKS:
        print(name, json.dumps({k: out[name][k] for k in ("n_images", "n_videos", "n_box_forbid", "dung")}), flush=True)
    for name in BANKS:
        if not out[name]["dung"]:
            print(f"BAO ANDY: kho {name} < {MIN_BANK_IMAGES} anh — khong dung (README §2.2)", flush=True)


def s4_build(name):
    """[GPU .venv-ad] Bo nho PatchCore kho B1-vung `name`: cau hinh EXP-031 / 046, BO patch cham box nguoi (noi le) -> coreset 10 %
    (= EXP-046 _s4_build, greedy fp16) -> runs/LVL-EXP-055/s4_B1region_<name>_memory.pt."""
    import time

    import torch
    from anomalib.models.components import KCenterGreedy
    from anomalib.models.image.patchcore.torch_model import PatchcoreModel
    B = json.loads((RUNS / "banks.json").read_text(encoding="utf-8"))
    if not B[name]["dung"]:
        raise SystemExit(f"DUNG: kho {name} < {MIN_BANK_IMAGES} anh — bao Andy")
    ids = B[name]["images"]
    out_p = RUNS / f"s4_B1region_{name}_memory.pt"
    if out_p.exists():
        raise SystemExit(f"{out_p.name} da co — khong dung lai")
    m54 = _maps54()
    v = m54.valid()
    m46 = m54.load_e46()
    info = {}
    e31 = m54.patched_e31(m46._e31, ids, set(v["valid_videos"]), info)()
    lab = json.loads(LABELS.read_text(encoding="utf-8"))["labels"]
    rows, cmap, _, _, _ = e31.load_sets()
    by = {r["image_id"]: r for r in rows}
    cfg = e31.C["branches"]["patchcore"]
    torch.manual_seed(e31.C["seed"])
    net = PatchcoreModel(layers=cfg["layers"], backbone=cfg["backbone"], pre_trained=True).cuda().eval()

    def emb(ims):
        x = e31.to_tensor(ims, cfg["input"], "bilinear").cuda()
        with torch.no_grad():
            ft = net.feature_extractor(x)
            ft = {k: net.feature_pooler(val) for k, val in ft.items()}
            return net.generate_embedding(ft)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()
    store, owner, n_all, per = [], [], 0, {}
    for i in ids:
        r = by[i]
        ims, tiles, _ = e31.tiles_of(r, cmap[i])
        e = emb(ims)
        n, _, gh, gw = e.shape
        keep = patch_keep(forbid_mask(lab[i], r["width"], r["height"]), json.loads(cmap[i]["crop_xyxy"]), cmap[i]["rot90"] == "True",
                          tiles, gh, gw)
        E = net.reshape_embedding(e).half().cpu()[torch.from_numpy(keep.reshape(-1))]
        n_all += n * gh * gw
        per[i] = {"patch": n * gh * gw, "giu": int(len(E))}
        store.append(E)
        owner += [i] * len(E)
    E = torch.cat(store)
    del store
    kc = KCenterGreedy(embedding=E, sampling_ratio=cfg["coreset"])
    kc.model.fit(E)
    net.cpu()
    torch.cuda.empty_cache()
    feats = torch.cat([kc.model.transform(E[j:j + 100000].float()).half() for j in range(0, len(E), 100000)]).cuda()
    sq = feats.float().pow(2).sum(1)
    idx = torch.randint(high=len(E), size=(1,), device=feats.device).squeeze()
    sel, mind = [idx], None
    for _ in range(kc.coreset_size - 1):                               # = EXP-046 _s4_build
        d = (sq - 2 * (feats @ feats[idx]).float() + sq[idx]).clamp_min_(0)
        mind = d if mind is None else torch.minimum(mind, d)
        idx = torch.argmax(mind)
        mind[idx] = 0.0
        sel.append(idx)
    sel = torch.stack(sel).cpu()
    mem = E[sel].clone()
    own = [owner[k] for k in sel.tolist()]
    torch.save({"mem": mem.half(), "owner": own, "n_all": int(len(E)), "n_patch_truoc_loc": int(n_all),
                "cfg": json.dumps(cfg, sort_keys=True), "bank": name, "margin_px": MARGIN}, out_p)
    rec = {"at": _now(), "bank": name, "n_images": len(ids), "n_patch": n_all, "n_patch_giu": int(len(E)),
           "ti_le_bo": round(1 - len(E) / n_all, 4), "n_memory": int(len(mem)), "t_s": round(time.time() - t0, 1),
           "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2 ** 20, 1), "cable_from_exp054": info.get("cable_from_exp054"),
           "per_image": per}
    (RES / f"s4_build_{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: x for k, x in rec.items() if k != "per_image"}, ensure_ascii=False), flush=True)


def maps(name):
    """[GPU .venv-ad] Ban do S4′ (kho B1-vung `name`) tren VALID — dung lai EXP-054 maps_gpu (cung anh, cung kiem)."""
    m54 = _maps54()
    m54.main("s4", set_name=f"valid_B1{name}", runs=RUNS, here=HERE, mem=RUNS / f"s4_B1region_{name}_memory.pt")


def _exp054():
    import importlib.util
    sp = importlib.util.spec_from_file_location("exp054", MAPS54.parent / "exp054.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def props(name):
    """[CPU] De xuat top 10 (S4′ kho B1-vung + S5 EXP-054) — cung MAP_LOCK EXP-054, chi doi kho (README §1)."""
    _exp054().props(s4=RUNS / f"maps_S4_valid_B1{name}.npz", out=RUNS / f"props_valid_B1{name}.json",
                    res=RES / f"props_valid_B1{name}.json", bank=f"B1-vung {name} (EXP-055, bo patch box nguoi noi le {MARGIN} px)")


def qwen(name):
    """[GPU] Qwen cau `M` (giu M de tach tac dung kho — README §3) tren de xuat kho B1-vung."""
    _exp054().qwen(props_file=RUNS / f"props_valid_B1{name}.json", out=RUNS / f"qwen_valid_B1{name}.jsonl", variants=("M",),
                   rfdetr=False, res=RES / f"qwen_B1{name}")


def score():
    """[CPU] README §2.3: N2″ (kho B1-vung, Qwen M, top 5) vs moc N2 kho B0′ (EXP-054, QD 145) tren CUNG VALID — ghep tam 1-1,
    luat 2b + bao nham tren bong khong tang; ban do khong Qwen bao kem. -> results/selection.json (KHOA)."""
    e = _exp054()
    v = e.valid()
    gt = e._gt_valid(v)
    units = {i: v["units"][i] for i in v["valid"]}
    nb, seed, rule = e.C["cham"]["n_boot"], e.C["seed"], e.C["cham"]["rule_2b"]
    R54 = e.RUNS
    src = {"N2 B0′ (moc)": (R54 / "props_valid.json", R54 / "qwen_valid.jsonl")}
    src.update({f"N2″ B1-{k}": (RUNS / f"props_valid_B1{k}.json", RUNS / f"qwen_valid_B1{k}.jsonl") for k in BANKS})
    sc, maps_only = {}, {}
    for name, (pf, qf) in src.items():
        sc[name] = s0_score(e, e.n2_from(pf, qf, "M"), gt, units, nb, seed)
        P = json.loads(Path(pf).read_text(encoding="utf-8"))["proposals"]
        maps_only[name] = s0_score(e, {i: L[:e.MAP_LOCK["n2_top_k"]] for i, L in P.items()}, gt, units, nb, seed)
    base = "N2 B0′ (moc)"
    rules = {}
    for a in sc:
        if a == base:
            continue
        r = e.s0.rule_2b(sc[a], sc[base], units, rule=rule, n_boot=nb, seed=seed)
        sh_a, sh_b = sc[a]["main"]["fp_on_shadow"], sc[base]["main"]["fp_on_shadow"]
        r["shadow_khong_tang"] = sh_a <= sh_b
        r["label_exp055"] = r["label"] if r["shadow_khong_tang"] else "INCONCLUSIVE"
        rules[a] = r
    win = sorted([a for a, r in rules.items() if r["label_exp055"] == "PROVISIONAL_WINNER"], key=lambda a: -sc[a]["main"]["r"])
    out = {"at": _now(), "valid_sha256": e.C["valid"]["sha256"], "base": base, "k_n2": e.MAP_LOCK["n2_top_k"], "k_score": e.C["cham"]["k"],
           "score": {a: {x: y for x, y in r.items() if x != "per_image"} for a, r in sc.items()},
           "maps_only_top5": {a: r["main"] for a, r in maps_only.items()}, "rule_2b": rules, "winners": win,
           "ket_luan": (f"{win[0]} PROVISIONAL_WINNER -> kho B1-vung thay B0′ cho ban do" if win else
                        "INCONCLUSIVE -> ban do chi giu cho khach chua co nhan (QD 140)"),
           "productivity": "PRODUCTIVITY_NOT_VERIFIED"}
    p = RES / "selection.json"
    if p.exists():
        raise SystemExit("selection.json da khoa — khong ghi de")
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for a, r in sc.items():
        print(a, json.dumps(r["main"], ensure_ascii=False), "mold", r["recall_by_class"].get("mold"))
    for a, r in rules.items():
        print(a, r["label_exp055"], r["checks"], r["d_recall"], r["units_better"], "shadow_khong_tang", r["shadow_khong_tang"])
    print(out["ket_luan"])


def s0_score(e, preds, gt, units, nb, seed):
    return e.s0.score_at_k(preds, gt, units, ks=tuple(range(1, e.C["cham"]["k"] + 1)), n_boot=nb, seed=seed)


if __name__ == "__main__":
    st, arg = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
    if st in ("s4_build", "maps", "props", "qwen") and arg not in BANKS:
        raise SystemExit(f"dung: exp055.py {st} {'|'.join(BANKS)}")
    {"diag": diag, "bank": bank, "s4_build": lambda: s4_build(arg), "maps": lambda: maps(arg),
     "props": lambda: props(arg), "qwen": lambda: qwen(arg), "score": score}[st]()
