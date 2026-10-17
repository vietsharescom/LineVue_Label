# LVL-EXP-018 — Qwen3-VL 2B / 4B với prompt kiểu khách: tìm lỗi + tự đặt tên lỗi trên ảnh LineVue
ID: LVL-EXP-018 | Version: v1.2 | Status: DONE | Date: 2026-10-17
Truy vết: SRS-P1-002 / 003 · SRS §5b D-06 / D-08 / D-09 · [nguồn Andy #512](../../docs/records/source/20261017_andy_stage0_kham_pha.md) (khách chỉ đưa prompt → Qwen nhận dạng + đặt tên → thống kê → người duyệt) · [nguồn Andy #620–#624](../../docs/records/source/20261017_andy_prompt_khach.md) · [LVL-DS-002](../../docs/records/datasets/LVL-DS-002_20261017_LINEVUE.md) · nối tiếp [LVL-EXP-017](../LVL-EXP-017_20261017_QWEN_ZEROSHOT_LINEVUE_IMAGE_LEVEL/README.md) · CT-024
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-018 -- python experiments/LVL-EXP-018_20261017_QWEN_PROMPT_KHACH_DAT_TEN/exp018.py --set sample50` (rồi `--set train_dev`) | Phần nặng: `runs/LVL-EXP-018/` (ngoài git)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Thử đúng quy trình Andy mô tả (#512): khách chỉ đưa **prompt mô tả lỗi**, Qwen **tìm + tự đặt tên** lỗi — đo nhận ra ảnh lỗi tốt hơn EXP-017 không, và Qwen gọi lỗi là gì |
| Phương án / biến thể | **Phương án A — biến thể A2a** (P1 khách, có gợi ý loại lỗi) **và A2b** (P2 mở) · [RPT-015 sơ đồ mã](../../docs/records/reports/LVL-RPT-015_20261017_STAGE0_QWEN_SAM3_LINEVUE/README.md) |
| Chỉ số | AIMS §13.1 **E10 — cấp ảnh, chỉ có / không**: **P / R / F1** chính + TPR / FPR / Youden J + TP / FN / FP / TN + KTC 95 % bootstrap theo nhóm; AUROC không tính được (Qwen không trả điểm tin cậy). Thêm **bảng tần suất tên lỗi** (ảnh lỗi vs ảnh tốt) |
| Đầu vào | Bộ sạch LineVue v1, phép chia v4, `train_dev`: mẫu 50 (cùng 50 ảnh EXP-017) → toàn bộ 296 ảnh (157 lỗi / 139 tốt) |
| Đầu ra | Điểm + tên lỗi mỗi ảnh (lưu thô) |
| Độ chính xác | `train_dev` 296 ảnh, Qwen 2B: **P1 khách** P 0,57 / R 0,31 / F1 0,40, FPR 0,26, **Youden 0,05** (KTC −0,08–0,17) · **P2 mở** P **0,79** / R 0,17 / F1 0,27, FPR **0,05**, **Youden 0,12** (0,04–0,22) · mốc P0 Youden **0,27** (0,13–0,43). 4B (mẫu 50): P1 / P2 Youden **0,00** (báo lỗi gần mọi ảnh) |
| Ổn chưa | **Không hiệu quả.** Prompt kiểu khách **kém hơn** mốc P0 ở việc tìm ảnh lỗi; **tên lỗi** chỉ lặp từ gợi ý ("dirt" 87 / "rust" 9 — gọi cả ảnh tốt "dirt" 55) hoặc một từ duy nhất ("crack") → không dùng được để đề xuất lớp. Dừng sớm phần 4B `train_dev` (Andy tin #641) |
| So với model nào | P0 = EXP-017 point (prompt "defect on the cable", ép nhãn "defect") trên cùng ảnh, chấm lại cùng hàm; 2B vs 4B |
| Cải thiện | Đổi **bên tìm lỗi**: Phương án B (RPT-014 §5.1) — [EXP-021](../LVL-EXP-021_20261017_PHUONG_AN_B_QWEN_SAM3_POINT_OBB/README.md) "mắt" Qwen so với ảnh tốt + Qwen chỉ đặt tên vùng crop; giữ P2 (ít báo nhầm, FPR 0,05) làm bước **xác nhận** |

## 1. Mục tiêu
EXP-014 / 017 dùng prompt chung do Claude đặt và **ép nhãn "defect"** → bước "Qwen đặt tên, thống kê tên → người duyệt" của Andy **chưa được thử** (RPT-014 v0.6 §3.0). EXP này thử 2 prompt Qwen được tự đặt tên.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
| Prompt | Nguyên văn (gửi Qwen, 1 dòng) | Vì sao |
|---|---|---|
| **P0** (mốc, không chạy lại) | *"Point to every defect on the cable in this image. Output a JSON list only: [{"point_2d": [x, y], "label": "defect"}]. If there is none, output []."* | EXP-017 point — mốc so |
| **P1 khách** | *"This is an inspection image of a cable. The defects can be dirt on the cable, plastic stuck on the cable, or paint or rust. Point to every defect on the cable and name each one in 1-3 words. Output a JSON list only: [{"point_2d": [x, y], "label": "<defect name>"}]. If there is no defect, output []."* | câu ví dụ Andy #512 *"lỗi dây cáp bị dơ bẩn, bám plastic hay sơn gỉ sét"* (Claude dịch) — prompt kiểu khách có **gợi ý loại lỗi** |
| **P2 mở** | *"Look carefully at the cable in this inspection image. If any part of the cable looks damaged or abnormal, point to each problem and describe it in 1-3 words of your own. Output a JSON list only: [{"point_2d": [x, y], "label": "<short name>"}]. If the cable looks normal, output []."* | mẫu khác (Andy #623): **không gợi ý** loại lỗi, cho phép "bình thường" rõ ràng — xem gợi ý giúp hay làm Qwen chiều theo câu hỏi (Hydro: prompt theo loại lỗi precision 0,04–0,08) |

| Tiêu chí | Chỉ số (E10) | Ngưỡng | Đơn vị đếm |
|---|---|---|---|
| C0 hợp lệ | — | mọi ảnh chạy xong 2 prompt × 2 model; số trả lời hỏng ghi thật; VRAM đỉnh ≤ 6 GB | lượt hỏi |
| C1 nhận ảnh lỗi | **P / R / F1** (chính) · TPR / FPR / Youden · KTC nhóm | không có ngưỡng đạt — phép so với P0 (Youden 0,27) | ảnh / nhóm |
| C2 tên lỗi | tần suất tên trên ảnh lỗi vs ảnh tốt | mô tả; không chấm đúng / sai (chưa có lớp gold) | tên |
- Dạng: **chỉ point** (EXP-017: point > box rõ rệt). Model 2B fp16, 4B nf4 như EXP-017. `do_sample = false`, `max_pixels` 1.016.064, thang `rel1000`.
- Ảnh "có lỗi" = ≥ 1 điểm đọc được; trả lời hỏng = "không thấy", đếm riêng. Không mở `hold` / đề thi. Kết quả **theo nhãn khách**, chưa diễn giải nghiệp vụ (nhãn nhiễu: ố màu trên `good`, nhãn theo đoạn khung — RPT-014 §1.4).
- Bước: mẫu 50 → xem nhanh → toàn bộ `train_dev`.

## 3. Cách chạy
`config.yaml` (prompt nguyên văn), `exp018.py` (chạy + chấm + thống kê tên; P0 chấm lại từ `runs/LVL-EXP-017/raw_point_*.jsonl` bằng cùng hàm). Ước GPU (V3): mẫu 50 ~5 phút; `train_dev` ~30 phút.

## 4. Kết quả (V0 — `results/metrics_*.json`; log `runs/LVL-EXP-018/stdout_20261017T19*.log`; theo nhãn khách, chưa diễn giải nghiệp vụ)
**Đã chạy:** mẫu 50 đủ 2 prompt × 2 model; `train_dev` đủ **2B** × 2 prompt; **4B `train_dev` dừng giữa P1 (~80 / 246 ảnh) theo Andy tin #641** ("vậy dừng và qua 021") — mẫu 50 4B đã cho Youden 0,00 cả P1 / P2. Chấm bằng `exp018.py --score-only` trên câu trả lời đã lưu.

### 4.1 Bảng tổng `train_dev` (296 ảnh: 157 lỗi / 139 tốt) — Qwen 2B (E10 cấp ảnh chỉ có / không)
| Prompt | TP / FN / FP / TN | P / R / F1 | FPR | **Youden J** (KTC 95 % nhóm) | Theo nhóm R / FPR | Trả lời hỏng | Giây / ảnh |
|---|---|---|---|---|---|---|---|
| P0 (EXP-017, mốc) | 95 / 62 / 46 / 93 | 0,67 / 0,61 / 0,64 | 0,33 | **0,27** (0,13–0,43) | 0,95 / 0,40 | 0 | 0,6 |
| P1 khách #512 | 48 / 109 / 36 / 103 | 0,57 / 0,31 / 0,40 | 0,26 | **0,05** (−0,08–0,17) | 0,75 / 0,31 | **131** | 2,6 |
| P2 mở | 26 / 131 / 7 / 132 | **0,79** / 0,17 / 0,27 | **0,05** | **0,12** (0,04–0,22) | 0,75 / 0,06 | 2 | 0,6 |
- **⚠ P1: 131 / 296 trả lời bị cắt cụt** — Qwen lặp `"dirt"` tới hết 512 token, JSON không đóng → theo luật đã chốt tính "không thấy" → R / FPR của P1 **bị méo xuống**; phần đọc được cho thấy các trả lời này đều là "dirt" → nếu cứu được, P1 sẽ gần "báo mọi ảnh" như 4B. Kết luận không đổi.

### 4.2 Mẫu 50 (25 lỗi / 25 tốt) — 2B + 4B
| Model · prompt | P / R / F1 | FPR | Youden | Tên trên ảnh lỗi | Tên trên ảnh tốt |
|---|---|---|---|---|---|
| 2B P0 | 0,68 / 0,68 / 0,68 | 0,32 | 0,36 | defect 17 | defect 8 |
| 2B P1 | 0,62 / 0,32 / 0,42 | 0,20 | 0,12 | dirt 12 · paint 1 | dirt 7 · rust 1 |
| 2B P2 | 0,89 / 0,32 / 0,47 | 0,04 | 0,28 | crack 8 | crack 1 |
| 4B P0 | 0,62 / 0,52 / 0,57 | 0,32 | 0,20 | defect 13 | defect 8 |
| 4B P1 | 0,50 / 0,96 / 0,66 | 0,96 | **0,00** | dirt on cable 23 · black tape 1 | dirt on cable 24 |
| 4B P2 | 0,50 / 1,00 / 0,67 | 1,00 | **0,00** | twisted strands 20 · surface scratch 2 | twisted strands 16 · **no damage 7** · normal cable 1 |
- 4B P2 trả điểm có nhãn **"no damage" / "normal cable"** → luật "≥ 1 điểm = có lỗi" tính là báo lỗi (méo FPR lên). Ghi nhận, không đổi luật sau khi đã chốt.

### 4.3 Tên lỗi Qwen đặt (2B, `train_dev`)
| Prompt | Số tên khác nhau (ảnh lỗi / tốt) | Ảnh lỗi | Ảnh tốt |
|---|---|---|---|
| P1 khách | 3 / 2 | dirt 87 · rust 9 · paint 1 | dirt 55 · rust 4 |
| P2 mở | 1 / 2 | crack 41 | crack 6 · rust 1 |

![Hình 1 — TPR vs FPR: 3 prompt × 2 model (4B = mẫu 50)](figs/fig1_tpr_fpr_prompts.png)

![Hình 2 — Top tên lỗi Qwen đặt: ảnh lỗi vs ảnh tốt](figs/fig2_defect_names.png)

![Hình 3 — Ví dụ có điểm + tên lỗi, ghi tên tệp gốc (mẫu 50): ảnh tốt cũng bị gọi "dirt" / "crack" / "twisted strands"](figs/fig3_examples_names.png)

## 5. Kết luận
**Phương án A (Qwen vừa tìm vừa đặt tên trên cả ảnh, prompt kiểu khách) không dùng được cho Stage 0** trên LineVue: (1) tìm ảnh lỗi **kém hơn** prompt chung (Youden 0,05 / 0,12 vs 0,27; 4B 0,00); (2) **tên lỗi không phản ánh ảnh** — Qwen nhỏ lặp từ gợi ý trong prompt hoặc dùng một từ cho mọi ảnh → bước "thống kê tên → đề xuất lớp" (Andy #512) không có dữ liệu để gom. C0 ĐẠT cho phần đã chạy (2B `train_dev` đủ; VRAM ≤ 4,5 GB).

## 6. Đánh giá, bài học
- **Gợi ý loại lỗi trong prompt làm Qwen nhỏ chiều theo câu hỏi** — cùng hiện tượng Hydro (prompt theo loại lỗi precision 0,04–0,08, EXP-002 / 004).
- **P2 mở rất ít báo nhầm** (FPR 0,05, P 0,79) nhưng bắt ít (R 0,17) → hợp làm bước **xác nhận** sau một bước tìm khác, không làm bước tìm.
- **Hỏng định dạng:** prompt dài + liệt kê lỗi làm 2B lặp tới hết token (131 / 296) → cần `max_new_tokens` thấp / dừng khi lặp ở thử nghiệm sau.
- **Nhãn "normal" trong điểm** (4B P2) → luật chấm sau nên coi nhãn kiểu "normal / no damage" là không lỗi (chốt trước khi chạy).
- Hướng tiếp: Phương án B — EXP-021 (Qwen "mắt" + kNN ảnh tốt → Qwen đặt tên vùng crop → SAM 3 point + OBB).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.2 | 2026-10-17 | Sửa nhỏ (Andy tin #666): dòng §0 "Phương án / biến thể" theo sơ đồ mã RPT-015; Word `report_v1.2.docx`; không đổi số / kết luận |
| v1.1 | 2026-10-17 | **DONE** — kết quả §0 / §4–§6 + 3 hình (`fig_exp018.py`) + Word `report_v1.1.docx`; 4B `train_dev` dừng sớm theo Andy tin #641 (mẫu 50 4B đủ); ghi 131 trả lời P1 cắt cụt + nhãn "no damage" 4B P2 |
| v1.0 | 2026-10-17 | **APPROVED** — Andy #623 "vậy thử thêm 1 mẫu khác promt" + #624 "ok": P1 (câu #512) + P2 (mở) — Qwen tự đặt tên; thay phạm vi EXP-018 cũ (A yes / no · B crop · C1 / C2 — chưa có README, đề xuất ở PROJECT_STATUS CT-024) |
