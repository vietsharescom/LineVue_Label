# LVL-EXP-002 — Qwen3-VL 2B / 4B zero-shot tìm vật theo từng lớp, chấm trên gold hydro_sim v1 (đã đóng băng)
ID: LVL-EXP-002 | Version: v1.1 | Status: DONE | Date: 2026-10-12
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (SL3-2) · SRS-CS-001, SRS-CS-005, SRS-CS-008 (SL1-1, SL1-3, SL1-5) · LVL-FID-001 v2.0, LVL-FID-003 v2.0, LVL-FID-009 v1.0 · LVL-RPT-005 v1.0 bước E3 · PA-017 (gold = nhãn chuyên gia Hydro) · thay phần "theo lớp trên G-cân" của LVL-EXP-001
Owner: Andy Phan | Author: Claude | Chạy (PowerShell, `$env:PYTHONPATH='src'`): B0 `python` [make_frames.py](make_frames.py) `projects/hydro_sim` → `python scripts/run_exp.py LVL-EXP-002 -- python -m lvl.bench all --config experiments/LVL-EXP-002_20261011_QWEN_ZEROSHOT_HYDRO_VAL_V03/config.yaml` | Phần nặng: `runs/LVL-EXP-002/` (ngoài git)

> **Đây là SUY LUẬN (inference) zero-shot, KHÔNG train model nào.** Hydro CableInspect-AD = dự án mô phỏng `hydro_sim` (quyết định 15); 7 lớp coi như 7 lớp mới. Kết quả là **tái phân tích dữ liệu đã tiếp xúc ở Auto_Label, không phải holdout độc lập mới** (FID-009 §3.5). TEST **không mở**.

## 0. Tóm tắt (bổ sung #956, QĐ 57 — lấy từ §5)
| Câu hỏi | Trả lời |
|---|---|
| Độ chính xác | Zero-shot box Qwen 2B / 4B theo lớp **thấp**: tốt nhất broken / deposit F1 ~14–19, welded 4B 48,9 (1 nhóm), lỗi dài / mảnh ~0–2; gộp 4B 30,5 vs 2B 33,3 (4B không hơn) — §5 |

## 1. Mục tiêu
Trả lời slide 3 ô 2 (SL3-2) và slide 1 ô 3 / ô 5 **theo từng lớp**, trên **gold đã đóng băng** đúng luật 3 tập:
1. Qwen3-VL 2B / 4B chạy tại chỗ, zero-shot, tìm được từng lớp đến đâu? (SRS-P1-002)
2. Tốc độ / bộ nhớ trên RTX 2060 6 GB? (SRS-P1-003)
3. 4B có hơn 2B không — chọn model nháp cho ô 3 (quyết định 27)?

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
### 2.1 Quy trình
| Bước | Việc | GPU? | Ghi chú (V0 2026-10-12) |
|---|---|---|---|
| B0 | `make_frames.py`: `frames_gold_v1.txt` (289 khung gold), `frames_dev20.txt` (dev **từ TRAIN v3**, 15 khung lỗi khác nhóm + 5 sạch, không giao gold), chép G-579 | không | gold 289 · dev 20 |
| B3 | Hiệu chuẩn: dự đoán ĐÃ LƯU của 6 model trên G-579, đáp án cũ → lệch ≤ 0,2 điểm so số Auto_Label (FID-001 T1) | không | đã đạt ở EXP-001 (≤ 0,04) — chạy lại trong lượt `all` |
| B4 | Kiểm thang toạ độ (FID-001 T3) trên dev **mới**, mỗi model | có, ~1 phút / model | T3 không đạt → bỏ model đó |
| B5 | Qwen3-VL-**2B** (dùng lại 43 khung đã chạy ở EXP-001, cùng lời gọi → chạy **1.722 lượt**) rồi **4B** (**2.023 lượt**) | **có** | ước tính từ số đo thật: 2B 2,19 s / lượt ≈ **1,0 h** · 4B 3,39 s / lượt ≈ **1,9 h** · tổng ≈ **3 h** |
| B6 | Chấm theo lớp + gộp trên gold — **đọc gold qua `read_for_scoring`** (`score_mask.gold_box_gts`, FID-003 §3.5); bootstrap theo đơn vị | không | đường chấm đã chạy thử khô 2026-10-12 (đúng 7 lớp, 494 box gold) |

### 2.2 Gold (đã đóng băng — `projects/hydro_sim/gold/<lớp>/v1/`, GOLD_READY 7 lớp)
Nguồn: VAL của phép chia **v3** (FID-009 §3.5, `projects/hydro_sim/split/v3/`); cân như G-cân EXP-001: **≤ 60 khung / lớp rải theo lỗi + 60 khung sạch = 289 khung**, 7 lớp dùng chung tập khung; nhãn = **box chuyên gia Hydro** (M2, trùng CAL 3.864 / 3.864), `source = expert_labels_simulation`, `gold_role = decision`; người xem mẫu D4 = Andy (LVL-RPT-006 v1.1).

