"""Them vao task CVAT 32 (khong xoa gi): tag `ket_luan` (Good / Anomaly / Uncertain + ma_uncertain + ly_do) va thuoc tinh
loai_vet / mo_ta cho `vet`, `vet_sot` (rubric r2a, EXP-033 LOAI_VET). QD 68, Andy #1099."""
import sys
from pathlib import Path

ROOT = Path(r"D:\LineVue_Label")
sys.path.insert(0, str(ROOT / "src"))
from cvat_sdk.api_client import models  # noqa: E402

from lvl.cvat_client import connect  # noqa: E402

LOAI_VET = ["chua_chon", "1_soi_dut", "2_soi_tua_bung", "3_soi_lech_ho_khe", "4_vet_sam_sang", "5_vat_la_bam", "6_bien_dang",
            "ban_nhe_dirt-light", "xuoc_nhe_scratch-light", "o_mau_discolor", "khac"]
client, org, ver = connect()
task = client.tasks.retrieve(32)
labs = {l.name: l for l in task.get_labels()}
A = lambda n, t, v: models.AttributeRequest(name=n, mutable=True, input_type=t, default_value=v[0], values=v)  # noqa: E731
patch = []
for name in ("vet", "vet_sot"):
    have = {a.name for a in labs[name].attributes}
    new = [x for x in (A("loai_vet", "select", LOAI_VET), A("mo_ta", "text", [""])) if x.name not in have]
    if new:
        patch.append(models.PatchedLabelRequest(id=labs[name].id, name=name, attributes=new))
if "ket_luan" not in labs:
    patch.append(models.PatchedLabelRequest(name="ket_luan", type="tag", attributes=[
        A("quyet_dinh", "select", ["chua_chon", "Good", "Anomaly", "Uncertain"]),
        A("ma_uncertain", "select", ["-", "U1_mo", "U2_chua_ro_tieu_chuan", "U3_qua_nho", "U5_khac"]),
        A("ly_do", "text", [""])]))
if patch:
    task.api.partial_update(task.id, patched_task_write_request=models.PatchedTaskWriteRequest(labels=patch))
task = client.tasks.retrieve(32)
for l in task.get_labels():
    print(l.name, l.type, [(a.name, a.values[:4]) for a in l.attributes])
