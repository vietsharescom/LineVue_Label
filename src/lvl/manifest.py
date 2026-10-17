"""Manifest du lieu khach chi co nhan cap anh (anomaly / good) + nhom ung vien loi doc lap — LVL-FID-011 v1.0 S0-A.
Tu dong: sha256, dHash (gan trung), luot / khung tu ten tep, cum khung lien nhau -> group_id ung vien.
Doc lap THAT can nguoi / khach xac nhan -> independence_status = estimated (cum khung) / unknown (nhom phu khong luot / khung).
Phep chia dung lai lvl.split.Splitter (FID-009): don vi = group_id, mien = luot kiem tra, vung dem theo so khung.
@req D-06 D-07 D-08 SRS-CS-003 SRS-CS-012"""
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

GAP_FRAMES = 30            # khoang cach khung > 30 -> cum moi (RPT-012 §2.1: 107 cum; > 100: 100; > 300: 97)
NEAR_DUP_BITS = 4          # dHash 64 bit, Hamming <= 4 -> cap gan trung (chi bao cao, khong doi phep chia)

_NEW = re.compile(r"^val_(anomaly|normal)_new_inspection_(\d+)_(.+?)_f(\d+)_(\d+)$")
_OLD_VIDEO = re.compile(r"^val_(anomaly|normal)_old_old_video_(\d+)_.*_win_(\d{8})_.*_(unspecified|[a-z_]+?)_f(\d+)_(\d+)$")
_OLD_FOLDER = re.compile(r"^val_(anomaly|normal)_old_old_defect_folder_(.+?)_idx(\d+)_(\d+)$")


def parse_name(stem: str) -> dict:
    """Ten tep LineVue -> nhan anh, nguon, luot, loai loi ghi san, so khung. Khong khop mau -> source = 'unparsed'."""
    m = _NEW.match(stem)
    if m:
        lab, run, dtype, frame, idx = m.groups()
        return {"label": "anomaly" if lab == "anomaly" else "good", "source": "new_inspection", "run": f"inspection_{run}",
                "defect_type": dtype, "frame": int(frame), "idx": int(idx)}
    m = _OLD_VIDEO.match(stem)
    if m:
        lab, vid, date, dtype, frame, idx = m.groups()
        return {"label": "anomaly" if lab == "anomaly" else "good", "source": "old_video", "run": f"old_video_{vid}_{date}",
                "defect_type": dtype, "frame": int(frame), "idx": int(idx)}
    m = _OLD_FOLDER.match(stem)
    if m:
        lab, dtype, idx, _ = m.groups()
        return {"label": "anomaly" if lab == "anomaly" else "good", "source": "old_defect_folder", "run": "",
                "defect_type": dtype, "frame": None, "idx": int(idx)}
    return {"label": "", "source": "unparsed", "run": "", "defect_type": "", "frame": None, "idx": None}


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dhash(path, size: int = 8) -> str:
    """dHash 64 bit (PIL, khong can thu vien ngoai): anh xam (size+1) x size, so sanh diem ke ben."""
    im = Image.open(path).convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
    px = im.tobytes()
    bits = 0
    for r in range(size):
        for c in range(size):
            bits = (bits << 1) | (px[r * (size + 1) + c] > px[r * (size + 1) + c + 1])
    return f"{bits:0{size * size // 4}x}"


def assign_groups(rows: list, gap: int = GAP_FRAMES) -> None:
    """Gan group_id + independence_status tai cho. Nhom ung vien = (luot / video, nhan anh, cum khung cach nhau <= gap).
    FID-011 v1.2 (Andy #546 "khong co ly do gi tach ra unknown group"): MOI anh vao phep chia. Anh ten tep khong ghi
    luot / khung (old_defect_folder) -> mien 'old_defect_folder', moi anh mot nhom, no_run_frame = True,
    independence_status = 'unknown' (chi la thieu THONG TIN, khong phai anh kem gia tri)."""
    by_key = defaultdict(list)
    for r in rows:
        r["group_unknown"] = False                       # giu khoa cho manifest cu (v1 / v2); tu v1.2 luon False
        if r["run"] and r["frame"] is not None:
            r["no_run_frame"] = False
            by_key[(r["run"], r["label"])].append(r)
        else:
            r["run"] = r["run"] or r["source"]
            r["no_run_frame"] = True
            r["group_id"] = f"{r['run']}:{r['image_id']}"
            r["independence_status"] = "unknown"
    for (run, label), rs in sorted(by_key.items()):
        rs.sort(key=lambda r: (r["frame"], r["image_id"]))
        k, prev = 0, None
        for r in rs:
            if prev is not None and r["frame"] - prev > gap:
                k += 1
            prev = r["frame"]
            r["group_id"] = f"{run}:{'a' if label == 'anomaly' else 'g'}{k:03d}"
            r["independence_status"] = "estimated"


def near_duplicates(rows: list, bits: int = NEAR_DUP_BITS) -> list:
    """Cap anh gan trung (Hamming dHash <= bits) thuoc HAI nhom khac nhau — ung vien rò / cung loi vat ly."""
    vals = [(int(r["dhash"], 16), r) for r in rows if r.get("dhash")]
    out = []
    for i in range(len(vals)):
        a, ra = vals[i]
        for j in range(i + 1, len(vals)):
            b, rb = vals[j]
            if ra["group_id"] != rb["group_id"] and bin(a ^ b).count("1") <= bits:
                out.append((ra["image_id"], rb["image_id"], bin(a ^ b).count("1")))
    return out


