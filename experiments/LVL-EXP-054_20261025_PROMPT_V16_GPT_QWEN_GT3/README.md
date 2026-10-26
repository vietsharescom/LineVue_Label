# LVL-EXP-054 — Gỡ câu prompt hạn chế (ontology v1.6): GPT P1.v2 / câu Andy / hỏi theo nhóm + Qwen `M2` trên GT3 v1.3
ID: LVL-EXP-054 | Version: v0.1 | Status: DRAFT | Date: 2026-10-25
Truy vết: SRS-CS-001…010 · SRS-P1-004 · [FID-018 v1.3](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED · [LVL-RPT-031 v0.4](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) APPROVED (R1 · R2 · R3 · R9, §7 / §8) · QĐ 120 / 128 / 130 / 132 · nối [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) (mốc)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-054 -- python experiments/LVL-EXP-054_20261025_PROMPT_V16_GPT_QWEN_GT3/exp054.py <bước>` | Phần nặng: `runs/LVL-EXP-054/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Đo xem **bỏ các câu prompt hạn chế** ("may need repair", "natural wear … NOT defects", "structural defect") và thêm "liệt kê hết kể cả vết nhỏ" có làm GPT / Qwen thấy được mold / deposit và bớt ảnh "0 box" không — đợt 1a kế hoạch RPT-031 |
| Chỉ số | Chính chuẩn E10: P / R / F1 @ IoU 0,5 (ghép 1 – 1) · số quyết định (FID-018, CA-051): P / R ghép tâm + KTC 95 % theo `group_id` · phụ: R mold / deposit, **số ảnh 0 box**, box / ảnh, báo nhầm trên bóng · Qwen: phân vị điểm theo lớp + AUROC xếp hạng vùng |
| Đầu vào | 24 ảnh GT3 v1.3 (thước khoá, sha `d4150b19…`), khung cắt cáp EXP-044, 118 đề xuất bản đồ đã lưu (EXP-044) |
| Đầu ra | box GPT 3 nhánh mới · điểm Qwen `M2` · N2′ / N3′ |
| Độ chính xác | (chưa chạy) |
| Ổn chưa | (chưa chạy) — tiêu chí §2 |
| So với model nào | mốc EXP-053: N1-P0 (A-box), N1-P1 (Class Card v1.5), N2 (Qwen `M`) — dùng lại cache, 0 lượt mới |
| Cải thiện | tuỳ kết quả: prompt thắng → dùng cho EXP-057 (GPT theo đoạn) và RF-DETR kiểm tra thứ hai |

## 1. Mục tiêu
Gỡ R1 / R2 / R3 / R9 (RPT-031): câu hỏi model phải khớp ontology v1.5 (mold / deposit / discoloration **là lỗi**) và chống tính dè dặt của GPT (EXP-053: 8–9 / 24 ảnh trả 0 box dù có 66–78 vết; mold 1 / 82). Không đổi thước, không đổi cách chấm.

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy — không sửa sau)
**2.1 Nhánh (cùng 24 ảnh, cùng khung cắt ×2, cùng `gpt_region` S2 — chỉ đổi prompt):**

| Nhánh | Prompt | Lượt API mới |
|---|---|---|
| N1-P0 (mốc) | S2.v1 A-box (EXP-037) | 0 — cache EXP-053 |
| N1-P1 (mốc) | Class Card v1.5 (domain + detect_prompt) | 0 — cache EXP-053 |
| **N1-PA** | câu Andy: "Find every visible defect, deterioration, contamination, discoloration, structural damage, or abnormal condition." + cùng câu ngữ cảnh "Only consider the cable itself …" + "Shadows, tree shade and light reflections are NOT defects." + cùng câu định dạng JSON | 24 |
| **N1-P1v2** | bản Claude (RPT-031 §7.3): lõi câu Andy + "including small, thin or light ones" + ví dụ lớp lấy từ Class Card v1.6 + "Images usually contain several defects: list each one separately, do not merge …, do not skip … minor" + loại trừ chỉ bóng / phản quang | 24 |
| **N1-PG** (hỏi theo nhóm, R3) | 2 câu / ảnh: (a) môi trường — "mold, dirt, stain, oxidation, paint, glue, tape" · (b) hư hại — "scratch, scraping, crushed / dented, loose / separated / welded strands"; cùng khuôn P1v2; gộp 2 câu trả lời bằng NMS 0,5 | 48 |

**2.2 Qwen (R1):** câu `M` (cũ) và `M2` (RPT-031 §8.3) trên **cùng 118 đề xuất bản đồ** EXP-044 + mọi box GPT của các nhánh trên (một forward / box, NF4, ô vuông 4× như EXP-044). N2′ = bản đồ top 3 xếp theo V1 với điểm `M2` (công thức EXP-044). N3′ = nhánh GPT tốt nhất ∪ N2′ (luật gộp EXP-053 §3).

