# LVL-CONS-037 — Phản biện kế hoạch chạy lại EXP-041 (đường đi ảnh, khoá chặn, gold) — tìm nguyên nhân thật vì sao Qwen + SAM 3 thất bại ở EXP-040
ID: LVL-CONS-037 | Version: v0.5 | Status: DRAFT | Date: 2026-10-20
Liên quan: [LVL-EXP-041](../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) v0.1 → v0.2 · [LVL-RPT-021](../reports/LVL-RPT-021_20261020_VI_SAO_QWEN_SAM3_GHEP_KHONG_DETECT/README.md) v0.3 · EXP-040 · Andy #1252 / #1253
Nguồn được hỏi: (Andy gửi) **Pilot** — nguyên văn `LVL-CONS-037/pilot.md` (chép từ `Andy_Note/Pilot.md` 2026-10-20 20:16, sha256 trùng; không sửa). Grok / GPT: chưa có

## 1. Câu hỏi
Andy gửi Pilot bản README EXP-041 v0.1 (kế hoạch chạy lại) để phản biện; không có tệp request riêng (Andy tự gửi).

## 2. Bảng đối chiếu (Claude kiểm — V0 = đọc / đếm từ tệp kho)
| # | Ai nói | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| 1 | Pilot | Bảng đường đi ảnh §4 là phần giá trị nhất | — | Ghi nhận | — |
| 2 | Pilot | K5 bắt buộc (×2 thiết kế → ×1,6 thực do `max_pixels`) | V0 RPT-021 §3 (`resized_wh` 576 × 1728) | Nhận (đã có) | EXP-041 K5 |
| 3 | Pilot | K6 (SAM 3 thu 1008 × 1008: letterbox / crop / ép méo?) **làm trước mọi lượt GPU** | V1 config `processor_config.json` 1008 × 1008; cách thu chưa xác minh | **Nhận** | EXP-041 v0.2 §7 bước 1: K6 → K5 → K9 trước GPU |
| 4 | Pilot | Thêm **K9 kiểm xuyên suốt 5 ảnh**: ảnh → box Qwen → box sau lọc → box vào SAM → mask → hình CVAT, cùng một hình | RPT-021 §4 mới kiểm Qwen → toạ độ gốc (54 / 92 tâm trúng vết); chặng SAM → CVAT chưa kiểm | **Nhận** | EXP-041 v0.2 K9 |
| 5 | Pilot | Gold mới có ứng viên máy → ghi **`gold_assisted = true`** | Gold_andy 186 / 188 vết từ ứng viên (V0) — chưa có cờ này | **Nhận** | EXP-041 v0.2 K4 / Q3 |
| 6 | Pilot | Rủi ro chính: kết luận quá nhiều từ gold_andy đã lộ; `hold` → gold mới chấm một lần là đúng | Khớp R16 | Nhận (đã có) | EXP-041 §5 |
| 7 | Pilot | GP5 P ≥ 0,5, R ≥ 0,3 hợp lý (Stage 1 = gợi ý vùng) | — | Nhận (đề xuất giữ) | EXP-041 Q4 |
| 8 | Pilot | Không phải split / leak (kết quả quá xấu, không giống leak); không phải cỡ lô | Khớp V0 (0 đơn vị chung giữa các vai trò) | Nhận | — |
| 9 | Pilot | **"Point → SAM là nghi phạm số 1"** (box 0,42–0,47 vs point 0,27–0,31) | **SAI cho EXP-040**: EXP-040 dùng **box → SAM** (code `exp040.cold_sam`: `{"type": "box"}`); số 0,42 / 0,27 là Hydro EXP-025 | **Không** | §4 |
| 10 | Pilot | "12 / 16 mask = cả cáp" (RPT-020) | Số của RPT-020 lô **b001 Hydro** (nháp đọc dự đoán lưu EXP-008 — CA-035), không phải EXP-040 (95–100 % nguyên khung, V0 `cold_score.json`) | **Không** (nhầm lần chạy) | §4 |
| 11 | Pilot | "ACCEPT = 0, DELETE = 15" | Không khớp EXP-040: task 35 pull = draft_accepted 18 · draft_edited 12 · xoá 90 · human_new 27 (V0) | **Không** | §4 |
| 12 | Pilot | Tỉ lệ nguyên nhân: prompt / lớp Hydro 30 % · point → SAM 30 % · Qwen theo lớp 20 % · resize / crop 15 % · leak 5 % | Ước đoán (V3, không số đo). Số đo được: chỉ đổi cắt / phóng → box cục bộ 4 → 92 (RPT-021 §3); lớp Hydro: 12 / 54 box trúng vết đúng lớp (vấn đề **gán tên**, không phải **tìm vùng**) | Một phần (lớp Hydro: nhận như giả thuyết; tỉ lệ: không dùng) | EXP-041 GP1 (tìm vùng không lớp) đo tách được |

