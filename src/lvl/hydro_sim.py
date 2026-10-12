"""Bo chuyen RIENG cho du an mo phong hydro_sim (quyet dinh 15): nhan Hydro -> anh + don vi + mien -> phep chia v0.3-LVL.
LVL-FID-009 v1.0 §3.5 + T14; CT-014. Hydro da co nhan -> lam buoc B ngay. Khong dung cho khach LineVue that.
Chay: python -m lvl.hydro_sim configs/projects/hydro_sim.project.yaml data/raw/cableinspect_ad projects
@req SRS-CS-003 SRS-CS-012"""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

from .project import validate_project
from .split import EventLog, SplitConfig, SplitError, Splitter
from .store import ProjectStore

FRAME_RE = re.compile(r"^(C\d{2})_(\w+?)_frame_(\d+)$")
LIMIT = ("Day la tai phan tich / phan tang lai du lieu da tiep xuc o Auto_Label, khong phai danh gia tren holdout doc lap moi "
         "(FID-009 §3.5). Hydro co 3 cap < 4 mien -> khong giu cap nao lam TEST mien-moi (S6).")


def hydro_images(root, class_map):
    """class_map: ten lop Hydro -> class_id. Tra [anh cho Splitter], {unit: set(class_id)}."""
    root = Path(root)
    images, unit_classes = [], defaultdict(set)
    for n in (1, 2, 3):
        d = json.loads((root / f"cable_{n}.json").read_text(encoding="utf-8"))
        cat = {c["id"]: c["name"] for c in d["categories"]}
        units = defaultdict(set)
        for a in d["annotations"]:
            aid = (a.get("attributes") or {}).get("anomaly_id", "")
            if not aid:
                raise SplitError(f"cable_{n}: annotation {a['id']} khong co anomaly_id")
            u = f"C{n:02d}:{aid}"
            units[a["image_id"]].add(u)
            unit_classes[u].add(class_map[cat[a["category_id"]]])
        for im in d["images"]:
            fid = Path(im["file_name"]).stem
            m = FRAME_RE.match(fid)
            if not m:
                raise SplitError(f"ten khung la: {fid}")
            cable, video, idx = m.group(1), f"{m.group(1)}_{m.group(2)}", int(m.group(3))
            images.append({"image_id": fid, "image_sha256": "", "units": sorted(units.get(im["id"], ())),
                           "video_or_pass": video, "seq_index": idx, "domains": {"cable": cable}})
    return images, unit_classes


def run(cfg_path, data_root, projects_root):
    raw = yaml.safe_load(Path(cfg_path).read_text(encoding="utf-8"))
    pc = validate_project(raw)
    store = ProjectStore(projects_root, pc["project_id"])
    scfg = SplitConfig.from_dict(raw["split"])
    class_map = {c["name"]: c["class_id"] for c in pc["classes"]}
    images, unit_classes = hydro_images(data_root, class_map)
    log_path = store.path("split", f"v{scfg.split_version}", "split_events.jsonl")
    if log_path.exists():
        raise SplitError(f"{log_path} da co — phep chia v{scfg.split_version} da khoa; doi cau hinh = split_version moi")
    sp = Splitter(pc["project_id"], scfg, EventLog(log_path))
    sp.ingest("hydro_all", images)                                       # buoc A
    for u, cs in sorted(unit_classes.items()):
        for c in sorted(cs):
            if u in sp.s.unit_split:
                sp.observe_label(u, c, 1, "dataset:hydro", "dataset")
    moved = []
    if scfg.mode == "dataset":
        # FID-009 §3.5: Hydro da co nhan -> buoc B tren TOAN BO nhom loi, train / val / test theo lop (khong hash buoc A)
        res = sp.stratify_dataset(sorted(class_map.values()))
    else:
        # quy trinh khach moi: lop hiem chua vao Stage 1, truoc luot train dau -> duoc chuyen train -> hold (FID-009 §3.2)
        need = int(raw["split"].get("rare_min_hold_units", 4))
        rng = random.Random(scfg.stratify_seed)
        for c in sorted(class_map.values()):
            while len(sp._class_units(c, ("hold",))) < need:
                cand = sorted(sp._class_units(c, ("train",)))
                if not cand:
                    break
                u = rng.choice(cand)
                try:
                    sp.move_to_hold(u, f"lop hiem {c}: < {need} don vi trong hold", "hydro_sim.run")
                    moved.append((c, u))
                except SplitError:
                    break
        res = sp.stratify(sorted(class_map.values()))                      # buoc B
    rep = sp.report()
    rep["limits"] = list(rep["limits"]) + [LIMIT]
    rep["rare_moves"] = moved
    rep["stratify_result"] = res
    rep["leak_violations"] = sp.check_leaks()
    t14 = rep["class_split_table"].get("bent_strand", {})
    rep["t14_bent_strand"] = {"val": t14.get("val", {}).get("units"), "test": t14.get("test", {}).get("units"),
                              "pass_2_2": (t14.get("val", {}).get("units", 0) >= 2 and t14.get("test", {}).get("units", 0) >= 2)}
    out = store.path("split", f"v{scfg.split_version}", "split_report.json")
    out.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest = store.path("split", f"v{scfg.split_version}", "split_assignment.csv")
    lines = ["image_id,video,seq_index,cable,units,split,excluded"]
    for iid, m in sorted(sp.s.image_meta.items()):
        lines.append(f"{iid},{m['video']},{m['seq']},{m['domain']},{';'.join(m['units'])},{sp.s.image_split.get(iid, '')},"
                     f"{sp.s.excluded.get(iid, '')}")
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rep, out


if __name__ == "__main__":
    rep, out = run(*sys.argv[1:4])
    print(json.dumps({k: rep[k] for k in ("images", "units", "excluded", "t14_bent_strand", "leak_violations")}, ensure_ascii=False))
    for c, row in rep["class_split_table"].items():
        print(c, {s: row[s]["units"] for s in ("train", "hold", "val", "test")}, rep["class_status"][c]["gold_evaluation_status"],
              rep["class_status"][c]["test_evaluation_status"])
    print("->", out)
