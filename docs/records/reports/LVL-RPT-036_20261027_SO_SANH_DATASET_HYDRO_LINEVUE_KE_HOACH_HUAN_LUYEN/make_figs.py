"""LVL-RPT-036: hinh dai dien so sanh dataset Hydro (CableInspect-AD) vs LineVue + bang so dem (V0, CPU, chi doc du lieu).
  python docs/records/reports/LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/make_figs.py
Ra: figs/*.png + results/counts.json. Anh Hydro tu data/raw/cableinspect_ad (ban chep DS-001); anh LineVue tu data/clean/LineVue_v1;
nhan LineVue tu projects/linevue/data/labels/human_labels_all.jsonl (ban chup CVAT 20261027T1500Z)."""
import collections
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
HYD = ROOT / "data/raw/cableinspect_ad"
LV_IMG = ROOT / "data/clean/LineVue_v1"
LV_LAB = ROOT / "projects/linevue/data/labels/human_labels_all.jsonl"
FIG = HERE / "figs"
RES = HERE / "results"
BOX = (237, 161, 0)          # vang — box nguoi / chuyen gia
C_HYD, C_LV = "#2a78d6", "#eb6834"
LV_SETS = ("ra54", "m0_tangmau", "GT3", "Igold", "s1b002", "B1_task39", "gold_dev50_GT2")   # bo da gan lop v1.5
LV_CLASSES = ("crushed", "long_scratch", "mold", "deposit", "welded_strand", "discoloration", "other", "shadow")


def hydro():
    imgs, anns = {}, []
    for c in (1, 2, 3):
        d = json.load(open(HYD / f"cable_{c}.json", encoding="utf-8"))
        cats = {k["id"]: k["name"] for k in d["categories"]}
        for i in d["images"]:
            imgs[(c, i["id"])] = i["file_name"]
        for a in d["annotations"]:
            at = a.get("attributes") or {}
            anns.append({"key": (c, a["image_id"]), "cable": c, "lop": cats[a["category_id"]], "cap": at.get("gradation"),
                         "aid": at.get("anomaly_id"), "bbox": a["bbox"]})
    return imgs, anns


def nhom_day(image_id):
    if "old_video_1" in image_id:
        return "D1"
    if any(f"old_video_{k}" in image_id for k in (2, 3, 4)):
        return "D3"
    return "D2"


def linevue():
    rows = [json.loads(l) for l in open(LV_LAB, encoding="utf-8")]
    rows = [r for r in rows if r["set"] in LV_SETS and r["lop_v15"] in LV_CLASSES]
    # mot anh co the o nhieu bo (ra54 ra lai task 39 / s1b002) -> lay bo dau tien theo thu tu LV_SETS
    best = {}
    for r in rows:
        k = r["image_id"]
        if k not in best or LV_SETS.index(r["set"]) < LV_SETS.index(best[k]):
            best[k] = r["set"]
    return [r for r in rows if best[r["image_id"]] == r["set"]]


def lv_path(image_id):
    for sub in ("anomaly", "good"):
        p = LV_IMG / sub / f"{image_id}.jpg"
        if p.exists():
            return p
    return None


def draw(img, boxes, width=5):
    d = ImageDraw.Draw(img)
    for x, y, w, h in boxes:
        d.rectangle([x, y, x + w, y + h], outline=BOX, width=width)
    return img


def crop(img, bbox, minside=220, pad=1.0):
    x, y, w, h = bbox
    s = max(minside, max(w, h) * (1 + pad))
    cx, cy = x + w / 2, y + h / 2
    l, t = max(0, cx - s / 2), max(0, cy - s / 2)
    r, b = min(img.width, l + s), min(img.height, t + s)
    im = draw(img.copy(), [bbox], width=3).crop((int(l), int(t), int(r), int(b)))
    return im.resize((240, 240))


def area(b):
    return b[2] * b[3]


def pick(items, q):
    items = sorted(items, key=lambda a: area(a["bbox"]))
    return items[min(len(items) - 1, int(q * len(items)))]


