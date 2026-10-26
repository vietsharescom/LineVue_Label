# LVL-EXP-055 — Kho "bình thường" sạch cho bản đồ S4 (vùng cáp ngoài box trên ảnh đã vẽ hết) thay thư mục "good" bẩn — đo trên GT3 v1.3
ID: LVL-EXP-055 | Version: v0.1 | Status: DRAFT | Date: 2026-10-25
Truy vết: SRS-CS-003 · SRS-CS-005 · [FID-018 v1.3](../../docs/features/LVL-FID-018_20261024_STAGE0_TRON_VONG_CLASS_CARD_V2.md) APPROVED · [FID-017](../../docs/features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) F3 · [LVL-RPT-031 v0.4](../../docs/records/reports/LVL-RPT-031_20261025_DE_XUAT_GO_RANG_BUOC_STAGE0/README.md) APPROVED (R5) · QĐ 112 / 113 / 118 / 132 · nối [EXP-046](../LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) (kho B0 / B1 / B2) · [EXP-053](../LVL-EXP-053_20261024_STAGE0_TRON_VONG_JAMES_GT3/README.md) (mốc N2)
Owner: Andy Phan | Author: Claude | Chạy (sau khi duyệt): `python scripts/run_exp.py LVL-EXP-055 -- .venv-ad/Scripts/python.exe experiments/LVL-EXP-055_20261025_KHO_BINH_THUONG_SACH_S4/exp055.py <bước>` | Phần nặng: `runs/LVL-EXP-055/` (ngoài git)

## 0. Tóm tắt (kế hoạch — chưa chạy, chưa có code)
| Câu hỏi | Trả lời |
|---|---|
| Mục đích | Kiểm giả thuyết: bản đồ S4 bỏ mold / deposit (đề xuất chạm 3 / 82 mold, 5 / 46 deposit — EXP-053) vì kho "bình thường" dựng từ thư mục "good" mà **82–88 % ảnh có vết** (EXP-046). Thay bằng kho **chỉ vùng cáp đã xác nhận lành** |
| Chỉ số | Chính chuẩn E10 (box không điểm): P / R / F1 @ IoU 0,5 · số quyết định: R / P ghép tâm + KTC theo `group_id` · phụ: R mold / deposit · AUROC xếp hạng vùng · báo nhầm trên bóng |
| Đầu vào | Kho mới B1-vùng: ảnh `train_fit` đã **vẽ hết mọi vết** (lô tăng mẫu task 41 / 42 · s1b002 checklist 160 / 160 · task 39 ảnh đã xét) → vùng cáp **ngoài** box người (nới lề) · thước GT3 v1.3 |
| Đầu ra | bản đồ S4′ trên 24 ảnh GT3 → đề xuất top 3 / nguồn (cấu hình F85_LOCK như EXP-044) → N2″ |
| Độ chính xác | (chưa chạy) |
| Ổn chưa | (chưa chạy) — tiêu chí §2 |
| So với model nào | N2 EXP-053 (S4 kho B0 + S5 + Qwen `M`) — cùng cấu hình, chỉ đổi kho |
| Cải thiện | thắng → kho B1-vùng thay B0 cho mọi bản đồ sau; thua → bỏ hướng bản đồ, dồn RF-DETR (EXP-056) |

## 1. Mục tiêu
Gỡ R5 (RPT-031): kho "bình thường" phải là cáp lành đã xác minh, không phải thư mục khách. Chỉ đổi **kho** của S4; S5 (AnomalyCLIP, không cần kho), Qwen, cách chọn đề xuất và cách chấm giữ như EXP-053.

## 2. Kế hoạch + tiêu chí đạt (chốt TRƯỚC khi chạy)
| Tiêu chí | Chỉ số | Ngưỡng | Đơn vị |
|---|---|---|---|
| S4′ **thắng** S4 B0 | R mold + deposit ghép tâm của đề xuất S4 (trước Qwen) | hiệu cặp KTC 95 % > 0 | vết |
| N2″ không tệ hơn N2 | R / P ghép tâm N2″ vs N2 | R không âm rõ, P ≥ 0,5 | vết / box |
| Bóng | báo nhầm trên bóng | không tăng | box |
Giới hạn ghi trước: ảnh "vẽ hết" vẫn có thể sót vết nhỏ → kho chưa sạch tuyệt đối · 24 ảnh GT3 · ngưỡng / lề chọn trên ảnh valid tách từ chính kho (không trên GT3).

## 3. Cách chạy (code viết sau khi Andy duyệt)
| Bước | Máy | Việc |
|---|---|---|
| `bank` | CPU | danh sách ảnh kho (sổ mục đích `nhan_train+anh_mau` + `anh_am`, chỉ `train_fit`, loại ảnh chung video với GT3 nếu đủ) + box người (nới lề 16 px) + mask cáp |
| `s4_build` | GPU (.venv-ad) | dựng bộ nhớ PatchCore **cùng cấu hình EXP-031 / 046** (wide_resnet50_2 layer2 + 3, ô cáp 256, coreset 10 %) nhưng **bỏ patch rơi vào box người** — **code mới**: ánh xạ ô lưới patch → toạ độ ảnh (`exp031.tiles_of`) rồi lọc theo box; test trên ảnh tổng hợp trước |
| `maps` | GPU | bản đồ S4′ 24 ảnh GT3 → `maps_S4p_f85.npz` (tệp mới; `maps_S4_f85.npz` cũ giữ) |
| `props` + `qwen` | CPU / GPU | đề xuất S4′ + S5 (F85_LOCK: 3 vùng / nguồn, NMS 0,5, hạng phân vị) → Qwen `M` (giữ `M` để tách tác dụng kho; `M2` báo kèm nếu EXP-054 đã có) |
| `score` | CPU | một lần, cùng `stage0_e2e` như EXP-053 |

**Chi phí (V3):** GPU ~1–2 giờ (dựng kho + bản đồ) · 0 USD · Andy 0 công. **Rủi ro code:** lọc patch theo box là phần viết mới duy nhất → test đơn vị (ô lưới ↔ toạ độ) trước khi chạy.
**Vì sao không ảnh hưởng code / pipeline LineVue:** bộ nhớ mới = tệp mới (`runs/LVL-EXP-055/s4_B1region_memory.pt`), `runs/LVL-EXP-046/s4_B0_memory.pt` giữ · EXP-046 / 053 không chạy lại · hàm `anomaly_region` / `exp031` chỉ được gọi, không sửa (nếu cần tham số lọc → thêm tham số có mặc định = như cũ).

## 4. Kết quả
(chưa chạy)

## 5. Kết luận: ĐẠT / KHÔNG ĐẠT
(chưa chạy)

## 6. Đánh giá, bài học, vì sao không chọn phương án khác
- Không làm sạch B0 bằng B2 (loại ngoại lai) — đã thử, KHÔNG ĐẠT (EXP-046 §4h–§4i) · không dùng Hydro làm kho (KHÔNG ĐẠT, EXP-046 §4g) · không chờ D5 (kho lành lớn) — dùng ngay vùng ngoài box trên ảnh đã vẽ hết.

## 7. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-25 | Kế hoạch nháp (Andy #1792, QĐ 132 — đợt 1b RPT-031) · **tạm dừng: Andy #1793 tranh luận hết ý → FID → code**; README sẽ viết lại theo FID sau tranh luận |
