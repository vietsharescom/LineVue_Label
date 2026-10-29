"""R1-C3 v2: be rong soi = chu ky ranh toi giua soi, do bang cach nan nghieng (shear) theo goc xoan roi trung binh doc soi.
Chon goc lam profile tuong phan nhat; chu ky = dinh tu tuong quan dau tien trong [35, 160] px (theo phuong ngang anh)."""
import csv, json, math, random, sys, statistics as st
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

R = Path('D:/LineVue_Label')
OUT = Path(sys.argv[1])
rows = list(csv.DictReader(open(R / 'data/clean/LineVue_v1_cable/cable_map_full.csv', encoding='utf-8')))
rows += list(csv.DictReader(open(R / 'runs/LVL-EXP-054/cable/cable_map_full.csv', encoding='utf-8')))
seen, by_run = set(), defaultdict(list)
for r in rows:
    if r['image_id'] not in seen:
        seen.add(r['image_id']); by_run[r['run']].append(r)
random.seed(0)
sample = [x for run, rs in sorted(by_run.items()) for x in random.sample(rs, min(6, len(rs)))]


def profile(im, x0, x1, y0, y1, ang):
    """trung binh doc duong nghieng goc ang (do, so voi truc doc) — tra profile theo x."""
    t = math.tan(math.radians(ang))
    ys = np.arange(y0, y1)
    xs = np.arange(x0, x1)
    acc = np.zeros(len(xs)); n = 0
    for y in ys[::2]:
        sx = (xs + (y - y0) * t).astype(int)
        ok = (sx >= 0) & (sx < im.shape[1])
        if ok.all():
            acc += im[y, sx]; n += 1
    return acc / max(n, 1)


def measure(r):
    x, y, w, h = json.loads(r['qwen_box_xywh'])
    im = np.asarray(Image.open(R / r['source_path'].replace('\\', '/')).convert('L'), dtype=np.float32)
    cx = x + w / 2
    x0, x1 = int(cx - 0.3 * w), int(cx + 0.3 * w)      # 60 % giua
    y0, y1 = int(0.25 * h), int(0.25 * h) + 400
    best = None
    for sgn in (-1, 1):
        for a in range(4, 40, 2):
            p = profile(im, x0, x1, y0, y1, sgn * a)
            c = p.std()
            if best is None or c > best[0]:
                best = (c, sgn * a, p)
    _, ang, p = best
    p = p - p.mean()
    ac = np.correlate(p, p, 'full')[len(p) - 1:]
    ac /= ac[0]
    lo, hi = 35, min(160, len(ac) - 1)
    lag = lo + int(np.argmax(ac[lo:hi]))
    perp = lag * math.cos(math.radians(abs(ang)))     # chu ky ngang -> vuong goc soi
    return {'image_id': r['image_id'], 'run': r['run'], 'cap_px': round(w, 1), 'chu_ky_ngang_px': lag,
            'soi_px': round(perp, 1), 'goc_xoan': ang, 'ac': round(float(ac[lag]), 2)}


out = [measure(r) for r in sample]
by = defaultdict(list)
for m in out:
    by[m['run']].append(m)
print('run | n | cap_px | soi_px tv | goc_xoan tv | cap/soi | ac tv')
for run, ms in sorted(by.items()):
    print(run, len(ms), st.median(m['cap_px'] for m in ms), st.median(m['soi_px'] for m in ms),
          st.median(abs(m['goc_xoan']) for m in ms), round(st.median(m['cap_px'] / m['soi_px'] for m in ms), 1),
          st.median(m['ac'] for m in ms))
ni = [m for m in out if m['run'].startswith('inspection')]
print('new_inspection n', len(ni), 'soi_px tv', st.median(m['soi_px'] for m in ni),
      'IQR', np.percentile([m['soi_px'] for m in ni], [25, 75]).round(1).tolist(),
      'cap/soi tv', round(st.median(m['cap_px'] / m['soi_px'] for m in ni), 2),
      'goc tv', st.median(abs(m['goc_xoan']) for m in ni))
json.dump(out, open(OUT / 'r1_c3_strand_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for m in [o for o in out if o['run'] in ('inspection_04', 'inspection_29', 'old_video_2_20240617')][:3]:
    r = next(z for z in rows if z['image_id'] == m['image_id'])
    x, y, w, h = json.loads(r['qwen_box_xywh'])
    im = Image.open(R / r['source_path'].replace('\\', '/')).convert('RGB')
    cx, y0 = int(x + w / 2), int(0.25 * h)
    d = ImageDraw.Draw(im)
    t = math.tan(math.radians(m['goc_xoan']))
    for k in range(-4, 5):
        xa = cx + k * m['chu_ky_ngang_px']
        d.line((xa, y0, xa + 400 * t, y0 + 400), fill=(255, 0, 0), width=2)
    im.crop((int(x) - 20, y0 - 20, int(x + w) + 20, y0 + 420)).save(OUT / f"r1_c3v2_{m['run']}.png")
