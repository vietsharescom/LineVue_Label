# LVL-CONS-026 — Phản biện LVL-FID-012 v0.1 (pipeline chính Stage 0 Qwen + SAM 3) — Pilot · Grok · GPT
ID: LVL-CONS-026 | Version: v0.3 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v0.1 → v0.2 (5 điểm là **đề xuất chờ Andy**) · QĐ 17 (ý kiến ngoài — Andy quyết) · QĐ 38 · [LVL-CONS-025](LVL-CONS-025_20261017_STAGE0_DO_TRUOC_THU_SAU_REQUEST.md) · Andy tin #731 / #732 · **CA-022**
Nguồn được hỏi: Copilot (Pilot) · Grok · GPT — nguyên văn `LVL-CONS-026/pilot.md`, `grok.md`, `gpt.md` (chép từ `docs/records/Andy_Note/`, sha256 giống, không sửa)

## 1. Câu hỏi
Andy gửi FID-012 v0.1 cho Pilot phản biện (không có tệp request riêng).

## 2. Bảng đối chiếu (Claude đánh giá — mỗi ý: đúng / chưa chắc / sai + bằng chứng; **Andy quyết**)
| # | Ý kiến Pilot | Đánh giá Claude | Bằng chứng / mức | Đề xuất |
|---|---|---|---|---|
| 1 | P0b vẫn trên `train_dev` (dùng nhiều vòng) → khoanh thêm **~30 ảnh `hold`**, không tuning, chỉ đối chứng cuối | **Đúng về rủi ro** — FID v0.1 §6 tự nêu; **nhưng giá trị hẹp hơn Pilot nói:** pha V đã có AUROC trên `hold` (độc lập cho Detect); P0c chỉ thêm đo **vị trí** trên `hold`. Chi phí: +~35 ảnh công Andy. `hold` chỉ có 22 nhóm → ~30 ảnh cũng mỏng | V0 (FID v0.1 §6, DS-002: hold 22 nhóm) + V3 | Nên làm **nếu** Andy chấp nhận thêm ~20–40 phút khoanh |
| 2 | Cổng P0 = 0,65 tuỳ ý; 0,71 vs nền 0,63 đã đáng lo → đo **ΔAUROC** | **Đúng một nửa.** Đúng: 0,65 tuỳ ý. Chưa đúng: Δ nhỏ **không** chứng minh pipeline chính dùng nền — hai điểm có thể cao vì hai tín hiệu khác nhau. Kiểm đúng hơn: **tương quan điểm từng ảnh** giữa chính và baseline + AUROC **trong từng lượt** (loại nền theo lượt). Và ngưỡng mới Claude viết ở v0.2 ("KTC Δ chạm ≤ 0,05") **cũng là con số tự đặt**, không có nguồn | V3 (lập luận); không có nguồn ngoài | **Bỏ cổng cứng.** P0a báo: AUROC từng baseline, Δ + KTC, tương quan điểm, AUROC trong lượt → Andy đọc rồi quyết có sửa tiền xử lý không |
| 3 | F3 dễ thành ngõ cụt → chỉ sanity check | **Đúng**, trùng FID v0.1 (đã ghi "phép thử nhỏ") và CONS-025 (Grok, GPT); v0.2 chỉ làm rõ chữ | V0 (CONS-025 §2) | Giữ — thay đổi không đáng kể |
| 4 | Chưa có **trần cho P1** → chạy đối chứng DINOv2 / PatchCore ngay sau P0 | **Đúng và đã có trong QĐ 38** (RPT-016 §5 việc 2 = so 3 "mắt"); FID v0.1 viết "nếu P1 không vượt A" là **lệch** QĐ 38 → v0.2 sửa về đúng QĐ 38. CableInspect-AD (V1): AD chuyên dụng ≈ VLM tốt nhất trên cáp — ủng hộ | V0 (QĐ 38) + V1 | Giữ — đây là sửa cho khớp QĐ 38, không phải thêm mới |
| 5 | Ngưỡng `mask_unreliable` hợp lý bản đầu, **log** để hiệu chỉnh | Đúng, vô hại, chi phí ~0 | V3 | Giữ |
| 6 | Pointing hit làm KPI chính; tách P1 / P2; Name cuối; bỏ F2; C (×2) giá trị nhất; K có cơ sở hơn "mask nhỏ nhất" | Đồng ý — đều đã có trong v0.1 (khen, không đòi sửa) | V0 | — |
| 7 | "C thắng rõ = bằng chứng mạnh nhất cho giả thuyết cỡ token" | **Nói quá:** C thắng chỉ cho thấy "phóng to giúp"; còn có thể do đổi bố cục ô / bộ nhớ. Cần so với **B-lề** (cùng hình học, không phóng) — FID đã có B-lề nên phép so này làm được | V3 | Khi viết kết luận EXP-028 phải so C vs B-lề, không chỉ C vs A |
| 8 | Chấm 9 / 8,5 / 8 điểm; "sẽ phê duyệt v0.1" | Ý kiến chủ quan, không nguồn | V3 | — |
| — | **Nguồn** | Pilot không dẫn nghiên cứu / số ngoài nào | — | các ý trên = ý kiến (V3) |

