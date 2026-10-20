"""LVL-EXP-037 — LineVue GPT Test (slide 3 o 1): GPT chi cho (box / point, 2 luot rieng) + dat ten -> SAM 3 -> mask -> OBB.
  python scripts/run_exp.py LVL-EXP-037 -- python experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/exp037.py --step models
  python scripts/run_exp.py LVL-EXP-037 -- python experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/exp037.py --step check --model <id>
Buoc 0 (README §2e): models (mien phi) -> check 1 anh (do token that, dung). Chay du 750 luot CHI sau khi Andy duyet chi phi.
Khoa API doc tu docs/.env vao bien moi truong — KHONG in, KHONG ghi log.
@req SRS-P1-001 SRS-P1-004"""
import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
import yaml  # noqa: E402

C = yaml.safe_load((HERE / "config.yaml").read_text(encoding="utf-8"))
RUNS = ROOT / "runs" / "LVL-EXP-037"


def load_key():
    """Doc docs/.env, lay bien co 'OPENAI' + 'KEY' trong ten. Chi tra ve ten bien, khong bao gio in gia tri."""
    p = ROOT / C["api"]["env_file"]
    if not p.exists():
        raise SystemExit(f"khong thay {C['api']['env_file']}")
    names, alln = [], []
    for ln in p.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or "=" not in ln:
            continue
        k, v = ln.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        alln.append(k)
        if k == C["api"].get("key_var") or ("OPENAI" in k.upper() and "KEY" in k.upper()):
            os.environ["OPENAI_API_KEY"] = v.strip().strip('"').strip("'")
            names.append(k)
    if not names:  # chi in TEN bien (khong in gia tri) de Andy chi ra bien nao la khoa OpenAI
        raise SystemExit(f"docs/.env khong co bien OPENAI*KEY; ten bien co trong tep: {alln}")
    return names


def l50():
    d = C["data"]["linevue"]
    rows = {r["image_id"]: r for r in json.loads((ROOT / d["manifest"]).read_text(encoding="utf-8")) if r.get("role") == d["role"]}
    ids = [s.strip() for s in (ROOT / d["sample_from"]).read_text(encoding="utf-8").splitlines() if s.strip()]
    hand = ROOT / "projects/linevue/handover/handover50_v1.json"
    banned = {i["image_id"] for i in json.loads(hand.read_text(encoding="utf-8"))["items"]} if hand.exists() else set()
    out = []
    for i in ids:
        r = rows.get(i)
        if r is None or i in banned:
            raise SystemExit(f"{i}: khong thuoc {d['role']} hoac nam trong 50 anh ban giao — dung")
        out.append(r)
    return out


def h20():
    data = ROOT / "data/raw/cableinspect_ad"
    idx = {}
    for n in (1, 2, 3):
        d = json.loads((data / f"cable_{n}.json").read_text(encoding="utf-8"))
        for im in d["images"]:
            idx[Path(im["file_name"]).stem] = str(data / im["file_name"])
    ids = [x.strip() for x in (ROOT / C["data"]["hydro"]["frames"]).read_text(encoding="utf-8").splitlines() if x.strip()]
    return [{"image_id": i, "path": idx[i]} for i in ids]


def tasks():
    """Thu tu chay (README §2e): L50 A-box, A-point, R -> H20 A-box, A-point, J-box, J-point, Jd-box, Jd-point."""
    L = [{"image_id": r["image_id"], "path": str(ROOT / C["data"]["linevue"]["root"] / r["path"]), "label": r["label"]} for r in l50()]
    H = h20()
    out = [("L50", r, arm, None) for arm in ("A-box", "A-point", "R") for r in L]
    out += [("H20", r, arm, None) for arm in ("A-box", "A-point") for r in H]
    out += [("H20", r, arm, c) for arm in ("J-box", "J-point", "Jd-box", "Jd-point") for c in C["classes"] for r in H]
    return out


def key(ds, image_id, arm, cls):
    return f"{ds}|{image_id}|{arm}|{cls or ''}"


