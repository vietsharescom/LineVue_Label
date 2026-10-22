# LVL-RPT-022 v0.7 — code phân tích của notebook D (Andy #1364): mỗi khối "# %% <tên>" = một ô code; make_weekly_docs.py ghép
# vào notebook sau ô dữ liệu (DATA) và chạy sẵn để lưu output. Chấm: Hungarian 1-1, box IoU >= 0.3 — cùng thuật toán
# analyze037.score_h20 / exp038.step_score / region_score._counts. Không import code nội bộ.

# %% setup
import json
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linear_sum_assignment

try:
    from pycocotools import mask as mask_utils
except ImportError:                     # Colab thường có sẵn; nếu không thì cài
    import subprocess, sys
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "pycocotools"], check=True)
    from pycocotools import mask as mask_utils

HY, LV = DATA["hydro"], DATA["linevue"]
GPT_C, QWEN_C, HEAT_C, HAND_C, GREY_C = "#EB6834", "#2A78D6", "#1BAF7A", "#6250D6", "#8A8984"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})


def iou(a, b):
    """Box IoU, boxes [x, y, w, h]."""
    iw = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    ih = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return 0.0 if iw <= 0 or ih <= 0 else iw * ih / (a[2] * a[3] + b[2] * b[3] - iw * ih)


def match(P, G, thr=0.3):
    """One-to-one Hungarian matching on box IoU; returns the matched (pred, gold) index pairs with IoU >= thr."""
    if not P or not G:
        return []
    M = np.array([[iou(p, g) for g in G] for p in P])
    r, c = linear_sum_assignment(-M)
    return [(i, j) for i, j in zip(r, c) if M[i, j] >= thr]


def score(preds, gold, images, class_aware=False):
    """preds / gold: {image: [{'b': box, 'c': class}]}; returns TP, FP, FN, P, R, F1 (defect level, IoU >= 0.3)."""
    tp = fp = fn = 0
    for im in images:
        P = [p for p in preds.get(im, []) if p.get("b")]
        G = gold.get(im, [])
        groups = ({p.get("c") for p in P} | {g.get("c") for g in G}) if class_aware else [None]
        for c in groups:
            pp = [p["b"] for p in P if not class_aware or p.get("c") == c]
            gg = [g["b"] for g in G if not class_aware or g.get("c") == c]
            h = len(match(pp, gg))
            tp, fp, fn = tp + h, fp + len(pp) - h, fn + len(gg) - h
    P_ = tp / (tp + fp) if tp + fp else 0.0
    R_ = tp / (tp + fn) if tp + fn else 0.0
    return {"TP": tp, "FP": fp, "FN": fn, "P": P_, "R": R_, "F1": 2 * P_ * R_ / (P_ + R_) if P_ + R_ else 0.0}


def mask_iou(a, b):
    return float(mask_utils.iou([a], [b], [0])[0][0])


def label_bars(ax, bars, fmt="{:.2f}", horizontal=False):
    """Write each bar's value at its end."""
    for b in bars:
        if horizontal:
            ax.text(b.get_width() + 0.01 * ax.get_xlim()[1], b.get_y() + b.get_height() / 2, fmt.format(b.get_width()), va="center")
        else:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01 * ax.get_ylim()[1], fmt.format(b.get_height()),
                    ha="center", va="bottom")


print("Hydro frames:", len(HY["frames"]), "| expert defects:", sum(len(v) for v in HY["gold"].values()))
print("LineVue images:", len(LV["images"]), "| gold defects:", sum(len(v) for v in LV["gold"].values()))

# %% finding1
frames = HY["frames"]
f1_rows = [("GPT open · box", "A-box", False), ("GPT open · point", "A-point", False), ("GPT per-class · box", "J-box", True),
           ("GPT per-class + definitions", "Jd-box", True), ("Qwen 4B per-class · box", "Qwen4B-box", True)]
