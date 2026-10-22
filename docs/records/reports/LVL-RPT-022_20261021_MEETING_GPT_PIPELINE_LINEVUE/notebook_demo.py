#@title Part B — demo: try each finding on your own images
# LVL-RPT-022 v0.13 (Andy #1367 / #1374) — make_weekly_docs.py chèn nguyên văn prompt vào các dòng __...__ rồi đặt nguyên tệp này
# làm MỘT ô notebook. Không import code nội bộ. Cùng cách gọi GPT với thí nghiệm (prompt / model / detail high /
# max_completion_tokens 1024 / không temperature; nguyên khung = gửi nguyên byte tệp) và cùng SAM 3 (transformers).
import base64, csv, glob, io, json, os, getpass
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment

# ---------------------------------------------------------------- choices (Colab shows these as a form on the right)
RUN_GPT = False  #@param {type:"boolean"}
QUESTION = "open"  #@param ["open", "closed", "closed + definition"]
MARK = "box"  #@param ["box", "point"]
INPUT = "full frame"  #@param ["full frame", "cable strip x2", "small tiles"]
COMPARE_BY = "none"  #@param ["none", "question", "mark", "question + mark", "input", "6 key set-ups"]
MY_QUESTION = ""  #@param {type:"string"}
STRIP_X = ""  #@param {type:"string"}
USE_SAM3 = False  #@param {type:"boolean"}
SAVE_TO_DRIVE = False  #@param {type:"boolean"}
DRIVE_DIR = "gpt_cable_demo"  #@param {type:"string"}
# MY_QUESTION: your own open question in plain words (e.g. "Find paint, stains and broken strands on the cable.") —
#   used instead of the meeting's open question; the context sentence (start) and the answer format (end) are added for you
# STRIP_X: optional "x1,x2" = left / right edge of a vertical cable, used for every image that has no row in crops.csv
# COMPARE_BY: which field is run with ALL its values, side by side on the same images (that field above is then ignored):
#   question = open · closed · closed + definition (15 calls / image) · mark = box · point (2 open / 14 closed)
#   question + mark = 3 questions × box / point (30) · input = full frame · strip x2 · tiles (5 open)
#   6 key set-ups = the 6 set-ups of the meeting (20) · none = only the set-up chosen above
#   Every run is added to a session table, so you can also compare runs made one after another.
# SAVE_TO_DRIVE: also saves figures + answers to Google Drive / DRIVE_DIR / <date_time> (kept after reload)
# USE_SAM3: draws SAM 3 masks from GPT boxes / points (needs a Colab GPU + a Hugging Face token with access to facebook/sam3)

IMAGE_DIR = '/content/images'      # your images (.jpg / .png)
CROPS_CSV = '/content/crops.csv'   # optional — cable strip per image: image,x1,y1,x2,y2
GOLD_JSON = '/content/gold.json'   # optional — your answer-key boxes: {"<image>": [[x, y, w, h], ...]}
MODEL = 'gpt-6.1-sol'              # model used in the meeting results; any vision model your key can use
SAM3_MODEL = 'facebook/sam3'
ZOOM, N_TILES, IOU_MATCH = 2, 3, 0.3

# ---------------------------------------------------------------- prompts (verbatim from the experiments)
CONTEXT = __CONTEXT__
OPEN_BOX = CONTEXT + ' ' + __OPEN_BOX__
OPEN_POINT = CONTEXT + ' ' + __OPEN_POINT__
CLOSED = CONTEXT + ' ' + __CLOSED__
CLOSED_POINT = CONTEXT + ' ' + __CLOSED_POINT__
DEFINITION_SUFFIX = __SUFFIX__
DEFINITIONS = __DEFINITIONS__


FORMAT_BOX = OPEN_BOX[OPEN_BOX.index('For each defect'):]       # answer format: one box + name, 0-1000, JSON list
FORMAT_POINT = OPEN_POINT[OPEN_POINT.index('For each defect'):]


