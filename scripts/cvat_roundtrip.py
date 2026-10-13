#!/usr/bin/env python3
"""FID-006 v1.2 buoc 1 / T4 — kiem CVAT KHU HOI tren anh tong hop (khong du lieu that, khong GPU).
Trong org `linevue` (cvat_client): tao project test -> task A voi 2 anh tong hop -> dat nhan: box, OBB (box xoay), polygon,
point, mask + thuoc tinh annotation_id / annotation_source -> xuat "CVAT for images 1.1" -> tao task B cung anh -> nhap lai
-> so truoc / sau (loai, toa do, goc, pixel mask, thuoc tinh). Xuat them "COCO 1.0" de ghi COCO giu duoc gi.
Ket qua: projects/_cvat_test/cvat_roundtrip_<gio>.json (ngoai git) + in tom tat.
Chay tu goc repo: $env:PYTHONPATH='src'; python scripts/cvat_roundtrip.py"""
import json
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl.cvat_client import connect  # noqa: E402

TAG = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
SOURCES = ["draft_accepted", "draft_edited", "human_new"]


def mask_rle(m):
    """CVAT shape 'mask': points = RLE (dem xen ke 0 / 1, bat dau bang 0, theo hang trong bbox) + [left, top, right, bottom]."""
    ys, xs = np.nonzero(m)
    l, t, r, b = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    flat = m[t:b + 1, l:r + 1].astype(np.uint8).ravel()
    runs, cur, n = [], 0, 0
    for v in flat:
        if v == cur:
            n += 1
        else:
            runs.append(n)
            cur, n = v, 1
    runs.append(n)
    return [float(x) for x in runs] + [float(l), float(t), float(r), float(b)]


def rle_mask(points, h, w):
    *runs, l, t, r, b = [int(round(p)) for p in points]
    l, t, r, b = int(l), int(t), int(r), int(b)
    flat = np.concatenate([np.full(n, i % 2, np.uint8) for i, n in enumerate(runs)])
    m = np.zeros((h, w), np.uint8)
    m[t:b + 1, l:r + 1] = flat.reshape(b - t + 1, r - l + 1)
    return m