## 2b. Vòng 2 — Pilot phản biện FID-008 v1.2 (nguyên văn `LVL-CONS-037/pilot_r2.md`, chép từ `Andy_Note/Pilot.md` 20:27, sha256 `a2b22f56…`)
**Kết luận Pilot:** "APPROVE TO CODE" — điều kiện: code đúng thứ tự Q16; Andy chốt Q11–Q14 trước.
| # | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| r2-1 | Tách `gold_dev` / `gold_final`; `CONFIG_LOCKED` trước khi chấm hold; K5 / K6 / K9 là cổng; nháp `_region` | Khớp FID v1.2 §3.10 | Ghi nhận | — |
| r2-2 | Thứ tự code g → a → b → K5 → K6 → c → K9 → d → f, không đảo | Trùng Q16 | Nhận (đã có) | FID Q16 |
| r2-3 | Q14: 50 ảnh → KTC rộng; nên 60–80 ảnh; ưu tiên tăng gold hơn tăng số EXP | V0: `hold` 265 A / 159 G — đủ | **Nhận như lựa chọn** (Andy chọn theo giờ công) | FID Q14 (i) / (ii) |
| r2-4 | GP5 phải ghi là "pilot threshold", không phải tiêu chuẩn sản phẩm | FID chưa ghi | **Nhận** | FID §3.10d `gate.kind = pilot_threshold` |
| r2-5 | `gold_assisted = true` bắt buộc | Đã có ở §3.10f nhưng chưa ghi "bắt buộc" | **Nhận** | FID §3.10f, P22 |
| r2-6 | Câu D "SAM fail vì point / cả khung?" | EXP-040 dùng **box** (CONS-037 ý 9) — đúng câu là "SAM chạy cả khung?" | Sửa cách hiểu | — |
| r2-7 | Điểm 10 / 10 kiến trúc / dữ liệu / chống rò | Đánh giá chủ quan; bỏ sót 4 điểm Claude tự kiểm (dưới) | Không dùng làm bằng chứng | — |
**Claude tự kiểm thêm (Pilot không nêu):** (1) `hold` đang dành cho FID-011 bước D / FID-012 pha V → **Q17** · (2) `CONFIG_LOCKED` chưa có quy cách → §3.10a · (3) K6 chưa có tiêu chí → **P24** · (4) nhãn `vung_nghi` đụng FID-006 §3.3 → ghi "bổ sung, không đổi luật".

