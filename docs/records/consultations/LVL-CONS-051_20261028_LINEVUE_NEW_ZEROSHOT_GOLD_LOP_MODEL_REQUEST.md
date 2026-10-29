# LVL-CONS-051 — LineVue mới: đạt đề bài lần 2 của Kinectrics (zero-shot + prompt → vòng gán nhãn) · tận dụng kết quả cũ · gold · bộ lớp theo Hydro + lớp thiếu · chọn công nghệ model
ID: LVL-CONS-051 | Version: v0.11 | Status: DRAFT (sẵn sàng gửi) | Date: 2026-10-28
Liên quan: [LVL-RPT-036 v0.9](../reports/LVL-RPT-036_20261027_SO_SANH_DATASET_HYDRO_LINEVUE_KE_HOACH_HUAN_LUYEN/README.md) (đính kèm chính) · [LVL-RPT-035 v0.12](../reports/LVL-RPT-035_20261027_KHAO_SAT_LINEVUE_NHU_CAU_DATASET_LOP_LOI/README.md) + Phụ lục A Class Card v1.6 DRAFT (**đã bị QĐ 164 / 166 thay phần bộ lớp**) · [LVL-RPT-034](../reports/LVL-RPT-034_20261027_D9_TICH_HOP_PIPELINE_VA_NHAP_LINEVUE/README.md) · [LVL-CONS-050](LVL-CONS-050_20261027_GIAI_DOAN_MOI_LINEVUE_DATASET_LOP_REQUEST.md) (vòng trước) · QĐ 157–168 · SRS SL1 / SL2 / SL3 (3 slide James 09/10)
Nguồn được hỏi: Pilot (Copilot) · Grok · GPT — Andy dán trả lời vào `docs/records/Andy_Note/` → Claude chép nguyên văn vào `LVL-CONS-051/` (không sửa) · yêu cầu: [Andy #2069 nguyên văn](../source/20261028_andy_cons051_tu_van_linevue_new.md) · bổ sung v0.3: [Andy #2072–#2093 nguyên văn](../source/20261028_andy_qd164_hydro_chuan_other_deposit_overheating.md) ("chỉ ghi vào tư vấn. hoàn tất bản request")

**Cách gửi (v0.4 — Andy #2094 "tư vấn từng phần"):** gửi **§0 theo 5 phần**, mỗi phần **tự đủ** (bối cảnh gọn + câu hỏi), **không đính Word**, tối đa 1 hình. Mỗi phần một **phiên mới** với mỗi AI (Pilot · Grok · GPT). Thứ tự (Andy #2095 / #2105): **Phần 1 phương án hiện nay (theo đề bài khách) → Phần 2 phương án Claude đề xuất → Phần 3 dataset → Phần 4 bộ lớp → Phần 5 gold → Phần 6 zero-shot + model**; từ Phần 2, dòng "Kết luận Phần …" do Claude điền sau khi đối chiếu trả lời phần trước, rồi Andy mới gửi. Tệp dán sẵn: `runs/LVL-CONS-051/phan_1.txt` … `phan_5.txt`. §1 (bản đầy đủ v0.3) giữ làm tham chiếu, không cần gửi.

## 0. Gửi theo phần (v0.4)

**Đầu mỗi phần — dán trước (VAI TRÒ, giống nhau cho cả 6 phần; tệp `phan_N.txt` / `.docx` đã gắn sẵn):**
> **Vai trò:** bạn là chuyên gia gán nhãn ảnh kiểm tra dây điện cao thế + học máy. Bạn không đọc được kho mã của chúng tôi; mọi thông tin cần ở dưới. Mức chắc chắn: **V0** đo trên dữ liệu thật · **V1** nguồn gốc (PDF, trang chính thức) · **V2** nhìn hình / thứ cấp · **V3** giả thuyết. Trả lời **từng mã câu**: (1) chọn phương án, (2) vì sao — dẫn số ở dưới hoặc **nguồn ngoài có link**, ghi V0–V3, (3) thí nghiệm rẻ nhất để kiểm, (4) rủi ro nếu chọn sai. Không bịa số / trích dẫn; không chắc thì nói "không chắc". Ràng buộc: 1 GPU RTX 2060 6 GB · một người gán nhãn · ngân sách API rất nhỏ · licence thương mại (Apache / MIT / CC BY).
>
> **Khách:** Kinectrics (Canada) dùng robot **LineVue** chạy dọc dây cao thế, camera trên robot, quay video rồi cắt khung, để chẩn đoán hư hại cho sửa chữa. Khách chưa có phần mềm gán nhãn; không cho định nghĩa lớp, loại dây, thông số camera; chỉ nêu 7 tham số kiểm trực quan: overheating · cracking · damage · wear · corrosion · discolouration · bird caging. Dataset tham chiếu: **Hydro-Québec CableInspect-AD** (4.798 ảnh phòng thí nghiệm, nền xanh, 3.864 box, 193 vết vật lý, gold do ≥ 4 chuyên gia rà 5 vòng; 7 lớp + mức).
>
> **Lưu ý số liệu LineVue (bổ sung 1, Andy #2126 — đọc trước mọi số LineVue):** số R@10 0,52 · P 0,59–0,60 là của **RF-DETR đã train trên LineVue, 1 lớp** (không phải zero-shot), đo trên VALID 15 ảnh / 172 vết / 3 video gán theo **bộ lớp cũ v1.5 (chưa chuẩn Hydro)**: 35 % vết là `mold` + `discoloration` (bỏ hai lớp này: R 0,62 · P 0,53); `deposit` v1.5 lẫn mốc, chỉ 10 vết; `shadow` không phải lỗi; gold còn sót vết (rà lại tìm thêm 8 vết; một lần rà khác lộ 132 vết sót) → P có thể thấp giả; train 266 vết, ~1 / 3 là mold; bộ kiểm độc lập GT3: P 0,48 · R 0,45. Các số này **có thể đổi** sau khi chấm lại nhãn theo chuẩn Hydro.

### Phần 1 — Phương án hiện nay (theo đề bài của khách) — gửi đầu tiên
> **Phần này chỉ hỏi về PHƯƠNG ÁN HIỆN NAY** — quy trình theo đề bài khách / trưởng dự án đưa ra và đã được code. Các phương án khác (do trợ lý thực hiện đề xuất) sẽ hỏi riêng ở Phần 2 — **không đề xuất thay quy trình ở phần này**, chỉ tư vấn để phương án hiện nay đạt đề bài.
>
> **Đề bài (3 slide của trưởng dự án, 09/10):** **slide 1** cold start cho mỗi lớp mới = định nghĩa lớp → **dựng gold** → **VLM tìm vật theo prompt (zero-shot)** → **SAM 3 tạo mask** → "đủ tốt?" (chấm trên gold) → CÓ: dùng nháp / KHÔNG: người tự gán · **slide 2** vòng gán nhãn: Stage 1 lô ảnh → nháp → **người sửa trong CVAT** → đủ nhãn → Stage 2 **train model riêng của dự án** → model nháp → người sửa → đến hạn train lại, **chỉ giữ nếu tốt hơn trên gold**; dữ liệu khách không gộp giữa các khách · **slide 3** Phase 1: thử GPT ~50 ảnh · đánh giá **VLM mở họ Qwen chạy tại chỗ** · pipeline một người dùng.
>
> **Lưu đồ hiện nay (đã code theo đề bài, 9 / 9 bước, 626 test):** định nghĩa lớp → gold (vẽ mù) → **Stage 0** (nguồn nháp: RF-DETR trên ô dải cáp → tên gợi ý từ ảnh mẫu → SAM 3 mask → khung xoay) → CVAT người sửa → **Stage 1** lô ảnh (chọn phân tầng theo video, ảnh canary vẽ mù) → **Stage 2** train RF-DETR trên nhãn đã duyệt → sổ ứng viên → giữ / bỏ trên bộ kiểm khoá (tối đa 3 lần đọc) → rollback / giám sát / luật dừng.
>
> **Kết quả hiện nay (V0):** LineVue 2.241 ảnh 1920 × 1080 ngoài trời, mới xét ~10 %, 212 ảnh / 1.436 box do **một người** gán. Zero-shot: Qwen3-VL 2B / 4B box F1 0,07–0,09; GPT 0,44 trên LineVue (cắt dải cáp). Model train: RF-DETR Small trên Hydro F1 0,64–0,66; trên LineVue (ô dải cáp, 1 lớp) R@10 0,52 · P 0,60, ~4 nháp sai / ảnh, **88 % vết có nháp khớp nhưng chỉ 31 % lọt top-10** (nút thắt = xếp hạng); gọi tên top-3 từ ảnh mẫu 0,83 < danh sách lớp cố định 0,97. Pipeline ~4,5 s / ảnh, VRAM 1,3 GB; **chưa chứng minh sửa nháp nhanh hơn vẽ tay**. SAM 3 = licence Meta, chỉ dùng nội bộ (chặn bản giao khách).
>
> **Đã chốt (chủ dự án, 28/10):** bộ lớp = **7 lớp Hydro + `other`** (lỗi hiếm: mốc · discolouration · cracking · corrosion — không có dataset công khai cho 3 tham số này trên dây trần) · **chuẩn nhãn = chuyên gia Hydro** · **train theo lớp, không tách mức** (mức đổi giữa các khung của cùng một vết) · nhãn LineVue phải **chấm lại theo chuẩn Hydro** trước khi ghép · **đồng bộ dataset ngoài** (xoay, cắt dải cáp, cỡ sợi, nền) vì Hydro / LineVue cắt từ video nên một vết lặp nhiều khung.
>
> **Kế hoạch tiếp theo trong phương án hiện nay — 7 bước P1–P7 (P = ưu tiên; nguyên tắc: thước đo đáng tin trước, model sau; luật thắng ghi trước khi chạy; đổi một yếu tố mỗi lần):**
>
> | Bước | Làm gì | Vì sao | Công |
> |---|---|---|---|
> | **P1 Gold** | chốt bộ ảnh chuẩn để chấm: bộ kiểm dev + bộ kiểm khoá (chỉ đọc khi quyết giữ model), quy tắc đọc gold | không có thước đúng thì mọi so sánh model vô nghĩa | máy + người duyệt |
> | **P2 Luật gán nhãn** | định nghĩa Hydro làm luật + bảng mẫu chuẩn; chấm lại nhãn LineVue cũ theo chuẩn Hydro | nhãn LineVue cũ theo định nghĩa riêng, không ghép được với Hydro | máy gợi ý + người duyệt |
> | **P3 Zero-shot** | VLM tìm vết theo prompt (Qwen tại chỗ, GPT), cổng "đủ tốt?" theo lớp; đo tốc độ / VRAM của Qwen | **BẮT BUỘC theo slide 1 + slide 3** | GPU ~1 ngày |
> | **P4 Dữ liệu** | lọc ảnh gần trùng, đồng bộ nguồn, quy đổi nhãn dataset ngoài | tăng đa dạng dạng lỗi | máy + người xem mẫu ~1 giờ |
> | **P5 Model** | so: model hiện tại · pretrain Hydro → fine-tune LineVue · học chung; sửa xếp hạng nháp | nút thắt xếp hạng (31 % trong top-10) | GPU |
> | **P6 Đo giờ công** | người tính giờ: sửa nháp vs vẽ tay (~6 ảnh) | chứng minh công cụ nhanh hơn vẽ tay — nếu không, khách không dùng | người ~1–1,5 giờ |
> | **P7 Một vòng thật** | chạy trọn Stage 1 → Stage 2 trên LineVue (gán lô mới, train lại, chỉ giữ nếu tốt hơn trên gold) | **chứng minh slide 2** | người + máy |
>
> **Yêu cầu bắt buộc khi trả lời (mọi câu):** dẫn **ít nhất một nguồn ngoài có link** (bài báo, chuẩn, tài liệu chính thức) cho mỗi ngưỡng / khuyến nghị, ghi mức **V0–V3**; ngưỡng không có nguồn thì ghi "V3 — đề xuất, chưa có nguồn". Nếu đồng ý với một phương án, nói rõ **điểm yếu** của chính phương án đó.
>
> **Câu hỏi:**
> - **E1.1 — "Đạt slide 1" nghĩa là gì:** (A) zero-shot tự đạt ngưỡng chất lượng · (B) đạt = **quy trình** có cổng chấm trên gold và chọn đúng nhánh (kể cả "người tự gán") · (C) zero-shot chỉ cần đủ làm ảnh mẫu / nháp đầu rồi chuyển nhanh sang model train. Nêu **ngưỡng "đủ tốt"** cụ thể (chỉ số, giá trị, cách tính) **có nguồn**, và nói ngưỡng đó xếp model hiện tại (LineVue R@10 0,52 · P 0,60) vào PASS hay FAIL.
> - **E9.0 — Phương án hiện nay đã đủ đạt đề bài chưa?** Với lưu đồ + kết quả ở trên: chỗ nào **chưa đạt** từng slide (1 / 2 / 3)? Sửa **tối thiểu** gì trong khung hiện nay (vd. sửa xếp hạng nháp, bỏ gọi tên bằng ảnh mẫu → danh sách lớp cố định, thay SAM 3 bằng mask có licence thương mại cho bản giao khách)? Xếp theo tác động / công.
> - **E7.1 — Chọn việc khi thiếu thời gian:** (a) thứ tự P1–P7 ở bảng trên đúng chưa — bước nào nên sớm / muộn hơn, gộp hay bỏ? (b) chỉ làm được **5 việc** trong 2–4 tuần (một người gán, 1 GPU 6 GB): **P3 bắt buộc theo đề bài, không được bỏ** → chọn thêm 4 việc nào, bỏ 2 việc nào, vì sao? (c) mỗi việc chọn: **tiêu chí "xong" đo được** (vd. "bộ kiểm khoá có sha256", "có số phút / ảnh của cả hai cách"). (d) **Chia epic để theo dõi tiến độ** — Claude đề xuất 6 epic: **EP1** chuẩn lớp + nhãn (P2) · **EP2** dataset (P4) · **EP3** gold + thước (P1) · **EP4** Stage 0 zero-shot — slide 1 + 3 (P3) · **EP5** model + vòng Stage 1 / 2 — slide 2 (P5, P7) · **EP6** giá trị + bàn giao (P6). Chia vậy đúng chưa, mỗi epic tiêu chí đóng là gì?
> - **E8 — Tổ chức dự án:** giai đoạn mới (LineVue theo chuẩn Hydro) làm ở đâu? (A) tiếp trong repo hiện tại (hồ sơ kiểu ISO, pipeline 9 / 9 bước + 626 test), chỉ ra phiên bản yêu cầu mới · (B) tách repo mới, chép code + hồ sơ cần thiết · (C) cùng repo nhưng **dự án mới** (cấu hình / gold / lớp riêng, chung lõi code + test — repo đã có cơ chế cấu hình theo dự án) · (D) khác. Lần chuyển dự án trước tốn nhiều phiên và sai sót khi chép. Nếu chọn tách: tối thiểu mang theo gì? Nêu cả **rủi ro** của phương án bạn chọn. Ý kiến hiện tại của Claude (V3, để bạn phản biện): **C** — thêm `projects/linevue_hydro/` cạnh `projects/linevue/` (v1.5 giữ nguyên), dùng chung lõi code + test + hồ sơ; chỉ tách thành **gói bàn giao** khi giao khách.
> - **E7.2 — Điểm mù:** điều gì chúng tôi đang làm **sai hoặc thiếu** mà **chưa có** trong tài liệu này? Mỗi ý: hậu quả nếu bỏ qua + việc cụ thể để sửa.

### Phần 2 — Phương án do trợ lý (Claude) đề xuất — so với phương án hiện nay
> **Kết luận Phần 1 (3 AI: Pilot · Grok · GPT):** (a) "đạt slide 1" = quy trình có cổng chấm trên gold và chọn đúng nhánh (3 / 3); quy trình đạt và model đạt là hai kết luận khác nhau · (b) phương án hiện nay **chưa đạt** đề bài; sửa tối thiểu: bỏ gọi tên bằng ảnh mẫu, sửa xếp hạng nháp, chuẩn bị mask thay SAM 3, đo giờ công sửa nháp vs vẽ tay (3 / 3) · (c) zero-shot hiện tại (Qwen F1 0,07–0,09) **FAIL** cổng; số 0,52 / 0,60 là của RF-DETR **đã train**, không phải zero-shot · (d) Stage 0 hiện dùng RF-DETR, **lệch** "VLM finds items" của slide · (e) ưu tiên chung P1 · P2 · P3 · P7; hoãn đồng bộ dataset toàn diện · (f) chưa có nguồn ngành nào cho ngưỡng cổng.
>
> **Phương án hiện nay (tóm tắt — theo đề bài khách, đã code):** định nghĩa lớp → gold → **Stage 0** zero-shot / nguồn nháp (RF-DETR ô dải cáp → tên gợi ý ảnh mẫu → SAM 3) → CVAT người sửa → **Stage 1** lô ảnh → **Stage 2** train model riêng → giữ / bỏ trên gold. Đề bài bắt buộc: zero-shot + prompt ở cold start (slide 1) · vòng Stage 1 / 2, chỉ giữ model nếu tốt hơn trên gold (slide 2) · thử GPT + đánh giá Qwen tại chỗ + pipeline một người dùng (slide 3).
> Số chính (V0): zero-shot Qwen3-VL box F1 0,07–0,09, GPT 0,44 (LineVue) · RF-DETR Hydro F1 0,64–0,66, LineVue R@10 0,52 · P 0,60 (88 % vết có nháp, 31 % trong top-10) · chưa chứng minh sửa nháp nhanh hơn vẽ tay · Hydro / LineVue cắt từ video → một vết lặp nhiều khung · bộ lớp 7 lớp Hydro + `other`.
>
> **Các phương án Claude đề xuất (CHƯA được chủ dự án duyệt — chỉ là đề xuất của trợ lý thực hiện):**
>
> | Mã | Phương án | Khác phương án hiện nay ở đâu | Lý do Claude đề xuất (mức) |
> |---|---|---|---|
> | **B1** | Lưu đồ tối ưu từ dự án cũ | nhiều làn zero-shot chọn theo lớp · lớp nào few-shot PASS mạnh thì vào thẳng Stage 2 · chọn lô theo **ca khó** (≤ 3 khung / vết) · train lại khi đủ N **hoặc** tỉ lệ sửa tăng · giữ model khi **không lớp nào tụt** · có điểm dừng + gói bàn giao | 18 điểm rút từ dự án cũ (V2) |
> | **B2** | **Model trước** | train model nền trên Hydro + dữ liệu ngoài đã đồng bộ → làm **nguồn nháp Stage 0 ngay từ đầu** cho mọi lớp đã có dữ liệu; zero-shot chỉ cho lớp mới hoàn toàn | zero-shot quá yếu (0,07–0,09); RF-DETR là thành phần mạnh nhất đã đo (V0); hiệu quả trên LineVue chưa thử (V3) |
> | **B3** | Học chủ động | model chọn ảnh khó / không chắc cho người gán trước | giảm ảnh dễ lặp lại (V3) |
> | **B4** | Hai tầng nhãn | box cho vết đếm được + nhãn **cấp ảnh / cấp đoạn** cho tình trạng bề mặt (đổi màu, ăn mòn, bẩn) | lớp bề mặt lan toả, khó vẽ box (V3) |
>
> **Lựa chọn của Claude:** **C = giữ khung 3 slide + B2 làm nguồn nháp Stage 0 + B4 cho tình trạng bề mặt.** Zero-shot vẫn chạy ở cold start (đúng slide 1) nhưng chỉ là cổng chấm + nguồn nháp cho lớp mới; lớp đã có dữ liệu dùng model nền. **Hãy phản biện lựa chọn này.**
>
> **Câu hỏi:**
> - **E9.1 — So sánh:** (A) giữ phương án hiện nay (chỉ sửa theo Phần 1) · (B) phương án mới ghép B1–B4 (ghép cái nào) · (C) lựa chọn của Claude (khung 3 slide + B2 + B4). Chấm từng phương án theo: **đúng đề bài** (từng slide) · giờ người gán · đo được · rủi ro · công sửa phần đã code. Lựa chọn của Claude sai ở đâu?
> - **E9.2 — Vẽ lưu đồ** phương án bạn chọn ở E9.1 (bằng chữ / sơ đồ khối). **Lưu đồ phải khớp với lựa chọn E9.1** (vd. chọn C thì model nền phải nằm ở Stage 0, không phải sau Stage 1). Đánh dấu chỗ **khác** phương án hiện nay + bằng chứng cho từng chỗ.
> - **E9.3 — Thí nghiệm phân xử:** thí nghiệm **rẻ nhất** để chọn giữa phương án hiện nay và phương án bạn chọn (dữ liệu, thước, luật thắng ghi trước) — lưu ý chỉ có **một người gán** và 1 GPU 6 GB, nên tính cả giờ người.
> - **E9.4 — Có phá đề bài không?** Phương án bạn chọn có chỗ nào khách / trưởng dự án có thể coi là **không đúng đề bài** (vd. zero-shot thành phụ)? Cách trình bày để vẫn đạt slide 1–3.

### Phần 3 — Dataset: đồng bộ, cân bằng, nguồn ngoài
> **Kết luận Phần 1–2 (3 AI):** ưu tiên P1 · P2 · P3 · P7; hoãn đồng bộ dataset **toàn diện**, chỉ làm phần tối thiểu (lọc trùng + chia theo vết / video) · hướng kiến trúc = **khung James + model nền làm nguồn nháp Stage 0 khi qua cổng LineVue** (cần dữ liệu train ngoài LineVue → câu hỏi dataset dưới đây quan trọng) · zero-shot vẫn chạy ở cold start · Stage 0 hiện tại đã là RF-DETR train trên LineVue (1 lớp), **không phải zero-shot** · bộ lớp 7 Hydro + `other` (đã bỏ lớp bẩn `surface_dirt`).
>
> **Bối cảnh:** Hydro (phòng thí nghiệm, cáp ngang, nền xanh, sợi ~36 px) và LineVue (ngoài trời, cáp dọc, khung robot chắn ngang, nền đất / cỏ, sợi ~75 px; 3 cỡ dây D1 ~140 / D2 ~290 / D3 ~470 px, ảnh có nhãn 13 / 184 / 15) đều **cắt từ video** → một vết lặp nhiều khung, dạng lỗi ít. Model Hydro chạy thẳng trên LineVue: 125 / 137 box **ngoài cáp**. Dataset ngoài đã gom: RF100 cable damage (CC BY 4.0, `thunderbolt` 690 box = hồ quang) · cable-damage-algo (`heat_damage`; "wear" 1.182 = 1.182 = 1.182 box, nghi nhãn tự động; chứa trọn RF100) · transmission-line (493 ảnh dây nhôm ngoài trời, 1 lớp "Defect" trộn) · high-voltage-lines (nhãn cấp ảnh) · Wire Rope Defects (MIT, cáp thép, 16.524 ảnh, 46 % gần trùng). Roboflow xuất kèm ảnh tăng mẫu ×2,4–4,9. RF100 + algo: 1.510 bản ảnh → 892 ảnh gốc → 347 nhóm gần trùng (dhash).
> **Đã chốt:** đồng bộ mọi nguồn qua S1 xoay cáp dọc · S2 cắt dải + lề 25 % · S3 đổi cỡ để sợi = 48 px · S4 nền xám / dán nền LineVue · S5 metadata. **Bản thử 20 ảnh / 5 nguồn** (SAM 3 tách dây, đo sợi bằng tự tương quan): chạy 18 / 20; sợi đo được Hydro 36–38 · LineVue 72–78 (khớp số đo cũ 73,5) · HV 21–29 · transmission-line 15–31 · Wire Rope 14–31 px (sợi con); lỗi: LineVue chỉ lấy được đoạn trên khung robot, mask cắt mất sợi chĩa ra, ảnh nhỏ phải phóng ×1,5–3,2. Đã âm tính trước đây: copy-paste vết tổng hợp (−1,4 / −0,4), xoay ±10° / 180°, độ sáng / CLAHE.
>
> **Câu hỏi:**
> - **E5.3** Hydro làm nền: (A) pretrain Hydro đã chuẩn hoá → fine-tune LineVue · (B) học chung cân bằng 1 : 1 · (C) chỉ dùng Hydro để định nghĩa + kiểm. Dự đoán + thí nghiệm rẻ nhất phân xử.
> - **E5.4 / E6.4** Chuẩn hoá theo **bề rộng sợi** hay mm? Cáp thép có tao + sợi con thì đo gì? Nền xám hay dán nền ngẫu nhiên? Luật **loại ảnh** (không đo được sợi · mask nhỏ · phóng > ×3)? Mask phải giữ sợi chĩa ra thế nào?
> - **E6.1** Cân bằng theo **vết vật lý** (≤ 3 khung / vết), lặp mẫu lớp hiếm, cân nguồn — đúng không, thiếu gì? Đếm "đa dạng" theo vết độc lập thế nào khi dataset ngoài không có id vết?
> - **E6.2** Dataset công khai **khác** các nguồn sau có cracking / corrosion / discolouration trên dây dẫn trần: (đã kiểm, không đủ) Roboflow `wirerope` · `rust-detection-powerline` · InsPLAD (corrosion phụ kiện) · Power-equipment-image-dataset (MIT: đứt sợi, tở sợi, mối nối quá nhiệt).
> - **E6.3** Synthetic / augmentation cho lớp hiếm có đáng không, cách nào có bằng chứng (khi copy-paste vết đã âm tính)?
> - **E6.5 — Quy đổi nhãn nhiều nguồn:** mỗi nguồn gọi tên khác (thunderbolt · heat_damage · break · Defect · broken_wire · bird_caging · wear · Cracks …). Quy về **7 lớp Hydro + `other`** thế nào? Nhãn trộn nhiều loại (vd. một lớp "Defect") hoặc nhãn cấp ảnh: bỏ, vẽ lại, hay dùng làm mẫu yếu? Nhãn đáng ngờ (vd. "wear" đều 1.182 box) xử lý ra sao?
> - **E6.6 — Tỉ lệ trộn + trọng số theo nguồn:** Hydro (phòng thí nghiệm) · LineVue (ảnh khách) · dây nhôm ngoài trời · cáp thép (khác vật liệu) trộn bao nhiêu phần? Trọng số nguồn khác vật liệu thấp đến đâu? Cách phát hiện dữ liệu ngoài đang **làm hại** model trên LineVue (thí nghiệm bỏ từng nguồn?)
> - **E6.7 — Cấu trúc kho gộp:** một kho chung có metadata (`nguon`, `soi_px`, `he_so`, `vet_id`, licence) · chia train / kiểm **theo vết và theo nguồn** để không rò rỉ (ảnh gốc Roboflow + các bản tăng mẫu đi cùng nhau) · đánh **phiên bản kho** (v1, v2 …) và thẻ dataset. Cách tổ chức nào có tiền lệ (link)?
>
> *(Hình kèm tuỳ chọn: `bang_truoc_sau.png` — trước / sau chuẩn hoá 20 ảnh.)*

### Phần 4 — Bộ lớp và chấm lại nhãn
> **Kết luận Phần 1–3:** (Claude điền)
>
> **Bối cảnh:** LineVue 212 ảnh / 1.436 box do một người gán theo định nghĩa riêng (crushed 533 · long_scratch 337 · mold 269 · deposit 130 · other 66 · shadow 55 · welded 27 · discoloration 19).
> **Đã chốt (28/10):** (a) bộ lớp = **7 lớp Hydro** (melted / welded strands · deposit · broken strands · spaced strands · crushing · long scratch · twisted / bent strands) **+ `other`**; (b) **chuẩn nhãn = chuyên gia Hydro**, giữ nguyên (chỗ khác ghi sổ bất đồng); luật gán = định nghĩa Hydro trên trang dữ liệu mở (deposit: "cáp bị ố", slight = vẫn thấy sợi / major = khó thấy sợi; melted: superficial = sợi còn tách rời · partial = sợi dính · deep = sợi đứt do chảy); (c) **train theo lớp, không tách mức** — V0: mức đổi giữa các khung của **cùng một vết** (deposit 11 / 39 vết; vd. một vết light 11 khung / important 5 khung); 89 % box deposit "light" rộng > 1 sợi; có vết phủ kín sợi vẫn "light" ở mọi khung; (d) **nhãn LineVue chấm lại theo chuẩn Hydro** bằng bảng mẫu chuẩn Hydro + bộ phân loại train trên nhãn chuyên gia Hydro gợi ý lớp → người duyệt chỗ khác nhãn cũ (làm sau).
>
> **Câu hỏi:**
> - **E4.1** Giữ tên lớp Hydro hay đổi sang chữ Kinectrics? Bảng gộp 7 lớp Hydro → 7 tham số Kinectrics khi báo cáo (vd. melted + một phần deposit → overheating; broken / crushing / spaced / twisted → damage / bird caging; long scratch → wear)?
> - **E4.2** Vết mòn tự nhiên / đổi màu nhẹ (Hydro không tính là lỗi, LineVue có nhiều): (A) không vẽ · (B) vẽ, không tính chỉ số chính · (C) vẽ và tính.
> - **E4.3** `other` (cực ít mẫu, gom nhiều thứ): (A) không tính chỉ số chính, vẫn vẽ · (B) tính như lớp thường · (C) nhãn cấp ảnh / cấp đoạn. Một lớp gom nhiều thứ có làm model học kém lớp chính không?
> - **E4.4** Deposit **do quá nhiệt** (cháy xém, kim loại chảy, đen – xám) vs deposit **bao phủ** (keo, cao su, sơn): có đáng ghi thuộc tính phụ này khi gán không? Ranh giới với melted: đề xuất melted = kim loại sợi chảy (lồi lõm, rỗ, giọt đông; superficial vẫn là melted) · deposit quá nhiệt = lớp cháy xém phủ trên sợi còn nguyên hình — đúng / sai?
> - **E4.5** Nếu khách cần mức để ưu tiên sửa: (A) mức đa số theo từng vết · (B) model phụ phân loại mức · (C) quy tắc đo được (diện tích / % sợi che) · (D) bỏ mức.
> - **E4.6** Bóng, khung robot: làm vùng bỏ qua / mẫu âm thế nào cho đỡ công vẽ?
> - **E10.1** Phạm vi chấm lại LineVue: (A) lớp mơ hồ trước (deposit · mold · welded · other · discoloration ~511 box), crushed / long_scratch quy đổi thẳng + kiểm mẫu ~50 · (B) cả 1.436 box + tìm vết Hydro LineVue chưa vẽ (spaced / broken / bent) · (C) khác.
> - **E10.2** Bộ kiểm khoá **I-gold** (30 ảnh / 113 vết vẽ mù, chưa đọc lần nào, dùng quyết định giữ model) đang theo chuẩn cũ: (A) chấm lại mù theo Hydro trước lần đọc đầu, khoá bản v2 · (B) giữ nguyên · (C) dựng I-gold mới từ ảnh chưa xét. Rủi ro rò rỉ / thiên lệch?
> - **E10.3** Bộ phân loại gợi ý (crop vết → 7 lớp + `other`) train trên Hydro: kiến trúc rẻ nhất trên 6 GB (DINOv2 + logistic? CLIP few-shot? head của detector?) · xử lý lệch miền (Hydro: nền xanh, sợi ~36 px; LineVue: ngoài trời, sợi ~75 px) · ngưỡng để chỉ đưa người chỗ khác nhãn cũ mà không bỏ sót · chống người làm theo gợi ý máy.
> - **E10.4** Vết Hydro mà chuyên gia có vẻ gán sai (vd. ghi deposit nhưng trông như crushing): giữ nguyên + sổ bất đồng, hay loại khỏi train / gold?
>
> *(Hình kèm tuỳ chọn: `H_Hydro_01.jpg` — 48 vết deposit / welded của Hydro, nhãn chuyên gia in dưới mỗi ô.)*

### Phần 5 — Gold và thước đo
> **Kết luận Phần 1–4:** (Claude điền)
>
> **Bối cảnh:** gold hiện có: LineVue **VALID** 15 ảnh / 172 vết / 3 video (đã dùng nhiều lần) · **I-gold** 30 ảnh / 113 vết vẽ mù (chưa đọc; quyết định giữ model, tối đa 3 lần đọc) · GT3 24 ảnh (đã đọc 1 lần) · handover 50 ảnh (khoá, bàn giao) · Hydro G-579 / G-bal (chuyên gia, phòng thí nghiệm). Chỉ 2 / 7 lớp đo được trên gold LineVue. Không thuê chuyên gia ngoài: người thứ hai = chủ dự án + AI. Thước hiện tại: luật "chạm" thưởng box to (box dự đoán to ×4,6–6,3 diện tích vẫn "trúng"); mAP@0,5 trong bài báo không so được với thước dự án.
>
> **Câu hỏi:**
> - **E3.1** Gold một người: tối thiểu cần gì để đáng tin cho khách (vẽ lại mù sau ≥ 1 ngày, AI gắn cờ, mẫu đôi, kappa / IoU đồng thuận)? Ngưỡng?
> - **E3.2** Cỡ gold / lớp để đo recall có KTC chấp nhận được (Wilson: 50 vết → [0,67; 0,89] quanh 0,80) — số vết / lớp, số video / khối độc lập?
> - **E3.3** Muốn dùng **toàn bộ Hydro để train** nhưng cũng muốn **gold Hydro**: (A) giữ gold-lock Hydro ngoài train khi chọn cách làm, model cuối train lại toàn bộ · (B) k-fold theo vết vật lý · (C) khác.
> - **E3.4** Lớp không có trên gold LineVue (bird caging, overheating…): chấp nhận đo chỉ trên Hydro / dữ liệu ngoài, hay bắt buộc gold trên ảnh khách?
> - **E12** Thước đo box nào thay luật "chạm" để không thưởng box to (IoU ≥ 0,3? IoU theo mask? tỉ lệ diện tích? đếm theo vết)? Báo khách số nào?

### Phần 6 — Zero-shot và model
> **Kết luận Phần 1–5:** (Claude điền)
>
> **Bối cảnh (V0):** zero-shot Hydro — Qwen3-VL 2B / 4B box F1 có lớp 0,07 / 0,09 · GPT-6 72,1 · Qwen2.5-VL-3B 22,4 · GPT-4o 7,0 · Grounding DINO 1–9 · SAM 3 chỉ chữ P 10 / R 4; LineVue — GPT cắt dải cáp ×2 F1 0,44 · Qwen 4B 0,07; prompt rất nhạy (một bản 0 box, bản khác 22,4 %). Đã train: Hydro RF-DETR Small F1 có lớp 0,64–0,66; 44 box / lớp ≈ GPT-6 · LineVue RF-DETR ô dải cáp (1 lớp) R@10 0,52 · P 0,60, ~4 FP / ảnh; 88 % vết có nháp khớp nhưng chỉ 31 % trong top-10; gọi tên top-3 0,83 < danh sách cố định 0,97. Licence: RF-DETR Apache-2.0 · SAM 3 Meta SAM License (chặn giao khách) · Qwen3-VL Apache-2.0 · YOLO / RT-DETR Ultralytics AGPL-3.0. SAM hỏng với vết mảnh dài (IoU ~0,33).
>
> **Câu hỏi:**
> - **E1.2** Viết prompt khi khách chỉ có tên lớp: định nghĩa Hydro? ảnh mẫu trong prompt? theo lớp hay nhiều lớp? cắt dải cáp phóng to? — kỹ thuật có bằng chứng (link).
> - **E1.3** Chọn tối đa 2 làn zero-shot: GPT · Qwen3-VL tại chỗ (2B / 4B / 8B — vừa 6 GB?) · SAM 3 chữ + ảnh mẫu · Grounding DINO / OWL / Florence-2 · RF-DETR few-shot trên ảnh mẫu.
> - **E1.4** "Đánh giá Qwen tại chỗ" nên báo số gì để khách chấp nhận?
> - **E2.1** Kết quả cũ nào giữ làm nền, cái nào bỏ (ô dải cáp, RF-DETR ô, gọi tên ảnh mẫu, SAM 3, kho ảnh lành, GPT chia đoạn)?
> - **E2.2** Sửa xếp hạng rẻ nhất (hiệu chỉnh điểm theo ô, hạn mức nháp / ô, rerank đặc trưng phụ, NMS khác, K động)?
> - **E2.3** Đo giờ công sửa nháp vs vẽ tay đúng với một người gán (thiết kế, số ảnh, chống thiên lệch học)?
> - **E5.1** Detector: (A) giữ RF-DETR Small · (B) RT-DETR · (C) RF-DETR lớn hơn / phân giải cao (6 GB) · (D) khác. Bằng chứng đổi detector đáng hơn sửa dữ liệu / xếp hạng?
> - **E5.1b — RT-DETR (bài nghiên cứu cùng lĩnh vực):** Yi và cs., *"Cable Defect Detection Using an Improved RT-DETR Model"*, Sensors 2026, 26, 6006 (doi:10.3390/s26196006) — RT-DETR R18 sửa 3 module (DCGD-RTDETR) trên **đúng dataset Hydro**: mAP@0,5 92,05 ± 0,34 vs 90,98 ± 1,10 bản gốc (4 seed, **p = 0,086** — chưa ý nghĩa); AP@0,75 **giảm** 65,01 → 63,26 (p = 0,005); **chia ngẫu nhiên theo ảnh 70 / 20 / 10** trong khi mỗi vết Hydro có 12–17 khung → nghi rò rỉ (V3); không zero-shot / prompt; **code không công bố**. Lưu ý: RT-DETR (Baidu) ≠ RF-DETR (Roboflow, backbone DINOv2) mà dự án đang dùng. Licence: bản Ultralytics **AGPL-3.0**; bản tác giả / `transformers` được cho là Apache-2.0 (chưa kiểm). Đề xuất của Claude: thử **RT-DETR R18 gốc làm nhánh đối chứng** ở bước P5 — cùng chia theo vết vật lý, cùng thước, cùng luật thắng; thử trên Hydro trước xem 92 % còn đứng khi chặn rò rỉ. Hỏi: (a) đáng thử không, (b) thiết kế so sánh công bằng (độ phân giải, epoch, seed, thước), (c) nếu RT-DETR thắng thì đổi lõi hay chỉ ghi nhận, (d) bản RT-DETR nào có licence thương mại chắc chắn (link).
> - **E5.2** Mask cho bản giao khách: SAM 2 (Apache-2.0) · Mask2Former / RF-DETR-Seg train · vết mảnh dài không tự động · khác?

**Lưu ý v0.3 (vẫn đúng):** §B2 là quyết định **đã chốt** của chủ dự án ngày 28/10 — Phụ lục A trong RPT-035 (7 tham số Kinectrics làm lớp gán nhãn) **đã bị thay**; AI chỉ phản biện nếu thấy sai, không đề xuất lại bộ lớp cũ.

## 1. Câu hỏi (dán nguyên phần này cho AI)
> Bạn không đọc được kho mã của chúng tôi — mọi thông tin cần thiết ở dưới và trong tệp đính kèm. Mức chắc chắn: **V0** = đếm / đo trên dữ liệu thật · **V1** = đọc nguồn gốc (PDF, trang chính thức) · **V2** = nhìn hình / thứ cấp · **V3** = giả thuyết. Hãy trả lời **từng câu ở §E theo đúng mã câu**, mỗi câu: (1) **chọn phương án** (A / B / C… hoặc của bạn), (2) **vì sao** — dẫn số trong tài liệu hoặc **nguồn ngoài có link** (bài báo, chuẩn, model card), ghi mức V0–V3, (3) **thí nghiệm rẻ nhất** để kiểm (dữ liệu, thước, luật thắng ghi trước), (4) **rủi ro nếu chọn sai**. Không bịa số hay trích dẫn; không chắc thì nói "không chắc". Ràng buộc cứng: **1 GPU RTX 2060 6 GB**, một người gán nhãn (Andy), ngân sách API rất nhỏ, ưu tiên **licence cho thương mại** (Apache / MIT / CC BY).

### A. Tệp đính kèm (đọc theo thứ tự)
1. **LVL-RPT-036 v0.9** (Word) — so sánh Hydro-Québec CableInspect-AD vs LineVue · quy chuẩn dây cao thế + tỉ lệ camera + nền (§2) · lớp + quy đổi (§3) · bằng chứng chuyển miền (§4) · phương án train (§5) · công nghệ (§10.1–§10.5) · dataset ngoài (§10.6–§10.7) · **bảng tổng kết lớp + gold (§10.8)** · 18 tối ưu + đề bài v2 (§11).
2. **LVL-RPT-035 v0.12** (Word) — LineVue là ai, cần gì; 7 tham số Kinectrics; chuẩn ngành; **Phụ lục A: Class Card v1.6 DRAFT** (định nghĩa + mức từng lớp, nguồn từng ô).
3. (tuỳ chọn) **LVL-RPT-034** — pipeline LineVue đã code (9 / 9 bước) + chất lượng nháp hiện tại.
4. (tuỳ chọn, v0.3) **Hình** `bang_truoc_sau.png` — bản thử chuẩn hoá S1–S4 trên 20 ảnh / 5 nguồn (Hydro · LineVue · HV lines · transmission-line · Wire Rope) · `H_Hydro_01.jpg` — 48 vết deposit / welded Hydro, 1 khung / vết, nhãn chuyên gia (lớp + mức) in dưới mỗi ô.

### B. Đề bài và khách
- **Khách:** Kinectrics (Canada) — robot **LineVue** chạy dọc dây cao thế, **camera gắn trên robot**, quay video rồi cắt khung, để **chẩn đoán vết hư hại cho sửa chữa**. Kinectrics **chưa có phần mềm gán nhãn tự động** → nhóm phải **phân tích nhãn + đề xuất quy trình gán nhãn**. Kinectrics **không cung cấp thêm thông tin** (không định nghĩa lớp, không loại dây, không thông số camera).
- **7 tham số kiểm trực quan Kinectrics (lớp mục tiêu):** overheating · cracking · damage · wear · corrosion · discolouration · bird caging / popped strands.
- **Đề bài lần 1 (16/09):** công cụ tự động gán nhãn ảnh thật + phần 2D synthetic data.
- **Đề bài lần 2 (3 slide James, 09/10) — bắt buộc đạt:**
  - *Slide 1 — cold start cho mỗi lớp mới:* định nghĩa lớp → **dựng gold set** → **VLM tìm vật theo prompt (zero-shot)** → **SAM 3 tạo mask** → "đủ tốt?" (chấm trên gold) → CÓ: dùng nháp VLM + SAM 3 / KHÔNG: người tự gán.
  - *Slide 2 — vòng gán nhãn:* Stage 1 (lô ảnh → nháp → **người sửa trong CVAT**) → đủ nhãn → Stage 2 **train model riêng của dự án** → model nháp box + mask → người sửa → **đến hạn thì train lại, chỉ giữ nếu tốt hơn trên gold**. Dữ liệu khách **không gộp** giữa các khách; lớp vào vòng lặp ở thời điểm khác nhau.
  - *Slide 3 — Phase 1:* thử **GPT** trên ~50 ảnh LineVue · đánh giá **VLM mở họ Qwen chạy tại chỗ** (tốc độ, so box với model độc quyền) · dựng **pipeline một người dùng**.
- **Chủ dự án (Andy) yêu cầu kết quả phải đạt đề bài lần 2: zero-shot + prompt cho cold start, tận dụng kết quả cũ, gold chuẩn, bộ lớp bám chuẩn Hydro-Québec, chọn đúng công nghệ model.**

### B2. Quyết định đã chốt ngày 28/10 (chủ dự án — sau khi xem lại toàn bộ dataset LineVue, Hydro và vài công ty cùng ngành)
| QĐ | Nội dung | Lý do / bằng chứng |
|---|---|---|
| **164** | **Bộ lớp chuẩn = 7 lớp Hydro-Québec** (melted / welded strands · deposit · broken strands · spaced strands · crushing · long scratch · twisted / bent strands) **+ lớp `other`** gom lỗi hiếm (mốc · discolouration · cracking · corrosion). **Bỏ lớp phụ `surface_dirt`.** `foreign_material` (Phụ lục A) = welded / melted do quá nhiệt. 7 tham số Kinectrics chỉ còn để **đối chiếu khi báo cáo** | số loại lỗi thật trên ảnh < 7 lớp Hydro; mốc / discolouration / cracking / corrosion cực ít; **không có dataset công khai** cho cracking / corrosion / discolouration trên dây dẫn trần (tìm web 28/10, V0) |
| **166** | **Chuẩn nhãn = chuyên gia Hydro**: nhãn Hydro (lớp + mức) **giữ nguyên**, không sửa theo mắt chủ dự án / AI — chỗ thấy khác chỉ ghi **sổ bất đồng**. **Định nghĩa Hydro trên trang dữ liệu mở** (REF-007 §3.3, nguyên văn) = luật gán nhãn. Deposit = "cáp bị ố"; welded / melted = lớp riêng (không phải deposit). Phân biệt deposit **do quá nhiệt** (cháy xém, kim loại chảy, đen – xám; biến đổi vật chất) vs deposit **bao phủ** (keo, cao su, sơn; không biến dạng) chỉ là **thuộc tính phụ** | Gold Hydro do ≥ 4 chuyên gia, 5 vòng đồng thuận; chủ dự án tự duyệt 4 ô "deposit light" của Hydro ra 4 kết quả khác nhau (overheat / crush / deposit / deposit) → sửa bằng mắt sẽ dạy model cái sai của người sửa |
| **167** | **Train theo lớp, không tách mức** (gộp light / important · superficial / partial / deep · partial / complete / extracted); mức gốc **giữ trong dữ liệu**; chỉ số chính + cổng giữ model tính theo lớp | V0: mức **đổi giữa các khung của cùng một vết** — deposit 11 / 39 vết (28 %), spaced 15 / 81, welded 3 / 17 …; vd. một vết deposit: light 11 khung / important 5 khung. Mức không khớp định nghĩa nào: theo kích thước (< / > 1 sợi) thì 89 % box "light" > 1 sợi; theo "che sợi" thì có vết phủ kín sợi vẫn "light" ở mọi khung |
| **168** | **Nhãn LineVue phải chấm lại theo chuẩn Hydro trước khi ghép với Hydro** (nhãn v1.5 do chủ dự án tự định nghĩa, nhất là deposit / mold). Cách: **bảng mẫu chuẩn Hydro** (7 lớp, vết thật) + **bộ phân loại train trên nhãn chuyên gia Hydro gợi ý lớp** cho từng box LineVue → người chỉ duyệt chỗ gợi ý khác nhãn cũ. **Làm sau** — phạm vi + I-gold **chưa quyết (hỏi E10)** | LineVue: mold 269 · deposit 130 · other 66 · discoloration 19 box gán theo định nghĩa riêng |
| **165** | **Đồng bộ dataset ngoài để tăng đa dạng dạng lỗi** (Hydro / LineVue cắt từ video → một vết lặp nhiều khung): mọi ảnh qua cùng chuẩn hoá S1 xoay cáp dọc · S2 cắt dải + lề 25 % · S3 đổi cỡ sợi = 48 px · S4 nền xám / dán nền LineVue · S5 metadata; chép thêm Wire Rope Defects (MIT, cáp thép — nguồn phụ trọng số thấp) | bản thử 20 ảnh (SAM 3 tách dây, đo sợi bằng tự tương quan): chạy được 18 / 20; sợi đo được Hydro 36–38 px · LineVue 72–78 px (khớp số đo cũ 73,5) · HV lines 21–29 · transmission-line 15–31 · Wire Rope 14–31 (đo sợi con); lỗi: LineVue chỉ lấy được đoạn dây trên khung robot, mask cắt mất sợi chĩa ra |

### C. Hiện có — số chính (chi tiết trong tệp đính kèm)
| Mảng | Số (mức) |
|---|---|
| Dữ liệu LineVue | 2.241 ảnh 1920 × 1080 (sạch 2.230); **người đã xét ~230 (~10 %)**; bộ có lớp 212 ảnh / 1.436 box: crushed 533 · long_scratch 337 · mold 269 · deposit 130 · other 66 · shadow 55 · welded 27 · discoloration 19 (V0) · 3 cỡ dây D1 ~140 / D2 ~290 / D3 ~470 px (ảnh có nhãn 13 / 184 / 15) |
| Hydro CableInspect-AD | 4.798 ảnh phòng thí nghiệm, nền xanh, 3.864 box, 193 lỗi vật lý (110 do chuyên gia tạo), 7 loại hình thái + mức; **Kinectrics có giấy phép dùng** (QĐ 161, lời chủ dự án) |
| Dataset ngoài đã gom (CC BY 4.0) | RF100 cable damage (`thunderbolt` 690 box = hồ quang → overheating) · cable-damage-algo (heat_damage; "wear" nghi nhãn tự động) · transmission-line james-hif1g (493 ảnh dây nhôm ngoài trời, 1 lớp "Defect" trộn) · high-voltage-lines (nhãn cấp ảnh) · MPCD drone (licence repo chưa kiểm) |
| Kho train theo lớp v1.6 (§10.8 A) | damage 1.316 box · wear 852 · bird_caging 1.668 (chỉ Hydro) · overheating 1.430 (chưa lọc gần trùng) · **cracking 0 · corrosion 0 · discolouration 0** |
| Gold (§10.8 B) | LineVue: VALID 15 ảnh / 172 vết (dùng nhiều lần) · **I-gold 30 ảnh / 113 vết vẽ mù** (quyết định giữ model) · GT3 24 ảnh (đã đọc 1 lần) · handover50 (khoá) · Hydro: G-579 / G-bal (chuyên gia) · **chỉ 2 / 7 lớp đo được trên gold LineVue** (damage · wear) |
| Zero-shot đã đo | Hydro: Qwen3-VL 2B / 4B box F1 có lớp **0,07 / 0,09** · GPT-6 72,1 · Qwen2.5-VL-3B 22,4 · GPT-4o 7,0 · Grounding DINO 1–9 · SAM 3 chỉ chữ P 10 / R 4 (V0) · LineVue: GPT cắt dải cáp ×2 F1 **0,44** · Qwen 4B **0,07** |
| Model đã train | Hydro: RF-DETR Small trên nhãn chuyên gia F1 có lớp **0,64–0,66 (×9 zero-shot)**; Auto_Label RF-DETR 82–83 (cách chấm khác); 44 box / lớp ≈ GPT-6 · LineVue: RF-DETR **R1-tile** (ô dải cáp, 1 lớp) VALID **R@10 0,52 · P 0,60 · F1 0,56**, ~4 FP / ảnh; **88 % vết có nháp khớp nhưng chỉ 31 % trong top-10** (nút thắt = xếp hạng); gọi tên top-3 0,83 < danh sách cố định 0,97 |
| Pipeline | 9 / 9 bước code (nháp RF-DETR → tên → SAM 3 → CVAT → keep / rollback), ~4,5 s / ảnh, VRAM 1,3 GB; 626 test; **chưa chứng minh nháp nhanh hơn vẽ tay** (chủ dự án thấy chậm hơn) |
| Licence model | RF-DETR Small Apache-2.0 · **SAM 3 = Meta SAM License, đang chỉ dùng nội bộ** · Qwen3-VL apache-2.0 · YOLO / RT-DETR (Ultralytics) AGPL-3.0 |

### D. Những điều Claude (trợ lý thực hiện) đang lo — mô tả chi tiết
| Mã | Lo ngại | Vì sao lo (số / sự kiện) | Hậu quả nếu bỏ qua |
|---|---|---|---|
| **L1** | **Zero-shot quá yếu để "đạt" slide 1** | VLM mở (Qwen) box F1 0,07–0,09 trên cả Hydro lẫn LineVue; GPT tốt hơn (0,44 LineVue) nhưng tốn tiền, dữ liệu khách ra ngoài; SAM 3 chỉ chữ gần như không tìm được | Cổng "đủ tốt?" luôn ra KHÔNG → slide 1 thành "người tự gán" cho mọi lớp — đúng quy trình nhưng không có giá trị tự động |
| **L2** | **Prompt không có định nghĩa của khách** | Kinectrics chỉ có tên 7 tham số; định nghĩa + mức đang lấy từ Hydro (3 / 7 lớp có nguồn) + Claude đề xuất (4 / 7 là V3); prompt rất nhạy (một bản prompt 0 box → bản khác 22,4 %) | Prompt "tốt" trên một tập nhỏ có thể chỉ là dò trúng; khách không kiểm được |
| **L3** | **Kết quả cũ chưa chứng minh tiết kiệm công** | R@10 0,52, ~4 nháp sai / ảnh; chưa đo giờ sửa nháp vs vẽ tay; chủ dự án cảm nhận nháp chậm hơn | Có pipeline chạy được nhưng không có lý do để khách dùng |
| **L4** | **Gold một người, nhỏ, lệch phân bố** | Andy là người gán duy nhất (QĐ 159 — không chuyên gia ngoài) → "gold nội bộ", đồng thuận ≠ đúng; VALID 15 ảnh / 3 video; I-gold gần như không có mold; gold LineVue đo được 2 / 7 lớp; Hydro gold là phòng thí nghiệm | Số đo lạc quan / không ổn định; không chứng minh được 5 / 7 lớp trên dữ liệu khách |
| **L5** | **Mâu thuẫn "toàn bộ Hydro làm nền train" vs "gold theo Hydro"** | Muốn gold Hydro thì phải giữ một phần Hydro không train | Hoặc rò rỉ (train trên gold), hoặc không có gold Hydro |
| **L6** | **Định nghĩa lớp Hydro ≠ thực tế LineVue** | Hydro **không coi vết xước / đổi màu do mòn tự nhiên là lỗi** và có thể bỏ vết rất nhẹ; LineVue: ~95 % crushed hẹp hơn 1 sợi (mức nhẹ) và nhãn có cả mòn tự nhiên; Hydro 7 loại là **hình thái**, Kinectrics 7 tham số là **tình trạng / cơ chế** | Trộn thẳng dạy model **bỏ qua** đúng loại vết LineVue có nhiều nhất; bám Hydro tuyệt đối thì phần lớn nhãn LineVue thành "không phải lỗi" |
| **L7** | **3 / 7 lớp trống: cracking · corrosion · discolouration** | 0 mẫu trong Hydro, LineVue (discoloration 19 box chưa xác nhận) và mọi dataset ngoài đã khảo sát (corrosion / crack có ở ống, mối hàn — không phải dây); cracking có thể **không thấy** ở độ phân giải hiện tại | Không train, không đo được → báo cáo cho khách thiếu 3 / 7 tham số |
| **L8** | **Khoảng cách miền Hydro → LineVue** | Model Hydro chạy thẳng trên LineVue: 125 / 137 box **ngoài cáp**; kho ảnh lành Hydro làm F1 giảm ~60 %; sợi LineVue to gấp ~2 lần, cáp dọc vs ngang, nền ngoài trời vs xanh; **chưa thử** chuẩn hoá + pretrain + fine-tune | Đầu tư chuẩn hoá Hydro có thể không đem lại gì |
| **L9** | **"Mọi cỡ dây" chưa đo được** | D1 / D3 chỉ 13 / 15 ảnh có nhãn; loại dây không biết; tỉ lệ dây / sợi LineVue D2 ~3,9 không khớp ACSR tròn chuẩn nào (V3); đề xuất chuẩn hoá theo bề rộng sợi (48 px) **chưa kiểm** | Model có thể tốt ở D2, hỏng ở dây khác mà không ai biết |
| **L10** | **Chọn công nghệ** | RF-DETR đang thắng mọi thứ đã thử (YOLO, GPT, Mask2Former làm detector, N3); RT-DETR cải tiến (bài Sensors 2026) chỉ +1 điểm không ý nghĩa, không công bố code, chia dữ liệu nghi rò rỉ; **SAM 3 là điểm chặn licence khi giao khách**; SAM hỏng với vết mảnh dài (IoU ~0,33) | Đổi model tốn công mà không giải nút thắt (xếp hạng, dữ liệu); hoặc giao khách một pipeline có SAM 3 không được phép |
| **L11** | **Chất lượng dataset ngoài** | Roboflow xuất kèm ảnh tăng mẫu (×2,4–4,9); "wear" của bộ algo 1.182 = 1.182 = 1.182 box (nghi nhãn tự động); RF100 có thể nhiều khung video cùng một vết; licence MPCD chưa kiểm | Đếm "đủ" sai, rò rỉ train ↔ kiểm |
| **L13** | **Nhãn LineVue hiện có không cùng chuẩn với Hydro (QĐ 168)** | 1.436 box LineVue gán theo định nghĩa v1.5 riêng (mold 269 · deposit 130 · other 66 · discoloration 19); **cả VALID / I-gold / GT3 cũng theo v1.5**; chấm lại cần người duyệt + bộ phân loại train trên Hydro (lệch miền L8) | Ghép thẳng → model học hai chuẩn trộn nhau; train chuẩn Hydro mà chấm trên I-gold v1.5 → thước lệch chuẩn |
| **L14** | **Mức (light / important…) không học được ở mức khung (QĐ 167)** | mức đổi giữa các khung của cùng vết (deposit 28 % vết); không khớp định nghĩa kích thước lẫn "che sợi" (V0) | Khách cần mức để ưu tiên sửa chữa, nhưng model chỉ báo được lớp |
| **L15** | **`other` gom 4 tham số Kinectrics (corrosion · cracking · discolouration + mốc)** | 3 / 7 tham số khách nêu không có lớp riêng; mẫu cực ít | Báo cáo cho khách không tách được 3 tham số; `other` lẫn nhiều thứ khác nhau khó học |
| **L12** | **Thước đo** | Luật "chạm" thưởng box to (×4,6–6,3 diện tích); thước nhỏ; số mAP@0,5 trong bài báo không so được với thước của dự án | Chọn sai nhánh model; báo khách số không lặp lại được |

### D2. Kế hoạch chính Claude đề xuất — làm gì trước (để bạn phản biện ở E7)
Nguyên tắc: **thước trước, model sau**; mỗi bước có **luật thắng ghi trước khi chạy**; đổi một yếu tố mỗi lần; không đọc gold quyết định (I-gold) để chọn cấu hình.
| Ưu tiên | Việc | Đạt phần nào của đề bài lần 2 | Tiêu chí xong | Ai / chi phí |
|---|---|---|---|---|
| **P1** | **Chốt thước + gold:** dựng VALID v2 (+7 vết rà lại) · chốt chính sách gold Hydro (gold-lock ngoài train, E3.3) · kế hoạch gold cho lớp chưa có trên ảnh khách | slide 1 "dựng gold" · slide 2 "giữ nếu tốt hơn trên gold" | VALID v2 khoá (sha256); quy tắc gold ghi thành QĐ | Claude CPU · Andy duyệt |
| **P2** | **Bộ lớp ĐÃ CHỐT (QĐ 164 / 166 / 167): 7 lớp Hydro + `other`, train theo lớp** → còn: luật gán nhãn = định nghĩa Hydro nguyên văn + bảng mẫu chuẩn · **chấm lại nhãn LineVue theo chuẩn Hydro (QĐ 168, E10)** · quyết vết mòn tự nhiên (E4.2) — **khoá luật trước lần đọc I-gold đầu** | slide 1 "định nghĩa lớp" | bảng mẫu chuẩn + nhãn LineVue chuẩn Hydro + prompt từng lớp có phiên bản | Claude soạn + bộ phân loại gợi ý · Andy duyệt chỗ khác |
| **P3** | **Stage 0 zero-shot + prompt có cổng "đủ tốt" theo lớp** trên gold-dev (Hydro G-579 + LineVue VALID v2): Qwen3-VL tại chỗ (benchmark tốc độ / VRAM — slide 3) + RF-DETR few-shot trên ảnh mẫu (+ GPT nếu có ngân sách) → mask SAM 2 / SAM 3 | **slide 1 + slide 3** (yêu cầu cốt lõi của Andy) | bảng theo lớp: PASS / FAIL / INCONCLUSIVE + giây / ảnh + VRAM | Claude GPU ~1 ngày máy · 0–nhỏ USD |
| **P4** | **Dữ liệu:** lọc gần trùng RF100 / algo + quy đổi `overheating` · chuẩn hoá Hydro (hướng, dải cáp, cỡ sợi, nền) · Andy xem mẫu transmission-line (corrosion / discolouration?) | dữ liệu cho Stage 2 | bảng lớp × nguồn sau lọc trùng (vết độc lập) | Claude CPU · Andy ~1 giờ xem mẫu |
| **P5** | **Model nền + sửa xếp hạng:** N0 (R1-tile hiện tại) vs N1 (pretrain Hydro → fine-tune LineVue) vs N2 (học chung); rerank nháp offline (EXP-062) | slide 2 "train model riêng" | luật thắng: ΔR@10 ≥ +0,05 trên VALID, cùng chiều ≥ 4 / 5 phần kiểm chéo, FP / ảnh ≤ +1 | Claude GPU · 0 USD |
| **P6** | **Micro-pilot đo giờ công**: sửa nháp vs vẽ tay (6 ảnh có tính giờ) → quyết deploy nội bộ | giá trị thực cho khách (công cụ phải nhanh hơn vẽ tay) | giờ / ảnh hai cách + số vết sót | Andy ~1–1,5 giờ |
| **P7** | **Vòng Stage 1 → Stage 2 trên LineVue** (lô ảnh chưa xét, train lại khi đến hạn, giữ nếu tốt hơn trên I-gold) + đào ảnh LineVue chưa xét cho lớp trống | slide 2 trọn vòng | 1 vòng KEPT / REJECTED có sổ | Andy + Claude |
**Không làm lúc này:** đổi detector (RT-DETR…), SAM 3 cho bản giao khách (licence), synthetic vết (đã âm tính), mở rộng drone (MPCD giữ riêng).

**Cùng kế hoạch, xếp theo nhóm việc** (thứ tự nhóm = thứ tự ưu tiên; mỗi dòng ghi bước P tương ứng):
| Nhóm việc | Làm cụ thể | Bước | Đầu ra |
|---|---|---|---|
| **1. Chuẩn hoá gold** | VALID v2 (thêm 7 vết rà lại, sửa box) · tách **gold-dev / gold-lock** cho cả Hydro và LineVue · quy tắc đọc gold (một lần / có sổ) · vẽ lại mù ~10 % sau ≥ 1 ngày để đo đồng thuận một người · mức "nhẹ / nặng" theo bề rộng sợi trên mọi box gold · kế hoạch gold cho lớp chưa có trên ảnh khách | P1 | bộ gold khoá sha256 + bảng lớp × gold đo được |
| **2. Chuẩn hoá lớp** | ~~Class Card v1.6 theo 7 tham số Kinectrics~~ → **7 lớp Hydro + `other` (QĐ 164 / 166 / 167, đã chốt)** · bảng mẫu chuẩn Hydro theo lớp · chấm lại nhãn LineVue v1.5 → chuẩn Hydro (QĐ 168) · quyết vết mòn tự nhiên · bảng gộp lớp Hydro → 7 tham số Kinectrics khi báo cáo · prompt từng lớp có phiên bản | P2 | bảng mẫu + nhãn LineVue chuẩn Hydro + bảng gộp báo cáo + prompt |
| **3. Chuẩn hoá dataset** | **ảnh**: xoay cáp về một hướng · cắt dải cáp + lề · đổi cỡ theo bề rộng sợi (48 px) · nền (xám / dán nền) · **nhãn**: box xoay → khung bao đúng · quy đổi lớp các bộ ngoài · **chia**: theo lỗi vật lý / sự kiện + vùng đệm, ảnh gốc Roboflow đi cùng nhau · **lọc gần trùng** · **cân bằng** theo lỗi vật lý (≤ 3 khung / lỗi, lặp mẫu lớp hiếm, cân nguồn) | P4 | kho train chuẩn + metadata (`nguon`, `nhom_day`, `soi_px`, `he_so`) |
| **4. Tìm / bổ sung dataset** | lọc + quy đổi RF100 thunderbolt → `overheating` · Andy xem mẫu transmission-line (corrosion / discolouration?) rồi vẽ lại · **đào ~2.000 ảnh LineVue chưa xét** cho lớp trống · tìm dataset công khai mới có cracking / corrosion / discolouration trên dây (E6.2) · hỏi Kinectrics loại dây / ảnh thêm (nếu được) | P4, P7 | bảng lớp × nguồn sau bổ sung |
| **5. Thử nghiệm** | **T1** Stage 0 zero-shot + prompt theo lớp (Qwen3-VL tại chỗ · RF-DETR few-shot · GPT nếu có ngân sách) + benchmark Qwen (giây / ảnh, VRAM) — slide 1 + 3 · **T2** xếp hạng lại nháp RF-DETR (offline, CPU) · **T3** model nền N0 / N1 (Hydro pretrain) / N2 (học chung) · **T4** chuẩn hoá cỡ sợi / nền có lợi không · **T5** (tuỳ chọn) RT-DETR R18 đối chứng | P3, P5 | mỗi thử nghiệm một README có luật thắng ghi trước + kết quả theo lớp / cỡ dây |
| **6. Đo giá trị cho khách** | micro-pilot giờ công sửa nháp vs vẽ tay → deploy nội bộ → vòng Stage 1 / 2 trên LineVue | P6, P7 | giờ / ảnh hai cách · một vòng KEPT / REJECTED |

### E. Cần tư vấn cụ thể (trả lời theo mã)
**E1 — Đạt đề bài lần 2 (zero-shot + prompt)**
- **E1.1** Với số ở §C, "đạt slide 1" nên hiểu là gì? (A) zero-shot phải tự đạt ngưỡng chất lượng · (B) đạt = **quy trình** có cổng chấm trên gold và chọn đúng nhánh (kể cả "người gán") · (C) zero-shot chỉ cần đủ làm **ảnh mẫu / nháp đầu** rồi chuyển nhanh sang model train (few-shot ~44 box / lớp ≈ GPT). Đề xuất **ngưỡng "đủ tốt"** cụ thể (chỉ số, giá trị, cách tính) và nguồn.
- **E1.2** Cách **viết prompt** khi khách chỉ có tên lớp: dùng định nghĩa Hydro + Phụ lục A? thêm ảnh mẫu (exemplar) vào prompt? prompt theo lớp hay một prompt nhiều lớp? cắt dải cáp phóng to? — nêu kỹ thuật có bằng chứng (link).
- **E1.3** Làn zero-shot nên dùng: GPT (khi dữ liệu được phép) · Qwen3-VL tại chỗ (2B / 4B / 8B — vừa 6 GB?) · **SAM 3 chữ + ảnh mẫu** · Grounding DINO / OWL / Florence-2 / model open-vocabulary khác · **RF-DETR few-shot trên ảnh mẫu** — chọn tối đa 2 làn, vì sao.
- **E1.4** "Đánh giá Qwen tại chỗ" (slide 3) nên báo những số gì để khách chấp nhận?

**E2 — Tận dụng kết quả cũ**
- **E2.1** Trong các kết quả §C, cái nào **giữ nguyên làm nền**, cái nào **bỏ**? (R1-tile, ô dải cáp, gọi tên ảnh mẫu, SAM 3 M0, kho ảnh lành, GPT chia đoạn…)
- **E2.2** Nút thắt R1-tile là **xếp hạng** (88 % có nháp khớp, 31 % trong top-10): cách nào rẻ nhất để sửa (hiệu chỉnh điểm theo ô, hạn mức nháp / ô, rerank bằng đặc trưng phụ, NMS khác, K động)?
- **E2.3** Đo **giờ công sửa nháp vs vẽ tay** thế nào cho đúng với một người gán (thiết kế micro-pilot, số ảnh, chống thiên lệch học)?

**E3 — Gold dataset**
- **E3.1** Gold "nội bộ" một người: cần thêm gì tối thiểu để **đáng tin cho khách** (vẽ lại mù sau ≥ 1 ngày, AI làm người thứ hai chỉ gắn cờ, mẫu đôi, kappa / IoU đồng thuận…)? Ngưỡng nào?
- **E3.2** Cỡ gold cần cho từng lớp để đo recall với KTC chấp nhận được (Wilson: 50 vết → [0,67; 0,89] quanh 0,80) — đề xuất số vết / lớp, số video / khối độc lập.
- **E3.3** Mâu thuẫn L5: (A) giữ gold-lock Hydro ngoài train khi chọn cách làm, model cuối train lại toàn bộ · (B) k-fold theo lỗi vật lý như bài Hydro · (C) khác.
- **E3.4** Lớp không có trong gold LineVue (bird_caging, overheating, …): chấp nhận đo **chỉ trên Hydro / dữ liệu ngoài**, hay bắt buộc có gold trên ảnh khách?

**E4 — Bộ lớp (đã chốt 7 lớp Hydro + `other` — §B2): các điểm còn mở**
- **E4.1** **Tên lớp:** giữ đúng tên Hydro (`deposit`, `melted_strands` / `welded_strand`, …) hay đổi sang chữ Kinectrics (vd. `overheating`)? Đề xuất của chúng tôi: **giữ tên Hydro** + cột "tham số Kinectrics tương ứng" để gộp khi báo cáo. Bảng gộp 7 lớp Hydro → 7 tham số Kinectrics nên thế nào (vd. melted + một phần deposit → overheating; broken / crushing / spaced / twisted → damage / bird caging; long scratch → wear)?
- **E4.2** Vết **mòn tự nhiên / đổi màu nhẹ** (Hydro không tính là lỗi, LineVue có nhiều): (A) theo Hydro — không vẽ · (B) vẽ nhưng không tính chỉ số chính · (C) vẽ và tính.
- **E4.3** **Lớp `other`** (mốc · discolouration · cracking · corrosion — cực ít mẫu): (A) **không tính** chỉ số chính / cổng giữ model, máy vẫn vẽ và người vẫn gán (đề xuất của chúng tôi) · (B) tính như lớp thường · (C) nhãn cấp ảnh / cấp đoạn thay vì box. Một lớp gom nhiều thứ khác nhau có làm model học kém các lớp chính không?
- **E4.4** **Deposit do quá nhiệt vs deposit bao phủ** (§B2 QĐ 166 — thuộc tính phụ): có đáng ghi thuộc tính này ngay khi gán (thêm công) không? Ranh giới với **melted / welded** (cả hai có kim loại chảy): đề xuất của chúng tôi — melted = kim loại sợi chảy (lồi lõm, rỗ, giọt đông, sáng bạc; mức superficial của Hydro "sợi còn tách rời" vẫn là melted); deposit quá nhiệt = lớp cháy xém đen – xám phủ trên sợi còn nguyên hình. Đúng / sai?
- **E4.5** **Mức (QĐ 167 — không train theo mức):** sau này nếu khách cần mức để ưu tiên sửa chữa, nên lấy mức thế nào: (A) mức đa số theo **từng vết** (qua các khung) · (B) model phụ phân loại mức trên crop · (C) quy tắc đo được (diện tích / % sợi bị che) thay nhãn mức của Hydro · (D) bỏ mức.
- **E4.6** Bóng (`shadow`), khung robot: giữ làm vùng bỏ qua / mẫu âm thế nào để model bớt báo nhầm mà không tốn công vẽ?

**E5 — Công nghệ model**
- **E5.1** Detector chính: (A) **giữ RF-DETR Small** (Apache-2.0, đang tốt nhất trong dự án) · (B) thử RT-DETR / DCGD-RTDETR · (C) RF-DETR lớn hơn / độ phân giải cao hơn (6 GB) · (D) khác. Có bằng chứng ngoài nào cho thấy đổi detector đáng hơn sửa dữ liệu / xếp hạng?
- **E5.2** Mask: SAM 3 (licence Meta — chặn giao khách) · SAM 2 (Apache-2.0) · **Mask2Former / RF-DETR-Seg train** · vết mảnh dài không tự động — chọn gì cho bản giao khách?
- **E5.3** Hydro làm nền: (A) pretrain Hydro (đã chuẩn hoá hướng, dải cáp, cỡ sợi, nền) → fine-tune LineVue · (B) học chung cân bằng 1 : 1 · (C) không dùng Hydro để train, chỉ để định nghĩa + kiểm. Dự đoán của bạn + thí nghiệm rẻ nhất phân xử.
- **E5.4** Chuẩn hoá tỉ lệ / nền (RPT-036 §2c–§2d): theo **bề rộng sợi** hay theo mm? nền xám trung tính hay dán nền ngẫu nhiên? Có nguồn nào cho ảnh kiểm tra dây?

**E6 — Dữ liệu: cân bằng + tăng số lượng**
- **E6.1** Cân bằng theo **lỗi vật lý** (≤ 3 khung / lỗi), lấy mẫu lặp lớp hiếm, cân nguồn Hydro : LineVue — đúng không, thiếu gì?
- **E6.2** Dataset công khai nào (link, licence) có **cracking / corrosion / discolouration trên dây dẫn trần** hoặc gần miền (dây nhôm bện, cận cảnh)? *Chúng tôi đã tìm (28/10, Roboflow / Kaggle / IEEE DataPort / Mendeley / GitHub / nguồn tiếng Trung): **không có**; gần nhất: Roboflow `wirerope` (rust / broken wire, cáp thép) · `rust-detection-powerline` (chưa rõ dây hay phụ kiện) · InsPLAD (corrosion trên phụ kiện) · Power-equipment-image-dataset (MIT: `dx_dg` đứt sợi · `dx_sg` tở sợi · `gydxjd_fh` mối nối quá nhiệt). Chỉ nêu nguồn khác những nguồn này.*
- **E6.4** Đồng bộ dataset ngoài (QĐ 165, §B2): chuẩn hoá theo **bề rộng sợi** đúng không khi cáp thép (Wire Rope) có tao + sợi con, và ảnh nhỏ phải phóng ×1,5–3,2? Nên **loại ảnh** theo luật gì (không đo được sợi · mask nhỏ · phóng > ×3)? Đếm "đa dạng" theo **vết độc lập** thế nào?
- **E6.3** Synthetic / augmentation cho lớp trống có đáng không (dự án cũ: copy-paste vết tổng hợp **âm tính** −1,4 / −0,4; xoay, độ sáng âm tính)? Nếu có, cách nào có bằng chứng?

**E7 — Thứ tự và tiêu chí xong**
- **E7.1** Phản biện **kế hoạch P1–P7 và 6 nhóm việc ở §D2** (chuẩn hoá gold · chuẩn hoá lớp · chuẩn hoá dataset · tìm dataset · thử nghiệm · đo giá trị): thứ tự đúng chưa? bỏ / thêm / gộp bước nào? Nếu chỉ làm được **5 việc** trong 2–4 tuần (một người gán, 1 GPU 6 GB) để đạt đề bài lần 2 thì là những việc nào, tiêu chí xong của từng việc?
- **E7.2** Điều gì bạn thấy **chúng tôi đang làm sai / thiếu** mà không có trong danh sách lo ngại §D?

**E8 — Tổ chức dự án: LineVue_new phát triển tiếp trong repo LineVue_Label hay tách riêng?**
Bối cảnh: repo LineVue_Label (LVL) đã có hệ thống hồ sơ kiểu ISO (SRS, FID, EXP, RPT, QĐ, sai sót), code pipeline 9 / 9 bước + 626 test, cấu hình **theo dự án** (`hydro_sim`, `linevue` — lớp, gold, nguồn nháp khai trong cấu hình), luật hiện hành viết cho giai đoạn trước (vd. "Hydro chỉ làm dữ liệu thử" — đã đổi bằng QĐ). Lần trước chuyển từ dự án cũ (Auto_Label) sang LVL tốn nhiều phiên và phát sinh nhiều sai sót khi chép.
- **E8.1** Chọn: (A) **tiếp trong LVL**, giai đoạn mới là phiên bản yêu cầu mới (SRS / FID mới, mốc tag git) · (B) **tách repo mới** LineVue_New, chép code + hồ sơ cần thiết · (C) **trong LVL nhưng là dự án mới** (`projects/linevue_v2` + cấu hình / gold / lớp riêng, dùng chung lõi code và test) · (D) khác. Tiêu chí: truy vết yêu cầu, không mất test / luật, không rò dữ liệu giữa dự án, công chuyển đổi, rõ ràng khi bàn giao khách.
- **E8.2** Nếu tách: tối thiểu phải mang theo gì (code, test, hồ sơ, dữ liệu, quyết định) và làm sao tránh lặp lỗi chuyển đổi lần trước?

**E9 — Quy trình công nghệ (lưu đồ): giữ lưu đồ hiện tại của LineVue_Label hay thiết kế mới tốt hơn?**
*Lưu đồ hiện tại (đã code 9 / 9 bước, bám 3 slide James):* định nghĩa lớp → gold (vẽ mù) → **Stage 0**: nguồn nháp (nay là RF-DETR R1-tile trên ô dải cáp; trước là VLM + bản đồ bất thường) → tên gợi ý (ảnh mẫu) → SAM 3 mask → OBB → CVAT người sửa → **Stage 1** lô ảnh (chọn phân tầng theo video, canary vẽ mù) → **Stage 2** train RF-DETR trên nhãn đã duyệt → đăng ký ứng viên → **giữ / bỏ** trên I-gold (sổ ứng viên, tối đa 3 lần đọc) → rollback / giám sát / luật dừng.
*Các phương án thiết kế mới đã nghĩ tới (chưa chọn):* **(B1)** lưu đồ tối ưu 18 điểm từ dự án cũ — nhiều làn zero-shot chọn theo lớp, PASS mạnh của few-shot thì vào thẳng Stage 2, chọn lô theo ca khó (≤ 3 khung / lỗi), train lại khi đủ N **hoặc** tỉ lệ sửa tăng, giữ model khi **không lớp nào tụt**, có điểm dừng + gói bàn giao (RPT-036 §11 T15) · **(B2)** "model trước": train model nền trên Hydro + dữ liệu ngoài đã chuẩn hoá → nháp ngay từ đầu cho mọi lớp có dữ liệu, zero-shot chỉ cho lớp mới hoàn toàn · **(B3)** học chủ động: model chọn ảnh khó / không chắc để người gán trước · **(B4)** hai tầng nhãn: box vết cho lớp đếm được + nhãn **cấp ảnh / cấp đoạn** cho tình trạng bề mặt (discolouration, corrosion, bẩn).
- **E9.1** Chọn: (A) **giữ lưu đồ hiện tại**, chỉ sửa chỗ yếu (xếp hạng nháp, danh sách lớp cố định) · (B) **thiết kế mới** — ghép những phương án nào (B1–B4 hoặc của bạn) · (C) giữ khung slide James nhưng **thay nguồn nháp Stage 0** bằng model nền (B2). Tiêu chí: vẫn **đúng đề bài lần 2** (zero-shot + prompt ở cold start, Stage 1 / 2, giữ nếu tốt hơn trên gold), tiết kiệm giờ người gán, đo được, không phá phần đã code / test.
- **E9.2** Vẽ (bằng chữ / sơ đồ khối) lưu đồ bạn đề xuất, đánh dấu chỗ nào **khác** lưu đồ hiện tại và bằng chứng cho mỗi chỗ khác.

**E10 — Chấm lại nhãn LineVue theo chuẩn Hydro (QĐ 168 — làm sau, cần tư vấn trước)**
- **E10.1** **Phạm vi:** (A) lớp mơ hồ trước (deposit · mold · welded · other · discoloration ~511 box), crushed / long_scratch quy đổi thẳng + kiểm mẫu ~50 · (B) tất cả 1.436 box + tìm thêm vết Hydro mà LineVue chưa vẽ (spaced / broken / bent) · (C) khác.
- **E10.2** **I-gold** (30 ảnh / 113 vết vẽ mù, **chưa đọc lần nào**, dùng quyết định giữ model) và VALID / GT3 đang theo chuẩn v1.5: (A) chấm lại mù theo chuẩn Hydro **trước lần đọc đầu**, khoá bản v2 · (B) giữ nguyên, chấp nhận thước lệch chuẩn · (C) bỏ, dựng I-gold mới theo chuẩn Hydro từ ảnh chưa xét. Rủi ro rò rỉ / thiên lệch của mỗi cách?
- **E10.3** **Bộ phân loại gợi ý train trên nhãn chuyên gia Hydro** (crop vết → 7 lớp + `other`): kiến trúc rẻ nhất trên 6 GB (DINOv2 + logistic? RF-DETR head? CLIP few-shot?) · xử lý lệch miền Hydro (phòng thí nghiệm, nền xanh, sợi ~36 px) → LineVue (ngoài trời, sợi ~75 px) — chuẩn hoá S1–S5 trước có đủ không? · ngưỡng nào thì **chỉ đưa người duyệt chỗ khác nhãn cũ** mà không bỏ sót? · cách chống **thiên lệch tự động hoá** (người theo gợi ý máy).
- **E10.4** Nhãn Hydro có chỗ **chuyên gia có vẻ sai** (vd. một vết ghi deposit trông như crushing): QĐ 166 giữ nguyên + ghi sổ bất đồng — đúng không, hay nên loại vết đó khỏi train / gold?

## 2. Bảng đối chiếu (Claude điền khi có trả lời — mỗi ý một dòng)
| Mã câu | Pilot | Grok | GPT | Claude kiểm (V0–V3) | Nhận / không |
|---|---|---|---|---|---|
| **Phần 1** (v0.8; bản lưu `LVL-CONS-051/{pilot,grok,gpt}_phan1_v08.md`; Pilot v0.4: `pilot_phan1_v04.md`) | | | | | |
| E1.1 đạt slide 1 | B (+C) | B | B; tách "quy trình đạt" / "model đạt" | V0: đúng sơ đồ slide 1 (có nhánh "NO → people label") | **Nhận B** (3 / 3) + tách hai loại nghiệm thu (GPT) |
| E1.1 ngưỡng cổng | R 0,60 · P 0,40 + giờ < 80 % | R@10 0,40 · P 0,50 | R 0,90 · P 0,80 + giờ −20 % | cả 3 nói **không có nguồn ngành** (V3); ngưỡng GPT quá cao cho cổng nháp | **Chưa nhận** — chốt sau P6 (Andy) |
| E1.1 xếp model hiện tại | INCONCLUSIVE | **PASS** | FAIL | V0: 0,52 / 0,60 là RF-DETR **đã train**; zero-shot Qwen 0,07–0,09 → FAIL; Pilot / Grok nhầm (câu hỏi v0.8 không ghi rõ — lỗi của Claude) | Nhận GPT |
| E9.0 đủ đạt đề bài chưa | chưa | chưa | chưa; Stage 0 dùng RF-DETR ≠ "VLM finds items" | V0 đúng (all.jpg) | **Nhận** (3 / 3) |
| E9.0 sửa tối thiểu | bỏ gọi tên ảnh mẫu · sửa xếp hạng · P6 · thay SAM 3 | như Pilot + thay SAM 3 trước bàn giao | như trên + tách đo model / đo người dùng | V0: 0,83 < 0,97; 88 % / 31 %; SAM 3 licence Meta | **Nhận** |
| E7.1 (a) thứ tự | P6 trước P5 | P2 song song / trước P1 · P6 sớm | P6 gộp vào P7 (muộn) | P2 trước gold: hợp QĐ 168 | Nhận P2 ∥ P1; **P6 sớm** (2 / 3) |
| E7.1 (b) 5 việc | P1 P2 P3 P6 P7 | P3 P1 P2 P6 P7 | P1 P2 P3 P5 P7 | chung P1 P2 P3 P7; Pilot / Grok bỏ P5 nhưng khuyên sửa xếp hạng (mâu thuẫn) | Nhận P1 P2 P3 P7 + **P6** (đề xuất); rerank offline CPU chạy song song — Andy quyết |
| E7.1 P4 | hoãn | hoãn | hoãn toàn diện, làm phần tối thiểu | trái QĐ 165 | Đề xuất **thu hẹp QĐ 165** (lọc trùng + chia đúng trước) — Andy quyết |
| E7.1 (c) tiêu chí xong | chung | cụ thể (sha256, ≥ 50 box, ACCEPT / EDIT / DELETE / ADD) | cụ thể + tái lập evaluator, không rò rỉ | — | Nhận Grok + GPT |
| E7.1 (d) 6 epic | đồng ý, tiêu chí "freeze" | đồng ý + tiêu chí | đồng ý + **EP6 chặn phát hành** khi chưa rõ licence | — | **Nhận** 6 epic + tiêu chí GPT / Grok |
| E8 tổ chức | C | C + test chặn lẫn dự án | C + 6 test hồi quy | V0: repo có cấu hình theo dự án | **Nhận C** (3 / 3) |
| E7.2 điểm mù | dừng gán · khai tử lớp · recall theo sự kiện · khoá KPI | mask thay SAM 3 · báo theo D1 / D2 / D3 | rò rỉ khung video · định nghĩa `other` (lỗi ngoài taxonomy vs chưa xác định) · lệch miền · gold một người · giờ công · lớp hiếm · licence · nguồn gốc model · bộ kiểm khoá · phát hiện vs chẩn đoán | đã có trong repo: chia theo vết vật lý, kiểm provenance (D9), giới hạn 3 lần đọc | Nhận ý mới; đánh dấu "đã có" cho 3 ý |
| Thí nghiệm giờ công | 3 + 3 ảnh khác nhau | 6 ảnh | cùng nhóm ảnh, có ảnh khó + ảnh không lỗi | ảnh khác nhau → không so được | Nhận cách GPT (cùng ảnh, đảo thứ tự) |
| Link nguồn | 0 | 0 | có tên nguồn (link mất khi dán) | chưa kiểm link GPT | — |
| **Phần 2** (v0.8; bản lưu `LVL-CONS-051/{pilot,grok,gpt}_phan2_v08.md`; đánh giá từng ý: [DANH_GIA_PHAN_2.md](LVL-CONS-051/DANH_GIA_PHAN_2.md)) | | | | | |
| E9.1 chọn | C* (C + B4 nhẹ + luật B1) | C (hai nguồn nháp song song) | C có điều kiện (A 20 · B 13 · C 19 / 25) | 3 / 3 hướng C; Pilot / Grok hiểu A = zero-shot (sai — lỗi câu hỏi) | **Nhận C có điều kiện** |
| E9.1 chỗ sai của Claude | zero-shot bị làm yếu · B4 làm đủ quá sớm | B2 chưa đo LineVue · B4 phức tạp · chưa có luật "zero-shot thắng model nền" | F1 Hydro ≠ R@10 LineVue (khác phép đo) · B4 cần khách xác nhận · model nền không mặc định PASS | đều đúng | **Nhận** |
| E9.2 lưu đồ | model nền ở Stage 0, thứ tự lạ | hai nguồn song song → chọn tốt hơn | có nhánh dự phòng khi model nền không đạt | khớp lựa chọn (3 / 3) | Nhận Grok + nhánh dự phòng GPT |
| E9.3 thí nghiệm | 12 ảnh 6 / 6 khác nhau | 40–50, chấm gold khoá; hai luật thắng khác nhau | 30–50 phân tầng, đảo thứ tự, gold dev | Pilot / Grok lỗi phương pháp | **Nhận GPT** + thêm nhánh vẽ tay (P6) |
| E9.3 luật thắng | giờ −20 %, bỏ sót ≤ +10 % | giờ −25 %, R@10 ≥ −0,03 | trung vị giờ −20 %, không giảm recall lớp trọng yếu, nhánh INCONCLUSIVE | V3 cả 3 | Nhận −20 % (GPT) |
| E9.4 phá đề bài | không nếu trình bày đúng | có rủi ro; câu trình bày "zero-shot không bị bỏ, chỉ không còn là nguồn duy nhất" | có thể nếu sai; bảng kiểm từng slide + 3 câu hỏi khách cho B4 | — | Nhận câu Grok + bảng GPT |
| Thứ tự B | — | — | B2 → B4 → B3 → B1 | — | **Nhận** |
| Số sai | — | "mold / deposit 31–50 % box" (V0: 28 %) · còn `surface_dirt` | — | — | ghi |
| **Bổ sung 1** (đính chính số liệu; `LVL-CONS-051/pilot_bo_sung1.md`) | A = baseline nghiêm túc, C = giả thuyết; 0,52 / 0,60 = baseline lịch sử v1.5; thí nghiệm A / C đợi VALID v2 chuẩn Hydro; P1 → P2 → P3 → P6 → P5 | rút PASS → chưa xếp được; chỗ chưa đạt slide 1 = chưa có cổng zero-shot chính thức + chưa đo trên chuẩn Hydro; C = giả thuyết V3; P1 + P2 điều kiện tiên quyết cứng (`grok_bo_sung1.md`) | **không dùng VALID v1.5 làm gold mới**; dựng gold theo Hydro + đo lại A trước; A / C khác model + số lớp + hệ nhãn (`gpt_bo_sung1.md`) | đúng; thiếu: A 1 lớp → chấm vị trí không phân lớp; lẫn P3 với đo lại A; bỏ P7 | **3 / 3: chấm lại gold (VALID) theo Hydro trước** + đo lại A — Nhận (chờ Andy duyệt đưa CT-105 lên trước) |

## 3. Kết luận + việc
### Kết luận Phần 1 (nháp — chờ Andy duyệt 5 điểm)
**Đánh giá chung:** GPT nắm bối cảnh tốt nhất (phân biệt model đã train / zero-shot, thấy Stage 0 lệch slide) · Grok cụ thể nhất về tiêu chí xong nhưng kết luận PASS sai · Pilot trung thực về ngưỡng, ý E7.2 tốt, nhưng E9.0 tô quá. Chi tiết: [LVL-DAY-20261028](../daily/2026-10/LVL-DAY-20261028.md) §3–§6.
**Phương án chọn (đề xuất Claude):** giữ khung James, sửa tối thiểu cho 2–4 tuần: P1 ∥ P2 → P3 (chấm trên gold dev) → **P6 sớm, ngắn** (cùng ảnh hai cách) → P7; song song không tốn người: rerank offline · P4 thu hẹp · số ảnh cho ô "Enough labels to train?". Lưu đồ Claude (C = khung James + model nền + hai tầng nhãn) **chỉ là giả thuyết** — phản biện ở Phần 2, chuyển khi thí nghiệm phân xử thắng + James đồng ý dùng Hydro / dữ liệu ngoài.
**Cần Andy quyết:** (1) việc thứ 5 = P6 hay P5 · (2) thu hẹp QĐ 165 · (3) ngưỡng cổng chốt sau P6 · (4) hỏi James: dùng Hydro / dữ liệu ngoài để train + số ảnh "Enough labels to train?" · (5) gửi Phần 2.

### Kết luận Phần 2 (nháp — chờ Andy)
**3 / 3 AI chọn hướng C (lưu đồ Claude) có điều kiện; không ghép đủ B1–B4.** Phương án chọn: giữ khung James · zero-shot chạy thật ở cold start, hiện rõ trong báo cáo · model nền (pretrain Hydro) làm nguồn nháp Stage 0 **chỉ khi qua cổng LineVue**, có nhánh dự phòng · thử B2 → B4 → B3 → B1 · quyết bằng **thí nghiệm phân xử gộp P5 + P6** (30–50 ảnh phân tầng, đảo thứ tự, ba nhánh vẽ tay / A / C, chấm gold dev, thắng = trung vị giờ −20 % + không giảm recall lớp trọng yếu) · B4 hỏi khách 3 câu trước. Đánh giá từng ý: [DANH_GIA_PHAN_2.md](LVL-CONS-051/DANH_GIA_PHAN_2.md). Phân tích: [LVL-DAY-20261028 §7–§8](../daily/2026-10/LVL-DAY-20261028.md).
**Cần Andy quyết:** (1) duyệt C có điều kiện + thí nghiệm phân xử (README trước khi chạy) · (2) thu hẹp QĐ 165 · (3) hỏi James: Hydro / dữ liệu ngoài để train · số ảnh "Enough labels to train?" · B4 · (4) gửi Phần 3.
**Sửa câu hỏi các phần sau:** ghi rõ A = RF-DETR đã train trên LineVue (không phải zero-shot); bộ lớp đã bỏ `surface_dirt`.

## 4. Không nhận — vì sao (để lần sau không hỏi lại)
(chưa có)

## 5. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.11 | 2026-10-28 | Andy #2126 "đề bài ghi kết quả linevue nhưng không ghi là trên data mold và shadow, sai deposit … viết câu request cung cấp thông tin bổ sung": **Bổ sung 1** `runs/LVL-CONS-051/bo_sung_1_dinh_chinh_so_lieu.{md,docx}` (gửi trong phiên đã trả lời Phần 1 / 2, hỏi lại chỗ đổi) + chèn **Lưu ý số liệu LineVue** vào khối dùng chung đầu mọi phần |
| v0.10 | 2026-10-28 | Andy #2122–#2125: trả lời Phần 2 (Pilot · Grok · GPT) lưu nguyên văn · §2 thêm 9 dòng Phần 2 · §3 kết luận Phần 2 · báo cáo riêng `LVL-CONS-051/DANH_GIA_PHAN_2.md` (từng AI, từng ý) · Phần 3 điền "Kết luận Phần 1–2" |
| v0.9 | 2026-10-28 | Andy #2120 / #2121 "cập nhật vào báo cáo các tư vấn trên": §2 bảng đối chiếu Phần 1 (Pilot · Grok · GPT, 14 dòng) · §3 kết luận Phần 1 (nháp) + phương án chọn + 5 điểm Andy quyết · Phần 2 điền "Kết luận Phần 1" (chỉ ý đồng thuận / số V0) |
| v0.8 | 2026-10-28 | Andy #2111 "ĐÃ CẬP NHẬT HẾT VÀO TƯ VẤN CHƯA?": Phần 1 E7.1 thêm (d) **6 epic** EP1–EP6 · E8 thêm ý Claude (C: `projects/linevue_hydro/`, gói bàn giao khi giao khách) · Phần 6 thêm **E5.1b RT-DETR** (bài Sensors 2026: số, rò rỉ, licence, đề xuất nhánh đối chứng) |
| v0.7 | 2026-10-28 | Andy #2107 / #2109 "VẬY ĐƯA VÀO BẢN CUỐI": Phần 3 (dataset) thêm **E6.5** quy đổi nhãn nhiều nguồn · **E6.6** tỉ lệ trộn + trọng số theo nguồn · **E6.7** cấu trúc + phiên bản kho gộp |
| v0.6 | 2026-10-28 | Andy #2105 "VIẾT TÁCH RA. PHẦN 1 LÀ PHƯƠNG ÁN HIỆN NAY … PHẦN 2 LÀ P.ÁN ĐỀ XUẤT CỦA CLAUDE": **Phần 1** chỉ hỏi phương án hiện nay (đề bài 3 slide + lưu đồ đã code + P1–P7; câu mới **E9.0** đủ đạt đề bài chưa / sửa tối thiểu) · **Phần 2** phương án Claude (bảng B1–B4 ghi rõ chưa duyệt; Claude chọn C = khung 3 slide + B2 + B4; E9.1 so sánh · E9.2 lưu đồ khớp · **E9.3** thí nghiệm phân xử · **E9.4** có phá đề bài không) · dataset / lớp / gold / model thành Phần 3–6 |
| v0.5 | 2026-10-28 | Andy #2103 "VIẾT LẠI phan_1.docx" (sau khi đọc trả lời Pilot Phần 1 + hỏi P1–P7 / E7.1 / E8 / E7.2 là gì): Phần 1 tự giải thích — bảng P1–P7 (làm gì · vì sao · công) · yêu cầu bắt buộc link nguồn + V0–V3 + nêu điểm yếu của phương án được chọn · E9.2 phải khớp E9.1 · E1.1 nói ngưỡng xếp model hiện tại PASS / FAIL · E7.1 P3 bắt buộc, chọn thêm 4 · E8 nêu rủi ro · E7.2 chỉ ý chưa có trong tài liệu. Pilot đã trả lời bản v0.4 (`LVL-CONS-051/pilot_phan1.md`); Grok / GPT dùng v0.5 |
| v0.4 | 2026-10-28 | Andy #2094 "tư vấn từng phần … nhiều file AI không đọc kịp" + #2095 "lần đầu quy trình tổng quan, lần 2 tập trung dataset": **§0 tách 5 phần tự đủ** (vai trò + khách dùng chung; không đính Word; ≤ 1 hình / phần): 1 quy trình tổng quan (E9 · E1.1 · E7.1 · E8 · E7.2) → 2 dataset (E5.3 · E5.4 / E6.4 · E6.1–E6.3) → 3 bộ lớp + chấm lại (E4 · E10) → 4 gold + thước (E3 · E12 mới) → 5 zero-shot + model (E1.2–E1.4 · E2 · E5.1–E5.2); tệp dán `runs/LVL-CONS-051/phan_1…5.txt`; §1 bản đầy đủ giữ làm tham chiếu |
| v0.3 | 2026-10-28 | Andy #2093 "chỉ ghi vào tư vấn. hoàn tất bản request" — **sẵn sàng gửi**: §B2 quyết định đã chốt QĐ 164–168 (7 lớp Hydro + `other` · chuẩn chuyên gia Hydro · train theo lớp · chấm lại LineVue · đồng bộ dataset ngoài) kèm số V0 · §A thêm 2 hình tuỳ chọn · §D thêm L13–L15 · §D2 P2 / nhóm 2 theo QĐ mới · E4 viết lại (tên lớp, `other`, deposit nhiệt / bao phủ vs melted, mức, bóng) · E6.2 ghi kết quả tìm dataset · E6.4 đồng bộ dataset ngoài · **E10** chấm lại LineVue (phạm vi · I-gold · bộ phân loại gợi ý · bất đồng với chuyên gia) |
| v0.2 | 2026-10-28 | Andy nhắn thêm: §D2 thêm bảng **6 nhóm việc** (chuẩn hoá gold / lớp / dataset · tìm dataset · thử nghiệm · đo giá trị) · **E9** giữ lưu đồ hiện tại hay thiết kế mới (mô tả lưu đồ hiện tại + B1–B4) |
| v0.1 | 2026-10-28 | Tạo theo Andy #2069 (+ 2 ý nhắn thêm: tách repo hay không · ghi kế hoạch ưu tiên): đề bài lần 2 (3 slide James) · số chính §C · 12 lo ngại §D · **kế hoạch P1–P7 §D2** · câu hỏi E1–E8 (E8 = tổ chức dự án / tách repo) · đính kèm RPT-036 v0.9 + RPT-035 v0.12 |
