# LVL-RPT-033 — Báo cáo cải tiến sau EXP-056 chính thức + 3 tư vấn (Pilot / Grok / GPT) và hiệu chỉnh kế hoạch tới deploy
ID: LVL-RPT-033 | Version: v0.6 | Status: APPROVED | Date: 2026-10-27
Truy vết: SRS-P1-004 / 005 / 006 / 007 · SRS-ST2-001 · [LVL-EXP-056 v0.6](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/README.md) §4g / §4h / §5 · [LVL-CONS-048](../../consultations/LVL-CONS-048_20261027_DANH_GIA_EXP056_VA_KE_HOACH.md) (P1–P19 · G1–G16 · T1–T17) · [FID-019](../../../features/LVL-FID-019_20261026_TICH_HOP_PIPELINE_VONG_LOI_LINEVUE.md) · QĐ 117 / 134 / 143 / 151 / 152 / 153 · kế hoạch `configs/pipeline_map.yaml`
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (duyệt kế hoạch) | Số: **V0** = đo / đọc trong repo phiên 27/10 · **V1** = đọc nguồn gốc · **V3** = giả thuyết chưa kiểm

## 0. Tóm tắt — Andy cần quyết gì
| # | Câu hỏi cho Andy | Đề xuất Claude | Vì sao (một dòng) |
|---|---|---|---|
| Q1 | Thêm bước **E1 chẩn đoán vết sót** (dự đoán lại VALID không cắt top-10, phân loại nguyên nhân) trước D5? | **GO** — ~15 phút GPU, 0 USD | Cả 3 tư vấn + số V0: ~50 % vết (chạm) / ~70 % (IoU 0,3) chưa có nháp; chưa biết vì sao |
| Q2 | Thêm **E2 gộp R0-full + R1-tile** (union → NMS → top 10) chấm trên VALID? | **GO có điều kiện** (sau E1, chỉ VALID, giữ K = 10) | V0: hai nhánh bắt vết khác nhau — trần hợp 0,72 vs 0,52 (§B3) |
| Q3 | Sửa README **EXP-052 (D2)**: đo gọi tên ảnh mẫu trên **box nháp RF-DETR**, không chỉ box Andy? | **GO** | 3 / 3 tư vấn + V0: RF-DETR không gọi tên (≈ đoán 1 lớp); 0,48 / 0,80 là trên box người |
| Q4 | **D5 / EXP-059** chấm thêm IoU ≥ 0,3 + tỉ lệ diện tích, ứng viên = R1-tile · R0-full · (E2 nếu đạt)? | **GO** (sửa README trước khi chạy) | V0: luật chạm và IoU cho hai chiều ngược nhau (§B2) |
| Q5 | **Đóng D1** (bỏ EXP-054 B2 GPT, tốn tiền)? | **Đóng** | B1 đã INCONCLUSIVE; trần GPT dưới RF-DETR (CONS-048 P8) |
| Q6 | Deploy **2 mức**: pilot nội bộ (người duyệt 100 %) sau D3 + D9; khách hàng sau D7? | **GO** — ghi vào PA-042 | GPT T15; QĐ 73 Phase 1A / 1B |
| Q7 | Gửi lại báo cáo EXP-056 **v0.6** cho 3 tư vấn (họ đọc v0.4)? | Tuỳ Andy — **không bắt buộc** | Ý mới của v0.6 đã đối chiếu V0; tư vấn chỉ thêm ý kiến, không thêm số |
| Q8 | Mốc R / P / F1 ≥ 0,60 (GPT) thay mục tiêu QĐ 143 (R 0,55 / F1 0,60)? | **Nhận làm mốc hướng tới, không làm cổng deploy** — kèm diện tích nháp / vết ≤ × 2, K 10, đo trên I-gold (§H) | Luật chạm thưởng box to; VALID quá ít video; deploy = tiết kiệm công (QĐ 117) |