def prompt_for(question, mark, cls=None):
    if question == "open":
        if MY_QUESTION.strip():                                   # your own question + the same context and format
            q = MY_QUESTION.strip()
            return CONTEXT + ' ' + (q if q.endswith(('.', '?', '!')) else q + '.') + ' ' + (FORMAT_BOX if mark == "box" else FORMAT_POINT)
        return OPEN_BOX if mark == "box" else OPEN_POINT
    p = (CLOSED if mark == "box" else CLOSED_POINT).replace('{cls}', cls)
    return p + DEFINITION_SUFFIX.format(cls=cls, definition=DEFINITIONS[cls]) if question == "closed + definition" else p


# ---------------------------------------------------------------- GPT call + parsing
client = globals().get('client')        # kept between runs: the key is asked only once per Colab session


def ask_gpt(img_or_bytes, text):
    """One call. img_or_bytes = original file bytes (sent as-is) or a PIL image (JPEG 95)."""
    if isinstance(img_or_bytes, (bytes, bytearray)):
        data, mime = bytes(img_or_bytes), 'image/png' if img_or_bytes[:4] == b'\x89PNG' else 'image/jpeg'
    else:
        buf = io.BytesIO(); img_or_bytes.save(buf, 'JPEG', quality=95)
        data, mime = buf.getvalue(), 'image/jpeg'
    b64 = base64.b64encode(data).decode()
    r = client.chat.completions.create(model=MODEL, max_completion_tokens=1024, messages=[{'role': 'user', 'content': [
        {'type': 'text', 'text': text},
        {'type': 'image_url', 'image_url': {'url': f'data:{mime};base64,{b64}', 'detail': 'high'}}]}])
    return r.choices[0].message.content


def parse(raw, W, H):
    """JSON list on a 0-1000 scale -> [{'box': [x, y, w, h] | None, 'point': [x, y] | None, 'name': str}] in pixels of W x H."""
    s, e = raw.find('['), raw.rfind(']') + 1
    try:
        items = json.loads(raw[s:e]) if 0 <= s < e else []
    except json.JSONDecodeError:
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        d = {'box': None, 'point': None, 'name': str(it.get('label', ''))}
        b, p = it.get('bbox_2d'), it.get('point_2d')
        if isinstance(b, list) and len(b) == 4:
            x1, x2 = sorted((max(0, b[0] * W / 1000), min(W, b[2] * W / 1000)))
            y1, y2 = sorted((max(0, b[1] * H / 1000), min(H, b[3] * H / 1000)))
            if x2 - x1 >= 1 and y2 - y1 >= 1:
                d['box'] = [x1, y1, x2 - x1, y2 - y1]
        if isinstance(p, list) and len(p) == 2:
            d['point'] = [min(W - 1, max(0, p[0] * W / 1000)), min(H - 1, max(0, p[1] * H / 1000))]
        if d['box'] or d['point']:
            out.append(d)
    return out


def regions_of(path, crop, inp):
    """Image regions sent to GPT: [(x0, y0, x1, y1, zoom)] in full-image pixels."""
    im = Image.open(path)
    if inp == "full frame" or not crop:
        return [(0, 0, im.width, im.height, 1)]
    x1, y1, x2, y2 = crop
    if inp == "cable strip x2":
        return [(x1, y1, x2, y2, ZOOM)]
    vertical = (y2 - y1) >= (x2 - x1)                 # small tiles: cut the strip along the cable
    L = (y2 - y1) if vertical else (x2 - x1)
    cuts = [round(L * k / N_TILES) for k in range(N_TILES + 1)]
    return [(x1, y1 + cuts[k], x2, y1 + cuts[k + 1], ZOOM) if vertical else (x1 + cuts[k], y1, x1 + cuts[k + 1], y2, ZOOM)
            for k in range(N_TILES)]


