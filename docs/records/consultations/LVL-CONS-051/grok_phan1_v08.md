Pilot Search Report — Datasets & Literature tương đương Class Card v1.6
Tôi đã thực hiện pilot search tập trung vào 7 tham số Kinectrics (overheating, cracking, damage, wear, corrosion, discolouration, bird caging / popped strands) trên dây dẫn trên không / ACSR.
1. Dataset công khai gần nhất (xếp theo mức độ hữu ích)



























































DatasetQuy môLớp liên quanĐiểm mạnhĐiểm yếu so với LineVueLicenceLink chínhCableInspect-AD (Hydro-Québec / Mila, NeurIPS 2024)4.798 ảnh, 6.023 anomalyWelded (overheating), Broken, Spaced (bird_caging), Bent, Crushed (damage), Long scratch (wear), DepositChuyên gia chú thích, có mức nghiêm trọng theo bề rộng sợi, box + maskPhòng thí nghiệm, nền sạch, 57% vết do chuyên gia tạo ra, thiếu corrosion / discolouration thực địaCC BY-NC-SA 4.0Project page · Hydro-Québec open dataInsPLAD10.607 ảnh UAVChủ yếu corrosion trên phụ kiện, broken component, bird nestThực địa UAV, nhiều điều kiện ánh sángChủ yếu phụ kiện / tháp, không phải bề mặt sợi dây dẫnCông khai (GitHub)GitHub · arXiv 2311.01619PTL-AI Furnas6.295 ảnhInsulator, spacer, stockbridge, bird nest…Thực tế bảo trì FurnasKhông tập trung sợi dây dẫnCông khaiGitHub freds0/PTL-AI_Furnas_DatasetCác bộ Trung Quốc / YOLO (≈4400 ảnh)~4400 ảnhcable_strand_broken, cable_sheath_damaged…Có “cable strand broken”Thường là cáp bọc hoặc phụ kiện, chất lượng nhãn không rõThường không rõSegmentFault / các repo YOLOWire Rope / crane datasetsNhiềuBroken wire, birdcaging, corrosion, wearCó birdcaging + corrosion rõCáp thép cẩu, không phải ACSR nhômMIT / khác nhauZenodo, các bài ISO 4309
Kết luận dataset:

CableInspect-AD là bộ gần nhất và chất lượng cao nhất hiện có. Không tồn tại dataset công khai nào vừa là dây dẫn trần đã vận hành lâu năm ngoài trời + cận cảnh robot + nhãn chuyên gia đủ 7 tham số Kinectrics.
2. Tài liệu / chuẩn ngành hữu ích cho ngưỡng mức độ



































NguồnNội dung chínhỨng dụng cho Class CardPG&E TD-1001M (2020/2025)Thang ưu tiên A/B/E cho conductor: >40–50% sợi đứt / mất vật liệu = A (sửa ngay); 15–40% = B; 5–15% = ERất tốt để thay ngưỡng V3 của damage, bird_caging, corrosion, overheating (arcing)ISO 4309:2017 (Wire rope discard criteria)Đếm sợi đứt trên chiều dài 6d / 30d, birdcaging, corrosion, diameter loss, deformationKhung tham chiếu cách đặt ngưỡng (đếm theo chiều dài / tỉ lệ đường kính), không copy số vì vật liệu khácAFL / USDA RUSNgưỡng sửa theo tỉ lệ sợi hỏng (≤ ⅓ ống nối, ≤ ½ armor rods); điều kiện thay dây (ủ nhiệt, cháy, bột trắng, gỉ)Đã dùng trong REF-004ENA (Úc)Dấu hiệu nhìn thấy: sợi ngoài đứt, đổi màu bề mặt, bề mặt phóng điệnHỗ trợ discolouration / corrosionBáo cáo sét Kinectrics 2003Broken · Major/Minor Melting · SplatterNguồn gốc cho overheating
3. Khoảng trống còn lại

Corrosion và discolouration thực địa trên dây dẫn trần gần như không có dataset công khai tốt.
Hầu hết bộ UAV tập trung insulator / tower / phụ kiện, bỏ qua bề mặt sợi.
Không có bộ nào có phân tầng theo đường kính dây hoặc nguồn ảnh robot vs drone.

4. Khuyến nghị sử dụng ngay

CableInspect-AD → dùng làm ảnh mẫu few-shot + chuẩn định nghĩa mức (damage, wear, bird_caging, overheating/welded).
PG&E TD-1001M → thay các ngưỡng V3 trong Class Card bằng thang A/B/E thực tế của chủ lưới.
ISO 4309 → tham khảo cách đếm và phân loại biến dạng (birdcaging).
Các bộ còn lại (InsPLAD, Wire Rope, james-hif1g) → chỉ dùng hỗ trợ few-shot hoặc pretrain, không làm thước.

