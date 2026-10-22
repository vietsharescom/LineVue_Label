"""LVL-RPT-022 v0.7 — gom KẾT QUẢ gốc (không ảnh) thành weekly_bundle.json cho notebook D tự chấm + vẽ (Andy #1364:
"hình ảnh biểu đồ phải từ kết quả khi chạy file code … tổng hợp lại thành 1 file"). Dùng chính hàm đọc của script gốc
(analyze037 / exp038 / exp041) — không tính lại gì ở đây, chỉ chép box / lớp / mask RLE / nhãn. Hydro + LineVue công khai cho bản
gửi James (QĐ Andy #1364). Mã ảnh rút gọn: LineVue = mã gold G001…, Hydro = H01… (thứ tự frames_dev20).
  python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/make_bundle.py"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
E37 = ROOT / "experiments" / "LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH"
E38 = ROOT / "experiments" / "LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50"
E41 = ROOT / "experiments" / "LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO"
sys.path[:0] = [str(ROOT / "src"), str(E37), str(E38), str(E41)]
import analyze037 as A  # noqa: E402
import exp038 as E  # noqa: E402
import exp041 as X  # noqa: E402
from lvl.geometry import encode_rle  # noqa: E402
from lvl.masks import bbox_from_mask  # noqa: E402

R = lambda b: [round(float(v), 2) for v in b]  # noqa: E731


def h20():
    G = A.gpt_rows()
    S = {json.loads(x)["key"]: json.loads(x) for x in (A.RUNS / "sam.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    frames = A.h20_frames()
    code = {f: f"H{k + 1:02d}" for k, f in enumerate(frames)}
    gold = {code[f]: [{"c": g["class_id"], "b": R(g["bbox"]), "m": encode_rle(g["mask"]) if g["mask"] is not None else None}
                      for g in A.golds_of(f)] for f in frames}
    preds = {}
    for arm in ("A-box", "A-point", "J-box", "Jd-box"):
        P = A.gpt_preds(G, S, arm)
        keep_mask = arm in ("A-box", "A-point")
        preds[arm] = {}
        for f in frames:
            out = []
            for p in P.get(f, []):
                box = p["box"]
                if box is None and p["mask"] is not None:          # điểm: box = khung bao mask SAM 3 (như score_h20)
                    b = bbox_from_mask(p["mask"])
                    box = list(b) if b else None
                out.append({"c": p["class_id"], "b": R(box) if box else None,
                            "m": encode_rle(p["mask"]) if keep_mask and p["mask"] is not None else None})
            preds[arm][code[f]] = out
    Q = A.qwen_preds(A.QWEN["qwen4b_box"], frames)
    preds["Qwen4B-box"] = {code[f]: [{"c": p["class_id"], "b": R(p["box"]) if p["box"] else None, "m": None} for p in Q.get(f, [])]
                           for f in frames}
    ceiling = []
    for x in (A.RUNS / "sam_ceiling.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(x)
        if r["image_id"] in code and r.get("mask_rle"):
            ceiling.append({"f": code[r["image_id"]], "g": r["gold_index"], "m": r["mask_rle"]})
    cmap = A.ctx().class_map
    calls = []
    for arm in ("J-box", "Jd-box"):
        for k, r in G.items():
            if r["ds"] == "H20" and r["arm"] == arm and not r.get("error"):
                calls.append([arm, code[r["image_id"]], cmap[r["cls"]], bool((S.get(k) or {}).get("dets"))])
    return {"frames": [code[f] for f in frames], "gold": gold, "preds": preds, "ceiling": ceiling, "calls": calls}


def linevue():
    gv = ROOT / "projects/linevue/gold_linevue/v1"
    imgs = json.loads((gv / "images.json").read_text(encoding="utf-8"))
    code = {r["image_id"]: r["code"] for r in imgs}
    ann = json.loads((gv / "annotations.json").read_text(encoding="utf-8"))["annotations"]
    gold = {c: [] for c in code.values()}
    for a in ann:
        pv = a.get("provenance") or {}
        gold[code[a["image_id"]]].append({"c": a["class_id"], "b": R(a["bbox"]), "src": sorted(pv.get("candidate_sources") or []),
                                          "added": bool(pv.get("added_by_reviewer"))})
    # dự đoán: đúng cách exp038.step_score đọc (A-box / A-point từ sam.jsonl EXP-037, box hoặc khung bao mask)
    from lvl.geometry import decode_rle
    s37 = E._jl(ROOT / "runs/LVL-EXP-037/sam.jsonl", key="key")
    preds = {"A-box": {}, "A-point": {}, "S2": {}, "Qwen4B": {}}
    for iid, c in code.items():
        for arm in ("A-box", "A-point"):
            out = []
            for d in s37.get(f"L50|{iid}|{arm}|", {"dets": []})["dets"]:
                b = d.get("box") or (list(bbox_from_mask(decode_rle(d["mask_rle"]))) if d.get("mask_rle") else None)
                if b:
                    out.append(R(b))
            preds[arm][c] = out
    s2 = E._jl(E.RUNS / "gpt_crop.jsonl")
    for iid, c in code.items():
        preds["S2"][c] = [R(b) for b in s2.get(iid, {}).get("boxes_xywh", [])]
    q36 = E._jl(ROOT / "runs/LVL-EXP-036/sam.jsonl")
    for iid, c in code.items():
        if iid in q36:
            preds["Qwen4B"][c] = [R(d["box_xywh"]) for d in q36[iid]["dets"] if d.get("box_xywh")]
    # EXP-041: cùng 150 ô — Qwen A3 / GPT G3 (box chấm = dets SAM 3 trong ladder_sam.jsonl)
    sam = {(r["bac"], r["image_id"]): r for r in X._jl(X.RUNS / "ladder_sam.jsonl")}
    for bac in ("A3", "G3"):
        preds[bac] = {c: [R(d["box"]) for d in sam[(bac, iid)]["dets"]] for iid, c in code.items()}
    # ổn định: EXP-037 L50 hỏi mở 2 lần (A-box, R) — cờ có / không lỗi, tên, box
    G = A.gpt_rows()
    stab = {}
    for iid, (path, _) in A.linevue_paths().items():
        W, H = A.img_size(path)
        row = {}
        for arm in ("A-box", "R"):
            r = G.get(f"L50|{iid}|{arm}|")
            d = A.parse(r.get("raw"), W, H) if r and not r.get("error") else None
            row[arm] = {"flag": bool(d), "names": [x["label"].lower() for x in d or []], "boxes": [R(x["box"]) for x in d or [] if x["box"]]}
        stab[code.get(iid, iid)] = row
    images = [{"code": r["code"], "customer": r["client_label"], "andy": r["andy_label"]} for r in sorted(imgs, key=lambda r: r["code"])]
    return {"images": images, "gold": gold, "preds": preds, "stability": stab}


B = {"about": "LineVue weekly meeting 21 Oct 2026 — saved model outputs + answer keys (no images). Hydro = 20 frames with expert labels; "
              "LineVue = gold v1, 50 images / 188 defects. Boxes are [x, y, w, h] in pixels; masks are COCO RLE.",
     "hydro": h20(), "linevue": linevue()}
out = HERE / "weekly_bundle.json"
out.write_text(json.dumps(B, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print("->", out, round(out.stat().st_size / 1e6, 2), "MB")
