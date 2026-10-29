# Andy 2026-10-28 — Viết consultation request cho AI tư vấn dự án LineVue mới (đạt đề bài lần 2: zero-shot, prompt; kết quả cũ; gold; lớp theo Hydro; model)

Nguồn: chat phiên LVL 2026-10-28 (SES-20261028-01), lời Andy nguyên văn (giữ lỗi gõ), hàng đợi #2069.

- #2069: "viết tôi consutation request cho ai tư vấn về dự an linevue_new theo sường báo cáo hôm nay. những vấn đề mà claude đang lo lắng trong sường bài này là gì? list mô tả chi tiết , cần tư vấn cụ thể gì? TÔI CẦN KẾT QUẢ CỦA DỰ ÁN NÀY PHẢI ĐẠT YÊU CẦU THEO ĐỀ BÀI LẦN THỨ HAI CỦA KINETRIC LÀ ZEOSHOT, PROMPT...TẬN DỤNG CÁC KẾT QUẢ CŨ, GOLD DATSET THẾ NÀO, CLASSES NÊN BÁM THEO HYDROSET CHUẨN, CÒN NHỮNG CLASSES KHÁC THÌ GHÉP VÀO ĐÂU HAY TÌM DTASET MỚI TẠO CLASE RIÊNG DISCLORATION...CÁC MODEL THÌ NÊN DÙNG CÔNG NGHỆ NÀO RF RT DETR SAM 3...HAY TIẾP TỤC MODOL HIỆN NAY. ..."

- #2069 (nhắn thêm giữa lúc Claude viết): "THÊM Ý LÀ DỰ ÁN LINEVUE_NEW NÊN TIẾP TỤC PHÁT TRIỄN BÊN TRONG LINEVUE_LABEL HAY TÁCH RIÊNG"
- #2069 (nhắn thêm): "KẾ HOẠCH CHÍNH SẼ LÀM GÌ TRƯỚC ƯU TIẾN. GHI TRONG REQUEST"
- #2069 (nhắn thêm): "VÍ DỤ: CHUẨN HOÁ DATASET, CHUẨN HOÁ GOLD,...HAY THỬ NGHIỆM GÌ HAY TÌM DATAS..."
- #2069 (nhắn thêm): "NGHỈA LÀ QUY TRÌNH CÔNG NGHỆ LƯU ĐÒ THEO HIỆN NAY INEVUE LABLE HAY LÀ THIẾT KẾ MỚI TỐT HƠN"

Ghi chú Claude (không phải lời Andy): "đề bài lần thứ hai của Kinectrics" hiểu = 3 slide James 09/10 (`docs/records/source/20261009_james_slides/`, SRS SL1–SL3: cold start VLM + SAM 3 + gold → vòng Stage 1 / 2 → Phase 1 GPT + Qwen tại chỗ + pipeline một người dùng); lần 1 = scope 16/09. Yêu cầu mới của Andy: **kết quả phải đạt đề bài lần 2**; "classes bám theo Hydro set chuẩn" là định hướng cần tư vấn, chưa phải QĐ. → LVL-CONS-051.
