# LVL-EXP-054 — GPT chia đoạn cáp + gỡ câu lọc ngầm (2 × 2) + Qwen `M2` / `N2` — chọn trên VALID_SELECTION, GT3 chấm một lần
ID: LVL-EXP-054 | Version: v0.5 | Status: APPROVED | Date: 2026-10-26
Truy vết: SRS-CS-001…010 · SRS-P1-004 · [FID-018 v1.4](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED §3.4 (QĐ 133–143) · [LVL-RPT-031 v0.15](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) §12–§15, §18–§19 · [CONS-044](../../docs/records/consultations/LVL-CONS-044_20261025_GPT_CROSSCHECK_FID018_V13.md) · mốc [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt gộp EXP-054 / 055 / 056 — QĐ 142): `python scripts/run_exp.py LVL-EXP-054 -- python experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/exp054.py <bước>` | Phần nặng: `runs/LVL-EXP-054/` (ngoài git)

## 0. Tóm tắt (đang chạy — B1 · Qwen · N3 VALID xong 26/10 §4.1–4.3; B2 / GT3 chưa)
**Kết quả nhanh (V0, VALID):** B1 chia đoạn `INCONCLUSIVE` (R 0,24 → 0,38 nhưng FP × 4) · **N3 trên VALID = R 0,29 / P 0,48 / F1 0,36** (mốc cổng A) · **RF-DETR R1-tile vs N3: `PROVISIONAL_WINNER`** (ΔR +0,23, 3 / 3 video) · **Qwen kiểm lần hai: dừng nhánh** (lọc làm F1 0,56 → 0,36–0,43; `M2` / `N2` không nâng mold, AUROC < 0,5).

| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Gỡ trần **mềm** của GPT (~2 box / ảnh cho 10,6 vết; box không theo số vết — RPT-031 §14) và câu **lọc ngầm** làm mất mold / deposit (§12–§13); kiểm Qwen câu `M2` / `N2` (bỏ "structural") làm bộ kiểm lần hai |
| Chỉ số | **Số chính:** R@10 / F1@10 **ghép tâm 1–1** (một lớp `defect`, gồm mold) trên **VALID_SELECTION** + đường R@1…10 · FP / ảnh · nháp phải duyệt / ảnh · **luật 2b** (FID §3.4.2) · phụ: R mold / deposit, R không tính mold, ảnh 0 box, box ngoài thân cáp, R theo bề rộng (≤ 13 px), IoU 0,3 / 0,5 (E10), coverage một–nhiều, box quá to · Qwen: phân vị điểm theo lớp, AUROC, độ nhạy / đặc hiệu, TP bị loại |
| Đầu vào | **VALID_SELECTION** (manifest khoá, tách theo video, chỉ ảnh `annotation_complete`; hiện ~14 ảnh / 3 video từ 59 ảnh lô tăng mẫu — V3, số thật do `valid_selection` đếm) · GT3 v1.3 (sha `d4150b19…`) chỉ chấm cấu hình khoá · khung cắt cáp S2 |
| Đầu ra | box GPT các nhánh · điểm Qwen `M` / `M2` / `N2` · N3 chạy lại trên VALID · `results/score_valid.json` + `results/score_gt3.json` |
| Độ chính xác | (chưa chạy) — mốc GT3 (V0, 1–1): N1-P1 R 0,16 / P 0,80 · N3 R 0,22 / P 0,56 / F1 0,32 |
| Ổn chưa | (chưa chạy) — §2 |
| So với model nào | N1-P1 cả dải (EXP-053) **chạy lại trên VALID** · N3 chạy lại trên VALID (cổng A) |
| Cải thiện | nhánh `PROVISIONAL_WINNER` → nguồn GPT cho N4 (FID §3.4.4); Qwen `M2` thắng → bộ kiểm lần hai |

## 1. Mục tiêu
FID-018 v1.4 §3.4.3 dòng EXP-054. Câu hỏi: (a) chia dải cáp thành đoạn có tăng số vết GPT tìm được không (giữ nguyên prompt)? (b) bỏ từng câu lọc ngầm ("may need repair", "Natural wear … NOT defects") có cứu mold / deposit không, tách được tác dụng từng câu? (c) câu Qwen `M2` / `N2` có chấm vùng mold / deposit cao hơn mà vẫn giữ bóng thấp không? Mục tiêu nghiên cứu chung vòng 2 (QĐ 143, không phải cổng): **R@10 ≥ 0,55 · F1@10 ≥ 0,60**.

## 2. Kế hoạch + tiêu chí (chốt TRƯỚC khi chạy — không sửa sau)
**2.1 Luật đo chung (FID §3.4.2 — nhắc lại để khoá):** ba mức thước — chọn **mọi** cấu hình trên VALID_SELECTION, GT3 chấm **cấu hình đã khoá một lần**; ghép tâm 1–1 (cạnh `touch` CA-051) · một lớp `defect` · K = 10 (gộp trùng + xếp hạng **trước** khi cắt) · bootstrap **theo video** · mọi prompt có câu **"Only consider the cable itself; ignore the background, clamps, bolts and support hardware"** · ghi nguyên văn prompt + `prompt_hash` + cấu hình cắt + tham số model mỗi nhánh · `prompt_version` tăng, `ontology_version` giữ 1.5 (QĐ 143).

**2.2 GPT — bước B1: chia đoạn, giữ prompt (QĐ 138):**

| Nhánh | Prompt | Cắt | Ảnh | Lượt mới (V3) |
|---|---|---|---|---|
| P1 (mốc) | **P1 vòng 2** = Class Card v1.5 (EXP-053 N1-P1) **+ câu chỉ xét cáp** (§2.3 ghi chú) | cả dải ×2 | VALID | ~14 |
| **T4-P1** | P1 từng chữ | **~4 đoạn** dọc dải cáp, chồng 10 %, phóng đều, quy box về ảnh gốc theo `crop_xyxy`, NMS 0,5 mép đoạn | VALID | ~56 |

**Thắng B1** = luật 2b (§2.5) trên VALID; không đạt → `INCONCLUSIVE` → giữ **cả dải** (rẻ hơn). Số đoạn (4) và chồng (10 %) khoá ở đây, không dò.

**2.3 GPT — bước B2: 2 × 2 câu lọc trên cách cắt thắng B1 (QĐ 136 / 137 / 142):**

**V0 khi code (#1837):** prompt **P1 thật của EXP-053 (Class Card v1.5) KHÔNG có câu chỉ xét cáp** (`runs/LVL-EXP-053/n1_p1.json` config; chỉ P0 / A-box có) → theo QĐ 134 (bắt buộc), **P1 vòng 2 = P1 EXP-053 + câu "Only consider the cable itself; ignore the background, clamps, bolts and support hardware." chèn trước "Find every defect"**; P1−NW / T4-P1 dựng từ P1 vòng 2 → 2 × 2 vẫn sạch (mọi ô có câu chỉ xét cáp). P1 cache EXP-053 trên GT3 (không câu) chỉ là tham chiếu lịch sử.


| | Có câu lọc | Không câu lọc |
|---|---|---|
| **Không Class Card** | **P0** = A-box EXP-037 (có "may need repair", **không** câu bóng) | **P0−MR** = P0 bỏ đúng cụm "that may need repair" |
| **Có Class Card** | **P1** (có "Natural wear, light reflections, shadows and tree shade … are NOT defects") | **P1−NW** = P1, dòng đó thành "Light reflections, shadows and tree shade on the cable are NOT defects." |

\+ **P1.v2** (RPT-031 §7.3, nguyên văn) và **P-Andy** (câu Andy #1790 + câu chỉ xét cáp + câu bóng + câu định dạng; **chạy cả dải**). **Bảng so chữ prompt** (sinh tự động từ nguyên văn, ghi vào `results/prompt_diff.md` ở bước `prep`, **trước** khi gọi API):

| Cặp | Đổi đúng một yếu tố? | Đo được |
|---|---|---|
| P0−MR − P0 | có — chỉ cụm "may need repair" | tác dụng riêng "may need repair" |
| P1−NW − P1 | có — chỉ chữ "Natural wear" | tác dụng riêng "natural wear" |
| P1 − P0 | **không** — đổi `domain` + mô tả lỗi + câu bóng + bỏ "may need repair" | tác dụng **gộp** (không quy riêng câu bóng — W6) |
| P1.v2 − P1−NW | không — thêm "kể cả vết nhỏ", ví dụ lớp, "liệt kê từng vết" | tác dụng gộp 3 ý thêm |
| P-Andy − P1.v2 | gần — P-Andy thiếu 3 ý thêm (cùng cắt cả dải thì so được; khác cắt → ghi lẫn) | 3 ý thêm có cần không |

Lượt (V3): cách cắt thắng = đoạn → P0 · P0−MR · P1−NW · P1.v2 × ~56 = ~224 (P1 tái dùng B1) + P-Andy ~14 · = cả dải → 4 × ~14 = ~56 + ~14.

**2.4 GPT — bước B3 (R3 hỏi theo nhóm lớp, QĐ 139) — CHỈ khi** nhánh tốt nhất B2 trên VALID có **R mold 1–1 ≤ 0,10** với **≥ 30 vết mold trong VALID** (báo phân bố mold theo video; < 30 vết → `INCONCLUSIVE`, **không** mở, không dùng GT3 thay). Khi mở: 2 câu / ảnh (môi trường: mold, dirt, stain, oxidation, paint, glue, tape · hư hại: scratch, scraping, crushed / dented, loose / separated / welded strands) trên khuôn prompt thắng + cách cắt thắng; gộp NMS 0,5; nhãn nhóm **không làm tên lớp** (QĐ 134). Lượt (V3): ~28–112.

**2.5 Luật 2b — chọn nhánh (FID §3.4.2, QĐ 143):** ứng viên là **`PROVISIONAL_WINNER`** so với mốc (cùng VALID, cùng K, cùng 1–1) khi đủ cả 4: (i) **ΔR@10 ≥ +0,05** · (ii) cùng chiều ở **≥ 2 / 3 video** VALID · (iii) **P 1–1 ≥ 0,5** · (iv) **FP / ảnh ≤ 1,5 × FP / ảnh của mốc** và **nháp phải duyệt / ảnh ≤ 10** (ngân sách khoá ở đây). Thiếu một → `INCONCLUSIVE`. Nhiều nhánh cùng qua → chọn R@10 cao nhất; chênh < 0,02 → câu ngắn hơn rồi rẻ hơn. Chưa đo công người → mọi kết quả ghi **`PRODUCTIVITY_NOT_VERIFIED`**. KTC 95 % bootstrap theo video báo kèm (≈ 3 video → **không ổn định**, chỉ mô tả).

**2.6 Qwen (QĐ 136):** câu `M` (cũ, giữ) vs **`M2`** và **`N2`** (nguyên văn FID / RPT-031 §7.4; cùng câu chỉ xét cáp + câu bóng) trên: (a) đề xuất bản đồ S4 + S5 **trên VALID** (top 5, QĐ 133 — bản đồ chạy mới cho ảnh VALID, ~~kho B0 như EXP-053~~ **kho S4 = B0′ — QĐ 145**) · (b) box GPT các nhánh B2 · (c) box RF-DETR EXP-056 R1-tile top 10 / ảnh (FID §3.4.3 dòng EXP-054 Qwen; checkpoint `best` — chẩn đoán, CT-080).

**2.6b Sửa v0.4 (QĐ 145, CA-061 — trước khi chạy `maps`):** V0 — kho B0 (526 ảnh) có **136 ảnh thuộc 3 video VALID** (25,6 % bộ nhớ coreset) và **11 / 15 ảnh VALID nằm trong B0** → trái FID §3.4.2 (1) "không giao kho S4". → **B0′** = B0 bỏ mọi ảnh của inspection_15 / 22 / 29 (390 ảnh), dựng lại coreset cùng cấu hình EXP-031 → `runs/LVL-EXP-054/s4_B0v_memory.pt` (tệp B0 giữ); `maps_gpu.py` dừng nếu bộ nhớ còn phần tử của video VALID. Câu `M2` = `Q0_CTX` + câu chỉ xét cáp + "Does the marked region contain any visible defect, deterioration, contamination (such as mold, dirt, paint or tape), discoloration or structural damage of the cable? Shadows and light reflections are not defects. Answer YES, NO, or UNCERTAIN." · `N2` = như `M2`, "the center of this image" thay "the marked region", không vẽ khung. Định nghĩa trong `exp054.q_prompts` — **không** thêm khoá vào `exp041.Q0_PROMPTS` (exp041 lặp qua mọi khoá → thêm khoá đổi hành vi EXP-041 khi chạy lại; khoá `M` / `N` giữ, có test). Báo: phân vị điểm theo lớp (mold / deposit / discoloration phải lên, bóng / không vết giữ thấp) · AUROC "box có vết vs không" · **độ nhạy trên box đúng / đặc hiệu trên box sai** · R@10 / F1@10 **trước và sau** khi Qwen loại box (ngưỡng chọn trên VALID) · **số TP bị Qwen loại**. **Dừng nhánh Qwen** nếu không tăng F1@10 1–1 hoặc không giảm nháp phải duyệt so nhánh không Qwen.

**2.7 Mốc N3 cho cổng A (FID §3.4.4):** N3 = N1-P1 cả dải ∪ N2 (bản đồ top 5 + Qwen `M`) **chạy lại trên VALID** cùng K, cùng ghép 1–1 → mốc so cho EXP-054 / 055 / 056. Số N3 trên GT3 (R 0,22 / P 0,56) chỉ tham chiếu.

**2.8 GT3 — một lần:** sau khi khoá nhánh thắng (hoặc `INCONCLUSIVE`), chấm **trên GT3**: mốc P0 / P1 (cache EXP-053, 0 lượt) + nhánh thắng B1 / B2 (/ B3) — ~24–96 lượt. Không chọn lại sau khi xem GT3.

**2.8b Lớp ít mẫu (GPT r5):** lớp < 10 vết trên tập chấm → **`NOT_EVALUABLE`** (không báo R = 0) — VALID hiện: discoloration 1 · welded 0 · other 0 → chỉ 4 lớp chính đánh giá được · so P1 vòng 2 với P1 lịch sử (EXP-053) **không** phải ablation một yếu tố.

**2.9 Giới hạn ghi trước:** VALID nhỏ (~14 ảnh / 3 video) → nhiều `INCONCLUSIVE`; thử ~7 cấu hình trên cùng VALID → **thiên lệch chọn** (FINAL_HOLDOUT D5 mới xác nhận) · train_fit chung video với GT3 (11 / 13 video lô tăng mẫu) → số GT3 có thể lạc quan · bỏ câu lọc có thể làm GPT khoanh vết xỉn nhẹ (đo P, box ngoài thân cáp) · chia đoạn × 4 chi phí + trùng mép · GPT không có điểm tin cậy → xếp theo thứ tự trả về.

## 3. Cách chạy (code viết sau khi duyệt gộp)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `prep` | CPU | đọc manifest VALID khoá (`projects/linevue/data/splits/valid_selection_v1.json`, **sha256 `52f1a1e1531197ee…`**, khoá 25/10: 15 ảnh / 3 video inspection_15 · 22 · 29 · 172 vết — crushed 64 · mold 60 (33 / 5 / 22 theo video) · long_scratch 37 · deposit 10 · discoloration 1 · 4 shadow; train 45 ảnh; 0 gần trùng) · dựng cấu hình S2 mỗi nhánh (`config_hash`) · in nguyên văn mọi prompt + `prompt_hash` + **bảng so chữ** (CA-058) · test prompt (câu chỉ xét cáp có trong mọi nhánh) | `prep.json` · `results/prompt_diff.md` |
| `maps` | GPU | `maps_gpu.py s4` (`.venv-ad`) / `s5` (`.venv-aclip`): bản đồ S4 + S5 cho ảnh VALID (cấu hình EXP-044 F85_LOCK, **kho B0′ — QĐ 145**) · `exp054.py props` (CPU) → đề xuất top 10 lưu, N2 dùng top 5 | `maps_S{4,5}_valid.npz` · `props_valid.json` |
| `gpt --step B1 / B2 / B3 / gt3 --confirm-cost` | API | từng bước, trần token + **trần 5 USD toàn EXP** (tính cả lượt đã dùng); vượt → dừng, báo Andy | `n1_<nhánh>_<tập>.json` |
| `qwen` | GPU (NF4) | `M` / `M2` / `N2` trên đề xuất bản đồ + box GPT | `qwen_<khoá>_<tập>.jsonl` |
| `score --set valid` | CPU | ghép 1–1, R@K, luật 2b, chọn nhánh → **ghi lựa chọn vào `results/selection.json` (khoá)** | `results/score_valid.json` |
| `score --set gt3` | CPU | **một lần**, chỉ cấu hình trong `selection.json` | `results/score_gt3.json` + hình |

Code: `exp054.py` (mới) dùng hàm nền tảng (`stage0_e2e` 1–1 / R@K / luật 2b; `gpt_region` `prep.tiles`; xếp hạng); import dữ liệu EXP-053, không sửa EXP-053.

**Chi phí (V3, EXP-038 ~0,006 USD / lượt):** B1 ~70 · B2 ~70–240 · GT3 ~24–96 · (B3 ~28–112) → **~200–520 lượt ≈ 1,2–3,1 USD** (trong trần 5 USD, QĐ 142) · GPU: bản đồ VALID + Qwen ~1 giờ · Andy: 0 công (duyệt README).

**Vì sao không ảnh hưởng code / pipeline LineVue:** prompt mới = `config_hash` / `prompt_hash` mới, cache EXP-053 giữ · yaml `detect_prompt` **không sửa** · `exp041.Q0_PROMPTS` thêm khoá `M2` / `N2`, `M` / `N` giữ · `prep.tiles` mặc định 1 = như cũ · không đụng GT3, sổ pipeline.

## 4. Kết quả
**4.1 B1 — chia đoạn vs cả dải (V0, 2026-10-26 04:22–04:35 UTC; Andy #1851 `--confirm-cost` [nguồn](../../docs/records/source/20261026_andy_confirm_cost_exp054_b1.md); 75 lượt, 98 186 token, giá token không cấu hình → USD ước ~0,45 (V3: 0,006 / lượt); [results/selection_B1.json](results/selection_B1.json) KHOÁ):** VALID 15 ảnh / 3 video / 172 vết, ghép tâm 1–1, K = 10, KTC bootstrap theo video (3 video — chỉ mô tả).

| Nhánh | box | TP | P | R [KTC] | F1 | FP / ảnh | R@5 | R mold (60) |
|---|---|---|---|---|---|---|---|---|
| P1 cả dải (mốc) | 53 | 41 | 0,774 | 0,238 [0,169–0,333] | 0,364 | 0,80 | 0,215 | 0,133 |
| **T4-P1** 4 đoạn | 136 (115 trong top 10) | 65 | 0,565 | **0,378** [0,339–0,444] | **0,453** | **3,33** | 0,273 | 0,233 |

**Luật 2b (khoá trước):** ΔR@10 = +0,140 ✔ · cùng chiều 3 / 3 video ✔ · P 0,565 ≥ 0,5 ✔ · **ngân sách FP ✘** (3,33 > 1,5 × 0,80 = 1,20) → **`INCONCLUSIVE`** → B2 giữ **cả dải** (`cut_tiles = 1`, theo §2.2 "không đạt → giữ cả dải, rẻ hơn"). `PRODUCTIVITY_NOT_VERIFIED`.
![B1 — R@k và FP / ảnh theo số nháp / ảnh](figs/b1_recall_fp_theo_k.png)

*Hình 1 — B1 trên VALID: trái R (ghép tâm 1–1) theo K, phải FP / ảnh theo K; đường đứt = ngân sách FP khoá trước (1,5 × mốc @ 10). [make_figs.py](make_figs.py).*

**Đọc (mô tả, không đổi kết luận đã khoá):** chia đoạn gỡ được trần mềm (box × 2,6, R + 0,14, mold 8 → 14 / 60) nhưng đổi bằng P (0,77 → 0,57) — FP / ảnh × 4 là lý do trượt. Kết luận cuối về chia đoạn chờ N4 (gộp + Qwen kiểm lần hai có thể cắt FP — §3.4.4) — không mở lại B1.

**4.2 Qwen `M` / `M2` / `N2` (V0, 2026-10-26; chuỗi GPU 04:29–04:33 UTC — K-81b tái lập `M` 0,0; `exp054.py score_qwen` → [results/score_qwen_valid.json](results/score_qwen_valid.json)):** 84 đề xuất bản đồ (kho B0′) + 150 box RF-DETR R1-tile (top 10 / ảnh) × 3 câu = 702 điểm.

*(a) N2 = bản đồ top 5 xếp V1:*

| N2 | P | R@10 | F1 | R mold (60) |
|---|---|---|---|---|
| bản đồ, không Qwen | 0,413 | 0,180 | 0,251 | 0,133 |
| + Qwen `M` (cũ) | 0,427 | 0,186 | 0,259 | 0,133 |
| + Qwen `M2` | 0,387 | 0,169 | 0,235 | 0,100 |
| + Qwen `N2` | 0,400 | 0,174 | 0,243 | 0,117 |

*(b) Qwen kiểm lần hai trên box RF-DETR (loại box s < t, t = trung vị s của câu đó trên VALID — luật như EXP-044 gate):*

| | AUROC (box chạm vết vs không) [KTC] | Box 150 → | P | R@10 | F1 | box chạm vết bị loại |
|---|---|---|---|---|---|---|
| không Qwen | — | 150 | 0,600 | 0,523 | **0,559** | — |
| lọc `M` | 0,64 [0,55; 0,88] | 75 | 0,707 | 0,308 | 0,429 | 50 |
| lọc `M2` | 0,41 [0,36; 0,67] | 75 | 0,653 | 0,285 | 0,397 | 60 |
| lọc `N2` | 0,28 [0,28; 0,42] | 75 | 0,600 | 0,262 | 0,364 | 62 |

*(c) Phân vị điểm Qwen theo loại vùng (mọi đề xuất + box, thang trong mỗi câu):* `M`: crushed 0,71 · deposit 0,70 · discoloration 0,92 · mold 0,53 · long_scratch 0,49 · **không vết 0,36 · bóng 0,30** · `M2`: mold 0,48 · deposit 0,80 · **không vết 0,51 · bóng 0,59** · `N2`: mold 0,48 · **không vết 0,58**.

**Luật dừng §2.6 (khoá):** lọc Qwen **không tăng F1@10** (0,56 → 0,36–0,43) → **dừng nhánh Qwen kiểm lần hai** cho RF-DETR. Giả thuyết `M2` / `N2` (bỏ "structural" → mold / deposit lên, bóng giữ thấp) **không xác nhận**: mold không lên, bóng và vùng không vết lên → câu `M` cũ phân biệt tốt hơn. Qwen giữ vai trò như hiện tại (xếp hạng N2 — lợi rất nhỏ +0,006 R).

**4.3 Mốc N3 trên VALID + cổng A (FID §3.4.4; [results/score_qwen_valid.json](results/score_qwen_valid.json) · `runs/LVL-EXP-054/n3_valid.json`):** N3 = N1-P1 (B1 cả dải) ∪ N2 (`M`, top 5) theo luật gộp EXP-053 → **105 nháp · P 0,476 · R@10 0,291 · F1 0,361 · R mold 0,217**. **RF-DETR R1-tile (EXP-056 bản thử) vs N3, luật 2b:** ΔR@10 **+0,233** ✔ · **3 / 3 video** ✔ · P 0,60 ✔ · FP / ảnh 4,0 ≤ 1,5 × 3,67 ✔ → **`PROVISIONAL_WINNER`** (cổng A). Đọc kèm giới hạn RPT-032 §7: R1-tile là bản thử (45 ảnh train), checkpoint `best` chọn trên VALID, chưa lọc box cả dải (bỏ chúng R1-tile còn R 0,44 — vẫn > N3 0,29, V1 từ RPT-032 §6.6, chưa chấm lại bằng luật 2b) → xác nhận ở lần chạy chính thức sau task 44 + CT-080. `PRODUCTIVITY_NOT_VERIFIED`.

![Cổng A trên VALID + Qwen kiểm lần hai](figs/nguon_valid_cong_a_qwen.png)

*Hình 2 — trái: R@k các nguồn trên cùng VALID; phải: F1@10 box RF-DETR trước / sau Qwen loại box. [make_figs.py](make_figs.py).*

## 5. Kết luận: PROVISIONAL_WINNER / INCONCLUSIVE
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chọn trên GT3 (sửa lỗi kế hoạch QĐ 137 / 138 — QĐ 142) · không dò số đoạn / độ chồng · không mở lại Qwen tự tìm vùng (EXP-041 / 049) · R3 chỉ có điều kiện (chi phí × 2) · P-Andy giữ để đo "câu ngắn trung tính có đủ" (QĐ 142).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-26 | Kết quả §4.2 Qwen (dừng nhánh kiểm lần hai theo luật §2.6) + §4.3 N3 trên VALID + cổng A RF-DETR `PROVISIONAL_WINNER` · `score_qwen` + `n2_from` · hình 2 · Word `report_v0.5.docx` (giữa kỳ — B2 / GT3 chưa) |
| v0.4 | 2026-10-26 | **QĐ 145** (Andy #1849 "Dựng lại B0′"): kho S4 bản đồ VALID = B0′ (bỏ 136 ảnh của 3 video VALID; CA-061) · nguyên văn `M2` / `N2` + chỗ định nghĩa (`exp054.q_prompts`, không sửa exp041) · Qwen thêm box RF-DETR R1-tile (FID §3.4.3) · code `maps_gpu.py` + `props` / `qwen`. Tiêu chí §2.5 / §2.6 không đổi |
| v0.3 | 2026-10-25 | **APPROVED** — Andy #1837 "duyệt all và code ngay" (QĐ 144, duyệt gộp EXP-054 / 055 / 056; chi phí GPT ~1,2–3,1 USD V3, trần 5 USD); nội dung = v0.2 |
| v0.2 | 2026-10-25 | **Viết lại theo FID-018 v1.4 APPROVED** (Andy #1836 "viết read me exp cho xong"): B1 chia đoạn trước (QĐ 138) → B2 2 × 2 P0 / P0−MR / P1 / P1−NW + P1.v2 / P-Andy (QĐ 136 / 137 / 142) → B3 R3 có điều kiện trên VALID (QĐ 139 / v1.4) · chọn trên **VALID_SELECTION** tách video, GT3 một lần · ghép 1–1, R@10, luật 2b + ngân sách FP / nháp, `PROVISIONAL_WINNER` / `PRODUCTIVITY_NOT_VERIFIED` (QĐ 143) · Qwen `M2` / `N2` + độ nhạy / đặc hiệu + luật dừng · N3 chạy lại trên VALID · bảng so chữ prompt · `prompt_version` (ontology giữ 1.5). Chờ Andy **duyệt gộp** EXP-054 / 055 / 056 |
| v0.1 | 2026-10-25 | Kế hoạch nháp (Andy #1792, QĐ 132 — đợt 1a RPT-031) · tạm dừng: Andy #1793 tranh luận hết ý → FID → code |
