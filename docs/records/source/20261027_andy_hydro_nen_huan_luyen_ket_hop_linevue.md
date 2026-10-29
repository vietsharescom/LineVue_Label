# Andy 2026-10-27 — So sánh dataset Hydro và LineVue; lấy chuẩn class set hiện nay + toàn bộ Hydro làm nền huấn luyện, kết hợp LineVue

Nguồn: chat phiên LVL 2026-10-27 (SES-20261028-01), lời Andy nguyên văn (giữ lỗi gõ), hàng đợi #2057 — sau #2054 (thống kê lỗi LineVue), #2055 (so sánh với CableInspect-AD) và #2056 (kết quả Auto_Label).

- #2057: "cho tôi báo cáo so sánh 2 đataset của hydro và linvue thế nào bao gồm tất cả kể cả đường dây và hình ảnh đại diện. tôi muốn lấy chuẩn classet hiện nay và toàn bộ dataset của hydro làm nên huấn luyện và kết hơp đataset linevue vào. cho tôi báo cáo làm thế nào"

Ghi chú Claude (không phải lời Andy): đây là **ý định mới**, khác các luật đang hiệu lực — SRS D-01 ("Hydro chỉ làm dataset thử / tham khảo khi chưa có dữ liệu LineVue"), FID-007 §2 "Không làm: pretrain từ Hydro / hydro_sim / khách khác cho model giao khách", LVL-DS-001 (CC BY-NC-SA 4.0: "không giao model train trên bộ này cho khách"). Phân tích + phương án: LVL-RPT-036. Chưa là quyết định — cần Andy (đổi quyết định + licence, L4).
