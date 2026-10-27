"""LVL-EXP-056 v0.5 — phan tich + hinh cho bao cao (Andy #1941: "chua phan tich, chua co hinh minh hoa va bieu do accuracy so sanh
co mold discoloration va khong"). CHI DOC du doan da luu (khong train / du doan lai, khong chon lai nhanh — GT3 da khoa §2.6).
  - "khong mold + discoloration": vet lop mold / discoloration -> kind `ignore` (nhu chac = unsure): khong tinh vao R; nhap chi
    cham chung -> bo khoi mau so P (luat cham san co cua stage0_e2e, khong viet luat moi)
  - vi du anh: quy tac GHI TRUOC = moi video VALID lay anh nhieu vet nhat + GT3 anh nhieu vet nhat (khong chon theo ket qua)
  python experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/report_figs.py --run chinh_thuc
-> results/chinh_thuc/analysis.json + figs/*.png"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exp056 as E  # noqa: E402  (doc --run tu sys.argv)
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from lvl import stage0_e2e as s0  # noqa: E402

ROOT = E.ROOT
FIGS = HERE / "figs"
OUT = E.RES / "analysis.json"
EXCL = ("mold", "discoloration")
ARMS = ["R0-full", "R1-full", "R0-tile", "R1-tile"]
# bang mau dataviz (validate_palette.js light: PASS; tuong phan thap -> ghi so tren cot)
COL = {"R0-full": "#2a78d6", "R1-full": "#eb6834", "R0-tile": "#1baf7a", "R1-tile": "#eda100", "N3": "#8a8a85",
       "R1-tile 50 %": "#e87ba4"}
C_ALL, C_EX = "#2a78d6", "#eb6834"
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.6,
                     "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.dpi": 160})


def _read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def excl(gt):
    """vet mold / discoloration -> ignore (khong tinh R, nhap chi cham chung bo khoi P)."""
    return {**gt, "boxes": {i: [{**b, "kind": "ignore"} if b["kind"] == "defect" and b["lop"] in EXCL else b for b in L]
                            for i, L in gt["boxes"].items()}}


def sets():
    v, lab, mf = E.valid(), E.labels(), E.manifest()
    gv = E.gt_of(v["valid"], lab)
    g = _read(ROOT / E.C["thuoc_gt3"]["file"])
    ren = g.get("label_renames", {})
    l3 = {i: [{**b, "lop": ren.get(b["lop"], b["lop"])} for b in L] for i, L in g["gt3"].items()}
    g3 = s0.gt_from_labels(l3, E.project(), images=sorted(l3))
    return {"VALID": (gv, {i: v["units"][i] for i in v["valid"]}), "GT3": (g3, {i: str(mf[i]["run"]) for i in g3["images"]})}


def preds():
    R = E.RUNS
    out = {"VALID": {}, "GT3": {}}
    for a in ARMS + ["R1-tile_f50"]:
        for ck in ("", "_last"):
            p = R / f"preds_{a}{ck}_valid.json"
            if p.exists():
                out["VALID"][a + ck] = _read(p)["preds"]
    n3 = ROOT / "runs" / "LVL-EXP-054" / "n3_valid.json"
    if n3.exists():
        out["VALID"]["N3"] = _read(n3)["preds"]
    for a in ("R1-tile", "R0-full"):
        out["GT3"][a + "_last"] = _read(R / f"preds_{a}_last_gt3.json")["preds"]
    return out


CA_DAI = 0.8      # RPT-032 §8 de xuat 1: box canh ngan >= 0,8 be rong dai cap = "box ca dai" (do nhay, chi mo ta)


def drop_wide(pr, cr):
    """Bo nhap co canh ngan >= CA_DAI x be rong dai cap (canh ngan khung cap) — giu thu tu xep hang."""
    out = {}
    for i, L in pr.items():
        x0, y0, x1, y1 = cr[i]
        band = min(x1 - x0, y1 - y0)
        out[i] = [p for p in L if min(p["box"][2], p["box"][3]) < CA_DAI * band]
    return out


def _iou(a, b):
    ax0, ay0, aw, ah = a
    bx0, by0, bw, bh = b
    iw = max(0.0, min(ax0 + aw, bx0 + bw) - max(ax0, bx0))
    ih = max(0.0, min(ay0 + ah, by0 + bh) - max(ay0, by0))
    i = iw * ih
    return i / (aw * ah + bw * bh - i) if i > 0 else 0.0


def iou_score(pr, gt, thr, k=10):
    """Chi so phu README §0: ghep 1-1 theo IoU >= thr (thay cho 'cham'), top k; vet ignore / nuisance khong tinh.
    -> R, P, ti le dien tich nhap / vet cua cap ghep 'cham' (trung vi) de do 'box qua to'."""
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    tp = pn = gn = 0
    for i in gt["images"]:
        D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
        P = s0._valid(pr.get(i, []))[:k]
        gn += len(D)
        pn += len(P)
        if P and D:
            A = np.array([[_iou(p["box"], g["bbox"]) for g in D] for p in P])
            r, c = linear_sum_assignment(-A)
            tp += int(sum(A[a, b] >= thr for a, b in zip(r, c)))
    return {"r": round(tp / gn, 4) if gn else 0.0, "p": round(tp / pn, 4) if pn else 0.0, "tp": tp}


def score_all():
    S, P, cr = sets(), preds(), E.crops()
    res = {}
    for s, (gt, units) in S.items():
        for name, pr in P[s].items():
            nw = drop_wide(pr, cr)
            for tag, g, pp in (("tat_ca", gt, pr), ("khong_mold_disc", excl(gt), pr), ("bo_box_ca_dai", gt, nw),
                               ("bo_box_ca_dai_khong_mold_disc", excl(gt), nw)):
                r = s0.score_at_k(pp, g, units, n_boot=E.C["cham"]["n_boot"], seed=E.C["seed"])
                res.setdefault(s, {}).setdefault(name, {})[tag] = {
                    "main": r["main"], "curve": r["curve"], "recall_by_class": r["recall_by_class"],
                    "recall_by_width": r["recall_by_width"], "area_ratio_median": r["area_ratio_median"]}
            res[s][name]["iou"] = {f"{t:g}": iou_score(pr, gt, t) for t in (0.1, 0.3, 0.5)}
    return res, S, P


def _bars(ax, groups, series, vals, colors, ylim=1.0, fmt="{:.2f}", fs=7):
    n = len(series)
    w = 0.8 / n
    for j, s in enumerate(series):
        xs = [i + (j - (n - 1) / 2) * w for i in range(len(groups))]
        ys = [vals[g].get(s) for g in groups]
        bars = ax.bar(xs, [y or 0 for y in ys], w * 0.92, color=colors[j], label=s, zorder=2)
        for b, y in zip(bars, ys):
            if y is not None:
                ax.text(b.get_x() + b.get_width() / 2, (y or 0) + 0.012, fmt.format(y), ha="center", va="bottom",
                        fontsize=fs, color=INK)
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels(groups)
    ax.set_ylim(0, ylim)


def fig_mold(res):
    """Hinh 1: R / P / F1 @10 — tat ca lop vs bo mold + discoloration; VALID (5 nguon) + GT3 (2 nhanh); checkpoint cuoi."""
    fig, axs = plt.subplots(2, 3, figsize=(11, 6.2), gridspec_kw={"width_ratios": [1, 1, 1]})
    rows = [("VALID", ["R0-full_last", "R1-full_last", "R0-tile_last", "R1-tile_last", "N3"]),
            ("GT3", ["R0-full_last", "R1-tile_last"])]
    for r, (s, names) in enumerate(rows):
        for c, (m, lab) in enumerate((("r", "Recall@10"), ("p", "Precision 1–1"), ("f1", "F1@10"))):
            ax = axs[r][c]
            groups = [n.replace("_last", "") for n in names]
            vals = {n.replace("_last", ""): {"Tất cả lớp": res[s][n]["tat_ca"]["main"][m],
                                             "Bỏ mold + discoloration": res[s][n]["khong_mold_disc"]["main"][m]} for n in names}
            _bars(ax, groups, ["Tất cả lớp", "Bỏ mold + discoloration"], vals, [C_ALL, C_EX], ylim=0.9)
            ax.set_title(f"{s} — {lab}", loc="left", fontsize=9.5, color=INK)
            ax.tick_params(axis="x", labelsize=7.5)
    axs[0][0].legend(loc="upper left", frameon=False, fontsize=8)
    fig.suptitle("Hình 1. Có vs không tính mold + discoloration (checkpoint cuối, K = 10 nháp / ảnh)", x=0.01, ha="left",
                 fontsize=10.5, color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(FIGS / "fig1_co_khong_mold_discoloration.png")
    plt.close(fig)


def fig_wide(res):
    """Hinh 1b: do nhay — bo nhap "box ca dai" (canh ngan >= 0,8 be rong dai cap); checkpoint cuoi."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8), gridspec_kw={"width_ratios": [1.7, 1]})
    for ax, (s, names) in zip(axs, (("VALID", ["R0-full_last", "R1-full_last", "R0-tile_last", "R1-tile_last", "N3"]),
                                    ("GT3", ["R0-full_last", "R1-tile_last"]))):
        groups = [n.replace("_last", "") for n in names]
        vals = {n.replace("_last", ""): {"Giữ mọi nháp": res[s][n]["tat_ca"]["main"]["r"],
                                         "Bỏ box cả dải": res[s][n]["bo_box_ca_dai"]["main"]["r"]} for n in names}
        _bars(ax, groups, ["Giữ mọi nháp", "Bỏ box cả dải"], vals, [C_ALL, C_EX], ylim=0.8)
        ax.set_title(f"{s} — Recall@10", loc="left", fontsize=9.5)
        ax.legend(loc="upper right", frameon=False, fontsize=8)
    fig.suptitle("Hình 1b. Độ nhạy: bỏ nháp \"box cả dải\" (cạnh ngắn ≥ 0,8 bề rộng dải cáp — RPT-032 đề xuất 1; checkpoint cuối)",
                 x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGS / "fig1b_bo_box_ca_dai.png")
    plt.close(fig)


