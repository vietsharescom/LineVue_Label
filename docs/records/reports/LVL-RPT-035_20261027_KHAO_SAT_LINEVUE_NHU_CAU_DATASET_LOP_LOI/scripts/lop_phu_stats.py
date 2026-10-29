"""#2019 — thong ke mold / deposit / shadow tren cac bo nhan LineVue (chi doc, CPU)."""
import json, statistics as st
from collections import Counter, defaultdict

R = 'D:/LineVue_Label/'
L = lambda p: json.load(open(R + p, encoding='utf-8'))
REN = {'bong_ram': 'shadow', 'spaced_strand': 'other'}
NHOM = ('mold', 'deposit', 'shadow')

vs = L('projects/linevue/data/splits/valid_selection_v1.json')
ext = L('projects/linevue/data/splits/valid_selection_v1_ext.json')
m0 = L('projects/linevue/data/labels/m0_rare_labels.json')['labels']
ra = L('projects/linevue/data/labels/ra54_v1_5.json')['labels']
gt3 = L('projects/linevue/data/labels/gt3_v1_3.json')['gt3']
ig = L('projects/linevue/data/labels/igold_v1_labels.json')['labels']

def norm(b):
    return REN.get(b['lop'], b['lop'])

sets = {
    'TRAIN (85)': {**{i: m0[i] for i in vs['train']}, **{i: ra[i] for i in ext['train_add']}},
    'VALID (15)': {i: m0[i] for i in vs['valid']},
    'GT3 (24)': gt3,
    'I-gold (30, ve mu)': ig,
}

def iou_inter(a, b):
    ax, ay, aw, ah = a; bx, by, bw, bh = b
    ix = max(0, min(ax + aw, bx + bw) - max(ax, bx)); iy = max(0, min(ay + ah, by + bh) - max(ay, by))
    return ix * iy

out = {}
for name, d in sets.items():
    c = Counter(); img = defaultdict(set); area = defaultdict(list); asp = defaultdict(list)
    for i, bs in d.items():
        for b in bs:
            k = norm(b); c[k] += 1; img[k].add(i)
            w, h = b['bbox'][2], b['bbox'][3]
            area[k].append(w * h); asp[k].append(max(w, h) / max(1e-6, min(w, h)))
    vet = {k: v for k, v in c.items() if k != 'shadow'}
    n_vet = sum(vet.values())
    con = {k: v for k, v in vet.items() if k not in NHOM}
    # anh mat het vet khi bo mold + deposit
    rong = [i for i, bs in d.items() if any(norm(b) not in ('shadow',) for b in bs)
            and not any(norm(b) not in NHOM for b in bs)]
    # mold / deposit chong len vet chinh (crushed / long_scratch)
    chong = Counter(); tong = Counter()
    for i, bs in d.items():
        chinh = [b['bbox'] for b in bs if norm(b) in ('crushed', 'long_scratch')]
        for b in bs:
            k = norm(b)
            if k in ('mold', 'deposit', 'shadow'):
                tong[k] += 1
                a = b['bbox'][2] * b['bbox'][3]
                if any(iou_inter(b['bbox'], x) > 0 for x in chinh):
                    chong[k] += 1
    r = {
        'n_anh': len(d), 'box': dict(c.most_common()), 'n_vet': n_vet,
        'vet_con_lai_bo_mold_deposit': sum(con.values()),
        'ty_le_mold_deposit_trong_vet': round((vet.get('mold', 0) + vet.get('deposit', 0)) / max(1, n_vet), 3),
        'anh_co': {k: len(img[k]) for k in NHOM if k in img},
        'box_moi_anh_co_lop': {k: round(c[k] / len(img[k]), 1) for k in ('crushed', 'long_scratch', 'mold', 'deposit', 'shadow') if img.get(k)},
        'dien_tich_trung_vi_px': {k: round(st.median(v)) for k, v in area.items() if k in ('crushed', 'long_scratch', 'mold', 'deposit', 'shadow')},
        'dai_rong_trung_vi': {k: round(st.median(v), 1) for k, v in asp.items() if k in ('crushed', 'long_scratch', 'mold', 'deposit', 'shadow')},
        'anh_mat_het_vet_neu_bo_mold_deposit': len(rong),
        'chong_len_crushed_or_long_scratch': {k: f'{chong[k]}/{tong[k]}' for k in tong},
    }
    out[name] = r

# E3: luot 1 vs luot 2 (cung 28 vung)
t1 = L('runs/LVL-EXP-056/e3/e3_result_v2_turn1.json'); t2 = L('runs/LVL-EXP-056/e3/e3_result_v2_turn2_chot.json')
doi = Counter()
for k, it in t1['items'].items():
    a = (it['ket_luan'], it.get('lop')); b = (t2['items'][k]['ket_luan'], t2['items'][k].get('lop'))
    if a != b: doi[f'{a[0]}:{a[1]} -> {b[0]}:{b[1]}'] += 1
out['E3 luot1 -> luot2'] = {'luot1': t1['vet_that_theo_lop'], 'luot2': t2['vet_that_theo_lop'], 'doi': dict(doi)}
print(json.dumps(out, ensure_ascii=False, indent=1))
