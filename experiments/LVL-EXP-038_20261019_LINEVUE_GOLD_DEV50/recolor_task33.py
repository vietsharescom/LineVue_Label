"""Task CVAT 33 (Gold LineVue): moi loai vet = 1 nhan rieng, mau rieng, sang / bao hoa — khac mau cap (bac / xam) va nen
(dat nau / cay xanh) (Andy #1109). Chuyen shape `defect` cu: co defect_type -> nhan loai do; chua chon -> `candidate`.
Giu thuoc tinh uncertain / note. Nhan `defect` cu xoa khi da rong. Chay 1 lan:
  $env:PYTHONPATH='src'; python experiments/LVL-EXP-038_20261019_LINEVUE_GOLD_DEV50/recolor_task33.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from cvat_sdk.api_client import models  # noqa: E402

from lvl.cvat_client import connect  # noqa: E402

TYPES = [  # (nhan moi, gia tri defect_type cu, mau)
    ("candidate", "not_set", "#00FFFF"),            # ung vien may chua xac minh — xanh lo
    ("strand_break", "1_strand_break", "#FF0000"),
    ("strand_lifted", "2_strand_lifted", "#FF8000"),
    ("strand_gap", "3_strand_gap", "#FFD400"),
    ("dark_bright_streak", "4_dark_bright_streak", "#FF00FF"),
    ("foreign_material", "5_foreign_material", "#0040FF"),
    ("deformation", "6_deformation", "#FF1493"),
    ("pit_hole", "7_pit_hole", "#9400D3"),
    ("raised_rough", "8_raised_rough", "#00FF40"),
    ("light_dirt", "light_dirt", "#FFA07A"),
    ("light_scratch", "light_scratch", "#87CEFA"),
    ("discoloration", "discoloration", "#DA70D6"),
    ("other_defect", "other", "#ADFF2F"),
]


def main():
    client, org, ver = connect()
    task = client.tasks.retrieve(33)
    labs = {l.name: l for l in task.get_labels()}
    A = lambda n, t, v: models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=v[0], values=v)  # noqa: E731
    new = [models.PatchedLabelRequest(name=n, type="any", color=col,
                                      attributes=[A("uncertain", "checkbox", ["false"]), A("note", "text", [""])])
           for n, _, col in TYPES if n not in labs]
    if new:
        task.api.partial_update(task.id, patched_task_write_request=models.PatchedTaskWriteRequest(labels=new))
    task = client.tasks.retrieve(33)
    labs = {l.name: l for l in task.get_labels()}
    by_val = {v: n for n, v, _ in TYPES}
    old = labs.get("defect")
    if old is not None:
        sp = {a.id: a.name for a in old.attributes}
        ann = task.get_annotations()
        shapes, moved = [], 0
        for s in ann.shapes:
            d = s.to_dict()
            if s.label_id == old.id:
                av = {sp[a.spec_id]: a.value for a in s.attributes}
                tgt = labs[by_val.get(av.get("defect_type", "not_set"), "other_defect")]
                tsp = {a.name: a.id for a in tgt.attributes}
                d["label_id"] = tgt.id
                d["attributes"] = [{"spec_id": tsp["uncertain"], "value": av.get("uncertain", "false")},
                                   {"spec_id": tsp["note"], "value": av.get("note", "")}]
                moved += 1
            for k in ("id", "source"):
                d.pop(k, None)
            shapes.append(d)
        tags = []
        for g in ann.tags:
            d = g.to_dict()
            d.pop("id", None)
            tags.append(d)
        task.set_annotations(models.LabeledDataRequest(shapes=shapes, tags=tags))
        print("chuyen", moved, "shape tu `defect`")
        task = client.tasks.retrieve(33)
        if not any(s.label_id == old.id for s in task.get_annotations().shapes):
            client.api_client.labels_api.destroy(old.id)
            print("xoa nhan `defect` (rong)")
    from collections import Counter
    task = client.tasks.retrieve(33)
    names = {l.id: l.name for l in task.get_labels()}
    print("nhan:", [(l.name, l.color) for l in task.get_labels()])
    print("shape theo nhan:", dict(Counter(names[s.label_id] for s in task.get_annotations().shapes)))


if __name__ == "__main__":
    main()