def fig_iou(res):
    """Hinh 1c: luat ghep 'cham' (thuoc chinh) vs IoU >= 0,1 / 0,3 (thuoc phu README §0) + ti le dien tich nhap / vet."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), gridspec_kw={"width_ratios": [1.7, 1]})
    ser = ["chạm (thước chính)", "IoU ≥ 0,1", "IoU ≥ 0,3"]
    for ax, (s, names) in zip(axs, (("VALID", ["R0-full_last", "R1-full_last", "R0-tile_last", "R1-tile_last", "N3"]),
                                    ("GT3", ["R0-full_last", "R1-tile_last"]))):
        groups = [f"{n.replace('_last', '')}\n×{res[s][n]['tat_ca']['area_ratio_median']:.1f} diện tích" for n in names]
        vals = {g: {ser[0]: res[s][n]["tat_ca"]["main"]["r"], ser[1]: res[s][n]["iou"]["0.1"]["r"],
                    ser[2]: res[s][n]["iou"]["0.3"]["r"]} for g, n in zip(groups, names)}
        _bars(ax, groups, ser, vals, ["#2a78d6", "#86b6ef", "#eb6834"], ylim=0.8, fs=6.5)
        ax.set_title(f"{s} — Recall@10 theo luật ghép", loc="left", fontsize=9.5)
        ax.tick_params(axis="x", labelsize=7.5)
        ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    fig.suptitle("Hình 1c. Luật ghép 'chạm' vs IoU; '×N diện tích' = trung vị diện tích nháp / vết của cặp ghép (box quá to)",
                 x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGS / "fig1c_luat_ghep_cham_vs_iou.png")
    plt.close(fig)


def fig_class(res):
    """Hinh 2: recall theo lop (VALID + GT3, checkpoint cuoi)."""
    fig, axs = plt.subplots(1, 2, figsize=(13, 4), gridspec_kw={"width_ratios": [1.7, 1]})
    for ax, (s, names) in zip(axs, (("VALID", ["R0-full_last", "R1-full_last", "R0-tile_last", "R1-tile_last", "N3"]),
                                    ("GT3", ["R0-full_last", "R1-tile_last"]))):
        cls = ["crushed", "long_scratch", "mold", "deposit"]
        ser = [n.replace("_last", "") for n in names]
        vals = {c: {n.replace("_last", ""): (res[s][n]["tat_ca"]["recall_by_class"].get(c) or {}).get("r") for n in names}
                for c in cls}
        _bars(ax, [f"{c}\n(n={res[s][names[0]]['tat_ca']['recall_by_class'][c]['n']})" for c in cls], ser,
              {f"{c}\n(n={res[s][names[0]]['tat_ca']['recall_by_class'][c]['n']})": vals[c] for c in cls},
              [COL[x] for x in ser], ylim=1.0, fs=6.5 if len(ser) > 3 else 7)
        ax.set_title(f"{s} — Recall@10 theo lớp", loc="left", fontsize=9.5, color=INK)
        ax.legend(loc="upper right", frameon=False, fontsize=7.5, ncol=1)
    fig.suptitle("Hình 2. Recall theo lớp (discoloration < 10 vết → không đánh giá được)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIGS / "fig2_recall_theo_lop.png")
    plt.close(fig)


def fig_ckpt_data(res):
    """Hinh 3: (a) best vs cuoi tren VALID · (b) ban thu 45 anh vs chinh thuc 85 anh (best, VALID)."""
    pilot = _read(HERE / "results" / "score_valid.json")["score"]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    vals = {a: {"best (chọn trên VALID)": res["VALID"][a]["tat_ca"]["main"]["r"],
                "cuối (epoch 14)": res["VALID"][a + "_last"]["tat_ca"]["main"]["r"]} for a in ARMS}
    _bars(axs[0], ARMS, ["best (chọn trên VALID)", "cuối (epoch 14)"], vals, ["#86b6ef", "#1c5cab"], ylim=0.8)
    axs[0].set_title("(a) VALID Recall@10 — checkpoint best vs cuối", loc="left", fontsize=9.5)
    axs[0].legend(loc="upper left", frameon=False, fontsize=8)
    vals = {a: {"bản thử 45 ảnh": pilot[a]["main"]["r"], "chính thức 85 ảnh": res["VALID"][a]["tat_ca"]["main"]["r"]}
            for a in ARMS}
    _bars(axs[1], ARMS, ["bản thử 45 ảnh", "chính thức 85 ảnh"], vals, ["#86b6ef", "#1c5cab"], ylim=0.8)
    axs[1].set_title("(b) VALID Recall@10 — thêm dữ liệu task 44 (checkpoint best)", loc="left", fontsize=9.5)
    axs[1].legend(loc="upper left", frameon=False, fontsize=8)
    fig.suptitle("Hình 3. Checkpoint và lượng dữ liệu", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGS / "fig3_checkpoint_va_du_lieu.png")
    plt.close(fig)


def fig_curve_width(res):
    """Hinh 4: (a) Recall@K K = 1..10 (VALID, cuoi) · (b) recall theo be rong vet."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
    for n, lab in (("R0-full_last", "R0-full"), ("R1-tile_last", "R1-tile"), ("R0-tile_last", "R0-tile"), ("N3", "N3")):
        cv = res["VALID"][n]["tat_ca"]["curve"]
        ks = sorted(int(k) for k in cv)
        ys = [cv[k if k in cv else str(k)]["r"] for k in ks]
        axs[0].plot(ks, ys, color=COL[lab], lw=2, marker="o", ms=4, label=lab, zorder=3)
    axs[0].set_xlabel("K (số nháp / ảnh)")
    axs[0].set_ylim(0, 0.7)
    axs[0].set_xlim(0.5, 10.5)
    axs[0].set_title("(a) VALID — Recall theo K (checkpoint cuối)", loc="left", fontsize=9.5)
    axs[0].legend(loc="upper left", frameon=False, fontsize=8)
    names = ["R0-full_last", "R0-tile_last", "R1-tile_last", "N3"]
    bins = list(res["VALID"]["R0-full_last"]["tat_ca"]["recall_by_width"])
    vals = {f"{b} px\n(n={res['VALID']['R0-full_last']['tat_ca']['recall_by_width'][b]['n']})":
            {n.replace("_last", ""): res["VALID"][n]["tat_ca"]["recall_by_width"][b]["r"] for n in names} for b in bins}
    ser = [n.replace("_last", "") for n in names]
    _bars(axs[1], list(vals), ser, vals, [COL[x] for x in ser], ylim=1.0)
    axs[1].set_title("(b) VALID — Recall@10 theo bề rộng vết (cạnh ngắn)", loc="left", fontsize=9.5)
    axs[1].legend(loc="upper right", frameon=False, fontsize=7.5)
    fig.suptitle("Hình 4. Đường recall theo K và theo bề rộng vết", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(FIGS / "fig4_recall_theo_k_va_be_rong.png")
    plt.close(fig)


def _draw(img, gt_boxes, pr, k=10):
    """Xanh la = vet Andy (nhat = mold / discoloration) · xanh duong = nhap trung (1-1) · do = nhap sai."""
    D = [g for g in gt_boxes if g["kind"] == "defect"]
    P = [p for p in s0._valid(pr)][:k]
    pairs = s0.one_to_one(P, D)
    hp = {a for a, _ in pairs}
    im = img.copy()
    d = ImageDraw.Draw(im)
    for g in gt_boxes:
        x, y, w, h = g["bbox"]
        col = (20, 170, 60) if g["kind"] == "defect" else (150, 150, 150)
        if g["lop"] in EXCL:                                   # mold / discoloration: xanh la nhat
            d.rectangle([x, y, x + w, y + h], outline=(120, 220, 120), width=3)
        else:
            d.rectangle([x, y, x + w, y + h], outline=col, width=4)
    for a, p in enumerate(P):
        x, y, w, h = p["box"]
        d.rectangle([x, y, x + w, y + h], outline=(40, 110, 230) if a in hp else (225, 50, 50), width=3)
    return im, len(pairs), len(D)


def fig_examples(S, P):
    """Hinh 5–8: moi video VALID 1 anh nhieu vet nhat + GT3 1 anh nhieu vet nhat (quy tac ghi truoc); R0-full | R1-tile (cuoi)."""
    mf, cr = E.manifest(), E.crops()
    picks = []
    gv, uv = S["VALID"]
    for u in sorted(set(uv.values())):
        ims = [i for i in gv["images"] if uv[i] == u]
        picks.append(("VALID", max(ims, key=lambda i: (sum(b["kind"] == "defect" for b in gv["boxes"][i]), i))))
    g3, _ = S["GT3"]
    picks.append(("GT3", max(g3["images"], key=lambda i: (sum(b["kind"] == "defect" for b in g3["boxes"][i]), i))))
    out = []
    for n, (s, i) in enumerate(picks, start=5):
        gt = (gv if s == "VALID" else g3)["boxes"][i]
        img = Image.open(ROOT / E.C["data"]["root"] / mf[i]["path"]).convert("RGB")
        x0, y0, x1, y1 = cr[i]
        pad = 40
        box = (max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad))
        fig, axs = plt.subplots(1, 2, figsize=(8, 6.4))
        info = []
        for ax, arm in zip(axs, ("R0-full", "R1-tile")):
            im, tp, gn = _draw(img, gt, P[s][arm + "_last"].get(i, []))
            ax.imshow(im.crop(box))
            ax.set_title(f"{arm} (cuối): trúng {tp} / {gn} vết", fontsize=9, loc="left")
            ax.axis("off")
            ax.grid(False)
            info.append({"arm": arm, "tp": tp, "g_n": gn})
        fig.suptitle(f"Hình {n}. {s} · {mf[i]['run']} · {i[-24:]}\nxanh lá = vết Andy (nhạt = mold / discoloration) · "
                     f"xanh dương = nháp trúng · đỏ = nháp sai (top 10)", x=0.01, ha="left", fontsize=9)
        fig.tight_layout(rect=(0, 0, 1, 0.9))
        name = f"fig{n}_vi_du_{s.lower()}_{mf[i]['run']}.png"
        fig.savefig(FIGS / name)
        plt.close(fig)
        out.append({"fig": name, "set": s, "image_id": i, "run": str(mf[i]["run"]), "ket_qua": info})
    return out


