"""Hinh cho bao cao Word EXP-003 (luot 1). Chay tu goc repo:
  $env:PYTHONPATH='src'; python experiments/LVL-EXP-003_20261012_SAM3_MASK_OBB_HYDRO/fig_exp003.py
Hinh S0 sinh lai mask SAM 3 tren DUNG khung / prompt S0 (qua cong licence; T5a PASS 2 lan -> mask trung mask da do).
So lieu bieu do doc tu results/*.json va EXP-002 results — khong go tay."""
import json
import sys
from pathlib import Path

import cv2
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE)]
import exp003  # noqa: E402
from lvl import geometry, masks  # noqa: E402

FIG = HERE / "figs"
RES = HERE / "results"
E2 = ROOT / "experiments" / "LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03" / "results"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
COL = [(255, 64, 64), (64, 160, 255), (60, 200, 90)]          # RGB


def _overlay(img, m, col, alpha=0.45):
    out = img.copy()
    out[m] = (out[m] * (1 - alpha) + np.array(col) * alpha).astype(np.uint8)
    return out


def _contour(img, m, col, th=3):
    cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(img, cnts, -1, col, th)
    return img


def fig_s0(ctx):
    """S0: 3 box chuyen gia -> 3 mask SAM 3 (mau) + vien mask chuyen gia (trang); va 3 diem -> mask duoc chon vs mask nho."""
    from PIL import Image
    s0 = json.loads((RES / "s0.json").read_text(encoding="utf-8"))
    f = s0["frame"]
    anns = ctx.ann[f][:3]
    img = np.array(Image.open(ctx.path(f)).convert("RGB"))
    seg = exp003._seg(ctx, False)
    seg.load()
    try:
        st = seg._embed(Image.fromarray(img))
        bm, bs = seg._predict(st, "box", [[b[0], b[1], b[0] + b[2], b[1] + b[3]] for b in s0["boxes_xywh"]])
        pm, ps = seg._predict(st, "point", s0["points"])
    finally:
        seg.unload()
    # --- hinh 1: box
    a, legend = img.copy(), []
    for i, (m, sc) in enumerate(zip(bm, bs)):
        a = _overlay(a, m[0], COL[i])
    for i, an in enumerate(anns):
        g = masks.decode(an["mask"], *an["mask"]["size"])
        a = _contour(a, g, (255, 255, 255), 3)
        x, y, w, h = (int(round(v)) for v in an["bbox"])
        cv2.rectangle(a, (x, y), (x + w, y + h), COL[i], 4)
        iou = masks.mask_iou(bm[i][0], g)
        cv2.putText(a, str(i + 1), (x + 8, y + 50), cv2.FONT_HERSHEY_SIMPLEX, 1.8, COL[i], 5)
        legend.append(f"box {i + 1}: score model {float(np.ravel(bs[i])[0]):.2f} · IoU so mask chuyên gia {iou:.2f}")
    y0, y1 = 330, 720
    plt.figure(figsize=(12, 3.4))
    plt.imshow(a[y0:y1])
    plt.axis("off")
    plt.title(f"S0 — 3 box chuyên gia → 3 mask SAM 3 (màu), viền trắng = mask chuyên gia · khung {f}", fontsize=11)
    plt.figtext(0.5, 0.02, "   |   ".join(legend), ha="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(FIG / "fig1_s0_box.png", dpi=150)
    plt.close()
    # --- hinh 2: diem — 3 mask cua diem 1 + mask duoc chon cua ca 3 diem
    fig, ax = plt.subplots(1, 3, figsize=(12, 2.1))
    for j in range(3):
        b = _overlay(img.copy(), pm[0][j], COL[j], 0.5)
        x, y = (int(v) for v in s0["points"][0])
        cv2.circle(b, (x, y), 14, (255, 255, 0), -1)
        ax[j].imshow(b[y0:y1])
        ax[j].axis("off")
        chosen = " ← luật chọn" if j == int(np.argmax(ps[0])) else ""
        ax[j].set_title(f"điểm 1 · mask {j}: score {float(ps[0][j]):.2f} · {int(pm[0][j].sum()):,} px{chosen}", fontsize=9)
    fig.suptitle("S0 — 1 điểm (vàng) → 3 mask; luật đã chốt chọn score cao nhất = mask cả sợi cáp", fontsize=11)
    plt.tight_layout()
    plt.savefig(FIG / "fig2_s0_point.png", dpi=150)
    plt.close()
    return {"box_iou_vs_expert": [masks.mask_iou(bm[i][0], masks.decode(anns[i]["mask"], *anns[i]["mask"]["size"])) for i in range(3)],
            "point_chosen_px": [int(pm[i][int(np.argmax(ps[i]))].sum()) for i in range(3)]}


def fig_t4():
    t4 = json.loads((RES / "t4.json").read_text(encoding="utf-8"))
    v, s = t4["phases"][0], t4["phases"][1]
    labels = ["Qwen 2B\nsau nạp", "Qwen 2B\nđỉnh", "sau giải phóng\nQwen", "SAM 3\nsau nạp", "SAM 3\nđỉnh suy luận", "sau giải phóng\nSAM 3"]
    vals = [v["vram_after_load_mb"], v["vram_peak_mb"], v["vram_after_unload_mb"], s["vram_after_load_mb"],
            s["dev20"]["peak_vram_mb"], s["vram_after_unload_mb"]]
    plt.figure(figsize=(9, 3.6))
    bars = plt.bar(labels, vals, color=["#7aa6d6", "#2f6db5", "#bbbbbb", "#f0a35e", "#d9661f", "#bbbbbb"])
    plt.axhline(5.5 * 1024, color="red", ls="--", lw=1)
    plt.text(5.4, 5.5 * 1024 + 80, "ngưỡng T4: 5,5 GB", color="red", ha="right", fontsize=9)
    plt.axhline(6 * 1024, color="black", ls=":", lw=1)
    plt.text(5.4, 6 * 1024 + 80, "GPU RTX 2060: 6 GB", ha="right", fontsize=9)
    for b, x in zip(bars, vals):
        plt.text(b.get_x() + b.get_width() / 2, x + 60, f"{x:,.0f}", ha="center", fontsize=9)
    plt.ylabel("VRAM PyTorch (MB)")
    plt.ylim(0, 6.8 * 1024)
    plt.title("T4 — chạy theo pha: Qwen → giải phóng → SAM 3 (không nạp đồng thời)", fontsize=11)
    plt.tight_layout()
    plt.savefig(FIG / "fig3_t4_vram.png", dpi=150)
    plt.close()


def fig_angle(ctx):
    """1 cap on dinh: OBB tu mask chuyen gia (xanh) vs box xoay chuyen gia (do)."""
    from PIL import Image
    ang = json.loads((RES / "angle_check.json").read_text(encoding="utf-8"))
    good = [r for r in ang["rows"] if r["angle_err_deg"] is not None]
    if not good:
        return None
    r = sorted(good, key=lambda x: x["angle_err_deg"])[len(good) // 2]
    e = next(a for a in ctx.ann[r["frame"]] if a["unit"] == r["unit"] and a["class_id"] == r["class_id"] and a["mask"])
    g = masks.decode(e["mask"], *e["mask"]["size"])
    o = geometry.mask_obb(g)
    img = np.array(Image.open(ctx.path(r["frame"])).convert("RGB"))
    img = _overlay(img, g.astype(bool), (60, 200, 90), 0.4)
    cv2.polylines(img, [np.int32(o["points"])], True, (40, 120, 255), 3)
    ys, xs = np.nonzero(g)
    pad = 120
    crop = img[max(0, ys.min() - pad): ys.max() + pad, max(0, xs.min() - pad): xs.max() + pad]
    plt.figure(figsize=(6, 3.2))
    plt.imshow(crop)
    plt.axis("off")
    plt.title(f"Kiểm góc — mask chuyên gia (xanh lá) + OBB từ mask (xanh dương)\n{r['class_id']} · lệch góc so box xoay "
              f"chuyên gia {r['angle_err_deg']:.2f}°", fontsize=10)
    plt.tight_layout()
    plt.savefig(FIG / "fig4_angle.png", dpi=150)
    plt.close()
    return r


def fig_exp002():
    """Boi canh tang (b): F1 theo lop cua Qwen 2B / 4B tren gold v1 (EXP-002)."""
    m = {k: json.loads((E2 / f"metrics_{k}.json").read_text(encoding="utf-8"))["gold_v1"] for k in ("qwen3vl_2b", "qwen3vl_4b")}
    cls = sorted(m["qwen3vl_2b"]["per_class"])
    x = np.arange(len(cls))
    plt.figure(figsize=(9, 3.4))
    for k, (key, c) in enumerate((("qwen3vl_2b", "#2f6db5"), ("qwen3vl_4b", "#d9661f"))):
        f1 = [100 * (m[key]["per_class"][c_]["f1"] or 0) for c_ in cls]
        plt.bar(x + (k - 0.5) * 0.38, f1, 0.38, label=key.replace("qwen3vl_", "Qwen3-VL ").upper(), color=c)
    plt.xticks(x, cls, rotation=15)
    plt.ylabel("F1 (%) — IoU 0,3")
    plt.title("EXP-002 — box zero-shot theo lớp trên gold v1 (chỉ mô tả: 1–5 nhóm đơn vị / lớp)", fontsize=11)
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIG / "fig5_exp002_f1.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    ctx = exp003.Ctx(exp003.cfg_load())
    info = {"s0": fig_s0(ctx)}
    fig_t4()
    info["angle_pair"] = fig_angle(ctx)
    fig_exp002()
    (RES / "fig_info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=1, ensure_ascii=False))
