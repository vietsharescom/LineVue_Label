# Muc 2.4 cua RPT-004 v0.5 (Andy #248) — chen vao make_rpt_v05.py bang exec(); dung ham para / bullet / table / pic / h cua no.
# So doc tu data_tables_v05.json (data_tables_v05.py, V0) — khong go tay.
import json as _json

D = _json.loads(open("data_tables_v05.json", encoding="utf-8").read())
RAW, OLD, V3, G, G579 = D["raw"], D["old_split"], D["v3"], D["gold_v1"], D["g579"]
CLS = RAW["classes"]
cid = {c: c.replace(" ", "_") for c in CLS}


def n(x):
    return f"{x:,}".replace(",", ".")


def p1(x):
    return f"{100 * x:.1f}".replace(".", ",")


h("2.4 Hydro trong LVL — bắt đầu từ dataset nào, chia lại thế nào, gold tính lại thế nào, vì sao khoá", 3)
para("Mục này trả lời 4 câu (Andy #248): (1) dữ liệu gốc là gì, 7 lớp có đổi không; (2) chia lại thế nào, vì sao; (3) gold được tính "
     "lại thế nào — bảng tính, vì sao; (4) vì sao khoá gold. **G-579 giữ nguyên** làm tập so sánh lịch sử (các model của Auto_Label đã "
     "so với nhau trên đó) — kết quả ở 2.4.6. Mọi số là **V0** (đếm từ tệp gốc ngày 12/10/2026, script `data_tables_v05.py`).", size=9.5)

# ---------------- 2.4.1 dataset goc
h("2.4.1 Bắt đầu từ: LVL-DS-001 = Hydro-Québec CableInspect-AD, nguyên gốc", 3)
para(f"Dữ liệu công khai (CC BY-NC-SA 4.0), chép nguyên văn từ Auto_Label vào `data/raw/cableinspect_ad` (có sha256 từng tệp). "
     f"**{n(RAW['frames'])} khung** video 1920×1080 · {RAW['videos']} video · 3 cáp · **{n(RAW['boxes'])} box** · "
     f"{RAW['masks']} mask (chỉ khung lượt quay 1) · **{RAW['physical_defects']} lỗi vật lý** (cáp + mã lỗi). "
     "**7 lớp giữ nguyên tên và định nghĩa của chuyên gia CableInspect** — LVL không gộp, không tách, không đổi nghĩa lớp nào.", size=9.5)
rows = [[c, cid[c], n(RAW["per_class"][c]["boxes"]), str(RAW["per_class"][c]["masks"]), str(RAW["per_class"][c]["physical_defects"])]
        for c in CLS]
rows.append(["Tổng", "—", n(RAW["boxes"]), str(RAW["masks"]), f"{RAW['physical_defects']} (một lỗi có thể mang > 1 lớp)"])
table(["Lớp gốc (CableInspect)", "class_id trong hydro_sim", "Box", "Mask", "Lỗi vật lý"], rows, [2.4, 2.4, 1.2, 1.2, 2.6], size=8)
para("**LVL chỉ đổi 2 điều kỹ thuật, không đổi nhãn:** (a) `class_id` thay khoảng trắng bằng gạch dưới; (b) box xoay của chuyên gia "
     "được đổi sang box thẳng theo luật **M2** (cắt đa giác theo khung ảnh rồi lấy khung bao) — trùng Auto_Label **3.864 / 3.864** box. "
     "Prompt cho VLM (\"broken strand on the cable\" …) là của LVL, **không** thay định nghĩa lớp.", size=9)

# ---------------- 2.4.2 phep chia goc
h("2.4.2 Phép chia gốc (Auto_Label v0.2) — vì sao không dùng để chấm theo lớp", 3)
fr = OLD["frames"]
para(f"Chia theo số khung: **train {n(fr['train'])} · val {fr['val']} · test {fr['test']} · excluded {fr['excluded']}**. Không rò theo lỗi vật lý "
     "(0 lỗi nằm ở 2 tập), nhưng **không cân lớp** — số lỗi vật lý mỗi lớp ở val / test quá ít, có lớp gần như trống:", size=9.5)
