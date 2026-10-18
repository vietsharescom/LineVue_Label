# LVL-FID-014 — Kiểm nhãn Good / Anomaly bằng 2–3 model độc lập + người xác nhận: tập đã kiểm, tập ca biên, Gold độc lập — bổ sung, không đổi pipeline, không chạm tập đánh giá
ID: LVL-FID-014 | Version: v0.2 | Status: DRAFT | Date: 2026-10-18
Truy vết: nguồn [20261018_andy_kiem_nhan_gold_ca_bien.md](../records/source/20261018_andy_kiem_nhan_gold_ca_bien.md) (Andy #772–#784) · **yêu cầu DQ-001 (đề xuất mới, chưa vào SRS — §11, Andy duyệt)** · SRS-CS-002 / 003 / 004 (Gold) · SRS-CS-009 + BO-02 (người kiểm, sửa) · **QĐ 43** (thiết kế S1–S15 + mù nhãn gốc + Gold nguồn b) · QĐ 42 (Hướng 1) · QĐ 44 (FID-012 B) · QĐ 39 · QĐ 40 · QĐ 41 · [LVL-CONS-030](../records/consultations/LVL-CONS-030_20261018_KIEM_NHAN_GOLD_CA_BIEN_REQUEST.md) v0.6 §2d (Pilot · Grok · GPT) · [LVL-RPT-017](../records/reports/LVL-RPT-017_20261018_KIEM_NHAN_CA_BIEN_TONG_HOP/README.md) · thí nghiệm [LVL-EXP-033](../../experiments/LVL-EXP-033_20261018_QUET_KIEM_NHAN_CA_BIEN/README.md) · liên quan [FID-012](LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.2, [FID-013](LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.7
Owner: Andy Phan | Author: Claude | Làm ở: `src/lvl/label_audit.py` (mới), `src/lvl/stage0.py` (dùng chung), EXP-033; dữ liệu `projects/linevue/label_review/` (ngoài git; thẻ + sha256 trong git)

> **v0.2 DRAFT** theo QĐ 43 (Andy #802 "duyệt" S1–S15 + mù nhãn gốc; #803 Gold nguồn "b"). Còn chờ Andy: 6 câu §12 → APPROVED. Số ghi "đề xuất" là Claude đặt, Andy chốt.

## 0. Vai trò và ranh giới
- **Vấn đề (Andy):** khách công nghiệp đưa 2 thư mục `good/` + `anomaly/` + mô tả bằng lời; **ảnh bị lẫn giữa 2 thư mục mà khách không biết**; nhiều lỗi **tinh vi**. Đây là thử thách thật của khách.
- **Ba sản phẩm dữ liệu tách rõ (S2 — GPT T1):** (a) **nhãn audit** (tập đã kiểm → bộ nhớ good / train) · (b) **Gold độc lập** (chấm model, không train) · (c) **tập ca biên** (chấm riêng, khám phá). Cùng xuất phát từ ảnh được phép nhưng **vai trò, cách lấy mẫu, quyền dùng riêng**.
- **Model chỉ xếp hàng ảnh cần người xem; không tự đổi nhãn.** "Đồng thuận model" chỉ là **tầng ưu tiên**, không phải chân lý (model có thể cùng sai trên lỗi tinh vi).
- **Bổ sung, không thay:** không đổi detector / SAM 3 / đặt tên của FID-012; Hướng 1 (QĐ 42).
- **Không chạm tập đánh giá:** `hold` + `inspection_14` **không quét, không xem, không sửa** (Andy #778, #781); thao tác kiểm nhãn **không đọc** ảnh, điểm, embedding, ảnh xem trước hay metadata của chúng. Số khách quan cuối = chấm **một lần** trên `hold` bằng **nhãn khách**.
- **Vị trí:** SAU chia tập theo nhóm + khoá `hold` / test, TRƯỚC dựng bộ nhớ good / train. Mẫu chuẩn cho khách công nghiệp mới: EDA → chia theo nhóm + khoá → **kiểm nhãn phần train (FID-014)** → Stage 0 → vòng 2 stage của James.

## 1. Thuật ngữ
| Từ | Nghĩa |
|---|---|
| Nhãn gốc (v4) | nhãn khách theo thư mục — **không bao giờ sửa tệp gốc** |
| Nhãn audit (`v5r1`, `v5r2`) | quyết định người theo vòng; chỉ cộng thêm, không ghi đè (S5 — Pilot P2) |
| Tập đã kiểm | ảnh có nhãn audit, nhóm vai trò `audit-train` → bộ nhớ good / train |
| **Gold** | mẫu xác suất **theo nhóm** tách khỏi bộ nhớ / train (§5), **không bao giờ train** (SRS-CS-003), chỉ chấm (SRS-CS-004) |
| Tập ca biên | ảnh nhãn đúng nhưng khó (§4 thẻ); chấm riêng |
| Tầng ưu tiên | thứ tự xem do điểm model — **không** phải nhãn |

## 2. Chuẩn bị trước đợt 1 (khoá — S1, S2, S3)
1. **Bảng nhóm → vai trò** `group_role.csv` (S1 — GPT T2): mỗi `physical_unit_id` của `train_fit` + `train_dev` một vai trò **cho cả nhóm**: `audit-train` · `gold` · `dev-select` (= `train_dev`, chọn cấu hình) · `locked` (`hold`, `test`). Khoá + sha256 trước đợt 1; code assert vai trò trước khi đọc ảnh (CA-021).
2. **Gold nguồn (b) — QĐ 43:** tách một phần **nhóm `train_fit`** ra khỏi bộ nhớ / train làm Gold; `train_dev` giữ vai trò chọn cấu hình. Quy tắc lấy mẫu §5 + **seed** khoá trước đợt 1 (Grok G2).
3. **Rubric khách (S3 — GPT T3):** từ mô tả khách viết hướng dẫn "**lỗi theo tiêu chuẩn khách (defect / nonconforming)**" vs "**trông khác thường nhưng chấp nhận được**", kèm ảnh ví dụ; câu chưa rõ → hỏi khách / James; ghi phiên bản rubric vào mỗi quyết định.
4. **Đợt 0 — pilot ngẫu nhiên mù (S4 — GPT T13):** ~50 ảnh phân tầng (lượt × nhãn gốc) từ nhóm `audit-train` + `dev-select`, **không theo điểm model** → đo thời gian / ảnh, tỉ lệ Uncertain, tỉ lệ nhãn sai nền, tự nhất quán.

## 3. Quét bằng 2–3 model + tầng ưu tiên
| Model | Cấu hình | Loại | Ghi chú |
|---|---|---|---|
| DINOv2-small patch kNN | cả khung bgfill | normal-reference | AUROC trong lượt dev 0,845 |
| AnomalyCLIP | ô cáp 518 | zero-shot | không học từ nhãn khách → độc lập với nhãn lẫn; 0,757 |
| PatchCore WRN50 hoặc Qwen-kNN C2 (tạm — QĐ 44) | ô cáp | normal-reference | **sau** khi bộ nhớ good sạch (vòng 2 — S14) |
- **OOF theo nhóm (S8 — GPT T6):** fold cố định theo `physical_unit_id` (và lượt); bộ nhớ không chứa nhóm của ảnh đang chấm; fold thiếu good tham chiếu → điểm **unavailable** (không lùi về in-sample). Nhóm `gold` **không** vào bộ nhớ ở bất kỳ fold nào. Chỉ dùng điểm OOF.
- **Chuẩn hoá (S9):** lượt có đủ 2 nhãn → phân vị **trong lượt**; lượt 1 nhãn → giữ điểm gốc, **hàng riêng**; báo "cờ dồn theo lượt" (tỉ lệ ảnh bị đánh dấu mỗi lượt).
- **Hai hàng (S7 — GPT T5):** (A) good nghi lỗi (điểm cao) · (B) anomaly nghi good (điểm thấp). Mỗi model: top-q % theo hàng / tầng; **tầng 1** = bị ≥ 2 model đánh dấu, **tầng 2** = 1 model / vùng chồng, **tầng 3** = thiếu điểm / lỗi tách cáp; **q Andy chốt** (đề xuất 10 %). Gộp xếp hạng bằng trung bình thứ hạng trên model có điểm hợp lệ (ghi số model đóng góp). Cặp gần trùng khác nhãn (cùng nhóm / lượt) = cờ phụ, không phải bằng chứng.

## 4. Người xem
- **Đợt:** 50 ảnh (đề xuất); ảnh vào đợt theo tầng ưu tiên **+ mẫu ngẫu nhiên mù 15 % ở đợt 1–2, 10 % sau** (Grok G1), mẫu ngẫu nhiên lấy từ **toàn bộ** ảnh đủ điều kiện (kể cả đã bị đánh dấu), **ghi xác suất chọn** (GPT T4). **Xáo trộn thứ tự** trong đợt (Grok G7).
- **Hiển thị:** ảnh gốc + dải cáp phóng to (+ cặp gần trùng đặt cạnh nếu có); **không** hiện điểm, cờ, tầng. **Mẫu ngẫu nhiên và ảnh Gold: gán mù nhãn gốc** — người tự chọn Good / Anomaly / Uncertain, máy suy Keep / Move (QĐ 43); ảnh hàng nghi: hiện nhãn gốc (để Keep / Move nhanh) — mọi bảng ghi rõ chế độ.
- **Quyết định:** **Keep Original Label** · **Move** (→ Good / → Anomaly) · **Uncertain** + **lý do bắt buộc** (mờ / chưa rõ tiêu chuẩn / quá nhỏ / bất đồng) (GPT T8); Uncertain giữ nhãn gốc.
- **Thẻ khó (S10 — GPT T11):** `label-ambiguous` (không quyết được theo rubric) · `visually-hard` (lỗi tinh vi thật / biến thể hợp lệ của good — = "ca biên" của Andy) · `model-hard` (máy ghi: model sai / bất đồng — thuộc tính hệ thống) + mô tả khác biệt (đầu vào đặt tên FID-012 P3).
- **Vị trí:** ảnh anomaly (Keep hoặc Move → Anomaly) khoanh vết (polygon ưu tiên). **P0b của FID-012 = mẫu ngẫu nhiên có seed riêng, độc lập hàng** (S11 — GPT T9, QĐ 44), xem chung phiên; ảnh hàng khoanh thêm chỉ là phụ.
- **Đồng thuận người (S6):** 15 % ảnh Andy **tự xem lại sau ≥ 1 ngày** (không thấy quyết định cũ) → raw agreement + Cohen κ nội-người; có người thứ hai → κ liên-người trên mẫu Gold; ảnh bất đồng → phân xử (Andy), không vào Gold khi chưa phân xử.
- **Không bao giờ tự đổi nhãn.** Công cụ: CVAT (khoanh được vị trí) — chốt ở EXP-033.

## 5. Gold độc lập (S2, S13 — nguồn b)
- **Quần thể:** nhóm `train_fit` (cả nhóm), trước khi xem. **Mẫu xác suất phân tầng theo nhóm** (lượt × nhãn gốc × tầng ưu tiên × có / không ca biên nếu đã biết từ đợt 0) với **lõi ngẫu nhiên** + oversample tầng hiếm / khó; **ghi xác suất chọn** (dùng trọng số ngược khi ước lượng cho quần thể, hoặc báo theo tầng).
- **Không** lấy Gold từ ảnh được đẩy vào hàng model; **không** chỉ nhóm đồng thuận; ca biên có mặt **theo tỉ lệ tự nhiên** (tập ca biên đầy đủ báo riêng).
- **Gán mù nhãn gốc**, đủ tiêu chuẩn đồng thuận (S6); đóng băng + sha256; đọc qua `gold.read_for_scoring` (ghi sổ); `gold.check_no_gold_in_train` trước mọi lần dựng bộ nhớ / train.
- **Cỡ (đề xuất, Andy chốt):** tính trên **nhóm** độc lập, không chỉ frame. Mốc tham khảo (V0 tính): phát hiện ≥ 1 lỗi khi tỉ lệ 5 % → 59; khẳng định lọt < 3 % → ~100; khi 1 % → ~300; ±5 % (p 0,5, N 1.580) → ~310 ảnh.

## 6. Dừng + số vòng (S12)
- **Yield** = tỉ lệ **nhãn sai đã xác nhận** (Move) và ca biên (`visually-hard`), báo **riêng**, phần hàng so phần ngẫu nhiên, kèm **KTC Wilson / exact** (GPT T10). Dừng theo **ngân sách giờ công** hoặc khi yield hàng ≈ ngẫu nhiên với KTC đủ hẹp (ngưỡng **Andy chốt**; gợi ý enrichment < 1,2 hai đợt liên tiếp — Pilot P4). Yield thấp mà KTC rộng ≠ hết lỗi.
- **Tối đa 2 vòng quét** (Grok G3): vòng 2 = dựng lại bộ nhớ từ tập đã kiểm, chỉ quét lại tầng 1–2; vòng 3+ cần Andy duyệt riêng. Mỗi vòng = phiên bản nhãn `v5rN`; không coi vòng sau là xác nhận độc lập.

## 7. Chỉ số + báo cáo
- Bước kiểm: tỉ lệ Move / `visually-hard` / Uncertain theo tầng + trên mẫu ngẫu nhiên (KTC); yield; thời gian / ảnh; đồng thuận người (raw + κ — κ phụ thuộc tỉ lệ, không dùng một mình).
- Model: **AUROC trong lượt** (QĐ 39) + PR-AUC + FPR @ TPR mục tiêu + pointing + FP, trên **2 estimand tách tên**: (i) so **nhãn khách gốc**; (ii) so **nhãn audit đã phân xử** trên đúng tập đã xem. Số trên **Gold** (ghi rõ phạm vi đại diện). Số trên **tập ca biên** riêng: recall theo loại khó, FPR trên biến thể good.
- Số khách quan cuối: `hold`, nhãn khách, một lần (FID-012 pha V).

## 8. Thứ tự (S14)
1. Khoá: bảng nhóm → vai trò · quy tắc + seed Gold · rubric · protocol xem (§2).
2. Đợt 0 ngẫu nhiên mù.
3. DINOv2 + AnomalyCLIP OOF → 2 hàng, tầng ưu tiên.
4. Đợt 1… (tối đa theo ngân sách) + P0b chung phiên (chọn độc lập).
5. Dựng lại bộ nhớ good từ tập đã kiểm (không chứa nhóm Gold) → PatchCore / Qwen-C2 → vòng 2 (tầng 1–2).
6. Gán Gold mù theo quy tắc đã khoá → đóng băng.
7. Chấm lại FID-012 P1 (quy tắc 3) / FID-013 trên 2 estimand.

## 9. Rủi ro + cách giảm (GPT T15)
| Rủi ro | Cách giảm |
|---|---|
| Model đánh dấu được lợi khi chấm trên nhãn nó gợi ý (queue-selection) | 2 estimand; Gold độc lập; mẫu ngẫu nhiên có xác suất |
| Neo theo nhãn gốc (incorporation) | Gold + mẫu ngẫu nhiên gán mù nhãn gốc |
| Thiên lệch thứ tự / xác nhận | xáo trộn trong đợt; không hiện điểm / cờ |
| Kiểm chứng vị trí thiên lệch | P0b chọn độc lập hàng |
| Rò theo nhóm | bảng nhóm → vai trò; OOF theo nhóm; Gold theo nhóm, ngoài bộ nhớ |
| Vòng lặp người–model hội tụ thiên kiến | tối đa 2 vòng; log mỗi vòng |
| Trôi định nghĩa | rubric khách có phiên bản |
| Lỗi tinh vi bị coi là sai nhãn | Keep + `visually-hard`; Uncertain giữ nhãn gốc |
| Chỉ 1 người xem | tự xem lại 15 % (κ nội-người); ghi giới hạn |
| Giờ công Andy | tầng ưu tiên; dừng theo ngân sách; gộp P0b |

## 10. Không làm
Sửa / di chuyển tệp trong `good/` `anomaly/` · quét / xem / sửa `hold`, `inspection_14` · tự đổi nhãn · dùng Gold để train / dựng bộ nhớ / chọn cấu hình · đổi pipeline FID-012 / quy tắc FID-013 · thêm biến thể detector để "chọn model quét" trên dev ngoài cấu hình đã có · quá 2 vòng quét không có Andy duyệt.

## 11. Đề xuất bổ sung SRS (Andy duyệt cùng FID)
| ID | Yêu cầu | Nguồn |
|---|---|---|
| **DQ-001** (mã SRS cấp khi Andy duyệt) | Nhãn cấp ảnh của khách SHALL được kiểm bằng ≥ 2 model độc lập + người xác nhận (Keep / Move / Uncertain) trên phần train **sau khi** khoá tập đánh giá; nhãn gốc SHALL được giữ, mọi thay đổi ghi vết; ca biên SHALL được giữ thành tập riêng; Gold SHALL lấy mẫu xác suất theo nhóm, độc lập hàng model | `source/20261018_andy_kiem_nhan_gold_ca_bien.md` §1–§9 |

## 12. Câu hỏi cho Andy (khuyến nghị in đậm) — còn lại sau QĐ 43
1. q (top-q % mỗi model): **10 %**?
2. Đợt **50 ảnh**; ngân sách giờ công mỗi đợt / tổng?
3. Gold: tỉ lệ nhóm `train_fit` tách ra — **~10–15 % số nhóm** (giữ đủ bộ nhớ good) và cỡ ảnh mục tiêu (~100 = lọt < 3 %)?
4. Công cụ xem: **CVAT** (khoanh được vị trí)?
5. Thêm yêu cầu **DQ-001** vào SRS?
6. Rubric: Andy viết từ mô tả khách, hay **Claude soạn nháp từ mô tả + ảnh ví dụ để Andy sửa**?

## 13. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-18 | QĐ 43 (Andy #802 "duyệt" S1–S15 + mù nhãn gốc; #803 Gold nguồn "b"): 3 sản phẩm tách rõ; §2 chuẩn bị khoá (bảng nhóm → vai trò, Gold nguồn b + seed, rubric khách, đợt 0 ngẫu nhiên mù); OOF theo nhóm, chuẩn hoá theo lượt có điều kiện, 2 hàng + tầng ưu tiên; xáo trộn, mẫu mù 15 %, mù nhãn gốc cho Gold / ngẫu nhiên, Uncertain có lý do, 3 loại khó, P0b độc lập hàng, tự xem lại 15 %; Gold mẫu xác suất theo nhóm; dừng theo yield + KTC + ngân sách, tối đa 2 vòng; 2 estimand; thứ tự 7 bước; rủi ro GPT T15; câu hỏi còn 6 |
| v0.1 | 2026-10-18 | Bản đầu — Andy #793 "viết fid chưa?" (sau khi đọc RPT-017 v0.1); từ trao đổi #772–#791 |
