# LVL-EXP-055 — Kho "bình thường" sạch cho bản đồ S4 (bước 0 heatmap → 2 kho B1-vùng) — chọn trên VALID_SELECTION, GT3 chấm một lần
ID: LVL-EXP-055 | Version: v0.4 | Status: APPROVED | Date: 2026-10-26
Truy vết: SRS-CS-003 · SRS-CS-005 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 (QĐ 140 / 142 / 143) · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) F3 · [LVL-RPT-031 v0.15](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) §8, §16, §18–§19 · [CONS-043](../../docs/records/consultations/LVL-CONS-043_20261025_GPT_TU_VAN_TONG_HOP_SAU_EXP053.md) ý 9 · [CONS-044](../../docs/records/consultations/LVL-CONS-044_20261025_GPT_CROSSCHECK_FID018_V13.md) r2-6 · nối [EXP-046](../LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) (kho B0 / B1 / B2) · [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) (mốc N2)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt gộp EXP-054 / 055 / 056 — QĐ 142): `python scripts/run_exp.py LVL-EXP-055 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/exp055.py <bước>` | Phần nặng: `runs/LVL-EXP-055/` (ngoài git)

## 0. Tóm tắt (VALID xong 26/10 — §4.2 `INCONCLUSIVE`; GT3 một lần chưa chạy)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Kiểm giả thuyết: bản đồ S4 bỏ mold / deposit (đề xuất chạm 3 / 82 mold, 5 / 46 deposit — EXP-053) vì kho "bình thường" dựng từ thư mục "good" mà **82–88 % ảnh có vết** (EXP-046). **Bước 0** xem heatmap có tín hiệu ở vết thật không; rồi thay kho bằng **vùng cáp đã xác nhận lành** |
| Chỉ số | Bước 0: AUROC điểm patch vết vs patch lành theo lớp · Chính: R@10 / F1@10 **ghép tâm 1–1** của N2 (bản đồ top 5 + Qwen `M`) trên **VALID_SELECTION** + **luật 2b** · phụ: R mold / deposit · coverage một–nhiều · báo nhầm trên bóng · IoU 0,3 / 0,5 · box quá to |
| Đầu vào | manifest VALID khoá `valid_selection_v1.json` (sha256 `52f1a1e1531197ee…`: VALID 15 ảnh / 3 video, train 45) · ảnh `train_fit` **`annotation_complete = true`** (59 ảnh lô tăng mẫu; 53 ảnh cũ chỉ sau task 44 — **không** dùng trước đó) · manifest VALID khoá (tách video) · thước GT3 v1.3 (chấm một lần) |
| Đầu ra | bộ nhớ S4 mới (2 kho) · bản đồ VALID / GT3 · N2″ |
| Độ chính xác | (chưa chạy) — mốc EXP-053 GT3 (1–1): N2 R 0,13 / P 0,50 |
| Ổn chưa | (chưa chạy) — §2 |
| So với model nào | N2 kho B0 (EXP-053) **chạy lại trên VALID** — cùng cấu hình, chỉ đổi kho |
| Cải thiện | thắng → kho B1-vùng thay B0 cho bản đồ; thua → **bản đồ chỉ giữ cho khách chưa có nhãn** (cold start), LineVue dồn RF-DETR (QĐ 140) |

## 1. Mục tiêu
Gỡ R5 (RPT-031 §16): kho "bình thường" phải là cáp lành đã xác minh. Chỉ đổi **kho** của S4; S5 (AnomalyCLIP, không cần kho), Qwen `M`, top 5, cách chấm giữ như mốc.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — không sửa sau)
**2.1 Bước 0 — heatmap diagnostic (QĐ 142, CPU, 0 USD, trước khi dựng kho):** trên bản đồ S4 (kho B0) + S5 **đã lưu** (EXP-044 / 053, 24 ảnh GT3 = DEV_DIAGNOSTIC — chỉ chẩn đoán, không chọn cấu hình): điểm trung bình patch nằm trong box vết (theo lớp) vs patch cáp ngoài mọi box → AUROC theo lớp. **Đọc:**
- mold / deposit AUROC ≤ 0,6 (gần đoán) → bản đồ **không thấy** mold → dựng kho sạch (bước 1) là đúng hướng;
- AUROC > 0,6 mà đề xuất vẫn trượt → lỗi ở **dựng box** (ô lưới) → ghi để thử nối thành phần theo trục cáp (không làm trong EXP này — ghi đề xuất).
Ngưỡng 0,6 là ngưỡng đọc (mô tả), không phải cổng.

