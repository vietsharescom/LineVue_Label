#!/usr/bin/env python3
"""Kiem quy dinh tai lieu LVL (docs/iso/AIMS_MANUAL.md §9).
  python scripts/check_docs.py           -> 0 = sach, 1 = co vi pham
  python scripts/check_docs.py --index   -> sinh lai docs/records/INDEX.md roi kiem
Kiem: ten + header tung loai ho so (§4, §5); truy vet SRS <-> FID; docs/iso chi chua tai lieu nen (§1); thu muc con docs/records dung loai;
lien ket tuong doi khong hong; moi tep dang ky o §6 (khong mo coi); COPY_MANIFEST phu moi tep nguon; moi hinh fig/ duoc lien ket;
INDEX khop dia; khong ten cam."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ISO_ALLOWED = {"SRS.md", "SOFTWARE_ARCHITECTURE.md", "AIMS_MANUAL.md", "fig"}
LIVING = ["CLAUDE.md", "README.md", "PROJECT_STATUS.md", "docs/iso/SRS.md", "docs/iso/SOFTWARE_ARCHITECTURE.md", "docs/iso/AIMS_MANUAL.md"]
SOURCE_DIRS = ("source",)
VER = r"(_v\d+\.\d+)?"
CODED = {  # thu muc -> (mau ten, loai, can Truy vet)
    "docs/features": (re.compile(r"^LVL-FID-\d{3}_\d{8}_[A-Z0-9_]+\.md$"), "FID", True),
    "docs/records/decisions": (re.compile(rf"^LVL-DEC-\d{{3}}_\d{{8}}_[A-Z0-9_]+{VER}\.(md|docx|pdf)$"), "DEC", True),
    "docs/records/sessions": (re.compile(r"^LVL-SES-\d{8}-\d{2}\.md$"), "SES", False),
    "docs/records/daily": (re.compile(r"^LVL-DAY-\d{8}\.md$"), "DAY", False),
    "docs/records/meetings": (re.compile(r"^LVL-MOM-\d{8}-\d{2}\.md$"), "MOM", False),
    "docs/records/consultations": (re.compile(r"^LVL-CONS-\d{3}_\d{8}_[A-Z0-9_]+\.md$"), "CONS", False),
    "docs/records/datasets": (re.compile(r"^LVL-DS-\d{3}_\d{8}_[A-Z0-9_]+\.md$"), "DS", False),
    "docs/records/references": (re.compile(r"^LVL-REF-\d{3}_\d{8}_[A-Z0-9_]+\.md$"), "REF", False),
}
FOLDER_CODED = {  # ho so dang THU MUC (AIMS_MANUAL §13.1): thu muc -> (mau ten thu muc, loai)
    "experiments": (re.compile(r"^LVL-EXP-\d{3}_\d{8}_[A-Z0-9_]+$"), "EXP"),
    "docs/records/reports": (re.compile(r"^LVL-RPT-\d{3}_\d{8}_[A-Z0-9_]+$"), "RPT"),
}
RECORD_SUBDIRS = {"sessions", "daily", "reports", "decisions", "meetings", "consultations", "datasets", "references", "sent", "Andy_Note", *SOURCE_DIRS}
RECORD_ROOT_FILES = {"COPY_MANIFEST.md", "NAME_MAP.md", "INDEX.md"}
SKIP_NAMES = {".gitkeep", "FID_TEMPLATE.md", "CONS_TEMPLATE.md", "CONS_CONTEXT_LINEVUE.md", "DS_TEMPLATE.md", "REF_TEMPLATE.md", "EXP_TEMPLATE.md"}
GEN_HEAD_RE = re.compile(r"^ID: LVL-(DS|REF)-\d{3} \| Version: v\d+\.\d+ \| Status: (DRAFT|APPROVED|DONE|SUPERSEDED)\b.*\| Date: \d{4}-\d{2}-\d{2}")
HEAD_RE = re.compile(r"^ID: LVL-(FID|EXP|RPT|DEC)-\d{3} \| Version: v\d+\.\d+ \| Status: (DRAFT|APPROVED|DONE|SUPERSEDED)\b.*\| Date: \d{4}-\d{2}-\d{2}")
CONS_HEAD_RE = re.compile(r"^ID: LVL-CONS-\d{3} \| Version: v\d+\.\d+ \| Status: (DRAFT|APPROVED|DONE|SUPERSEDED)\b.*\| Date: \d{4}-\d{2}-\d{2}")
CONS_SECTIONS = ("## 1. Câu hỏi", "## 2. Bảng đối chiếu", "## 3. Kết luận", "## 4. Không nhận")
SIMPLE_HEAD_RE = re.compile(r"^ID: LVL-(SES-\d{8}-\d{2}|DAY-\d{8}|MOM-\d{8}-\d{2}) \| Date: \d{4}-\d{2}-\d{2}")
SRS_ID_RE = re.compile(r"\bSRS-[A-Z0-9]+-\d{3}\b")
FID_ID_RE = re.compile(r"\bLVL-FID-\d{3}\b")
LINK_RE = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
EXP_DOCX_RE = re.compile(r"^report_v\d+\.\d+(_EN)?\.docx$")
BANNED = re.compile(r"(?i)(master|final|synthesis|_new\b|copy)")


def _txt(p: Path) -> str:
    return p.read_text(encoding="utf-8-sig") if p.exists() else ""


def tracked_files(root: Path) -> list:
    """Tep git theo doi + tep moi chua ignore; khong co git -> quet thu muc (tru .git, data, models, experiments, cache)."""
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, text=True, encoding="utf-8", check=True)
        files = [l.strip() for l in r.stdout.splitlines() if l.strip()]
        if files:
            return sorted(f for f in files if (root / f).exists())
    except (OSError, subprocess.CalledProcessError):
        pass
    skip = {".git", "data", "models", "experiments", "__pycache__", ".pytest_cache"}
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() and not skip & set(p.relative_to(root).parts))


def registry(root: Path) -> list:
    """Duong dan dang ky o AIMS_MANUAL §6 (cot 1 cua bang). Muc khong co '/' trong cung o ke thua thu muc cua muc dau."""
    text = _txt(root / "docs/iso/AIMS_MANUAL.md")
    m = re.search(r"^## 6\..*?(?=^## 7\.)", text, flags=re.S | re.M)
    out = []
    for line in (m.group(0) if m else "").splitlines():
        if not line.startswith("| `"):
            continue
        cell = line.split("|")[1]
        items = re.findall(r"`([^`]+)`", cell)
        base = ""
        for it in items:
            it = it.strip()
            if "/" in it.rstrip("/"):
                base = it.rsplit("/", 1)[0] + "/" if not it.endswith("/") else it.rstrip("/").rsplit("/", 1)[0] + "/"
                out.append(it)
            elif base and not it.startswith("."):
                out.append(base + it)
            else:
                out.append(it)
    return out


def registered(rel: str, reg: list) -> bool:
    for r in reg:
        if r.endswith("/") and (rel.startswith(r) or rel.startswith(r.rstrip("/"))):
            return True
        if rel == r or rel.startswith(r.rstrip("/") + "/"):
            return True
    return False


MONTHLY = {"docs/records/sessions", "docs/records/daily"}   # ho so bat bien chia thu muc thang YYYY-MM (AIMS_MANUAL §4)
MONTH_RE = re.compile(r"^\d{4}-\d{2}$")


def _entries(root: Path, d: str) -> list:
    """Tep ho so trong thu muc loai d; loai MONTHLY thi lay trong cac thu muc thang."""
    base = root / d
    if not base.exists():
        return []
    if d in MONTHLY:
        return sorted(p for m in base.iterdir() if m.is_dir() for p in m.iterdir())
    return sorted(base.glob("*"))


def collect_coded(root: Path) -> list:
    """[(dir, path, kind, needs_trace)] cho moi ho so co ma (dung ten)."""
    out = []
    for d, (rx, kind, trace) in CODED.items():
        for p in _entries(root, d):
            if p.is_file() and p.name not in SKIP_NAMES and rx.match(p.name):
                out.append((d, p, kind, trace))
    return out


def collect_folders(root: Path) -> list:
    """[(dir, thu_muc, kind)] cho ho so dang thu muc (EXP, RPT) dung ten."""
    out = []
    for d, (rx, kind) in FOLDER_CODED.items():
        for p in sorted((root / d).glob("*")) if (root / d).exists() else []:
            if p.is_dir() and rx.match(p.name):
                out.append((d, p, kind))
    return out


def verdict(readme: str) -> str:
    """Ket luan muc 5 cua README thi nghiem: DAT / KHONG DAT / '' (chua co)."""
    m = re.search(r"^## 5\.[^\n]*\n(.*?)(?=^## |\Z)", readme, flags=re.S | re.M)   # chi lay THAN muc 5, bo dong tieu de mau
    body = m.group(1).upper() if m else ""
    if "KHÔNG ĐẠT" in body:
        return "KHÔNG ĐẠT"
    return "ĐẠT" if "ĐẠT" in body else ""


def build_index(root: Path) -> str:
    rel_base = root / "docs/records"
    items = [(kind, p, p.name) for _, p, kind, _ in collect_coded(root) if p.suffix == ".md"] + \
            [(kind, p / "README.md", p.name + "/") for _, p, kind in collect_folders(root)]
    rows = []
    for kind, p, label in items:
        text = _txt(p)
        lines = text.splitlines()
        title = lines[0].lstrip("# ").strip() if lines else ""
        head = lines[1] if len(lines) > 1 else ""
        ver = (re.search(r"Version: (v\d+\.\d+)", head) or [None, ""])[1]
        stat = (re.search(r"Status: (\w+)", head) or [None, ""])[1]
        date = (re.search(r"Date: (\d{4}-\d{2}-\d{2})", head) or [None, ""])[1]
        concl = (verdict(text) or "—") if kind == "EXP" else ""
        target = p.parent if p.name == "README.md" else p
        relp = target.relative_to(root).as_posix()
        rel = relp[len("docs/records/"):] if relp.startswith("docs/records/") else "../../" + relp
        rows.append(f"| {kind} | {title.replace('|', '/')} | {ver} | {stat} | {concl} | {date} | [{label}]({rel}) |")
    return ("# INDEX — chỉ mục hồ sơ LVL (TỰ SINH — không sửa tay)\n"
            "Sinh bằng `python scripts/check_docs.py --index` (docs/iso/AIMS_MANUAL.md §4, §9, §13). Số kế tiếp mỗi loại = số lớn nhất + 1. "
            "Cột Kết luận = sổ kết quả thí nghiệm (§13.1 E6).\n\n"
            "| Loại | Tiêu đề | Version | Status | Kết luận | Date | Tệp |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows) + ("\n" if rows else ""))


def check(root: Path = ROOT) -> list:
    errs = []
    srs_text = _txt(root / "docs/iso/SRS.md")
    srs_ids = set(re.findall(r"^\| (SRS-[A-Z0-9]+-\d{3}) \|", srs_text, flags=re.M))
    if not srs_ids:
        errs.append("SRS: khong tim thay dong yeu cau nao (| SRS-… |)")

    iso = root / "docs/iso"
    for p in sorted(iso.iterdir()) if iso.exists() else []:
        if p.name not in ISO_ALLOWED:
            errs.append(f"docs/iso: tep khong thuoc bo tai lieu nen (AIMS_MANUAL §1): {p.name}")

    for d, (rx, kind, _) in CODED.items():
        for p in _entries(root, d):
            if p.is_file() and p.name not in SKIP_NAMES and not rx.match(p.name):
                errs.append(f"{d}: ten sai mau {kind} (AIMS_MANUAL §4–5): {p.name}")
        if d in MONTHLY and (root / d).exists():
            for p in sorted((root / d).iterdir()):
                if p.is_file() and p.name != ".gitkeep":
                    errs.append(f"{d}: tep phai nam trong thu muc thang YYYY-MM/: {p.name}")
                elif p.is_dir() and not MONTH_RE.match(p.name):
                    errs.append(f"{d}: thu muc thang sai mau YYYY-MM: {p.name}")
                elif p.is_dir():
                    for f in p.iterdir():
                        m8 = re.search(r"(\d{8})", f.name)
                        if m8 and f"{m8.group(1)[:4]}-{m8.group(1)[4:6]}" != p.name:
                            errs.append(f"{d}/{p.name}: {f.name} khong cung thang voi thu muc")
    rdir = root / "docs/records"
    for p in sorted(rdir.iterdir()) if rdir.exists() else []:
        if p.is_dir() and p.name not in RECORD_SUBDIRS:
            errs.append(f"docs/records: thu muc con khong thuoc loai §6: {p.name}")
        if p.is_file() and p.name not in RECORD_ROOT_FILES | {".gitkeep"}:
            errs.append(f"docs/records: tep khong duoc dat o goc records (dat vao thu muc loai): {p.name}")

    coded = collect_coded(root)
    fids = {p.name[:11] for d, p, kind, _ in coded if kind == "FID"}
    for d, p, kind, trace in coded:
        if p.suffix != ".md":
            continue
        lines = _txt(p).splitlines()
        if trace:
            if len(lines) < 2 or not HEAD_RE.match(lines[1]):
                errs.append(f"{p.name}: dong 2 phai la 'ID: LVL-{kind}-NNN | Version: vX.Y | Status: … | Date: YYYY-MM-DD'")
            if len(lines) < 3 or not lines[2].startswith("Truy vết:"):
                errs.append(f"{p.name}: dong 3 phai la 'Truy vết: SRS-…'")
                continue
            refs = SRS_ID_RE.findall(lines[2])
            if not refs:
                errs.append(f"{p.name}: 'Truy vết' khong co ma SRS nao")
            errs += [f"{p.name}: ma {r} khong co trong docs/iso/SRS.md" for r in refs if r not in srs_ids]
            if kind == "EXP" and not re.search(r"\bV[0-3]\b", _txt(p)):
                errs.append(f"{p.name}: bao cao thi nghiem phai ghi muc bang chung V0–V3 cho so lieu (AIMS_MANUAL §8 O01)")
        elif kind == "CONS":
            body = _txt(p)
            if len(lines) < 2 or not CONS_HEAD_RE.match(lines[1]):
                errs.append(f"{p.name}: dong 2 phai la 'ID: LVL-CONS-NNN | Version: vX.Y | Status: … | Date: YYYY-MM-DD'")
            errs += [f"{p.name}: thieu muc '{h}' (AIMS_MANUAL §12)" for h in CONS_SECTIONS if h not in body]
            raw = p.parent / p.name[:12]
            if "Status: DONE" in (lines[1] if len(lines) > 1 else "") and not (raw.is_dir() and any(raw.iterdir())):
                errs.append(f"{p.name}: DONE nhung thieu thu muc nguyen van {raw.name}/ (AIMS_MANUAL §12 C3)")
        elif kind in ("DS", "REF"):
            if len(lines) < 2 or not GEN_HEAD_RE.match(lines[1]):
                errs.append(f"{p.name}: dong 2 phai la 'ID: LVL-{kind}-NNN | Version: vX.Y | Status: … | Date: YYYY-MM-DD'")
        elif len(lines) < 2 or not SIMPLE_HEAD_RE.match(lines[1]):
            errs.append(f"{p.name}: dong 2 phai la 'ID: LVL-{kind}-… | Date: YYYY-MM-DD'")

    # ho so dang thu muc (§13.1): ten thu muc, README header + Truy vet, DONE -> RUN_INFO + ket luan, hinh duoc lien ket
    folders = collect_folders(root)
    for d, (rx, kind) in FOLDER_CODED.items():
        for p in sorted((root / d).glob("*")) if (root / d).exists() else []:
            if p.is_dir() and not rx.match(p.name):
                errs.append(f"{d}: thu muc sai mau LVL-{kind}-NNN_YYYYMMDD_TEN: {p.name}")
            if p.is_file() and p.name not in SKIP_NAMES:
                errs.append(f"{d}: chi chua thu muc theo ma (va mau): {p.name}")
    for d, p, kind in folders:
        readme = p / "README.md"
        text = _txt(readme)
        lines = text.splitlines()
        if not readme.exists():
            errs.append(f"{p.name}: thieu README.md")
            continue
        if len(lines) < 2 or not HEAD_RE.match(lines[1]) or not lines[1].startswith(f"ID: {p.name[:11]} "):
            errs.append(f"{p.name}/README.md: dong 2 phai la 'ID: {p.name[:11]} | Version: vX.Y | Status: … | Date: YYYY-MM-DD'")
        refs = SRS_ID_RE.findall(lines[2]) if len(lines) > 2 and lines[2].startswith("Truy vết:") else []
        if not refs:
            errs.append(f"{p.name}/README.md: dong 3 phai la 'Truy vết: SRS-…'")
        errs += [f"{p.name}/README.md: ma {r} khong co trong docs/iso/SRS.md" for r in refs if r not in srs_ids]
        if kind == "EXP" and len(lines) > 1 and "Status: DONE" in lines[1]:
            if not (p / "RUN_INFO.json").exists():
                errs.append(f"{p.name}: DONE nhung thieu RUN_INFO.json (chay bang scripts/run_exp.py — §13.1 E3)")
            if not verdict(text):
                errs.append(f"{p.name}: DONE nhung muc 5 chua ghi ket luan ĐẠT / KHÔNG ĐẠT (§13.1)")
            if not re.search(r"\bV[0-3]\b", text):
                errs.append(f"{p.name}: so lieu phai ghi muc V0–V3 (§13.1 E5, §8 O01)")
            for need in ("config.yaml", "results"):                     # E7: DONE => du bo
                if not (p / need).exists():
                    errs.append(f"{p.name}: DONE nhung thieu {need} (§13.1 E7)")
            ver = re.search(r"Version: (v\d+\.\d+)", lines[1])
            if ver and not any((p / f"report_{ver.group(1)}{s}.docx").exists() for s in ("", "_EN")):
                errs.append(f"{p.name}: DONE nhung thieu report_{ver.group(1)}.docx dung version README (§13.1 E7)")
        if kind == "EXP":                                                  # E8: Word trong EXP chi ten report_vX.Y[_EN]
            for f in sorted(p.glob("*.docx")):
                if not f.name.startswith("~$") and not EXP_DOCX_RE.match(f.name):
                    errs.append(f"{p.name}: Word sai ten (chi report_vX.Y[_EN].docx; bao cao hop -> reports, ban da gui -> sent — §13.1 E8): {f.name}")
        for f in sorted((p / "figs").glob("*")) if (p / "figs").exists() else []:
            if f"figs/{f.name}" not in text:
                errs.append(f"{p.name}: hinh figs/{f.name} khong duoc README lien ket (§13.1 E5)")

    for line in srs_text.splitlines():
        if line.startswith("| SRS-"):
            errs += [f"SRS: {line.split('|')[1].strip()} tro toi {f} nhung khong co tep FID" for f in FID_ID_RE.findall(line) if f not in fids]

    link_docs = LIVING + [p.relative_to(root).as_posix() for _, p, _, _ in coded if p.suffix == ".md"] + \
        [(p / "README.md").relative_to(root).as_posix() for _, p, _ in folders if (p / "README.md").exists()] + \
        [f"docs/records/{n}" for n in ("COPY_MANIFEST.md", "NAME_MAP.md", "INDEX.md")]
    for rel in link_docs:
        p = root / rel
        if not p.exists():
            errs.append(f"thieu tai lieu: {rel}")
            continue
        for m in LINK_RE.finditer(_txt(p)):
            target = m.group(1)
            if re.match(r"^[a-z]+:", target):
                continue
            if not (p.parent / target).exists():
                errs.append(f"{rel}: lien ket hong -> {target}")

    files = tracked_files(root)
    reg = registry(root)
    if not reg:
        errs.append("AIMS_MANUAL §6: khong doc duoc bang dang ky duong dan")
    else:
        errs += [f"tep mo coi (khong dang ky o AIMS_MANUAL §6): {f}" for f in files if not registered(f, reg)]

    manifest = _txt(root / "docs/records/COPY_MANIFEST.md")
    for f in files:
        parts = f.split("/")
        if len(parts) > 3 and parts[:2] == ["docs", "records"] and parts[2] in SOURCE_DIRS and f not in manifest:
            errs.append(f"tep nguon chua co dong trong COPY_MANIFEST: {f}")
    sad = _txt(root / "docs/iso/SOFTWARE_ARCHITECTURE.md")
    figdir = root / "docs/iso/fig"
    for p in sorted(figdir.glob("*")) if figdir.exists() else []:
        if f"fig/{p.name}" not in sad:
            errs.append(f"hinh khong duoc SOFTWARE_ARCHITECTURE lien ket: docs/iso/fig/{p.name}")

    idx = root / "docs/records/INDEX.md"
    if _txt(idx) != build_index(root):
        errs.append("docs/records/INDEX.md lech dia — chay: python scripts/check_docs.py --index")

    for f in files:
        parts = f.split("/")
        if len(parts) > 2 and parts[:2] == ["docs", "records"] and parts[2] in SOURCE_DIRS:
            continue
        name = parts[-1]
        if name in RECORD_ROOT_FILES:
            continue
        if BANNED.search(Path(name).stem):
            errs.append(f"ten cam (master/final/synthesis/new/copy): {f}")
    errs += data_store_stale(root)
    return errs


# Kho du lieu LineVue (ngoai git) — AIMS_MANUAL §13.2, Andy #1951: nhan / split / ban chup CVAT moi hon Excel -> phai sinh lai
DATA_OUT = {"human_labels_all.jsonl", "human_images_all.csv", "human_labels_summary.json", "image_purpose.json", "clean_confirmed.json"}


def data_store_stale(root: Path) -> list:
    d = root / "projects/linevue/data"
    xlsx = d / "LINEVUE_DATA_TABLE.xlsx"
    if not xlsx.exists():                       # may khong co du lieu khach (laptop / test) -> bo qua
        return []
    t0 = xlsx.stat().st_mtime + 1
    inputs = [p for p in (d / "labels").rglob("*.json") if p.name not in DATA_OUT] + list((d / "splits").glob("*.json")) + \
        list((root / "projects/linevue/handover").glob("*.json"))
    snap = d / "cvat_snapshot"
    if snap.exists():
        inputs += [p / "index.json" for p in snap.iterdir() if (p / "index.json").exists()]
    newer = sorted(p.relative_to(root).as_posix() for p in inputs if p.stat().st_mtime > t0)
    if newer:
        return [f"kho du lieu LineVue cu hon {len(newer)} tep nhan / split (vd {newer[0]}) — chay: python projects/linevue/data/rebuild_data_store.py "
                "[--pull] roi cap nhat LINEVUE_DATA_REPORT.md (AIMS_MANUAL §13.2)"]
    return []


def main(argv) -> int:
    if "--index" in argv:
        (ROOT / "docs/records/INDEX.md").write_text(build_index(ROOT), encoding="utf-8")
        print("da sinh docs/records/INDEX.md")
    errs = check()
    for e in errs:
        print("VI PHAM:", e)
    print(f"check_docs: {len(errs)} vi pham")
    return 1 if errs else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
