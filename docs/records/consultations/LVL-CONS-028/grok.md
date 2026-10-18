LVL-FID-013 — Stage 0 LineVue: Thử nghiệm đối chứng & mở rộng (không thay pipeline chính)
ID: LVL-FID-013

Version: v0.3

Status: DRAFT

Date: 2026-10-17
Truy vết:

SRS-P1-002 · SRS-P1-001 · SRS-CS-005 / 007 · QĐ 38 (a) đối chứng nghiên cứu, (d) mốc trần · QĐ 27 · QĐ 36 · LVL-FID-012 [blocked] v0.5 · [LVL-CONS-025] · [LVL-CONS-026] · [LVL-RPT-016] · Andy #737 / #741 / #743
Owner: Andy Phan

Author: Claude

Phạm vi code: .venv-ad (anomalib), src/lvl/stage0.py (dùng chung), EXP mới E1–E4

1. Mục tiêu
Trả lời các câu hỏi mà pipeline chính (FID-012 – Qwen3-VL + SAM 3) không thể tự trả lời, đồng thời giữ nguyên ràng buộc sản phẩm (#634):

E1 — “Mắt” Qwen đang ở đâu so với các encoder anomaly detection chuyên dụng? (trần kỹ thuật cho P1)
E2 — So sánh 2 ảnh có mang thêm thông tin hữu ích ngoài kNN không?
E3 — Chiến lược “mask trước” (SAM 3 lưới điểm) có khả thi trên lỗi bề mặt cáp không?
E4 — Trần zero-shot của VLM lớn (GPT-class) trên dữ liệu LineVue là bao nhiêu?

Nguyên tắc cứng:

Kết quả E1–E4 không được dùng để tự động thay đổi pipeline chính. Mọi đề xuất thay đổi phải thành Quyết định mới của Andy.

2. Phạm vi



































MãNội dungThời điểmĐiều kiệnE1Đối chứng encoder (DINOv2-kNN, PatchCore, Enhanced-PatchCore, EfficientAD)Ngay sau P0 của FID-012Rà licence weightsE2So 2 ảnh (F3) – sanity checkSau khi P1 có biến thể chốt—E3Mask trước (S2) trên HydroSong song P2a—E4Mốc trần VLM lớn (GPT-class)Sau P0 (hoặc sau E1)Andy duyệt chi phí + quyền dữ liệu
Không làm:

Đưa bất kỳ model E1/E4 vào pipeline sản phẩm
Chọn cấu hình FID-012 dựa trên kết quả E1–E4
Mở hold / đề thi cho các thí nghiệm này (trừ khi Andy quyết riêng)
Corpus chữ lớn / LLM ghép / mask có tên từ vựng mở


3. Cách làm
3.1 Quy tắc chung

Dùng chung toàn bộ hợp đồng dữ liệu, mask cáp (cache P0s), tập chẩn đoán P0b, định nghĩa chỉ số (§3.4 FID-012), đầu ra (§3.3 FID-012) và gom vùng.
Chỉ chạy trên train_dev + Hydro (DEV20 / gold).
Mọi EXP phải ghi: licence, VRAM đỉnh, thời gian, sha256 artefact, seed, phiên bản tiền xử lý.

3.2 E1 — Đối chứng encoder (quan trọng nhất)



































NhánhMô tảGhi chúQwen-kNNBaseline từ EXP-028Không chạy lạiDINOv2-small + kNNCùng pipeline FID-012, chỉ thay encoderƯu tiên caoE1a PatchCore (anomalib)Train trên 586 ảnh good train_fitBản chuẩnE1b Enhanced-PatchCoreRepo chính thức CableInspect-AD (Apache-2.0)Có điều kiện (§3.2a)EfficientAD (anomalib)Nhẹ, phù hợp 6 GBBaseline tốc độ
Chỉ số bắt buộc báo riêng (không gộp):

AUROC ảnh · Pointing hit theo nhóm · FP vị trí trên good · VRAM / thời gian xây bộ nhớ · Ca hỏng đặc trưng.
Kết cục cho phép (chọn một):

Dừng nhánh đối chứng
Nghiên cứu tiếp, chưa tích hợp
Đề xuất Andy mở FID sửa đổi pipeline chính (cần QĐ mới)

3.2a Điều kiện chạy E1b (Enhanced-PatchCore)
Phải thỏa mãn cả ba điều kiện trước khi chạy trên LineVue:

Định danh đủ (commit, backbone, cách trích đặc trưng, khác biệt với PatchCore gốc, đo VRAM thật trên RTX 2060).
Licence weights backbone và dependency đã kiểm (nội bộ được; thương mại chưa rà).
Tái lập được gần đúng số đã công bố trên phép chia gốc của bài (nếu repo có).

Không đạt → chỉ chạy E1a và ghi rõ lý do.
3.3 E2 — So 2 ảnh (sanity check)

~100 cặp rõ ràng (lỗi–good và good–good), cùng lượt, cách ≥ 30 khung.
Prompt khóa PR-F3, chạy cả hai thứ tự.
Giữ chỉ khi nhất quán ≥ 80 % và tách được hai loại cặp. Không thì bỏ hẳn, không sửa prompt.

3.4 E3 — Mask trước (Hydro)

SAM 3 nhận lưới điểm trên cáp → sinh nhiều mảnh.
Đo độ phủ đề xuất (tỉ lệ lỗi gold được phủ với IoU ≥ 0.3 / 0.5).
Độ phủ thấp → kết luận “mask trước không khả thi” và dừng.

3.5 E4 — Mốc trần VLM lớn

Model / API do Andy chọn.
Chỉ chạy trên tập chẩn đoán P0b (đã đóng băng).
Ghi đầy đủ chi phí, phiên bản, prompt, cách xử lý dữ liệu (tuân thủ QĐ 36).
Không dùng đầu ra làm vàng.


4. Tiêu chí thành công
Tất cả E1–E4 là phép so sánh / thăm dò, không có ngưỡng “đạt/không đạt”.

Kết luận = bảng so sánh + KTC bootstrap theo nhóm + nhận định định tính về ca hỏng.

5. Test
Dùng chung bộ test của FID-012.

Bổ sung:

Chuyển đổi bản đồ anomalib → định dạng anomaly_map của FID-012 (khứ hồi toạ độ).
Logic ghép cặp E2.
Logic bỏ trùng mảnh E3.


6. Rủi ro & Câu hỏi cho Andy
Rủi ro chính:

Licence weights của DINOv2 / PatchCore / EfficientAD chưa kiểm cho mục đích thương mại → chỉ dùng nội bộ.
GPU 6 GB không chạy được Qwen và model AD cùng lúc → phải chạy tuần tự.

Câu hỏi cần Andy quyết:

Đồng ý chạy E1 ngay sau P0 của FID-012?
E4 (VLM lớn): duyệt chi phí ngay hay hoãn đến khi có kết quả E1?
E3 (mask trước) có cần làm không, hay bỏ để tập trung nguồn lực?


7. Đề xuất phương án tối ưu khác (Zero-shot / Few-normal-shot)
Ngoài pipeline chính (Qwen3-VL + SAM 3) và các đối chứng trong E1, các hướng sau đáng được xem xét nghiêm túc nếu E1 cho thấy encoder Qwen yếu:













































Ưu tiênPhương ánLoạiLý do nên xem xétPhù hợp 6 GBGhi chú1AnomalyDINO (DINOv2 + patch kNN)Few-normal-shotHiện là một trong những phương pháp mạnh và đơn giản nhất (WACV 2025). Localization tốt, training-freeCóKhuyến nghị thử sớm trong E12EfficientADFew-normal-shotRất nhẹ, tốc độ cao, phù hợp ràng buộc phần cứngRất tốtĐã nằm trong E13CLIP-family mạnh (WinCLIP / AnomalyCLIP / AdaptCLIP)Zero-shot hoặc 1-shotKhông cần hoặc cần rất ít ảnh good, có khả năng open-vocabularyTrung bìnhPhù hợp nếu muốn giảm phụ thuộc vào ảnh good4DINOv2 / CLIP + SAM 3 (cascade)Kết hợpDùng encoder mạnh tạo anomaly map → prompt SAM 3CóHướng đang phổ biến 2025–2026
Khuyến nghị chiến lược:

Nếu E1 cho thấy DINOv2 hoặc PatchCore vượt trội rõ rệt về pointing hit và FP, nên đề xuất Andy mở một FID mới đánh giá việc thay encoder của pipeline chính (giữ nguyên SAM 3 và phần đặt tên bằng Qwen).

8. Lịch sử phiên bản

























VersionDateThay đổiv0.32026-10-17Viết lại hoàn chỉnh, chuyên nghiệp, sát đề bài. Bổ sung bảng đề xuất phương án tối ưu khác ở cuối. Làm rõ nguyên tắc không thay pipeline chính, điều kiện E1b, và câu hỏi quyết định.v0.22026-10-17Tách E1a/E1b, thêm điều kiện Enhanced-PatchCorev0.12026-10-17Bản đầu

Tóm tắt:

FID-013 v0.3 giữ đúng vai trò “đối chứng & thăm dò”, không xâm phạm pipeline chính, đồng thời mở đường rõ ràng cho việc nâng cấp kỹ thuật nếu bằng chứng thực nghiệm ủng hộ.
--------------

Qwen3-VL và SAM 3; chỉ là 1 phơng án. cho tôi biết phương án khác tối ưu khác cũng zeroshot như tình huống nàyCác phương án zero-shot / few-normal-shot tối ưu khác ngoài Qwen3-VL + SAM 3
Trong tình huống của bạn (chỉ có ảnh + nhãn anomaly/good, cần Detect + Localize + gợi ý tên, GPU 6GB, ưu tiên licence thương mại được), có 3 nhóm phương án mạnh hơn hoặc bổ sung tốt so với pipeline hiện tại.
1. Nhóm mạnh nhất hiện nay (khuyến nghị ưu tiên thử)













































HạngPhương ánLoạiĐiểm mạnhHạn chếPhù hợp 6GB?LicenceĐộ tin cậy1AnomalyDINO (DINOv2 + patch kNN)Few-normal-shot (1–16 ảnh good)Rất mạnh trên bề mặt công nghiệp, training-free, localization tốt, nhanh (~60ms/ảnh)Cần vài ảnh good sạchCó (ViT-S/B)Apache 2.0 (DINOv2)Cao2EfficientADFew-normal-shotCực nhẹ, tốc độ cao, phù hợp edgeLocalization kém hơn một chút so với PatchCore/DINORất tốtThường Apache/MITCao3WinCLIP / AnomalyCLIP / AdaptCLIPZero-shot hoặc 1-shotKhông cần hoặc cần rất ít ảnh good, có khả năng open-vocabularyYếu hơn trên dữ liệu ngoài trời / kim loại phức tạp so với trong phòng (MVTec)Trung bìnhCLIP gốc + code thường nghiên cứuVừa–Cao
AnomalyDINO (Damm et al., WACV 2025, arXiv:2405.14529) hiện là lựa chọn thực tế nhất để thay hoặc bổ sung encoder Qwen:

1-shot trên MVTec-AD đạt 96.6% AUROC (vượt xa nhiều phương pháp cũ).
Chỉ cần lưu patch features của ảnh good → kNN.
Giữ được chi tiết bề mặt tốt hơn encoder của VLM (vốn được train theo mục tiêu căn ảnh–chữ).

2. Các hướng kết hợp mạnh (hay dùng năm 2025–2026)

CLIP/DINOv2 + SAM: Dùng encoder mạnh (DINOv2 hoặc CLIP) để tạo anomaly map → lấy điểm/vùng làm prompt cho SAM 3. Nhiều bài 2025–2026 theo hướng này (SAM-AD, SAM-LLaVA…).
Multimodal fusion (CLIP global + DINOv2 local): Một số framework mới kết hợp cả hai để vừa hiểu ngữ nghĩa vừa bắt được vết nhỏ.

3. So sánh nhanh với pipeline hiện tại của bạn















































Tiêu chíQwen3-VL + kNN + SAM 3 (hiện tại)AnomalyDINO / EfficientADWinCLIP-familyCần ảnh goodCó (nhiều)Có (rất ít)Không hoặc rất ítKhả năng bắt vết nhỏ/mảnhTrung bình (token lớn)Tốt hơnTrung bìnhLocalizationPhụ thuộc SAMTốt (pixel-level)TốtTốc độ / VRAM 6GBChấp nhận đượcTốt hơnTrung bìnhOpen-vocabulary (đặt tên)Có (nhờ VLM)Không có sẵnCó (nhờ CLIP)Rủi ro domain shift (ngoài trời, cáp)CaoTrung bìnhCao hơn
4. Khuyến nghị thực tế cho LineVue
Phương án tối ưu nên thử song song (theo thứ tự ưu tiên):

AnomalyDINO (DINOv2-S hoặc B) làm encoder chính
→ Tạo anomaly map + point/vùng
→ Đưa point/box vào SAM 3 để lấy mask
→ Cuối cùng mới dùng Qwen chỉ để đặt tên vùng đã localize được.
EfficientAD làm baseline nhẹ (rất dễ chạy trên 6GB, nhanh).
Giữ nguyên Qwen3-VL + SAM 3 như một nhánh đối chứng (đúng FID-012 hiện tại).

Lý do:

Encoder của Qwen3-VL không được tối ưu cho anomaly detection bề mặt tinh tế (token lớn + mục tiêu train khác). Các phương pháp chuyên anomaly (đặc biệt DINOv2-based) hiện đang chiếm ưu thế rõ trên cả benchmark phòng và nhiều dữ liệu công nghiệp thực tế.

Tóm tắt ngắn:

Phương án thay thế mạnh nhất và thực tế nhất: AnomalyDINO (DINOv2) + SAM 3.
Phương án nhẹ nhất: EfficientAD + SAM 3.
Phương án zero-shot thuần (ít phụ thuộc ảnh good): WinCLIP / AnomalyCLIP family.

Bạn muốn tôi phân tích sâu hơn về cách triển khai AnomalyDINO trên 6GB (cỡ model, tiền xử lý cáp, cách kết hợp với SAM 3) không?