rows = []
for c in CLS:
    u = OLD["per_class_units"][cid[c]]
    rows.append(([c, str(u["train"]), str(u["val"]), str(u["test"]), "≥ 5" if u["val"] >= 5 else "**< 5 → chỉ mô tả**"],
                 None if u["val"] >= 5 else NO))
table(["Lớp", "Lỗi ở train", "Lỗi ở val (= G-579)", "Lỗi ở test", "Chấm theo lớp trên val?"], rows, [2.6, 1.6, 2.0, 1.6, 2.0], size=8)
para("Ví dụ: **bent strand 6 / 1 / 8** — val chỉ có **1** lỗi; welded chỉ **1** lỗi ở test. Với 1 lỗi, một lần trúng / trượt đổi F1 cả "
     "lớp → không kết luận được. Vì vậy EXP-001 chỉ dùng G-579 cho **số gộp** (hiệu chuẩn, so model), không kết luận theo lớp.", size=9)

# ---------------- 2.4.3 phep chia v3
h("2.4.3 Chia lại v3 (FID-009 v1.0 §3.5, Andy duyệt) — 70 / 15 / 15 theo lỗi vật lý của TỪNG lớp", 3)
fl = V3["frames_live"]
para(f"Chia lại **toàn bộ {n(V3['total'])} khung** (kể cả 915 khung Auto_Label từng loại): mỗi lớp chia **lỗi vật lý** của lớp đó theo "
     "mục tiêu 70 / 15 / 15 (lớp hiếm xếp trước, nhóm lỗi dính nhau đi cùng một tập, khung sạch chia như một lớp riêng), sau đó bỏ "
     f"**{V3['buffer_excluded']} khung đệm** (5 khung quanh mỗi ranh giới tập trong cùng video). Kết quả: **TRAIN {n(fl['train'])} · "
     f"VAL {fl['val']} · TEST {fl['test']} khung**; lỗi vật lý 149 / 30 / 32; kiểm rò = 0.", size=9.5)
CST = D["class_split_table"]
rows = []
for c in CLS:
    t_ = CST.get(cid[c])
    if t_:
        rows.append([c, f"{t_['train']['units']} / {t_['val']['units']} / {t_['test']['units']}",
                     f"{t_['train']['images']} / {t_['val']['images']} / {t_['test']['images']}"])
table(["Lớp", "Lỗi vật lý TRAIN / VAL / TEST", "Khung có lớp TRAIN / VAL / TEST"], rows, [3.0, 3.4, 3.4], size=8)
para("So với phép chia gốc: bent strand **6 / 1 / 8 → 11 / 2 / 2**; mọi lớp có ≥ 2 lỗi ở VAL và TEST. TEST v3 **khoá, chưa mở** "
     "(mở 1 lần / bản model).", size=9)

# ---------------- 2.4.4 gold v1
h("2.4.4 Gold v1 — tính lại thế nào, bảng tính, vì sao", 3)
para(f"**Luật chọn (chốt trước, RPT-005 v1.0 Andy duyệt; cân giống G-cân của các đợt trước — Andy #61, #186):** từ VAL v3, mỗi lớp lấy "
     f"**tối đa {G['cap']} khung** có lớp đó, **rải vòng qua từng lỗi vật lý** (lỗi 1 → lỗi 2 → … → lỗi 1, thứ tự xáo theo seed {G['seed']}) "
     f"để không dồn vào một lỗi; cộng **{G['clean_frames']} khung sạch** (không lỗi) để đo vẽ thừa. Nhãn = **box + mask chuyên gia gốc** "
     "(PA-017 cách A, Andy #219).", size=9.5)