## 2c. GPT + Grok — phân tích RPT-020 (lô b001 Hydro), **không** phải phản biện FID-008 v1.2 / EXP-041
Nguyên văn: `LVL-CONS-037/gpt_rpt020.md` (GPT bản 161 dòng, đúng nội dung RPT-020 — đã kiểm). **Grok bản RPT-020 (133 dòng, 20:34) KHÔNG còn nguyên văn:** Andy thay tệp lúc 20:37 trước khi Claude chép → tệp chép được là bản phản biện v1.2 (đổi tên `grok_r2_fid008.md`, §2d); bản 133 dòng chưa từng commit → các dòng Grok ở bảng dưới (c1, c8, c9) chỉ còn là **tóm tắt của Claude** (CA-038). Cả hai đọc [RPT-020](../reports/LVL-RPT-020_20261019_FID008_PIPELINE_STAGE1_CVAT/README.md) v0.1; số dẫn **đúng** với RPT-020 §0 / §3.2–§3.3 (V0: 16 nháp, 0 ACCEPT, xoá 15 / sửa 1, 12 / 16 mask cả cáp, 0 / 17 khung welded, ~35 s / khung, p10c 0 / 1 / 2 / 1, khung 354 / 606). Cả hai **không biết CA-035** (lần chạy đó không gọi model) nên vẫn viết "đường nối ĐẠT"; cả hai coi point → box là sửa hàng đầu — EXP-040 đã dùng box mà box Qwen vẫn cả cáp (RPT-021).
| # | Ai | Ý kiến (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|---|
| c1 | GPT + Grok | Nguyên nhân chính: point → SAM 3 tô cả cáp; 2B thay 4B; lô toàn âm; thiếu lọc mask cả cáp; lỗi `inject_errors` | Đúng cho RPT-020 (đã ghi ở RPT-020 §5 / CT-038 / CT-046); đổi box chưa đủ (EXP-040) | Ghi nhận | — |
| c2 | GPT | Precision 0 trên lô toàn âm ≠ recall 0 | Đúng (RPT-020 §3.3) | Ghi nhận | — |
| c3 | GPT | **Không âm thầm dùng model dự phòng chưa kiểm định** khi thiếu dự đoán (4B → 2B) | Chưa có luật trong FID | **Nhận** | FID-008 v1.2 §3.10b · P25 |
| c4 | GPT | Tách định vị / phân loại: chấm **5 tầng** tìm vùng → box → mask → lớp → được chấp nhận | GP4 mới có 2 thước | **Nhận** | FID-008 v1.2 §3.10d phễu 5 tầng · P25 |
| c5 | GPT | Ngưỡng hình học **theo lớp** (không một ngưỡng chung) | Nguồn `_region` không có lớp → chỉ dùng ngưỡng "cả cáp" 90 % | Chờ (khi nháp có lớp) | — |
| c6 | GPT | Phép thử 4 nhánh A–D trên Hydro welded (2B point / 2B box / 4B box / box + lọc) | Ngoài trọng tâm LineVue; EXP-041 Phần A so 4 cách trên LineVue | Không (bây giờ) | — |
| c7 | GPT | Không train Stage 2 từ nháp bị xoá; chỉ nhãn đã duyệt | Pipeline đã vậy; EXP-040 ô 12 đã dừng (Andy #1239) | Ghi nhận | — |
| c8 | Grok | Lọc box / mask cạnh ≥ 70–80 % ảnh | FID dùng ≥ 90 % chiều dài dải cáp (đo cả cáp, không phải cả ảnh) | Không đổi ngưỡng | — |
| c9 | GPT + Grok | Lô đo phải có cả dương / âm (theo chuyên gia) | LineVue không có nhãn chuyên gia → dùng gold_final (Andy) + lô M / D | Nhận ý, đổi cách | EXP-041 Q5 |

## 2d. Grok vòng 2 — phản biện FID-008 v1.2 (nguyên văn `LVL-CONS-037/grok_r2_fid008.md`, `Andy_Note/GROK.md` 20:37, hash trùng)
**Kết luận Grok:** "Nên duyệt v1.2 để code sau khi Andy chốt Q11–Q17"; khuyến nghị Q11–Q17 **trùng** đề xuất Claude.
| # | Ý kiến | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| d1 | Mask cáp S0 hỏng → `blocked` hoặc dự phòng `crop = none` + `prep.degraded = true` + báo cáo | FID chưa có; V0 13 / 1.454 ảnh có cờ (`cable_map_full` 3, `cable_map_missing` 10) | **Nhận** | FID §3.10b · P18 |
| d2 | Bộ audit cố định thêm 1 ảnh vết sát mép ô cắt + 1 ảnh nhiều vết | Đúng (ca sát mép dễ lệch toạ độ) | **Nhận** | FID §3.10e |
| d3 | GP5 có thể chặn hết nháp với vết rất nhỏ → nêu kỳ vọng | Đúng thiết kế, cần ghi | **Nhận** | FID §3.10d |
| d4 | `pull` chặn `vung_nghi` cần liệt kê ảnh | FID đã ghi "ghi rõ ảnh nào" | Đã có | — |
| d5 | Q11–Q17: ngoại lệ v4 · chấp nhận `vung_nghi` · 0,5 / 0,3 pilot · ưu tiên 60–80 ảnh · huỷ + xoá khi Andy xác nhận · giữ Q16 · Q17 (a) | Trùng đề xuất | Ghi nhận | — |

## 2e. GPT vòng 2 — phản biện FID-008 v1.2 (nguyên văn `LVL-CONS-037/gpt_r2_fid008.md`, `Andy_Note/GPT.md` 20:37:20, hash trùng) — **đã đưa vào** (Andy #1266 "ok"): e1 → EXP-041 v0.3 thang A0–A4 · e2 / e4 / e5 / e6 / e8 / e10 → FID-008 v1.2 §3.10 + P26 / P27 + Q18 · e7 → EXP-041 T4
**Kết luận GPT:** kiến trúc §3.10 **chấp thuận có điều kiện**; code kiểm chuẩn bị ảnh / hash / quy đổi toạ độ **được làm**; chạy GPU EXP-041 chính thức **chờ** (vai trò dữ liệu, cấu hình đối chứng, cổng); dùng `hold` làm `gold_final` **chưa** khi Q17 mở; không dùng EXP-041 để tuyên bố deploy. Đề xuất §3.11 (12 điều kiện P0 / P1 / P2).
| # | Ý kiến | Claude kiểm chứng | Đề xuất |
|---|---|---|---|
| e1 (P0.1) | Thay một yếu tố mỗi bước để biết cải thiện từ đâu: baseline EXP-040 → chuẩn bị ảnh → tìm vùng → SAM 3 theo ô | EXP-041 Phần A có 4 cách nhưng chưa xếp "mỗi bước đổi 1 yếu tố" | **Nhận** — EXP-041 Phần A thành **thang A0–A4**: A0 EXP-040 nguyên khung (dự đoán lưu) · A1 EXP-040 cắt / phóng (lưu) · A2 = A1 + câu hỏi mở (GP1) · A3 = A2 + cắt theo mask cáp + chia ô + độ phóng thật (GP2) · A4 = A3 + SAM 3 trên ô |
| e2 (P0.2) | Ảnh `hold` đã dùng để chọn cấu hình thì không còn là đánh giá cuối; `CONFIG_LOCKED` không làm dữ liệu đã xem thành độc lập | Đúng; FID chưa ghi "mọi lượt model trên ảnh `gold_final` trước khoá = tiếp xúc" | **Nhận** — luật: lượt chạy trên ảnh `gold_final` chỉ hợp lệ sau `CONFIG_LOCKED`; lượt trước đó đánh dấu ảnh **exposed** → loại khỏi `gold_final`; S0 mask cáp trên `gold_final` chỉ là bước chuẩn bị cố định (không chọn cấu hình) |
| e3 (P0.3) | Audit 5 ảnh = cổng kỹ thuật, không phải bằng chứng chất lượng | Đã ghi (§3.10e sửa theo d2) | Đã có |
| e4 (P0.4) | Bắt buộc ghi mẫu số (ảnh / ảnh lỗi / ảnh âm, vết theo lớp + đơn vị, box thô / lọc / sau NMS / không đọc được, luật ghép 1-1); "tâm trong vết" chỉ là phụ; **đo cả box đúng bị bộ lọc ≥ 90 % loại bỏ** (vết dài) | Phần lớn có; **chưa có** đo box đúng bị lọc mất | **Nhận** — thêm "box bị lọc chạm vết gold" vào báo cáo |
| e5 (P1.2) | GP5 chốt **trước** khi xem số; báo số đơn vị + KTC; KTC vắt qua ngưỡng → **INCONCLUSIVE** (không tự đạt) | FID chưa có luật KTC | **Nhận** — cổng 3 kết quả: PASS (KTC dưới ≥ ngưỡng) / FAIL (KTC trên < ngưỡng) / INCONCLUSIVE; INCONCLUSIVE xử lý như FAIL cho `push` nháp |
| e6 (P1.3) | `gold_assisted` = minh bạch, không bảo đảm độc lập; ghi người duyệt có thấy đề xuất không, nguồn / phiên bản nào; tham chiếu không phụ thuộc dự đoán đang được chấm | Đúng; nếu ứng viên `gold_final` gồm chính cấu hình đang chấm → vòng tròn | **Nhận** — `gold_final` ghi nguồn + phiên bản ứng viên hiển thị; **câu hỏi mới Q18**: có loại cấu hình đang chấm khỏi ứng viên `gold_final` không |
| e7 (P1.4) | Đo công: thời gian ảnh dương / âm riêng, thao tác, đổi lớp, vẽ lại, chất lượng nhãn cuối, theo lớp | EXP-041 T4 có lô M / D, chưa tách dương / âm | **Nhận** — EXP-041 T4 |
| e8 (P2.1) | Ô cắt truy về ảnh gốc + hash + `prep` + lượt chạy; box bị NMS gộp giữ truy vết | Có `crop_of`; chưa ghi nguồn box bị gộp | **Nhận** — nháp ghi `merged_from` |
| e9 (P2.2) | Không coi điểm SAM 3 là xác suất đúng (0,99 mà cả cáp); Qwen không có điểm → null | Đã có (`score_kind`, §3.10c bước 5) | Đã có |
| e10 (P2.3) | `cancelled` / `failed` / `blocked` / `completed` phân biệt; huỷ không xoá log; `CONFIG_LOCKED` ≠ đạt | `cancel` đã ghi dòng `cancelled`; chưa nói rõ giữ log + tách trạng thái trong `status` | **Nhận** — ghi rõ ở §3.10g |
| e11 | Thêm §3.11 riêng (12 điều kiện) | Trùng phần lớn §3.10 sau khi nhận e1–e10 | Không thêm mục mới — gộp vào §3.10 + P26 / P27 (tránh 2 chỗ nói cùng một luật) |

## 2f. Grok vòng 3 — cross-check cuối FID-008 v1.2 (nguyên văn `LVL-CONS-037/grok_r3_cross_check.md`, `Andy_Note/GROK.md` 20:51:56, hash trùng, giờ sửa kiểm trước + sau khi chép — luật CA-038)
**Kết luận Grok:** kiến trúc **APPROVE có điều kiện** · §3.10 + P17–P27 **APPROVE TO CODE** sau khi duyệt · EXP-041 GPU **HOLD** tới khi giải quyết cổng dữ liệu · chưa đủ bằng chứng tuyên bố chất lượng model · không cần đổi FID-002. 8 phản biện vòng trước: đạt / đạt có điều kiện.
| # | Ý kiến | Claude kiểm chứng (V0 văn bản FID trước khi sửa) | Nhận? | Đưa vào |
|---|---|---|---|---|
| f1 (P0-A) | `gold_final` chấm "một lần mỗi cấu hình" rồi cho `CONFIG_LOCKED` mới → thành tập chọn model | Đúng: dòng 130 + 133 cho đổi cấu hình sau khi chấm `gold_final` | **Nhận** | §3.10a: chọn trên `gold_dev`; `gold_final` chấm 1 cấu hình đã chọn trước; quay lại → `GOLD_DOWNGRADED` · P28 |
| f2 (P0-B) | Ô 16 `keep` dùng `gold_final` cho chọn model → mất vai trò final | Đúng: dòng 130 ghi `keep` (ô 16) dùng `gold_final` | **Nhận** | §3.10a: `keep_candidate` (gold_dev) / `final_evaluate` (gold_final) · P28 |
| f3 (P1-C) | Phễu 5 tầng chưa tích luỹ; E10 không phải tập con | Đúng: dòng 151 chưa định nghĩa tập | **Nhận** | §3.10d phễu tích luỹ + E10 độc lập · P28 |
| f4 (P1-D) | P21 ghi "5 hình" ≠ §3.10e "5–7 ảnh" | Đúng: dòng 185 | **Nhận** | P21 sửa |
| f5 | Q17 (a) + kiểm lịch sử tiếp xúc; Q18 không + kiểm nguồn khác có liên quan cấu hình | Bổ sung hợp lý | **Nhận** | Q17 / Q18 |

## 3. Kết luận + việc
- **EXP-041 v0.2:** thêm K9 · thứ tự trước GPU K6 → K5 → K9 · cờ `gold_assisted` (K4 / Q3).
- Không đổi hướng kế hoạch (Pilot duyệt hướng).

## 4. Không nhận — vì sao
- Ý 9–11: dùng số của Hydro (EXP-025) / RPT-020 b001 cho EXP-040 — khác lần chạy, khác cách nhắc SAM (EXP-040 dùng box).
- Ý 12: tỉ lệ phần trăm không có đo; giữ cách đo tách nguyên nhân bằng thí nghiệm (EXP-041 Phần A so 4 cách cùng thước).

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.5 | 2026-10-20 | §2f Grok r3 cross-check cuối (5 ý, nhận cả 5 → FID-008 v1.2 P28 …) · §2e ghi đã đưa vào (Andy #1266 / #1269) |
| v0.4 | 2026-10-20 | §2c ghi chú Grok RPT-020 mất nguyên văn (CA-038) · §2d Grok r2 phản biện v1.2 (nhận d1–d3 → FID) · §2e GPT r2 phản biện v1.2 (11 ý, đề xuất nhận e1, e2, e4–e8, e10 — **chờ Andy**) · đổi tên `grok_rpt020.md` → `grok_r2_fid008.md`, thêm `gpt_r2_fid008.md` (Andy #1264 "ok") |
| v0.3 | 2026-10-20 | §2c GPT + Grok (phân tích RPT-020, không phải v1.2): 9 ý, nhận c3 (không tự đổi model) + c4 (phễu 5 tầng) → FID-008 v1.2 P25 (Andy #1262 "ok") |
| v0.2 | 2026-10-20 | §2b vòng 2: Pilot phản biện FID-008 v1.2 ("approve to code"), 7 ý + 4 điểm Claude tự kiểm → FID-008 v1.2 sửa (Andy #1258 "ok") |
| v0.1 | 2026-10-20 | Lưu nguyên văn Pilot + đối chiếu 12 ý (Andy #1252 / #1253) |