def step_gpt(client, model, workers):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    RUNS.mkdir(parents=True, exist_ok=True)
    out = RUNS / "gpt.jsonl"
    done = set()
    if out.exists():
        for x in out.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                if not r.get("error"):
                    done.add(r["key"])
    todo = [t for t in tasks() if key(t[0], t[1]["image_id"], t[2], t[3]) not in done]
    print(f"gpt: {len(done)} da xong, con {len(todo)}", flush=True)
    lock, stop = threading.Lock(), threading.Event()

    def one(t):
        if stop.is_set():
            return
        ds, r, arm, cls = t
        rec = {"key": key(ds, r["image_id"], arm, cls), "ds": ds, "image_id": r["image_id"], "arm": arm, "cls": cls,
               "label": r.get("label"), "prompt": prompt(arm, cls)}
        for k in range(3):
            try:
                rec.update(ask(client, model, r["path"], rec["prompt"]))
                rec.pop("error", None)
                break
            except Exception as e:  # het tien / khoa hong -> dung het
                msg = f"{type(e).__name__}: {str(e)[:300]}"
                rec["error"] = msg
                if "insufficient_quota" in msg or "credit" in msg.lower() or "invalid_api_key" in msg:
                    stop.set()
                    break
                time.sleep(5 * (k + 1))
        with lock:
            with out.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    with ThreadPoolExecutor(workers) as ex:
        for i, _ in enumerate(ex.map(one, todo), 1):
            if i % 25 == 0:
                print(f"  {i} / {len(todo)}", flush=True)
    if stop.is_set():
        raise SystemExit("DUNG: het credit / khoa hong — xem loi cuoi trong gpt.jsonl")
    print("gpt: xong", flush=True)


def prompt(arm, cls=None):
    k = {"A-box": "A_box", "A-point": "A_point", "R": "A_box", "J-box": "J_box", "J-point": "J_point",
         "Jd-box": "J_box", "Jd-point": "J_point"}[arm]
    t = C["prompts"][k].format(context=C["context"].strip(), cls=cls or "")
    if arm.startswith("Jd"):
        t += C["prompts"]["Jd_suffix"].format(cls=cls, definition=C["classes"][cls])
    return t


def ask(client, model, img_path, text):
    b64 = base64.b64encode(Path(img_path).read_bytes()).decode()
    mime = "image/png" if str(img_path).lower().endswith(".png") else "image/jpeg"
    kw = {"model": model, "max_completion_tokens": C["api"]["max_output_tokens"],
          "messages": [{"role": "user", "content": [
              {"type": "text", "text": text},
              {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}", "detail": C["api"]["image_detail"]}}]}]}
    if C["api"]["temperature"] is not None:
        kw["temperature"] = C["api"]["temperature"]
    t0 = time.time()
    try:
        r = client.chat.completions.create(**kw)
    except Exception as e:  # model khong nhan temperature -> thu lai khong co
        if "temperature" in str(e) and "temperature" in kw:
            kw.pop("temperature")
            r = client.chat.completions.create(**kw)
        else:
            raise
    u = r.usage
    return {"raw": r.choices[0].message.content, "model": r.model, "s": round(time.time() - t0, 2),
            "tokens_in": u.prompt_tokens, "tokens_out": u.completion_tokens, "temperature": kw.get("temperature")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", required=True, choices=["models", "check", "gpt"])
    ap.add_argument("--model", default=C["api"].get("model"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    names = load_key()
    print("khoa: tim thay bien", names, "(gia tri khong in)")
    from openai import OpenAI
    client = OpenAI()
    if a.step == "models":
        ids = sorted(m.id for m in client.models.list())
        print("models.list:", len(ids), "model")
        print("\n".join(i for i in ids if i.startswith(("gpt", "o", "chatgpt"))))
        return
    if not a.model:
        raise SystemExit("--model bat buoc")
    if a.step == "gpt":
        return step_gpt(client, a.model, a.workers)
    im = l50()[0]
    path = ROOT / C["data"]["linevue"]["root"] / im["path"]
    res = ask(client, a.model, path, prompt("A-box"))
    RUNS.mkdir(parents=True, exist_ok=True)
    rec = {"step": "check", "image_id": im["image_id"], "label": im["label"], "arm": "A-box", **res}
    (RUNS / "check.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("image_id", "label", "model", "s", "tokens_in", "tokens_out", "temperature")}, ensure_ascii=False))
    print("tra loi:", rec["raw"][:800])


if __name__ == "__main__":
    sys.exit(main())