def physical_units(rows: list, bits: int = 0) -> list:
    """Tang 3 (GPT r3): loi vat ly TAM = hop (union-find) cac group_id co cap anh dHash <= bits, ke ca khac luot.
    Chi gop, khong tach -> phep chia chat hon. Gan physical_unit_id + physical_status = 'unverified'; tra ve cac cap da dung."""
    parent = {}

    def find(u):
        parent.setdefault(u, u)
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    main = [r for r in rows if not r["group_unknown"]]
    pairs = near_duplicates(main, bits)
    gid = {r["image_id"]: r["group_id"] for r in main}
    for a, b, _ in pairs:
        ra, rb = find(gid[a]), find(gid[b])
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    for r in rows:
        if r["group_unknown"]:
            r["physical_unit_id"], r["physical_status"] = r["group_id"], "unknown"
        else:
            r["physical_unit_id"], r["physical_status"] = f"pu:{find(r['group_id'])}", "unverified"
    return pairs


def good_pool_of(unit_key: str, salt: str, hold_frac: float) -> str:
    """Be cua mot don vi `good` (FID-011 v2.0): hash don vi < hold_frac -> 'hold', con lai -> 'train'. hold_frac = 0 -> moi 'train'."""
    x = int(hashlib.sha256(f"{salt}|good|{unit_key}".encode()).hexdigest()[:15], 16) / 16 ** 15
    return "hold" if x < hold_frac else "train"


def splitter_images(rows: list, unit_field: str = "group_id", good_pool: str = "", salt: str = "",
                    good_hold_frac: float | None = None, no_run_frame_pool: str = "") -> list:
    """Dau vao Splitter.ingest (bo group_unknown — chi con o manifest cu v1 / v2).
    good_pool = 'train' (FID-003 v2.1 / FID-011 v1.3, Andy #552): moi anh `good` mang force_pool 'train'.
    good_hold_frac (FID-011 v2.0): anh `good` mang force_pool theo hash don vi -> ~good_hold_frac don vi good vao hold
    (be val + test chi so), con lai train. Nhom tron good + loi -> hash thuong; luot giu lai lam test van uu tien."""
    def fp(r):
        if no_run_frame_pool and r.get("no_run_frame"):          # FID-011 v2.2: anh khong luot / khung -> chi train
            return {"force_pool": no_run_frame_pool}
        if r["label"] != "good":
            return {}
        if good_hold_frac is not None:
            return {"force_pool": good_pool_of(r[unit_field], salt, good_hold_frac)}
        return {"force_pool": good_pool} if good_pool else {}
    return [{"image_id": r["image_id"], "image_sha256": r["sha256"], "units": [r[unit_field]],
             "domains": {"run": r["run"]}, "video_or_pass": r["run"], "seq_index": r["frame"], **fp(r)}
            for r in rows if not r["group_unknown"]]


def train_roles(rows: list, split_of: dict, salt: str, unit_field: str = "group_id", dev_frac: float = 0.2) -> dict:
    """FID-011 v1.2 (CA-018): dev de chon nguong / prompt nam TRONG TRAIN (FID-009 dong 36), khong o `hold` (be gold).
    Hash don vi -> 'train_dev' (~dev_frac) / 'train_fit'; anh ngoai train giu nguyen tap. Tra ve image_id -> vai tro."""
    out = {}
    for r in rows:
        sp = split_of.get(r["image_id"])
        if sp is None:                                   # anh bi loai (vung dem / trung) -> khong co vai tro
            continue
        if sp != "train":
            out[r["image_id"]] = sp
            continue
        x = int(hashlib.sha256(f"{salt}|dev|{r[unit_field]}".encode()).hexdigest()[:15], 16) / 16 ** 15
        out[r["image_id"]] = "train_dev" if x < dev_frac else "train_fit"
    return out


def ad_fit_images(rows: list, role_of: dict) -> list:
    """Anh duoc dung de fit model bat thuong: chi `good`, chi phan fit cua TRAIN (FID-011 S0-B v1.2).
    role_of: image_id -> vai tro tu train_roles; nhan ca ban cu {image_id: 'train'} (coi 'train' = 'train_fit')."""
    return [r["image_id"] for r in rows
            if r["label"] == "good" and not r["group_unknown"] and role_of.get(r["image_id"]) in ("train_fit", "train")]


def build(src: Path, with_hash: bool = True) -> list:
    """Doc thu muc anh (anomaly/ + good/) -> danh sach dong manifest (chua chia)."""
    rows = []
    for f in sorted(Path(src).rglob("*.jpg")):
        r = {"image_id": f.stem, "path": f.relative_to(src).as_posix(), "bytes": f.stat().st_size,
             "folder": f.parent.name, **parse_name(f.stem)}
        with Image.open(f) as im:
            r["width"], r["height"] = im.size
        if with_hash:
            r["sha256"] = sha256_file(f)
            r["dhash"] = dhash(f)
        rows.append(r)
    assign_groups(rows)
    return rows


def summary(rows: list) -> dict:
    groups = defaultdict(set)
    for r in rows:
        groups[(r["label"], r["independence_status"])].add(r["group_id"])
    sha = Counter(r.get("sha256") for r in rows if r.get("sha256"))
    return {"images": len(rows),
            "by_label": dict(Counter(r["label"] for r in rows)),
            "by_source": dict(Counter(f"{r['source']}:{r['label']}" for r in rows)),
            "runs": sorted({r["run"] for r in rows if r["source"] == "new_inspection"}),
            "groups": {f"{lab}:{st}": len(g) for (lab, st), g in sorted(groups.items())},
            "exact_duplicate_images": sum(c - 1 for c in sha.values() if c > 1),
            "folder_label_mismatch": sum(1 for r in rows if r["folder"] != ("anomaly" if r["label"] == "anomaly" else "good")),
            "unparsed": sum(1 for r in rows if r["source"] == "unparsed")}