def run_setup(path, crop, question, mark, inp):
    """One set-up on one image -> detections in full-image pixels (+ 'cls' for closed questions), number of calls."""
    im = Image.open(path).convert('RGB')
    classes = [None] if question == "open" else list(DEFINITIONS)
    dets, calls = [], 0
    for x0, y0, x1, y1, z in regions_of(path, crop, inp):
        part = im.crop((x0, y0, x1, y1))
        w, h = part.size
        send = open(path, 'rb').read() if (x0, y0, x1, y1, z) == (0, 0, im.width, im.height, 1) else \
            part.resize((w * z, h * z), Image.LANCZOS)
        for cls in classes:
            raw = ask_gpt(send, prompt_for(question, mark, cls))
            calls += 1
            for d in parse(raw, w, h):                  # 0-1000 is relative -> maps straight onto the un-zoomed part
                d['box'] = [d['box'][0] + x0, d['box'][1] + y0, d['box'][2], d['box'][3]] if d['box'] else None
                d['point'] = [d['point'][0] + x0, d['point'][1] + y0] if d['point'] else None
                d['cls'] = cls
                dets.append(d)
    return dets, calls


# ---------------------------------------------------------------- scoring
def iou(a, b):
    iw = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]); ih = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return 0.0 if iw <= 0 or ih <= 0 else iw * ih / (a[2] * a[3] + b[2] * b[3] - iw * ih)


def match(pred, gold, thr=IOU_MATCH):
    if not pred or not gold:
        return 0
    M = np.array([[iou(p, g) for g in gold] for p in pred])
    r, c = linear_sum_assignment(-M)
    return int(sum(M[i, j] >= thr for i, j in zip(r, c)))


def mask_box(m):
    ys, xs = np.nonzero(m)
    return [float(xs.min()), float(ys.min()), float(xs.max() - xs.min() + 1), float(ys.max() - ys.min() + 1)] if len(xs) else None