def fig_toan_canh(himgs, hanns, lv):
    fig, ax = plt.subplots(2, 3, figsize=(15, 6.6))
    for j, c in enumerate((1, 2, 3)):
        by = collections.defaultdict(list)
        for a in hanns:
            if a["cable"] == c:
                by[a["key"]].append(a)
        key = max(sorted(by), key=lambda k: len(by[k]))
        im = draw(Image.open(HYD / himgs[key]).convert("RGB"), [a["bbox"] for a in by[key]])
        ax[0, j].imshow(im)
        ax[0, j].set_title(f"Hydro — cáp {c} ({len({a['aid'] for a in hanns if a['cable'] == c})} lỗi vật lý) · "
                           f"{len(by[key])} box", fontsize=9)
    for j, g in enumerate(("D1", "D2", "D3")):
        by = collections.defaultdict(list)
        for r in lv:
            if nhom_day(r["image_id"]) == g and lv_path(r["image_id"]):
                by[r["image_id"]].append(r)
        key = max(sorted(by), key=lambda k: len(by[k]))
        im = draw(Image.open(lv_path(key)).convert("RGB"), [r["bbox"] for r in by[key]])
        ax[1, j].imshow(im)
        ax[1, j].set_title(f"LineVue — {g} · {len(by[key])} box ({by[key][0]['set']})", fontsize=9)
    for a in ax.flat:
        a.set_xticks([]), a.set_yticks([])
    fig.suptitle("Hình 1 — Toàn cảnh khung ảnh (1920 × 1080, cùng cỡ): Hydro (trên, cáp nằm ngang, nền xanh trong phòng) "
                 "vs LineVue (dưới, cáp dọc, ngoài trời, 3 cỡ dây). Box vàng = nhãn người / chuyên gia", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "fig1_toan_canh.png", dpi=110)
    plt.close(fig)


def win(im, bbox, s=560):
    """Cua s x s px quanh tam box, day vao trong anh (khong vien den)."""
    x, y, w, h = bbox
    l = min(max(0, x + w / 2 - s / 2), im.width - s)
    t = min(max(0, y + h / 2 - s / 2), im.height - s)
    return im.crop((int(l), int(t), int(l) + s, int(t) + s))


