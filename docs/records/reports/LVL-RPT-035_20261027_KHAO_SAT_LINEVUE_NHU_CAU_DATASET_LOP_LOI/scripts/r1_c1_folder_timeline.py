"""R1-C1 (#2038): nhan thu muc anomaly / good cua khach nam the nao doc video (so khung) — chi doc manifest + nhan nguoi."""
import json, statistics as st
from collections import defaultdict, Counter
R = 'D:/LineVue_Label/'
man = json.load(open(R + 'projects/linevue/manifest.json', encoding='utf-8'))
runs = defaultdict(list)
for m in man:
    if m['source'] == 'new_inspection':
        runs[m['run']].append((m['frame'], m['label'], m['image_id']))

# nhan nguoi (box) de biet anh nao co vet chinh
L = lambda p: json.load(open(R + p, encoding='utf-8'))
lab = {}
for p, k in [('projects/linevue/data/labels/m0_rare_labels.json', 'labels'), ('projects/linevue/data/labels/ra54_v1_5.json', 'labels'),
             ('projects/linevue/data/labels/gt3_v1_3.json', 'gt3'), ('projects/linevue/data/labels/igold_v1_labels.json', 'labels')]:
    lab.update(L(p)[k])
CHINH = {'crushed', 'long_scratch', 'discoloration', 'welded_strand', 'other', 'spaced_strand'}

tot = Counter()
rows = []
for r, xs in sorted(runs.items()):
    xs.sort()
    labels = [l for _, l, _ in xs]
    switches = sum(1 for a, b in zip(labels, labels[1:]) if a != b)
    # doan lien (block) theo thu tu khung
    blocks = []
    cur = [xs[0]]
    for x in xs[1:]:
        if x[1] == cur[-1][1]:
            cur.append(x)
        else:
            blocks.append(cur); cur = [x]
    blocks.append(cur)
    ab = [b for b in blocks if b[0][1] == 'anomaly']
    gb = [b for b in blocks if b[0][1] == 'good']
    # khoang cach khung giua anh lien ke cung nhan
    gap_a = [b2[0] - b1[0] for b in ab for b1, b2 in zip(b, b[1:])]
    gap_g = [b2[0] - b1[0] for b in gb for b1, b2 in zip(b, b[1:])]
    # khoang cach khung tu anh good toi anh anomaly gan nhat
    af = [f for f, l, _ in xs if l == 'anomaly']
    d_good = [min(abs(f - a) for a in af) for f, l, _ in xs if l == 'good'] if af else []
    rows.append((r, len(af), len(xs) - len(af), switches, len(ab), len(gb),
                 st.median([len(b) for b in ab]) if ab else 0,
                 st.median(gap_a) if gap_a else None, st.median(gap_g) if gap_g else None,
                 sum(1 for d in d_good if d <= 30), min(d_good) if d_good else None,
                 xs[0][0], xs[-1][0]))
print('run | anom | good | doi_nhan | khoi_anom | khoi_good | anh/khoi_anom (tv) | buoc_khung_anom (tv) | buoc_khung_good (tv) | good_cach_anom<=30khung | min | khung_dau | khung_cuoi')
for row in rows:
    print(' | '.join(str(x) for x in row))

# nhan nguoi: trong cac anh da ve, anh anomaly vs good cach nhau bao xa ma deu co vet
print()
for lbl in ('anomaly', 'good'):
    imgs = [m for m in man if m['label'] == lbl and m['image_id'] in lab]
    vet = [m for m in imgs if any(b['lop'] in CHINH for b in lab[m['image_id']])]
    nb = [sum(1 for b in lab[m['image_id']] if b['lop'] in CHINH) for m in imgs]
    print(lbl, 'anh da ve', len(imgs), 'co vet chinh', len(vet), 'vet chinh / anh tv', st.median(nb) if nb else None, 'tb', round(sum(nb) / max(1, len(nb)), 2))