**2.2 Bước 1 — hai kho (QĐ 140):**

| Kho | Từ đâu | Để làm gì |
|---|---|---|
| **B1-vùng đủ** | vùng cáp **ngoài** mọi box người (nới lề 16 px), bỏ vùng `ignore` / `shadow`, trên ảnh `annotation_complete` **thuộc phần train** của manifest (không ảnh VALID, không GT3) | kho sạch tối đa |
| **B1-vùng khác video** | như trên nhưng **bỏ ảnh chung video với GT3** | tách rò: B1-đủ thắng mà B1-khác video không → "nhớ đoạn cáp", không phải kho sạch |

Bước `bank` **đếm trước** (số ảnh, số patch, số video mỗi kho) — kho khác video quá ít (< 5 ảnh, V3) → báo Andy, không dựng. Cấu hình PatchCore giữ như EXP-031 / 046 (wide_resnet50_2 layer2 + 3, ô cáp 256, coreset 10 %).

**2.3 Tiêu chí (luật 2b — FID §3.4.2, QĐ 143):** N2″ (kho mới) là `PROVISIONAL_WINNER` so **N2 kho B0 chạy lại trên cùng VALID** khi: (i) ΔR@10 1–1 ≥ +0,05 · (ii) cùng chiều ≥ 2 / 3 video VALID · (iii) P 1–1 ≥ 0,5 · (iv) FP / ảnh ≤ 1,5 × mốc · thêm riêng EXP này: **báo nhầm trên bóng không tăng**. Thiếu → `INCONCLUSIVE`. Kết quả ghi `PRODUCTIVITY_NOT_VERIFIED`. Phụ: R mold / deposit (mô tả, có phân bố theo video).

**2.4 GT3 — một lần:** kho được chọn (hoặc cả hai nếu `INCONCLUSIVE`) chấm trên GT3; không chọn lại sau khi xem.

**2.5 Giới hạn ghi trước:** ảnh "vẽ hết" vẫn có thể sót vết nhỏ → kho chưa sạch tuyệt đối · trước task 44 chỉ có ~45 ảnh train sạch → kho nhỏ · VALID ~3 video → KTC không ổn định · bước 0 chạy trên GT3 (chẩn đoán) — không dùng để chọn kho.

## 3. Cách chạy (code viết sau khi duyệt gộp)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `diag` | CPU | bước 0 AUROC heatmap theo lớp | `results/heatmap_diag.json` |
| `bank` | CPU | danh sách ảnh kho từ manifest khoá (`annotation_complete`, phần train, ± bỏ video GT3) + box người nới lề + mask cáp + vùng `ignore` / `shadow` · đếm | `bank_*.json` |
| `s4_build` | GPU (.venv-ad) | dựng bộ nhớ PatchCore 2 kho, **bỏ patch rơi vào box / ignore / shadow** — code mới: ánh xạ ô lưới patch → toạ độ ảnh (`exp031.tiles_of`) rồi lọc; test trên ảnh tổng hợp trước | `s4_B1region_{du,khacvideo}_memory.pt` |
| `maps` | GPU | bản đồ S4′ + S5 trên VALID (và GT3 ở bước cuối) | `maps_*.npz` (tệp mới; tệp EXP-044 giữ) |
| `props` + `qwen` | CPU / GPU | đề xuất top 5 (QĐ 133) → Qwen `M` (giữ `M` để tách tác dụng kho; `M2` báo kèm nếu EXP-054 đã có) | `props_*.json` · `qwen_*.jsonl` |
| `score --set valid` → `--set gt3` | CPU | ghép 1–1, R@K, luật 2b → `selection.json` khoá → GT3 một lần | `results/score_*.json` |

**Chi phí (V3):** GPU ~2–4 giờ (2 kho + bản đồ) · 0 USD · Andy 0 công. **Rủi ro code:** lọc patch theo box là phần viết mới duy nhất → test đơn vị (ô lưới ↔ toạ độ).
**Vì sao không ảnh hưởng code / pipeline LineVue:** bộ nhớ mới = tệp mới, `runs/LVL-EXP-046/s4_B0_memory.pt` giữ · EXP-046 / 053 không chạy lại · `anomaly_region` / `exp031` chỉ được gọi (tham số lọc có mặc định = như cũ).