### 2b. Đánh giá cả 3 nguồn (Andy #733) — Grok (`grok.md`) + GPT (`gpt.md`), cùng phản biện FID-012 **v0.1**
**Phán quyết:** Pilot — *duyệt* (9 / 8,5 / 8) · Grok — *duyệt thiết kế có điều kiện* (Andy chốt 4 câu §6) · GPT — **RETURN FOR REVISION** (chưa duyệt chạy; cho phép code unit-test + logging song song).
**Kiểm V0 Claude làm thêm:** DEV20 Hydro **không giao** gold 289 (0 / 20 khung, `EXP-014/results/frames_*.txt`) · chưa script EXP nào chấm vai trò `hold` (config EXP-02x: `eval_role: train_dev`, "hold / đề thi KHÔNG mở") · FID v0.1 §4 **đã có** "ghi số cấu hình đã thử" · số nhóm `hold` / đề thi có trong LVL-DS-002 (FID chỉ không chép lại).

| # | Vấn đề | Pilot | Grok | GPT | Claude đánh giá (bằng chứng) | Đề xuất |
|---|---|---|---|---|---|---|
| 1 | Tập chẩn đoán trên `train_dev` không độc lập | thêm 30 ảnh `hold` | chấp nhận, ghi rõ "lạc quan" | không gọi gold; độc lập chỉ ở `hold` một lần | **3 / 3 đúng** (FID v0.1 §6 tự nêu) | ghi rõ + P0c `hold` (tuỳ công Andy) |
| 2 | Cổng P0 0,65 tuỳ ý | dùng ΔAUROC | 0,65 **và** KTC chồng 0,71 | chỉ là **cảnh báo**, không chứng minh sạch / bẩn | **3 / 3 đúng là tuỳ ý**; GPT lập luận chặt nhất; ngưỡng Δ ≤ 0,05 Claude viết ở v0.2 cũng tuỳ ý (CA-022) | **bỏ cổng cứng** → báo cáo: AUROC baseline, Δ + KTC, tương quan điểm, AUROC trong lượt, + **baseline "chỉ lượt"** (GPT) → Andy quyết |
| 3 | Pointing hit chưa định nghĩa đủ | — | khoá **top-1 theo nhóm** chính | chốt: argmax trên bản đồ nào, ngoài mask cáp, polygon nhiều vùng, **quy tắc gộp nhóm** (đại diện / trung bình / ≥ 1 khung), `uncertain` / `not_visible` | **Đúng** — v0.1 §3.4 nói "ô cao nhất" nhưng §4 cổng P3 dùng top-3, thiếu quy tắc gộp nhóm | thêm §định nghĩa metric (top-1 chính; gộp nhóm = trung bình hit các ảnh của nhóm; `not_visible` loại khỏi mẫu số, báo riêng) |
| 4 | Quy tắc chọn biến thể P1 | — | ghi số cấu hình thử | **đa mục tiêu**: FP good ≤ ngưỡng → AUROC ≥ A − biên → max pointing; không đạt → giữ A | GPT đúng (v0.1 bỏ sót FP good khi chọn); ý Grok **đã có** trong v0.1 | dùng quy tắc GPT; biên 0,03 ghi "biên thực dụng" |
| 5 | Trần encoder (DINOv2 / PatchCore) | ngay sau P0 | nếu P1 không vượt A | so 3 "mắt" (vòng CONS-025) | **QĐ 38 (a)(c)** đã chọn "so 3 mắt" là việc 2 → Pilot / GPT khớp QĐ; Grok lùi hơn | theo QĐ 38: FID-013 sau P0 |
| 6 | A / B / C trộn nhiều yếu tố | C giá trị nhất | C đáng thử nhất | thêm **C1 ô không phóng** để tách ô / chồng khỏi phóng | **GPT đúng**, Pilot nói quá (#7 trên) | thêm **C1**; lề vs sát là yếu tố riêng |
| 7 | Điểm ảnh "top 1 %" khi số token đổi; gộp nhiều ô / chồng 25 % | — | — | chốt: top 1 % trên token **trong mask cáp**, làm tròn, gộp ô, tránh tăng điểm vì ô lặp | **Đúng**, chưa đặc tả | đặc tả + unit test |
| 8 | Bộ nhớ "10 % token" chưa tái lập | — | — | seed, cách chọn, cân bằng lượt, checksum | Đúng (EXP-021 có seed — chưa kiểm cân bằng lượt, V3) | ghi config + sha256 bộ nhớ |
| 9 | Audit tách cáp PR-S0 mỏng (19 / 20) | — | — | mẫu phân tầng theo lượt + ca khó, tiêu chí đạt, cache mask, fallback khi hỏng | **Đúng** — 20 ảnh, 1 ảnh đề thi (CA-021); 882 = 586 + 296 (DS-002 V0) | audit ~40 ảnh phân tầng theo lượt trước P1 (CPU, Andy xem) |
| 10 | Hydro DEV20 vs gold 289 | — | — | DEV20 có thuộc gold? | **Đã kiểm V0: không giao** — mối lo không xảy ra | ghi rõ vào FID |
| 11 | Tham số G1 / G3 / K; K tự củng cố (mask to → điểm cao) | K có cơ sở | K tốt hơn "nhỏ nhất" | đặc tả công thức; **phạt diện tích**; tách chất lượng SAM (prompt chuyên gia) khỏi end-to-end | **GPT đúng** — rủi ro K chọn mask to có thật (Hydro: point ra cả sợi, V0) | đặc tả + phạt diện tích chọn trên DEV20 |
| 12 | `mask_unreliable` | log để hiệu chỉnh | ngưỡng hợp lý, Andy chốt | là **cảnh báo theo luật**, không phải độ tin; báo từng lý do; lỗi thật lớn có thể > 50 % | Đúng cả 3; GPT chính xác nhất | 3 cờ riêng (`too_large`, `disconnected`, `outside_cable`) + log; đo precision / recall cờ trên Hydro |
| 13 | OBB khi mask hỏng | — | point + OBB thô | phân biệt `proposal_point` / `prompt_box` / `mask_obb` / `fallback_obb` (cờ `not_grounded`) | **Đúng**, thiếu trong v0.1 | thêm trường đầu ra |
| 14 | P3: gom cụm ≠ khám phá lớp; PR-N4 | cổng 0,5 hợp lý | PR-N4 dài, buộc "normal" | silhouette không đo nghiệp vụ; cụm có thể theo lượt / ánh sáng; **PR-N4 tiền giả định "cùng nhóm"** → hỏi trung tính; cổng 0,5 không có cơ sở | GPT đúng về tiền giả định prompt; cổng 0,5: 2 / 3 thấy được — vẫn là số tự đặt | viết lại PR-N4 trung tính + ngắn; P3 chỉ "gợi ý cho người duyệt"; cổng 0,5 → Andy chốt hoặc bỏ |
| 15 | "Chỉ Qwen + SAM 3" vs kNN / clustering | — | — | ghi rõ: Qwen + SAM 3 là **model**; kNN / hình học / clustering là thuật toán phụ | **Đúng** — EXP-021–024 đã dùng kNN dưới #634, Andy duyệt chạy (V0) | ghi câu làm rõ; Andy xác nhận |
| 16 | Licence + GPU | rà SAM License | cổng cứng | **bảng artefact / version / hash / licence / thương mại / bàn giao** trước khi dùng dữ liệu khách; log VRAM / thời gian | Đúng; dự án đã có cổng `model_licences` (V0) nhưng chưa có bảng bàn giao khách | bảng licence trong FID; log GPU trong mọi EXP |
| 17 | Lịch sử `hold` | — | — | `hold` đã bị dùng chưa; "một lần" là mở dữ liệu hay chạy | **V0: chưa EXP nào chấm `hold`**; chưa kiểm: ảnh `hold` (phép chia v4) có xuất hiện trong hình báo cáo cũ (phép chia v2, RPT-012 good_suspects) mà Andy đã xem không | ghi lịch sử; định nghĩa "một lần" = một lần chạy chấm, sửa bug được chạy lại nhưng phải ghi |

**Nhận định chung (Claude):** GPT **chặt nhất và phần lớn đúng** (11 / 17 điểm là thiếu đặc tả thật của v0.1); 2 mối lo của GPT không xảy ra (#10 DEV20, #4 phần đếm cấu hình đã có). Grok đúng hướng nhưng nông, bỏ sót việc FID đã có ghi số cấu hình. Pilot khen nhiều, đóng góp chính #1 và #5, nói quá ở #6. **Không AI nào phát hiện lỗi hướng đi** — cả 3 giữ khung P0 → P1 → P2 → P3 → V; khác biệt là mức đặc tả.

## 3. Kết luận + việc (**chờ Andy**)
- Claude đã sửa FID-012 → v0.2 theo 5 điểm **trước khi Andy quyết** (CA-022). Andy chọn cho từng điểm: **giữ / bỏ**, hoặc lùi FID về v0.1.
- Đề xuất của Claude sau khi đánh giá: giữ #3, #4, #5; #1 tuỳ công khoanh của Andy; **#2 sửa lại** (bỏ cổng cứng Δ ≤ 0,05, thay bằng báo cáo 4 chỉ số để Andy quyết); thêm ghi chú #7 vào EXP-028.

## 4. Không nhận — vì sao
- #2 phần "Δ nhỏ ⇒ nhiễm": không đủ lập luận (xem bảng).
- #7 "bằng chứng mạnh nhất": nói quá.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-17 | Andy #733: thêm **Grok + GPT** (nguyên văn) → §2b ma trận 17 vấn đề × 3 nguồn + kiểm V0 (DEV20 ∩ gold = 0; chưa EXP nào chấm `hold`); phán quyết 3 nguồn; **chưa sửa FID** |
| v0.2 | 2026-10-17 | Andy #732 / **CA-022**: về **DRAFT**; bỏ cột "Nhận"; thêm đánh giá thật từng ý (đúng / chưa chắc / tự đặt), #2 chỉ đúng một nửa, #7 nói quá; quyết định để Andy |
| v1.0 (rút) | 2026-10-17 | Andy #731: Claude tự ghi APPROVED + nhận 5 sửa → sai quy trình (CA-022) |
