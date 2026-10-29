"""R1-C4 (#2038): bo Roboflow james-hif1g/transmission-line (CHI DOC D:/Auto_Label/data/raw) — gom anh goc, thong ke box, ghep anh kiem."""
import json, re, sys, statistics as st
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageDraw

D = Path('D:/Auto_Label/data/raw/transmission-line.v3i.coco')
OUT = Path(sys.argv[1])
items = []
for split in ('train', 'valid', 'test'):
    c = json.load(open(D / split / '_annotations.coco.json', encoding='utf-8'))
    anns = defaultdict(list)
    for a in c['annotations']:
        anns[a['image_id']].append(a['bbox'])
    for im in c['images']:
        stem = re.sub(r'_(jpg|JPG|jpeg|png)\.rf\..*$', '', im['file_name'])
        items.append((split, stem, D / split / im['file_name'], anns[im['id']]))
by = defaultdict(list)
for it in items:
    by[it[1]].append(it)
pref = defaultdict(int)
for s in by:
    pref['DSC_' if s.startswith('DSC_') else ('-_2025' if s.startswith('-_2025') else 'khac')] += 1
print('anh goc (stem)', len(by), '| ban tang mau', len(items), '| nhom ten', dict(pref))
split_of = defaultdict(set)
for it in items:
    split_of[it[1]].add(it[0])
print('stem nam o >1 tap (ro tang mau qua tap):', sum(1 for v in split_of.values() if len(v) > 1))
nb = [len(v[0][3]) for v in by.values()]
area = [b[2] * b[3] / (640 * 640) for v in by.values() for b in v[0][3]]
print('box / anh tv', st.median(nb), 'max', max(nb), '| dien tich box / anh tv', round(st.median(area), 3))
# ghep 30 anh goc (1 ban moi stem), ve box
stems = sorted(by)[:: max(1, len(by) // 30)][:30]
W = 6; th = 220
sheet = Image.new('RGB', (W * th, (len(stems) + W - 1) // W * th), 'white')
for k, s in enumerate(stems):
    split, _, p, bb = by[s][0]
    im = Image.open(p).convert('RGB')
    d = ImageDraw.Draw(im)
    for x, y, w, h in bb:
        d.rectangle((x, y, x + w, y + h), outline=(255, 0, 0), width=3)
    im = im.resize((th, th))
    sheet.paste(im, ((k % W) * th, (k // W) * th))
sheet.save(OUT / 'r1_c4_james_sheet.jpg', quality=85)