def fig_ty_le_soi(himgs, hanns, lv):
    """Cung ti le pixel: cat 560 x 560 px quanh mot vet o moi bo — thay so soi tren be ngang day."""
    fig, ax = plt.subplots(1, 4, figsize=(15, 4.8))
    hs = [a for a in hanns if a["lop"] == "crushed"]
    a = pick(hs, 0.5)
    im = Image.open(HYD / himgs[a["key"]]).convert("RGB")
    ax[0].imshow(win(im, a["bbox"]))
    ax[0].set_title("Hydro: cáp ~290 px, sợi ~31–36 px\n(~8–9 sợi ngang cáp)", fontsize=9)
    for j, g in enumerate(("D1", "D2", "D3"), start=1):
        cand = [r for r in lv if nhom_day(r["image_id"]) == g and r["lop_v15"] == "crushed" and lv_path(r["image_id"])]
        cand = cand or [r for r in lv if nhom_day(r["image_id"]) == g and lv_path(r["image_id"])]
        r = pick(cand, 0.5)
        im = Image.open(lv_path(r["image_id"])).convert("RGB")
        ax[j].imshow(win(im, r["bbox"]))
        txt = {"D1": "dây ~140 px\n(sợi ~1 / 4 bề ngang dây)", "D2": "dây ~265–310 px, sợi ~65–80 px\n(~4–5 sợi ngang dây)",
               "D3": "dây ~465–476 px\n(nhìn: nhiều sợi mảnh hơn D2 — V2)"}[g]
        ax[j].set_title(f"LineVue {g}: {txt}", fontsize=9)
    for a_ in ax:
        a_.set_xticks([]), a_.set_yticks([])
    fig.suptitle("Hình 2 — Cùng tỉ lệ pixel (cắt 560 × 560 px, không phóng): sợi LineVue D2 to gấp ~2 lần sợi Hydro → "
                 "khác loại / cỡ dây, không chỉ khác nền", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig2_ty_le_soi.png", dpi=110)
    plt.close(fig)


def fig_lop_hydro(himgs, hanns):
    pairs = sorted({(a["lop"], a["cap"]) for a in hanns})
    n = len(pairs)
    cols = 4
    rows = (n + cols - 1) // cols
    fig, ax = plt.subplots(rows, cols, figsize=(12, 3.2 * rows))
    for k, (lop, cap) in enumerate(pairs):
        cand = [a for a in hanns if a["lop"] == lop and a["cap"] == cap]
        a = pick(cand, 0.5)
        im = Image.open(HYD / himgs[a["key"]]).convert("RGB")
        x_ = ax.flat[k]
        x_.imshow(crop(im, a["bbox"]))
        x_.set_title(f"{lop} · {cap} (n={len(cand)})", fontsize=9)
    for x_ in ax.flat:
        x_.set_xticks([]), x_.set_yticks([])
    for x_ in list(ax.flat)[n:]:
        x_.axis("off")
    fig.suptitle("Hình 3 — Hydro: 7 loại × mức (gradation chuyên gia), mỗi ô = box trung vị diện tích của cặp loại · mức", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "fig3_lop_hydro.png", dpi=110)
    plt.close(fig)


def fig_lop_linevue(lv):
    fig, ax = plt.subplots(len(LV_CLASSES) // 4, 8, figsize=(16, 5.2))
    k = 0
    for lop in LV_CLASSES:
        cand = [r for r in lv if r["lop_v15"] == lop and lv_path(r["image_id"])]
        for q in (0.4, 0.8):
            r = pick(cand, q)
            im = Image.open(lv_path(r["image_id"])).convert("RGB")
            x_ = ax.flat[k]
            x_.imshow(crop(im, r["bbox"]))
            x_.set_title(f"{lop} (n={len(cand)})", fontsize=8)
            k += 1
    for x_ in ax.flat:
        x_.set_xticks([]), x_.set_yticks([])
    fig.suptitle("Hình 4 — LineVue: lớp ontology v1.5 (nhãn Andy), 2 ví dụ / lớp (box ở bách phân vị diện tích 40 % và 80 %)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=1.6)
    fig.savefig(FIG / "fig4_lop_linevue.png", dpi=110)
    plt.close(fig)


# Hydro 7 loai -> Class Card v1.6 DRAFT (Phu luc A RPT-035 A0 / A1) — chi ap theo bang, V3 cho broken extracted
def hydro_to_v16(lop, cap):
    if lop == "broken strand":
        return "bird_caging" if cap == "extracted" else "damage"
    return {"crushed": "damage", "bent strand": "damage", "long scratch": "wear", "spaced strand": "bird_caging",
            "welded strand": "overheating", "deposit": "(phụ) foreign / surface_dirt"}[lop]


# LineVue v1.5 -> v1.6 theo Phu luc A3 (lop can Andy xem de o "chua quy doi")
LV_TO_V16 = {"crushed": "damage", "long_scratch": "wear", "mold": "(phụ) foreign / surface_dirt", "shadow": "(phụ) shadow",
             "deposit": "chưa quy đổi (Andy xem)", "welded_strand": "chưa quy đổi (Andy xem)",
             "discoloration": "chưa quy đổi (Andy xem)", "other": "chưa quy đổi (Andy xem)"}
V16_ORDER = ["overheating", "cracking", "damage", "wear", "corrosion", "discolouration", "bird_caging",
             "(phụ) foreign / surface_dirt", "(phụ) shadow", "chưa quy đổi (Andy xem)"]


def counts(hanns, lv):
    h_type = collections.Counter(a["lop"] for a in hanns)
    h_grade = collections.Counter(f"{a['lop']}|{a['cap']}" for a in hanns)
    h_uni = {t: len({(a["cable"], a["aid"]) for a in hanns if a["lop"] == t}) for t in h_type}
    h_v16 = collections.Counter(hydro_to_v16(a["lop"], a["cap"]) for a in hanns)
    l_cls = collections.Counter(r["lop_v15"] for r in lv)
    l_img = {c: len({r["image_id"] for r in lv if r["lop_v15"] == c}) for c in l_cls}
    l_v16 = collections.Counter(LV_TO_V16[r["lop_v15"]] for r in lv)
    l_grp = collections.Counter(nhom_day(i) for i in {r["image_id"] for r in lv})
    out = {"hydro": {"n_box": len(hanns), "type": dict(h_type), "grade": dict(h_grade), "unique_defects": h_uni,
                     "v16": dict(h_v16)},
           "linevue": {"sets": list(LV_SETS), "n_box": len(lv), "n_img": len({r["image_id"] for r in lv}),
                       "class_v15": dict(l_cls), "img_per_class": l_img, "v16": dict(l_v16), "img_per_d": dict(l_grp)}}
    RES.mkdir(exist_ok=True)
    (RES / "counts.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def fig_phan_bo(cnt):
    h, l = cnt["hydro"]["v16"], cnt["linevue"]["v16"]
    nh, nl = sum(h.values()), sum(l.values())
    cats = V16_ORDER[::-1]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    y = range(len(cats))
    hv = [100 * h.get(c, 0) / nh for c in cats]
    lv_ = [100 * l.get(c, 0) / nl for c in cats]
    ax.barh([i + 0.2 for i in y], hv, height=0.38, color=C_HYD, label=f"Hydro ({nh} box)")
    ax.barh([i - 0.2 for i in y], lv_, height=0.38, color=C_LV, label=f"LineVue ({nl} box, nhãn Andy không trùng ảnh)")
    for i, (a, b) in enumerate(zip(hv, lv_)):
        ax.text(a + 0.5, i + 0.2, f"{a:.0f} %" if a else "0", va="center", fontsize=8, color="#52514e")
        ax.text(b + 0.5, i - 0.2, f"{b:.0f} %" if b else "0", va="center", fontsize=8, color="#52514e")
    ax.set_yticks(list(y))
    ax.set_yticklabels(cats, fontsize=9)
    ax.set_xlabel("% số box của bộ")
    ax.grid(axis="x", color="#e6e5e0", linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(loc="lower right", fontsize=9, frameon=False)
    ax.set_title("Hình 5 — Phân bố theo Class Card v1.6 DRAFT (7 tham số Kinectrics + lớp phụ): Hydro vs LineVue", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "fig5_phan_bo_v16.png", dpi=120)
    plt.close(fig)


STRAND_HYD, STRAND_D2, STRAND_STD = 33.5, 73.5, 48   # px: Hydro hydro_vet_chuan.json (trung vi 3 cap) · D2 EXP-046 · chuan de xuat


def fig_chuan_hoa(himgs, hanns, lv):
    """Minh hoa chuan S1 + S3 (RPT-036 §2c): xoay cap doc, doi co de mot soi = 48 px, cat 400 x 400."""
    fig, ax = plt.subplots(1, 4, figsize=(14, 4.2))
    a = pick([x for x in hanns if x["lop"] == "crushed"], 0.5)
    im = Image.open(HYD / himgs[a["key"]]).convert("RGB")
    ax[0].imshow(win(im, a["bbox"], 400))
    ax[0].set_title("Hydro gốc (sợi ~33 px, cáp ngang)", fontsize=9)
    f = STRAND_STD / STRAND_HYD
    x, y, w, h = a["bbox"]
    im2 = im.rotate(90, expand=True).resize((round(im.height * f), round(im.width * f)))
    b2 = [y * f, (im.width - x - w) * f, h * f, w * f]           # box sau xoay 90 do nguoc chieu kim dong ho
    ax[1].imshow(win(im2, b2, 400))
    ax[1].set_title(f"Hydro chuẩn: xoay 90°, ×{f:.2f} → sợi 48 px", fontsize=9)
    r = pick([x for x in lv if nhom_day(x["image_id"]) == "D2" and x["lop_v15"] == "crushed" and lv_path(x["image_id"])], 0.5)
    im = Image.open(lv_path(r["image_id"])).convert("RGB")
    ax[2].imshow(win(im, r["bbox"], 400))
    ax[2].set_title("LineVue D2 gốc (sợi ~73 px)", fontsize=9)
    g = STRAND_STD / STRAND_D2
    im3 = im.resize((round(im.width * g), round(im.height * g)))
    ax[3].imshow(win(im3, [v * g for v in r["bbox"]], 400))
    ax[3].set_title(f"LineVue D2 chuẩn: ×{g:.2f} → sợi 48 px", fontsize=9)
    for a_ in ax:
        a_.set_xticks([]), a_.set_yticks([])
    fig.suptitle("Hình 6 — Đề xuất chuẩn hoá (S1 hướng + S3 tỉ lệ theo bề rộng sợi): sau chuẩn hoá hai bộ cùng hướng, cùng cỡ sợi "
                 "(cắt 400 × 400 px; nền chưa xử lý — S4)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(FIG / "fig6_chuan_hoa_soi.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    himgs, hanns = hydro()
    lv = linevue()
    cnt = counts(hanns, lv)
    print(json.dumps(cnt, ensure_ascii=False)[:1500])
    fig_toan_canh(himgs, hanns, lv)
    fig_ty_le_soi(himgs, hanns, lv)
    fig_lop_hydro(himgs, hanns)
    fig_lop_linevue(lv)
    fig_phan_bo(cnt)
    fig_chuan_hoa(himgs, hanns, lv)
    print("xong", sorted(p.name for p in FIG.glob("*.png")))
