# LVL-EXP-058 — Lô M0 30 ảnh tính giờ: sửa nháp đầy đủ (D) vs vẽ tay (M), 15 cặp, 6 task xen kẽ → ô 5 thời điểm B (bằng chứng Phase 1B)
ID: LVL-EXP-058 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: SRS-P1-005 / 006 · BO-07 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED **§4 B** (thiết kế M0 — chốt từ v0.2, Andy #1698) · §3.4.5 bước 4 · QĐ 73 (Phase 1B = nháp giúp người: nhanh hơn, chất lượng không kém) · QĐ 117 (good enough = tiết kiệm công) · **QĐ 146** (D4, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · K7 · nối [EXP-057](../LVL-EXP-057_20261026_STAGE0_VONG2_TRON_CHUOI_MICROPILOT/README.md)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-058 -- python experiments/LVL-EXP-058_20261026_LO_M0_30_ANH_TINH_GIO/exp058.py <bước>` | Phần nặng: `runs/LVL-EXP-058/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đo **giờ công thật**: sửa nháp pipeline (box + mask + OBB + tên) có nhanh hơn vẽ tay mà **không tăng bỏ sót** không → quyết Stage 1 có dùng nháp (ô 5 thời điểm B) |
| Chỉ số | **Chính:** phút / ảnh hoàn tất, tổng D vs tổng M (3 task mỗi bên) · phụ: phút / vết xác nhận · ACCEPT / EDIT / DELETE / ADD · tỉ lệ nháp giữ nguyên · vết người thêm · vết bỏ sót sau duyệt (audit mù 6 ảnh) · box / mask / OBB / class đạt chuẩn · GPU / USD |
| Đầu vào | ~30 ảnh `hold` (không train / VALID / GT3 / kho / ảnh mẫu / `test` / micro-pilot) · nguồn nháp = nguồn ô 5 thời điểm A chọn (EXP-057) — theo [RPT-032](../../docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8 dự kiến **RF-DETR ô dải cáp** (bản chính thức sau task 44, lọc box cả dải, checkpoint cuối) + SAM 3 + OBB + tên ảnh mẫu top-3 · Class Card ontology v1.5 |
| Đầu ra | 6 task CVAT × 5 ảnh · bảng cặp → task · `results/m0.json` · ô 5 thời điểm B (`decide.record`) |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | M (vẽ tay) cùng cặp ảnh |
| Cải thiện | `STAGE1_WITH_DRAFTS` → EXP-059 vòng Stage 1 → Stage 2 |

## 1. Mục tiêu
FID-018 §4 B: sản phẩm thắng / thua ở **công người**, không ở F1 trên 24 ảnh (QĐ 117). EXP này là bằng chứng Phase 1B (QĐ 73).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — nguyên FID-018 §4 B)
| Mục | Chốt |
|---|---|
| Thiết kế | ~30 ảnh ghép **15 cặp giống nhau** (cùng video, số box nháp gần nhau, ánh sáng / bóng tương tự) → mỗi cặp một ảnh **D** (sửa nháp) một ảnh **M** (vẽ tay), Claude chia ngẫu nhiên (seed ghi trước) · **6 task × 5 ảnh xen kẽ D / M**, task đầu D hay M theo seed · ghi bảng cặp → task |
| Luật làm | kiểm **toàn ảnh** ở cả hai chế độ (chống tin nháp) · Andy tự xem đồng hồ, ghi phút mỗi task (trừ lúc nghỉ) · "hoàn tất" = qua cổng checklist `pipeline pull` |
| Chỉ số chính | phút / ảnh hoàn tất = phút task ÷ 5, tổng D vs tổng M; 30 ảnh chỉ thấy chênh lớn → chênh nhỏ = INCONCLUSIVE |
| Báo theo cặp | số không cần đồng hồ (ADD / DELETE / vết thêm / vết bỏ sót) theo cặp; thời gian chỉ theo task |
| Quyết định | `STAGE1_WITH_DRAFTS` khi D nhanh hơn M rõ **và** không tăng bỏ sót vết nặng · `STAGE1_FROM_SCRATCH` khi D không nhanh hơn hoặc bỏ sót tăng · `INCONCLUSIVE` khi chênh nhỏ — **INCONCLUSIVE ≠ không có lợi ích** |
| "Nhanh hơn rõ" (đề xuất, Andy chốt khi duyệt) | tổng phút D ≤ **0,8 ×** tổng M (tiết kiệm ≥ 20 %) và ≥ 2 / 3 cặp task D nhanh hơn M |
| Audit | 6 ảnh (3 D + 3 M) vẽ lại mù sau ≥ 1 ngày → vết bỏ sót; một người vừa gán vừa audit → ghi giới hạn |
| Không đo | giờ công từng nguồn nháp khác (chỉ một nguồn) · mức tin nháp |

Tiền đề: chỉ chạy khi ô 5 thời điểm A = `PILOT_WITH_DRAFTS` (EXP-057). Nếu A = `TECH_INCONCLUSIVE` → M0 = **chẩn đoán**, không triển khai chính thức (W5).

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `select` | CPU | chọn 30 ảnh + ghép cặp + chia D / M + xếp task (seed) — khoá trước khi tạo nháp | `results/m0_plan.json` |
| `drafts` | GPU | chuỗi EXP-057 (nguồn khoá) cho 15 ảnh D | `runs/LVL-EXP-058/drafts.json` |
| `push` | CVAT | 6 task (D có nháp, M trống) | `results/cvat_tasks.json` |
| `pull --confirm` | CVAT | nhãn + phút Andy báo | `runs/LVL-EXP-058/labels.json` |
| `audit_push` / `audit_pull` | CVAT | 6 ảnh vẽ lại mù sau ≥ 1 ngày | `runs/LVL-EXP-058/audit.json` |
| `score` → `record` | CPU | chỉ số §2 → đề xuất ô 5 B → Andy xác nhận → `decide.record` | `results/m0.json` |

Chi phí (V3): Andy ~1–1,5 giờ + audit ~15 phút · GPU ~10 phút · 0 USD.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không báo phút theo cặp (Andy #1698 — tự xem đồng hồ theo task) · không đo nhiều nguồn nháp (giữ đơn giản).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D4; thiết kế = FID-018 §4 B) — chờ Andy duyệt; phụ thuộc EXP-057 ô 5 thời điểm A |
