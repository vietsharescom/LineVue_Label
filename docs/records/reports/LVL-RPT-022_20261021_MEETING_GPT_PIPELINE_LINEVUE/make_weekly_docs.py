"""LVL-RPT-022 v0.4 — bộ họp tuần (AIMS_MANUAL §15, Andy #1357), phần chữ + code, đọc cùng weekly_content.py với deck:
  B  LVL-RPT-022_KICH_BAN_THUYET_TRINH_v0.4_EN.docx   kịch bản từng slide (tiếng Anh)
  C  LVL-RPT-022_BAO_CAO_TIEN_DO_v0.4_EN.docx         báo cáo tiến độ gửi James (đúng vấn đề deck, có hình = ảnh slide)
  D  LVL-RPT-022_CODE_v0.4.ipynb                      notebook Colab tái hiện finding 1 + 3 (không code nội bộ, không đường dẫn máy)
Ảnh slide xuất bằng PowerPoint (pywin32) từ deck EN -> figs/w_slide_en_N.png. Chạy sau build_weekly.py:
  python docs/records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/make_weekly_docs.py"""
import json
import sys
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from weekly_content import ASK_STYLES, CONTEXT, DEFINITIONS, PROMPTS, S  # noqa: E402

VER = "v0.18"
DECK_EN = HERE / f"LVL-RPT-022_MEETING_GPT_PIPELINE_LINEVUE_{VER}_EN.pptx"
FIG = HERE / "figs"
GREY, NAVY = RGBColor(0x52, 0x51, 0x4E), RGBColor(0x1E, 0x2A, 0x33)


def export_slides():
    import win32com.client
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = app.Presentations.Open(str(DECK_EN), True, False, False)
    for i in range(1, pres.Slides.Count + 1):
        pres.Slides.Item(i).Export(str(FIG / f"w_slide_en_{i}.png"), "PNG", 1600, 900)
    pres.Close()


def doc(title):
    d = Document()
    st = d.styles["Normal"]
    st.font.name, st.font.size = "Calibri", Pt(11.5)
    cp = d.core_properties                     # riêng tư §15.5d
    cp.author = cp.last_modified_by = ""       # không tên / công ty trong metadata (Andy #1405)
    cp.title, cp.comments = title, ""
    return d


def para(d, runs, size=None, color=None, after=4):
    p = d.add_paragraph()
    for t, bold in runs:
        r = p.add_run(t)
        r.bold = bold
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(after)
    return p