def main():
    from cvat_sdk.api_client import models
    from cvat_sdk.core.proxies.tasks import ResourceType

    client, org, ver = connect()
    tmp = Path(tempfile.mkdtemp(prefix="lvl_cvat_"))
    W, H = 320, 240
    imgs = []
    for i in range(2):
        a = np.full((H, W, 3), 90 + 60 * i, np.uint8)
        a[60:180, 40:280] = 200
        p = tmp / f"lvl_rt_{i}.png"
        Image.fromarray(a).save(p)
        imgs.append(p)
    m = np.zeros((H, W), np.uint8)
    m[100:140, 150:230] = 1
    m[110:130, 170:190] = 0                                   # co lo -> kiem RLE that su

    proj = client.projects.create(models.ProjectWriteRequest(name=f"lvl-cvat-roundtrip-{TAG}", labels=[
        models.PatchedLabelRequest(name="defect", type="any", attributes=[
            models.AttributeRequest(name="annotation_id", mutable=False, input_type="text", default_value="", values=[""]),
            models.AttributeRequest(name="annotation_source", mutable=True, input_type="select",
                                    default_value=SOURCES[0], values=SOURCES)])]))

    def make_task(name):
        return client.tasks.create_from_data(spec=models.TaskWriteRequest(name=name, project_id=proj.id),
                                             resource_type=ResourceType.LOCAL, resources=[str(p) for p in imgs],
                                             data_params={"image_quality": 100, "sorting_method": "lexicographical"})

    ta = make_task("A-source")
    lab = ta.get_labels()[0]
    aid = {a.name: a.id for a in lab.attributes}

    def attrs(i, src):
        return [models.AttributeValRequest(spec_id=aid["annotation_id"], value=f"lvl-{i}"),
                models.AttributeValRequest(spec_id=aid["annotation_source"], value=src)]

    want = [  # (annotation_id, type, points, rotation, source)
        ("lvl-0", "rectangle", [40.0, 60.0, 120.0, 110.0], 0.0, "draft_accepted"),
        ("lvl-1", "rectangle", [150.0, 70.0, 260.0, 100.0], 30.0, "draft_edited"),     # OBB
        ("lvl-2", "polygon", [50.0, 150.0, 90.0, 140.0, 110.0, 175.0, 60.0, 190.0], 0.0, "human_new"),
        ("lvl-3", "points", [200.0, 50.0], 0.0, "draft_accepted"),
        ("lvl-4", "mask", mask_rle(m), 0.0, "draft_edited"),
    ]
    shapes = [models.LabeledShapeRequest(type=t, frame=0, label_id=lab.id, points=pts, rotation=rot,
                                         attributes=attrs(i.split("-")[1], src))
              for i, t, pts, rot, src in want]
    ta.set_annotations(models.LabeledDataRequest(shapes=shapes))

    out = {"run_utc": TAG, "server_version": ver, "org": org, "project_id": proj.id, "task_a": ta.id}
    xml_zip = tmp / "a_cvat11.zip"
    ta.export_dataset("CVAT for images 1.1", xml_zip, include_images=False)
    coco_zip = tmp / "a_coco.zip"
    ta.export_dataset("COCO 1.0", coco_zip, include_images=False)

    tb = make_task("B-reimport")
    tb.import_annotations("CVAT 1.1", xml_zip)
    out["task_b"] = tb.id
    got = tb.get_annotations().shapes
    lab_b = {l.id: l for l in tb.get_labels()}
    name_of = {a.id: a.name for l in lab_b.values() for a in l.attributes}

    def key(s):
        return {name_of.get(a.spec_id): a.value for a in s.attributes}.get("annotation_id")

    gm = {key(s): s for s in got}
    checks = []
    for i, t, pts, rot, src in want:
        s = gm.get(i)
        row = {"annotation_id": i, "type": t, "found": s is not None}
        if s is not None:
            av = {name_of.get(a.spec_id): a.value for a in s.attributes}
            row["type_ok"] = s.type.value == t if hasattr(s.type, "value") else str(s.type) == t
            row["source_ok"] = av.get("annotation_source") == src
            row["rotation"] = float(s.rotation or 0)
            row["rotation_ok"] = abs(row["rotation"] - rot) < 1e-3
            if t == "mask":
                mb = rle_mask(s.points, H, W)
                row["mask_pixels_diff"] = int((mb != m).sum())
                row["geom_ok"] = row["mask_pixels_diff"] == 0
            else:
                d = float(np.max(np.abs(np.array(s.points) - np.array(pts)))) if len(s.points) == len(pts) else None
                row["max_coord_diff"] = d
                row["geom_ok"] = d is not None and d < 0.51
        checks.append(row)
    out["roundtrip_cvat11"] = checks
    out["T4_cvat11_pass"] = all(r.get("found") and r.get("type_ok") and r.get("source_ok") and r.get("rotation_ok")
                                and r.get("geom_ok") for r in checks)
    with zipfile.ZipFile(coco_zip) as z:
        names = [n for n in z.namelist() if n.endswith(".json")]
        coco = json.loads(z.read(names[0])) if names else {}
    anns = coco.get("annotations", [])
    out["coco_1_0"] = {"n_annotations": len(anns), "keys_first": sorted(anns[0].keys()) if anns else [],
                       "attributes_first": anns[0].get("attributes") if anns else None,
                       "n_shapes_given": len(want),
                       "note": "COCO chi de ghi lai giu duoc gi; dinh dang goc = CVAT 1.1 (FID-006 §3.3)"}
    d = ROOT / "projects" / "_cvat_test"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"cvat_roundtrip_{TAG}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
