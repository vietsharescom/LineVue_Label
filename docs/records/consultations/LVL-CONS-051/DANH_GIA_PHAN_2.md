# LVL-CONS-051 — Đánh giá chi tiết trả lời Phần 2 (phương án Claude đề xuất) — từng AI, từng ý
Ngày: 2026-10-28 · Người đánh giá: Claude · Yêu cầu: Andy #2122–#2125 ("xem chi tiết từng ý kiến, từng đánh giá, báo cáo riêng")
Câu hỏi đã gửi: `runs/LVL-CONS-051/phan_2.docx` (v0.8) — E9.1 so sánh A / B / C · E9.2 lưu đồ · E9.3 thí nghiệm phân xử · E9.4 có phá đề bài không.
Bản trả lời nguyên văn: [pilot_phan2_v08.md](pilot_phan2_v08.md) · [grok_phan2_v08.md](grok_phan2_v08.md) · [gpt_phan2_v08.md](gpt_phan2_v08.md).
Ký hiệu: **A** = phương án hiện nay (khung James, Stage 0 = RF-DETR train trên LineVue, 1 lớp, ô dải cáp) · **B** = ghép B1–B4 · **C** = lựa chọn Claude (khung James + B2 model nền + B4 hai tầng nhãn). Cột "Claude kiểm" ghi mức V0–V3. Cột "Nhận" = ✅ nhận · ⚠️ nhận một phần · ❌ không nhận.

**Lỗi câu hỏi của Claude (ảnh hưởng cả 3 bài):** Phần 2 tóm tắt Stage 0 hiện tại là "zero-shot / nguồn nháp (RF-DETR …)" → dễ hiểu A = zero-shot. Thực tế A **đã** dùng RF-DETR đã train. Khác biệt thật A ↔ C = **RF-DETR LineVue 1 lớp** ↔ **model nền pretrain Hydro (+ dữ liệu ngoài), 7 lớp + `other`**. Sửa ở phần gửi sau.

---

## 1. Pilot — xếp hạng 3 / 3
**Tóm tắt:** chọn **C\*** = khung 3 slide + B2 làm nguồn nháp chính + B4 nhẹ (chỉ tag cấp ảnh) + giữ luật keep / reject của B1. Ngắn, dứt khoát, nhưng lập luận dựa trên số đã cho, **không có nguồn** (chỉ còn mã trích dẫn hỏng `turn13search18`).

| # | Ý kiến Pilot (rút gọn) | Claude kiểm | Nhận |
|---|---|---|---|
| P-1 | Chọn C\*, không chọn A, không chọn B ghép tất | lý do "nguồn mạnh nhất là detector đã train, không phải zero-shot" đúng số V0; nhưng Pilot coi A = "Stage 0 xoay quanh zero-shot" — **sai** (A đã là RF-DETR) | ⚠️ |
| P-2 | Chấm điểm: A tiết kiệm giờ 5 / 10, C\* 8,5 / 10; A đúng slide 10 / 10, C\* 10 / 10 | điểm tự đặt, không có đo (V3); "C\* đúng slide 1 = 10 / 10" lạc quan — 2 AI khác thấy rủi ro lệch slide | ❌ (chỉ tham khảo) |
| P-3 | Không chọn B vì đổi quá nhiều biến — không biết tốt lên do đâu; 1 người + 1 GPU = over-engineering | đúng nguyên tắc "đổi một yếu tố mỗi lần" của dự án | ✅ |
| P-4 | **Claude sai #1: đánh giá thấp vai trò zero-shot** — slide 1 ghi rõ VLM → gate; nếu trình bày "zero-shot vai phụ" khách sẽ hỏi slide 1 để làm gì | đúng — khớp all.jpg (V0); 3 / 3 AI cùng ý | ✅ |
| P-5 | **Claude sai #2: B4 chưa nên làm đủ**; chỉ tag cấp ảnh cho discolouration / corrosion-suspect / dirty-surface | hợp lý (3 lớp gần như không có dữ liệu — V0); "dirty-surface" trái QĐ 164 (đã bỏ lớp bẩn) | ⚠️ |
| P-6 | Lưu đồ C\*: zero-shot → gold eval → PASS / FAIL → model pool (Hydro + ngoài) → foundation model → Stage 0 draft → CVAT → Stage 1 → đủ nhãn? → Stage 2 → keep / reject → production | model nền đặt ở Stage 0 ✅ khớp lựa chọn; nhưng **thứ tự lạ**: mọi lớp đi qua zero-shot gate rồi mới tới model nền — không nói lớp đã có dữ liệu có bỏ qua zero-shot không | ⚠️ |
| P-7 | Khác hiện tại: bỏ ảnh mẫu bắt buộc (gọi tên ảnh mẫu kém 0,83 < 0,97) | đúng V0 | ✅ |
| P-8 | Thí nghiệm E9.3: 12 ảnh, 6 → A, 6 → C\*; KPI phút / ảnh, box chấp nhận / sửa, vết bỏ sót; thắng: giờ −20 % và bỏ sót tăng ≤ 10 %; 1–2 giờ | **ảnh khác nhau giữa hai nhánh → độ khó khác nhau, không so được**; 6 ảnh / nhánh quá ít; luật thắng hợp lý | ⚠️ (nhận KPI + luật, không nhận thiết kế) |
| P-9 | E9.4 không phá đề bài nếu trình bày: "Zero-shot evaluation gate for every new class" · "khi đủ nhãn, model riêng thành nguồn nháp chính" | câu trình bày dùng được; nhưng "khi đủ nhãn" = đúng lưu đồ James (A), không phải C (model nền **từ đầu**) — Pilot vô tình mô tả A | ⚠️ |
| P-10 | Kết luận: hướng Claude không sai; đừng làm yếu zero-shot; đừng làm đủ B4; phân xử bằng giờ công, không F1 | đúng, 3 / 3 cùng ý | ✅ |