## 4. Kết quả
**4.0 Bước 0 — heatmap diagnostic (V0, 2026-10-26 02:21 UTC, `exp055.py diag` → [results/heatmap_diag.json](results/heatmap_diag.json); bản đồ đã lưu `runs/LVL-EXP-046/maps_S{4,5}_f85.npz` 23 × 42, mask cáp `runs/LVL-EXP-044/cable/mask`; GT3 v1.3 = DEV_DIAGNOSTIC, chỉ chẩn đoán):** AUROC ô lưới trong box (theo lớp) vs ô cáp ngoài mọi box cùng ảnh; 21 / 24 ảnh có cả ô vết và ô lành; ô trong box `ignore` bỏ.

| Lớp (box GT3) | S4 kho B0 | S5 AnomalyCLIP | Đọc (ngưỡng 0,6, ghi trước) |
|---|---|---|---|
| **mold** (74) | **0,60** | **0,57** | **không thấy** (S4 đúng ngưỡng) |
| **deposit** (39) | **0,56** | **0,48** | **không thấy** |
| crushed (63) | 0,55 | 0,74 | S4 không thấy · S5 thấy |
| long_scratch (39) | 0,72 | 0,73 | thấy |
| other (8) · welded (3) · discoloration (2) | 0,84 · 0,67 · 0,75 | 0,89 · 0,84 · 0,12 | < 10 box → chỉ mô tả |
| gộp mọi vết | 0,69 (TB / ảnh 0,71; 0,34–0,89) | 0,68 (0,65; 0,23–0,95) | — |
| shadow vs lành (7 box) | 0,46 | 0,50 | bản đồ **không** coi bóng là bất thường hơn cáp lành |

**Đọc:** bản đồ (cả kho B0 lẫn S5 không kho) **gần như không phân biệt mold / deposit với cáp lành** → khớp giả thuyết R5 (kho "good" bẩn coi mốc là bình thường — S4) **và** cho thấy S5 (không cần kho) cũng yếu với mold → dựng kho sạch (bước 1) **đúng hướng cho S4**, nhưng kỳ vọng S4′ cải thiện mold là V3. Vết cơ học (long_scratch) bản đồ đã thấy (0,72–0,73) → phần trượt của các lớp này nằm ở **dựng box / xếp hạng**, không ở heatmap (ghi đề xuất, không làm trong EXP này). Crushed: S4 0,55 vs S5 0,74 → kho B0 có thể cũng "học" vết móp là bình thường (V3).

**Bước 1 trở đi:** (đang chạy — 2026-10-26)

**4.1 `bank` (V0, 2026-10-26, [results/banks.json](results/banks.json)):** kho **du** = 45 ảnh train / 10 video / 283 box cấm · kho **khacvideo** (bỏ video GT3) = 13 ảnh / 2 video / 93 box — cả hai ≥ 5 ảnh → dựng. Mốc so (§2.3 "N2 kho B0 chạy lại trên VALID") = **N2 kho B0′ của EXP-054** (QĐ 145: B0 giao 3 video VALID → không dùng B0 làm mốc). S5 dùng lại bản đồ EXP-054 (không kho). GPU thực tế nhỏ hơn ước 2–4 giờ (kho 45 / 13 ảnh so B0 526 ảnh — V3).

**4.2 Bước 1 — kho B1-vùng trên VALID (V0, 2026-10-26 04:33–05:26 UTC; chuỗi GPU Andy khởi động; [results/selection.json](results/selection.json) KHOÁ):**
- Dựng kho (`s4_build`, [s4_build_du.json](results/s4_build_du.json) · [s4_build_khacvideo.json](results/s4_build_khacvideo.json)): **du** 45 ảnh, 197 632 patch, bỏ **58 %** patch chạm box người nới lề 16 px → bộ nhớ coreset 8 305 · **khacvideo** 13 ảnh, 53 248 patch, bỏ 56 % → 2 318. Bản đồ VALID: bộ nhớ 0 phần tử thuộc video VALID (`valid_B1*_s4_check.json`). Qwen `M` K-81b tái lập 0,0.
- Chấm: N2 = 84–86 đề xuất bản đồ (S4′ + S5) → xếp V1 (bản đồ + Qwen `M`) → top 5; ghép tâm 1–1; mốc = **N2 kho B0′** (EXP-054, QĐ 145).

| Kho S4 | P | R@10 [KTC theo video] | F1 | FP / ảnh | FP trên bóng | R crushed (64) | R long_scratch (37) | R mold (60) | R deposit (10) |
|---|---|---|---|---|---|---|---|---|---|
| **B0′ (mốc)** 390 ảnh | 0,427 | 0,186 [0,123–0,333] | 0,259 | 2,87 | 7 | 0,219 | 0,189 | 0,133 | 0,30 |
| B1-vùng **đủ** 45 ảnh | 0,453 | 0,198 [0,139–0,333] | 0,275 | 2,73 | 4 | 0,188 | 0,270 | 0,133 | 0,30 |
| B1-vùng **khác video GT3** 13 ảnh | 0,467 | 0,203 [0,169–0,333] | 0,283 | 2,67 | 3 | 0,188 | 0,270 | 0,150 | 0,30 |

