"""LVL-EXP-022 — anh ghep XEM LOI DUOC TIM THE NAO (Andy tin #678; tham do, khong cham so): bien the B2a (crop),
moi anh ve o sang nhat (top-1) + top-3 o, len dai cap; 24 anh loi (12 diem cao nhat + 12 ngau nhien, seed 0) + 8 anh tot.
Chi doc heatmap + drafts da luu, khong goi model. Chay: python experiments/LVL-EXP-022_20261017_CAP_CROP_THAY_NEN_QWEN_SAM3/fig_detect_review.py"""
import json
import random
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CABLE = ROOT / "data/clean/LineVue_v1_cable/crop"


def main():
    d = [json.loads(l) for l in (HERE / "results/crop/drafts_train_dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    H = np.load(ROOT / "runs/LVL-EXP-022/crop/heat_train_dev.npz")
    an = sorted([r for r in d if r["label"] == "anomaly"], key=lambda r: -r["score_knn"])
    gd = sorted([r for r in d if r["label"] == "good"], key=lambda r: -r["score_knn"])
    rng = random.Random(0)
    rest = an[12:]
    pick = [("LỖI · top điểm", r) for r in an[:12]] + [("LỖI · ngẫu nhiên", r) for r in rng.sample(rest, 12)] \
        + [("TỐT · top điểm", r) for r in gd[:4]] + [("TỐT · ngẫu nhiên", r) for r in rng.sample(gd[4:], 4)]
    fig, axs = plt.subplots(8, 4, figsize=(18, 15), dpi=130)
    for ax, (tag, r) in zip(axs.flat, pick):
        im = Image.open(CABLE / r["path"]).convert("RGB")
        h = H[r["image_id"]]
        gh, gw = h.shape
        cw, ch = im.width / gw, im.height / gh
        dr = ImageDraw.Draw(im)
        order = np.argsort(h.ravel())[::-1][:3]
        for k, idx in enumerate(order):
            y, x = divmod(int(idx), gw)
            box = [x * cw, y * ch, (x + 1) * cw, (y + 1) * ch]
            dr.rectangle(box, outline=(255, 40, 40) if k == 0 else (255, 210, 0), width=6 if k == 0 else 4)
        ax.imshow(im); ax.axis("off")
        ax.set_title(f"{tag} · điểm {r['score_knn']:.3f} · {r['run'].replace('inspection_', 'insp ')} f{r['frame']}\n{Path(r['path']).stem}",
                     fontsize=6, loc="left")
    fig.suptitle("B2a (dải cáp crop) — ô ĐỎ = ô khác ảnh tốt nhất (top-1), ô VÀNG = top-2 / 3 — lỗi được 'tìm' ở đâu (xem bằng mắt, chưa có gold vị trí)",
                 fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    (HERE / "figs").mkdir(exist_ok=True)
    fig.savefig(HERE / "figs/fig4_detect_review_crop.png"); plt.close(fig)
    print("figs/fig4_detect_review_crop.png")


if __name__ == "__main__":
    main()