rows = []
for c in CLS:
    g = G["per_class"][cid[c]]
    rows.append([c, str(g["units"]), str(g["frames_selected"]), str(g["frames_with_class"]), str(g["boxes"]), str(g["with_mask"])])
rows.append(([f"Khung sạch", "—", str(G["clean_frames"]), "—", "0", "0"], None))
rows.append(([f"**Tổng (bỏ trùng khung)**", "30", "—", f"**{G['frames']} khung**", f"**{G['boxes']} box**", str(sum(G['per_class'][cid[c]]['with_mask'] for c in CLS))], HL))
table(["Lớp", "Lỗi ở VAL v3", "Khung chọn cho lớp (≤ 60)", "Khung gold có lớp", "Box", "Box có mask"], rows,
      [2.2, 1.3, 1.9, 1.7, 1.2, 1.5], size=8)
para("**Đọc bảng:** \"khung chọn\" < 60 khi VAL không đủ khung (bent 21, crushed 34). \"Khung gold có lớp\" có thể **lớn hơn** số chọn vì "
     "khung chọn cho lớp khác cũng chứa lớp này (spaced 120 — spaced hay đi cùng lỗi khác). 7 lớp **dùng chung** 289 khung nên tổng < "
     "tổng từng cột.", size=9)
o = G["origin_in_old_split"]
para(f"**289 khung gold v1 nằm ở đâu trong phép chia gốc:** train {o.get('train', 0)} · test {o.get('test', 0)} · excluded "
     f"{o.get('excluded', 0)} · **val chỉ {o.get('val', 0)}** (trùng G-579 = {G['overlap_g579']} khung). Hệ quả: RF-DETR / YOLO của Auto_Label "
     "đã học trên 197 khung này → **không chấm chúng trên gold v1**; Qwen / SAM 3 zero-shot (không học Hydro) thì hợp lệ.", size=9)
table(["Vì sao tính lại gold", "Dẫn chứng"],
      [["Gold cũ (val 579) quá ít lỗi theo lớp → không chấm theo lớp được", "bent 1 lỗi, broken 4, long scratch 4, welded 3 (bảng 2.4.2)"],
       ["Slide chấm \"good enough?\" **theo từng lớp** (ô 5, \"once per class\")", "Slide 1 ô 5; SRS-CS-008"],
       ["Gold phải tách đúng luật 3 tập, không trộn val + test", "G-cân cũ trộn val + test → bỏ (PA-013 Q3, FID-009 §3.5)"],
       ["Cân để các lớp và các đợt thử so được với nhau", "≤ 60 khung / lớp + 60 sạch như G-cân (Andy #61, #186)"]],
      [5.6, 4.2], size=8)

# ---------------- 2.4.5 vi sao khoa
h("2.4.5 Vì sao khoá (đóng băng) gold", 3)
para("**Đóng băng** (FID-003 v2.0 §3.3–3.6): sau khi Andy xem mẫu (D4), nhãn gold lưu **một lần**, có **mã hash**, **chỉ đọc**; mọi lần "
     "dùng đi qua **một hàm chấm duy nhất** và **ghi sổ dùng**; muốn sửa → **phiên bản mới (v2)**, không sửa đè v1. Trạng thái "
     "**GOLD_READY 7 / 7 lớp**.", size=9.5)
table(["Lý do khoá", "Nếu không khoá thì…"],
      [["Slide: gold \"scores every model, now and later\"", "Nhãn đổi giữa chừng → điểm model hôm nay và tuần sau không còn so được"],
       ["Slide: gold \"never trained on\"", "Không có cổng đọc → code train / chọn prompt lỡ đọc gold → điểm đẹp giả"],
       ["Ô 16 \"kept if better on the gold set\" so model cũ / mới", "Phải so trên **cùng** phiên bản gold; hash chứng minh đúng bản"],
       ["Truy vết (ISO)", "Mỗi điểm chấm ghi hash gold + sổ dùng → biết điểm nào chấm trên bản nào, ai dùng, khi nào"]],
      [4.2, 5.6], size=8)

