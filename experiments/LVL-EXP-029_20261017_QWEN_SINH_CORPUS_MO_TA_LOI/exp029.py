"""LVL-EXP-029 — Qwen3-VL tu sinh corpus mo ta tung loai loi (CHI CHU, khong anh). Andy #723 "chinh Qwen3-VL thu xem".
  python scripts/run_exp.py LVL-EXP-029 -- python experiments/LVL-EXP-029_20261017_QWEN_SINH_CORPUS_MO_TA_LOI/exp029.py
  --model qwen3vl_2b|qwen3vl_4b (mac dinh ca hai) · --limit N (N loai dau, thu kho)"""
import argparse
import itertools
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lvl import vlm_run  # noqa: E402

RES = HERE / "results"
MODELS = [{"key": "qwen3vl_2b", "hf_id": "Qwen/Qwen3-VL-2B-Instruct", "quant": "none"},
          {"key": "qwen3vl_4b", "hf_id": "Qwen/Qwen3-VL-4B-Instruct", "quant": "nf4_4bit"}]
TYPES = ["broken strand", "welded strand", "bent strand", "long scratch", "crushed area", "spaced strand", "deposit",
         "dirt", "plastic stuck", "paint or rust", "normal cable surface (no defect)"]
PROMPT = ("You are writing a reference corpus for visual inspection of overhead power line cables (stranded aluminium "
          "conductors) photographed close-up by an inspection robot. Write 20 different short descriptions (15-30 words "
          "each) of what a {type} looks like in such a photo. Each description must mention visible shape, colour or "
          "brightness, position on the strands, and approximate size, and say how it differs from harmless dirt, stains "
          "or reflections. Vary the wording; do not repeat sentences. Output a JSON list of 20 strings only.")
GEN = {"do_sample": False, "max_new_tokens": 2048}


def ask_text(model, proc, text):
    import torch
    msgs = [{"role": "user", "content": [{"type": "text", "text": text}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    torch.cuda.reset_peak_memory_stats()
    t = time.time()
    with torch.inference_mode():
        out = model.generate(**inp, **GEN)
    raw = proc.decode(out[0][inp["input_ids"].shape[1]:], skip_special_tokens=True)
    return {"raw": raw, "sec": round(time.time() - t, 2), "vram_peak_mb": round(torch.cuda.max_memory_allocated() / 2**20),
            "new_tokens": int(out.shape[1] - inp["input_ids"].shape[1])}


def parse_list(raw):
    s, e = raw.find("["), raw.rfind("]") + 1
    if s < 0 or e <= s:
        return None
    try:
        items = json.loads(raw[s:e])
    except Exception:
        return None
    return [x.strip() for x in items if isinstance(x, str) and x.strip()]


def words(s):
    return re.findall(r"[a-z]+", s.lower())


def jacc(a, b):
    a, b = set(words(a)), set(words(b))
    return len(a & b) / len(a | b) if a | b else 0.0


def metrics(corpus):
    per, within = {}, []
    for t, ds in corpus.items():
        ds = ds or []
        bi = [b for d in ds for b in zip(words(d), words(d)[1:])]
        w = [jacc(x, y) for x, y in itertools.combinations(ds, 2)]
        within += w
        per[t] = {"n": len(ds), "n_unique": len(set(d.lower() for d in ds)),
                  "mean_words": round(sum(len(words(d)) for d in ds) / len(ds), 1) if ds else 0,
                  "distinct2": round(len(set(bi)) / len(bi), 3) if bi else 0,
                  "jaccard_within": round(sum(w) / len(w), 3) if w else None}
    between = [jacc(x, y) for (t1, d1), (t2, d2) in itertools.combinations(corpus.items(), 2)
               for x in (d1 or []) for y in (d2 or [])]
    return {"per_type": per,
            "jaccard_within_all": round(sum(within) / len(within), 3) if within else None,
            "jaccard_between_all": round(sum(between) / len(between), 3) if between else None}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", action="append")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args(argv)
    RES.mkdir(exist_ok=True)
    types = TYPES[:a.limit] if a.limit else TYPES
    tag = "dry_" if a.limit else ""
    allm = {}
    for m in MODELS:
        if a.model and m["key"] not in a.model:
            continue
        model, proc, sec = vlm_run.load({"models": MODELS}, m["key"])
        print(f"== {m['key']} nap {sec:.0f} s", flush=True)
        raw, corpus = {}, {}
        for t in types:
            rec = ask_text(model, proc, PROMPT.replace("{type}", t))
            raw[t] = rec
            corpus[t] = parse_list(rec["raw"])
            print(f"   {t}: {len(corpus[t]) if corpus[t] is not None else 'HONG'} mo ta, {rec['sec']} s, "
                  f"{rec['new_tokens']} token, VRAM {rec['vram_peak_mb']} MB", flush=True)
        (RES / f"{tag}raw_{m['key']}.json").write_text(json.dumps(raw, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (RES / f"{tag}corpus_{m['key']}.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        allm[m["key"]] = {"metrics": metrics(corpus), "parse_fail": [t for t, v in corpus.items() if v is None]}
        del model, proc
        import torch
        torch.cuda.empty_cache()
    (RES / f"{tag}metrics.json").write_text(json.dumps({"prompt": PROMPT, "gen": GEN, "types": types, "models": allm},
                                                       ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: {kk: v["metrics"][kk] for kk in ("jaccard_within_all", "jaccard_between_all")}
                      for k, v in allm.items()}, indent=1))


if __name__ == "__main__":
    main()