**Nhận xét chung:** đúng hướng, ý ngắn gọn dễ dùng (P-4, P-10); yếu ở bằng chứng (0 nguồn), thiết kế thí nghiệm và hiểu sai A.

---

## 2. Grok — xếp hạng 2 / 3
**Tóm tắt:** chọn **C**; điểm mới đáng giá nhất: **Stage 0 có hai nguồn nháp song song (zero-shot + model nền), chọn nguồn tốt hơn theo luật thắng ghi trước** — giải được mâu thuẫn "zero-shot vai phụ". Lỗi: chấm trên **gold khoá**, hai luật thắng khác nhau, vài số không đúng.

| # | Ý kiến Grok (rút gọn) | Claude kiểm | Nhận |
|---|---|---|---|
| G-1 | Chọn C; bảng so A / B / C theo 5 tiêu chí (chữ, không điểm số) | hợp lý; nhưng ô "A — giờ người cao (zero-shot yếu → người sửa nhiều)" hiểu sai A (A = RF-DETR) | ⚠️ |
| G-2 | Điểm mạnh C: B2 dùng thành phần mạnh nhất đã đo; B4 hợp vết lan toả; giữ zero-shot cold start | đúng hướng; "B4 — quan sát V0 từ mold / deposit" là suy luận (V2) | ✅ |
| G-3 | **Chỗ sai của Claude:** (a) B2 giả định pretrain Hydro → fine-tune tốt ngay — V3, chưa đo trên LineVue thực địa · (b) B4 tăng phức tạp, 1 người gán dễ không nhất quán · (c) **chưa có luật "khi nào zero-shot được thắng model nền"** → model nền thành mặc định | cả 3 ý đúng; (c) là ý mới, chỉ Grok nêu | ✅ |
| G-4 | Thí nghiệm (E9.1 mục 3): zero-shot vs model nền trên 30–50 ảnh gold; thắng nếu ΔR ≥ +0,08 và P không giảm | khác luật ở E9.3 (giờ −25 %) → **tự mâu thuẫn**; so "zero-shot vs model nền" là so sai cặp (A không phải zero-shot) | ❌ |
| G-5 | Lưu đồ: Stage 0 = hai hộp song song (zero-shot chỉ lớp mới / cổng · model nền pretrain Hydro) → chọn nguồn tốt hơn → mask + OBB + tên danh sách cố định → CVAT → Stage 1 hai tầng nhãn → đủ nhãn? → Stage 2 giữ khi tốt hơn trên gold khoá (≤ 3 lần đọc) | **lưu đồ tốt nhất 3 bài** về tuân thủ slide 1; khớp lựa chọn C | ✅ |
| G-6 | B4 gồm corrosion / discolouration / **surface_dirt** | `surface_dirt` đã bỏ (QĐ 164 — Grok không được báo trong Phần 2) | ⚠️ |
| G-7 | Bằng chứng B4: "mold / deposit chiếm **31–50 %** box" | V0: (269 + 130) / 1.436 = **28 %** → số sai | ❌ |
| G-8 | Thí nghiệm E9.3: 40–50 ảnh, chia 2 phần; A zero-shot vs C model nền; thước giờ / ảnh, **R@10 / P trên gold khoá**, % ACCEPT / EDIT / DELETE; thắng: giờ −25 % và R@10 giảm ≤ 0,03; 1,5–2 ngày người | **đọc gold khoá để chọn phương án = sai nguyên tắc dự án**; chia 2 phần ảnh khác nhau (như Pilot); thước ACCEPT / EDIT / DELETE tốt | ⚠️ (nhận thước, không nhận dữ liệu chấm) |
| G-9 | E9.4: có rủi ro bị coi lệch slide 1; câu trình bày: "Stage 0 vẫn bắt đầu bằng zero-shot … hệ thống so sánh zero-shot với model nền trên gold và chọn nguồn tốt hơn … zero-shot không bị bỏ, chỉ không còn là nguồn duy nhất" | câu trình bày **dùng được nguyên văn** cho báo cáo James; trung thực về rủi ro | ✅ |
| G-10 | Giảm rủi ro: chạy E9.3 trước, đưa số vào báo cáo; điều kiện chọn C = chạy phân xử trước khi khoá | đúng | ✅ |