# ---------------- 2.4.6 G-579 giu nguyen
h("2.4.6 G-579 giữ nguyên — kết quả các model của Auto_Label (chấm lại bằng bộ chấm LVL)", 3)
para(f"G-579 ({G579['n_frames']} khung val gốc · {G579['n_gt']} box · 29 lỗi vật lý) **giữ nguyên** làm tập so sánh lịch sử: dự đoán ĐÃ "
     "LƯU của các model Auto_Label được chấm lại bằng **đáp án đúng góc xoay** và **cùng thước** với Qwen của LVL. Bộ chấm LVL đã tái lập số "
     "Auto_Label công bố, lệch ≤ 0,04 điểm (EXP-001 B3).", size=9.5)
ORDER = [("RF-DETR 7cls full", "RF-DETR 7 lớp, train đủ", "có train"), ("YOLO11n 7cls full", "YOLO11n 7 lớp, train đủ", "có train"),
         ("RF-DETR 7cls 44/class s0", "RF-DETR 44 box/lớp (seed 0)", "có train ít"), ("YOLO11n 7cls 44/class s2", "YOLO11n 44 box/lớp (seed 2)", "có train ít"),
         ("GPT-6 Astra", "GPT-6 Astra", "API, zero-shot, hỏi 1 lần"), ("Qwen3-VL-2B (LVL)", "Qwen3-VL-2B (LVL, tại chỗ)", "zero-shot, hỏi 7 lần theo lớp"),
         ("Qwen2.5-VL-3B", "Qwen2.5-VL-3B", "zero-shot, hỏi 1 lần"), ("GPT-4o", "GPT-4o", "API, zero-shot"), ("InternVL3-2B", "InternVL3-2B", "zero-shot")]
rows = []
for k, name, kind in ORDER:
    m = G579["models"].get(k)
    if not m:
        continue
    fill = HL if "LVL" in k else None
    rows.append(([name, kind, p1(m["f1"]), f"{p1(m['f1_ci95'][0])}–{p1(m['f1_ci95'][1])}" if m.get("f1_ci95") else "—",
                  f"{p1(m['precision'])} / {p1(m['recall'])}", f"{m['units_found'][0]} / {m['units_found'][1]}"], fill))
table(["Model", "Loại", "F1 %", "KTC 95 %", "P / R %", "Lỗi tìm thấy"], rows, [2.6, 2.4, 0.9, 1.4, 1.5, 1.0], size=8)
para("**Đọc đúng:** (a) GPT / RF-DETR / YOLO được chọn ngưỡng điểm tốt nhất trên chính G-579 (lạc quan); Qwen không có điểm tin cậy; "
     "(b) GPT / Qwen2.5 / InternVL hỏi 1 câu \"defect\", Qwen3-VL hỏi 7 câu theo lớp; (c) RF-DETR / YOLO **có train** trên nhãn Hydro — "
     "chỉ là mốc; (d) đây là số **gộp 1 lớp**, không phải theo lớp.", size=9)
table(["Tập", "Vai trò trong LVL", "Dùng ở"],
      [(["**G-579** (val gốc, 579 khung)", "So sánh lịch sử với Auto_Label · hiệu chuẩn bộ chấm · số gộp", "EXP-001 · B3 của EXP-002"], None),
       (["**Gold v1** (VAL v3, 289 khung, đóng băng)", "Chấm **theo lớp** (ô 5) · chấm mask / OBB của SAM 3", "EXP-002 · EXP-003 · E6 \"good enough?\""], HL),
       (["**TEST v3** (657 khung)", "Xác nhận cuối, khoá", "chưa mở"], NO)],
      [3.0, 4.4, 2.4], size=8)


