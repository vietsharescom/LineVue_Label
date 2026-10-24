# LVL-RPT-027 — Chạy full pipeline LineVue: gồm gì · chạy thế nào · kết quả kỳ vọng · còn thiếu gì
ID: LVL-RPT-027 | Version: v0.1 | Status: DRAFT | Date: 2026-10-24
Truy vết: 3 slide James 09/10 ([all.jpg](../../source/20261009_james_slides/all.jpg)) · SRS-CS-007 · SRS-ST1-003 · SRS-ST2-001 · SRS-P1-006 · [FID-008](../../../features/LVL-FID-008_20261018_PIPELINE_MOT_NGUOI_DUNG.md) (pipeline một người dùng) · [FID-017 v1.9](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) · QĐ 112–115 · Andy #1594 / #1595
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** | Số: **V0** = đã đo / đọc trong repo · **V3** = ước lượng (chưa đo)

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Chạy full pipeline được chưa? | **Về code: được** — `python -m lvl.pipeline linevue <bước>` (FID-008, 20 bước) đã chạy thông trên LineVue (EXP-040). **Về chất lượng: chưa đủ để tiết kiệm công Andy** — nháp hiện tìm ra ~21–28 % vết (GT3, V0) |
| Còn thiếu gì để chạy vòng thật? | (1) nối đề xuất **S4 + S5 (+ cổng Qwen)** vào bước `draft` (nguồn `stored_region`) · (2) nối **SAM 3 box → mask → OBB** vào lô Stage 1 (SRS Must) · (3) chưa có **thước mask độc lập** LineVue · (4) Stage 2 cần **vài trăm ảnh có nhãn** (hiện 41) |
| Kết quả kỳ vọng | Lô Stage 1 đầu: Andy giữ được ~60–75 % nháp, tự vẽ thêm ~¾ số vết (V0 từ GT3). Stage 2 RF-DETR chỉ có ích sau ~10–20 lô (V3) |
| Đề xuất | **M0 (1–2 ngày):** chạy thông suốt 1 lô 30 ảnh `train_fit` anomaly bằng đúng pipeline (S4 + S5 + Qwen → SAM 3 → CVAT → Andy sửa → pull) + đo giờ công / ảnh — mục §6 |

## 1. Full pipeline theo slide James
```
COLD START (lớp mới)                     VÒNG GÁN NHÃN 2 STAGE (lặp)
define class → gold set → VLM / bản đồ  →  Stage 1: nháp (vùng + SAM 3 mask) → Andy sửa CVAT → nhãn duyệt
tìm vật → SAM 3 mask → good enough?        Stage 2: train model riêng (RF-DETR box · Mask2Former / RF-DETR-Seg mask)
                                           → chấm gold → chỉ GIỮ khi tốt hơn → model mới làm nháp lô sau
```

## 2. Trạng thái từng bước trên LineVue (V0, 2026-10-24)
| # | Bước | Code (có / chưa) | Đã đo trên LineVue | Kết quả (V0) | Còn thiếu |
|---|---|---|---|---|---|
| 1 | Định nghĩa lớp (Class Card) | `pipeline init`, `class_card.py` (FID-016) | 8 lớp trong sổ `linevue` | 4 lớp `ENOUGH_LABELS (pilot)` (crushed 19 · long scratch 21 · deposit 13 · spaced 3 nhãn) · welded / other đang lô `s1b001` (task 34 chờ sửa) · broken / bent `DEFINED` | Class Card chưa dựng cho LineVue |
| 2 | Gold | `data_roles`, `gold.py` | gold_dev 50 (GT1 / GT2) · **GT3 24 ảnh vẽ mù** (task 38) · gold_final (`inspection_14`) **chưa chấm** | GT2 dựng một phần từ đề xuất bản đồ (CA-044) → dev lạc quan; GT3 = thước độc lập | gold_final chấm một lần ở cuối |
| 3 | Tìm vùng (VLM / bản đồ) | `anomaly_region.py`, `qwen_verify.py`, `exp046` / `exp044` | GT3 | **S4 + S5 (QĐ 113)**: IoU 0,3 F1 0,06–0,08 · ghép tâm **P 0,54–0,59 · R 0,21–0,26** · cổng Qwen nâng P lên **0,76** · GPT S2 trên dev F1 0,42 (chưa chấm GT3) | **recall thấp** — nút thắt chính |
| 4 | SAM 3 box → mask → OBB | `sam3_run.py`, `sam3_mode` | EXP-042 (mask gold = chính SAM 3 → vòng tròn) · EXP-037 Hydro | **chưa có kết luận trên LineVue** (thước vòng tròn, CA-044) | thước mask độc lập · nối vào lô Stage 1 với nguồn vùng mới |
| 5 | Stage 1 CVAT (nháp → Andy sửa → nhãn) | `pipeline batch / draft / push / pull`, `stage1.py` | EXP-040 (task 35, 20 ảnh, 45 phút) · lô `s1b002` | nháp Qwen cũ làm sửa **chậm hơn vẽ tay** (EXP-040) · 57 nhãn duyệt `s1b002` | nguồn `stored_region` cho S4 + S5 (chuyển đề xuất → `.jsonl` theo `region.to_drafts`) |
| 6 | Stage 2 box — RF-DETR | `stage2_rfdetr.py`, `exp051.py` | **EXP-051 pilot** (41 ảnh / 130 box) | đường ống ĐẠT (5 phút / lần, 4,6 GB) · GT3 ghép tâm P 0,84 / **R 0,09** — chưa đủ nhãn | vài trăm ảnh nhãn · chia train / valid theo nhóm vào adapter |
| 7 | Stage 2 mask — Mask2Former / RF-DETR-Seg | `stage2_models.py` | chỉ **Hydro** (EXP-010 / 039) | Hydro box F1 0,64 (EXP-010) · Mask2Former Hydro = CC BY-NC-SA, **chỉ nội bộ** | mask người duyệt LineVue (mới 57) · licence checkpoint gốc |
| 8 | Giữ model (keep) trên gold | `stage2.py` keep · `pipeline keep` | chưa có model LineVue nào | — | cần model Stage 2 tốt hơn nháp |

