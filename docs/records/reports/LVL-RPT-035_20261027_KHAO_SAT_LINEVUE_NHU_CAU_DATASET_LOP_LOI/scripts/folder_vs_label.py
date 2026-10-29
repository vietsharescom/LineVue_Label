"""#2021 — thu muc khach (anomaly / normal) so voi nhan nguoi ve (chi doc)."""
import json
from collections import Counter, defaultdict
R = 'D:/LineVue_Label/'
L = lambda p: json.load(open(R + p, encoding='utf-8'))
REN = {'bong_ram': 'shadow', 'spaced_strand': 'other'}
vs = L('projects/linevue/data/splits/valid_selection_v1.json'); ext = L('projects/linevue/data/splits/valid_selection_v1_ext.json')
m0 = L('projects/linevue/data/labels/m0_rare_labels.json')['labels']; ra = L('projects/linevue/data/labels/ra54_v1_5.json')['labels']
allimg = {}
allimg.update({i: m0[i] for i in m0}); allimg.update(ra)
allimg.update(L('projects/linevue/data/labels/gt3_v1_3.json')['gt3']); allimg.update(L('projects/linevue/data/labels/igold_v1_labels.json')['labels'])
CHINH = {'crushed', 'long_scratch', 'discoloration', 'welded_strand', 'other'}
res = defaultdict(Counter); boxes = defaultdict(Counter)
for i, bs in allimg.items():
    f = 'anomaly' if '_anomaly_' in i else ('normal' if '_normal_' in i else 'khac')
    ks = [REN.get(b['lop'], b['lop']) for b in bs]
    res[f]['anh'] += 1
    if any(k in CHINH for k in ks): res[f]['co_vet_chinh'] += 1
    if any(k not in ('shadow',) for k in ks): res[f]['co_vet_bat_ky'] += 1
    if not any(k != 'shadow' for k in ks): res[f]['khong_vet'] += 1
    for k in ks: boxes[f][k] += 1
print(json.dumps({'anh': {k: dict(v) for k, v in res.items()}, 'box': {k: dict(v.most_common()) for k, v in boxes.items()}}, ensure_ascii=False, indent=1))
