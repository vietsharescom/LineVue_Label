# LVL-EXP-052 — Gọi tên lỗi bằng ảnh mẫu (R8): chọn cấu hình bằng kiểm chéo theo video trên ảnh mẫu + top-3 gợi ý cho người chọn, VALID / GT3 chấm cấu hình khoá
ID: LVL-EXP-052 | Version: v0.3 | Status: DRAFT | Date: 2026-10-26
Truy vết: slide James ô 1 *"Define class — Type, **anchors**, prompts"* (SL1-1) → SRS-CS-001 · SRS §5b D-12 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4.3 dòng **R8** (QĐ 141) · [FID-015 v1.0](../../docs/features/LVL-FID-015_20261018_GOI_Y_NHAN_ANCHORS.md) (APPROVED — nhánh A) · QĐ 134 (tên GPT / RF-DETR chỉ là ứng viên; tên = Class Card + ảnh mẫu) · **QĐ 146** (lộ trình deploy D2, [nguồn](../../docs/records/source/20261026_andy_qd146_lo_trinh_deploy.md)) · mốc [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) §9 (C0 / C1) · [EXP-056](../LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4f (RF-DETR nhiều lớp chưa gọi tên được) · [RPT-032](../../docs/records/reports/LVL-RPT-032_20261026_BAO_CAO_THU_NGHIEM_VONG2_PROPOSAL/README.md) §8 đề xuất 7 (ảnh mẫu top-3 = gợi ý cho người chọn trên box RF-DETR)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-052 -- python experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/exp052.py <bước>` | Phần nặng: `runs/LVL-EXP-052/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Chọn **cấu hình gọi tên bằng ảnh mẫu** (cách cắt crop · K · bộ phân loại C0 kNN / C1 logistic · backbone DINOv2 small / base) **không nhìn thước**, bằng kiểm chéo theo video trên chính ảnh mẫu → khoá → chấm một lần trên VALID (+ GT3). Đầu ra cho pipeline = **top-3 tên gợi ý** trong CVAT (người chọn) |
| Vì sao | EXP-053 oracle-box: logistic top-1 0,48 / top-3 0,80 nhưng cấu hình **chọn tay**, ảnh mẫu chung video với GT3 12 / 13 → có thể lạc quan · RF-DETR nhiều lớp dồn về một lớp (EXP-056 §4f) · GPT / Qwen gọi tên bằng chữ không làm được (EXP-018 / 036 / 037) |
| Chỉ số | **Chính:** top-3 (box) và top-1 macro 4 lớp chính (crushed · long_scratch · mold · deposit), oracle-box, ghép theo box người · phụ: top-1 box · recall từng lớp · ma trận nhầm · tỉ lệ `unsupported_class` / `uncertain` · coverage–accuracy theo điểm |
| Đầu vào | ảnh mẫu = box người `train_fit` **annotation_complete** (112 ảnh / 679 box lô tăng mẫu + task 39 / s1b002 sau task 44), **bỏ ảnh VALID** khi chấm trên VALID (manifest khoá sha `52f1a1e1…`) · VALID 15 ảnh / 172 vết · GT3 v1.3 (254 vết) chấm một lần |
| Đầu ra | `results/cv.json` (bảng cấu hình × điểm kiểm chéo) · `results/selection.json` (khoá) · `results/score_valid.json` · `results/score_gt3.json` |
| Độ chính xác / Ổn chưa | (chưa chạy) — §2 |
| So với | mốc **đoán lớp đông nhất** + **xáo nhãn ảnh mẫu** · EXP-053 C1 (cấu hình tay) trên cùng box |
| Cải thiện | cấu hình thắng → `class_card` gợi ý top-3 trong EXP-057 (D3) |

## 1. Mục tiêu
FID-018 §3.4.3 R8: gọi tên là bước cuối của mỗi annotation (box → mask → OBB → **tên**). Câu hỏi: cấu hình nào gợi ý đúng tên trong top-3 đủ thường để người chỉ cần **chọn** (không gõ), và có ổn khi đổi video không?

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy)
**2.1 Lưới cấu hình (khoá, không dò thêm):** crop {E-crop0 vuông 448 đệm xám · E-crop2 box ×2 ngữ cảnh} × backbone {DINOv2-small · DINOv2-base} × bộ phân loại {C0 kNN K ∈ {5, tất cả} · C1 logistic `class_weight=balanced`, C = 1} = **12 cấu hình**, seed 0.
**2.2 Chọn (không nhìn VALID / GT3):** kiểm chéo **bỏ-một-video** (`run`) trên ảnh mẫu (ảnh VALID đã bỏ); điểm chọn = **top-3 box trung bình theo video**; hoà (< 0,02) → top-1 macro cao hơn → rẻ hơn (small, C0). Ghi `selection.json` **trước** khi chấm VALID.
**2.3 Tiêu chí (chấm cấu hình khoá trên VALID, oracle-box):**

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| Đủ dùng làm gợi ý | top-3 (box) | **≥ 0,80** (đề xuất Claude theo EXP-053 0,80–0,83 — **Andy chốt khi duyệt**) và cận dưới KTC 95 % (bootstrap theo video) > mốc đoán đông nhất top-3 | box người, 4 lớp chính |
| Không chỉ đoán lớp đông | top-1 macro 4 lớp | > mốc đoán đông nhất (0,25) **và** > xáo nhãn | box |
| Ổn định theo video | top-3 thấp nhất trong các video kiểm chéo | ghi (mô tả) | video |

