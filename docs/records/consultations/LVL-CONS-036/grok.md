Phản biện kế hoạch Stage 2 (P12) + trả lời câu hỏi + kế hoạch đề xuất

1. Phản biện 6 điểm §1.5















































#ĐiểmĐánh giáLý do / sửa1enough với 3 nhãn weldedĐồng ý có điều kiệnCho chạy pilot quy trình, nhưng bắt buộc ghi reason = "pilot_process_only" và không để status hiện như “đủ nhãn thật”. Nên có cờ/trạng thái tách (xem Q2).2RF-DETR Small + Mask2Former, 1 seedĐồng ýĐúng ngân sách 6 GB và mục tiêu “chứng minh vòng”. 3 seed chỉ khi báo cáo James, không chọn seed tốt nhất.3Luật keep gộp ≥ mốc, theo lớp INSUFFICIENTĐồng ý một phần — siết thêmGộp được dùng để ghi KEPT/REJECTED/INCONCLUSIVE. Không đủ để enable rộng. Cấm enable cho lớp INSUFFICIENT_CLASS_EVIDENCE (hoặc chỉ bật lớp có ≥ 5 đơn vị gold). Mốc Stage 1 box đóng băng trước — giữ.4Lô mới ~20 khung + 5 % cài saiĐồng ý có sửa thiết kế20 khung được, nhưng phải chọn có cả dương lẫn âm theo nhãn chuyên gia (xem Q4). Lô toàn âm như B sẽ lại không đo được gì.5So công sửa với lô BĐồng ý mục tiêu, không đồng ý so trực tiếp thôSo được, nhưng phải kiểm soát hiệu ứng học + khác phân bố khung. Báo cáo tách “thời gian / thao tác” và “chất lượng nháp → nhãn cuối”.6~5 giờ GPU 1 seedĐồng ýĐo lại thực tế; nếu vượt ngân sách thì ưu tiên chỉ box (Q6).
Thí nghiệm này chứng minh được gì / không chứng minh được gì

























Chứng minh đượcKhông chứng minh đượcVòng Stage 2 chạy thật qua pipeline (enough → train → keep → enable → draft → CVAT → pull)Model tốt hơn nhờ 3 nhãn pipeline (gần như trùng EXP cũ)Sổ trạng thái / cổng / truy vết / không ghi đè hoạt động trên dữ liệu thật“Đủ nhãn” theo nghĩa sản xuấtQuyết định keep được ghi đúng mức bằng chứng (gộp vs theo lớp)Gold còn độc lập (đã đọc nhiều lần)So sánh sơ bộ nháp model vs nháp Qwen trên cùng kiểu người duyệt (nếu thiết kế lô công bằng)Kết luận chắc “auto-label giúp người” với n≈20 và 1 người không chuyên

2. Trả lời §1.6
1. Ý nghĩa thí nghiệm khi gần trùng model cũ

→ Ưu tiên (a) chạy như kế hoạch cho mục tiêu “nối ống + sổ”, nhưng báo cáo phải nói rõ gần trùng EXP cũ.

(b) train tập con nhỏ (20–50 khung/lớp) hữu ích hơn để mô phỏng dự án mới thật, nhưng không thay (a) lần này — làm thêm sau nếu còn GPU.

(c) Không cần cách thứ ba ngay.

Ý kiến chuyên môn; mức chắc: Cao.
2. enough với 3 nhãn có làm hỏng ý nghĩa cổng?

→ Có rủi ro. Nên có cờ riêng, ví dụ enough_reason = pilot_process hoặc trạng thái phụ ENOUGH_LABELS_PILOT, để status và báo cáo sau không đọc nhầm thành “đủ nhãn sản xuất”.

Ý kiến thiết kế; mức chắc: Cao.
3. Luật keep khi gold mỏng + đã đọc nhiều

→ Kết luận gộp đủ để ghi quyết định. Không đủ để bật nháp rộng.

Thêm: enable chỉ cho lớp có ≥ 5 đơn vị gold hoặc cấm enable mọi lớp INSUFFICIENT. Với welded (1 đơn vị) → có thể KEPT gộp nhưng không enable welded, hoặc enable có gắn evidence_level = low.

Ý kiến + thực hành gold mỏng; mức chắc: Cao.
4. So công sửa lô mới vs lô B — thiết kế công bằng

Chọn lô mới có cả dương và âm theo nhãn chuyên gia (tỉ lệ gần thực tế TRAIN, không toàn âm).
Cùng người, nhưng ghi rõ “đã quen giao diện” (hiệu ứng học làm lô sau có lợi).
Chỉ số tối thiểu: thời gian/khung, ACCEPT/EDIT/DELETE/ADD, IoU nháp→nhãn cuối (box + mask nếu có), số thao tác, tỉ lệ bắt nháp cài sai, precision nháp (so chuyên gia nếu được phép nội bộ).
Cỡ: ≥ 20 khung; tốt hơn 30–40 nếu chọn được.
Không gọi đây là A/B chính thức (FID-006 bước 3 vẫn để sau).
Ý kiến thiết kế thí nghiệm; mức chắc: Cao.

