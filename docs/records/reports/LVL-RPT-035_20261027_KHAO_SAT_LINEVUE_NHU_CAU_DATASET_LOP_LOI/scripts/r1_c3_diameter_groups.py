"""#2041: be rong day (px) theo luot tu ban do khung cap (qwen_box w, anh doc) — co 3 nhom duong kinh khong? (chi doc)"""
import csv, json, statistics as st
from collections import defaultdict
R = 'D:/LineVue_Label/'
rows = []
for p in ('data/clean/LineVue_v1_cable/cable_map_full.csv', 'runs/LVL-EXP-054/cable/cable_map_full.csv', 'runs/LVL-EXP-044/cable/cable_map_full.csv'):
    rows += list(csv.DictReader(open(R + p, encoding='utf-8')))
seen, by = set(), defaultdict(list)
for r in rows:
    if r['image_id'] in seen or not r['qwen_box_xywh']:
        continue
    seen.add(r['image_id'])
    x, y, w, h = json.loads(r['qwen_box_xywh'])
    by[r['run']].append(min(w, h) if h >= 1000 or w >= 1900 else min(w, h))
allw = []
print('run | n | w px tv | min | max')
for run, ws in sorted(by.items(), key=lambda kv: st.median(kv[1])):
    allw += ws
    print(f'{run:24s} {len(ws):4d} {st.median(ws):7.1f} {min(ws):7.1f} {max(ws):7.1f}')
# bieu do tan so tho
bins = defaultdict(int)
for w in allw:
    bins[int(w // 25) * 25] += 1
print('histogram (25 px):', dict(sorted(bins.items())))
print('tong anh co khung cap', len(allw))
