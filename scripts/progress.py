#!/usr/bin/env python3
"""Theo doi tien do (QD 57): doc README EXP + FID trong repo + configs/pipeline_map.yaml -> SINH
  (1) khoi tu dong trong docs/records/reports/LVL-RPT-018_*/README.md (giua 2 dau AUTO)
  (2) docs/records/reports/LVL-RPT-018_*/pipeline.html (dang artifact)
Khong ai sua tay 2 ban nay. So / phien ban / trang thai lay tu README; trang thai buoc + ghi chu lay tu pipeline_map.yaml.
  python scripts/progress.py            # sinh lai
  python scripts/progress.py --check    # chi kiem: loi -> ma thoat 1 (test_progress goi)
  python scripts/progress.py --plan     # in KE HOACH (viec chua xong) ra man hinh — lenh `start` goi (Andy #1761 "khong bi quen")
Kiem: EXP DONE ma bang §0 con "chua chay" / "(dien" · EXP / FID chua co trong ban do · ban do tro toi ma khong co tep · ban sinh cu
  · ke_hoach: trang_thai sai · tro toi buoc / EXP / FID khong co · viec chua xong thieu `ai` / `tiep_theo`."""
import html
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "configs" / "pipeline_map.yaml"
RPT = next((ROOT / "docs" / "records" / "reports").glob("LVL-RPT-018_*"), None)
BEGIN = "<!-- AUTO:BEGIN — sinh bởi scripts/progress.py, không sửa tay -->"
END = "<!-- AUTO:END -->"
HEAD = re.compile(r"Version: (v[\d.]+) \| Status: (\w+).*?\| Date: (\d{4}-\d{2}-\d{2})")
STALE_RE = re.compile(r"chưa chạy|\(điền", re.I)
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
STATE = {"ok": ("✅", "đã làm, có số"), "mot_phan": ("⚠️", "một phần / số yếu"), "chua": ("❌", "chưa làm")}
PLAN_STATE = {"dang": ("▶", "đang làm"), "tiep": ("⏭", "làm tiếp"), "cho_andy": ("⏳", "chờ Andy"),
              "sau": ("…", "sau"), "xong": ("✅", "xong")}


def _clean(s, n=260):
    s = LINK.sub(r"\1", s).replace("**", "").replace("`", "").replace("\\|", "|").strip(" |")
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def _row(sec, label):
    for line in sec.splitlines():
        if line.startswith(f"| {label} |"):
            return line.split("|", 2)[2].rsplit("|", 1)[0].strip()
    return None


def _section(text, num):
    m = re.search(rf"^## {num}\.(.*?)(?=^## \d)", text, re.M | re.S)
    return m.group(1) if m else ""


def read_doc(path, kind):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    m = HEAD.search(lines[1]) if len(lines) > 1 else None
    code = path.parent.name[4:11] if kind == "EXP" else path.name[4:11]
    title = lines[0].lstrip("# ").split("—", 1)[-1].strip() if lines else ""
    d = {"code": code, "kind": kind, "title": _clean(title, 140), "version": m.group(1) if m else "?",
         "status": m.group(2) if m else "?", "date": m.group(3) if m else "", "summary": "", "stale_s0": False}
    if kind == "EXP":
        s0 = _section(text, 0)
        res = _row(s0, "Độ chính xác") or _row(s0, "Kết quả")
        if res and not STALE_RE.search(res):
            d["summary"] = _clean(res)
        else:
            s5 = _section(text, 5)
            first = next((l for l in s5.splitlines()[1:] if l.strip() and not l.startswith("|---")), "")
            d["summary"] = _clean(first) if first else _clean(res or "")
        d["stale_s0"] = d["status"] == "DONE" and bool(res) and bool(STALE_RE.search(res))
    return d


def collect():
    docs = {}
    for p in sorted((ROOT / "experiments").glob("LVL-EXP-*/README.md")):
        d = read_doc(p, "EXP")
        docs[d["code"]] = d
    for p in sorted((ROOT / "docs" / "features").glob("LVL-FID-*.md")):
        d = read_doc(p, "FID")
        docs[d["code"]] = d
    return docs


