# LVL-EXP-029 — Thăm dò: Qwen3-VL tự sinh corpus mô tả từng loại lỗi (chỉ chữ, không ảnh)
ID: LVL-EXP-029 | Version: v1.1 | Status: DONE | Date: 2026-10-17
Truy vết: Andy tin #715 (corpus chữ mô tả từng loại lỗi) · #722 / #723 **"chính Qwen3-VL thử xem"** (= duyệt chạy thăm dò) — [nguồn](../../docs/records/source/20261017_andy_review_pipeline_ke_hoach.md) · [LVL-CONS-025](../../docs/records/consultations/LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) ý 8 / Q10 · Andy #512 (gợi ý loại lỗi khách) · 7 lớp hydro_sim (`configs/projects/hydro_sim.project.yaml`) · SRS-P1-002
Owner: Andy Phan | Author: Claude | Chạy: `python scripts/run_exp.py LVL-EXP-029 -- python experiments/LVL-EXP-029_20261017_QWEN_SINH_CORPUS_MO_TA_LOI/exp029.py` | Phần nặng: không (đầu ra chữ nhỏ, ở `results/`)

> **Thăm dò, chỉ chữ:** không ảnh, không dữ liệu khách, không chấm ảnh. Hỏi: Qwen3-VL (model đang có trong pipeline) **có viết được** mô tả đủ đa dạng và **phân biệt được giữa các loại lỗi** không — trước khi tính tới LLM khác (#722). Có giúp đặt tên lỗi hay không là việc **sau** (cách ii trên Hydro, CONS-025 ý 8).

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Qwen3-VL 2B / 4B tự sinh 20 mô tả / loại cho 11 loại → corpus có đa dạng và phân biệt loại không |
| Chỉ số | **Không có chỉ số chuẩn E10** (không phải phép đo trên ảnh) → số mô tả đọc được · tỉ lệ khác nhau · distinct-2 (tỉ lệ cặp từ khác nhau) · Jaccard từ trung bình **trong loại** vs **giữa loại** (giữa ≈ trong → không phân biệt) |
| Đầu vào | tên loại (7 Hydro + 3 gợi ý khách + "bình thường") — không ảnh |
| Đầu ra | `results/corpus_<model>.json`, `results/metrics.json` |
| Độ chính xác | (không có đáp án — đo đa dạng / phân biệt) **2B:** 218 / 220 câu đọc được nhưng **trùng nhiều** (5 / 11 loại chỉ 6–8 câu khác nhau / ~20), Jaccard trong loại **0,585** / giữa loại 0,242 · **4B:** 220 / 220, gần như **không trùng** (9 / 11 loại 20 / 20 khác nhau), distinct-2 0,28–0,55, Jaccard trong **0,260** / giữa 0,106 |
| Ổn chưa | 4B viết **đa dạng hơn rõ** và nghe hợp lý hơn (V3: "broken strand… jagged edge, offset from main wire"); 2B rập khuôn, có câu tự mâu thuẫn ("dark… slightly brighter"). Cả hai: tỉ lệ trong / giữa ≈ 2,4–2,5 → **có phân biệt loại ở mức chữ**; nhưng **chưa biết có giúp đặt tên trên ảnh** (chưa đo) |
| So với | 2B vs 4B; (sau) LLM lớn / Claude viết tay |
| Cải thiện | Nếu mở lại N2 (CONS-025: 3 / 3 nguồn khuyên **hoãn** tới khi có taxonomy): dùng 4B hoặc LLM lớn + người lọc; đo cách (ii) trên box gold Hydro |

## 1. Mục tiêu
Kiểm rẻ ý Andy #715 / #723 với chính model trong pipeline: Qwen3-VL có tạo được "hàng trăm mẫu" mô tả khác nhau, cụ thể (hình dạng, màu, vị trí, cỡ, khác ố / phản quang) không, hay lặp / chung chung.

## 2. Kế hoạch + tiêu chí (chốt trước khi chạy)
- **11 loại:** 7 Hydro `broken strand`, `welded strand`, `bent strand`, `long scratch`, `crushed area`, `spaced strand`, `deposit` · 3 gợi ý khách (#512) `dirt`, `plastic stuck`, `paint or rust` · 1 đối chứng `normal cable surface (no defect)`.
- **Prompt (nguyên văn, mỗi loại 1 lượt, chỉ chữ):** *"You are writing a reference corpus for visual inspection of overhead power line cables (stranded aluminium conductors) photographed close-up by an inspection robot. Write 20 different short descriptions (15-30 words each) of what a {type} looks like in such a photo. Each description must mention visible shape, colour or brightness, position on the strands, and approximate size, and say how it differs from harmless dirt, stains or reflections. Vary the wording; do not repeat sentences. Output a JSON list of 20 strings only."*
- Qwen3-VL 2B fp16 + 4B nf4 (như EXP-017), `do_sample = false`, `max_new_tokens` 2048.
- **Tiêu chí (mô tả, không có ngưỡng "đạt"):** C0 mỗi loại đọc được JSON; báo số mô tả, tỉ lệ khác nhau, distinct-2, Jaccard trong / giữa loại; Claude đọc mẫu (V3).

## 3. Cách chạy
`exp029.py`: `lvl.vlm_run.load` → hỏi chỉ chữ (chat template không ảnh) → lưu thô + đọc JSON → chỉ số. VRAM ≤ 6 GB.

## 4. Kết quả (V0 — `results/metrics.json`, `results/corpus_qwen3vl_{2b,4b}.json`, `results/raw_*.json`; log `runs/LVL-EXP-029/stdout_20261018T011415Z.log`; `RUN_INFO.json`)
| Loại | 2B: số câu / khác nhau / distinct-2 / Jaccard trong | 4B: số câu / khác nhau / distinct-2 / Jaccard trong |
|---|---|---|
| broken strand | 20 / 8 / 0,156 / 0,565 | 20 / 20 / 0,540 / 0,197 |
| welded strand | 20 / 6 / 0,156 / 0,577 | 20 / 20 / 0,539 / 0,254 |
| bent strand | 19 / 19 / 0,229 / 0,408 | 20 / 20 / 0,554 / 0,183 |
| long scratch | 21 / 8 / 0,110 / 0,812 | 20 / 20 / 0,402 / 0,321 |
| crushed area | 20 / 11 / 0,202 / 0,578 | 20 / 10 / 0,275 / 0,356 |
| spaced strand | 18 / 9 / 0,232 / 0,418 | 20 / 20 / 0,401 / 0,247 |
| deposit | 20 / 15 / 0,100 / 0,758 | 20 / 20 / 0,498 / 0,218 |
| dirt | 21 / 6 / 0,121 / 0,738 | 20 / 19 / 0,357 / 0,262 |
| plastic stuck | 19 / 19 / 0,326 / 0,390 | 20 / 20 / 0,432 / 0,288 |
| paint or rust | 19 / 19 / 0,224 / 0,447 | 20 / 20 / 0,480 / 0,286 |
| normal cable surface | 20 / 7 / 0,150 / 0,621 | 20 / 20 / 0,463 / 0,251 |
| **Tổng** | Jaccard trong **0,585** / giữa **0,242**; đọc hỏng 0 | Jaccard trong **0,260** / giữa **0,106**; đọc hỏng 0 |

Ví dụ (nguyên văn): 4B *broken strand* — "Broken strand shows jagged edge, dull grey, offset from main wire, 1-2mm wide, no glossy sheen unlike dirt spots." · 4B *normal* — "Smooth, metallic silver strands, uniform diameter, no discoloration or irregularities…" · 2B *long scratch* — "…appearing as a dark, low-brightness mark… and slightly brighter than the surrounding aluminum…" (tự mâu thuẫn).

## 5. Kết luận
C0 đạt (22 / 22 lượt đọc được JSON). **4B viết corpus đa dạng và hợp lý hơn 2B rõ rệt; 2B lặp câu.** Corpus có tách loại ở mức chữ (trong / giữa ≈ 2,4–2,5), nhưng đây **không** phải bằng chứng giúp đặt tên trên ảnh. Số đo / cỡ (mm, cm) Qwen tự bịa — không dùng làm định nghĩa.

## 6. Đánh giá, bài học
- Mô tả do model sinh **không gắn ảnh khách**; cần người lọc (CONS-025: GPT — tách mô tả thị giác khỏi tên kỹ thuật, không để LLM thêm lớp không có).
- CONS-025 (3 / 3 nguồn): **hoãn N2** tới khi có taxonomy được xác nhận → EXP này chỉ ghi nhận khả năng sinh corpus; không mở rộng.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v1.1 | 2026-10-17 | **DONE** — chạy `run_exp.py` mã 0; bảng 11 loại × 2 model; 4B đa dạng hơn rõ (Jaccard trong 0,260 vs 0,585) |
| v1.0 | 2026-10-17 | Kế hoạch + **APPROVED** — Andy #723 "chính Qwen3-VL thử xem" (thăm dò chỉ chữ, ~10 phút GPU) |