**Nhận xét chung:** ý kiến kiến trúc tốt (G-3c, G-5, G-9); thí nghiệm có lỗi phương pháp (gold khoá, hai luật thắng), một số sai.

---

## 3. GPT — xếp hạng 1 / 3
**Tóm tắt:** chọn **C có điều kiện**; chấm A 20 / 25 · B 13 / 25 · C 19 / 25 (A nhỉnh hơn về an toàn, C hơn về tiềm năng). Phân tích kỹ nhất: phân biệt phép đo, nhánh dự phòng, thứ tự thử B2 → B4 → B3 → B1, thí nghiệm có chống thiên lệch, bảng kiểm tuân thủ từng slide, 3 câu hỏi khách cho B4.

| # | Ý kiến GPT (rút gọn) | Claude kiểm | Nhận |
|---|---|---|---|
| T-1 | Chọn C có điều kiện; giữ zero-shot cold start; model nền chỉ cho lớp có dữ liệu **và đã qua cổng LineVue**; B4 thử giới hạn; hoãn B1 toàn diện + B3 tự động | đúng nguyên tắc dự án; khớp ý 2 AI khác | ✅ |
| T-2 | **F1 Hydro 0,64–0,66 và R@10 LineVue 0,52 / P 0,60 là các phép đo khác nhau — không chứng minh model nền tốt hơn zero-shot** | đúng (V0: khác bộ dữ liệu, khác thước) — điểm Claude đã dùng lỏng trong Phần 2 | ✅ |
| T-3 | Chấm 1–5: A 20 · B 13 · C 19; C "đúng đề bài 5\*" chỉ khi zero-shot thật sự chạy | trung thực (không tô C); điểm là V3 | ✅ |
| T-4 | Phản biện từng B: B1 chỉ tiếp thu từng phần ("few-shot PASS vào thẳng Stage 2" cần định nghĩa few-shot) · B2 ưu tiên thử đầu tiên · B3 hoãn tự động, thử chọn ca khó thủ công ("model không chắc ≠ ảnh giá trị nhất") · B4 thử giới hạn (vị trí / tình trạng / phạm vi là 3 câu khác nhau) | phân tích đúng, có thí nghiệm rẻ + rủi ro cho từng B | ✅ |
| T-5 | Thứ tự thử: **B2 → B4 → B3 → B1** | hợp nguyên tắc đổi một yếu tố mỗi lần | ✅ |
| T-6 | Lưu đồ: lớp mới → zero-shot → cổng; lớp có dữ liệu → **kiểm model nền đạt cổng LineVue? → có: model nền / không: nguồn đã xác nhận hoặc người tự gán** → CVAT → Stage 1 (chọn lô theo video, lớp, ca khó) → kiểm trùng → Stage 2 → so ứng viên trên gold → giữ / rollback → theo dõi chi phí gán | **có nhánh dự phòng** khi model nền không đạt — chỉ GPT có; khớp lựa chọn C | ✅ |
| T-7 | Bảng khác biệt A ↔ C theo vị trí (Stage 0, chọn nguồn, nhãn bề mặt, Stage 1, Stage 2) có cột căn cứ V0 / V3 | rõ, dùng được cho báo cáo | ✅ |
| T-8 | Làm rõ 3 khái niệm zero-shot / few-shot / model nền đã train | cần thiết — 2 AI khác lẫn A với zero-shot | ✅ |
| T-9 | Thí nghiệm E9.3: 30–50 ảnh **phân tầng** (vết dễ / khó, nhiều / ít ứng viên, video, lớp); gold + luật chấm khoá trước; **đảo thứ tự A / C giữa các nhóm tương đương**; đo cả ảnh không lỗi; "nếu A và C dùng cùng nguồn nháp ở một lớp → không tính C thắng" | **thiết kế tốt nhất**; chỉ còn thiếu nhánh vẽ tay làm đối chứng P6 | ✅ |
| T-10 | Luật thắng: trung vị giờ −20 % · không giảm recall lớp trọng yếu quá biên chốt trước · nháp sai không xoá lợi ích · báo độ bất định · ghi chi phí GPU + người; 4 nhánh quyết định (C nhanh + giữ chất lượng → C; metric tốt nhưng không nhanh → giữ A; nhanh nhưng bỏ sót → không dùng C ở lớp đó; không rõ → mở rộng có mục tiêu) | đầy đủ, có cả nhánh INCONCLUSIVE | ✅ |
| T-11 | "Dùng locked gold đúng giới hạn đã chốt" trong bước chốt kết quả | chấp nhận được nếu chỉ là lần đọc cuối (≤ 3); điều chỉnh vẫn trên dev | ⚠️ (ghi rõ: so sánh / điều chỉnh trên dev) |
| T-12 | E9.4: có thể bị coi phá đề bài nếu trình bày sai; **bảng kiểm tuân thủ từng yêu cầu slide** (đáp ứng / có điều kiện + điều kiện) | dùng được làm phụ lục báo cáo James | ✅ |
| T-13 | B4: trước khi đổi schema hỏi khách 3 câu — đếm vết hay đánh dấu tình trạng? cần ranh giới chính xác? đầu ra để train hay để chẩn đoán bảo trì? | đúng; đưa vào câu hỏi James / Kinectrics | ✅ |
| T-14 | Checklist 8 việc trước triển khai linevue_new (giữ 3 slide · chốt cổng · thử B2 · đo giờ · thử B4 riêng · hoãn B1 / B3 · bảo vệ gold khoá · xác minh licence) | dùng làm danh sách kiểm | ✅ |
| T-15 | Nguồn: CableInspect-AD NeurIPS 2024 · tài liệu RF-DETR · CVAT · COCO · bài active learning 2026 | tên nguồn hợp lý; **link mất khi dán**, Claude chưa kiểm từng link (V3) | ⚠️ |

