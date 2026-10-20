"""LVL-EXP-037 — hinh bao cao + task CVAT (goi tu analyze037.py --step figs | cvat). Doc runs/LVL-EXP-037/{gpt,sam}.jsonl + results/summary.json."""
import json
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import analyze037 as A

FIGS, RUNS, ROOT = A.FIGS, A.RUNS, A.ROOT
YEL, PUR, GRN, RED, BLU = (255, 230, 0), (170, 60, 255), (0, 220, 0), (255, 50, 50), (40, 140, 255)


def _font(n):
    for f in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, n)
        except OSError:
            pass
    return ImageFont.load_default()


def _sam():
    p = RUNS / "sam.jsonl"
    return {json.loads(x)["key"]: json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()} if p.exists() else {}


def overlay(path, dets, color=YEL, mask_color=PUR, width=6, gold=None):
    from lvl.geometry import decode_rle
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    for d in dets:
        if d.get("mask_rle"):
            m = decode_rle(d["mask_rle"]).astype(bool)
            arr[m] = arr[m] * 0.5 + np.array(mask_color) * 0.5
    im = Image.fromarray(arr.astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for g in gold or []:
        x, y, w, h = g["bbox"]
        dr.rectangle([x, y, x + w, y + h], outline=GRN, width=width)
    for d in dets:
        if d.get("box"):
            x, y, w, h = d["box"]
            dr.rectangle([x, y, x + w, y + h], outline=color, width=width)
        if d.get("point"):
            x, y = d["point"]
            dr.ellipse([x - 14, y - 14, x + 14, y + 14], outline=color, width=width)
    return im


def grid(tiles, captions, cols, out, tw=480, title=None):
    th = int(tw * 1080 / 1920)
    cap_h = 46
    rows = (len(tiles) + cols - 1) // cols
    top = 50 if title else 0
    G = Image.new("RGB", (cols * tw, top + rows * (th + cap_h)), "white")
    d = ImageDraw.Draw(G)
    f, ft = _font(15), _font(26)
    if title:
        d.text((10, 10), title, fill="black", font=ft)
    for k, (t, c) in enumerate(zip(tiles, captions)):
        x, y = (k % cols) * tw, top + (k // cols) * (th + cap_h)
        G.paste(t.resize((tw, th)), (x, y))
        for j, ln in enumerate(textwrap.wrap(c, 58)[:2]):
            d.text((x + 4, y + th + 2 + 20 * j), ln, fill="black", font=f)
    G.save(out, quality=88)
    return out


def l50_grids():
    G, S = A.gpt_rows(), _sam()
    lv = A.linevue_paths()
    outs = []
    for arm, tag in (("A-box", "box"), ("A-point", "point")):
        for lab in ("anomaly", "good"):
            ids = [i for i, (_, l) in lv.items() if l == lab]
            tiles, caps = [], []
            for n, i in enumerate(ids, 1):
                k = f"L50|{i}|{arm}|"
                s = S.get(k, {"dets": []})
                tiles.append(overlay(lv[i][0], s["dets"]))
                names = ", ".join(d["label"] for d in s["dets"]) or "(không lỗi)"
                r = G.get(k, {})
                if r.get("error") or (r and A.parse(r.get("raw"), 1920, 1080) is None):
                    names = "(không đọc được)"
                caps.append(f"{n}. nhãn khách {lab} | GPT: {names}")
            outs.append(grid(tiles, caps, 5, FIGS / f"l50_{tag}_{lab}.jpg",
                             title=f"EXP-037 · GPT {A.C['api']['model']} · {arm} · 25 ảnh LineVue nhãn khách '{lab}' (vàng = GPT, tím = mask SAM 3)"))
    return outs


def l50_vs_qwen():
    """6 anh chung EXP-036: Qwen 4B box + SAM 3 | GPT A-box + SAM 3 | GPT A-point + SAM 3."""
    S = _sam()
    q = {json.loads(x)["image_id"]: json.loads(x) for x in (ROOT / "runs/LVL-EXP-036/sam.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    lv = A.linevue_paths()
    common = [i for i in lv if i in q]
    pick = [i for i in common if lv[i][1] == "anomaly"][:3] + [i for i in common if lv[i][1] == "good"][:3]
    tiles, caps = [], []
    for i in pick:
        qd = [{"box": d["box_xywh"], "mask_rle": d["mask_rle"], "label": d["name"]} for d in q[i]["dets"]]
        for name, dets in (("Qwen3-VL-4B box (EXP-036)", qd), ("GPT A-box", S.get(f"L50|{i}|A-box|", {"dets": []})["dets"]),
                           ("GPT A-point", S.get(f"L50|{i}|A-point|", {"dets": []})["dets"])):
            tiles.append(overlay(lv[i][0], dets))
            caps.append(f"{lv[i][1]} | {name}: " + (", ".join(d["label"] for d in dets) or "(không lỗi)"))
    return grid(tiles, caps, 3, FIGS / "l50_gpt_vs_qwen.jpg",
                title="Cùng ảnh LineVue: Qwen 4B (EXP-036) vs GPT box vs GPT point — vàng = chỗ VLM chỉ, tím = mask SAM 3")


def h20_examples():
    G, S = A.gpt_rows(), _sam()
    frames = [f for f in A.h20_frames() if A.ctx().ann.get(f)][:4]
    inv = {v: k for k, v in A.ctx().class_map.items()}
    tiles, caps = [], []
    for f in frames:
        gold = A.golds_of(f)
        gl = ", ".join(inv[g["class_id"]] for g in gold)
        for arm in ("A-box", "J-box", "Jd-box"):
            dets = []
            for k, r in G.items():
                if r["ds"] == "H20" and r["arm"] == arm and r["image_id"] == f:
                    for d in S.get(k, {"dets": []})["dets"]:
                        dets.append({**d, "label": d["label"] if arm == "A-box" else r["cls"]})
            tiles.append(overlay(A.ctx().path(f), dets, color=RED, gold=gold))
            caps.append(f"{arm} | chuyên gia: {gl} | GPT: " + (", ".join(sorted({d['label'] for d in dets})) or "(không)"))
    return grid(tiles, caps, 3, FIGS / "h20_examples.jpg",
                title="Hydro DEV20: xanh lá = box chuyên gia · đỏ = GPT · tím = mask SAM 3 (cột: A mở · J 1 lớp/lượt · Jd + định nghĩa)")


def charts():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    R = json.loads((A.RES / "summary.json").read_text(encoding="utf-8"))
    outs = []
    L = R["L50"]
    names = ["A-box", "A-point", "R"]
    vals = [[L[n]["R"] or 0, L[n]["FPR"] or 0, L[n]["P"] or 0] for n in names]
    if "vs_qwen4b_exp036_20" in L:
        q = L["vs_qwen4b_exp036_20"]
        names += ["Qwen4B EXP-036 (20)", "GPT A-box cùng 20"]
        vals += [[q["qwen4b"]["R"] or 0, q["qwen4b"]["FPR"] or 0, q["qwen4b"]["P"] or 0],
                 [q["gpt_A_box"]["R"] or 0, q["gpt_A_box"]["FPR"] or 0, q["gpt_A_box"]["P"] or 0]]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    x = np.arange(len(names))
    for j, (lab, col) in enumerate((("R — bắt ảnh lỗi", "#2b8a3e"), ("FPR — báo nhầm ảnh tốt", "#c92a2a"), ("P", "#1c7ed6"))):
        ax.bar(x + (j - 1) * 0.27, [v[j] for v in vals], 0.27, label=lab, color=col)
    ax.set_xticks(x, names)
    ax.set_ylim(0, 1.05)
    ax.set_title("LineVue — cấp ảnh theo nhãn khách (ảnh 'có lỗi' = GPT trả ≥ 1 vùng)")
    ax.legend()
    fig.tight_layout()
    outs.append(FIGS / "l50_image_level.png")
    fig.savefig(outs[-1], dpi=130)
    plt.close(fig)
    H = R["H20"]
    keys = [k for k in H if isinstance(H[k], dict) and ("F1" in H[k] or "mask_mIoU_gold" in H[k])]
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    kf = [k for k in keys if "F1" in H[k]]
    ax[0].barh(kf, [H[k]["F1"] for k in kf], color="#1c7ed6")
    ax[0].set_title("Hydro DEV20 — box F1 @ IoU 0,3")
    ax[0].invert_yaxis()
    km = [k for k in keys if H[k].get("mask_mIoU_gold") is not None]
    ax[1].barh(km, [H[k]["mask_mIoU_gold"] for k in km], color=["#e8590c" if "Tran" in k else "#7048e8" for k in km])
    ax[1].set_title(f"mask mIoU ({H['n_gold_mask']} lỗi có mask; cam = trần SAM 3)")
    ax[1].invert_yaxis()
    fig.tight_layout()
    outs.append(FIGS / "h20_metrics.png")
    fig.savefig(outs[-1], dpi=130)
    plt.close(fig)
    return outs


def main():
    FIGS.mkdir(exist_ok=True)
    for f in l50_grids() + [l50_vs_qwen(), h20_examples()] + charts():
        print("hinh:", f)


def cvat():
    """Task CVAT: 50 anh L50 + rectangle gpt_box (A-box) + points gpt_point (A-point) + mask (SAM 3), thuoc tinh ten_gpt. Khong tao lai."""
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    from lvl.cvat_client import connect
    from lvl.geometry import decode_rle
    from lvl.stage1 import cvat_mask_points
    rec_p = RUNS / "cvat_task.json"
    if rec_p.exists():
        print("task da tao:", json.loads(rec_p.read_text(encoding="utf-8")))
        return
    S = _sam()
    lv = A.linevue_paths()
    order = sorted(lv)
    client, org, ver = connect()
    attrs = [models.AttributeRequest(name="ten_gpt", mutable=True, input_type="text", default_value="", values=[""])]
    labs = [models.PatchedLabelRequest(name="gpt_box", type="rectangle", attributes=attrs),
            models.PatchedLabelRequest(name="gpt_point", type="points", attributes=attrs),
            models.PatchedLabelRequest(name="mask_tu_box", type="any", attributes=attrs),
            models.PatchedLabelRequest(name="mask_tu_point", type="any", attributes=attrs)]
    task = client.tasks.create_from_data(spec=models.TaskWriteRequest(name="linevue-exp037-gpt", labels=labs),
                                         resource_type=ResourceType.LOCAL, resources=[lv[i][0] for i in order],
                                         data_params={"image_quality": 100, "sorting_method": "predefined"})
    lab = {l.name: l for l in task.get_labels()}
    aid = {n: {a.name: a.id for a in lab[n].attributes} for n in lab}
    shapes = []
    for f, i in enumerate(order):
        for arm, geo, mk in (("A-box", "gpt_box", "mask_tu_box"), ("A-point", "gpt_point", "mask_tu_point")):
            for d in S.get(f"L50|{i}|{arm}|", {"dets": []})["dets"]:
                av = lambda n: [models.AttributeValRequest(spec_id=aid[n]["ten_gpt"], value=d["label"])]  # noqa: E731
                if arm == "A-box" and d.get("box"):
                    x, y, w, h = d["box"]
                    shapes.append(models.LabeledShapeRequest(type="rectangle", frame=f, label_id=lab[geo].id, points=[x, y, x + w, y + h], attributes=av(geo)))
                if arm == "A-point" and d.get("point"):
                    shapes.append(models.LabeledShapeRequest(type="points", frame=f, label_id=lab[geo].id, points=list(d["point"]), attributes=av(geo)))
                if d.get("mask_rle"):
                    shapes.append(models.LabeledShapeRequest(type="mask", frame=f, label_id=lab[mk].id,
                                                             points=cvat_mask_points(decode_rle(d["mask_rle"])), attributes=av(mk)))
    task.set_annotations(models.LabeledDataRequest(shapes=shapes))
    rec = {"task_id": task.id, "task_name": task.name, "org": org, "server_version": ver, "n_frames": len(order), "frames": order, "n_shapes": len(shapes)}
    rec_p.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("CVAT:", {k: v for k, v in rec.items() if k != "frames"})


def repeat_figs():
    """L50: lan 1 (A-box, vang) vs lan 2 (R, xanh duong) tren CUNG anh; chu do = doi ket luan co / khong loi."""
    G = A.gpt_rows()
    lv = A.linevue_paths()
    outs = []
    for lab in ("anomaly", "good"):
        ids = sorted(i for i, (_, l) in lv.items() if l == lab)
        tiles, caps, flags = [], [], []
        for n, i in enumerate(ids, 1):
            W, H = A.img_size(lv[i][0])
            a = A.parse(G[f"L50|{i}|A-box|"]["raw"], W, H) or []
            r = A.parse(G[f"L50|{i}|R|"]["raw"], W, H) or []
            im = Image.open(lv[i][0]).convert("RGB")
            dr = ImageDraw.Draw(im)
            for d, col, wd in [(d, YEL, 10) for d in a] + [(d, BLU, 5) for d in r]:
                if d.get("box"):
                    x, y, w, h = d["box"]
                    dr.rectangle([x, y, x + w, y + h], outline=col, width=wd)
            best = [max((A.iou(x["box"], y["box"]) for y in r if y.get("box")), default=0.0) for x in a if x.get("box")]
            flip = bool(a) != bool(r)
            tag = "ĐỔI KẾT LUẬN · " if flip else ""
            iou_s = f" · IoU {sum(best) / len(best):.2f}" if best and r else ""
            tiles.append(im)
            caps.append(f"{n}. {tag}L1: {', '.join(d['label'] for d in a) or '(không lỗi)'} | L2: {', '.join(d['label'] for d in r) or '(không lỗi)'}{iou_s}")
            flags.append(flip)
        out = FIGS / f"l50_repeat_{lab}.jpg"
        grid(tiles, caps, 5, out, title=f"EXP-037 · lặp lại cùng prompt A-box · 25 ảnh nhãn khách '{lab}' — vàng = lần 1, xanh = lần 2 (R); 'ĐỔI KẾT LUẬN' = một lần có lỗi, lần kia không")
        if any(flags):                                   # to do chu chu thich anh doi ket luan
            G2 = Image.open(out)
            d = ImageDraw.Draw(G2)
            tw, th, cap_h, top = 480, 270, 46, 50
            for k, f in enumerate(flags):
                if f:
                    x, y = (k % 5) * tw, top + (k // 5) * (th + cap_h)
                    d.rectangle([x + 1, y + 1, x + tw - 2, y + th + cap_h - 2], outline=RED, width=5)
            G2.save(out, quality=88)
        outs.append(out)
    return outs