# ---------------- 2.4.7 TRAIN tinh tren lop khai moi + dung cho VLM / SAM 3 (Andy #249)
TU = D["train_use"]
h("2.4.7 Tập ① TRAIN — tính trên các lớp khai ở ô 1, dùng thế nào cho VLM (ô 3) và SAM 3 (ô 4)", 3)
para("**Có — TRAIN tính trên đúng các lớp khai ở ô 1 (Define class).** Phép chia v3 đọc danh sách lớp từ `hydro_sim.project.yaml` "
     "(7 `class_id`, `definition_version` = 1) và phân tầng **lỗi vật lý của từng lớp đó** vào TRAIN / VAL / TEST. Phép chia **chỉ dựa "
     "vào lớp nào có trên lỗi nào**; **prompts và anchors không ảnh hưởng** phép chia — nếu chỉnh prompt mà tập chia đổi theo thì gold "
     "bị xáo mỗi lần sửa câu hỏi. Khai báo ô 1 hiện tại của hydro_sim:", size=9.5)
rows = [[c, cid[c], TU["prompts"][cid[c]], "[] (chưa khai)" if not TU["anchors"][cid[c]] else str(len(TU["anchors"][cid[c]])),
         f"{CST[cid[c]]['train']['units']} lỗi · {CST[cid[c]]['train']['images']} khung"] for c in CLS]
table(["Lớp (ô 1)", "class_id", "prompt (ô 3)", "anchors", "Trong TRAIN v3"], rows, [2.0, 1.8, 2.8, 1.2, 2.0], size=8)
para("**Khi lớp đổi định nghĩa** (đổi type / prompts / anchors → `definition_version` + 1, FID-002): lớp đó chạy lại cold start "
     "(gold mới cho phiên bản mới). Đơn vị đã gán TRAIN / VAL / TEST **không đổi chỗ** (FID-009) — không làm rò khi lớp đến sau. "
     "Với khách LineVue thật: bể TRAIN được khoá theo đơn vị ở ô 0 **trước khi biết lớp**; lớp khai ở ô 1 chỉ dùng để cân VAL / TEST "
     "khi gán gold (ô 2).", size=9)
para("**Ba thử nghiệm RIÊNG BIỆT — đầu vào khác nhau, không nối nhau (Andy #250):**", size=9.5)
table(["Thử nghiệm", "Đầu vào", "Model", "Đầu ra được chấm", "Có lấy đầu ra VLM làm đầu vào SAM 3?"],
      [(["**VLM riêng** — EXP-001, EXP-002 (ô 3)", "Ảnh + câu hỏi theo lớp", "Qwen3-VL 2B / 4B", "Box (P / R / F1 so box gold)", "Không — chỉ có VLM"], None),
       (["**SAM 3 riêng** — EXP-003 lượt 1 + lượt 2 tầng (a) (ô 4)", "Ảnh + **box / điểm của CHUYÊN GIA** (TRAIN)", "SAM 3",
         "Mask / OBB so mask chuyên gia", "**KHÔNG** — box chuyên gia, cô lập riêng ô 4"], HL),
       (["**Nguyên luồng lưu đồ** — EXP-003 lượt 2 tầng (b) (ô 3 → 4 → 5)", "Ảnh + **box do Qwen tìm** (đầu ra EXP-002, trên gold v1)",
         "Qwen → SAM 3", "Mask / OBB / box so gold (FID-005)", "**CÓ** — đây là luồng thật của slide"], OK)],
      [2.4, 2.2, 1.3, 1.8, 2.1], size=8)
para("Vì sao tách: nếu chỉ chạy nguyên luồng mà kết quả kém thì không biết lỗi ở VLM (box sai) hay ở SAM 3 (mask sai). Thử SAM 3 riêng "
     "với box chuyên gia cho **trần** của ô 4; so với nguyên luồng (tầng b) mới biết box của VLM làm mất bao nhiêu.", size=9)