**Nhận xét chung:** phân tích sâu, trung thực (không tô phương án Claude), thiết kế thí nghiệm dùng được gần như nguyên văn. Điểm trừ: dài; nguồn chưa kiểm được.

---

## 4. Tổng hợp
| Điểm | Pilot | Grok | GPT | Kết luận |
|---|---|---|---|---|
| Chọn | C\* | C | C có điều kiện | **3 / 3 chọn hướng C, đều có điều kiện** |
| Ghép đủ B1–B4 | không | không | không | **không** (3 / 3) |
| Zero-shot phải hiện rõ ở cold start | ✅ | ✅ (hai nguồn song song) | ✅ (bắt buộc) | **nhận** |
| B4 | tag cấp ảnh nhẹ | hai tầng đầy đủ | thử giới hạn + hỏi khách | **thử nhỏ + hỏi khách trước** |
| Model nền mặc định PASS? | — | cảnh báo | không, có nhánh dự phòng | **không**, phải qua cổng LineVue |
| Thí nghiệm phân xử | 12 ảnh 6 / 6 (yếu) | 40–50, gold khoá (sai) | 30–50 phân tầng, đảo thứ tự (tốt) | **lấy GPT + thêm nhánh vẽ tay** |
| Luật thắng giờ | −20 % | −25 % | −20 % (trung vị) | **−20 %** + không giảm recall lớp trọng yếu (V3) |
| Hiểu đúng A | ❌ | ❌ | ✅ | lỗi câu hỏi của Claude — sửa |