NAME_CLS = ["crushed", "long_scratch", "mold", "deposit", "discoloration", "welded_strand", "other"]


def naming(S, P):
    """Goi ten (nhanh nhieu lop R1, nhu name_diag.py §4f): trong cap ghep tam 1-1 @ K 10 (nhap dung cho), % nhap co `cls` = lop vet.
    Moc 'doan lop dong nhat' = ti le lop nhieu nhat trong cac vet dung cho (doan mot lop cho moi nhap)."""
    from collections import Counter
    out = {}
    for s, arms in (("VALID", ["R1-full", "R1-full_last", "R1-tile", "R1-tile_last", "R1-tile_f50", "R1-tile_f50_last"]),
                    ("GT3", ["R1-tile_last"])):
        gt = S[s][0]
        for a in arms:
            if a not in P[s]:
                continue
            hit = right = n_vet = 0
            conf, gcount, pcount = Counter(), Counter(), Counter()
            for i in gt["images"]:
                D = [g for g in gt["boxes"][i] if g["kind"] == "defect"]
                pr = s0.rank_by_score(P[s][a].get(i, []))[:10]
                n_vet += len(D)
                for pi, gi in s0.one_to_one(pr, D):
                    g, c = D[gi]["lop"], str(pr[pi]["cls"])
                    hit += 1
                    right += g == c
                    conf[(g, c)] += 1
                    gcount[g] += 1
                    pcount[c] += 1
            maj = gcount.most_common(1)[0] if gcount else ("-", 0)
            out[f"{s}|{a}"] = {"n_vet": n_vet, "dung_cho": hit, "dung_ten": right,
                               "top1": round(right / hit, 4) if hit else None,
                               "dung_cho_dung_ten_tren_vet": round(right / n_vet, 4) if n_vet else None,
                               "moc_doan_lop_dong_nhat": {"lop": maj[0], "top1": round(maj[1] / hit, 4) if hit else None},
                               "theo_lop": {g: {"dung": conf[(g, g)], "n": n, "top1": round(conf[(g, g)] / n, 3)}
                                            for g, n in sorted(gcount.items())},
                               "model_doan": dict(pcount.most_common()),
                               "confusion": {f"{g} -> {c}": n for (g, c), n in conf.most_common()}}
    return out


