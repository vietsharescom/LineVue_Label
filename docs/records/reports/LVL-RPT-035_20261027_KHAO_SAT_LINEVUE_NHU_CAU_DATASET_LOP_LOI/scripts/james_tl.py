"""#2022 — bo transmission-line.v3i.coco (workspace james-hif1g) va high-voltage: kich thuoc, ten tep, box (chi doc)."""
import json, pathlib, collections, re, statistics as st, sys
from PIL import Image
for name in ['transmission-line.v3i.coco', 'high-voltage-transmission-lines.v1i.coco', 'araz.v1i.yolov5pytorch']:
    d = pathlib.Path('D:/Auto_Label/data/raw') / name
    print('=' * 6, name, [p.name for p in d.iterdir() if p.is_dir()])
    imgs = sorted(d.rglob('*.jpg'))
    sizes = collections.Counter(Image.open(p).size for p in imgs[:300])
    print('  kich thuoc (300 anh dau):', sizes.most_common(4))
    stems = collections.Counter(re.sub(r'_(jpg|png|jpeg)\.rf\..*$', '', p.name)[:18] for p in imgs)
    print('  tien to ten tep:', stems.most_common(8))
    print('  vi du:', [p.name for p in imgs[:3]])
    for j in d.rglob('_annotations.coco.json'):
        c = json.loads(j.read_text(encoding='utf-8'))
        ws = [a['bbox'][2] for a in c['annotations']]; hs = [a['bbox'][3] for a in c['annotations']]
        im = {i['id']: (i['width'], i['height']) for i in c['images']}
        per = collections.Counter(a['image_id'] for a in c['annotations'])
        if ws:
            print(f'  {j.parent.name}: {len(c["images"])} anh, box w/h trung vi {st.median(ws):.0f}/{st.median(hs):.0f}, '
                  f'box/anh trung vi {st.median(per.values())}, anh 0 box {len(c["images"]) - len(per)}')
        if len(sys.argv) > 1 and j.parent.name == 'train':
            best = per.most_common(2)
            fn = {i['id']: i['file_name'] for i in c['images']}
            print('  anh nhieu box:', [(fn[i], n) for i, n in best])