| Lớp | Box gold | Đơn vị lỗi ở VAL (v3) | Kết luận được? |
|---|---|---|---|
| spaced strand | 124 | 12 | có |
| long scratch | 119 | 4 | chỉ mô tả (< 5) |
| deposit | 73 | 6 | có |
| broken strand | 69 | 5 | có (tối thiểu) |
| welded strand | 54 | 3 | chỉ mô tả |
| crushed | 34 | 4 | chỉ mô tả |
| bent strand | 21 | 2 | chỉ mô tả |

### 2.3 Tiêu chí
| # | Tiêu chí | Ngưỡng |
|---|---|---|
| C0 | Phép đo hợp lệ | B3 lệch ≤ 0,2 điểm (6 model đã lưu) **và** mỗi model chạy đủ 289 × 7 lượt; gold đọc qua `read_for_scoring` (hash ghi trong `metrics_*.json` → `gold_meta`) |
| C1 | Theo lớp | **Chỉ báo** P / R / F1 + KTC 95 % (bootstrap theo đơn vị); không quyết YES / NO (OPN-04); lớp < 5 đơn vị chỉ mô tả |
| C2 | 4B so 2B | Báo hiệu F1 từng lớp + gộp; không đặt ngưỡng |
| C4 | Chạy tại chỗ | VRAM đỉnh ≤ 5,5 GB · s / lượt trung vị ≤ 10 · không đọc được ≤ 5 % |
EXP **ĐẠT** khi C0 đạt. C1 / C2 / C4 ghi ở §5.

## 3. Cách chạy
Dòng `Chạy` ở đầu. `run_exp.py` từ chối nếu README chưa APPROVED; tự ghi `RUN_INFO.json` + `RUN_HISTORY.jsonl` + log riêng từng lượt (CA-010). Chạy nền; dở thì chạy lại, `_run_calls` bỏ lượt đã có. Chỉ chạy sau khi code đã commit (CA-007).