def fig_naming(nm):
    """Hinh 9: (a) top-1 tren nhap dung cho vs moc doan lop dong nhat · (b)(c) ma tran nham R1-tile cuoi VALID / GT3."""
    import numpy as np
    fig = plt.figure(figsize=(13, 4.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.5, 1, 1])
    ax = fig.add_subplot(gs[0])
    keys = [k for k in ("VALID|R1-full_last", "VALID|R1-tile_last", "VALID|R1-tile_f50_last", "GT3|R1-tile_last") if k in nm]
    groups = [k.replace("|", "\n").replace("_last", " (cuối)").replace("_f50", " 50 %") for k in keys]
    vals = {g: {"Model gọi tên (top-1)": nm[k]["top1"], "Mốc: đoán 1 lớp nhiều nhất": nm[k]["moc_doan_lop_dong_nhat"]["top1"]}
            for g, k in zip(groups, keys)}
    _bars(ax, groups, ["Model gọi tên (top-1)", "Mốc: đoán 1 lớp nhiều nhất"], vals, ["#2a78d6", "#8a8a85"], ylim=1.0)
    ax.set_title("(a) Đúng tên / nháp đúng chỗ", loc="left", fontsize=9.5)
    ax.legend(loc="upper right", frameon=False, fontsize=7.5)
    ax.tick_params(axis="x", labelsize=7.5)
    for j, k in enumerate(("VALID|R1-tile_last", "GT3|R1-tile_last"), start=1):
        if k not in nm:
            continue
        rows = [c for c in NAME_CLS if any(x.startswith(c + " ->") for x in nm[k]["confusion"])]
        M = np.array([[nm[k]["confusion"].get(f"{g} -> {c}", 0) for c in NAME_CLS] for g in rows], dtype=float)
        Mn = M / np.maximum(M.sum(1, keepdims=True), 1)
        a2 = fig.add_subplot(gs[j])
        a2.imshow(Mn, cmap="Blues", vmin=0, vmax=1)
        a2.grid(False)
        a2.set_xticks(range(len(NAME_CLS)))
        a2.set_xticklabels([c.replace("_", "\n") for c in NAME_CLS], fontsize=6.5)
        a2.set_yticks(range(len(rows)))
        a2.set_yticklabels([f"{g} ({int(M[r].sum())})" for r, g in enumerate(rows)], fontsize=7)
        for r in range(M.shape[0]):
            for c in range(M.shape[1]):
                if M[r, c]:
                    a2.text(c, r, int(M[r, c]), ha="center", va="center", fontsize=7,
                            color="white" if Mn[r, c] > 0.5 else INK)
        a2.set_xlabel("model gọi là", fontsize=8)
        a2.set_ylabel("Andy vẽ là", fontsize=8)
        a2.set_title(f"({'b' if j == 1 else 'c'}) Ma trận nhầm — {k.split('|')[0]} R1-tile cuối", loc="left", fontsize=9.5)
    fig.suptitle("Hình 9. Gọi tên bằng RF-DETR nhiều lớp (trên nháp đúng chỗ, luật chạm, K = 10)", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIGS / "fig9_goi_ten.png")
    plt.close(fig)