**Phương án chọn (đề xuất Claude, chờ Andy):** **C có điều kiện** — giữ khung James; zero-shot chạy thật ở cold start và hiện rõ trong báo cáo (câu trình bày G-9); model nền chỉ dùng khi qua cổng LineVue (T-6); thứ tự thử B2 → B4 → B3 → B1 (T-5); quyết bằng **một thí nghiệm phân xử gộp P5 + P6** (thiết kế T-9 / T-10 + nhánh vẽ tay); B4 hỏi khách 3 câu trước (T-13). Chi tiết phân tích: [LVL-DAY-20261028 §7–§8](../../daily/2026-10/LVL-DAY-20261028.md).

---

## 5. Trả lời Bổ sung 1 (đính chính số liệu LineVue) — Pilot
Câu gửi: [bo_sung_1_dinh_chinh_so_lieu.md](../../../../runs/LVL-CONS-051/bo_sung_1_dinh_chinh_so_lieu.md) — số 0,52 / 0,60 đo trên nhãn v1.5 (35 % mold + discoloration, deposit lẫn mốc, gold sót vết), A = RF-DETR LineVue 1 lớp (không phải zero-shot). Bản lưu nguyên văn: [pilot_bo_sung1.md](pilot_bo_sung1.md).
**Thay đổi lớn nhất của Pilot:** "C gần như chắc thắng A" → **"A là baseline nghiêm túc, C là giả thuyết cần chứng minh"**; chiến lược tổng thể giữ: P1 gold Hydro → P2 chuẩn hoá nhãn → P3 → P6 → rồi mới quyết A hay C.

| # | Mã | Trước (Pilot) | Sau (Pilot) | Claude kiểm | Nhận |
|---|---|---|---|---|---|
| PB-1 | E1.1 | R@10 0,52 · P 0,60 → INCONCLUSIVE, coi là bằng chứng chính | INCONCLUSIVE giữ, tin cậy giảm; 0,52 / 0,60 = **baseline lịch sử v1.5**, không còn là thước chính thức | đúng — model chưa từng chấm trên nhãn Hydro (V0) | ✅ |
| PB-2 | E9.1 | C\* (B2 + một phần B4 + khung 3 slide), A kém hấp dẫn | vẫn C\*, mức chắc thấp hơn; thực tế đang so **LineVue-specific detector vs Hydro-pretrained detector**, không phải zero-shot vs model nền → "chưa biết A hay C thắng" | đúng — đính chính quan trọng nhất | ✅ |
| PB-3 | E9.2 | model nền thay nguồn nháp chính Stage 0 | **A = baseline bắt buộc, C = đối chứng cần chứng minh**; không mặc định thay (A đã học 266 vết / 45 ảnh miền thật) | đúng — khớp nhánh dự phòng của GPT (T-6) | ✅ |
| PB-4 | E9.3 | A vs C trên 6 / 6 ảnh | **đợi VALID v2 theo chuẩn Hydro**, chấm A (v1.5) và C (Hydro-pretrain → LineVue) **trên cùng nhãn Hydro**; chấm A thước cũ / C thước mới là không công bằng | đúng; **thiếu**: A là model 1 lớp → so vị trí phải chấm **không phân lớp** cho cả hai, so tên lớp chỉ cho C | ✅ + bổ sung |
| PB-5 | E7.1 | (Pilot ghi) P1 P2 P4 P5 P6, giảm ưu tiên P3 | P1 → P2 → **P3** → P6 → P5; P3 "đo lại trên gold mới" quan trọng hơn | P1 / P2 đầu đúng; nhưng (a) phần "trước" **nhớ sai** — bài v0.8 của Pilot đã chọn P1 P2 P3 P6 P7; (b) **lẫn P3** (zero-shot Qwen / GPT) với việc đo lại A; (c) **bỏ mất P7** (slide 2 bắt buộc) | ⚠️ |
| PB-6 | E7.2 | thiếu event recall | **càng cần** event / video-level metric — VALID (15 ảnh / 3 video) và GT3 (24 ảnh / 13 video) cho kết quả khác nhau | đúng — VALID R 0,52 / P 0,59 vs GT3 R 0,45 / P 0,48 (V0) | ✅ |
| PB-7 | E8 | C | không đổi (chỉ ảnh hưởng dữ liệu / nhãn / thước, không ảnh hưởng repo) | đúng | ✅ |
| PB-8 | Không đổi | — | zero-shot chỉ cold start, model train là nguồn nháp lâu dài · E1.1 B + C · P1 / P2 đầu | đúng | ✅ |

