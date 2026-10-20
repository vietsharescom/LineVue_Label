"""LVL-EXP-040 — kiem chan doan (Andy #1216 "khong the do model … vi sao gop lai la khong duoc"): CUNG Qwen3-VL-4B, CUNG prompt
theo lop, chi DOI DAU VAO: cat dai cap (dung box ca cap Qwen da tim o o 8) + phong to x2 (nhu GPT S2 EXP-038, F1 0,26 -> 0,44).
Khung CVAT task 34: 1, 2, 4, 6, 7, 8 (Andy da xem + khoanh). Khong ghi so pipeline. -> runs/LVL-EXP-040/diag_crop.jsonl + figs/e40_diag_crop.png
  python scripts/run_exp.py LVL-EXP-040 -- python experiments/LVL-EXP-040_20261020_E2E_LINEVUE_FULL_PIPELINE/exp040_diag.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
import exp040 as E  # noqa: E402

FRAMES = [1, 2, 4, 6, 7, 8]
PAD, ZOOM = 0.10, 2


def main():
    from PIL import Image, ImageDraw

    from lvl import vlm_run
    rec = json.loads((ROOT / "projects/linevue/reports/pipeline/cvat/s1b001.json").read_text(encoding="utf-8"))
    inv = {v: k for k, v in rec["frame_of"].items()}
    b = json.loads((E.RUNS / "s1_batch.json").read_text(encoding="utf-8"))
    q = E._jl(E.RUNS / "s1_qwen.jsonl", lambda r: (r["image_id"], r["class_id"]))
    cls = ["spaced_strand", "deposit", "long_scratch", "crushed", "welded_strand"]
    model, proc, _ = vlm_run.load(E.C, E.C["models"][0]["key"])
    out, tiles = [], []
    tmp = E.RUNS / "diag_crops"
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        for fr in FRAMES:
            i = inv[fr]
            im = Image.open(b["paths"][i]).convert("RGB")
            W, H = im.size
            x, y, w, h = (q[(i, "spaced_strand")]["boxes_xywh"] or [[0, 0, W, H]])[0]   # box ca cap Qwen tim o o 8
            x0, x1 = max(0, int(x - PAD * w)), min(W, int(x + w + PAD * w))
            crop = im.crop((x0, 0, x1, H)).resize(((x1 - x0) * ZOOM, H * ZOOM))
            cp = tmp / f"f{fr}.png"
            crop.save(cp)
            vis = crop.copy()
            g = ImageDraw.Draw(vis)
            for c in cls:
                d = E.C["classes"][c]
                r = vlm_run.ask(model, proc, cp, " ".join(E.C["prompt_box"].format(name=d["name"], definition=d["definition"]).split()),
                                E.C["generation"])
                bx = vlm_run.parse(r, E.C["scale"]) or []
                cw, ch = crop.size
                small = [bb for bb in bx if bb[3] < 0.9 * ch]           # box KHONG phai ca dai cap
                out.append({"frame": fr, "image_id": i, "class_id": c, "raw": r["raw"], "n_boxes": len(bx), "n_local": len(small),
                            "boxes_crop_xywh": [[round(v, 1) for v in bb] for bb in bx]})
                for bb in small:
                    g.rectangle([bb[0], bb[1], bb[0] + bb[2], bb[1] + bb[3]], outline=(255, 210, 0), width=4)
                    g.text((bb[0] + 3, bb[1] + 3), c[:8], fill=(255, 210, 0))
            tiles.append(vis.resize((vis.width // 4, vis.height // 4)))
            print(f"frame {fr}: " + ", ".join(f"{o['class_id']}={o['n_local']}/{o['n_boxes']}" for o in out if o['frame'] == fr), flush=True)
    finally:
        del model, proc
        vlm_run.release()
    (E.RUNS / "diag_crop.jsonl").write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n", encoding="utf-8")
    Wt = sum(t.width + 8 for t in tiles) + 8
    Ht = max(t.height for t in tiles) + 30
    sheet = Image.new("RGB", (Wt, Ht), "white")
    dr = ImageDraw.Draw(sheet)
    dr.text((8, 4), "EXP-040 chan doan: cat dai cap + phong to x2 -> Qwen 4B hoi theo lop; VANG = box KHONG phai ca dai cap (frame 1 2 4 6 7 8)",
            fill="black")
    xx = 8
    for t in tiles:
        sheet.paste(t, (xx, 26))
        xx += t.width + 8
    sheet.save(HERE / "figs/e40_diag_crop.png")
    tot = sum(o["n_local"] for o in out)
    print(f"TONG box cuc bo (khong ca dai cap): {tot} / {len(out)} luot", flush=True)


if __name__ == "__main__":
    main()