res1 = {name: score(HY["preds"][arm], HY["gold"], frames, ca) for name, arm, ca in f1_rows}
for name, r in res1.items():
    print(f"{name:30s} TP {r['TP']:2d}  FP {r['FP']:3d}  FN {r['FN']:2d}  P {r['P']:.3f}  R {r['R']:.3f}  F1 {r['F1']:.3f}")


def mask_miou(arm):
    """Mean over expert defects with a mask of the best SAM 3 mask IoU among the predictions on that frame (0 if none)."""
    vals = []
    for f in frames:
        P = [p for p in HY["preds"][arm].get(f, []) if p.get("b")]
        for g in HY["gold"][f]:
            if g["m"] is not None:
                vals.append(max([mask_iou(p["m"], g["m"]) for p in P if p.get("m")] or [0.0]))
    return float(np.mean(vals)), len(vals)


m_box, n_m = mask_miou("A-box")
m_pt, _ = mask_miou("A-point")
m_ref = float(np.mean([mask_iou(c["m"], HY["gold"][c["f"]][c["g"]]["m"]) for c in HY["ceiling"] if HY["gold"][c["f"]][c["g"]]["m"]]))
print(f"SAM 3 mask mIoU on {n_m} expert masks — from GPT box {m_box:.3f} · from expert box {m_ref:.3f} · from GPT point {m_pt:.3f}")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.6), gridspec_kw={"width_ratios": [1.6, 1]})
names = list(res1)
bars = a1.barh(names, [res1[n]["F1"] for n in names], color=[GPT_C] * 4 + [QWEN_C])
a1.invert_yaxis(); a1.set_xlim(0, 1); a1.set_title("Box F1 @ IoU 0.3 (Hydro, 20 images)"); label_bars(a1, bars, "{:.3f}", horizontal=True)
bars = a2.bar(["GPT box", "expert box\n(reference)", "GPT point"], [m_box, m_ref, m_pt], color=[GPT_C, GREY_C, GPT_C])
a2.set_ylim(0, 0.6); a2.set_title("SAM 3 mask mIoU (8 expert masks)"); label_bars(a2, bars, "{:.3f}")
plt.tight_layout(); plt.show()

# %% finding2
gold_cls = {f: {g["c"] for g in HY["gold"][f]} for f in frames}
absent = {}
for arm in ("J-box", "Jd-box"):
    rows = [(f, c, has) for a, f, c, has in HY["calls"] if a == arm and c not in gold_cls[f]]
    absent[arm] = (sum(h for _, _, h in rows), len(rows))
    print(f"{arm}: calls about a class NOT in the frame that still returned a region: {absent[arm][0]} / {absent[arm][1]}")


def regions(arm, thr=0.5):
    """Group the per-class boxes of one frame into regions (connected at box IoU >= thr); classes per region."""
    out = []
    for f in frames:
        P = [p for p in HY["preds"][arm].get(f, []) if p.get("b")]
        parent = list(range(len(P)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for i in range(len(P)):
            for j in range(i + 1, len(P)):
                if iou(P[i]["b"], P[j]["b"]) >= thr:
                    parent[root(i)] = root(j)
        groups = {}
        for i, p in enumerate(P):
            groups.setdefault(root(i), set()).add(p["c"])
        out += [len(v) for v in groups.values()]
    return out


reg = regions("J-box")
print(f"J-box regions: {len(reg)} · with >= 2 classes: {sum(n >= 2 for n in reg)} · mean classes {np.mean(reg):.1f} · max {max(reg)}")

st = LV["stability"]
same = sum(st[i]["A-box"]["flag"] == st[i]["R"]["flag"] for i in st)
jac = [len(set(st[i]["A-box"]["names"]) & set(st[i]["R"]["names"])) / len(set(st[i]["A-box"]["names"]) | set(st[i]["R"]["names"]))
       for i in st if st[i]["A-box"]["names"] or st[i]["R"]["names"]]
best = [float(np.mean([max(iou(x, y) for y in st[i]["R"]["boxes"]) for x in st[i]["A-box"]["boxes"]]))
        for i in st if st[i]["A-box"]["boxes"] and st[i]["R"]["boxes"]]
print(f"LineVue, open question asked twice: same defect / no-defect call {same} / {len(st)} · "
      f"box IoU {np.mean(best):.2f} ({len(best)} images) · name overlap (Jaccard) {np.mean(jac):.2f}")

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.4))
for k, arm in enumerate(("J-box", "Jd-box")):
    y, n = absent[arm]
    a1.bar(k, y, color=GPT_C); a1.bar(k, n - y, bottom=y, color="#E3E5E8")
    a1.text(k, n + 2, f"{y} / {n}", ha="center")
