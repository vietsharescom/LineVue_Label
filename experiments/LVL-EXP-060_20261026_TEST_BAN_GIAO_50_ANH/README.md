# LVL-EXP-060 — Test bàn giao 50 ảnh LineVue (QĐ 65): chạy pipeline đã khoá MỘT LẦN trên ảnh chọn mù từ phần khoá `test`, kiểm bằng mắt + P / R cấp ảnh theo nhãn khách → bàn giao Phase 1
ID: LVL-EXP-060 | Version: v0.1 | Status: DRAFT | Date: 2026-10-26
Truy vết: slide James 3 ô 1 (*"Test with LineVue data · Small initial sample set (~50 images) · Visual inspection of output quality & results"*) → **SRS-P1-001** (đổi → test bàn giao, **QĐ 65**) · QĐ 73 (deploy = Phase 1A / 1B — báo cáo ghi rõ mốc nào) · QĐ 101 (`gold_final` cũng lấy từ `test` = `inspection_14`) · [FID-009](../../docs/features/LVL-FID-009_20261011_DATA_SPLIT.md) (phép chia, kiểm rò; TEST mở một lần / bản phát hành) · [FID-011](../../docs/features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) v3.2 §7b (QĐ 101) · [FID-008 v1.5](../../docs/features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) §3.11 · PA-042 (ngày deploy chưa chốt) · **QĐ 146** (D7, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md))
Owner: Andy Phan | Author: Claude | Chạy (MỘT LẦN, khi bàn giao): lệnh pipeline FID-008 / 019 + `python scripts/run_exp.py LVL-EXP-060 -- …` | Phần nặng: `runs/LVL-EXP-060/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy; **chạy cuối cùng, sau D1–D6 + D8–D10**)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Bằng chứng bàn giao: pipeline **đã khoá** (nguồn box, tên, model v1 nếu có) chạy trên ~50 ảnh LineVue **chưa từng dùng khi xây dựng**, người xem bằng mắt chất lượng nháp + số cấp ảnh |
| Chỉ số | **Chính (QĐ 65):** P / R / F1 **cấp ảnh** (ảnh có ≥ 1 nháp sau ngưỡng khoá = dự đoán "anomaly") theo **nhãn khách** good / anomaly, KTC 95 % bootstrap theo đơn vị · **kiểm bằng mắt** (Andy): mỗi ảnh chấm `tot` / `dung_duoc` / `kem` cho nháp (box + mask + OBB + tên) theo rubric khoá trước · phụ: nháp / ảnh · giây / ảnh trên máy hiện có (SRS-P1-003) · báo nhầm trên ảnh good |
| Đầu vào | role `test` = `inspection_14` (V0: **226 ảnh · 120 anomaly / 106 good · 83 đơn vị · 1 video**) — chọn mù ~50 ảnh, cân good / anomaly, mỗi đơn vị ≤ 1 ảnh, seed ghi sổ, **không mở ảnh / không chạy model khi chọn** (QĐ 65) |
| Đầu ra | `results/handover.json` · hình nháp 50 ảnh · bảng kiểm bằng mắt · Word báo cáo bàn giao (tiếng Anh cho James — CLAUDE.md) |
| Độ chính xác / Ổn chưa | (chưa chạy) |
| So với | không so (một lần, mô tả) — so sánh có cổng nằm ở `gold_final` (FID-008 §3.11 A / B) |
| Cải thiện | sau bàn giao: phiên bản pipeline tiếp |

## 1. Mục tiêu
SRS-P1-001 / QĐ 65: test bàn giao duy nhất trên dữ liệu khoá; đọc **mốc Phase 1A / 1B** từ EXP-059 / 058, không tuyên bố hơn mức bằng chứng (vd không "pipeline đạt trên khách mới" — FID-018 §4 luật báo cáo).

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Chọn ảnh (khoá ngay khi README APPROVED, trước mọi việc khác trên `test`):** seed ghi sổ · 25 good + 25 anomaly theo nhãn khách · mỗi `physical_unit_id` ≤ 1 ảnh · ghi `role_ledger` vai trò `handover` (FID-009) → ảnh này **không** vào `gold_final`.
**2.2 Mâu thuẫn cần Andy chốt (V0)** — *cập nhật QĐ 148 (26/10): khách **không** có video mới → (c) loại; chia `inspection_14` **theo đơn vị** thành I-handover (bàn giao) / I-gold (gold) theo [FID-019 §3.2b E1](../../docs/features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md); tỉ lệ 50 / 33 chờ duyệt (FID-019 Q5):* `gold_final` (QĐ 101) và test bàn giao (QĐ 65) **cùng lấy từ 226 ảnh / 83 đơn vị của một video**. Lấy 50 đơn vị cho bàn giao → `gold_final` còn **33 đơn vị** (FID-008 §3.11h cỡ theo `n_feasible`). Phương án:
- **(a)** tách theo đơn vị: 50 bàn giao / 33 `gold_final` — `gold_final` yếu lực (ghi "không đủ lực xác nhận");
- **(b)** bàn giao **30** ảnh (mỗi đơn vị 1) → `gold_final` còn 53 đơn vị — lệch "~50 ảnh" của slide;
- **(c)** xin **video mới** cho một trong hai (CT-057 đã mở) — đúng nhất, phụ thuộc khách.
Đề xuất Claude: **(c)** nếu có video mới trước bàn giao, không thì **(a)** và ghi giới hạn. Một video duy nhất → mọi số ghi "một lượt quay" (FID-008 §3.11 a0).
**2.3 Tiêu chí (mô tả + cổng tối thiểu, Andy chốt khi duyệt):**

| Tiêu chí | Chỉ số | Ngưỡng đề xuất | Đơn vị |
|---|---|---|---|
| T1 chạy trọn | pipeline khoá chạy hết 50 ảnh, không lỗi, có `run_log` | bắt buộc | ảnh |
| T2 cấp ảnh | R cấp ảnh anomaly (KTC) | báo; ghi so EXP-037 GPT cấp ảnh trên `train_dev` (khác tập — mô tả) | ảnh |
| T3 kiểm bằng mắt | % ảnh anomaly có nháp `dung_duoc` hoặc `tot` | báo (Andy đọc) | ảnh |
| T4 báo nhầm | nháp / ảnh trên 25 ảnh good | báo | ảnh |

Không có ngưỡng "ĐẠT" cứng trên slide hay SRS (lời Andy Q-04, [nguồn](../../docs/records/source/20261011_andy_yeu_cau.md) §4: "Good‑enough phụ thuộc khách thật … Đề bài mới của James không yêu cầu ngưỡng good‑enough") → kết luận bàn giao = **mốc Phase 1A / 1B đã đạt** (từ EXP-058 / 059) + bảng T1–T4.

## 3. Cách chạy
| Bước | Máy | Việc |
|---|---|---|
| `select` | CPU | chọn mù §2.1 — chỉ đọc manifest (nhãn khách, đơn vị), **không** mở ảnh |
| `run` | GPU | pipeline khoá (`draft` FID-019) trên 50 ảnh, một lần |
| `review` | CVAT | Andy xem từng ảnh, chấm rubric |
| `score` → `report` | CPU | T1–T4 → Word EN |

Chi phí (V3): GPU ~10 phút · Andy ~30–45 phút · 0 USD (GPT chỉ khi pipeline khoá có nhánh GPT — QĐ 36 cho phép LineVue).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận
(chưa chạy)

## 6. Đánh giá, bài học
- Không chạy / mở ảnh `test` trước bàn giao (QĐ 65) · không dùng kết quả bàn giao để chỉnh pipeline rồi chạy lại (mở lần 2 = mất giá trị) · không gộp với `gold_final`.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-26 | Kế hoạch (QĐ 146 D7; QĐ 65) — chờ Andy duyệt + chốt §2.2 |
