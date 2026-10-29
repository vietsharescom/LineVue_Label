"""R2-C7 (#2038): bang crop cho Andy xem — nhan cu co the thuoc 7 tham so Kinectrics (spaced_strand, deposit, welded, discoloration, other).
Chi doc nhan + anh; ghi vao runs/LVL-RPT-035/c7/ (ngoai git). Moi o: crop quanh box (le 40 % + toi thieu 120 px), khung do = box, so thu tu."""
import csv, json, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path('D:/LineVue_Label')
OUT = R / 'runs/LVL-RPT-035/c7'
OUT.mkdir(parents=True, exist_ok=True)
man = {m['image_id']: m for m in json.load(open(R / 'projects/linevue/manifest.json', encoding='utf-8'))}
rows = [json.loads(l) for l in open(R / 'projects/linevue/data/labels/human_labels_all.jsonl', encoding='utf-8')]
SETS_NOW = {'m0_tangmau', 'ra54', 'GT3', 'Igold'}
groups = {
    'A_spaced_strand_GT2': [r for r in rows if r['set'] == 'gold_dev50_GT2' and r['lop'] == 'spaced_strand'],
    'B_deposit': [r for r in rows if r['set'] in SETS_NOW and r['lop_v15'] == 'deposit'],
    'C_welded_strand': [r for r in rows if r['set'] in SETS_NOW and r['lop_v15'] == 'welded_strand'],
    'D_discoloration': [r for r in rows if r['set'] in SETS_NOW and r['lop_v15'] == 'discoloration'],
    'E_other': [r for r in rows if r['set'] in SETS_NOW | {'B1_task39'} and r['lop_v15'] == 'other'],
}
random.seed(2038)
try:
    font = ImageFont.truetype('arial.ttf', 22)
except OSError:
    font = ImageFont.load_default()
TH, COLS = 260, 6
index = []
for g, rs in groups.items():
    rs = sorted(rs, key=lambda r: (r['image_id'], r['bbox']))
    if len(rs) > 48:
        rs = random.sample(rs, 48)
    sheet = Image.new('RGB', (COLS * TH, ((len(rs) + COLS - 1) // COLS) * TH), 'white')
    d0 = ImageDraw.Draw(sheet)
    for k, r in enumerate(rs):
        m = man[r['image_id']]
        im = Image.open(R / 'data/clean/LineVue_v1' / m['path']).convert('RGB')
        x, y, w, h = r['bbox']
        side = max(w, h) * 1.4 + 120
        cx, cy = x + w / 2, y + h / 2
        box = (int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))
        c = im.crop(box)
        dd = ImageDraw.Draw(c)
        dd.rectangle((x - box[0], y - box[1], x - box[0] + w, y - box[1] + h), outline=(255, 0, 0), width=max(2, int(side / 120)))
        c = c.resize((TH - 6, TH - 6))
        px, py = (k % COLS) * TH + 3, (k // COLS) * TH + 3
        sheet.paste(c, (px, py))
        d0.rectangle((px, py, px + 44, py + 28), fill=(255, 255, 0))
        d0.text((px + 4, py + 2), f'{k + 1}', fill=(0, 0, 0), font=font)
        index.append({'nhom': g, 'so': k + 1, 'image_id': r['image_id'], 'set': r['set'], 'lop_goc': r['lop'],
                      'lop_v15': r['lop_v15'], 'bbox': [round(v, 1) for v in r['bbox']], 'w_soi': round(min(w, h) / 70, 2)})
    sheet.save(OUT / f'{g}.jpg', quality=88)
    print(g, len(rs))
with open(OUT / 'c7_index.csv', 'w', newline='', encoding='utf-8-sig') as f:
    wr = csv.DictWriter(f, fieldnames=list(index[0]) + ['andy_tham_so_kinectrics'])
    wr.writeheader()
    for it in index:
        wr.writerow({**it, 'andy_tham_so_kinectrics': ''})
print('ghi', OUT)