def mono(d, text, size=9):
    """Nguyên văn prompt: chữ đơn cách, nền xám nhạt."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    p = d.add_paragraph()
    r = p.add_run(text)
    r.font.name, r.font.size = "Consolas", Pt(size)
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:fill"), "F1F3F5")
    p._p.get_or_add_pPr().append(sh)
    p.paragraph_format.space_after = Pt(6)
    return p


def prompts_section(d, level, full=True):
    """Mục 'How we asked GPT' (Andy #1359): mở / đóng / đóng + định nghĩa — nguyên văn + so sánh."""
    para(d, [("Every call sends one image plus one text question. All three styles start with the same context sentence, and all "
              "ask for coordinates on a 0–1000 scale in a fixed JSON format, so the answers can be scored automatically. They differ "
              "only in ", False), ("who decides the defect class", True), (": in an ", False), ("open question", True),
             (" GPT looks for any defect and names it itself; in a ", False), ("closed question", True),
             (" we name one class and ask GPT whether it is there — so each image needs one call per class (7 classes = 7 calls).", False)])
    if full:
        t = d.add_table(rows=1, cols=5)
        t.style = "Light Grid Accent 1"
        for c, h in enumerate(("Style", "Calls", "What we ask", "What happened (Hydro, 20 images)", "Box P / R / F1")):
            t.rows[0].cells[c].text = h
        for row in ASK_STYLES:
            cells = t.add_row().cells
            for c, v in enumerate(row):
                cells[c].text = v
        for r in t.rows:
            for c in r.cells:
                for p in c.paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(9)
        para(d, [("Precision / recall / F1 at box IoU ≥ 0.3 against expert labels (EXP-037 §4.2). The same open box prompt, sent on "
                  "the cable strip zoomed ×2, gives the LineVue results in finding 3 (F1 0.44).", False)], size=9, color=GREY, after=8)
    para(d, [("Context sentence (start of every prompt):", True)], after=1)
    mono(d, CONTEXT)
    para(d, [("Open question — box (used for the main results):", True)], after=1)
    mono(d, CONTEXT + " " + PROMPTS["open_box"])
    if full:
        para(d, [("Open question — point (same, but one point instead of a box):", True)], after=1)
        mono(d, CONTEXT + " " + PROMPTS["open_point"])
    para(d, [("Closed question — one class per call (example: deposit; repeated for each of the 7 classes):", True)], after=1)
    mono(d, CONTEXT + " " + PROMPTS["closed_box"].replace("{cls}", "deposit"))
    para(d, [("Closed question + definition (the class definition is appended at the end):", True)], after=1)
    mono(d, CONTEXT + " " + PROMPTS["closed_box"].replace("{cls}", "deposit")
         + PROMPTS["definition_suffix"].format(cls="deposit", definition=DEFINITIONS["deposit"]))
    if full:
        para(d, [("The 7 classes and the definitions used (Table S1 of the public CableInspect-AD dataset paper):", True)], after=1)
        for c, v in DEFINITIONS.items():
            para(d, [(f"• {c}: ", True), (v, False)], size=9, after=1)


def bullets_of(sl):
    b = sl.get("bullets") or sl.get("items") or {}
    return b.get("en", [])


# ---------------------------------------------------------------------------------------------- B kịch bản
def make_b():
    d = doc("LineVue GPT experiments — presentation script")
    d.add_heading("LineVue — GPT experiments: presentation script", level=1)
    words = sum(len(s["say"]["en"].split()) for s in S)
    para(d, [(f"Weekly project meeting · 21 Oct 2026 · deck LVL-RPT-022 {VER} (EN) · {len(S)} slides · ~{words} words · "
              f"about {round(words / 130)} minutes at ~130 words / minute (excluding Q&A).", False)], color=GREY, after=10)
    for n, s in enumerate(S, 1):
        h = para(d, [(f"Slide {n} — {s['title']['en']}", True)], size=14, color=NAVY, after=2)
        h.paragraph_format.space_before = Pt(12)
        para(d, [("Say: ", True), (s["say"]["en"], False)])
        for b, t in bullets_of(s):
            para(d, [("• " + b, True), (t, False)], after=1)
        if s.get("key"):
            para(d, [("Takeaway: ", True), (s["key"]["en"], False)], color=NAVY)
        if s.get("source"):
            para(d, [(s["source"]["en"], False)], size=9, color=GREY)
    d.add_heading("Appendix — the prompts (for questions on slides 3, 5, 6)", level=2)
    prompts_section(d, 2, full=False)
    out = HERE / f"LVL-RPT-022_KICH_BAN_THUYET_TRINH_{VER}_EN.docx"
    d.save(out)
    print("->", out)


# ---------------------------------------------------------------------------------------------- C báo cáo gửi James
FINDINGS = [(3, 4), (5, 6, 7), (8, 9, 10), (11, 12)]   # số slide (1-based) của từng điểm chính + hình đi kèm
WHAT_WE_DID = [
    ("EXP-037 (19 Oct) — ", "GPT on 20 Hydro images with expert labels and on 50 LineVue images: open question vs one class per call, "
                            "box vs point; every GPT output turned into a mask by the same SAM 3. 750 calls, ~5 USD."),
    ("EXP-038 (19–20 Oct) — ", "built a LineVue answer key (gold v1: 50 images, 188 located defects, verified in 2 CVAT rounds) and "
                               "re-scored every source on it; added a run with GPT on the cable strip zoomed ×2 (50 calls, ~0.30 USD)."),
    ("EXP-041, GPT part (20–21 Oct) — ", "GPT on the same 150 small tiles as the local Qwen model (~0.77 USD).")]


def pic(d, n, width=6.3):
    d.add_picture(str(FIG / f"w_slide_en_{n}.png"), width=Inches(width))


def make_c():
    d = doc("LineVue GPT experiments — progress report")
    d.add_heading("LineVue — GPT experiments: progress report", level=0)
    para(d, [("21 Oct 2026 · companion to the weekly meeting deck", False)], color=GREY, after=12)

    d.add_heading("1. Summary", level=1)
    for k, (_, txt) in enumerate(S[1]["cards"], 1):
        h1, h2 = txt["en"]
        para(d, [(f"{k}. {h1}. ", True), (h2, False)])
    para(d, [("Takeaway: ", True), (S[1]["key"]["en"], False)], color=NAVY, after=10)

    d.add_heading("2. What we did", level=1)
    for b, t in WHAT_WE_DID:
        para(d, [("• " + b, True), (t, False)])
    para(d, [("All numbers are read from the experiment result files; precision / recall / F1 are defect-level at box IoU ≥ 0.3 "
              "unless stated otherwise.", False)], color=GREY, after=10)

    d.add_heading("2b. How we asked GPT — open vs closed questions", level=1)
    prompts_section(d, 1)

    d.add_heading("3. Key findings", level=1)
    for grp in FINDINGS:
        head = S[grp[0] - 1]
        d.add_heading(head["title"]["en"], level=2)
        for n in grp:
            s = S[n - 1]
            if n != grp[0]:
                para(d, [(s["title"]["en"], True)], color=NAVY)
            pic(d, n)
            para(d, [(s["say"]["en"], False)])
            for b, t in bullets_of(s):
                para(d, [("• " + b, True), (t, False)], after=1)
            para(d, [("Takeaway: ", True), (s["key"]["en"], False)], color=NAVY, after=10)

    for sec, n in (("4. Obstacles", 13),):
        s = S[n - 1]
        d.add_heading(sec, level=1)
        pic(d, n)
        para(d, [(s["say"]["en"], False)])
        for b, t in bullets_of(s):
            para(d, [("• " + b, True), (t, False)], after=1)
        para(d, [("Takeaway: ", True), (s["key"]["en"], False)], color=NAVY, after=10)

    d.add_heading("5. Plan and questions for James", level=1)
    for k, (h1, h2) in enumerate(S[13]["steps"]["en"], 1):
        para(d, [(f"{k}. {h1}: ", True), (h2, False)])
    para(d, [("The LineVue labelling pipeline itself will be presented in detail next week.", False)], color=GREY, after=10)

    d.add_heading("Appendix — sources", level=1)
    for n, s in enumerate(S, 1):
        if s.get("source"):
            para(d, [(f"Slide {n}: ", True), (s["source"]["en"].replace("Source: ", "").replace("Figure: ", ""), False)], size=9, after=1)
    out = HERE / f"LVL-RPT-022_BAO_CAO_TIEN_DO_{VER}_EN.docx"
    d.save(out)
    print("->", out)


# ---------------------------------------------------------------------------------------------- D notebook Colab
PROMPT_CONTEXT, PROMPT_BOX = CONTEXT, PROMPTS["open_box"]

CELLS = [
    ("markdown", "---\n# Part B — Try GPT on your own images (optional)\n\n"
                 "Independent of Part A. Use it to check GPT on any cable image you choose: GPT is asked the **open question** with "
                 "**boxes** (finding 1) and, if you give the cable strip, it sees only the **strip zoomed ×2** (finding 3). The result is "
                 "drawn on each of your images.\n\n"
                 "**Steps**\n"
                 "1. Set `RUN_GPT = True` in the next code cell (it is `False` so that *Run all* on Part A never stops here).\n"
                 "2. Put your images in `IMAGE_DIR` (Colab Files panel, Google Drive, or the upload button that appears when the folder "
                 "is empty).\n"
                 "3. *Optional* `CROPS_CSV` — one row per image `image,x1,y1,x2,y2` = the cable strip in pixels. Without it the full "
                 "image is sent (expect fewer defects found — finding 3).\n"
                 "4. *Optional* `GOLD_JSON` — `{\"<image>\": [[x, y, w, h], ...]}` your own answer-key boxes. With it the notebook also "
                 "scores precision / recall / F1 (box IoU ≥ 0.3).\n"
                 "5. Run the cells below and type your OpenAI API key when asked. It is used only in this session and never stored. "
                 "Each image is one API call (billed to your key).\n"),
    ("code", "!pip -q install openai pillow numpy scipy"),
    ("code", "import base64, csv, glob, io, json, os, getpass\n"
             "import numpy as np\n"
             "import matplotlib.pyplot as plt\n"
             "from PIL import Image, ImageDraw\n"
             "from scipy.optimize import linear_sum_assignment\n\n"
             "RUN_GPT = False                    # <- set True to call GPT on your images\n\n"
             "# Google Drive (optional): uncomment the next 2 lines and point the paths to /content/drive/MyDrive/<folder>/...\n"
             "# from google.colab import drive\n"
             "# drive.mount('/content/drive')\n"
             "IMAGE_DIR = '/content/images'      # your images (.jpg / .png)\n"
             "CROPS_CSV = '/content/crops.csv'   # optional — cable strip per image\n"
             "GOLD_JSON = '/content/gold.json'   # optional — your answer-key boxes\n"
             "MODEL = 'gpt-6.1-sol'              # model used in the meeting results; any vision model your key can use\n"
             "ZOOM = 2\n"
             "IOU_MATCH = 0.3\n\n"
             "client = None\n"
             "if RUN_GPT:\n"
             "    from openai import OpenAI\n"
             "    os.environ['OPENAI_API_KEY'] = getpass.getpass('OpenAI API key: ')\n"
             "    client = OpenAI()\n"
             "else:\n"
             "    print('Part B skipped: set RUN_GPT = True above to try GPT on your own images.')"),
    ("markdown", "## The prompts: open vs closed question\n\n"
                 "Every call sends one image + one text question. All prompts start with the same **context** sentence and ask for "
                 "coordinates on a **0–1000 scale** in a fixed JSON format.\n\n"
                 "- **Open question** (used here): 1 call per image — GPT finds any defect and names it itself.\n"
                 "- **Closed question**: 1 call per class (7 classes = 7 calls per image) — we name one class, GPT boxes every "
                 "instance or returns `[]`.\n"
                 "- **Closed + definition**: same, with the class definition appended.\n\n"
                 "On 20 Hydro images with expert labels (box IoU ≥ 0.3): open P 0.92 / R 0.55 / **F1 0.69**; closed P 0.13 / R 0.55 / "
                 "**F1 0.20**; closed + definition P 0.12 / R 0.65 / **F1 0.20**. Closed questions make GPT say \"yes\" too often — "
                 "it boxed something in 61 of 121 calls about a class that was not in the image."),
    ("code", f"CONTEXT = {PROMPT_CONTEXT!r}\n"
             f"PROMPT = CONTEXT + ' ' + {PROMPT_BOX!r}   # OPEN question (box) — used below\n\n"
             "# CLOSED question, for comparison only (one call per class; not used below)\n"
             f"CLOSED = CONTEXT + ' ' + {PROMPTS['closed_box']!r}\n"
             f"DEFINITION_SUFFIX = {PROMPTS['definition_suffix']!r}\n"
             f"DEFINITIONS = {json.dumps(DEFINITIONS, indent=4)}\n\n\n"
             "def closed_prompt(cls, with_definition=False):\n"
             "    p = CLOSED.replace('{cls}', cls)\n"
             "    return p + DEFINITION_SUFFIX.format(cls=cls, definition=DEFINITIONS[cls]) if with_definition else p\n\n\n"
             "print('OPEN:', PROMPT)\n"
             "print('CLOSED (deposit, + definition):', closed_prompt('deposit', True))"),
    ("code", "def ask_gpt(img):\n"
             "    \"\"\"Open question, boxes, high image detail. Returns the raw text answer.\"\"\"\n"
             "    buf = io.BytesIO(); img.save(buf, 'JPEG', quality=95)\n"
             "    b64 = base64.b64encode(buf.getvalue()).decode()\n"
             "    r = client.chat.completions.create(model=MODEL, max_completion_tokens=1024, messages=[{'role': 'user', 'content': [\n"
             "        {'type': 'text', 'text': PROMPT},\n"
             "        {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{b64}', 'detail': 'high'}}]}])\n"
             "    return r.choices[0].message.content\n\n\n"
             "def parse_items(raw, W, H):\n"
             "    \"\"\"JSON list with bbox_2d on a 0-1000 scale -> [([x, y, w, h], name)] in pixels of an image W x H.\"\"\"\n"
             "    s, e = raw.find('['), raw.rfind(']') + 1\n"
             "    try:\n"
             "        items = json.loads(raw[s:e]) if 0 <= s < e else []\n"
             "    except json.JSONDecodeError:\n"
             "        return []\n"
             "    out = []\n"
             "    for it in items if isinstance(items, list) else []:\n"
             "        b = it.get('bbox_2d') if isinstance(it, dict) else None\n"
             "        if isinstance(b, list) and len(b) == 4:\n"
             "            x1, x2 = sorted((max(0, b[0] * W / 1000), min(W, b[2] * W / 1000)))\n"
             "            y1, y2 = sorted((max(0, b[1] * H / 1000), min(H, b[3] * H / 1000)))\n"
             "            if x2 - x1 >= 1 and y2 - y1 >= 1:\n"
             "                out.append(([x1, y1, x2 - x1, y2 - y1], str(it.get('label', ''))))\n"
             "    return out\n\n\n"
             "def parse_boxes(raw, W, H):\n"
             "    return [b for b, _ in parse_items(raw, W, H)]\n\n\n"
             "def detect(path, crop=None):\n"
             "    \"\"\"Ask GPT on the cable strip zoomed x2 (crop = [x1, y1, x2, y2]) or on the full image (crop None).\n"
             "    Returns boxes [x, y, w, h] in full-image pixels, names, raw answer.\"\"\"\n"
             "    im = Image.open(path).convert('RGB')\n"
             "    x1, y1, x2, y2 = crop or (0, 0, im.width, im.height)\n"
             "    part = im.crop((x1, y1, x2, y2))\n"
             "    cw, ch = part.size\n"
             "    raw = ask_gpt(part.resize((cw * ZOOM, ch * ZOOM), Image.LANCZOS) if crop else part)\n"
             "    # 0-1000 coordinates are relative, so they map straight onto the un-zoomed strip\n"
             "    items = parse_items(raw, cw, ch)\n"
             "    return [[b[0] + x1, b[1] + y1, b[2], b[3]] for b, _ in items], [n for _, n in items], raw\n\n\n"
             "def detect_on_strip(path, crop):\n"
             "    boxes, _, raw = detect(path, crop)\n"
             "    return boxes, raw\n\n\n"
             "def show(path, boxes, names, gold=(), crop=None):\n"
             "    \"\"\"Draw GPT boxes (orange, with names), your answer key (green) and the strip (dashed blue) on the image.\"\"\"\n"
             "    im = Image.open(path).convert('RGB')\n"
             "    d = ImageDraw.Draw(im)\n"
             "    lw = max(2, im.width // 400)\n"
             "    if crop:\n"
             "        d.rectangle(crop, outline=(42, 120, 214), width=lw)\n"
             "    for x, y, w, h in gold:\n"
             "        d.rectangle([x, y, x + w, y + h], outline=(27, 175, 122), width=lw)\n"
             "    for (x, y, w, h), n in zip(boxes, names):\n"
             "        d.rectangle([x, y, x + w, y + h], outline=(235, 104, 52), width=lw)\n"
             "        d.text((x + 3, max(0, y - 14)), n, fill=(235, 104, 52))\n"
             "    plt.figure(figsize=(10, 6)); plt.imshow(im); plt.axis('off')\n"
             "    plt.title(f'{os.path.basename(path)}: {len(boxes)} GPT boxes' + (f' · {len(gold)} answer-key boxes' if gold else ''))\n"
             "    plt.show()"),
    ("code", "def iou(a, b):\n"
             "    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]\n"
             "    iw = max(0, min(ax2, bx2) - max(a[0], b[0])); ih = max(0, min(ay2, by2) - max(a[1], b[1]))\n"
             "    inter = iw * ih\n"
             "    return inter / (a[2] * a[3] + b[2] * b[3] - inter) if inter else 0.0\n\n\n"
             "def match(pred, gold, thr=IOU_MATCH):\n"
             "    \"\"\"One-to-one matching (Hungarian on IoU); a hit needs IoU >= thr.\"\"\"\n"
             "    if not pred or not gold:\n"
             "        return 0\n"
             "    M = np.array([[iou(p, g) for g in gold] for p in pred])\n"
             "    r, c = linear_sum_assignment(-M)\n"
             "    return int(sum(M[i, j] >= thr for i, j in zip(r, c)))"),
    ("code", "if not RUN_GPT:\n"
             "    print('Part B skipped (RUN_GPT = False).')\n"
             "else:\n"
             "    os.makedirs(IMAGE_DIR, exist_ok=True)\n"
             "    paths = sorted(p for ext in ('*.jpg', '*.jpeg', '*.png') for p in glob.glob(os.path.join(IMAGE_DIR, ext)))\n"
             "    if not paths:\n"
             "        try:\n"
             "            from google.colab import files\n"
             "            for name, data in files.upload().items():\n"
             "                open(os.path.join(IMAGE_DIR, name), 'wb').write(data)\n"
             "            paths = sorted(p for ext in ('*.jpg', '*.jpeg', '*.png') for p in glob.glob(os.path.join(IMAGE_DIR, ext)))\n"
             "        except ImportError:\n"
             "            pass\n"
             "    crops = ({r['image']: [int(float(r[k])) for k in ('x1', 'y1', 'x2', 'y2')] for r in csv.DictReader(open(CROPS_CSV))}\n"
             "             if os.path.exists(CROPS_CSV) else {})\n"
             "    gold = json.load(open(GOLD_JSON)) if os.path.exists(GOLD_JSON) else {}\n"
             "    print(f'{len(paths)} images · cable strip given for {sum(os.path.basename(p) in crops for p in paths)} · '\n"
             "          f'answer key for {sum(os.path.basename(p) in gold for p in paths)}')\n"
             "    tp = fp = fn = 0\n"
             "    results = {}\n"
             "    for path in paths:\n"
             "        name = os.path.basename(path)\n"
             "        boxes, names, raw = detect(path, crops.get(name))\n"
             "        results[name] = {'boxes': boxes, 'names': names, 'raw': raw}\n"
             "        g = gold.get(name)\n"
             "        show(path, boxes, names, g or (), crops.get(name))\n"
             "        for b, n in zip(boxes, names):\n"
             "            print(f'   {n:30s} box [x, y, w, h] = {[round(v) for v in b]}')\n"
             "        if g is not None:\n"
             "            h = match(boxes, g)\n"
             "            tp, fp, fn = tp + h, fp + len(boxes) - h, fn + len(g) - h\n"
             "            print(f'   {h} / {len(g)} answer-key defects hit')\n"
             "    if tp + fp + fn:\n"
             "        P = tp / (tp + fp) if tp + fp else 0.0\n"
             "        R = tp / (tp + fn) if tp + fn else 0.0\n"
             "        F1 = 2 * P * R / (P + R) if P + R else 0.0\n"
             "        print(f'Scored images: TP {tp}  FP {fp}  FN {fn}  ->  precision {P:.2f}  recall {R:.2f}  F1 {F1:.2f}')\n"
             "    json.dump(results, open('gpt_results.json', 'w'), indent=1)\n"
             "    print('All answers saved to gpt_results.json')"),
    ("markdown", "**Reference (21 Oct meeting, LineVue gold v1, 50 images, 188 defects):** cable strip ×2 → precision 0.77, "
                 "recall 0.31, F1 0.44 (58 / 188 defects); full frame → precision 0.74, recall 0.15, F1 0.26. "
                 "GPT answers vary slightly between runs, so expect small differences."),
]


def fig_b64(name, max_w=1400):
    """Hình ví dụ (ảnh chụp thật, dựng sẵn từ thí nghiệm) -> JPEG base64."""
    import base64
    import io

    from PIL import Image
    im = Image.open(FIG / name).convert("RGB")
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def analysis_blocks():
    """notebook_analysis.py -> {tên khối: mã nguồn} (mỗi khối '# %% <tên>' = một ô code)."""
    import re
    src = (HERE / "notebook_analysis.py").read_text(encoding="utf-8")
    return {name.strip(): body.strip("\n") for name, _, body in
            (b.partition("\n") for b in re.split(r"^# %% ", src, flags=re.M)[1:])}


def part_a():
    """Phần A (Andy #1364): biểu đồ do CODE trong notebook vẽ từ kết quả nhúng (không còn dán ảnh slide). Ảnh chụp ví dụ
    (cần ảnh gốc — Andy #1362 không đưa dataset) giữ dạng hình dựng sẵn, ghi rõ."""
    import base64
    import gzip
    A_ = analysis_blocks()
    data = base64.b64encode(gzip.compress((HERE / "weekly_bundle.json").read_bytes(), 9)).decode()
    cells = []
    md = lambda t: cells.append(("markdown", t))                               # noqa: E731
    code = lambda t, title=None: cells.append(("code", t, title))              # noqa: E731
    photo = lambda name, title: cells.append(("photo", name, title))          # noqa: E731

    def slide_text(s):
        t = s["say"]["en"] + "\n\n"
        for b, x in (s.get("bullets") or s.get("items") or {}).get("en", []):
            t += f"- **{b.strip()}** {x}\n"
        if s.get("key"):
            t += f"\n> **Takeaway:** {s['key']['en']}\n"
        return t

    md("# LineVue — what GPT can and cannot do for defect labelling\n"
       "**Weekly project meeting · 21 Oct 2026**\n\n"   # bỏ "Andy Phan, Maple Leaf Group" khỏi notebook (Andy #1404)
       "**Part A — results.** Every chart below is drawn by the code cell above it, from the saved model outputs and answer keys "
       "embedded in this notebook (no images, no API calls). It has already been run, so the charts are visible as soon as you "
       "open it; **Runtime → Run all** reproduces every number.  \n"
       "**Part B — optional.** The code that calls GPT on the cable strip (needs an API key and the images).")
    md("### Data\n- **Hydro** — 20 frames with expert labels (20 defects, 8 with masks): GPT answers for each question style, "
       "Qwen 4B answers, SAM 3 masks.\n- **LineVue gold v1** — 50 images, 188 located defects, verified in 2 CVAT review rounds; "
       "customer good / anomaly tags; GPT and Qwen boxes.\n\nBoxes are `[x, y, w, h]` in pixels, masks are COCO RLE. "
       "Scoring: one-to-one (Hungarian) matching on box IoU ≥ 0.3 → precision, recall, F1 at defect level.")
    code("import base64, gzip, json\n"
         f"DATA_B64 = {data!r}\n"
         "DATA = json.loads(gzip.decompress(base64.b64decode(DATA_B64)))\n"
         "print(DATA['about'])", "Embedded results (model outputs + answer keys, ~60 KB)")
    code(A_["setup"], "Scoring functions")
    md("## Summary\n\n" + slide_text(S[1]))
    rows = "| Style | Calls | What we ask | What happened (Hydro, 20 images) | Box P / R / F1 |\n|---|---|---|---|---|\n"
    rows += "".join("| " + " | ".join(r) + " |\n" for r in ASK_STYLES)
    md("## How we asked GPT — open vs closed questions\n\nEvery call sends one image plus one text question. In an **open question** "
       "GPT looks for any defect and names it itself (1 call per image). In a **closed question** we name one class and ask GPT to box "
       "every instance of it (7 classes = 7 calls per image). The exact prompts are in Part B.\n\n" + rows)
    plan = [("finding1", 3, [(4, "w_gpt_vs_qwen_en.jpg")]),
            ("finding2", 5, [(6, "w_per_class_en.jpg"), (7, "w_colab_g012_en.jpg")]),
            ("finding3", 8, [(9, "w_crop_input_en.jpg")]), ("tiles", 10, []), ("finding4", 11, [(12, "w_misses_en.jpg")]),
            ("obstacles", 13, [])]
    for block, n, photos in plan:
        s = S[n - 1]
        md(("### " if block == "tiles" else "## ") + s["title"]["en"] + "\n\n" + slide_text(s))
        code(A_[block], f"Compute + chart — {s['title']['en']}")
        for m, name in photos:
            md(f"### {S[m - 1]['title']['en']}\n\n*Example images (photographs from the experiment, pre-rendered — they need the original "
               f"images, which are not included).* {S[m - 1]['sub']['en']}.")
            photo(name, f"Example images — {S[m - 1]['title']['en']}")
            md(slide_text(S[m - 1]))
    plan_txt = "".join(f"{k}. **{h1}** — {h2}\n" for k, (h1, h2) in enumerate(S[13]["steps"]["en"], 1))
    md("## Plan\n\n" + plan_txt + f"\n> **Takeaway:** {S[13]['key']['en']}\n")
    return cells


def run_cells(nb_cells):
    """Chạy sẵn các ô code Phần A (cùng một namespace), lưu stdout + biểu đồ matplotlib làm output của ô."""
    import base64
    import contextlib
    import io

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ns, n = {}, 0
    for c in nb_cells:
        if c["cell_type"] != "code" or not c["metadata"].get("run"):
            continue
        figs = []

        def show(*_a, **_k):
            buf = io.BytesIO()
            plt.gcf().savefig(buf, format="png", bbox_inches="tight")
            plt.close("all")
            figs.append(base64.b64encode(buf.getvalue()).decode())
        out = io.StringIO()
        plt.show = show
        with contextlib.redirect_stdout(out):
            exec(compile("".join(c["source"]), "cell", "exec"), ns)
            plt.show = show
        n += 1
        c["execution_count"] = n
        if out.getvalue():
            c["outputs"].append({"output_type": "stream", "name": "stdout", "text": out.getvalue().splitlines(keepends=True)})
        for f in figs:
            c["outputs"].append({"output_type": "display_data", "metadata": {}, "data": {"image/png": f, "text/plain": ["<Figure>"]}})
        del c["metadata"]["run"]
    return ns


PART_B_INTRO = (
    "---\n# Part B — demo: try each finding on your own images (optional)\n\n"
    "Part A shows the measured results. Part B lets you **reproduce each finding on any cable image you choose** — one code cell, "
    "with a form on the right:\n\n"
    "| Form field | Values | Shows finding |\n|---|---|---|\n"
    "| `QUESTION` | open · closed · closed + definition | 2 — open question finds *where*; closed questions give one region several classes |\n"
    "| `MARK` | box · point | 1 — a box marks the defect, a point does not (with SAM 3: the point floods the cable) |\n"
    "| `INPUT` | full frame · cable strip x2 · small tiles | 3 — the zoomed cable strip finds more; small tiles add wrong boxes "
    "(demo tiles = the strip cut into 3 equal parts, same open question; the meeting test used the local model's tiles and question) |\n"
    "| `COMPARE_BY` | none · question · mark · question + mark · input · 6 key set-ups | names the field that is run with "
    "**all its values, side by side** on the same images — that field on the form is then ignored (the cell prints it). "
    "*question* = open · closed · closed + definition · *mark* = box · point · *question + mark* = both (6 columns) · "
    "*input* = full frame · strip x2 · tiles · *6 key set-ups* = the meeting's 6 set-ups · *none* = only the set-up on the form. "
    "Column 1 is always the original image; every run is also added to a **session table** |\n"
    "| `SAVE_TO_DRIVE` | tick (+ `DRIVE_DIR`) | saves the figures and GPT answers of each run to Google Drive, so they are kept after a reload |\n"
    "| `MY_QUESTION` | your own words | replaces the meeting's open question — e.g. *Find paint, stains and broken strands on the "
    "cable.* The context sentence and the answer format are added automatically; the full prompt is printed |\n"
    "| `USE_SAM3` | tick | draws SAM 3 masks from GPT boxes / points (Colab GPU + Hugging Face access to `facebook/sam3`) |\n\n"
    "**Steps**\n"
    "1. Tick **RUN_GPT** and choose the fields (it is off so that *Run all* on Part A never stops here).\n"
    "2. Cable strip (needed for *cable strip x2* / *small tiles*): either `crops.csv` in `/content` "
    "(`image,x1,y1,x2,y2` per image) or type `STRIP_X` as `x1,x2` for a vertical cable. Without it only *full frame* runs.\n"
    "3. Optional `gold.json` in `/content` — `{\"<image>\": [[x, y, w, h], ...]}` your answer-key boxes → the cell also counts "
    "hits and precision / recall / F1 (box IoU ≥ 0.3).\n"
    "4. Run the cell, type your OpenAI API key and press Enter (you will see *✓ API key set*), then choose your images.\n\n"
    "Cost: each API call is billed to your key — one call per image for an open question, 7 for a closed question "
    "(one per class), ×3 for small tiles. Per image with COMPARE_BY: question ≈ 15 calls, mark 2 (open) or 14 (closed), "
    "question + mark ≈ 30, input 5 (open), 6 key set-ups ≈ 20. A progress line is printed for "
    "each set-up; a call that takes more than 2 minutes stops with an error. GPT answers vary a little between runs.")


def part_b():
    """Phần B demo (Andy #1367): MỘT ô form — QUESTION / MARK / INPUT / COMPARE_BY / USE_SAM3 — từ notebook_demo.py, chèn
    nguyên văn prompt; bỏ ghi chú nội bộ ở đầu tệp (riêng tư §15.5d)."""
    src = (HERE / "notebook_demo.py").read_text(encoding="utf-8")
    lines = src.splitlines()
    first_import = next(k for k, ln in enumerate(lines) if ln.startswith("import "))
    src = "\n".join([lines[0]] + lines[first_import:])                    # giữ '#@title', bỏ dòng ghi chú nội bộ
    rep = {"__CONTEXT__": repr(CONTEXT), "__OPEN_BOX__": repr(PROMPTS["open_box"]), "__OPEN_POINT__": repr(PROMPTS["open_point"]),
           "__CLOSED__": repr(PROMPTS["closed_box"]), "__CLOSED_POINT__": repr(PROMPTS["closed_point"]),
           "__SUFFIX__": repr(PROMPTS["definition_suffix"]),
           "__DEFINITIONS__": json.dumps(DEFINITIONS, indent=4)}
    for k, v in rep.items():
        if k not in src:
            raise SystemExit(f"part_b: thiếu {k} trong notebook_demo.py")
        src = src.replace(k, v)
    for bad in ("Andy", "#13", "make_weekly", "LVL-RPT"):
        if bad in src:
            raise SystemExit(f"part_b: ô demo còn chữ nội bộ {bad!r}")
    ref = [s for k, s in CELLS if k == "markdown"][-1]
    return [("markdown", PART_B_INTRO), ("code", "!pip -q install openai pillow numpy scipy", None), ("code", src, None),
            ("markdown", ref)]


def make_d():
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"},
                       "colab": {"provenance": []}},
          "cells": []}
    items = part_a()
    n_a = len(items)                       # chỉ Phần A được chạy sẵn
    items += part_b()
    for k, item in enumerate(items):
        kind = item[0]
        cid = f"c{k:02d}"
        if kind == "photo":
            nb["cells"].append({"cell_type": "code", "id": cid, "execution_count": None,
                                "metadata": {"cellView": "form", "jupyter": {"source_hidden": True}},
                                "source": [f"#@title {item[2]} (pre-rendered, no need to run)"],
                                "outputs": [{"output_type": "display_data", "metadata": {},
                                             "data": {"image/jpeg": fig_b64(item[1]), "text/plain": ["<image>"]}}]})
        elif kind == "code":
            src, title = item[1], item[2]
            meta = {"run": True} if k < n_a else {}
            if title:
                src = f"#@title {title}\n" + src
                meta.update({"cellView": "form"} if title.startswith("Embedded") else {})
            nb["cells"].append({"cell_type": "code", "id": cid, "execution_count": None, "metadata": meta,
                                "source": src.splitlines(keepends=True), "outputs": []})
        else:
            nb["cells"].append({"cell_type": "markdown", "id": cid, "metadata": {}, "source": item[1].splitlines(keepends=True)})
    ns = run_cells(nb["cells"])
    out = HERE / f"LVL-RPT-022_CODE_{VER}.ipynb"
    out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    for cell in nb["cells"]:          # Phần B: kiểm cú pháp (không chạy — cần API key + ảnh)
        if cell["cell_type"] == "code":
            compile("".join(ln for ln in cell["source"] if not ln.startswith("!")), "cell", "exec")
    print("->", out, round(out.stat().st_size / 1e6, 2), "MB")
    return ns


export_slides()
make_b()
make_c()
make_d()
