# SOFTWARE_ARCHITECTURE.md — Kiến trúc + thiết kế LineVue_Label (LVL) | ISO/IEC/IEEE 42010 + 1016 | v0.1 DRAFT
# Version History:
# v0.1  2026-10-11  Viết mới từ đầu, chỉ từ `docs/records/source/` (3 slide James 09/10 + lời Andy) — Andy: "làm lại từ đầu … Làm mới hoàn toàn" · "tất cả phải dựa vào đây D:\LineVue_Label\docs\records\source". Bản cũ (dựng từ dự án cũ) đã bỏ — còn trong git `3947906` (CA-004).
# Trạng thái: DRAFT — chờ Andy duyệt (sau SRS). Yêu cầu (CÁI GÌ): SRS.md.
# Chuẩn tham chiếu: ISO/IEC/IEEE 42010 (kiến trúc), 1016 (thiết kế) — khung, không xin chứng nhận.
# ============================================================================

## 1. TỔNG QUAN — luồng theo slide
Nguồn: [all.jpg](../records/source/20261009_james_slides/all.jpg) (SL1, SL2). Mã ô slide: SRS §0.
```
COLD START (mỗi lớp, mỗi dự án — SL1)
  1 Define class (type, anchors, prompts)
  → 2 Build gold set (người gán, không bao giờ train)
  → 3 VLM finds items (box / điểm; Qwen tại chỗ; GPT chỉ khi dữ liệu công khai)
  → 4 SAM 3 makes masks (box prompt → mask → OBB)
  → 5 Good enough? (chấm nháp trên gold set)
       ├─ YES → Stage 1 với nháp VLM + SAM 3 (người kiểm, sửa)
       └─ NO  → Stage 1 người gán từ đầu trong CVAT

STAGE 1 — chưa có model pre-label (SL2 trên)
  lô ảnh khách → VLM → SAM 3 → người sửa trong CVAT, lưu nhãn → Enough labels to train? (e.g. [ ] images)
       ├─ NO  → lô tiếp, lặp Stage 1
       └─ YES → Stage 2

STAGE 2 — model pre-label riêng của dự án (SL2 dưới)
  Train model v1 (mọi nhãn đã duyệt) → model nháp box + mask → người sửa trong CVAT, lưu nhãn
  → Retrain due? (N nhãn mới từ lần train trước)
       ├─ NO  → lô tiếp, lặp Stage 2
       └─ YES → Retrain — chỉ giữ nếu tốt hơn trên gold set
```

## 2. CÁC THÀNH PHẦN (theo chú thích màu trên slide)
| Thành phần | Màu slide | Làm gì | Ở bước | SRS |
|---|---|---|---|---|
| **VLM** | vàng | tìm vật, trả box / điểm; Qwen tại chỗ, GPT chỉ khi dữ liệu công khai | SL1-3, SL2-1b | SRS-CS-005, 006; ST1-002 |
| **Segmentation — SAM 3** | xanh dương | box prompt → mask → OBB | SL1-4, SL2-1c | SRS-CS-007; ST1-003 |
| **Model pre-label** | xanh dương (nháp) / xanh lá (train) | train trên nhãn đã duyệt; nháp box + mask; train lại khi đến hạn | SL2-2a, 2b, 2e | SRS-ST2-001, 002, 005 |
| **Người — CVAT** | cam | gán gold set; kiểm / sửa nháp; gán từ đầu khi cold start thất bại | SL1-2, SL1-Y, SL1-N, SL2-1d, SL2-2c | SRS-CS-002, 009, 010; ST1-004; ST2-003 |
| **Gold set** | — | chấm mọi model, bây giờ và sau này; không bao giờ train | SL1-2, SL1-b, SL1-5, SL2-2e | SRS-CS-003, 004, 008; ST2-005 |
| **Quyết định** | nét đứt | Good enough? · Enough labels to train? · Retrain due? | SL1-5, SL2-1e, SL2-2d | SRS-CS-008; ST1-005; ST2-004 |

## 3. LUẬT TUYỆT ĐỐI (có trên slide)
1. **Gold set không bao giờ dùng để train** (SL1-2, SL1-b).
2. **Gold set chấm mọi model**, bây giờ và sau này (SL1-b).
3. **Dữ liệu khách không bao giờ gộp** giữa dự án; mỗi dự án bắt đầu từ cold start (SL1-a).
4. **GPT chỉ khi dữ liệu công khai**; còn lại Qwen tại chỗ (SL1-3, SL2-1b).
5. **Model train lại chỉ được giữ nếu tốt hơn trên gold set** (SL2-2e).
6. Cold start chạy **một lần cho mỗi lớp, mỗi dự án**; lớp vào vòng ở thời điểm khác nhau (SL1-a).

## 4. NGOÀI PHẠM VI KIẾN TRÚC
Mọi thứ không có trên slide (đề xuất ở SRS §4) — chỉ vào kiến trúc khi Andy duyệt.

## 4b. CODE Ở ĐÂU
Code **viết mới trong LVL** — quyết định của Andy, không phải đề bài (SRS §5b D-02; [20261011_andy_yeu_cau.md](../records/source/20261011_andy_yeu_cau.md) §3: "làm mới vì model khác như qwen families"): `src/` + `tests/`, theo LVL-FID đã APPROVED. Chưa có code.

## 5. THIẾT KẾ CHI TIẾT (điền khi viết FID — mỗi FID thêm vào mục của mình **trước khi làm**)
### 5.1 CS — Cold start
### 5.2 ST1 — Stage 1
### 5.3 ST2 — Stage 2
### 5.4 P1 — Việc Phase 1 (GPT test, Qwen, pipeline một người dùng)
