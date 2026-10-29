"""R1-C3c: canh ngan box nguoi ve so voi be rong soi ~70 px (V2) -> ty le muc kieu Hydro (crushed light < 1 soi; long scratch light < 1/3 soi)."""
import json, statistics as st
import numpy as np
R = 'D:/LineVue_Label/'
L = lambda p: json.load(open(R + p, encoding='utf-8'))
vs = L('projects/linevue/data/splits/valid_selection_v1.json'); ext = L('projects/linevue/data/splits/valid_selection_v1_ext.json')
m0 = L('projects/linevue/data/labels/m0_rare_labels.json')['labels']; ra = L('projects/linevue/data/labels/ra54_v1_5.json')['labels']
gt3 = L('projects/linevue/data/labels/gt3_v1_3.json')['gt3']; ig = L('projects/linevue/data/labels/igold_v1_labels.json')['labels']
alls = {**{i: m0[i] for i in vs['train'] + vs['valid']}, **{i: ra[i] for i in ext['train_add']}, **gt3, **ig}
S = 70.0
for lop in ('crushed', 'long_scratch', 'discoloration', 'welded_strand', 'mold', 'deposit'):
    sh = [min(b['bbox'][2], b['bbox'][3]) for bs in alls.values() for b in bs if b['lop'] == lop]
    lg = [max(b['bbox'][2], b['bbox'][3]) for bs in alls.values() for b in bs if b['lop'] == lop]
    if not sh:
        continue
    sh = np.array(sh)
    print(f'{lop:14s} n={len(sh):4d} canh_ngan tv {np.median(sh):5.1f}px = {np.median(sh)/S:.2f} soi | '
          f'<1/3 soi {np.mean(sh < S/3):.0%} | <1 soi {np.mean(sh < S):.0%} | >1 soi {np.mean(sh >= S):.0%} | canh_dai tv {np.median(lg):.0f}px = {np.median(lg)/S:.1f} soi')
