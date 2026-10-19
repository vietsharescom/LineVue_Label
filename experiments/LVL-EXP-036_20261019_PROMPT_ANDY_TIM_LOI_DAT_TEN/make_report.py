"""LVL-EXP-036: hinh (anh ghep 20 khung: box Qwen + mask SAM 3 + ten) + bao cao Word report_v<ver>.docx tu README + results.
  python experiments/LVL-EXP-036_20261019_PROMPT_ANDY_TIM_LOI_DAT_TEN/make_report.py --ver v1.1"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl.geometry import decode_rle  # noqa: E402

RUNS = ROOT / "runs" / "LVL-EXP-036"


def _jl(p):
    return {json.loads(x)["image_id"]: json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()}


def figure():
    import yaml
    C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
    s = _jl(RUNS / "sam.jsonl")
    summ = json.loads((HERE / "results/summary.json").read_text(encoding="utf-8"))
    rows = summ["rows"]
    man = {r["image_id"]: r for r in json.loads((ROOT / C["data"]["manifest"]).read_text(encoding="utf-8"))}
    tw, th = 480, 300
    sheet = Image.new("RGB", (tw * 4, (th + 40) * 5), "white")
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for k, r in enumerate(rows):
        im = Image.open(ROOT / C["data"]["root"] / man[r["image_id"]]["path"]).convert("RGB")
        W, H = im.size
        arr = np.asarray(im).astype(np.float32)
        for d in s[r["image_id"]]["dets"]:
            if d["mask_rle"]:
                m = decode_rle(d["mask_rle"]).astype(bool)
                arr[m] = arr[m] * 0.45 + np.array([160, 32, 240]) * 0.55
        im2 = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(im2)
        for d in s[r["image_id"]]["dets"]:
            x, y, w, h = d["box_xywh"]
            dr.rectangle([x, y, x + w, y + h], outline=(255, 200, 0), width=max(3, W // 300))
        im2.thumbnail((tw, th))
        cx, cy = (k % 4) * tw, (k // 4) * (th + 40)
        sheet.paste(im2, (cx, cy))
        txt = f"{k + 1}. khach: {r['label_khach']} | Qwen: {', '.join(sorted(set(r['names']))) or '—'}"
        ImageDraw.Draw(sheet).text((cx + 4, cy + th + 4), txt[:58], fill=(0, 0, 0), font=font)
    (HERE / "figs").mkdir(exist_ok=True)
    sheet.save(HERE / "figs/exp036_20_anh.png")


def report(ver):
    from docx import Document
    from docx.shared import Cm, Pt
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name, st.font.size = "Arial", Pt(10.5)
    lines = (HERE / "README.md").read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("# "):
            doc.add_heading(ln[2:], 0)
        elif ln.startswith("## "):
            doc.add_heading(ln[3:], 1)
        elif ln.startswith("|"):
            tb = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s\-|]+\|$", lines[i]):
                    tb.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            t = doc.add_table(rows=len(tb), cols=max(len(r) for r in tb))
            t.style = "Table Grid"
            for a, row in enumerate(tb):
                for b, cell in enumerate(row):
                    t.cell(a, b).text = re.sub(r"[*`]", "", cell)
            continue
        elif ln.startswith("!["):
            p = re.search(r"\]\((.+?)\)", ln).group(1)
            doc.add_picture(str(HERE / p), width=Cm(16.5))
            doc.add_paragraph(re.search(r"!\[(.*?)\]", ln).group(1))
        elif ln.strip() and not ln.startswith(">"):
            doc.add_paragraph(re.sub(r"[*`]", "", ln.lstrip("- ")), style="List Bullet" if ln.startswith("- ") else None)
        i += 1
    doc.save(HERE / f"report_{ver}.docx")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    a = ap.parse_args()
    figure()
    report(a.ver)
    print("xong", a.ver)