**Nhận xét:** Pilot tiếp thu đính chính tốt, tự sửa đúng chỗ nhầm A = zero-shot, trả lời đúng yêu cầu (chỉ chỗ đổi, trước → sau → vì sao). Điểm yếu: nhớ sai câu trả lời cũ của chính mình, lẫn P3, bỏ P7; vẫn 0 nguồn ngoài (chấp nhận được — đây là câu hỏi đính chính nội bộ).
**Hệ quả kế hoạch (Claude, V3):** thí nghiệm phân xử A / C phụ thuộc **VALID v2 theo chuẩn Hydro** → chấm lại VALID (QĐ 168 / CT-105) phải **lên trước**: P1 + P2 (luật Hydro + chấm lại VALID + 8 vết sót) → P3 (zero-shot, chấm trên VALID v2) → thí nghiệm phân xử vẽ tay / A / C (vị trí không phân lớp) → P7. Chờ Andy duyệt.

---

## 6. Trả lời Bổ sung 1 — Grok
Bản lưu nguyên văn: [grok_bo_sung1.md](grok_bo_sung1.md) (GROK.md từ dòng 120). Ngắn, đúng yêu cầu (chỉ chỗ đổi, trước → sau → vì sao; câu không nêu = không đổi).
**Thay đổi lớn nhất của Grok:** rút lại kết luận "PASS" ở E1.1; **P1 + P2 thành điều kiện tiên quyết cứng** trước mọi quyết định giữ / thay nguồn nháp Stage 0.

| # | Mã | Trước (Grok) | Sau (Grok) | Claude kiểm | Nhận |
|---|---|---|---|---|---|
| GB-1 | E1.1 | 0,52 / 0,60 → **PASS** ngưỡng (R ≥ 0,40, P ≥ 0,50) | số chỉ là thước v1.5; **chưa xếp được PASS / FAIL** trên chuẩn mới; ngưỡng giữ, kết luận chờ P2 | đúng — tự sửa lỗi lớn nhất của Grok ở Phần 1 | ✅ |
| GB-2 | E9.0 | RF-DETR 0,52 = bằng chứng nguồn nháp đã khá | Stage 0 hiện tại **đã là RF-DETR** (1 lớp, v1.5); chỗ chưa đạt slide 1 **không phải "zero-shot yếu"** mà là **chưa có cổng zero-shot chính thức + chưa đo nguồn nháp trên chuẩn Hydro** | đúng, diễn đạt rõ nhất 2 AI | ✅ |
| GB-3 | E9.1 | A vs C = "zero-shot yếu vs model nền Hydro" | A = RF-DETR LineVue 1 lớp v1.5 · C = model nền Hydro 7 lớp + `other`; khoảng cách nhỏ hơn, chưa đo cùng thước → ưu thế C từ "rõ ràng" xuống **"giả thuyết V3"**; vẫn chọn C, tin cậy giảm | đúng; trùng Pilot (PB-2) | ✅ |
| GB-4 | E9.3 | so zero-shot vs model nền | so **RF-DETR LineVue hiện tại vs model nền pretrain Hydro**, cả hai chấm trên **cùng gold đã chấm lại theo Hydro**; bắt buộc chấm lại bộ kiểm 40–50 ảnh trước | đúng; **chưa sửa** 2 lỗi cũ: (a) vẫn không nói chấm trên dev hay bộ kiểm khoá (Phần 2: gold khoá — sai), (b) hai luật thắng mâu thuẫn (ΔR ≥ +0,08 / giờ −25 %); **thiếu** chấm vị trí không phân lớp (A 1 lớp) | ⚠️ |
| GB-5 | E7.1 · E7.2 · E8 · E9.2 · E9.4 | — | **không đổi** (thứ tự P1 / P2 trước, repo, lưu đồ, cách trình bày không phụ thuộc số 0,52 / 0,60) | hợp lý; giữ được P7 trong 5 việc (khác Pilot) | ✅ |
| GB-6 | Tóm tắt | — | mọi kết luận "model hiện tại đã khá" / "zero-shot quá yếu nên thay" phải gắn nhãn **"theo nhãn v1.5"**; sau P2 số có thể dịch **hai chiều** (R tăng khi bỏ mold, P tăng khi thêm vết sót) | đúng (lặp lại đúng thông tin bổ sung) | ✅ |

