"""#2022 — khao sat D:/Auto_Label/data/raw (CHI DOC, khong ghi gi vao do)."""
import json, pathlib, collections, re
R = pathlib.Path('D:/Auto_Label/data/raw')
SETS = ['araz.v1i.yolov5pytorch', 'CableInspect-AD', 'high-voltage-transmission-lines.v1i.coco',
        'transmission-line.v3i.coco', 'Wire Rope Defects.v1i.coco',
        'kinectrics_general_sector2/Corrosion_detection-1', 'kinectrics_general_sector2/in-pipe-corrosion-and-cracks-3',
        'kinectrics_general_sector2/Pipe-defects-5', 'kinectrics_general_sector2/Pipe-Inspection-1']
for s in SETS:
    d = R / s
    print('=' * 8, s)
    for t in ['README.roboflow.txt', 'README.dataset.txt']:
        p = d / t
        if p.exists():
            txt = p.read_text(encoding='utf-8', errors='replace')
            m = re.findall(r'(?im)^(.*(licen|CC BY|provided by|exported|images|https?://universe).*)$', txt)
            for x in m[:6]: print('  ', t, '|', x[0].strip()[:160])
    for y in d.glob('*.yaml'):
        print('  yaml:', y.read_text(encoding='utf-8', errors='replace').replace('\n', ' ')[:400])
    cats = collections.Counter(); nimg = 0; nann = 0
    for j in d.rglob('*.json'):
        try: c = json.loads(j.read_text(encoding='utf-8'))
        except Exception: continue
        if not isinstance(c, dict) or 'annotations' not in c: continue
        id2 = {k['id']: k['name'] for k in c.get('categories', [])}
        nimg += len(c.get('images', [])); nann += len(c['annotations'])
        for a in c['annotations']: cats[id2.get(a['category_id'], a['category_id'])] += 1
    if nann: print(f'  COCO: {nimg} anh, {nann} nhan, lop: {dict(cats.most_common())}')
    lbl = list(d.rglob('labels/*.txt'))
    if lbl:
        cc = collections.Counter()
        for f in lbl:
            for line in f.read_text(errors='replace').splitlines():
                if line.strip(): cc[line.split()[0]] += 1
        print(f'  YOLO: {len(lbl)} tep nhan, theo id lop: {dict(cc.most_common())}')
    print('  tep goc:', [p.name for p in d.iterdir() if p.is_file()][:12])
