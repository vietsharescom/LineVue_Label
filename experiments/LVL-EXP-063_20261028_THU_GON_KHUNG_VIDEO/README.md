# LVL-EXP-063 — Thu gọn khung video: giữ khung đại diện, bỏ khung trùng mà không mất vết (trước khi chấm lại ground truth)
ID: LVL-EXP-063 | Version: v0.1 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-ST2-001 (train trên nhãn đã duyệt — chọn khung để gán) · slide James 2 Stage 1 (*"Next batch of client images"*) · **QĐ 169** ([nguồn](../../docs/records/source/20261028_andy_rpt037_dataset_ground_truth_chuan_hydro.md) #2154–#2155) · [LVL-RPT-037](../../docs/records/reports/LVL-RPT-037_20261028_DATASET_GROUND_TRUTH_LINEVUE_NEW_CHUAN_HYDRO/README.md) §7.1 · FID-009 (chia có vùng đệm thời gian, `group_id` / `dhash` trong manifest) · CONS-051 Pilot E7.2 (recall theo sự kiện)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-063 -- python experiments/LVL-EXP-063_20261028_THU_GON_KHUNG_VIDEO/exp063.py <bước>` | Phần nặng: `runs/LVL-EXP-063/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Ảnh Hydro / LineVue cắt từ video → nhiều khung gần như giống nhau (V0: LineVue 1.638 / 2.185 cặp khung liền kề = **75 %** gần trùng dhash ≤ 6 trên cả khung; Hydro 4.798 khung / 193 vết). Câu hỏi: chọn **khung đại diện** có giảm mạnh số khung phải gán / chạy mà **không bỏ mất vết** không — để Andy chỉ chấm ground truth trên khung đại diện |
| Chỉ số chính | **Độ phủ vết** = % vết vật lý còn ≥ 1 khung đại diện thấy vết (Hydro: theo `anomaly_id` chuyên gia) · **tỉ lệ giảm khung** |
| Đầu vào | Hydro DS-001 (mọi khung có ground truth chuyên gia + `anomaly_id` — đo được độ phủ thật) · LineVue DS-002 (manifest: `run`, `frame`, `group_id`, `dhash`; 107 clip *anomaly*; nhãn v1.5 dùng **không phân lớp**, chỉ vị trí) · khung cáp S0 sẵn có |
| Đầu ra | `results/keyframes_{hydro,linevue}.json` (khung giữ + lý do) · `results/eda_video.json` (mỗi video: số khung → đại diện → vết → độ phủ chiều dài → độ nét) · `results/selection.json` (cách thắng, khoá) |
| Chi phí | CPU (+ GPU tại chỗ nếu dùng DINOv2), 0 USD, **0 giờ Andy** (Andy chỉ xem bảng kết quả) |
| Dùng kết quả ở đâu | chọn khung cho **đợt C** (train ~150 ảnh) + **đợt D** (Stage 1 lô mới) + mở rộng bộ kiểm LineVue; train lấy ≤ 3 khung / vết; chạy thật xuất **theo sự kiện**. Đợt A (VALID + GT3) giữ nguyên ảnh đã chọn |

## 1. Ứng viên (danh sách khoá — không thêm sau khi xem số)
| # | Cách chọn khung | Ý |
|---|---|---|
| M0 | **Mốc**: mọi khung | — |
| M1 | Gộp gần trùng bằng **dhash trên dải cáp** (không cả khung — tránh khung robot làm "giống" giả) | 1 đại diện / nhóm |
| M2 | Gộp gần trùng bằng **đặc trưng DINOv2 trên dải cáp** | như M1, đặc trưng mạnh hơn |
| M3 | **Theo dịch chuyển dọc dây**: đo dịch chuyển giữa 2 khung bằng tương quan pha trên dải cáp; giữ khung khi dây đã đi ≥ (1 − chồng) chiều cao khung | phủ đủ chiều dài dây, không trùng |
| M4 | M3 + trong mỗi cửa sổ chọn **khung nét nhất** (phương sai Laplacian) | bỏ khung mờ |
Tham số ghi trước: ngưỡng dhash ∈ {6, 10}; ngưỡng cosine DINOv2 ∈ {0,95; 0,98}; chồng ∈ {20 %, 40 %}.

## 2. Luật thắng (ghi TRƯỚC khi chạy)
1. **Hydro:** độ phủ vết **≥ 99 %** (193 vết → mất ≤ 1 vết) và mỗi lớp mất **≤ 1 vết** · giảm khung **≥ 50 %**.
2. **LineVue:** **100 %** trong 107 clip *anomaly* còn ≥ 1 khung · không có khoảng hở chiều dài dây > 1 chiều cao khung (M3 / M4) · giảm khung **≥ 50 %** · vết v1.5 (vị trí, không phân lớp) trên ảnh đã vẽ: ≥ 95 % có khung đại diện **cùng nhóm thời gian** thấy vết (kiểm bằng ghép IoU sau khi bù dịch chuyển; không đạt đo được → INCONCLUSIVE).
3. Nhiều ứng viên đạt → chọn **giảm khung nhiều nhất**; hoà → cách đơn giản hơn (M1 < M3 < M4 < M2).
4. Không ứng viên nào đạt → giữ M0 (mọi khung) + ghi nguyên nhân; **không** nới ngưỡng sau khi xem số.

## 3. Bước chạy
`eda` (thống kê mỗi video) → `select` (M1–M4 trên Hydro + LineVue) → `score` (luật §2) → `lock` (ghi `selection.json`) → bảng + hình mẫu khung giữ / bỏ cho Andy xem.

## 4. Kết quả
(chưa chạy — chờ Andy duyệt README)

## 5. Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-28 | Tạo theo Andy #2154 / #2155 ("đưa vào kế hoạch thử luôn trước khi Andy chấm ground truth") — DRAFT chờ duyệt |