a1.set_xticks([0, 1], ["closed", "closed + definition"]); a1.set_ylim(0, 140)
a1.set_title("Calls about a class NOT in the image:\nreturned a region (orange) vs empty (grey)")
cnt = Counter(reg)
xs = sorted(cnt)
bars = a2.bar([str(x) for x in xs], [cnt[x] for x in xs], color=[GREY_C if x == 1 else GPT_C for x in xs])
a2.set_xlabel("classes given to the same region"); a2.set_ylabel("regions"); label_bars(a2, bars, "{:.0f}")
a2.set_title(f"Closed questions: {sum(n >= 2 for n in reg)} of {len(reg)} regions get 2+ classes")
plt.tight_layout(); plt.show()

# %% finding3
lv_ims = [r["code"] for r in LV["images"]]
q_ims = sorted(LV["preds"]["Qwen4B"])
as_pred = lambda d: {k: [{"b": b} for b in v] for k, v in d.items()}  # noqa: E731
res3 = {"GPT cable strip ×2 · box": score(as_pred(LV["preds"]["S2"]), LV["gold"], lv_ims),
        "GPT full frame · box": score(as_pred(LV["preds"]["A-box"]), LV["gold"], lv_ims),
        f"Qwen 4B full frame ({len(q_ims)} images)": score(as_pred(LV["preds"]["Qwen4B"]), LV["gold"], q_ims),
        "GPT full frame · point": score(as_pred(LV["preds"]["A-point"]), LV["gold"], lv_ims)}
for name, r in res3.items():
    print(f"{name:32s} TP {r['TP']:3d}  FP {r['FP']:3d}  FN {r['FN']:3d}  P {r['P']:.2f}  R {r['R']:.2f}  F1 {r['F1']:.2f}")
fig, ax = plt.subplots(figsize=(9, 3.4))
bars = ax.bar(list(res3), [r["F1"] for r in res3.values()], color=[GPT_C, GPT_C, QWEN_C, GPT_C])
ax.set_ylim(0, 0.6); ax.set_title("Defect-level F1 @ IoU 0.3 (LineVue gold v1, 50 images, 188 defects)"); label_bars(ax, bars)
plt.xticks(fontsize=9); plt.tight_layout(); plt.show()

# %% tiles
res_t = {"Qwen 4B · tiles": score(as_pred(LV["preds"]["A3"]), LV["gold"], lv_ims),
         "GPT · same tiles": score(as_pred(LV["preds"]["G3"]), LV["gold"], lv_ims),
         "GPT · whole strip ×2": res3["GPT cable strip ×2 · box"]}
for name, r in res_t.items():
    print(f"{name:22s} drafts {r['TP'] + r['FP']:3d}  TP {r['TP']:3d}  P {r['P']:.3f}  R {r['R']:.3f}")
fig, ax = plt.subplots(figsize=(8, 3.4))
x = np.arange(len(res_t))
b1 = ax.bar(x - 0.2, [r["P"] for r in res_t.values()], 0.4, label="Precision", color="#52514E")
b2 = ax.bar(x + 0.2, [r["R"] for r in res_t.values()], 0.4, label="Recall", color=HAND_C)
ax.set_xticks(x, list(res_t)); ax.set_ylim(0, 1); ax.legend(frameon=False); label_bars(ax, list(b1) + list(b2))
ax.set_title("Same 50 images: small tiles vs whole cable strip"); plt.tight_layout(); plt.show()