ĐẠT = cả hai dòng đầu · KHÔNG ĐẠT = top-3 < 0,70 · còn lại INCONCLUSIVE. Lớp < 10 vết trên tập chấm → `NOT_EVALUABLE` (FID §3.4.2 2b) — VALID: discoloration 1 · welded 0 · other 0.
**2.4 GT3 một lần** cho cấu hình khoá (DEV_DIAGNOSTIC, chung video ảnh mẫu → ghi "có thể lạc quan").
**2.5 Nhánh B (VLM xem tấm ảnh mẫu) — có điều kiện:** chỉ mở khi cấu hình khoá **KHÔNG ĐẠT**; B-Qwen trước (0 USD), B-GPT cần Andy `--confirm-cost` (~0,5–1 USD V3, bản v0.2). Nhánh D (RF-DETR nhiều lớp) **bỏ** — đã có EXP-056 §4f.
**2.6 Giới hạn ghi trước:** VALID 3 video → KTC rộng · ảnh mẫu lớp hiếm ít (discoloration / welded) · oracle-box ≠ chất lượng pipeline (predicted-box chấm ở EXP-057).

## 3. Cách chạy (code viết sau khi duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `data` | CPU | gom ảnh mẫu từ sổ mục đích (`train_fit`, `annotation_complete`, bỏ VALID / GT3) · kiểm rò (chung ảnh / video) · đếm theo lớp | `results/data.json` |
| `embed` | GPU (nhẹ) | vector 2 crop × 2 backbone cho ảnh mẫu + VALID + GT3 (dùng lại `exp053.load_emb` khi trùng cấu hình) | `runs/LVL-EXP-052/emb_*.npz` |
| `cv` | CPU | kiểm chéo bỏ-một-video 12 cấu hình → chọn → **khoá** | `results/cv.json` · `results/selection.json` |
| `score --set valid` → `--set gt3` | CPU | cấu hình khoá, một lần mỗi tập | `results/score_*.json` + hình |

Chi phí (V3): GPU ~10–20 phút (4 lượt embed) · 0 USD · Andy 0 công. Không đổi code `class_card` / pipeline cho tới khi Andy duyệt kết quả.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT / INCONCLUSIVE
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chọn cấu hình trên GT3 / VALID (QĐ 142) · không dùng gold v1 / v2 làm ảnh mẫu (FID-015 §9, CA-052) · không dùng tên RF-DETR / GPT làm tên chính (QĐ 134; EXP-056 §4f) · nhánh A / C v0.2 đã chạy dạng tay trong EXP-053 (FID-018 v0.6) → v0.3 chỉ còn bước **chọn có kiểm chéo** + top-3.

## 7. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-26 | **Viết lại thành R8** (FID-018 v1.4 §3.4.3; QĐ 146 D2; Andy #1853 "Gọi tên R8 … code ngay"): lưới 12 cấu hình chọn bằng kiểm chéo bỏ-một-video trên ảnh mẫu → khoá → VALID / GT3 một lần; chỉ số chính top-3 + top-1 macro 4 lớp; nhánh B có điều kiện, bỏ D (EXP-056 §4f) |
| v0.2 | 2026-10-24 | Andy #1614: thêm nhánh **B-Qwen / B-GPT / B0** (ảnh mẫu từng lớp trong prompt VLM), **C** (logistic trên DINOv2), **D** (RF-DETR nhiều lớp); mọi nhánh cùng ảnh mẫu A1, cùng GT3, chấm một lần · **bỏ gold v1 khỏi ảnh mẫu** (FID-015 §9 — CA-052) |
| v0.1 | 2026-10-24 | Nháp đầu (Andy #1609) — chỉ nhánh A, ảnh mẫu A1 + gold v1 (sai, CA-052) |