**Đã chốt (Andy #1949 "cập nhật kết luận vào báo cáo và cập nhật vào kế hoạch ưu tiên gì trước" → QĐ 154):** nhận đề xuất Q1–Q6 → kế hoạch `pipeline_map.yaml` sửa theo §I. Q7 không gửi lại. **Q8 (mốc 0,60) = mốc hướng tới, chưa thay QĐ 143** — Andy chốt riêng nếu muốn đổi. README EXP-052 / EXP-057 / EXP-059 vẫn phải sửa rồi Andy duyệt từng cái trước khi chạy.

**Kết luận (một đoạn):** RF-DETR (R1-tile, checkpoint cuối) đã thay N3 làm nguồn nháp vị trí (VALID R 0,52 / P 0,59 vs 0,29 / 0,48). Thiếu chủ yếu là **recall**, và phần thiếu lớn nhất là **mold** (0,38 vs lớp khác 0,59): nâng mold ngang lớp khác ⇒ R tổng ~0,59. Hai nhánh R0-full / R1-tile bắt vết khác nhau (trần hợp 0,72) → gộp là đòn bẩy rẻ nhất chưa thử. Luật chạm thưởng box to → mọi mốc phải kèm giới hạn kích thước box (× 2) và IoU 0,3. RF-DETR không gọi tên → tên lấy từ ảnh mẫu, phải đo trên box nháp. Deploy 2 mức: nội bộ (sau D9 + D3) · khách hàng (sau D4 + D5 + D7).

## A. Đã có gì (V0 — chi tiết EXP-056 §4g / §4h)
| Chỉ số (VALID 15 ảnh / 172 vết, K 10, checkpoint cuối) | N3 (cách cũ) | R0-full (1 lớp, cả ảnh) | R1-tile (nhiều lớp, ô dải) |
|---|---|---|---|
| R@10 luật chạm (thước chính) | 0,29 | 0,52 | 0,52 |
| P luật chạm | 0,48 | 0,60 | 0,59 |
| **R IoU ≥ 0,3** (thước phụ §0) | 0,15 | **0,17** | **0,31** |
| Diện tích nháp / vết (trung vị) | × 0,9 | **× 4,6** | × 0,9 |
| R bỏ mold + discoloration | 0,35 | 0,62 | 0,62 |
| GT3 (24 ảnh, một lần, khoá) R chạm / IoU 0,3 | — | 0,52 / 0,17 | 0,45 / 0,29 |
| Gọi tên top-1 trên nháp đúng chỗ (mốc đoán 1 lớp) | — | — (1 lớp) | 0,43 (0,38) VALID · 0,45 (0,39) GT3 |

Checkpoint chốt (QĐ 152, `selection.json`): R1-tile `last.ckpt` sha256 `cb91beaf14298fd7…` · mốc R0-full `last.ckpt` `9ab5edc615c8279d…` (`runs/LVL-EXP-056/chinh_thuc/models/`, ngoài git).

![Hình EXP-056 1c — luật chạm vs IoU; ×N = box nháp to gấp N lần vết](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/figs/fig1c_luat_ghep_cham_vs_iou.png)

## B. Nút thắt — có chứng cứ (V0)
**B1. Vị trí (vết không có nháp) là nút thắt lớn nhất.** R0-full / R1-tile bỏ sót ~48 % vết theo luật chạm, ~70 % theo IoU ≥ 0,3. Cả 3 tư vấn đồng ý (P4 · G6 · T3). Chưa biết nguyên nhân (không có nháp? bị NMS? ngoài top-10? mép ô? khung cáp?) — **chưa đo** → E1.

**→ E1 đã đo (V0 27/10, EXP-056 §4h (6d)):** với R1-tile, **~85 % vết đã có nháp khớp (IoU ≥ 0,3)** nhưng phần lớn nằm ngoài top-10 (VALID: 54 trong top-10 · 26 hạng 11–20 · 70 hạng > 20 · 20 không có) → **nút thắt R1-tile = xếp hạng / điểm, không phải phát hiện**. R0-full: 92 / 172 vết không có nháp khớp (box sai hình). Đòn bẩy rẻ mới: **sắp xếp lại nháp R1-tile** (hạn mức nháp theo ô / chấm lại điểm) — chưa đo; đề xuất thêm vào kiểm chéo E2 (cần Andy duyệt vì ngoài kế hoạch QĐ 156).

**B2. Thước chính (luật chạm) thưởng box to.** R0-full "thắng" GT3 (0,52 vs 0,45) nhờ box × 6,3 diện tích vết; IoU ≥ 0,3 đảo chiều (0,17 vs 0,29). Box to gấp 6 lần vẫn phải vẽ lại → không tiết kiệm công (QĐ 117). **Cả 3 tư vấn chưa thấy phân tích này** (đọc v0.4) nên đều nghiêng R0-full — không nhận (CONS-048 C4: hai AI cùng ý ≠ đúng).

**B3. Hai nhánh bổ sung nhau.** VALID luật chạm: cả hai bắt 56 · chỉ R0-full 34 · chỉ R1-tile 33 · cả hai sót 49 → **trần hợp 0,72** (từng nhánh 0,52); GT3 0,67. IoU ≥ 0,3: phần riêng chủ yếu R1-tile (40 vs 17). → E2 có cơ sở (GPT T8 đặt điều kiện này — **đạt**). Trần oracle ≠ hiệu suất thật (gộp phải giữ 10 nháp / ảnh).

**B4. Mold.** Lớp khó nhất (VALID R 0,30–0,42, GT3 0,22–0,38); bỏ mold + discoloration → R +0,10. Gọi tên mold 1 / 23 (VALID), 4 / 18 (GT3).

**B5. Gọi tên.** RF-DETR nhiều lớp dồn về `crushed` (60 / 89 nháp); top-1 chỉ hơn đoán mù 1 lớp ~0,05; tên không ổn định giữa các lần train. Ảnh mẫu (EXP-053) top-1 0,48 / top-3 0,80 — nhưng **trên box Andy**, chưa đo trên nháp (P6 sai · G14 / T12 đúng).

**→ D2 đã đo (V0 27/10, EXP-052 v1.1 — INCONCLUSIVE):** ảnh mẫu (91 ảnh / 652 box, bỏ VALID; logistic chọn bằng kiểm chéo) trên **nháp R1-tile đúng chỗ** top-1 **0,427** (= RF-DETR tự gọi) / top-3 **0,83** — nhưng mốc "luôn gợi ý crushed · long_scratch · mold" top-3 **0,97**; trên box Andy cũng 0,40 / 0,84. → VALID gần như 4 lớp, top-3 mặc nhiên đúng; **chưa cách gọi tên nào hơn danh sách cố định**. Đề xuất D3: danh sách lớp thứ tự cố định cho người chọn, không đầu tư module gọi tên lúc này (Andy quyết).

![Hình EXP-056 9 — gọi tên RF-DETR: top-1 vs mốc đoán 1 lớp; ma trận nhầm](../../../../experiments/LVL-EXP-056_20261025_RFDETR_O_DAI_CAP_2X2/figs/fig9_goi_ten.png)

**B6. Không phải nút thắt (đã đo, không đầu tư thêm):** bóng — FP trên bóng 3–10 % < ngưỡng ghi trước 20 % (G8) · box "cả dải" — đổi R ≤ 0,02 (G10 / T6) · GPT chia đoạn — EXP-054 B1 INCONCLUSIVE (P8) · kho ảnh lành sạch — EXP-055 INCONCLUSIVE (P11) · prompt cleanup — Qwen M2 / N2 không nâng mold (P15).

## C. Ba tư vấn — đúng / sai (chi tiết: CONS-048 §2)
| Ý | Pilot | Grok | GPT | Kết luận Claude (kiểm chứng) |
|---|---|---|---|---|
| RF-DETR > N3 | ✔ | ✔ | ✔ | **Đúng** (V0) |
| Chọn R0-full | ✔ ("sáng giá nhất") | ✔ ("chọn ngay") | ✘ ("chưa đủ bằng chứng đổi") | **Không nhận** — chỉ đúng theo luật chạm (B2); giữ QĐ 152 |
| Thêm dữ liệu = đòn bẩy số 1 | ✔ (0,08 → 0,52) | ✔ | ✔ (có mục tiêu) | **Đúng hướng, độ lớn bị phóng đại**: theo IoU ≥ 0,3 dữ liệu giúp +0,08…+0,10 (P5) |
| Gọi tên đủ tốt | ✔ | ✘ (tách riêng) | ✘ (đo trên nháp) | **Chưa đủ** — đúng chỗ + đúng tên ~20 % vết (B5) |
| GPT chia đoạn / kho sạch / prompt | ưu tiên A | — | — | **Đã làm, INCONCLUSIVE** (B6) |
| Hard-negative bóng | — | ✔ | ✔ | **Không đạt điều kiện** (B6) |
| Chẩn đoán trước, không train lại mù | — | một phần | ✔ | **Nhận** → E1 / E2 |
| Deploy 2 mức (nội bộ / khách) | — | — | ✔ | **Nhận** → §E |

## D. Cải tiến đề xuất — GO / HOLD
| Mã | Việc | Nhắm cải thiện | Chi phí (V0 / V3) | Ai | Quyết định đề xuất | Nguồn |
|---|---|---|---|---|---|---|
| **E1** | Chẩn đoán vết sót: dự đoán lại VALID với R0-full / R1-tile cuối **không cắt top-10** (lưu thô, trước NMS); phân loại mỗi vết sót: không có nháp · bị NMS · ngoài top-10 (K 11…20) · mép ô · ngoài khung cáp · UNKNOWN; R theo K 1…20 (K > 10 chỉ chẩn đoán) | Hiểu B1 → chọn sửa dữ liệu / hình học / xếp hạng | GPU ~10–15 s / nhánh (V0 bước predict §4g) + CPU; 0 USD | Claude | **GO** | T7 / T9 / T11 · CONS-048 |
| **E2** | Gộp R0-full + R1-tile: union → NMS 0,5 → xếp điểm → top 10; chấm luật chạm + IoU 0,3 + diện tích, **chỉ VALID**, so từng nhánh cùng K = 10; không chọn trên GT3 | B1 + B3: R trần 0,72 | CPU (dự đoán đã lưu); vận hành: chạy 2 model / ảnh (~2 × thời gian nháp) | Claude | **GO có điều kiện**: sau E1; nếu thắng luật 2b cả hai thước → ứng viên thứ 3 ở D5 | T8 / G15 · B3 |
| **D2′** | Sửa README EXP-052: gọi tên ảnh mẫu (DINOv2 + logistic) **trên box nháp RF-DETR** (crop box / box + ngữ cảnh / theo mask), top-1 / top-3 / macro + lớp hiếm | B5 | CPU / GPU nhỏ, 0 USD; ~1–2 giờ Claude (V3) | Andy duyệt → Claude | **GO** | P6 / G14 / T12 |
| **D5′** | Sửa README EXP-059 trước khi chạy: ứng viên R1-tile · R0-full · (E2); thêm thước IoU ≥ 0,3 + tỉ lệ diện tích + chi phí vận hành; lô Stage 1 ưu tiên **mold + vết ≤ 13 px** qua `batch_select` (không vẽ tay kiểu task 44) | B1 / B2 / B4 | Không thêm GPU; công Andy theo lô Stage 1 (V3 — nhân hệ số ≥ 3, CA-067) | Andy duyệt → Claude | **GO** | P13 / G11 / T10 · QĐ 152 |
| — | RF-DETR resolution 640 / epoch / cosine LR | B1 | GPU 6 GB, 512 dùng 4,6 GB → 640 có thể vượt (chưa đo) | — | **HOLD** — chỉ sau D5 nếu R dừng tăng | G13 |
| — | Ensemble chính thức / RF-DETR-Medium / multi-scale | B1 | chưa đo | — | **HOLD** | G15 / T14 |
| — | EXP-054 B2 (GPT, tốn tiền) | — | ~0,5–1 USD (V3) | — | **HOLD → đóng D1** | P8 |
| — | Hard-negative bóng · kho ảnh lành · prompt cleanup · lọc box cả dải | — | — | — | **Không làm** (B6) | G8 / P11 / P15 / T6 |
| — | Đổi mục tiêu R / P / F1 lên 0,60–0,65 · đổi ngưỡng giữ model ΔR ≥ 0,05 | — | — | — | **Không tự đổi** — QĐ 143 / 151 còn hiệu lực; Andy quyết | T14 / G12 |

**Kỳ vọng:** không đưa số dự báo (mọi con số tư vấn đưa là V3). Mốc thật duy nhất: trần E2 (oracle) 0,72 luật chạm / 0,41 IoU 0,3 trên VALID.

## E. Kế hoạch hiệu chỉnh (đề xuất — chưa sửa `pipeline_map.yaml`, chờ Andy)
| Mã | Hiện tại | Đề xuất sửa |
|---|---|---|
| D1 | đang — còn EXP-054 B2 | **xong / đóng** (B2 HOLD) |
| **E1** | — (mới) | Chẩn đoán vết sót — Claude, trước D5 · GO |
| **E2** | — (mới) | Gộp R0-full + R1-tile trên VALID — Claude, sau E1 · có điều kiện |
| D2 | chờ Andy duyệt README EXP-052 v0.3 | README thêm đo **trên box nháp** (D2′) → duyệt → chạy **song song D3** (D3 cần tên top-3) |
| D3 | EXP-057: RF-DETR ô dải (lọc box cả dải, checkpoint cuối) → SAM 3 → OBB → tên top-3 → CVAT | bỏ "lọc box cả dải"; nguồn = R1-tile cuối (QĐ 152); tên top-3 = ảnh mẫu (D2), **không** lấy lớp RF-DETR |
| D5 | EXP-059 so R1-tile vs R0-full trên I-gold | D5′: + IoU 0,3 / diện tích / chi phí; + E2 nếu đạt; lô Stage 1 nhắm mold + vết mảnh |
| D8 | Qwen tại chỗ (EXP-061) | giữ — **vì yêu cầu slide 3 (SRS-P1-002…004)**, không vì độ chính xác (P9) |
| D9 | bước 8 còn lại | giữ — **việc Claude số 1** (chặn D5 + deploy nội bộ) |
| PA-042 deploy | chưa có ngày | **hai mức** (GPT T15): (1) **pilot nội bộ** — điều kiện: D9 xong + D3 micro-pilot đạt (box → mask → OBB → top-3 → CVAT sửa được, không mất nhãn), người duyệt 100 % · (2) **khách hàng** — sau D4 (giờ công) + D5 (I-gold) + D7 (EXP-060 một lần) |

**Thứ tự đề xuất:** D9 bước 8 (Claude) ∥ Andy duyệt D2′ + EXP-057 → E1 (Claude, ngắn) → D3 micro-pilot (Andy) + D2 (Claude) → **pilot nội bộ** → E2 → D4 → D5′ → D10 → D7 → **deploy khách hàng**. Không ghi ngày (CA-067: ước giờ người sai × 5).

## H. Mục tiêu R / P / F1 — GPT đề xuất R ≥ 0,60 · P ≥ 0,60 · F1 ≥ 0,60, sau đó F1 ≈ 0,65 (Andy #1947)
**Khoảng cách từ hiện tại (V0, VALID, K 10, checkpoint cuối, luật chạm):**

| | R | P | F1 | Thiếu so 0,60 / 0,60 / 0,60 |
|---|---|---|---|---|
| R1-tile (chọn, QĐ 152) | 0,52 | 0,59 | 0,55 | R −0,08 · P −0,01 · F1 −0,05 |
| R0-full (mốc) | 0,52 | 0,60 | 0,56 | R −0,08 · P đạt · F1 −0,04 |
| Mục tiêu hiện hành QĐ 143 | ≥ 0,55 | — | ≥ 0,60 | — |

**Có cơ sở nào cho thấy 0,60 với tới được? (chỉ số đo được, không dự báo)**
- **Có trần:** gộp hai nhánh (oracle) R 0,72 luật chạm (§B3) → R 0,60 nằm **dưới** trần; nhưng gộp thật phải giữ 10 nháp / ảnh nên P có thể giảm — chưa đo (E2).
- **Có độ dốc:** đường học R1-tile 39 → 85 ảnh: R 0,46 → 0,52 (+0,06 cho +46 ảnh, VALID 3 video, KTC rộng) — chưa bão hoà; D5 thêm nhãn theo vòng.
- **Mold là phần thiếu chính:** bỏ mold + discoloration R đã 0,62 (P 0,53) → R 0,60 phụ thuộc gần hết vào nâng mold (VALID 60 / 172 vết là mold).
- **Không có số nào** cho F1 0,65 → V3.

**Ba điều kiện để một mục tiêu R / P / F1 có nghĩa (đề xuất Claude):**
1. **Phải đi kèm giới hạn kích thước box.** Luật chạm thưởng box to (§B2): một model chỉ cần vẽ box dài hơn là R / P tăng mà người vẫn phải vẽ lại → trái QĐ 117. Đề xuất ràng buộc: **diện tích nháp / vết (trung vị) ≤ × 2** và báo kèm **R IoU ≥ 0,3** (hiện R1-tile 0,31 — chưa có cơ sở đặt đích riêng cho IoU, chỉ theo dõi).
2. **Phải cố định K = 10 và đo trên tập độc lập.** P và F1 đổi theo K. KTC 95 % theo video của R rộng 0,10–0,19 (V0: VALID R0-full best [0,48; 0,67] · GT3 R0-full cuối [0,45; 0,60]) → chênh 0,05 không phân biệt được; **xác nhận trên I-gold** (30 ảnh / 15 khối / 113 vết lỗi (+ 25 shadow), vẽ mù — D5), không trên GT3 (trùng video) hay VALID (đã dùng chọn).
3. **Không phải cổng deploy.** Cổng deploy = tiết kiệm công (QĐ 117: D4 giờ công) + test bàn giao một lần (D7 / EXP-060) — GPT cũng ghi "F1 0,65 không tự động đồng nghĩa có thể deploy" (T17).

**H2. Làm gì để tăng — 4 đòn bẩy, xếp theo bằng chứng (Andy #1948 "muốn nghe phân tích Claude làm gì tăng lên"):**

| # | Đòn bẩy | Tăng chỉ số nào | Bằng chứng (V0) | Kịch bản số học (không phải dự báo) | Chi phí |
|---|---|---|---|---|---|
| 1 | **Nâng mold** — lô Stage 1 D5 chọn ảnh có mold (`batch_select`), Andy sửa nháp → train lại | **R** (chính) | Mold 60 / 172 vết VALID; R1-tile bắt 23 / 60 (0,38) trong khi lớp khác 0,59; dữ liệu đã giúp (+0,06 R khi 39 → 85 ảnh) | R mold 0,38 → 0,50 ⇒ R tổng **0,56**; → 0,60 ⇒ **0,59** (lớp khác giữ 0,59) | Công Andy theo lô (sửa nháp, không vẽ từ đầu) |
| 2 | **Gộp R0-full + R1-tile** (E2) — union → NMS → top 10 | **R** | 67 vết chỉ một nhánh bắt (34 + 33); trần hợp 0,72 (§B3); mold mỗi nhánh bắt riêng 14 / 12 vết | Trần R 0,72 nếu xếp hạng hoàn hảo; thực tế thấp hơn vì cắt 10 nháp — **chưa đo** | CPU, 0 nhãn; vận hành chạy 2 model |
| 3 | **Rà "báo sai" xem có phải vết Andy sót** — xem crop 61 FP của R1-tile trên VALID | **P** (đo đúng hơn) | Task 44: Andy thêm **132 vết crushed / long_scratch bị sót** trên ảnh đã vẽ trước (CA-067) → nhãn "đầy đủ" vẫn sót; FP trên bóng chỉ 5 % → FP còn lại nằm trên cáp | Nếu 1 / 3 FP là vết sót: P 0,59 → **0,73** (nhưng R có thể **giảm** vì thêm vết vào thước) — chỉ là kịch bản | ~20–30 phút Andy xem 61 crop (V3 — nhân × 3) |
| 4 | **Xếp hạng / số nháp** (E1) — kiểm vết sót có nháp ở hạng 11–20 không; ngưỡng điểm thấp → ít hơn 10 nháp | R (nếu nháp nằm ngoài top-10) hoặc **P / F1** (nếu cắt nháp điểm thấp) | Đường R@K còn tăng ở K 9 → 10 (0,49 → 0,52, Hình 4a) → có thể còn vết ở hạng > 10 | chưa đo | GPU ~15 s / nhánh |

**Không phải đòn bẩy (đã đo):** lọc box cả dải (ΔR ≤ 0,02) · hard-negative bóng (FP bóng 5 %) · RF-DETR tự gọi tên (không ảnh hưởng R / P vị trí) · GPT / kho ảnh lành / prompt (§B6).

**Thứ tự Claude đề xuất:** (4) E1 trước — rẻ nhất, cho biết (2) có đáng không → (2) E2 → (3) rà FP song song (để thước đúng trước khi đặt mốc) → (1) D5 vòng mold — **đòn bẩy lớn nhất nhưng chậm nhất** (cần D9 + D3 trước). Kịch bản (1) cho thấy: **chỉ riêng nâng mold lên ngang lớp khác đã đưa R gần 0,60**; P 0,60 hiện đã sát; F1 0,60 khi R ≈ P ≈ 0,60.

**Đề xuất (cần Andy quyết — đổi QĐ 143):**
- **Mốc hướng tới (không phải cổng):** R ≥ 0,60 · P ≥ 0,60 · F1 ≥ 0,60 tại K = 10, luật chạm, **kèm** diện tích nháp / vết ≤ × 2, đo trên **I-gold** ở D5; F1 ≈ 0,65 = mốc sau, chỉ đặt khi D5 vòng 1 cho thấy độ dốc.
- **Giữ cổng:** pilot nội bộ = D3 micro-pilot đạt + D9; khách hàng = D4 (giờ công) + D7.
- **Đường tới mốc (thứ tự theo chi phí):** E1 chẩn đoán (0 nhãn) → E2 gộp (0 nhãn, trần 0,72) → D5 vòng nhãn nhắm mold / vết mảnh → chỉ khi dừng tăng: resolution 640 (HOLD).

## I. Kế hoạch ưu tiên — dữ liệu · model · đánh giá · Andy làm gì · GPU (QĐ 154; kiểm V0 27/10)
**Dữ liệu đã kiểm (V0, manifest v4 `projects/linevue/split/v4/manifest.json` 2 230 ảnh: train_fit 1 283 · hold 424 · train_dev 296 · test 226):**

| Tập | Nội dung | Tệp | Dùng để |
|---|---|---|---|
| **TRAIN** | 85 ảnh / 12 video / 566 vết (`train_fit`, nhãn đầy đủ) | `splits/valid_selection_v1.json` train 45 + `_ext.json` +40 · nhãn `labels/m0_rare_labels.json` + `labels/ra54_v1_5.json` | train RF-DETR |
| **VALID** | 15 ảnh / 3 video (inspection_15 · 22 · 29) / 172 vết | `splits/valid_selection_v1.json` (sha `52f1a1e1…` khoá) | chọn / so cấu hình (đã dùng nhiều lần → lạc quan) |
| **GT3** | 24 ảnh / 13 video / 254 vết (9 / 13 video có trong TRAIN) | `labels/gt3_v1_3.json` | **đã chấm một lần, khoá** — chỉ mô tả, không chọn |
| **I-gold** | 30 ảnh / 15 khối / 113 vết lỗi (+ 25 shadow), `inspection_14` (`test`, chưa ai train), vẽ mù | `labels/igold_v1_labels.json` (khoá 27/10) | **ô 16 giữ / bỏ model (D5)** — tối đa 3 lần đọc (QĐ 151) |
| **I-handover** | 50 ảnh / 16 khối, `inspection_14` | `projects/linevue/handover/handover50_v2.json` | **D7 bàn giao — chạy MỘT lần, cuối cùng** |
| **Kho lô Stage 1** | **902 ảnh** `train_fit` chưa vẽ (trừ nhãn đã có, GT3, video VALID); nhiều nhất inspection_20 (200) · 09 (149) · 19 (142) · 04 (113) | manifest + sổ nhãn | lô Stage 1 D5 (EXP-059 ghi 1 223 — số trước task 44 / trước loại video VALID; cập nhật khi sửa README) |

**Đối chiếu với kho dữ liệu sinh lại 27/10 (V0, `LINEVUE_DATA_TABLE.xlsx` bản chụp CVAT `20261027T1500Z`, Andy #1951):** nhóm `train_fit` = ra54 53 · m0_tangmau 60 · task39 99 · s1b002 4 · **chưa xét 1 067** (= 1 283 ✔) · test = **I-gold 30** · handover50 v2 50 · còn lại 146 (không chồng) · GT3 24 · gold_dev 50 · train_dev 246 · hold 400. Ảnh mẫu (`nhan_train+anh_mau`) **112 ảnh / 847 box**; I-gold ghi mục đích `thuoc_igold` (không train, rò ảnh mẫu ∩ thước = 0).
- **Kho lô Stage 1 (D4 / D5) 902** = 1 067 chưa xét − 165 ảnh thuộc video VALID (inspection_15 / 22 / 29 — lấy vào train sẽ rò VALID). D4 (30 ảnh M0) và D5 (lô 50) phải lấy **không trùng** nhau từ kho này.
- **Lệch cần sửa:** README EXP-052 (D2) ghi ảnh mẫu "112 ảnh / **679** box" → bảng mới **847** box (thêm 198 box task 44, trừ box cũ bị sửa / xoá) — sửa khi làm D2′.
- **Sau E3** (nhãn VALID v2) và sau **task 43** (Andy đánh dấu mask / OBB, EXP-053 lần B): kéo về → `rebuild_data_store.py` (AIMS §13.2) → đối chiếu lại bảng này.

**VALID 15 ảnh quá ít cho E1–E3 (Andy #1955) — đề xuất mở rộng theo mục đích (chờ Andy duyệt):**

| Việc | Mục đích | Dữ liệu đề xuất | Luật |
|---|---|---|---|
| E1 chẩn đoán vết sót | mô tả, không chọn | **VALID + GT3 = 39 ảnh / 426 vết** | GT3 khoá = không chọn trên GT3; mô tả nguyên nhân được (như §4h) |
| E2 gộp R0-full + R1-tile | **chọn** gộp / không | **kiểm chéo 5 phần theo video trên TRAIN + VALID = 100 ảnh / 738 vết / 15 video** (mỗi phần: train trên 4 phần, dự đoán phần để ra → dự đoán ngoài-phần cho cả 100 ảnh) | không dùng GT3 / I-gold; mỗi ảnh chấm bởi model chưa thấy video của nó; KTC theo 15 video |
| E3 rà báo sai | sửa nhãn | VALID (→ v2); GT3 chỉ khi Andy muốn (→ GT3 v1.4, bản mới) | không ghi đè bản khoá |
| — | D5 giữ / bỏ | I-gold — **không** dùng cho E1–E3 | 3 lần đọc (QĐ 151) |

**→ QĐ 156 (Andy #1959): DUYỆT** bảng trên + D2 bản gọn (EXP-052 v1.0, ngưỡng top-3 trên nháp ≥ 0,80) + chạy theo thứ tự: **E1 → D2 → E2 (nền) ∥ D9 bước 8 → E3 / D3 (Andy)**.

**E2 — luật GHI TRƯỚC khi chạy (Andy #1960 "a", 2026-10-27; code `experiments/LVL-EXP-056…/cv_e2.py`):**
- **Chia:** 100 ảnh (TRAIN 85 + VALID 15) theo **video** (`units` của `valid_selection_v1` + `_ext`) thành **5 phần**, seed 20261027, gán tham lam cân số vết; mỗi phần: train R1-tile + R0-full (công thức EXP-056 §2, 15 epoch, seed 0, **checkpoint cuối**) trên 4 phần → dự đoán thô (không cắt top-10) phần để ra → ghép **dự đoán ngoài-phần** cho cả 100 ảnh. Không dùng GT3 / I-gold.
- **4 nhánh chấm (K = 10):** (1) **R1-tile** (mốc) · (2) R0-full · (3) **gộp**: hợp nháp sau NMS hai nhánh → NMS IoU 0,5 → xếp theo điểm gốc → top 10 · (4) **R1-tile hạn mức theo ô**: nháp sau NMS gán vào ô chứa tâm box; xoay vòng các ô theo thứ tự dọc dải, mỗi lượt lấy nháp điểm cao nhất còn lại của ô → đủ 10.
- **Thước:** luật chạm (ghép tâm 1–1) · IoU ≥ 0,3 (1–1) · diện tích nháp / vết (trung vị) · FP / ảnh · KTC bootstrap theo **15 video**. **Thắng** = luật 2b so (1) theo luật chạm (ΔR ≥ +0,05, ≥ 2 / 3 số video cùng chiều, P ≥ 0,5, FP ≤ 1,5 ×) **và** R IoU 0,3 không kém (1) quá 0,02 **và** diện tích ≤ × 2. Thắng → ứng viên ở D5 (I-gold); không thắng → giữ R1-tile.

**→ E2 đã chạy (V0 27/10 17:32 UTC, EXP-056 §4h (6e)):** 100 ảnh / 738 vết / 15 lượt — R1-tile R 0,55 / IoU 0,34 · R0-full 0,56 / 0,17 (box × 6,7) · **gộp 0,60 / 0,33, F1 0,51** (ΔR +0,049, 9 / 15 lượt — hụt ngưỡng +0,05) · hạn mức theo ô 0,55 (không giúp) → **không nhánh nào thắng; giữ R1-tile**; gộp = ứng viên tuỳ chọn ở D5 nếu Andy muốn (không bắt buộc).

**D4 và D5 làm gì (Andy #1958; V1 `pipeline_map` + README EXP-058 / 059):**
- **D4 = EXP-058 — đo giờ công 30 ảnh:** sửa nháp máy có nhanh hơn vẽ tay không (QĐ 117, ô 5 B, bằng chứng deploy khách). 15 cặp ảnh tương tự / 6 task CVAT: một ảnh Andy **sửa nháp** (nháp pipeline D3), ảnh kia **vẽ tay**, có bấm giờ → so giờ + chất lượng. Andy ~3–4,5 giờ (V3, × 3 — CA-067), chia buổi. Cần D3 xong.
- **D5 = EXP-059 — vòng học thật (slide 2 ô 7–16):** lô 50 ảnh từ kho 902 (8 canary Andy vẽ mù trước) → nháp → Andy sửa 42 ảnh → ô 11 Andy quyết "đủ nhãn?" → train v1 trên mọi nhãn duyệt (85 + lô) → v1 nháp lô sau → ô 16 chấm **I-gold** (≤ 3 lần đọc) → giữ / bỏ / rollback. GPU ~25 phút / lô nền. README sửa trước khi chạy (QĐ 154: IoU 0,3, lô ưu tiên mold, thước có lớp, ứng viên R0-full / E2). Cần D9 xong; ảnh D4 và D5 không trùng.

GPU kiểm chéo: 5 phần × (R1-tile ~18 phút + R0-full ~7 phút) ≈ **~2 giờ (V3** — suy từ thời gian train 85 ảnh §4g; mỗi phần ít ảnh hơn) — chạy nền buổi tối, Andy không làm gì. Kèm theo: mold đo trên **183 vết** (TRAIN 123 + VALID 60, V0 §4g) thay vì 60.

**Model đã chốt (QĐ 152, `selection.json`):** RF-DETR Small (trọng số công khai `projects/linevue/models/pretrain/rf-detr-small.pth`, licence chưa kiểm → nội bộ) fine-tune 15 epoch · R1-tile `runs/LVL-EXP-056/chinh_thuc/models/R1-tile/last.ckpt` (sha `cb91beaf…`) · mốc R0-full `…/R0-full/last.ckpt` (sha `9ab5edc6…`). Thời gian train V0: R1-tile 1 057 s · R0-full 396 s (85 ảnh, VRAM ~4,6 GB / 6 GB RTX 2060).

**Thứ tự việc:**

| Ưu tiên | Việc | Dữ liệu | Model | Đánh giá bằng | **Andy làm gì** | GPU (V0 / V3) | Khi nào |
|---|---|---|---|---|---|---|---|
| **1** | **D9 bước 8** — tích hợp Pipeline + CLI + thuộc tính CVAT + chạy GPU thật | VALID (chạy thử) | R1-tile cuối | test tích hợp (KEPT / REJECTED / INCONCLUSIVE, rollback, lỗi CVAT) | không | chạy thử vài phút | **ngay** (Claude) |
| **2** | **E1** chẩn đoán vết sót — dự đoán lại không cắt top-10 | VALID | R1-tile + R0-full cuối | luật chạm + IoU 0,3; K 1…20; nguyên nhân sót (không nháp · NMS · ngoài top-10 · mép ô · ngoài khung cáp · UNKNOWN) | không | ~15 s / model (V0) | **ngay khi GPU rảnh** — song song D9 |
| **3** | **E2** gộp R0-full + R1-tile | VALID | 2 model trên | luật 2b vs R1-tile (chạm) **và** IoU 0,3 + diện tích ≤ × 2, K 10, FP / ảnh | không | 0 (CPU, dự đoán E1) | sau E1 |
| **4** | **E3** rà "báo sai" — FP có phải vết Andy sót | VALID — 61 FP R1-tile (+ 60 R0-full) | — | đếm vết thật / không; nhãn VALID **v2** (bản mới, không ghi đè) → chấm lại mọi nhánh (CPU) | **xem crop FP, đánh dấu "vết thật / không"** — ước 20–30 phút, nhân × 3 theo CA-067 = **~1–1,5 giờ (V3)**; lúc rảnh | 0 | song song 2–3 |
| **5** | **D2′** gọi tên ảnh mẫu trên box nháp (sửa README EXP-052) | ảnh mẫu A-mới 112 ảnh / 679 box (`train_fit`, **bỏ ảnh VALID**) · thử trên nháp đúng chỗ của R1-tile trên VALID | DINOv2 + logistic / kNN | top-1 / top-3 / macro, lớp hiếm, trên nháp; mốc: RF-DETR tự gọi 0,43 / đoán 1 lớp 0,38 | **duyệt README EXP-052 v0.4** (Claude sửa) | ~vài phút (đặc trưng DINOv2) | sau Andy duyệt |
| **6** | **D3** EXP-057 trọn chuỗi + micro-pilot (sửa README: bỏ lọc box cả dải; tên = D2) | micro-pilot 6 ảnh + VALID (theo README EXP-057) | R1-tile cuối → SAM 3 → OBB → tên top-3 (D2) → CVAT | cổng C micro-pilot (Andy sửa được, không mất nhãn) + cổng B VALID | **duyệt README EXP-057; sửa 6 ảnh micro-pilot** (ước 20–30 phút → × 3 ≈ 1–1,5 giờ V3) + đánh dấu VALID (ước 25–35 phút → × 3) | SAM 3 + RF-DETR vài phút | sau 1 + 5 |
| **★** | **Deploy pilot nội bộ** (người duyệt 100 %) | ảnh `train_fit` thật | pipeline D9 | không mất nhãn, sửa được | dùng thử, báo lỗi | — | sau 1 + 6 |
| **7** | **D4** EXP-058 — 30 ảnh M0 tính giờ (D sửa nháp vs M vẽ tay) | 30 ảnh `train_fit` chưa vẽ | pipeline D9 | **giờ công** (ô 5 B — bằng chứng tiết kiệm công, QĐ 117) | **vẽ / sửa 30 ảnh có bấm giờ** (ước 1–1,5 giờ → × 3 ≈ 3–4,5 giờ V3, chia nhiều buổi) | — | sau ★ |
| **8** | **D5′** EXP-059 vòng Stage 1 → 2 (sửa README trước khi chạy) | lô 50 ảnh từ kho 902 (8 canary vẽ mù) — **đề xuất ưu tiên ảnh có mold** (cần sửa luật chọn lô: hiện "ngẫu nhiên phân tầng theo video") | v1 = R1-tile train trên **mọi nhãn đã duyệt** (85 + lô); ứng viên so: R0-full (+ E2 nếu đạt) | **I-gold** ô 16. ⚠ thước khoá `gate_metric` = box F1 @ IoU 0,3 **có lớp** — RF-DETR không gọi tên (§B5) → đề xuất **không lớp** (hoặc lớp từ ảnh mẫu) — cần Andy duyệt | **vẽ mù 8 canary; sửa nháp 42 ảnh; quyết ô 11 "đủ nhãn?"** (V3 — chưa ước) | train R1-tile ~18 phút + R0-full ~7 phút mỗi lần (V0 ở 85 ảnh; tăng theo số ảnh) | sau 7 |
| **9** | **D8** EXP-061 Qwen tại chỗ (yêu cầu slide 3) | VALID | Qwen3-VL 2B / 4B | giây / ảnh, VRAM, so box với GPT P1 + RF-DETR | **duyệt README EXP-061** | 30–60 phút (V3 — README) | **lúc GPU rảnh** khi Andy đang vẽ (4 / 6 / 7 / 8) |
| **10** | **D10** truy vết SRS → **D7** EXP-060 bàn giao một lần | I-handover 50 ảnh | pipeline khoá | rubric người + vẽ mù 10 ảnh + bảng khối | **kiểm rubric + vẽ mù 10 ảnh** | vài phút | cuối → **deploy khách hàng** |

**Kế hoạch train + tận dụng GPU rảnh (một GPU 6 GB, mỗi lúc chạy một việc):**
- **Bây giờ (GPU rảnh, Andy không cần làm gì):** E1 (~1 phút) → E2 (CPU). Không train thêm — chưa có nhãn mới; train lại cùng 85 ảnh cùng công thức không có giả thuyết (GPT T2).
- **Khi Andy đang xem FP (E3) / sửa micro-pilot (D3) / bấm giờ M0 (D4):** GPU chạy D8 Qwen benchmark (nếu README duyệt) và đặc trưng DINOv2 cho D2.
- **Train thật bắt đầu ở D5:** mỗi khi một lô Stage 1 được Andy sửa xong + `pull` → train **R1-tile (~18 phút) + R0-full (~7 phút)** trên mọi nhãn đã duyệt → chấm I-gold (tối đa 3 lần đọc) — chạy nền ngoài giờ Andy làm.
- **Chỉ nếu R dừng tăng sau ≥ 2 lô:** thử resolution 640 / thêm epoch (HOLD — GPU 6 GB có thể không đủ, đo VRAM trước).
- **Không train:** trên GT3 / I-handover; không đổi cấu hình sau khi xem I-gold.

## F. Không làm — vì sao (để không hỏi lại)
Xem CONS-048 §4: GPT chia đoạn · kho ảnh lành · prompt cleanup · "naming đủ tốt" · "R0-full sáng giá nhất / chọn ngay" · hard-negative bóng · đổi ngưỡng giữ model.

## G. Giới hạn
VALID 3 video → khoảng tin cậy rộng · GT3 9 / 13 video chung với train (lạc quan) · phân tích IoU / bổ sung đọc **sau** khi xem GT3 → mô tả, không đổi nhãn luật 2b · tư vấn đọc v0.4 · khách không có video mới (QĐ 148) → khả năng tổng quát hoá chỉ kiểm qua I-gold / I-handover (`inspection_14`).

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.6 | 2026-10-27 | QĐ 156 + luật E2 ghi trước + D4 / D5 giải thích · E1 / D2 / E2 kết quả (§B1 · §B5 · §I) |
| v0.5 | 2026-10-27 | §I đối chiếu kho dữ liệu sinh lại (Andy #1950 / #1951): nhóm theo bảng mới, kho 902 = 1 067 − 165 ảnh video VALID, lệch README EXP-052 679 → 847 box; I-gold 113 vết lỗi + 25 shadow (CA-068) |
| v0.4 | 2026-10-27 | Andy #1949 → **QĐ 154**: §0 "Đã chốt" + kết luận một đoạn · §I kế hoạch ưu tiên (dữ liệu kiểm V0: TRAIN 85 · VALID 15 · GT3 24 · I-gold 30 · I-handover 50 · kho Stage 1 902 ảnh; model + sha; thước; Andy làm gì; GPU) + kế hoạch train / GPU rảnh; ⚠ EXP-059 gate có lớp; `pipeline_map.yaml` đã sửa |
| v0.3 | 2026-10-27 | §H2 bốn đòn bẩy (Andy #1948): kịch bản số học V0 (mold → R tổng, FP là vết sót → P) + thứ tự làm |
| v0.2 | 2026-10-27 | §H mục tiêu R / P / F1 (Andy #1947 — GPT T14 mốc 0,60 / 0,65): khoảng cách V0, cơ sở có / không, 3 điều kiện, đề xuất; §0 thêm Q8 |
| v0.1 | 2026-10-27 | Bản đầu (Andy #1944 / #1946): tổng hợp EXP-056 v0.6 + CONS-048 (Pilot / Grok / GPT đọc v0.4) + đo V0 bổ sung (R0 / R1 bổ sung nhau, FP bóng, IoU bản thử) → 7 câu hỏi Q1–Q7, E1 / E2 / D2′ / D5′, kế hoạch đề xuất, deploy 2 mức |