def problems(docs, pmap):
    out = [f"{c}: README DONE nhưng bảng §0 còn 'chưa chạy' / '(điền'" for c, d in sorted(docs.items()) if d["stale_s0"]]
    used = {c for t in pmap["tang"] for b in t["buoc"] for c in b["fid"] + b["exp"]}
    out += [f"{c}: chưa có trong configs/pipeline_map.yaml" for c in sorted(docs) if c not in used]
    out += [f"pipeline_map: {c} không có tệp" for c in sorted(used) if c not in docs]
    out += [f"pipeline_map: bước {b['id']} trang_thai '{b['trang_thai']}' sai" for t in pmap["tang"] for b in t["buoc"]
            if b["trang_thai"] not in STATE]
    steps = {b["id"] for t in pmap["tang"] for b in t["buoc"]}
    for k in pmap.get("ke_hoach", []):
        if k.get("trang_thai") not in PLAN_STATE:
            out.append(f"ke_hoach {k.get('id')}: trang_thai '{k.get('trang_thai')}' sai")
        out += [f"ke_hoach {k.get('id')}: bước {s} không có" for s in k.get("buoc", []) if s not in steps]
        out += [f"ke_hoach {k.get('id')}: {c} không có tệp" for c in k.get("lien_quan", []) if c not in docs]
        if k.get("trang_thai") != "xong" and not (k.get("ai") and k.get("tiep_theo")):
            out.append(f"ke_hoach {k.get('id')}: việc chưa xong phải có `ai` + `tiep_theo`")
    return out


def open_plan(pmap):
    return [k for k in pmap.get("ke_hoach", []) if k["trang_thai"] != "xong"]


def counts(docs):
    fid = [d for d in docs.values() if d["kind"] == "FID"]
    exp = [d for d in docs.values() if d["kind"] == "EXP"]
    by = lambda L, s: sum(d["status"] == s for d in L)  # noqa: E731
    return {"fid": len(fid), "fid_ok": by(fid, "APPROVED"), "exp": len(exp), "exp_done": by(exp, "DONE"),
            "exp_appr": by(exp, "APPROVED"), "exp_draft": by(exp, "DRAFT"), "exp_sup": by(exp, "SUPERSEDED"),
            "date": max((d["date"] for d in docs.values() if d["date"]), default="")}


def build_md(docs, pmap):
    c = counts(docs)
    out = [BEGIN, "", f"### Tổng (tự đếm từ README — đến {c['date']})",
           f"FID: **{c['fid_ok']} / {c['fid']} APPROVED** · EXP: **{c['exp_done']} DONE** · {c['exp_appr']} APPROVED (đang chạy) · "
           f"{c['exp_draft']} DRAFT · {c['exp_sup']} SUPERSEDED (tổng {c['exp']})", ""]
    if pmap.get("ke_hoach"):
        out += [f"### Kế hoạch — việc tiếp (configs/pipeline_map.yaml `ke_hoach`, cập nhật {pmap.get('ke_hoach_ngay', '?')})",
                "| # | Việc | | Ai | Bước tiếp theo / điều kiện | Liên quan |", "|---|---|---|---|---|---|"]
        for k in pmap["ke_hoach"]:
            rel = " · ".join(k.get("lien_quan", []) + k.get("buoc", [])) or "—"
            out.append(f"| {k['id']} | {k['viec']} | {PLAN_STATE[k['trang_thai']][0]} {PLAN_STATE[k['trang_thai']][1]} | "
                       f"{k.get('ai', '—')} | {k.get('tiep_theo', '—')} | {rel} |".replace("\n", " "))
        out.append("")
    for t in pmap["tang"]:
        n = {k: sum(b["trang_thai"] == k for b in t["buoc"]) for k in STATE}
        out += [f"### {t['ten']}", f"✅ {n['ok']} · ⚠️ {n['mot_phan']} · ❌ {n['chua']} bước", "",
                "| Bước | | FID | Thí nghiệm — số chính (tự lấy từ README) | Còn thiếu / ghi chú |", "|---|---|---|---|---|"]
        for b in t["buoc"]:
            fid = " · ".join(f"{x} {docs[x]['version']} {docs[x]['status']}" for x in b["fid"] if x in docs) or "—"
            exps = "<br>".join(f"**{x}** {docs[x]['version']} {docs[x]['status']}: {docs[x]['summary']}".replace("|", "/")
                               for x in b["exp"] if x in docs) or "—"
            out.append(f"| {b['ten']} | {STATE[b['trang_thai']][0]} | {fid} | {exps} | {b['thieu'].replace('|', '/')} |")
        out.append("")
    out.append(END)
    return "\n".join(out)


