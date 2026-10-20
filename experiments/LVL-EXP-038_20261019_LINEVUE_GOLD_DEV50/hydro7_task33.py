"""Task CVAT 33 (Gold LineVue): nhan vet = 7 lop Hydro (dinh nghia chuyen gia CableInspect-AD Table S1) + `other` (QD 69,
Andy #1115 "nen theo 7 classes cua hydro"). Giu `candidate` (ung vien may), `missed_defect`, `verdict`.
Shape da gan theo danh muc cu (r2a / 12 ma) -> `other`, note = "was <ma cu>" de Andy xem lai. Xoa nhan cu khi rong.
  $env:PYTHONPATH='src'; python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/hydro7_task33.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from cvat_sdk.api_client import models  # noqa: E402

from lvl.cvat_client import connect  # noqa: E402

HYDRO7 = [("spaced_strand", "#FFD400"), ("deposit", "#0040FF"), ("broken_strand", "#FF0000"), ("long_scratch", "#FF00FF"),
          ("crushed", "#FF8000"), ("welded_strand", "#9400D3"), ("bent_strand", "#00FF40"), ("other", "#ADFF2F")]
KEEP = {"candidate", "missed_defect", "verdict"} | {n for n, _ in HYDRO7}


def main():
    client, org, ver = connect()
    task = client.tasks.retrieve(33)
    labs = {l.name: l for l in task.get_labels()}
    A = lambda n, t, v: models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=v[0], values=v)  # noqa: E731
    new = [models.PatchedLabelRequest(name=n, type="any", color=c, attributes=[A("uncertain", "checkbox", ["false"]), A("note", "text", [""])])
           for n, c in HYDRO7 if n not in labs]
    if new:
        task.api.partial_update(task.id, patched_task_write_request=models.PatchedTaskWriteRequest(labels=new))
    task = client.tasks.retrieve(33)
    labs = {l.name: l for l in task.get_labels()}
    old = {l.id: l for l in labs.values() if l.name not in KEEP}
    other = labs["other"]
    osp = {a.name: a.id for a in other.attributes}
    ann = task.get_annotations()
    shapes, moved = [], []
    for s in ann.shapes:
        d = s.to_dict()
        if s.label_id in old:
            o = old[s.label_id]
            sp = {a.id: a.name for a in o.attributes}
            av = {sp.get(a.spec_id): a.value for a in s.attributes}
            d["label_id"] = other.id
            d["attributes"] = [{"spec_id": osp["uncertain"], "value": av.get("uncertain", "false")},
                               {"spec_id": osp["note"], "value": (f"was {o.name}; " + av.get("note", "")).strip("; ")}]
            moved.append((s.frame, o.name))
        for k in ("id", "source"):
            d.pop(k, None)
        shapes.append(d)
    tags = []
    for g in ann.tags:
        d = g.to_dict()
        d.pop("id", None)
        if g.label_id in old:                       # tag gan nham bang nhan vet cu -> bo
            continue
        tags.append(d)
    task.set_annotations(models.LabeledDataRequest(shapes=shapes, tags=tags))
    print("chuyen ve `other`:", moved)
    task = client.tasks.retrieve(33)
    used = {s.label_id for s in task.get_annotations().shapes} | {g.label_id for g in task.get_annotations().tags}
    for lid, l in old.items():
        if lid not in used:
            client.api_client.labels_api.destroy(lid)
    from collections import Counter
    task = client.tasks.retrieve(33)
    names = {l.id: l.name for l in task.get_labels()}
    print("nhan:", [(l.name, l.color) for l in task.get_labels()])
    print("shape:", dict(Counter(names[s.label_id] for s in task.get_annotations().shapes)))


if __name__ == "__main__":
    main()