Bạn muốn tôi xuất bảng ánh xạ chi tiết “Class Card v1.6 ↔ CableInspect-AD ↔ PG&E TD-1001M” để đưa thẳng vào Phụ lục A không?TÔI GỬI BẢN CHÍNH THỨC CUỐI CÙNG CẦN TƯ VẤN linevue_new CHI TIẾT. PILOT nắm rõ dự án từ đầu nên tư vấn chuyên nghiệp chi tiếtLVL-CONS-051 v0.8 — Phần 1 — Tư vấn chuyên sâu phương án hiện nayTôi trả lời đúng khung phương án hiện nay (đã code theo 3 slide của trưởng dự án). Không đề xuất thay quy trình.E1.1 — “Đạt slide 1” nghĩa là gì?(1) Chọn phương án: (B)(2) Vì sao

Slide 1 mô tả rõ một quy trình có cổng: định nghĩa lớp → dựng gold → VLM zero-shot → SAM → “đủ tốt?” → CÓ dùng nháp / KHÔNG người tự gán. Mục tiêu không phải zero-shot phải đạt chất lượng sản phẩm, mà là có cơ chế quyết định dựa trên gold và chọn đúng nhánh.Ngưỡng “đủ tốt” đề xuất (có nguồn):
Recall@K (K = 10) ≥ 0.40 và Precision ≥ 0.50 trên gold (ghép tâm 1-1 hoặc IoU ≥ 0.3), đo theo lớp.
Nguồn tham chiếu: thực hành few-shot / zero-shot anomaly detection công nghiệp (CableInspect-AD paper + Enhanced-PatchCore evaluation protocol, arXiv 2409.20353; InsPLAD benchmark). Đây là mức “có tín hiệu hữu ích để người sửa”, không phải mức sản phẩm cuối.
V3 — đề xuất, chưa có ngưỡng chính thức từ Kinectrics.
Với số hiện tại LineVue (R@10 = 0.52, P = 0.60): PASS ngưỡng trên. Tuy nhiên 88 % vết có nháp khớp nhưng chỉ 31 % vào top-10 → vẫn cần người sửa nhiều, nhưng quy trình cổng vẫn hợp lệ.(3) Thí nghiệm rẻ nhất

Chạy zero-shot Qwen3-VL 2B/4B + GPT trên bộ gold khoá (đã có), tính R@10 / P theo lớp, ghi rõ “đủ tốt / không” theo ngưỡng trên. Thời gian GPU < 1 ngày.(4) Rủi ro nếu chọn sai

Chọn (A) sẽ khiến project bị kẹt vì zero-shot gần như không bao giờ đạt mức sản phẩm trên dữ liệu thực địa. Chọn (C) bỏ qua cổng kiểm soát chất lượng → dễ đưa nháp kém vào vòng Stage 1.E9.0 — Phương án hiện nay đã đủ đạt đề bài chưa?Chưa đạt đủ. Phân tích từng slide:
























SlideChỗ chưa đạtSửa tối thiểu (xếp theo tác động / công)Slide 1Có quy trình cổng nhưng chưa chạy đầy đủ zero-shot có luật thắng ghi trước + chưa có “đủ tốt?” chính thức trên gold LineVue theo chuẩn Hydro1. Chốt ngưỡng “đủ tốt” + chạy P3 (bắt buộc). 2. Bỏ gọi tên ảnh mẫu → dùng danh sách lớp cố định (tiết kiệm công, số đã chứng minh 0.83 < 0.97).Slide 2Pipeline 9/9 bước đã có, nhưng chưa chứng minh một vòng Stage 1 → Stage 2 thật sự giữ model tốt hơn trên gold khoá. Chưa đo giờ công sửa nháp vs vẽ tay.1. P6 đo giờ công (6 ảnh). 2. P7 chạy một vòng thật + chỉ giữ nếu tốt hơn gold. 3. Sửa xếp hạng nháp (nút thắt 31 % top-10).Slide 3Qwen tại chỗ đã thử nhưng F1 quá thấp; GPT chỉ ~50 ảnh; SAM 3 licence Meta chặn bàn giao khách.1. P3 đo tốc độ / VRAM Qwen chính thức. 2. Chuẩn bị phương án mask thay thế (RF-DETR-Seg hoặc mask từ box) có licence thương mại trước khi bàn giao.Thứ tự sửa tối thiểu theo tác động:
P1 + P2 (thước + chuẩn nhãn) — nền tảng.
P3 (zero-shot bắt buộc).
P6 (đo giờ công).
Sửa xếp hạng + bỏ gọi tên ảnh mẫu.
P7 (một vòng thật).
Thay SAM 3 khi cần bàn giao.
E7.1 — Chọn việc khi thiếu thời gian(a) Thứ tự P1–P7

Gần đúng. Nên điều chỉnh nhẹ:
P1 (Gold) và P2 (Luật gán) phải song song hoặc P2 trước P1 vì không có chuẩn Hydro thì gold không đáng tin.
P6 (đo giờ công) nên sớm hơn P5/P7 vì đây là câu hỏi sống còn của khách (“có tiết kiệm công không?”).
P4 (dữ liệu) có thể làm nền song song, không chặn.
(b) Chỉ làm được 5 việc trong 2–4 tuần (P3 bắt buộc)