def multi_class_regions(dets, thr=0.5, radius=40):
    """Closed questions: group the answers of different classes that point at the same place -> (regions, regions with 2+
    classes). Two boxes are the same place when IoU >= thr; two points when closer than `radius` px; a point and a box when
    the point lies inside the box."""
    P = [d for d in dets if d['box'] or d['point']]
    parent = list(range(len(P)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i

    def same(a, b):
        if a['box'] and b['box']:
            return iou(a['box'], b['box']) >= thr
        if a['point'] and b['point']:
            return (a['point'][0] - b['point'][0]) ** 2 + (a['point'][1] - b['point'][1]) ** 2 <= radius ** 2
        bx, pt = (a['box'], b['point']) if a['box'] else (b['box'], a['point'])
        return bx[0] <= pt[0] <= bx[0] + bx[2] and bx[1] <= pt[1] <= bx[1] + bx[3]
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            if same(P[i], P[j]):
                parent[root(i)] = root(j)
    groups = {}
    for i, d in enumerate(P):
        groups.setdefault(root(i), set()).add(d['cls'])
    return len(groups), sum(len(v) >= 2 for v in groups.values())


# ---------------------------------------------------------------- optional SAM 3 (box / point -> mask)
sam = globals().get('sam')              # SAM 3 is loaded only once per Colab session


def load_sam3():
    import torch
    from transformers import Sam3TrackerModel, Sam3TrackerProcessor
    dev = 'cuda' if torch.cuda.is_available() else 'cpu'
    dt = torch.float16 if dev == 'cuda' else torch.float32
    return {'torch': torch, 'dev': dev, 'dt': dt, 'proc': Sam3TrackerProcessor.from_pretrained(SAM3_MODEL),
            'model': Sam3TrackerModel.from_pretrained(SAM3_MODEL, dtype=dt).to(dev).eval()}


def sam3_masks(path, dets):
    """One mask per detection: from the box (1 mask) or from the point (best of the multi-mask outputs)."""
    if sam is None or not dets:
        return [None] * len(dets)
    torch, proc, model = sam['torch'], sam['proc'], sam['model']
    im = Image.open(path).convert('RGB')
    pv = proc(images=im, return_tensors='pt')
    with torch.no_grad():
        emb = model.get_image_embeddings(pv['pixel_values'].to(sam['dev'], sam['dt']))
    orig = pv['original_sizes'].tolist()
    out = []
    for d in dets:
        if d['box']:
            x, y, w, h = d['box']
            inp = proc(input_boxes=[[[x, y, x + w, y + h]]], original_sizes=orig, return_tensors='pt')
            kw = {'input_boxes': inp['input_boxes'].to(sam['dev'], sam['dt']), 'multimask_output': False}
        else:
            inp = proc(input_points=[[[d['point']]]], input_labels=[[[1]]], original_sizes=orig, return_tensors='pt')
            kw = {'input_points': inp['input_points'].to(sam['dev'], sam['dt']), 'input_labels': inp['input_labels'].to(sam['dev']),
                  'multimask_output': True}
        with torch.no_grad():
            o = model(image_embeddings=emb, **kw)
        m = proc.post_process_masks(o.pred_masks.float().cpu(), orig, mask_threshold=0.0, binarize=True)[0][0]
        k = int(o.iou_scores[0, 0].float().cpu().argmax()) if not d['box'] else 0
        out.append(m[k].numpy().astype(bool))
    return out


# ---------------------------------------------------------------- drawing
COLORS = [(235, 104, 52), (42, 120, 214), (27, 175, 122), (98, 80, 214), (214, 62, 140), (200, 160, 0), (0, 160, 170)]


def _font(size):
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size=size)          # Pillow >= 10.1 (Colab)
    except TypeError:
        return ImageFont.load_default()


def draw(path, dets, masks, gold, view, ax, title):
    """Answer key (green), GPT boxes / points with their names, SAM 3 masks (purple); shown inside `view` (x1, y1, x2, y2)."""
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    for m in masks:
        if m is not None:
            a[m] = a[m] * 0.4 + np.array([160, 60, 230]) * 0.6          # purple = SAM 3 mask
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    vx1, vy1, vx2, vy2 = view
    lw = max(2, round((vx2 - vx1) / 250))
    font = _font(max(12, round((vx2 - vx1) / 22)))
    for x, y, w, h in gold or ():
        d.rectangle([x, y, x + w, y + h], outline=(27, 175, 122), width=lw)
    names = sorted({str(t['cls']) for t in dets})
    used = []                                          # stack the names of answers at the same place
    for t in dets:
        c = COLORS[names.index(str(t['cls'])) % len(COLORS)] if t['cls'] else COLORS[0]
        if t['box']:
            x, y, w, h = t['box']
            d.rectangle([x, y, x + w, y + h], outline=c, width=lw)
            tx, ty, by = x, y, y + h
        else:
            x, y = t['point']
            r = 4 * lw
            d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=lw)
            tx, ty, by = x + r, y - r, y + r
        n = sum(abs(ux - tx) < 60 and abs(uy - ty) < 60 for ux, uy in used)   # names already placed nearby
        used.append((tx, ty))
        label = t['cls'] or t['name']
        size = font.size if hasattr(font, 'size') else 12
        tw = d.textlength(label, font=font)
        tx = min(max(tx, vx1 + 2), vx2 - tw - 4)              # keep the name inside the view
        above = (ty - vy1 - 2) // (size + 2)                  # how many names fit above; the rest go below
        ty = ty - (n + 1) * (size + 2) if n < above else by + 2 + (n - above) * (size + 2)
        d.text((tx, ty), label, fill=c, font=font, stroke_width=2, stroke_fill=(255, 255, 255))
    im = im.crop((vx1, vy1, vx2, vy2))
    ax.imshow(im); ax.axis('off'); ax.set_title(title, fontsize=9)