para("**TRAIN dùng cho ô 3 và ô 4 thế nào — không model nào được train trong Phase 1, không đọc gold:**", size=9.5)
o = TU["dev_in_old_split"]
table(["Ô", "Dùng phần nào của TRAIN", "Để làm gì", "Không được"],
      [(["**3 · VLM** (Qwen)", f"**{TU['dev_frames']} khung DEV** ({TU['dev_defect_frames']} có lỗi, mỗi khung một lỗi khác nhau + "
         f"{TU['dev_frames'] - TU['dev_defect_frames']} sạch; seed 0)", "Chọn cách đọc toạ độ (T3); sau này: thử prompt / ngưỡng",
         "Chấm kết luận; chọn bất cứ gì trên gold"], None),
       (["**4 · SAM 3** — lượt 1", f"Cùng {TU['dev_frames']} khung DEV, box chuyên gia", "S0 hợp đồng API · T4 VRAM · T5 chạy lại trùng",
         "Đo chất lượng"], None),
       (["**4 · SAM 3** — lượt 2 tầng (a)", f"{TU['mask_frames']} khung TRAIN có mask chuyên gia ({TU['masks_total']} mask) → chọn "
         f"**{TU['selected_total']} mask** (≤ 60 / lớp, rải theo lỗi, seed 0)",
         "Trần chất lượng mask khi box đúng: box chuyên gia · box bao sát mask · điểm oracle", "Coi là kết quả của luồng thật"], HL),
       (["**3 → 4 → 5** — lượt 2 tầng (b)", "**Không dùng TRAIN** — box của Qwen trên **gold v1** (VAL v3)",
         "Luồng thật của slide: VLM tìm box → SAM 3 → chấm ô 5", "—"], OK)],
      [1.9, 3.2, 2.8, 1.9], size=8)
rows = [[c, str(TU["per_class"][cid[c]]["masks"]), str(TU["per_class"][cid[c]]["selected"])] for c in CLS]
rows.append(["Tổng", str(TU["masks_total"]), str(TU["selected_total"])])
table(["Lớp", "Mask chuyên gia trong TRAIN v3", "Chọn cho SAM 3 tầng (a)"], rows, [3.6, 3.1, 3.1], size=8)
para(f"**Lưu ý nguồn DEV:** 20 khung DEV thuộc TRAIN v3 (không giao gold); trong phép chia gốc của Auto_Label chúng là train "
     f"{o.get('train', 0)} · val {o.get('val', 0)} · test {o.get('test', 0)} · excluded {o.get('excluded', 0)} — không ảnh hưởng vì DEV chỉ "
     "kiểm kỹ thuật, không dùng kết luận chất lượng.", size=9)

para("**③ TEST v3 dùng khi nào (Andy #251):**", size=9.5)
table(["", "Tầng (a)", "Tầng (b)", "TEST"],
      [["Luồng", "SAM 3 riêng, box chuyên gia", "Nguyên luồng Qwen → SAM 3 → chấm", "**Nguyên luồng** như tầng (b), chỉ cho **bản đã chốt**"],
       ["Dataset", f"TRAIN v3 ({TU['selected_total']} mask)", f"Gold v1 ({G['frames']} khung, VAL v3)",
        f"**TEST v3: {V3['frames_live']['test']} khung · 32 lỗi** (Hydro gốc, phép chia v3)"],
       ["Khi nào", "EXP-003 lượt 2", "EXP-003 lượt 2", "**Sau E6** (Andy chốt luồng phát hành) — **1 lần / bản phát hành**, ghi sổ `test_result_viewed`"],
       ["Không bao giờ", "Chạy trên TEST", "Dùng TEST để chọn model / prompt", "Chạy tầng (a) trên TEST; sửa theo kết quả rồi gọi là độc lập"]],
      [1.5, 2.4, 2.6, 3.3], size=8)
para("Còn thiếu trước khi mở TEST (cần Andy duyệt khi tới lúc): bước **E7 \"xác nhận trên TEST\"** trong LVL-RPT-005 + README thí nghiệm riêng; "
     "**khoá nhãn TEST** với vai trò `holdout` (FID-003) như gold v1 đã khoá với vai trò `decision`.", size=9)