"""K6 (FID-008 v1.2 §3.10c, CONS-037): bo xu ly SAM 3 thu anh the nao — giu ti le / letterbox / ep meo? Chi CPU, khong model.
Dua anh thu 1920 x 1080 va 355 x 400 (o cat) co VACH MAU o mep + hinh tron o tam vao Sam3TrackerProcessor (D:/Auto_Label/models/sam3,
chi doc) -> doc pixel_values (co, mau o mep), original_sizes; do hinh tron con tron hay thanh elip. Ghi results/k6_sam3_resize.json."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
MODEL_DIR = "D:/Auto_Label/models/sam3"


def probe(proc, W, H):
    im = Image.new("RGB", (W, H), (128, 128, 128))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, 9], fill=(255, 0, 0))            # mep tren do
    d.rectangle([0, H - 10, W - 1, H - 1], fill=(0, 0, 255))    # mep duoi xanh
    r = min(W, H) // 4
    d.ellipse([W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r], fill=(0, 255, 0))
    out = proc(images=im, return_tensors="pt")
    pv = out["pixel_values"][0].numpy()                         # (3, h, w) da chuan hoa
    _, h, w = pv.shape
    g = pv[1] > pv[0] + 0.5                                     # kenh xanh la troi
    ys, xs = np.nonzero(g)
    red_top = float(pv[0, 0:3].mean() - pv[2, 0:3].mean())      # > 0: hang tren cung la mep do (khong dem)
    blue_bot = float(pv[2, -3:].mean() - pv[0, -3:].mean())     # > 0: hang duoi cung la mep xanh (khong dem)
    circ_w, circ_h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    return {"input_wh": [W, H], "pixel_values_wh": [w, h],
            "original_sizes": [int(x) for x in out.get("original_sizes", [[H, W]])[0]],
            "edge_top_is_image": red_top > 0.3, "edge_bottom_is_image": blue_bot > 0.3,
            "circle_wh_in_model": [circ_w, circ_h], "circle_aspect": round(circ_w / circ_h, 3),
            "scale_x": round(w / W, 4), "scale_y": round(h / H, 4)}


def main():
    from transformers import Sam3TrackerProcessor
    proc = Sam3TrackerProcessor.from_pretrained(MODEL_DIR)
    res = {"model_dir": MODEL_DIR, "processor": type(proc).__name__, "cases": [probe(proc, 1920, 1080), probe(proc, 355, 400)]}
    for c in res["cases"]:
        if c["edge_top_is_image"] and c["edge_bottom_is_image"] and abs(c["scale_x"] - c["scale_y"]) > 0.01:
            c["mode"] = "squash (ep meo — moi truc thu khac nhau, khong dem)"
        elif not (c["edge_top_is_image"] and c["edge_bottom_is_image"]):
            c["mode"] = "letterbox / pad (giu ti le, co dem)"
        else:
            c["mode"] = "giu ti le (khong dem)"
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results/k6_sam3_resize.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