def common_view(W, H, crop, done, gold):
    """Same view for every column: the cable strip with a margin when known; otherwise zoom on everything that was found
    (all set-ups) and on the answer key, with a margin; whole image when nothing was found."""
    if crop:
        x1, y1, x2, y2 = crop
        pad = (x2 - x1) // 2
        return max(0, x1 - pad), y1, min(W, x2 + pad), y2
    xs, ys = [], []
    for item in done:
        for t in item['dets']:
            if t['box']:
                x, y, w, h = t['box']; xs += [x, x + w]; ys += [y, y + h]
            elif t['point']:
                xs.append(t['point'][0]); ys.append(t['point'][1])
    for x, y, w, h in gold or ():
        xs += [x, x + w]; ys += [y, y + h]
    if not xs:
        return 0, 0, W, H
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    w = max(max(xs) - min(xs), 0.25 * W) * 1.6
    h = max(max(ys) - min(ys), 0.25 * H) * 1.6
    x1, y1 = max(0, cx - w / 2), max(0, cy - h / 2)
    return round(x1), round(y1), round(min(W, x1 + w)), round(min(H, y1 + h))


# ---------------------------------------------------------------- run
COMPARE_SETS = {
    "question": lambda: [("open", MARK, INPUT), ("closed", MARK, INPUT), ("closed + definition", MARK, INPUT)],
    "question + mark": lambda: [(q, m, INPUT) for m in ("box", "point")
                                             for q in ("open", "closed", "closed + definition")],
    "mark": lambda: [(QUESTION, "box", INPUT), (QUESTION, "point", INPUT)],
    "input": lambda: [(QUESTION, MARK, "full frame"), (QUESTION, MARK, "cable strip x2"),
                                                (QUESTION, MARK, "small tiles")],
    "6 key set-ups": lambda: [("open", "box", "full frame"), ("open", "box", "cable strip x2"), ("open", "point", "cable strip x2"),
                    ("open", "box", "small tiles"), ("closed", "box", "cable strip x2"), ("closed + definition", "box", "cable strip x2")],
}
HISTORY = globals().get('HISTORY', [])          # every run of this session is kept here (Colab memory)


def summary_lines(rows):
    """Per set-up totals: images, detections, regions with 2+ classes, TP / FP / FN, precision / recall / F1."""
    out = []
    for key in dict.fromkeys((r['run'], r['question'], r['mark'], r['input']) for r in rows):
        rs = [r for r in rows if (r['run'], r['question'], r['mark'], r['input']) == key]
        line = f"run {key[0]:>2} · {key[1]} · {key[2]} · {key[3]}: {len(rs)} images, {sum(r['detections'] for r in rs)} detections"
        if any('regions' in r for r in rs):
            line += f", {sum(r.get('regions_2plus_classes', 0) for r in rs)}/{sum(r.get('regions', 0) for r in rs)} places with 2+ classes"
        sc = [r for r in rs if 'TP' in r]
        if sc:
            tp, fp, fn = (sum(r[k] for r in sc) for k in ('TP', 'FP', 'FN'))
            P = tp / (tp + fp) if tp + fp else 0.0; R = tp / (tp + fn) if tp + fn else 0.0
            F1 = 2 * P * R / (P + R) if P + R else 0.0
            line += f" | TP {tp} FP {fp} FN {fn} -> P {P:.2f} R {R:.2f} F1 {F1:.2f}"
        out.append(line)
    return out


if not RUN_GPT:
    print('Part B skipped: tick RUN_GPT above (Colab form) or set it to True, then run this cell.')