**Nhận xét:** Grok tiếp thu đính chính tốt, tự rút lại kết luận PASS sai; gọn và nhất quán hơn Pilot (không nhớ sai, giữ P7). Còn thiếu: không sửa lỗi phương pháp cũ ở E9.3 (gold khoá, hai luật thắng), không nêu chấm không phân lớp.

### Tổng hợp Bổ sung 1 (Pilot + Grok; GPT chưa đánh giá)
| Điểm | Pilot | Grok | Kết luận |
|---|---|---|---|
| 0,52 / 0,60 | baseline lịch sử v1.5 | chỉ là thước v1.5, chưa xếp PASS / FAIL | **đồng thuận** — gắn nhãn "theo v1.5" mọi chỗ dùng |
| A vs C | A baseline nghiêm túc, C giả thuyết | ưu thế C xuống "giả thuyết V3" | **đồng thuận** — vẫn hướng C, nhưng phải phân xử |
| Thí nghiệm phân xử | đợi VALID v2 chuẩn Hydro | chấm lại bộ kiểm 40–50 ảnh theo Hydro trước | **đồng thuận** — chấm lại gold (dev) theo Hydro **trước** |
| Thứ tự việc | P1 → P2 → P3 → P6 → P5 (bỏ P7) | không đổi (P3 P1 P2 P6 P7) | P1 + P2 trước là **điều kiện cứng** (2 / 2) |
| Chấm vị trí không phân lớp (A 1 lớp) | không nêu | không nêu | **Claude bổ sung** |
→ Củng cố đề xuất của Claude: **đưa chấm lại VALID theo chuẩn Hydro (QĐ 168 / CT-105) lên trước**, rồi P3 + thí nghiệm phân xử (dev, không phân lớp cho vị trí) + P7.

---

## 7. Trả lời Bổ sung 1 — GPT
Bản lưu nguyên văn: [gpt_bo_sung1.md](gpt_bo_sung1.md) (GPT.md từ dòng 351). Đúng yêu cầu (trước → sau → vì sao), rõ ràng nhất về gold.
**Thay đổi lớn nhất của GPT:** điều kiện tiên quyết mới — **chuẩn hoá gold LineVue theo Hydro và đo lại A trước**, rồi mới so A–C; **"không dùng trực tiếp VALID v1.5 hiện tại làm gold chuẩn mới"**.

| # | Mã | Trước (GPT) | Sau (GPT) | Claude kiểm | Nhận |
|---|---|---|---|---|---|
| TB-1 | E9.1 | A vs C trong bối cảnh R@10 0,52 / P 0,60 | A (RF-DETR LineVue 1 lớp, v1.5) và C (model nền Hydro 7 lớp + `other`) **khác cả nguồn model, số lớp, hệ nhãn** → chênh lệch sau này không quy hết cho model nền được | đúng — nêu rõ yếu tố gây nhiễu (số lớp) | ✅ |
| TB-2 | E9.3 | pilot A–C trên cùng ảnh / gold / evaluator, 30–50 ảnh | **dựng gold LineVue theo chuẩn Hydro trước**: bổ sung vết sót, xử lý rõ mold / discoloration / deposit / other, quy tắc chấm vết không còn trong taxonomy; **không dùng VALID v1.5 làm gold mới**; 30–50 ảnh = pilot khám phá; báo riêng: phát hiện theo chuẩn mới · giờ người + số lần sửa · P / R theo lớp + lỗi bỏ sót / báo sai · **theo từng video / nhóm điều kiện** | đúng, đầy đủ nhất 3 AI; vẫn **chưa nêu** chấm vị trí không phân lớp (A 1 lớp) dù đã nhận ra khác số lớp | ✅ + bổ sung |
| TB-3 | E9.4 | C đáng thử có điều kiện | **chưa có số so sánh trực tiếp nào trên chuẩn Hydro**; A cũng chưa đo trên chuẩn mới; GT3 (P 0,48 · R 0,45) thấp hơn VALID → VALID có thể không đại diện | đúng (V0) | ✅ |
| TB-4 | E9.2 | cold start zero-shot → đánh giá → nhánh | zero-shot là **nhánh thí nghiệm**, không phải nguồn nháp hiện tại của A; lưu đồ thể hiện A và C là **hai ứng viên riêng**, cả hai chấm trên gold Hydro mới trước khi dùng | đúng — sửa đúng chỗ Claude mô tả mơ hồ | ✅ |
| TB-5 | E1.1 / E7.1 | 0,52 / 0,60 = hiệu năng RF-DETR LineVue, cần kiểm thêm | mọi chỗ trích phải ghi **"theo nhãn LineVue v1.5, VALID v1 (15 ảnh, 3 video)"**; số bỏ mold + disc (R 0,62 · P 0,53 · F1 0,57) vẫn là thước cũ; hai tác động (bỏ mold / thêm vết sót) **ngược chiều** → không đoán trước số mới tăng hay giảm | đúng | ✅ |
| TB-6 | "E9.5" (mã GPT tự đặt) | chọn C nếu giờ −20 %, chất lượng không giảm | giữ ngưỡng −20 % (V3), **chỉ áp sau khi A và C chấm trên cùng gold Hydro**; chưa có gold đáng tin → pilot chỉ để học, **chưa đủ quyết thay nguồn nháp** | đúng; mã E9.5 không có trong câu hỏi (ghi nhận) | ✅ |
| TB-7 | Kết luận Phần 2 | C thử có điều kiện; không triển khai B1–B4 ngay | **giữ**, đổi điều kiện tiên quyết: chuẩn hoá gold theo Hydro + **đo lại A** → rồi so A–C; chưa có căn cứ nói C tốt hơn, cũng chưa có căn cứ loại C | đúng, cân bằng | ✅ |