CSS = """
:root{--bg:#f6f7f5;--panel:#ffffff;--fg:#1d2420;--muted:#5d6a63;--line:#d9dfdb;--accent:#2f6f5e;
--ok:#2e7d4f;--ok-bg:#e3f2e8;--part:#9a6a00;--part-bg:#fbf0d6;--no:#a33a32;--no-bg:#f8e1df;
--body:"Be Vietnam Pro",system-ui,sans-serif;--mono:"JetBrains Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121715;--panel:#1a211e;--fg:#e4ebe7;--muted:#9aa8a0;
--line:#2c3631;--accent:#7cc4ad;--ok:#7fd3a0;--ok-bg:#1f3a2a;--part:#e6c070;--part-bg:#3a3018;--no:#f0958c;--no-bg:#3d2220;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#121715;--panel:#1a211e;--fg:#e4ebe7;--muted:#9aa8a0;--line:#2c3631;--accent:#7cc4ad;
--ok:#7fd3a0;--ok-bg:#1f3a2a;--part:#e6c070;--part-bg:#3a3018;--no:#f0958c;--no-bg:#3d2220;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--body);font-size:14px;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto;padding-block:24px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));
padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:28px}
h1{font-size:1.6rem;margin:0;text-wrap:balance}h2{font-size:1.15rem;margin:0;text-wrap:balance}
.sub{color:var(--muted);margin:4px 0 0}.code{font-family:var(--mono);font-size:.82rem}
.tiles{display:flex;flex-wrap:wrap;gap:12px}.tile{background:var(--panel);border:1px solid var(--line);border-radius:8px;
padding:12px 16px;min-width:150px;flex:1}.tile b{display:block;font-size:1.5rem;font-variant-numeric:tabular-nums}
.tile span{color:var(--muted);font-size:.8rem;letter-spacing:.02em}
section{display:grid;gap:10px}.counts{color:var(--muted);font-size:.85rem}
.tbl{overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;min-width:760px}th,td{text-align:left;vertical-align:top;padding:9px 12px;border-top:1px solid var(--line)}
th{font-size:.75rem;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);border-top:0}
td.step{font-weight:600;min-width:170px}.pill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:.75rem;font-weight:600;white-space:nowrap}
.ok{color:var(--ok);background:var(--ok-bg)}.mot_phan{color:var(--part);background:var(--part-bg)}.chua{color:var(--no);background:var(--no-bg)}
tr.chua td.step{box-shadow:inset 3px 0 0 var(--no)}tr.mot_phan td.step{box-shadow:inset 3px 0 0 var(--part)}tr.ok td.step{box-shadow:inset 3px 0 0 var(--ok)}
.exp{margin:0 0 6px}.exp:last-child{margin:0}.st{font-family:var(--mono);font-size:.75rem;color:var(--muted)}
.note{color:var(--muted)}footer{color:var(--muted);font-size:.8rem}
a:focus-visible{outline:2px solid var(--accent)}
"""