else:
    import datetime, time
    if client is None:
        from openai import OpenAI
        os.environ['OPENAI_API_KEY'] = getpass.getpass('OpenAI API key: ')
        client = OpenAI(timeout=120.0)              # a call that takes longer than 2 minutes stops with an error
        print('✓ API key set — now choose your images (button below if the folder is empty); GPT runs next.')
    if USE_SAM3 and sam is None:
        import torch
        if not torch.cuda.is_available():               # SAM 3 on CPU takes tens of seconds per mask
            print('⚠ No GPU in this Colab session: SAM 3 on CPU is VERY slow (tens of seconds per box / point). '
                  'Stop the cell, then Runtime → Change runtime type → T4 GPU, or untick USE_SAM3.')
        from huggingface_hub import login
        login()                                     # token of an account that was granted access to facebook/sam3
        sam = load_sam3()
        print('✓ SAM 3 loaded on', sam['dev'])
    save_dir = None
    if SAVE_TO_DRIVE:
        if not os.path.isdir('/content/drive/MyDrive'):
            from google.colab import drive
            drive.mount('/content/drive')
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        save_dir = os.path.join('/content/drive/MyDrive', DRIVE_DIR.strip() or 'gpt_cable_demo', stamp)
        os.makedirs(save_dir, exist_ok=True)
    os.makedirs(IMAGE_DIR, exist_ok=True)
    find = lambda: sorted(p for ext in ('*.jpg', '*.jpeg', '*.png') for p in glob.glob(os.path.join(IMAGE_DIR, ext)))  # noqa: E731
    paths = find()
    if not paths:
        try:
            from google.colab import files
            for name, data in files.upload().items():
                open(os.path.join(IMAGE_DIR, name), 'wb').write(data)
            paths = find()
        except ImportError:
            pass
    crops = ({r['image']: [int(float(r[k])) for k in ('x1', 'y1', 'x2', 'y2')] for r in csv.DictReader(open(CROPS_CSV))}
             if os.path.exists(CROPS_CSV) else {})
    gold = json.load(open(GOLD_JSON)) if os.path.exists(GOLD_JSON) else {}
    setups = COMPARE_SETS[COMPARE_BY]() if COMPARE_BY != "none" else [(QUESTION, MARK, INPUT)]
    run_no = 1 + max([r['run'] for r in HISTORY] or [0])
    varied = {"question": ["QUESTION"], "mark": ["MARK"], "question + mark": ["QUESTION", "MARK"],
              "input": ["INPUT"], "6 key set-ups": ["QUESTION", "MARK", "INPUT"]}.get(COMPARE_BY, [])
    if varied:
        used = [f'{k} = {v}' for k, v in (("QUESTION", QUESTION), ("MARK", MARK), ("INPUT", INPUT)) if k not in varied]
        print(f'COMPARE_BY = {COMPARE_BY} → {" and ".join(varied)} on the form ignored (all values are run)'
              + (f'; used: {", ".join(used)}' if used else ''))
    if MY_QUESTION.strip():
        print('Your question is used for the open set-ups. Full prompt sent to GPT:\n  ' + prompt_for('open', MARK))
    print(f'Run {run_no}: {len(paths)} images × {len(setups)} set-ups ({"compare by " + COMPARE_BY if COMPARE_BY != "none" else "single set-up"})')
    rows, results = [], {}
    for path in paths:
        name = os.path.basename(path)
        W, H = Image.open(path).size
        crop = crops.get(name)
        if crop is None and STRIP_X.strip():
            x1, x2 = (int(float(v)) for v in STRIP_X.split(','))
            crop = [x1, 0, x2, H]
        g = gold.get(name)
        done = []                                         # 1) run every set-up on this image
        for q, mk, inp in setups:
            qlabel = q + (' (my question)' if q == 'open' and MY_QUESTION.strip() else '')
            if inp != "full frame" and not crop:
                if COMPARE_BY == "input":           # comparing inputs without a strip is meaningless -> skip that column
                    done.append({'title': f'{qlabel} · {mk} · {inp}\n(skipped: no cable strip)', 'dets': [], 'masks': [], 'skip': True})
                    continue
                print(f'  {name}: no cable strip (crops.csv / STRIP_X) → full frame used instead of {inp}')
                inp = "full frame"
            t0 = time.time()
            print(f'  {name} · {qlabel} · {mk} · {inp} … ', end='', flush=True)
            dets, calls = run_setup(path, crop, q, mk, inp)
            print(f'{calls} call(s), {time.time() - t0:.0f} s', flush=True)
            masks = sam3_masks(path, dets)
            # scored box = GPT box; for a point, the box around its SAM 3 mask (as in the experiment) — none without SAM 3
            boxes = [d['box'] or (mask_box(m) if m is not None else None) for d, m in zip(dets, masks)]
            row = {'run': run_no, 'image': name, 'question': qlabel, 'mark': mk, 'input': inp, 'calls': calls, 'detections': len(dets)}
            if q != "open":
                row['regions'], row['regions_2plus_classes'] = multi_class_regions(dets, radius=0.02 * max(W, H))
            scored = [b for b in boxes if b]
            if g is not None:
                h = match(scored, g) if scored else 0
                row.update(TP=h, FP=len(scored) - h, FN=len(g) - h)
            rows.append(row)
            results[f'{name} | {qlabel} | {mk} | {inp}'] = dets
            info = f"{len(dets)} {'points' if mk == 'point' else 'boxes'}"
            if 'TP' in row:
                info += f" · hits {row['TP']}/{len(g)}"
            if q != "open":
                info += f"\n{row['regions_2plus_classes']}/{row['regions']} places with 2+ classes"
            done.append({'title': f'{qlabel} · {mk} · {inp}\n{info}', 'dets': dets, 'masks': masks, 'skip': False})
            for d in dets:                                # list every answer with its name
                loc = [round(v) for v in (d['box'] or d['point'])]
                print(f"     {d['cls'] or d['name']:28s} {'box [x, y, w, h]' if d['box'] else 'point [x, y]'} = {loc}")
        # 2) one common view; column 1 = original (+ answer key in green), then one column per set-up
        view = common_view(W, H, crop, done, g)
        aspect = (view[3] - view[1]) / max(1, view[2] - view[0])
        n_cols = min(4, len(done) + 1)                    # at most 4 columns per row, wrap to more rows
        n_rows = -(-(len(done) + 1) // n_cols)
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(4.2 * n_cols, n_rows * (4.2 * aspect + 1.0)), squeeze=False)
        cells = [axes[r][c] for r in range(n_rows) for c in range(n_cols)]
        for ax in cells[len(done) + 1:]:
            ax.axis('off')
        draw(path, [], [], g, view, cells[0], 'original' + (f'\nanswer key: {len(g)} (green)' if g else ''))
        for k, item in enumerate(done):
            if item['skip']:
                cells[k + 1].axis('off'); cells[k + 1].set_title(item['title'], fontsize=9)
            else:
                draw(path, item['dets'], item['masks'], g, view, cells[k + 1], item['title'])
        note = '' if sam else '  ·  no masks (tick USE_SAM3)'
        if not sam and g and any(mk == 'point' for _, mk, _ in setups):
            note += ' · points are scored only with SAM 3'
        fig.suptitle(f'run {run_no} · {name}{note}', fontsize=10); plt.tight_layout()
        if save_dir:
            fig.savefig(os.path.join(save_dir, os.path.splitext(name)[0] + '.png'), dpi=120)
        plt.show()
    HISTORY.extend(rows)
    if rows:
        print(f'\nThis run (TP / FP / FN only for images with an answer key; box IoU >= 0.3):')
        print('\n'.join(summary_lines(rows)))
        print('\nAll runs in this session (re-run with other choices to add more lines):')
        print('\n'.join(summary_lines(HISTORY)))
    json.dump(results, open('gpt_results.json', 'w'), indent=1)
    json.dump(HISTORY, open('gpt_history.json', 'w'), indent=1)
    if save_dir:
        json.dump(results, open(os.path.join(save_dir, 'gpt_results.json'), 'w'), indent=1)
        json.dump(HISTORY, open(os.path.join(save_dir, 'gpt_history.json'), 'w'), indent=1)
        print('Saved figures + answers to Google Drive:', save_dir)
    print('Answers: gpt_results.json (this run) · gpt_history.json (all runs of this session)')