def main():
    FIGS.mkdir(exist_ok=True)
    res, S, P = score_all()
    fig_mold(res)
    fig_wide(res)
    fig_iou(res)
    fig_class(res)
    fig_ckpt_data(res)
    fig_curve_width(res)
    ex = fig_examples(S, P)
    nm = naming(S, P)
    fig_naming(nm)
    slim = {s: {n: {t: ({"main": v[t]["main"], "recall_by_class": v[t]["recall_by_class"],
                            "area_ratio_median": v[t]["area_ratio_median"]} if t != "iou" else v[t]) for t in v}
                for n, v in d.items()} for s, d in res.items()}
    E._write(OUT, {"at": E._now(), "excl": list(EXCL), "luat_excl": "vet mold / discoloration -> ignore (stage0_e2e)",
                   "score": slim, "vi_du": ex, "goi_ten": nm, "ghi_chu": "chi doc du doan da luu; GT3 khong chon lai nhanh"})
    for s, d in res.items():
        for n, v in d.items():
            print(f"{s:5s} {n:18s} " + " | ".join(f"{t} R {v[t]['main']['r']:.3f} P {v[t]['main']['p']:.3f} F1 {v[t]['main']['f1']:.3f}"
                                                  for t in v if t != "iou")
                  + f" | dien tich nhap/vet {v['tat_ca']['area_ratio_median']} | IoU " +
                  " ".join(f"{t}: R {x['r']:.3f} P {x['p']:.3f}" for t, x in v["iou"].items()))
    for k, r in nm.items():
        print("TEN", k, {x: r[x] for x in ("n_vet", "dung_cho", "dung_ten", "top1", "dung_cho_dung_ten_tren_vet",
                                            "moc_doan_lop_dong_nhat")})
        print("    theo lop", {g: f"{v['dung']}/{v['n']}" for g, v in r["theo_lop"].items()}, "| model doan", r["model_doan"])
        print("    nham", list(r["confusion"].items())[:6])


if __name__ == "__main__":
    main()