**Luật 2b + bóng (khoá trước):** đủ — ΔR@10 +0,012 ✘ · 2 / 3 video ✔ (máy ghi ✘ do lỗi ngưỡng — **CA-063**, không đổi kết luận) · P 0,453 < 0,5 ✘ · ngân sách FP ✔ · bóng 7 → 4 ✔ → **`INCONCLUSIVE`** · khác video — ΔR +0,017 ✘ · 1 / 3 video ✘ · P 0,467 ✘ · FP ✔ · bóng 7 → 3 ✔ → **`INCONCLUSIVE`**. **Kết luận (§2.3 / QĐ 140): kho sạch không thắng → bản đồ chỉ giữ cho khách chưa có nhãn (cold start); LineVue dồn nguồn RF-DETR.** `PRODUCTIVITY_NOT_VERIFIED`.

![EXP-055 — R@k và FP / ảnh theo kho](figs/n2_kho_recall_fp_theo_k.png)

*Hình 1 — N2 trên VALID theo kho S4: trái R (1–1) theo K, phải FP / ảnh theo K; N2 tối đa 5 nháp / ảnh nên đường phẳng sau K = 5. [make_figs.py](make_figs.py).*

**Đọc (mô tả):** kho sạch **không cứu mold** (R mold 0,133 → 0,133 / 0,150 — khớp bước 0: S5 cũng không thấy mold, AUROC 0,57) → giả thuyết R5 "kho bẩn làm mất mold" **không được xác nhận** trên VALID; lợi nhỏ, nhất quán: long_scratch 0,19 → 0,27 · báo nhầm trên bóng 7 → 3–4 · P + 0,03–0,04 — đều trong KTC rộng (3 video). Kho 13 ảnh ≈ kho 45 ảnh ≈ kho 390 ảnh → số lượng kho không phải nút thắt. Trần N2 nằm ở **bản đồ không thấy mold / deposit**, không ở kho.
**Còn lại (§2.4):** GT3 một lần cho cả hai kho (INCONCLUSIVE → chấm cả hai) — cần bản đồ S4′ trên 24 ảnh GT3 (GPU ~ vài phút) + Qwen `M`; chạy sau cùng với EXP-054 GT3.

## 5. Kết luận: PROVISIONAL_WINNER / INCONCLUSIVE
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không làm sạch B0 bằng B2 (loại ngoại lai) — đã thử, KHÔNG ĐẠT (EXP-046 §4h–§4i) · không dùng Hydro làm kho (KHÔNG ĐẠT, EXP-046 §4g) · **không** dùng 53 ảnh cũ trước task 44 (vùng mốc chưa vẽ sẽ thành "bình thường" — lặp lỗi R5, CONS-044 r2-6) · không chọn kho trên GT3 (QĐ 142).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.4 | 2026-10-26 | Kết quả bước 1 trên VALID (§4.1 `bank`, §4.2 dựng kho + chấm): cả hai kho **INCONCLUSIVE** (luật 2b khoá trước) · mốc = N2 kho B0′ (QĐ 145) · CA-063 (ngưỡng 2 / 3 video) · code `bank` / `s4_build` / `maps` / `props` / `qwen` / `score` + `make_figs.py` / `make_report.py` · Word `report_v0.4.docx` (giữa kỳ — GT3 chưa) |
| v0.3 | 2026-10-25 | **APPROVED** — Andy #1837 "duyệt all và code ngay" (QĐ 144, duyệt gộp); nội dung = v0.2 |
| v0.2 | 2026-10-25 | **Viết lại theo FID-018 v1.4 APPROVED** (Andy #1836): **bước 0 heatmap diagnostic** (QĐ 142) · **2 kho** B1-vùng đủ / khác video GT3 (QĐ 140) · chỉ ảnh `annotation_complete`, phần train của manifest khoá, bỏ vùng `ignore` / `shadow` · top 5 · chọn trên VALID tách video, ghép 1–1, R@10, luật 2b + bóng không tăng, GT3 một lần · thua → bản đồ giữ cho khách chưa có nhãn. |
| v0.1 | 2026-10-25 | Kế hoạch nháp (Andy #1792, QĐ 132 — đợt 1b RPT-031) · tạm dừng: Andy #1793 tranh luận hết ý → FID → code |