5. Nháp cài sai 5 % với ~20 khung (~1 nháp)

→ Chỉ kiểm được “có bắt được ít nhất 1 cái không”, không ước lượng tỉ lệ gật đầu. Đủ cho pilot quy trình; không đủ thống kê. Giữ 5 %, ghi rõ hạn chế.

Ý kiến; mức chắc: Cao.
6. Train box+mask hay chỉ box trên 6 GB?

→ Mục tiêu “chứng minh vòng”: ưu tiên box trước (RF-DETR), mask có thể lấy SAM 3 từ box model (giống Stage 1 nhưng box tốt hơn point).

Rủi ro chỉ box: chưa chứng minh nhánh mask Stage 2.

Rủi ro box+mask: ~5 h, dễ OOM / kéo dài, trì hoãn bằng chứng đường nối.

Khuyến nghị: 1 seed box bắt buộc; mask nếu còn thời gian GPU trong cùng phiên hoặc phiên sau.

Ý kiến thực dụng GPU; mức chắc: Trung bình–Cao.
7. Rò gold / vòng tròn

Model train trên nhãn chuyên gia TRAIN cùng dataset với gold → không phải test độc lập hoàn toàn (đã biết).
Gold đã đọc nhiều lần để chọn phương pháp → mức tiếp xúc cao; mọi số trên gold chỉ là mức bằng chứng yếu.
Không thấy rò kỹ thuật mới (pipeline đã chặn ảnh gold), nhưng diễn giải dễ bị phóng đại. Báo cáo phải ghi “gold_exposure = high”.
Mức chắc: Cao.

8. Định nghĩa “deploy Phase 1”

→ Hợp lý: (a) pipeline nối đủ Stage 1 → Stage 2 cho ≥ 1 lớp, có sổ, cổng, người quyết định, không ghi đè = ADD-11a.

(b) bằng chứng nháp giúp người = tiêu chí chất lượng / ADD-11b mở rộng, không gộp vào định nghĩa deploy kỹ thuật lần này.

Tách hai thứ trong mọi báo cáo.

Ý kiến căn cứ SRS/ADD; mức chắc: Cao.

3. Kế hoạch cuối đề xuất (≤ 1 trang)
Mục tiêu lần này

Chứng minh vòng Stage 2 chạy thật qua pipeline (ADD-11a) và thu bằng chứng sơ bộ nháp model vs nháp Qwen — không khẳng định model mới vượt trội nhờ 3 nhãn pipeline.
Bước (thứ tự)

enough welded — --by + lý do pilot_process_only (cờ/pilot status).
Nhập expert_import 6 lớp còn lại (đã duyệt).
train 1 seed box RF-DETR Small (công thức như EXP); mask tùy GPU còn. Lưu seed + hash + manifest.
keep trên gold decision: báo gộp + theo lớp (INSUFFICIENT đúng thực tế) → người xác nhận.
enable: chỉ lớp đủ điều kiện bằng chứng (khuyến nghị: không enable lớp INSUFFICIENT; hoặc enable kèm evidence_level=low).
Lô mới ~20–30 khung TRAIN có cả dương + âm (theo chuyên gia), không trùng A/B; nháp model + ~5 % cài sai → push → sửa → pull.
Báo cáo tách:
(a) Pipeline: các bước, cổng, truy vết, phục hồi, origin.
(b) Model: quyết định keep, mức bằng chứng (gộp vs lớp), “Stage 1 thật = welded 3 nhãn; Stage 2 = mixed expert_import”, gold_exposure=high.
(c) Công người (sơ bộ): thời gian, ACCEPT/EDIT/DELETE/ADD, IoU nháp→cuối, bắt nháp cài sai — so lô B nhưng ghi rõ khác phân bố + hiệu ứng học.


Tiêu chí đạt chốt trước khi chạy GPU

Cổng enough / keep / enable không tự quyết; thiếu --by + lý do → lỗi.
Sự kiện expert_import ≠ pipeline.
Gold không vào train; pred/lô không chứa gold.
status hiện pilot vs đủ nhãn thật tách nhau.
README EXP P12 được duyệt trước khi bật GPU.

Số đo bắt buộc

Pipeline: exit code từng bước, hash, origin, recovery nếu có.
Model: F1 gộp + theo lớp trên gold decision; quyết định + lý do.
Người: thời gian/khung, ops, IoU nháp→nhãn, tỉ lệ bắt inject.
Không gọi F1 trên gold là “test độc lập”.

Cái gì báo tách

ADD-11a (nối ống Stage 2) · ADD-11b (bằng chứng model + mức yếu) · so công người (pilot, không phải A/B chính thức).

Khuyến nghị một dòng:

Chạy Stage 2 qua pipeline như trên để khép ADD-11a; siết enough pilot + enable theo bằng chứng; ưu tiên box 1 seed; lô so sánh phải có dương/âm; mọi số gold ghi rõ đã tiếp xúc cao — đó là thí nghiệm trung thực với ràng buộc hiện tại.