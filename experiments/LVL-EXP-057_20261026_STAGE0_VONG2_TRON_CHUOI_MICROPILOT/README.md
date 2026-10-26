# LVL-EXP-057 — Stage 0 vòng 2 trọn chuỗi: box nguồn mới → SAM 3 mask → OBB → tên top-3 → CVAT · micro-pilot 6 ảnh (cổng C) + annotation trọn bộ trên VALID (cổng B) → ô 5 thời điểm A
ID: LVL-EXP-057 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: slide James 1 ô 1–5 · SRS-CS-001…010 · SRS-P1-005 / 006 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4.4 (cổng B annotation · cổng C công người) · §3.4.5 bước 3 (micro-pilot "ngay khi có nguồn cải thiện đầu tiên", QĐ 142 / 143) · §4 A (trọn bộ predicted-box) · **QĐ 146** (D3, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · **[RPT-032](../../docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8 đề xuất 1 / 3 / 5 / 7** (Andy #1869: "kết quả … khả quan bám theo đó mà làm các exp mới cho deploy phải đồng bộ") · Andy #1855 / #1863 · nối [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) (cùng chuỗi, nguồn cũ) · nguồn box từ [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) / N4 · tên từ [EXP-052](../LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/README.md) v0.3
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-057 -- python experiments/LVL-EXP-057_20261026_STAGE0_VONG2_TRON_CHUOI_MICROPILOT/exp057.py <bước>` | Phần nặng: `runs/LVL-EXP-057/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Lần đầu chạy **kiểu deploy** với nguồn box mới: ảnh vào → box (RF-DETR ô dải cáp / N4) → mask SAM 3 → OBB → tên top-3 ảnh mẫu → nháp trong CVAT. Trả lời: (B) annotation trọn bộ có đạt trên VALID không · (C) sửa nháp có nhanh hơn vẽ tay không (thăm dò, 6 ảnh) |
| Chỉ số | **B (chính):** tỉ lệ vết có **annotation hoàn chỉnh** = đúng chỗ (ghép tâm 1–1) + đúng tên top-1 / top-3 + mask đạt + OBB đạt (Andy đánh dấu) — VALID, theo lớp + gộp · **C (thăm dò):** phút / ảnh D (sửa nháp) vs M (vẽ tay), vết người thêm, vết bỏ sót audit · phụ: % mask đạt / % OBB đạt tách riêng · ACCEPT / EDIT / DELETE / ADD · GPU giây / ảnh |
| Đầu vào | **nguồn box = RF-DETR ô dải cáp** ([RPT-032](../../docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8 đề xuất 1 — nhánh tốt nhất pilot R1-tile R@10 0,52 / P 0,60 / F1 0,56 VALID) **+ luật ghi trước: bỏ box cạnh ngắn ≥ 0,8 bề rộng dải** (§6.6: còn R 0,44 / F1 0,50) **+ checkpoint cuối** (đề xuất 3), K = 10 nháp / ảnh (§6.2 chưa bão hoà) · lần chạy đầu = bản thử (45 ảnh train, ghi rõ); sau task 44 thay bằng EXP-056 chính thức · GPT chỉ thêm vào (N4) nếu EXP-054 cho thấy bù được vết RF-DETR sót (đề xuất 4; B1 26/10 `INCONCLUSIVE` do FP) · SAM 3 M0 (QĐ 87, như EXP-053) · `obb_from_mask` · **tên = ảnh mẫu top-3 làm gợi ý cho người chọn** (đề xuất 7, QĐ 134): cấu hình khoá EXP-052 v0.3, chưa có → C1 logistic A-mới (EXP-053, top-1 0,48 / top-3 0,80 oracle), ghi rõ; tên RF-DETR chỉ là ứng viên (EXP-056 §4f) · VALID 15 ảnh / 172 vết · micro-pilot 6 ảnh `hold` |
| Đầu ra | task CVAT nháp đầy đủ (VALID đánh dấu + micro-pilot) · `results/score_B.json` · `results/micropilot.json` · ghi ô 5 (`decide.record`) |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | EXP-053 (nguồn cũ N3, cùng chuỗi) · trần = chuỗi chạy trên **box Andy** (mask / OBB / tên khi box đúng) |
| Cải thiện | ô 5 = `PILOT_WITH_DRAFTS` → EXP-058 (M0 30 ảnh) |

## 1. Mục tiêu
EXP-054 / 055 / 056 chỉ thử **bước tìm box**. FID-018 §3.4.4 yêu cầu cổng B (annotation trọn bộ không giảm ở 4 lớp chính) và cổng C (công người) trước khi đi tiếp M0. EXP này nối lại cả chuỗi trên nguồn mới, đúng hình dạng sẽ deploy (Phase 1A / 1B — QĐ 73).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Phần B — annotation trọn bộ trên VALID (chính):**
- Chạy chuỗi trên 15 ảnh VALID (box nguồn khoá, K = 10 / ảnh) **và** trên box Andy (trần) → task CVAT đánh dấu `mask_dat` / `obb_dat` (như task 43 EXP-053, label `kiem`) — Andy ~25–35 phút (V3).
- Đúng chỗ = ghép tâm 1–1 (CA-051); đúng tên = `class_id` dự đoán (top-1) = lớp vết; báo kèm top-3.

- Theo FID-018 §4 A, mask / OBB / trọn bộ là **mô tả, so nguồn** (không ngưỡng cứng); cổng B (§3.4.4) = "box + mask + OBB + lớp trọn bộ **không giảm** ở 4 lớp chính" so với chuỗi cũ. Vì vậy:

| Tiêu chí | Chỉ số | Luật (khoá) | Đơn vị |
|---|---|---|---|
| B1 trọn bộ (predicted-box) | tỉ lệ vết có annotation hoàn chỉnh (đúng chỗ 1–1 + tên top-1 đúng + mask đạt + OBB đạt) | **không thấp hơn** EXP-053 N3 cùng định nghĩa (hiệu ghép cặp; GT3 ≠ VALID → so trên cùng chuỗi chạy lại N3 trên VALID nếu có, không thì ghi "khác tập — mô tả") | vết |
| B2 theo lớp | % mask đạt · % OBB đạt (tách) trên box đúng chỗ, 4 lớp chính | báo; lớp giảm rõ so trần (box Andy) → ghi | box |
| B3 tên gợi ý | top-1 / top-3 trên box đúng chỗ; ảnh mẫu vs `cls` RF-DETR **trên cùng box** (RPT-032 đề xuất 7) · **tên người chọn ∈ top-3 / = top-1 / ngoài danh sách** (CONS-045 Pilot P-9) | mô tả | box |

Lớp < 10 vết → `NOT_EVALUABLE`. Mọi số ghi `PRODUCTIVITY_NOT_VERIFIED` tới khi có phần C.

**2.2 Phần C — micro-pilot 6 ảnh (thăm dò, FID §3.4.5 bước 3):**
- 6 ảnh từ `hold` (không train / VALID / GT3 / kho S4 / ảnh mẫu / `test`), khác video VALID, chọn **trước khi xem nháp**: 3 cặp ghép theo độ khó (số box nguồn + có / không bóng), trong cặp D / M chia theo seed `20261026`.
- D = sửa nháp đầy đủ (box R1-tile đã lọc + mask + OBB + tên top-1, top-3 trong thuộc tính) · M = vẽ tay (RPT-032 đề xuất 5: "3 sửa nháp R1-tile + 3 vẽ tay, cặp theo độ khó", ngay sau đề xuất 3 — **không chờ** task 44). Một task CVAT, thứ tự xen kẽ theo seed; Andy tự ghi phút mỗi ảnh (QĐ 142 — Andy #1698 "tôi tự xem đồng hồ").
- Ghi: phút D vs M · **ACCEPT / EDIT / DELETE / ADD từng ảnh** (CONS-045 Pilot P-7; như FID-018 §4 B) · tên chọn ∈ top-3 · audit mù 2 ảnh sau ≥ 1 ngày. **Không kết luận hiệu quả** (6 ảnh) — chỉ ghi `KHA_THI` / `KHONG_KHA_THI` / `INCONCLUSIVE` (thăm dò).

**2.3 Ô 5 thời điểm A (`decide.record`) — luật FID-018 §4 A nguyên văn:** quyết **theo gộp (1 lớp `defect`)**, theo lớp chỉ mô tả: nguồn đi tiếp có nháp nếu **precision và recall** ghép tâm đều **không thua rõ** nguồn kia ("thua rõ" = KTC 95 % của hiệu ghép cặp không chứa 0); "≥ 50 % mask đạt" = **tín hiệu phụ**, không phải cổng cứng → `PILOT_WITH_DRAFTS` (+ nguồn) / `PILOT_MANUAL` / `TECH_INCONCLUSIVE` — **chưa** phải YES chính thức. Ghi kèm kết quả micro-pilot (thăm dò). EXP-053 đã có đề xuất máy `TECH_INCONCLUSIVE`, Andy "quá yếu, chưa good enough" (#1782, CT-078) → lần này ghi lại cho nguồn mới; Andy xác nhận trước khi ghi.
**2.4 Giới hạn:** VALID 3 video · một người vừa vẽ vừa đánh dấu · mask SAM 3 không có mask người làm gold (chỉ đánh dấu đạt / không) · 6 ảnh chỉ thăm dò.

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `select` | CPU | chọn 6 ảnh micro-pilot (luật §2.2, seed) — khoá | `results/micropilot_select.json` |
| `boxes` | GPU | nguồn box khoá trên VALID + 6 ảnh (dùng lại `exp056.predict` / N4) | `runs/LVL-EXP-057/boxes_*.json` |
| `sam3` | GPU | mask M0 + OBB cho box nguồn + box Andy (dùng lại `exp053.sam3`) | `runs/LVL-EXP-057/masks_*.npz` |
| `name` | GPU nhẹ | tên top-3 (cấu hình EXP-052 khoá) | `runs/LVL-EXP-057/names_*.json` |
| `push` | CVAT | task đánh dấu VALID + task micro-pilot (D có nháp, M trống) | `results/cvat_tasks.json` |
| `pull --confirm` | CVAT | đọc đánh dấu + phút | `runs/LVL-EXP-057/marks.json` |
| `score` | CPU | cổng B + C → ô 5 đề xuất | `results/score_B.json` · `results/micropilot.json` |

Chi phí (V3): GPU ~10–20 phút · 0 USD · Andy ~25–35 phút (đánh dấu) + ~20–30 phút (micro-pilot).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không đợi M0 30 ảnh mới biết chuỗi có chạy được (QĐ 142: micro-pilot sớm) · không chấm mask bằng mIoU với mask SAM 3 (không có mask người — FID §4) · không dùng GT3 chọn gì (QĐ 142).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D3; Andy #1855 / #1863 / #1867) · đồng bộ RPT-032 §8 (nguồn RF-DETR ô dải cáp + lọc box cả dải + checkpoint cuối; micro-pilot R1-tile; tên ảnh mẫu top-3) + luật ô 5 = FID-018 §4 A nguyên văn (Andy #1868 / #1869) — chờ Andy duyệt; phần A chạy được sau CT-080, phần B cần task đánh dấu VALID |