# %% finding4
def origin(g):
    if g["added"]:
        return "Drawn by hand"
    if {"S1", "S2"} & set(g["src"]):
        return "GPT involved"
    if g["src"] and set(g["src"]) <= {"S3", "S4", "S5"}:
        return "Anomaly heat maps only"
    return "other"


prov = Counter(origin(g) for v in LV["gold"].values() for g in v)
print("Origin of the gold defects:", dict(prov))
hits = {}
for arm in ("A-box", "S2"):
    for im in lv_ims:
        hits[(arm, im)] = len(match(LV["preds"][arm].get(im, []), [g["b"] for g in LV["gold"][im]]))
with_def = [im for im in lv_ims if LV["gold"][im]]
missed_all = [im for im in with_def if hits[("A-box", im)] == 0 and hits[("S2", im)] == 0]
print(f"Images where GPT misses every gold defect in both passes: {len(missed_all)} / {len(with_def)} images with defects -> {missed_all}")
ss = [(im, j) for im in lv_ims for j, g in enumerate(LV["gold"][im]) if g["c"] == "spaced_strand"]
ss_hit = sum(any(jj == j for _, jj in match(LV["preds"]["S2"].get(im, []), [g["b"] for g in LV["gold"][im]])) for im, j in ss)
print(f"Strand gaps (spaced_strand) found by GPT cable strip ×2: {ss_hit} / {len(ss)}")
order = ["Anomaly heat maps only", "GPT involved", "Drawn by hand"]
fig, ax = plt.subplots(figsize=(7, 3.2))
bars = ax.bar(order, [prov[k] for k in order], color=[HEAT_C, GPT_C, HAND_C]); label_bars(ax, bars, "{:.0f}")
ax.set_title("Where the 188 gold defects came from (proposal source)"); plt.tight_layout(); plt.show()

# %% obstacles
def image_level(preds, ims, truth):
    tp = sum(bool(preds.get(i)) and truth[i] for i in ims)
    fp = sum(bool(preds.get(i)) and not truth[i] for i in ims)
    return tp / (tp + fp) if tp + fp else 0.0


cust = {r["code"]: r["customer"] == "anomaly" for r in LV["images"]}
andy = {r["code"]: r["andy"] == "Anomaly" for r in LV["images"]}
print("Customer tagged 'good' but our gold set has defects:",
      sum((not cust[i]) and andy[i] for i in lv_ims), "/", sum(not cust[i] for i in lv_ims))
src = {"GPT full frame": ("A-box", lv_ims), "GPT cable strip ×2": ("S2", lv_ims), f"Qwen 4B ({len(q_ims)} images)": ("Qwen4B", q_ims)}
before = {k: image_level(LV["preds"][a], ims, cust) for k, (a, ims) in src.items()}
after = {k: image_level(LV["preds"][a], ims, andy) for k, (a, ims) in src.items()}
for k in src:
    print(f"{k:22s} image-level precision: customer tags {before[k]:.2f} -> our gold set {after[k]:.2f}")
fig, ax = plt.subplots(figsize=(8, 3.4))
x = np.arange(len(src))
b1 = ax.bar(x - 0.2, list(before.values()), 0.4, label="Customer good / anomaly tags", color=GREY_C)
b2 = ax.bar(x + 0.2, list(after.values()), 0.4, label="Our gold set", color=QWEN_C)
ax.set_xticks(x, list(src)); ax.set_ylim(0, 1.3); ax.legend(frameon=False, loc="upper center", ncol=2); label_bars(ax, list(b1) + list(b2))
ax.set_title("Same predictions, two yardsticks: image-level precision"); plt.tight_layout(); plt.show()