**2.3 Tiêu chí (ghi trước):**

| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| Prompt mới **thắng** N1-P1 | R mold + deposit ghép tâm (gộp 2 lớp) | hiệu cặp KTC 95 % > 0 **và** P tâm ≥ 0,5 | vết |
| Bớt dè dặt | số ảnh 0 box | giảm so N1-P1 (8 / 24) | ảnh |
| Không đổi tệ toàn cục | R tâm toàn bộ | hiệu cặp không âm rõ | vết |
| Chọn giữa PA / P1v2 / PG | theo 3 dòng trên; ngang nhau → câu ngắn hơn (PA) rồi rẻ hơn | — | — |
| Qwen `M2` **thắng** `M` | phân vị mold + deposit + discoloration tăng · bóng ≤ 0,35 · AUROC xếp hạng (vùng có vết vs không) không giảm rõ | KTC 95 % | vùng |

**2.4 Ghi trước về giới hạn:** chọn nhánh trên GT3 = so sánh **nhánh ghi trước trong một lần** (FID-008 v1.5) — số của nhánh được chọn có thể lạc quan, xác nhận ở tập D5 (RPT-031 đợt 4) · 24 ảnh, KTC rộng · mold / deposit trên GT3: 82 / 46 vết nhưng đề xuất bản đồ chạm mold chỉ 3 → Qwen `M2` không thể nâng N2 nhiều (RPT-031 §8.2) · không dò lại câu sau khi xem kết quả.

## 3. Cách chạy (code viết sau khi Andy duyệt)
| Bước | Máy | Việc | Ra |
|---|---|---|---|
| `prep` | CPU | yaml **ontology v1.6** (Class Card: thêm `detect_prompt_v2`, alias long_scratch "scrape / scraping", lịch sử; v1.5 giữ trong `ontology_history`) · dựng 3 cấu hình S2 mới (`config_hash` riêng) · in nguyên văn mọi prompt (dry-run, CA-058) | `prep.json` |
| `gpt --confirm-cost` | API | N1-PA · N1-P1v2 · N1-PG — **96 lượt**; trần token 500.000 (không có giá token), trần tiền 5 USD (#1772) | `n1_pa.json` · `n1_p1v2.json` · `n1_pg.json` |
| `qwen` | GPU (NF4) | `M` + `M2` trên 118 đề xuất bản đồ + box GPT mới | `qwen_m.jsonl` · `qwen_m2.jsonl` |
| `merge` | CPU | N2′ (M2) · N3′ | `n2p.json` · `n3p.json` |
| `score` | CPU | **một lần**: dùng `stage0_e2e.score_source` / `paired_delta` + E10 (`make_figs` EXP-053) — cùng code EXP-053 | `results/score.json` + hình |

Code: `exp054.py` (mới) — import hàm EXP-053 (`thuoc`, `load_source`, chấm), không sửa EXP-053 · câu Qwen `M2` để trong `config.yaml` EXP-054 (không sửa `exp041.Q0_PROMPTS`) · `gpt_region` dùng nguyên.

**Chi phí (V3):** 96 lượt × ~0,006 USD (EXP-038: ~0,30 USD / 50 lượt) ≈ **0,6 USD** (dưới 1–1,5 USD đợt 1a — QĐ 132) · Qwen ~200 box × 1 forward ≈ 15–30 phút GPU · Andy: 0 công.

**Vì sao không ảnh hưởng code / pipeline LineVue:** prompt mới = `config_hash` mới (cache EXP-053 giữ) · ontology v1.6 chỉ thêm trường + alias (QĐ 120), `detect_prompt` v1.5 giữ để tái lập EXP-053 · không đụng GT3, `stage0_e2e.py`, `decide.py`, sổ pipeline · Qwen `M` giữ → EXP-041 / 044 / 053 tái lập được.

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không chạy lại nhánh P0 / P1 cũ (dùng cache, 0 USD) · không thử nhiều biến thể câu (chỉ 3 nhánh ghi trước — tránh dò trên GT3) · GPT theo đoạn cáp để EXP-057 (tách tác dụng prompt với tác dụng số lượt) · Qwen chỉ xếp hạng / kiểm tra (QĐ 109; few-shot đã thử ở EXP-049).

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-25 | Kế hoạch nháp (Andy #1792, QĐ 132 — đợt 1a RPT-031) · **tạm dừng: Andy #1793 tranh luận hết ý → FID → code**; README sẽ viết lại theo FID sau tranh luận |