## 4. Kết quả
**Báo cáo Word cho người đọc (Andy):** [report_v1.1.docx](report_v1.1.docx) — 6 trang, mở đầu bảng tóm tắt 8 câu (EXP_TEMPLATE §0), mỗi kết luận kèm số + hình (Andy #275–#294); hình: fig6 tổng hợp gộp / tách 7 lớp, fig7 cách chấm + phép tính P / R / F1, fig8 ảnh gold đúng / thừa / sót ([fig_results.py](fig_results.py), [fig_examples.py](fig_examples.py) → `results/fp_breakdown.json`, `fig8_info.json`), fig1 EXP-001 (so nhiều model, tập G-579); hình cũ dựng bằng [fig_exp002.py](fig_exp002.py); Word bằng [make_report.py](make_report.py); số đọc từ `results/` và `runs/` — không gõ tay; số phụ của hình: `results/fig_info.json`). Ảnh minh hoạ chỉ dùng khung DEV (TRAIN) — gold không vẽ ra (FID-003 §3.5). Thêm (V0): 2B trả “không có” 0 / 2.023 lượt, 4B 281 / 2.019 (cụm ~1,1 s ở hình 4). **Báo cáo Word (Andy #258–#264):** chỉ so 2B vs 4B trên cùng hydro_sim gold v1; nêu mục đích / dataset / model / đầu vào / đầu ra (BOX); chỉ số chính F1 @ IoU 0,3 (AUROC không dùng — Qwen không có điểm tin cậy); hiệu chuẩn chuyển xuống phụ lục; bỏ ví dụ DEV; mục 4.4 so với GPT / RF-DETR / YOLO: **chưa có trên gold v1** (dự đoán đã lưu chỉ ở G-579, trùng gold v1 ≤ 16 / 289 khung — [stored_coverage.py](stored_coverage.py) → `results/stored_coverage.json`), biểu đồ so nhiều model lấy từ EXP-001 (G-579, ghi rõ tập khác).

![Kết quả 2 model — trái gộp, phải tách 7 lớp](figs/fig6_results_overview.png)
![Cách chấm + phép tính P / R / F1 từ TP / FP / FN](figs/fig7_evaluation.png)
![Ảnh gold: đúng / thừa / sót](figs/fig8_gold_examples.png)

**English version (for James, Andy #295):** [report_v1.1_EN.docx](report_v1.1_EN.docx) — same structure and numbers ([make_report_en.py](make_report_en.py)); English figures via [fig_en.py](fig_en.py) (same plotting code, labels only): ![EN overview](figs/en/fig6_results_overview.png) ![EN evaluation](figs/en/fig7_evaluation.png) ![EN gold examples](figs/en/fig8_gold_examples.png) ![EN EXP-001 models](figs/en/fig1_f1_models_exp001.png)

![B3 hiệu chuẩn: bộ chấm LVL tái lập số 6 model đã lưu](figs/fig3_calibration.png)
![F1 theo lớp 2B / 4B với KTC 95 %](figs/fig1_f1_per_class.png)
![Precision / recall theo lớp và % khung không có lớp mà vẫn vẽ box](figs/fig2_precision_recall.png)
![Tốc độ và VRAM (bỏ 4 lượt lỗi CA-012)](figs/fig4_performance.png)
![Ví dụ khung DEV: nhãn chuyên gia vs box 2B / 4B](figs/fig5_dev_examples.png)

Nguồn (V0, đọc 2026-10-12 sau lượt chạy kết thúc 10:58, mã thoát 0): `results/calibration.json`, `results/metrics_qwen3vl_2b.json`, `results/metrics_qwen3vl_4b.json`, `RUN_INFO.json`, `RUN_HISTORY.jsonl`; dữ liệu thô `runs/LVL-EXP-002/pred_qwen3vl_{2b,4b}.jsonl` (ngoài git).

### 4.1 Hợp lệ (C0)
- B3 hiệu chuẩn: 6 model đã lưu, lệch tối đa **0,037** điểm F1 (≤ 0,2) → đạt.
- B4 thang toạ độ: cả 2B và 4B chọn `rel1000`, T3 đạt.
- B5: mỗi model đủ **2.023 / 2.023** lượt (289 khung × 7 lớp). 2B dùng lại 301 lượt của EXP-001 (cùng lời gọi).
- Gold đọc qua `read_for_scoring`: `gold_meta` có đủ 7 lớp (hash gold ghi trong `metrics_*.json`).

### 4.2 Theo lớp — gold v1 (F1 / P / R %, IoU 0,3; KTC 95 % bootstrap theo nhóm đơn vị)
| Lớp | Box gold | Nhóm đơn vị bootstrap | 2B F1 [KTC] · P · R | 4B F1 [KTC] · P · R |
|---|---|---|---|---|
| bent strand | 21 | 1 | 0,6 [0–1,7] · 0,3 · 4,8 | 0,0 · 0,0 · 0,0 |
| broken strand | 69 | 3 | 17,9 [0–31,1] · 11,1 · 46,4 | 19,1 [0–33,4] · 12,0 · 46,4 |
| crushed | 34 | 3 | 5,4 [0–13,3] · 3,0 · 26,5 | 5,6 [0–14,1] · 3,1 · 26,5 |
| deposit | 73 | 5 | 14,7 [1,2–27,5] · 9,0 · 39,7 | 14,0 [0–29,0] · 8,8 · 34,2 |
| long scratch | 119 | 2 | 0,5 [0–0,8] · 0,3 · 0,8 | 2,0 [0–3,4] · 1,4 · 3,4 |
| spaced strand | 124 | 4 | 1,9 [0–4,6] · 1,4 · 3,2 | 1,9 [0–4,6] · 1,4 · 3,2 |
| welded strand | 54 | 1 | 9,9 [0–20,7] · 5,9 · 31,5 | **48,9** [0–57,7] · 41,6 · 59,3 |
| **Gộp (NMS 0,5, 1 lớp "lỗi")** | 494 | — | **33,3** [20,4–38,8] · 27,3 · 42,7 | **30,5** [17,6–36,6] · 26,3 · 36,2 |

**Đọc đúng bảng này:**
- "Nhóm đơn vị bootstrap" = nhóm lỗi vật lý liên thông qua khung chung (FID-003 §3.5), **1–5 nhóm / lớp** — ít hơn số lỗi ở §2.2 vì các lỗi cùng xuất hiện trên một khung gộp thành một nhóm. **Mọi lớp < 5 nhóm, trừ deposit (5)** → theo luật Andy #70 / C1: **chỉ mô tả, không kết luận theo lớp**. KTC 0–x là hệ quả của 1–4 nhóm, không phải độ chính xác.
- Precision rất thấp ở mọi lớp trừ welded (4B): model hỏi "tìm lớp X" thường trả box ở mọi khung, kể cả khung không có X (khung sạch + khung lớp khác).
- Lỗi dài / mảnh (long scratch, spaced strand, bent) gần như không tìm được (F1 ≤ 2) ở cả hai model.

### 4.3 4B so 2B (C2 — chỉ báo)
- Gộp: 4B **30,5** vs 2B **33,3** — KTC chồng nhau rộng; không thấy 4B hơn.
- Theo lớp: giống nhau ở broken / crushed / deposit / spaced; 4B hơn rõ ở **welded (48,9 vs 9,9)** nhưng welded chỉ có **1 nhóm đơn vị** → có thể là một lỗi vật lý dễ thấy, không suy ra 4B giỏi welded.
- So với EXP-001 (2B, G-579, không cùng tập): F1 gộp 30,6 → nay 33,3 trên gold v1 — cùng mức.
- Chưa có KTC ghép cặp 4B − 2B (README §2.3 C2 chỉ yêu cầu báo F1); nếu cần kết luận chọn model → phép so ghép cặp riêng, ghi rõ là trên gold đã dùng.

### 4.4 Chạy tại chỗ (C4)
| | 2B | 4B (bỏ 4 lượt lỗi — CA-012) | Ngưỡng |
|---|---|---|---|
| VRAM đỉnh | 4.437 MB | **3.569 MB** | ≤ 5,5 GB |
| s / lượt trung vị (p90) | 2,29 (2,53) | 3,23 (3,51) | ≤ 10 |
| Không đọc được | 28 / 2.023 = **1,38 %** | **0 %** | ≤ 5 % |
| Thời gian chạy | ~1,1 h | ~1,8 h | — |
- **4 lượt 4B đầu** (khung `C01_A01_frame_000018`, lớp bent / broken / crushed / deposit) đo lúc lỗi nạp model 2 lần: 50–52 s, 5.773–5.777 MB → **không tính** vào hiệu năng. `metrics_qwen3vl_4b.json → perf` (ghi tự động) **còn gồm** 4 lượt này (5.777 MB) — đọc theo bảng trên. Câu trả lời của 4 lượt không bị ảnh hưởng (sinh tất định, không lấy mẫu).
- 4B lượng tử nf4 dùng **ít VRAM hơn** 2B fp16 (3.569 vs 4.437 MB) nhưng chậm hơn ~1,4 lần.

## 5. Kết luận: **ĐẠT** (C0)
- **C0 đạt:** hiệu chuẩn lệch ≤ 0,037; 2 model × 2.023 lượt đủ; gold đọc qua `read_for_scoring`.
- **C4 đạt** cả hai model (4B tính sau khi bỏ 4 lượt lỗi CA-012).
- **C1 (theo lớp):** chỉ mô tả — mọi lớp ≤ 5 nhóm đơn vị. Zero-shot box của Qwen3-VL 2B / 4B trên hydro_sim **thấp**: tốt nhất broken / deposit ~14–19 F1, welded 4B 48,9 (1 nhóm); lỗi dài / mảnh ~0–2.
- **C2:** 4B **không hơn** 2B ở mức gộp (30,5 vs 33,3); khác biệt theo lớp không đủ đơn vị để kết luận. Không có căn cứ chọn 4B làm model nháp vì chất lượng; 2B nhanh hơn.
- **Không phải quyết định "good enough?"** — đó là E6 (Andy), sau khi có mask SAM 3 (EXP-003). Số này là đầu vào tầng (b) của EXP-003 (box 2B và 4B → SAM 3).

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chấm theo lớp trên G-cân (trộn val + test, PA-013 Q3). Không mở TEST (S8: một lần / bản model).
- Không train (Stage 2 = FID-007 chưa viết).
- Gold dùng nhãn chuyên gia Hydro (PA-017 A): so được với Auto_Label; ảnh hưởng của chuẩn gán lên số tuyệt đối ghi ở LVL-RPT-006.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Soạn theo phép chia v1 (Andy #173 / #176) — không chạy, đã thay |
| v0.2 | 2026-10-12 | Viết lại theo gold đóng băng (Andy #219 "dùng A", CT-016): gold 289 khung / 494 box, dev từ TRAIN v3, chấm qua `read_for_scoring`, ước tính GPU ≈ 3 h. Tệp cũ `frames_val_v03.txt` (phép chia v1) còn trong thư mục — chờ Andy cho xoá |
| v1.0 | 2026-10-12 | **APPROVED** — Andy #220 "duyệt EXP-002". Nội dung như v0.2. Đã xoá `frames_val_v03.txt` (Andy cho xoá, 2026-10-12) |
| v1.1 | 2026-10-12 | **DONE** — kết quả §4 / §5 (lượt chạy kết thúc 10:58, mã thoát 0): ĐẠT C0 + C4; theo lớp chỉ mô tả (1–5 nhóm đơn vị); 4B gộp 30,5 vs 2B 33,3. Sự cố CA-012 (4B nạp 2 lần, 4 lượt đầu chậm) — dừng + chạy lại (Andy #234), 4 lượt loại khỏi số hiệu năng |
