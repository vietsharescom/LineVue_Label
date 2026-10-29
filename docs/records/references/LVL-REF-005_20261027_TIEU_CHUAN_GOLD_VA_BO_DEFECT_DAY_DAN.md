# LVL-REF-005 — Tiêu chuẩn gold dataset + bộ defect dây dẫn trên không cho LineVue (đề xuất dựa trên Hydro-Québec, Kinectrics, dataset công khai)
ID: LVL-REF-005 | Version: v0.2 | Status: DRAFT | Date: 2026-10-27
Nguồn: [Hydro-Québec open data — images defects electrical conductor](https://www.hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor/) (**V1**, đọc trang gốc 2026-10-27) · Kinectrics brochure Letter tr. 7 + **LineVue 8-page brochure** (`LVL-REF-004/goc/Pictures/20260727_LV_LineVue8PG_Brochure_Web.pdf`, **V1** đọc chữ) · [LVL-REF-004](LVL-REF-004_20261027_MUC_DO_NGHIEM_TRONG_HU_HAI_DAY_DAN.md) (V2) · tìm kiếm dataset (V2) · Andy #1966 / #1968 / #1971 / #1972 ([nguyên văn](../source/20261027_andy_lop_quan_trong_crushed_scratch_discoloration.md)) | Độ tin cậy: V1 cho định nghĩa Hydro-Québec / Kinectrics; phần "đề xuất" = Claude, **chưa là quyết định** | Thẻ: gold, ontology, Class Card, K10, FID-018 / 019

## 1. Tóm tắt (điều cần nhớ)
- **Có sẵn chuẩn ngành định nghĩa đo được:** Hydro-Québec công bố **7 loại hư hại dây + mức nghiêm trọng theo bề rộng sợi** (bảng §3.1) — dùng làm **xương sống** bộ defect LineVue thay cho lớp tự đặt.
- **"Welded" của bộ Hydro = "Melted strands"** (sợi **chảy / dính** do nhiệt — hồ quang, sét), **không phải hàn sửa chữa** (V1: định nghĩa "Partial — strands fused, continuity remains"; repo `hydro_sim.project.yaml` gọi `welded_strand`). → Ý Andy "weld" + "cháy chạm điện" (#1968) **là cùng một lớp**.
- **Kinectrics (nhà làm LineVue)** kiểm trực quan 7 tham số bằng **camera HD + AI**: quá nhiệt · nứt · hư hại · mòn · **ăn mòn** · **đổi màu** · sợi bung (V1) — và **phân 3 mức xanh / vàng / đỏ** (tốt / có ăn mòn-rỗ / nặng) trên báo cáo LineVue (brochure 8 trang tr. 5, V1). Dây đã vận hành **> 70 năm** (tr. 2).
- **Hydro-Québec thiếu** 2 nhóm mà LineVue thực địa cần: **ăn mòn** và **đổi màu do quá nhiệt** (ảnh Hydro tạo trong phòng thí nghiệm) → bổ sung từ Kinectrics + tài liệu ngành (REF-004).
- **Dataset công khai liên quan** (§3.3): CableInspect-AD (Hydro-Québec, phòng thí nghiệm, CC BY-NC-SA 4.0, 12,1 GB) gần nhất; InsPLAD (drone, ~10,6k ảnh, ăn mòn phụ kiện) cho miền **drone** (Andy #1971); phần lớn bộ dây "sợi đứt / bung" của các bài báo **không công bố dữ liệu**.

## 2. Dùng cho
K10 (định nghĩa lớp — James không cung cấp; Andy tự đề xuất) · Class Card v1.6 / FID-018 · gold I-gold / I-handover (FID-019) · lô Stage 1 D5 · thước chính theo nhóm mức độ · yêu cầu drone (Andy #1971). **Chưa vào SRS / FID** — Andy duyệt → QĐ.

## 3. Nội dung
### 3.1 Chuẩn Hydro-Québec (V1, nguyên văn tên lớp / mức)
| Lớp (Hydro-Québec) | Mức | Định nghĩa |
|---|---|---|
| **Melted strands** | Superficial · Partial · Deep | sợi còn phân biệt · sợi dính nhau, còn liên tục · một sợi bị đứt do chảy |
| **Deposits** | Slight · Major | cáp bị vấy, còn thấy sợi · vấy, khó / không thấy sợi |
| **Broken strands** | Partial · Complete · Protruding | hỏng nhưng chưa đứt · đứt nhưng nằm tại chỗ · đứt và chĩa ra |
| **Spaced strands** | Slight · Major | giãn nhẹ, không thấy sợi lớp dưới · thấy được sợi lớp dưới |
| **Crushing** | Slight · Major | vết ép hẹp hơn 1 sợi · rộng hơn 1 sợi |
| **Long scratch** | Slight · Major | xước < ⅓ bề rộng sợi · xước > ⅓ bề rộng sợi |
| **Twisted strands** | Slight · Major | biến dạng hẹp hơn 1 sợi · rộng hơn 1 sợi |

### 3.2 Bộ defect LineVue đề xuất (v0.1) — Hydro-Québec làm xương sống + bổ sung thực địa
| Nhóm | Lớp LineVue đề xuất | Mức (gold ghi `cap`) | Nguồn | LineVue v1.5 hiện tại → quy đổi |
|---|---|---|---|---|
| **A — cơ học** | `broken_strand` | partial · complete · protruding | HQ | (trong crushed / other) → Andy xem |
| A | `crushed` | slight · major (theo bề rộng sợi) | HQ, AFL / USDA | crushed → crushed |
| A | `spaced_strand` (bung / giãn — gồm bird caging) | slight · major (thấy sợi lớp dưới?) | HQ, Kinectrics | (chưa có) |
| A | `twisted_strand` | slight · major | HQ | (chưa có) |
| **B — nhiệt / điện** | `melted_strand` (hồ quang, sét, "welded") | superficial · partial · deep | HQ, OEB / CRIEPI | welded_strand → melted_strand |
| B | `discoloration` (quá nhiệt / ủ) | slight · major (đề xuất: major = vùng sẫm rõ trên nhiều sợi) | Kinectrics, EPRI / USDA | discoloration → discoloration |
| **C — mài mòn / ăn mòn** | `long_scratch` (mài mòn / xước) | slight · major (< / > ⅓ bề rộng sợi) | HQ, Preformed | long_scratch → long_scratch |
| C | `corrosion` (bột trắng nhôm, gỉ thép, rỗ) | slight · major (đề xuất theo 3 mức Kinectrics: vàng / đỏ) | Kinectrics, USDA, MDPI CMD | **nghi trong mold / deposit** → Andy xem mẫu |
| **D — sửa chữa** | `repair` (ống nối / dây quấn) | — (chỉ ghi có) | AFL, T&D World | (chưa có) |
| **E — ít tác động** | `deposit` (bẩn, không ăn mòn) | slight · major | HQ | deposit → deposit (trừ phần là ăn mòn) |
| E | `biological` (rêu / mốc) | — | Andy #1966 | mold → biological (trừ phần là ăn mòn) |
| E | `foreign_object` | — | InsPLAD, reviews | (chưa có) |
| — | `shadow` (không lỗi) · `other` · `ignore` | — | v1.5 | giữ |

### 3.3 Dataset công khai liên quan (V2 trừ khi ghi khác)
| Dataset | Nội dung | Licence / tải | Dùng được cho LineVue? |
|---|---|---|---|
| **CableInspect-AD** (Hydro-Québec, NeurIPS 2024) — [trang dữ liệu mở (V1)](https://www.hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor/) · [arXiv 2409.20353](https://www.arxiv.org/abs/2409.20353) | 7 lớp §3.1 có mức; video phòng thí nghiệm, 3 cáp điển hình bị làm hỏng; nhãn COCO JSON | **CC BY-NC-SA 4.0** · [zip 12,1 GB](https://donnees.solutions.hydroquebec.com/donnees-ouvertes/data/zip/CableInspect-AD.zip) | **Chuẩn định nghĩa** (dùng ngay) · ảnh: tham chiếu / thử nội bộ — **NC: hỏi Andy trước khi dùng cho sản phẩm khách** (L4); repo đã có bản `data/raw/cableinspect_ad` (V0 thư mục tồn tại) |
| **InsPLAD** — [GitHub](https://github.com/andreluizbvs/InsPLAD) · [Mendeley DOI 10.17632/5n3fjgvfyz](https://data.mendeley.com/datasets/5n3fjgvfyz) · [arXiv 2311.01619](https://arxiv.org/abs/2311.01619v1) | ~10,6k ảnh **UAV**, 17 loại phụ kiện, 6 lỗi chủ yếu **ăn mòn**, nhãn cấp ảnh | xem trang (chưa kiểm) | miền **drone** + ăn mòn phụ kiện (không phải sợi dây) |
| MDPI Processes 2024 — [bài](https://www.mdpi.com/2227-9717/12/9/1832) | normal / broken strand / loose strand (UAV) | dữ liệu **không thấy công bố** | chỉ tham khảo lớp |
| Tổng quan [arXiv 2502.07826](https://arxiv.org/pdf/2502.07826) (Hình 4: broken strand, rust & corrosion, foreign object …) · [arXiv 2003.09802](https://arxiv.org/pdf/2003.09802) · [Tehran tower dataset](https://eoge.ut.ac.ir/article_106446_9f738c56f68c8447c5f3a1043581956f.pdf) · [IEEE DataPort insulator](https://ieee-dataport.org/node/4569) · [RailFOD23](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10791632/) | danh mục dataset đường dây (chủ yếu sứ / phụ kiện / vật lạ) | — | tìm thêm theo bảng trong tổng quan |
| TTPLA · PLAD | (tìm kiếm không ra) | — | chưa kiểm |

### 3.4 Tiêu chuẩn gold đề xuất (quy trình vẽ — gom luật đã có + chuẩn HQ)
1. **Vẽ hết, vẽ mù** mọi vết trong khung cáp (DEC-001 box bám sợi), không xem nháp máy (như I-gold task 45).
2. Mỗi vết: **lớp** (§3.2) + **mức** theo định nghĩa đo được (§3.1 — so với **bề rộng một sợi**) + **chắc / không chắc**.
3. **Một vết vật lý = một box**; vết dài nhiều khung → mỗi khung một box (giữ `physical_unit_id`).
4. **Chia theo lượt quay / khối ≥ 120 khung** (QĐ 149) — gold không chung lượt với train.
5. **Kiểm đồng thuận:** Andy vẽ lại mù ~10 % ảnh sau ≥ 1 ngày (đã có QĐ 151 "chấm lại 5 ảnh") → báo tỉ lệ đồng ý theo nhóm A / B / C.
6. **Thước chính theo nhóm mức độ:** recall nhóm **A + B** (không được sót — mục đích thay thợ leo cao, Andy #1971) · nhóm C · nhóm E chỉ mô tả; luật chạm **và** IoU ≥ 0,3 + diện tích ≤ × 2 (RPT-033 §H).
7. **Miền drone:** khi có ảnh drone của khách → một **gold drone riêng** (cùng chuẩn), không trộn với gold robot.

### 3.5 Việc tiếp (đề xuất — chờ Andy)
(1) Andy duyệt §3.2 (giữ / bỏ / gộp lớp) → QĐ → Class Card v1.6 · (2) Andy xem 20 mold + 20 deposit → có phải ăn mòn · (3) quy đổi nhãn cũ bằng bảng (không vẽ lại — CA-067); thêm **mức** cho vết cũ chỉ khi Andy duyệt (tốn công) · (4) licence CC BY-NC-SA của CableInspect-AD với dự án khách · (5) hỏi khách ảnh drone mẫu.

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.2 | 2026-10-27 | Đính chính licence CableInspect-AD: CC-BY-NC 4.0 → **CC BY-NC-SA 4.0** (CA-072; bản gốc `license.txt` = Attribution-NonCommercial-ShareAlike 4.0, V0). §3.2 nay được thay bằng LVL-RPT-035 Phụ lục A (Class Card v1.6 DRAFT) |
| v0.1 | 2026-10-27 | Tạo (Andy #1966 / #1968 / #1971 / #1972) |