**Nhận xét:** GPT là bài rõ nhất: nêu đích danh **không dùng VALID v1.5**, liệt kê việc phải làm khi dựng gold mới, thêm bước **đo lại A trên gold mới** làm baseline. Điểm thiếu duy nhất: chưa nói cách chấm khi A có 1 lớp còn C có 7 lớp + `other`.

### Tổng hợp Bổ sung 1 — cả 3 AI
| Điểm | Pilot | Grok | GPT | Kết luận |
|---|---|---|---|---|
| Số 0,52 / 0,60 | baseline lịch sử v1.5 | chỉ là thước v1.5, chưa xếp PASS / FAIL | ghi rõ "theo v1.5, VALID v1 (15 ảnh, 3 video)" | **3 / 3** — gắn nhãn v1.5 mọi chỗ dùng |
| A vs C | A baseline nghiêm túc, C giả thuyết | ưu thế C → giả thuyết V3 | chưa căn cứ nói C hơn, cũng chưa căn cứ loại C | **3 / 3** — vẫn hướng C, phải phân xử |
| **Chấm lại gold theo Hydro trước** | có — "đợi **VALID v2 Hydro**" | có — "chấm lại / quy đổi **bộ kiểm 40–50 ảnh** theo Hydro trước" + "P1 + P2 điều kiện tiên quyết cứng" (không gọi đích danh VALID) | có — "dựng gold LineVue theo Hydro trước; **không dùng VALID v1.5**" + bổ sung vết sót, xử lý mold / disc / deposit / other | **3 / 3** |
| Đo lại A trên gold mới | ngầm (A vs C cùng nhãn Hydro) | ngầm | **rõ** | nhận |
| Báo theo video / sự kiện | có (event / video metric) | — | có (theo video / nhóm điều kiện) | nhận |
| Chấm vị trí không phân lớp (A 1 lớp) | — | — | nhận ra khác số lớp, chưa nêu cách chấm | **Claude bổ sung** |

**Phương án chọn (đề xuất Claude, chờ Andy):** đưa **chấm lại gold dev (VALID) theo chuẩn Hydro** (QĐ 168 / CT-105, đang "làm sau") **lên trước** — 3 / 3 AI đồng ý. Thứ tự: **(1) P1 + P2:** luật Hydro + bảng mẫu + chấm lại VALID (bổ sung 8 vết sót; quy đổi mold / discoloration / deposit / other theo QĐ 164 / 166) → khoá VALID v2 (sha256) · **(2) đo lại A** trên VALID v2 (vị trí không phân lớp + R / P theo video) · **(3) P3** zero-shot Qwen / GPT trên VALID v2 · **(4) thí nghiệm phân xử** vẽ tay / A / C (giờ người −20 %, không giảm recall lớp trọng yếu) · **(5) P7**. Cân nhắc mở rộng VALID (15 ảnh / 3 video quá nhỏ — cả 3 AI cảnh báo) khi chấm lại.