def build_html(docs, pmap):
    e = html.escape
    c = counts(docs)
    parts = ['<title>LVL Pipeline Map</title><meta name="claude:viewport-fit-sides" content="cover">',
             '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/'
             'css2?family=Be+Vietnam+Pro:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap">',
             f"<style>{CSS}</style>", '<div class="wrap"><header><h1>Bản đồ pipeline LineVue_Label</h1>',
             f'<p class="sub">Sinh tự động từ README thí nghiệm / FID trong repo (scripts/progress.py, QĐ 57) — dữ liệu đến {e(c["date"])}. '
             'Số Hydro = nội bộ; số LineVue = dev, chưa mở hold / đề thi.</p></header>',
             '<div class="tiles">'
             f'<div class="tile"><b>{c["fid_ok"]} / {c["fid"]}</b><span>FID APPROVED</span></div>'
             f'<div class="tile"><b>{c["exp_done"]}</b><span>thí nghiệm DONE</span></div>'
             f'<div class="tile"><b>{c["exp_appr"]}</b><span>đang chạy (APPROVED)</span></div>'
             f'<div class="tile"><b>{c["exp_draft"]}</b><span>DRAFT chưa chạy</span></div></div>']
    if pmap.get("ke_hoach"):
        n = {s: sum(k["trang_thai"] == s for k in pmap["ke_hoach"]) for s in PLAN_STATE}
        parts.append(f'<section><h2>Kế hoạch — việc tiếp</h2><div class="counts">cập nhật {e(str(pmap.get("ke_hoach_ngay", "?")))} · '
                     + " · ".join(f'{PLAN_STATE[s][0]} {n[s]} {PLAN_STATE[s][1]}' for s in PLAN_STATE)
                     + '</div><div class="tbl"><table><thead><tr><th>#</th><th>Việc</th><th>Trạng thái</th><th>Ai</th>'
                     '<th>Bước tiếp theo / điều kiện</th><th>Liên quan</th></tr></thead><tbody>')
        for k in pmap["ke_hoach"]:
            s = k["trang_thai"]
            cls = {"xong": "ok", "dang": "mot_phan", "tiep": "mot_phan", "cho_andy": "chua", "sau": ""}[s]
            rel = "<br>".join(f'<span class="code">{e(x)}</span>' + (f' <span class="st">{e(docs[x]["version"])} {e(docs[x]["status"])}</span>'
                                                                   if x in docs else "") for x in k.get("lien_quan", [])) or "—"
            parts.append(f'<tr class="{cls}"><td class="code">{e(k["id"])}</td><td class="step">{e(k["viec"])}</td>'
                         f'<td><span class="pill {cls}">{PLAN_STATE[s][0]} {e(PLAN_STATE[s][1])}</span></td><td>{e(k.get("ai", "—"))}</td>'
                         f'<td class="note">{e(k.get("tiep_theo", "—"))}</td><td>{rel}</td></tr>')
        parts.append("</tbody></table></div></section>")
    for t in pmap["tang"]:
        n = {k: sum(b["trang_thai"] == k for b in t["buoc"]) for k in STATE}
        parts.append(f'<section><h2>{e(t["ten"])}</h2><div class="counts">✅ {n["ok"]} đã làm · ⚠️ {n["mot_phan"]} một phần · '
                     f'❌ {n["chua"]} chưa làm</div><div class="tbl"><table><thead><tr><th>Bước</th><th>Trạng thái</th><th>FID</th>'
                     '<th>Thí nghiệm — số chính</th><th>Còn thiếu</th></tr></thead><tbody>')
        for b in t["buoc"]:
            k = b["trang_thai"]
            fid = "<br>".join(f'<span class="code">{e(x)}</span> <span class="st">{e(docs[x]["version"])} {e(docs[x]["status"])}</span>'
                              for x in b["fid"] if x in docs) or "—"
            exps = "".join(f'<p class="exp"><span class="code"><b>{e(x)}</b></span> <span class="st">{e(docs[x]["version"])} '
                           f'{e(docs[x]["status"])}</span><br>{e(docs[x]["summary"])}</p>' for x in b["exp"] if x in docs) or "—"
            parts.append(f'<tr class="{k}"><td class="step">{e(b["ten"])}</td><td><span class="pill {k}">{STATE[k][0]} {e(STATE[k][1])}'
                         f'</span></td><td>{fid}</td><td>{exps}</td><td class="note">{e(b["thieu"])}</td></tr>')
        parts.append("</tbody></table></div></section>")
    parts.append('<footer>Nguồn: configs/pipeline_map.yaml (trạng thái bước + ghi chú) + README từng EXP / FID (phiên bản, trạng thái, '
                 'số chính). Không sửa trang này bằng tay — chạy lại scripts/progress.py.</footer></div>')
    return "\n".join(parts) + "\n"


def splice(readme_text, block):
    if BEGIN in readme_text and END in readme_text:
        a, rest = readme_text.split(BEGIN, 1)
        return a + block + rest.split(END, 1)[1]
    raise SystemExit("RPT-018 README thiếu dấu AUTO:BEGIN / AUTO:END")


def run(check=False):
    if RPT is None:
        return ["không tìm thấy thư mục LVL-RPT-018_*"]
    pmap = yaml.safe_load(MAP.read_text(encoding="utf-8"))
    docs = collect()
    errs = problems(docs, pmap)
    readme = RPT / "README.md"
    cur = readme.read_text(encoding="utf-8")
    new = splice(cur, build_md(docs, pmap))
    page = build_html(docs, pmap)
    hp = RPT / "pipeline.html"
    if check:
        if new != cur:
            errs.append("RPT-018 khối tự động cũ — chạy python scripts/progress.py")
        if not hp.exists() or hp.read_text(encoding="utf-8") != page:
            errs.append("pipeline.html cũ — chạy python scripts/progress.py (rồi đăng lại artifact)")
    else:
        if new != cur:
            readme.write_text(new, encoding="utf-8", newline="\n")
        if not hp.exists() or hp.read_text(encoding="utf-8") != page:
            hp.write_text(page, encoding="utf-8", newline="\n")
    return errs


if __name__ == "__main__":
    if "--plan" in sys.argv:
        pm = yaml.safe_load(MAP.read_text(encoding="utf-8"))
        print(f"KE HOACH (pipeline_map.yaml, cap nhat {pm.get('ke_hoach_ngay', '?')}) — viec chua xong:")
        for k in open_plan(pm):
            print(f"  {PLAN_STATE[k['trang_thai']][0]} {k['id']} [{k['ai']}] {k['viec']} -> {k['tiep_theo']}")
        sys.exit(0)
    chk = "--check" in sys.argv
    errs = run(check=chk)
    for x in errs:
        print("VI PHAM:", x)
    print(f"progress: {len(errs)} vi pham" + ("" if chk else " — da sinh RPT-018 + pipeline.html"))
    sys.exit(1 if errs else 0)