## 3. Chạy full pipeline thế nào
**Lệnh chung:** `python -m lvl.pipeline linevue <bước> --args <tham_so.json> --by "Andy Phan"` (`$env:PYTHONPATH='src'`; `status` xem bước tiếp). `train` / `keep` gọi qua Python (adapter GPU + bảng chấm gold).

| Bước | Ai | Việc | Ước (V3) |
|---|---|---|---|
| a | Claude | chọn lô ~30 ảnh `train_fit` anomaly (70 % nguồn bất đồng / 30 % ngẫu nhiên, ghi seed) → `pipeline batch` (kiểm vai trò, vùng đệm gold) | 30 phút |
| b | Claude | bản đồ S3 / S4 / S5 cho lô (bộ nhớ S4 cố định) → đề xuất S4 + S5 3 vùng / nguồn → `s` Qwen → cổng / top 3 | 20 phút GPU |
| c | Claude | SAM 3 từ box nháp → mask → OBB | 5–10 phút GPU |
| d | Claude | chuyển nháp → `.jsonl` (`region.to_drafts`) → `pipeline draft` (nguồn `stored_region`) → `pipeline push` (task CVAT, **nạp sẵn nhãn đã có** — QĐ 114) | 1 giờ code lần đầu |
| e | **Andy** | sửa / xoá / vẽ thêm trong CVAT + checklist "không vết" | ~1–1,5 giờ / 30 ảnh |
| f | Claude | `pipeline pull` → nhãn duyệt + **giờ công / ảnh** (so vẽ tay) | 10 phút |
| g | Claude | sau mỗi mốc nhãn (150 / 400 / 800 box): train RF-DETR (+ mask) → chấm GT3 (IoU 0,3 **và** ghép tâm — CA-051) → `keep` chỉ khi hơn nháp | 15 phút GPU / lần |

## 4. Kết quả kỳ vọng
| Mốc | Nhãn có | Nháp / model | Kỳ vọng | Mức |
|---|---|---|---|---|
| Hôm nay | 171 box / 41 ảnh | nháp S4 + S5 + cổng Qwen | đúng chỗ 60–76 % · tìm ra 21–26 % vết | V0 (GT3) |
| M0 — lô Stage 1 đầu | + ~30 ảnh anomaly | như trên | Andy giữ ~⅔ nháp, tự vẽ ~¾ vết; **giờ công / ảnh: chưa biết** (EXP-040: sửa nháp cũ chậm hơn vẽ tay) | V3 |
| ~150–250 box mới | ~5 lô | RF-DETR lần 1 | có thể bắt đầu nhận crushed (lớp nhiều nhãn nhất); long scratch khó (Hydro: F1 0,18) | V3 |
| ~800–1.200 box | ~15–20 lô | RF-DETR + mask | tham chiếu Hydro F1 box 0,64 khi ~1.600 khung — LineVue nhiều khả năng **thấp hơn** (2 lớp chính là lớp khó trên Hydro) | V3 |

## 5. Còn thiếu / rủi ro
1. **Recall nháp thấp (21–28 %)** → Andy vẫn vẽ phần lớn; nếu sửa nháp chậm hơn vẽ tay (như EXP-040) thì Stage 1 không tiết kiệm công → đo giờ công ngay lô M0.
2. **SAM 3 chưa có thước mask độc lập** trên LineVue — đề xuất: SAM 3 từ 122 box Andy ở GT3, Andy chỉ đánh dấu đạt / không đạt (QĐ 114, không vẽ lại).
3. **Mask2Former** chưa train LineVue; checkpoint Hydro chỉ nội bộ; licence checkpoint gốc chưa kiểm. AnomalyCLIP (S5, nguồn mặc định) checkpoint `_visa` + licence chưa xác nhận.
4. **Thước:** IoU 0,3 không hợp box DEC-001 mảnh (CA-051) → báo cả ghép tâm.
5. **GPT S2** chính xác hơn local nhiều (dev) nhưng tốn tiền + gửi ảnh ra ngoài — chưa chấm GT3; có thể là nguồn nháp phụ cho lớp hiếm (cần Andy duyệt giá token, CT-060).
6. gold_final chưa chấm — chỉ chấm một lần khi chốt cấu hình cuối.

## 6. Đề xuất mốc
| Mốc | Việc | Andy | Claude |
|---|---|---|---|
| **M0** | 1 lô 30 ảnh anomaly chạy đúng pipeline (a → f), đo giờ công | sửa CVAT ~1–1,5 giờ | nối `stored_region` + SAM 3 (~1 giờ code) + chạy |
| M1 | thước mask: SAM 3 từ box GT3 | đánh dấu đạt / không ~20–30 phút | GPU ~5 phút |
| M2 | thêm lô tới ~150–250 box → RF-DETR lần 1 → chấm GT3 | ~4 lô | train / chấm |
| M3 | quyết: tiếp vòng / đổi nguồn nháp (GPT S2 lớp hiếm) / dừng | quyết | báo cáo |

**Andy quyết:** (1) làm M0 không · (2) M1 làm trước hay song song · (3) GPT S2 có tham gia nháp (giá token) không.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-24 | Báo cáo đầu (Andy #1595): trạng thái 8 bước (V0, `pipeline linevue status` + EXP-040 / 042 / 044 / 051 / 010), cách chạy, kỳ vọng, rủi ro, mốc M0–M3 |
