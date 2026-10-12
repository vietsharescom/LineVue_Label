"""Du doan DA LUU cua cac model Auto_Label (GPT, Qwen2.5, InternVL, RF-DETR, YOLO) phu khung nao — co so duoc tren gold v1 khong?
Chi doc. Chay tu goc repo: $env:PYTHONPATH='src'; python experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/stored_coverage.py
Ra: results/stored_coverage.json"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import stored  # noqa: E402
from lvl.data import load_cableinspect, read_ids  # noqa: E402

gold = set(read_ids(HERE / "frames_gold_v1.txt"))
v579 = set(read_ids(HERE / "frames_val579.txt"))
m = stored.load_all(ROOT / "runs" / "LVL-EXP-001" / "stored", load_cableinspect(ROOT / "data" / "raw" / "cableinspect_ad").frames)
out = {"gold_v1_frames": len(gold), "g579_frames": len(v579), "overlap_gold_g579": len(gold & v579), "models": {}}
for name, (has_score, preds) in m.items():
    fr = {p.frame_id for p in preds}
    out["models"][name] = {"frames_with_pred": len(fr), "in_g579": len(fr & v579), "in_gold_v1": len(fr & gold), "outside_g579": len(fr - v579)}
(HERE / "results" / "stored_coverage.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False))
