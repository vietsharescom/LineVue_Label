#!/usr/bin/env python3
"""QD 65 (Andy #1025): chon MU ~50 anh LineVue lam TEST BAN GIAO (SRS-P1-001). Chi doc manifest phep chia v4 (role, nhan khach,
don vi, sha256) — KHONG mo anh, KHONG chay model. Lay tu phan khoa `test` (de thi inspection_14); can good / anomaly; moi don vi
doc lap toi da 1 anh (thieu don vi moi lay anh thu 2, ghi ro); seed co dinh. Ghi projects/linevue/handover/handover50_v1.json
(ngoai git) — da co thi KHONG ghi de. Chay tu goc repo: python scripts/linevue_handover50.py"""
import hashlib
import json
import random
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAN = ROOT / "projects/linevue/split/v4/manifest.json"
OUT = ROOT / "projects/linevue/handover/handover50_v1.json"
SEED, PER_LABEL, ROLE = 20261019, 25, "test"


def pick(rows, n, rng):
    by_unit = defaultdict(list)
    for r in rows:
        by_unit[r.get("physical_unit_id") or r.get("group_id") or r["image_id"]].append(r)
    units = sorted(by_unit)
    rng.shuffle(units)
    out, rnd = [], 0
    while len(out) < n and any(by_unit[u] for u in units):
        for u in units:
            if len(out) >= n:
                break
            imgs = sorted(by_unit[u], key=lambda r: r["image_id"])
            if imgs:
                r = imgs.pop(rng.randrange(len(imgs)))
                by_unit[u] = imgs
                out.append({**r, "_round": rnd})
        rnd += 1
    return out


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} da co — khong chon lai (QD 65: mot lan)")
    man = json.loads(MAN.read_text(encoding="utf-8"))
    rows = [r for r in man if r.get("role") == ROLE]
    rng = random.Random(SEED)
    sel = []
    for lab in ("anomaly", "good"):
        sel += pick([r for r in rows if r.get("label") == lab], PER_LABEL, rng)
    items = [{"image_id": r["image_id"], "sha256": r["sha256"], "label_khach": r["label"], "unit": r.get("physical_unit_id"),
              "group_id": r.get("group_id"), "run": r.get("run"), "path": r.get("path"), "vong_chon": r["_round"]} for r in sel]
    body = {"qd": "QD 65 (Andy #1025)", "srs": "SRS-P1-001", "muc_dich": "test ban giao — chi chay mot lan khi ban giao",
            "nguon": "projects/linevue/split/v4/manifest.json role=test (de thi inspection_14)",
            "manifest_sha256": hashlib.sha256(MAN.read_bytes()).hexdigest(), "seed": SEED, "per_label": PER_LABEL,
            "cach_chon": "mu: chi doc role / nhan khach / don vi / sha256; moi don vi toi da 1 anh truoc khi lay anh thu 2",
            "chon_luc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "n": len(items),
            "n_don_vi": len({i["unit"] for i in items}), "items": items}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: body[k] for k in ("n", "n_don_vi", "seed")} | {
        "anomaly": sum(i["label_khach"] == "anomaly" for i in items), "good": sum(i["label_khach"] == "good" for i in items),
        "vong_2": sum(i["vong_chon"] > 0 for i in items), "out": str(OUT),
        "sha256_tep": hashlib.sha256(OUT.read_bytes()).hexdigest()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
