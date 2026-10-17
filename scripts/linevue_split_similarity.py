"""Kiem nhan dinh "~12 khung gan nhu giong het / loi" + ro giua cac tap cua phep chia LineVue (Andy #615, LVL-RPT-014 §2.4).
  python scripts/linevue_split_similarity.py [projects/linevue/split/v4/manifest.json]
In ra: co nhom (anh / nhom, nhip khung), dHash giua khung ke TRONG nhom, cap anh dHash gan nhau o HAI tap khac nhau
(cung luot / khac luot), khung ke nhau khac tap trong cung luot. Chi doc manifest, khong sua gi."""
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAN = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "projects/linevue/split/v4/manifest.json"


def hd(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def main():
    rows = json.loads(MAN.read_text(encoding="utf-8"))
    print("manifest", MAN.relative_to(ROOT), "| anh", len(rows), "| vai tro", dict(Counter(r["role"] for r in rows)))
    g = defaultdict(list)
    for r in rows:
        g[r["group_id"]].append(r)
    for lab in ("anomaly", "good"):
        vs = [v for v in g.values() if v[0]["label"] == lab and not v[0]["no_run_frame"]]
        sz = [len(v) for v in vs]
        span = [max(x["frame"] for x in v) - min(x["frame"] for x in v) for v in vs]
        print(f"{lab}: nhom {len(vs)} | anh / nhom trung vi {st.median(sz)} TB {st.mean(sz):.1f} max {max(sz)}"
              f" | nhip khung dau-cuoi trung vi {st.median(span)} max {max(span)}")
    adj = []
    for v in g.values():
        v = sorted([x for x in v if x.get("frame") is not None], key=lambda x: x["frame"])
        adj += [hd(a["dhash"], b["dhash"]) for a, b in zip(v, v[1:])]
    print(f"dHash khung ke TRONG nhom: n {len(adj)} trung vi {st.median(adj)} | <= 2 bit {100 * sum(d <= 2 for d in adj) / len(adj):.0f} %"
          f" | <= 10 bit {100 * sum(d <= 10 for d in adj) / len(adj):.0f} %")
    H = [(int(r["dhash"], 16), r) for r in rows]
    cnt = Counter()
    ex = {}
    for i in range(len(H)):
        for j in range(i + 1, len(H)):
            a, b = H[i][1], H[j][1]
            if a["role"] == b["role"]:
                continue
            d = bin(H[i][0] ^ H[j][0]).count("1")
            if d > 10:
                continue
            for t in (0, 2, 4, 6, 8, 10):
                if d <= t:
                    cnt[(t, a["run"] == b["run"])] += 1
            if d <= 4:
                ex.setdefault(d, (a["image_id"], a["role"], b["image_id"], b["role"]))
    for t in (0, 2, 4, 6, 8, 10):
        print(f"cap anh KHAC tap, dHash <= {t}: cung luot {cnt[(t, True)]} | khac luot {cnt[(t, False)]}")
    for d, e in sorted(ex.items()):
        print(f"  vi du {d} bit: {e[0]} ({e[1]}) ~ {e[2]} ({e[3]})")
    by = defaultdict(list)
    for r in rows:
        if r.get("frame") is not None and r["run"]:
            by[r["run"]].append(r)
    gaps = []
    for v in by.values():
        v.sort(key=lambda x: x["frame"])
        gaps += [(b["frame"] - a["frame"], a["role"], b["role"]) for a, b in zip(v, v[1:]) if a["role"] != b["role"]]
    near = [x for x in gaps if x[0] <= 30]
    print(f"khung ke nhau KHAC tap (cung luot): n {len(gaps)} | khoang nho nhat {min(x[0] for x in gaps)} | <= 30 khung: {len(near)} {near}")


if __name__ == "__main__":
    main()