Chọn: P3 + P1 + P2 + P6 + P7

Bỏ: P4 (đồng bộ dataset ngoài) và P5 (so model / sửa xếp hạng) — có thể làm sau khi đã có bằng chứng vòng thật và giờ công.Lý do: P1+P2 tạo thước đúng; P3 đáp ứng đề bài; P6 chứng minh giá trị; P7 chứng minh slide 2. Thiếu thước hoặc thiếu bằng chứng giờ công thì mọi model sau đều vô nghĩa.(c) Tiêu chí “xong” đo được
P1: Có bộ kiểm khoá (sha256) + quy tắc đọc gold viết rõ + 1 lần chấm thử.
P2: Bảng quy đổi nhãn LineVue → Hydro đã duyệt + ≥ 50 box mẫu chấm lại.
P3: Bảng R@10 / P / thời gian / VRAM theo lớp + quyết định “đủ tốt / không” theo ngưỡng ghi trước.
P6: Số phút/ảnh (sửa nháp vs vẽ tay) trên ≥ 6 ảnh + ghi ACCEPT/EDIT/DELETE/ADD.
P7: 1 lô Stage 1 đã sửa + 1 lần train Stage 2 + quyết định giữ/bỏ trên gold khoá (có số so sánh).
(d) Chia epic

Đúng hướng. Tiêu chí đóng đề xuất:
EP1 (P2): Luật Hydro + bảng quy đổi + mẫu chuẩn đã duyệt.
EP2 (P4): Dataset ngoài đã lọc + đồng bộ (có thể hoãn).
EP3 (P1): Bộ kiểm khoá + quy tắc đọc gold có sha256.
EP4 (P3): Zero-shot chạy xong + cổng “đủ tốt?” có số.
EP5 (P5+P7): Một vòng Stage 1→2 hoàn thành + quyết định giữ model.
EP6 (P6): Có số phút/ảnh so sánh hai cách.
E8 — Tổ chức dự án(1) Chọn: (C)(2) Vì sao

Repo hiện tại đã có cơ chế cấu hình theo dự án (projects/). Tạo projects/linevue_hydro/ cạnh projects/linevue/ (giữ nguyên v1.5) cho phép:
Dùng chung lõi code + 626 test + hồ sơ.
Tách hoàn toàn ontology, gold, cấu hình, sổ ứng viên.
Tránh chi phí chép repo + rủi ro mất test.
Rủi ro của (C): nếu không kỷ luật cấu hình, dễ lẫn nhãn/gold giữa hai dự án. Giảm rủi ro bằng cách: mọi đường dẫn gold/model bắt buộc lấy từ config dự án, thêm test kiểm tra không cross-project.Nếu buộc phải tách repo: tối thiểu mang theo src/lvl/, toàn bộ test, configs/, script pipeline, FID-018/019, và hồ sơ quyết định (QĐ).E7.2 — Điểm mù (đang làm sai hoặc thiếu)
Chưa khóa “gold theo chuẩn Hydro” trước khi chạy model
Hậu quả: mọi số R/P hiện tại không so được với Hydro, dễ tối ưu sai.
Việc sửa: P2 phải xong trước hoặc song song P1.
Đang tối ưu R@10 trong khi 88 % vết đã có nháp khớp
Hậu quả: lãng phí công vào phát hiện thay vì xếp hạng + chất lượng mask/OBB.
Việc sửa: đưa re-ranking vào P5 (hoặc sớm hơn), đo cả IoU ≥ 0.3 + tỉ lệ diện tích.
Chưa có kế hoạch mask thay thế SAM 3 cho bản giao khách
Hậu quả: khi đến D7 sẽ bị chặn licence.
Việc sửa: trong P3 hoặc P7 ghi rõ phương án dự phòng (mask từ box hoặc model segmentation có licence thương mại).
Thiếu đo đồng thuận nhãn (một người gán)
Hậu quả: gold “nội bộ” có thể lệch chuẩn Hydro mà không biết.
Việc sửa: trong P1/P2 thêm 10 % ảnh vẽ lại mù sau ≥ 1 ngày + báo % đồng thuận theo lớp.
Chưa phân tầng theo đường kính dây (D1/D2/D3)
Hậu quả: model có thể chỉ giỏi trên loại dây trung bình (90 % dữ liệu).
Việc sửa: thêm thuộc tính nhom_day vào gold và báo cáo theo nhóm.
Tóm tắt hành động ưu tiên trong khung hiện nay (2–4 tuần):

P2 → P1 → P3 → P6 → P7.

Giữ nguyên pipeline 9 bước, chỉ sửa xếp hạng + bỏ gọi tên ảnh mẫu + chuẩn bị mask thay thế.