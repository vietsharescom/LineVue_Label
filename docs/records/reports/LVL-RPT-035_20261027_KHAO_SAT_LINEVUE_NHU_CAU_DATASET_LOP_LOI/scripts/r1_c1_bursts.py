"""R1-C1b: cum anh anomaly (khoang cach khung > 30 = cum moi) — so cum, so anh / cum, do dai cum (khung); good tuong tu."""
import json, statistics as st
from collections import defaultdict
R = 'D:/LineVue_Label/'
man = json.load(open(R + 'projects/linevue/manifest.json', encoding='utf-8'))
by = defaultdict(list)
for m in man:
    if m['source'] == 'new_inspection':
        by[(m['run'], m['label'])].append(m['frame'])
GAP = 30
out = {'anomaly': [], 'good': []}
for (run, lbl), fs in sorted(by.items()):
    fs.sort()
    cl = [[fs[0]]]
    for f in fs[1:]:
        (cl[-1].append(f) if f - cl[-1][-1] <= GAP else cl.append([f]))
    out[lbl] += [(run, len(c), c[-1] - c[0]) for c in cl]
for lbl, cs in out.items():
    n = [c[1] for c in cs]; span = [c[2] for c in cs]
    single = sum(1 for x in n if x == 1)
    print(f'{lbl}: {len(cs)} cum | anh/cum tv {st.median(n)} (min {min(n)}, max {max(n)}) | cum 1 anh {single} '
          f'| do dai cum (khung) tv {st.median(span)} max {max(span)} | tong anh {sum(n)}')
big = sorted(out['anomaly'], key=lambda c: -c[1])[:8]
print('cum anomaly lon nhat (run, anh, khung):', big)
