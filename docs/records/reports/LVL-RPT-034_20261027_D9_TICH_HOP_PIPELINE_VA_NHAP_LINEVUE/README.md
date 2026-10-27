# LVL-RPT-034 — D9 tích hợp pipeline LineVue (FID-019 bước 8 + 9) và chất lượng nháp hiện tại
ID: LVL-RPT-034 | Version: v0.2 | Status: DRAFT | Date: 2026-10-27
Truy vết: SRS-P1-005 / 006 / 007 · [FID-019 v1.1](../../../features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) §3.4 / §4 · [LVL-EXP-056](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4g / §4h · [LVL-EXP-052](../../../../experiments/LVL-EXP-052_20261024_GOI_TEN_ANCHORS_LINEVUE_GT3/README.md) · QĐ 78 / 149 / 150 / 152 / 154 · kế hoạch `configs/pipeline_map.yaml` D9
Owner: Andy Phan | Author: Claude | Đọc cho: Andy | Số: **V0** = đo / đọc trong repo 27/10 · **V2** = nhìn hình, chưa có nhãn · **V3** = giả thuyết chưa kiểm

## 0. Tóm tắt — Andy cần quyết gì
| # | Câu hỏi cho Andy | Đề xuất Claude | Vì sao (một dòng) |
|---|---|---|---|
| Q1 | Commit code D9 bước 8 + 9 (chưa commit) | **Commit** (không push tới khi Andy bảo) | 626 test xanh (V0); code không đổi luật đã APPROVED |
| Q2 | Bước tiếp để biết nháp có **đáng dùng** không | **D3 micro-pilot 6 ảnh có tính giờ** (sửa README EXP-057 theo QĐ 154 → Andy duyệt) | Thước quyết định là thời gian sửa nháp vs vẽ tay — chưa đo |
| Q3 | Có đo **cắt số nháp mỗi ảnh** (ngưỡng điểm / K < 10) trên VALID không | Đo song song, CPU, dữ liệu đã lưu, 0 USD | K 3: P 0,80 nhưng R 0,21 (§2.1) — đổi FP lấy sót vết, cần số trước khi chọn |
| Q4 | Tên gợi ý: **danh sách lớp cố định** (A) hay giữ top-3 ảnh mẫu (B) | Chờ Andy (câu hỏi (2) đang mở) | Top-3 ảnh mẫu 0,83 < đoán 3 lớp đông nhất 0,97 (§2.2) |

**Kết luận (một đoạn):** Chuỗi pipeline LineVue đã **code đủ 9 / 9 bước FID-019** và **chạy được trên GPU thật** (RF-DETR R1-tile checkpoint cuối → tên ảnh mẫu → SAM 3 M0 → nháp CVAT; ~4,5 giây / ảnh, VRAM ~1,3 GB). **Chất lượng nháp chưa tốt và chưa chứng minh giúp nhanh hơn vẽ tay:** khoảng một nửa vết nằm trong 10 nháp (R@10 0,52 VALID / 0,45 GT3), ~4–5 nháp sai mỗi ảnh, tên gợi ý chưa hơn danh sách lớp cố định. Chưa thể chạy lô Stage 1 thật (D5) khi chưa có: tách khung cáp (kho đủ điều kiện 823 ảnh, chỉ 297 có khung và **toàn bộ là thư mục `good`** — đính chính v0.2, CA-070), cấu hình nguồn nháp khoá ở ô 5 A (D3), script đếm cho `keep`.

## 1. Đã làm (V0 — code + test, 27/10)
### 1.1 Bước 8 — tích hợp `Pipeline` + CLI + thuộc tính CVAT (FID-019 §3.4)
| Lệnh | Làm gì | Luật được giữ |
|---|---|---|
| `select` | chọn lô Stage 1 (ngẫu nhiên phân tầng video; targeted ≤ 30 % từ vòng 2), ghi sổ vai trò, 8 canary | lô giao I-gold / I-handover / VALID / GT3 → dừng (QĐ 149) |
| `draft` | nguồn nháp; kiểm `provenance.json` nguồn trước khi dùng | thiếu trường → từ chối (FID-019 §3.7) |
| `push` / `pull` | thuộc tính `ten_goi_y` (top-3 + điểm) · `needs_review` · `nguon`; canary vẽ mù **không nháp**; nháp ứng viên shadow **không** lên CVAT | lớp chưa bật → hiện, `chua_ho_tro`, không top-3 (H24) |
| `register` | đăng ký ứng viên + ghi `provenance.json` model **trước** khi đọc gold | một lần đọc = một ứng viên (CONS-046 P0-2) |
| `keep` | qua sổ ứng viên; cổng lấy từ `linevue.project.yaml` (không đổi qua tham số); ba trạng thái model / lớp / pipeline | `min_gain` 0 · `max_reads` 3 → `MAX_READS_REACHED` + shadow |
| `rollback` · `monitor` · `stop` | trả model trước (giữ nhãn người) · sổ giám sát mỗi lô · luật dừng có `stop_reason` | FID-019 §3.4 / §3.6 |

Khôi phục lỗi (FID-019 §4 (i)) có test: push xong một phần → chạy lại dùng lại task, không nhân đôi · pull mất kết nối → không đánh dấu xong · sửa CVAT sau pull → bản đã lưu không bị ghi lại · keep bị ngắt → model đang dùng vẫn hợp lệ, **không đọc gold lần hai** (sổ ghi `evaluating` trước khi mở gold).

### 1.2 Bước 9 — model thật (FID-018 §3.5.2 · QĐ 152 / 154)
| Thành phần | Cấu hình | Nguồn |
|---|---|---|
| Detector | RF-DETR Small **R1-tile `last.ckpt`** (từ chối checkpoint `*best*`) · ô 512 px chồng 10 % · NMS 0,5 · top 10 · min_score 0,01 | QĐ 152 · CT-080 |
| Luật "box cả dải" | **tắt** (tác dụng ≤ 0,02) | QĐ 154 |
| Gọi tên | ảnh mẫu E-crop0 → DINOv2-small → **logistic**; bank `bank-9cc76e4f013b` = 652 box / 91 ảnh (crushed 266 · long_scratch 155 · mold 124 · deposit 61 · welded 21 · discoloration 13 · other 12) | EXP-052 `selection.json` · QĐ 154 |
| Mask | SAM 3 chế độ M0 → mask + OBB | **QĐ 78: chỉ thử nghiệm nội bộ**, `allowed_for_client: false` |

Code / test: `src/lvl/pipeline.py` · `src/lvl/linevue_models.py` · `src/lvl/stage1.py` · `src/lvl/promotion.py` · `scripts/linevue_namer_bank.py` · `scripts/linevue_d9_smoke.py` · `tests/test_lvl_pipeline_linevue.py` (7) · `tests/test_lvl_linevue_models.py` (5). Toàn bộ **626 test xanh**.

## 2. Nháp có tốt không
### 2.1 Vị trí box — số đã chấm trước (V0, EXP-056 checkpoint cuối)
| Tập | Precision | R@10 | FP / ảnh |
|---|---|---|---|
| VALID (15 ảnh / 172 vết / 3 video) | 0,59 | 0,52 | 4,1 |
| VALID, chỉ 3 nháp đầu (K 3) | 0,80 | 0,21 | 0,6 |
| GT3 (24 ảnh / 13 video, chấm một lần) | 0,48 | 0,45 | 5,3 |

- GT3: R1-tile thua R0-full ΔR −0,075 (KTC 95 % [−0,12; −0,025]) — luật 2b INCONCLUSIVE.
- Chẩn đoán E1 (VALID, 172 vết, **cùng luật IoU ≥ 0,3** — đính chính v0.2, CA-070): **88 %** vết có nháp khớp ở đâu đó nhưng chỉ **31 %** nằm trong top 10 · 15 % hạng 11–20 · 41 % hạng > 20 · 12 % không có nháp khớp → **xếp hạng** là chỗ yếu, không phải "không thấy". (v0.1 ghi "85 % vs 52 %" — trộn luật IoU với luật chạm.)
- R1-tile được **giữ theo luật** (*retained by rule*, QĐ 152) — mọi so sánh nhánh đều INCONCLUSIVE, **không** phải "đã chứng minh tốt nhất".

![Hình 2 — P / R / FP theo số nháp mỗi ảnh (VALID, R1-tile checkpoint cuối, EXP-056)](figs/fig2_p_r_theo_k.png)

### 2.2 Theo lớp và gọi tên (V0)
- R@10 theo lớp (VALID): long_scratch **0,78** · crushed 0,53 · mold **0,38** · deposit **0,30** (deposit chỉ 10 vết).
- Gọi tên trên nháp khớp vết (EXP-052, INCONCLUSIVE): top-1 **0,43** · top-3 **0,83** < mốc đoán 3 lớp đông nhất **0,97** → tên gợi ý hiện **chưa hơn** danh sách lớp cố định.

![Hình 3 — R@10 theo lớp (EXP-056) và gọi tên top-1 / top-3 (EXP-052)](figs/fig3_r_theo_lop_va_goi_ten.png)

### 2.3 Chạy thử GPU 5 ảnh (V0 vận hành · V2 hình)
5 ảnh train_fit chưa vẽ, ngoài VALID, có khung cáp, chọn ngẫu nhiên (seed 20261027, pool 504). **Không** đẩy CVAT, **không** ghi trạng thái dự án, **không** chấm điểm.

| Đo | Giá trị |
|---|---|
| Nạp model (RF-DETR + DINOv2 + SAM 3) | 11,3 giây |
| Sinh nháp | **~4,5 giây / ảnh** |
| VRAM đỉnh (tiến trình) | ~1,3 GB / 6 GB |
| Nháp / mask | 50 / 50 — luôn 10 / ảnh (K 10, min_score 0,01) |
| Shape CVAT dựng được | 50 (mask), đủ thuộc tính gợi ý |

**Giới hạn:** cả 5 ảnh rơi vào thư mục `good` của khách, chưa có nhãn → không biết nháp nào đúng. Nhìn bằng mắt (V2): phần lớn nháp nằm ở **rãnh tối giữa sợi / chỗ phản sáng**; ảnh 2–4 có box rất to (điểm thấp); ảnh video cũ (ảnh 5) box to, điểm 0,06–0,21, mask phủ cả sợi.

![Hình 1 — nháp chạy thử trên 5 ảnh (đỏ = 3 nháp điểm cao nhất · vàng = hạng 4–10 · tím = mask SAM 3)](figs/fig1_nhap_chay_thu_5_anh.jpg)

### 2.4 Hệ quả cho người sửa (V3 — suy từ số V0, chưa đo giờ)
Mỗi ảnh có vết, Andy dự kiến: xoá ~4 nháp sai · vẽ thêm ~một nửa số vết · sửa tên phần lớn box. Sửa nháp **có** nhanh hơn vẽ tay hay không chỉ trả lời được bằng phép đo giờ (D3 micro-pilot / D4 M0).

## 3. Chưa làm / rủi ro
| # | Thiếu | Ảnh hưởng | Đề xuất |
|---|---|---|---|
| R1 | Tách khung cáp (S0): kho Stage 1 theo **bảng tầng kho** (`scripts/linevue_pool_tiers.py`, CA-070 (c)) = **823 ảnh đủ điều kiện, chỉ 297 có khung — toàn bộ thư mục `good`** (ảnh anomaly 0 có khung) · v0.1 ghi 1.170 / 504 (bộ lọc lỏng còn ảnh video VALID); RPT-033 ghi 902 (trừ video VALID 165, đúng là 244) | ảnh thiếu khung → `needs_s0`, không có nháp | bảng tầng kho (thô → đủ điều kiện → có khung → lô) + bước S0 vào `draft` trước D5 |
| R2 | Cấu hình nguồn nháp **chưa khoá** ở ô 5 A | provenance chạy thử ghi `d9_smoke`, không phải `o5A` | D3: sửa README EXP-057 → Andy duyệt |
| R3 | Script đếm (tp, fp, fn) theo khung cho `keep` | `keep` nhận bảng đếm làm sẵn | viết trước khi đọc I-gold (EXP-059) |
| R4 | `due` checklist 3 phần | chưa báo "đến hạn train lại" theo FID-019 | code trước vòng 2 |
| R5 | SAM 3 chỉ được dùng nội bộ (QĐ 78) | **không** bàn giao khách khi chưa có licence | Andy kiểm licence trước D7 |
| R6 | `test_lvl_store::test_t6_idempotent_and_concurrent` đỏ 1 / 3 lần chạy toàn bộ | test chập chờn, không do thay đổi này | theo dõi; sửa nếu lặp lại |

## 4. Nguồn số liệu
| Số | Tệp |
|---|---|
| P / R / FP VALID, theo K, theo lớp | `experiments/LVL-EXP-056_…/results/chinh_thuc/score_valid.json` (`R1-tile_last`) |
| GT3 + luật 2b | `…/results/chinh_thuc/score_gt3.json` |
| E1 nguyên nhân vết sót | `…/results/chinh_thuc/e1_diag.json` |
| Gọi tên | `experiments/LVL-EXP-052_…/results/score_valid.json` |
| Chạy thử | `runs/D9_smoke/20261027T185028/` (result.json · drafts.json · provenance.json · overlay_*.jpg — ngoài git) |
| Hình | `make_figs.py` (sinh từ các tệp trên, không chạy model) |

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-27 | **Đính chính (CA-070, GPT phát hiện — CONS-049 T1 / T2):** §2.1 E1 cùng luật IoU 0,3 (88 % có nháp khớp / 31 % trong top 10, thay "85 % / 52 %") + "retained by rule" · §0 / R1 kho Stage 1 theo bảng tầng kho 823 / 297 có khung, toàn `good` (thay 1.170 / 504) |
| v0.1 | 2026-10-27 | Tạo (Andy #1980 "BÁO CÁO WORD THEO CHUẨN"): D9 bước 8 + 9 · chất lượng nháp từ EXP-056 / 052 · chạy thử GPU 5 ảnh · 3 hình · rủi ro R1–R6 |
