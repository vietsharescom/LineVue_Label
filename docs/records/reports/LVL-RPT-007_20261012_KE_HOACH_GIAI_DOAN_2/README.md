# LVL-RPT-007 — Hiện trạng kế hoạch theo đề bài gốc + Giai đoạn 2: cải tiến mô hình (thử song song Qwen điểm · SAM 3 · RF-DETR · Mask2Former)
ID: LVL-RPT-007 | Version: v0.1 | Status: DRAFT | Date: 2026-10-12
Truy vết: SRS-CS-001…010, SRS-ST1-001…007, SRS-ST2-001…006, SRS-P1-001…007 (3 slide James 09/10: SL1 cold start · SL2 Stage 1 / 2 · SL3 Phase 1) · RPT-005 (E0–E6) · EXP-001…004 · FID-001…006, 009 · PA-015 (CLOSED #310) · **Andy #315** ("kế hoạch dự án theo basic ban đầu đến đâu và viết bổ sung giai đoạn 2 improve mô hình … thiết kế thử nghiệm song song qwen hay mask2 và sam") · Andy #314–#316 (điểm Qwen, RF-DETR mask 82 % Auto_Label, kết hợp / song song)

> **Phần 1 = sự thật đã đo (V0).** **Phần 2 = kế hoạch đề xuất (V3), chưa chạy.** "Giai đoạn 2" là **đề xuất của Andy, không có trên slide James** — mọi bước vẫn phải có FID APPROVED + README EXP APPROVED trước khi chạy GPU. Tiến độ / lịch theo Jira (quyết định 32); tệp này là kế hoạch nội dung. Dữ liệu: hydro_sim (mô phỏng, công khai) — kết quả không suy cho LineVue.

## 1. Hiện trạng theo đề bài gốc (2026-10-12, 21:00)

### 1.1 Slide 1 — Cold start (ô 0–5)
| Ô | Việc | Trạng thái | Bằng chứng |
|---|---|---|---|
| 0 | Dự án + chia TRAIN / VAL / TEST | ✅ | FID-009 · split v3: 3.296 / 496 / 657 khung |
| 1 | Define class (type · anchors · prompts) | 🟡 | FID-002 v1.1 · 7 lớp khai; **anchors trống**; `type` chỉ `box` → sửa [box, point] sau GPU (#298) |
| 2 | Build gold set | ✅ | FID-003 · gold v1 289 khung / 494 box, đóng băng, GOLD_READY 7 / 7 |
| 3 | VLM finds items (box hoặc điểm) | ✅ box · ⏳ điểm | FID-001 · EXP-001 (G-579) · EXP-002 box 2B 33,3 / 4B 30,5 · EXP-004 điểm 2B F1 26,0, **Recall 61,5** (4B đang chạy) |
| 4 | SAM 3 mask → OBB | ✅ code · ⏳ chất lượng | FID-004 · EXP-003 lượt 1 (1,13 GB, 0,38 s / ảnh, T5 PASS) · lượt 2 xếp sau EXP-004 |
| 5 | Good enough? (chấm trên gold) | ✅ code · ⏳ quyết | FID-005 · **E6** (Andy quyết YES / NO từng lớp) chờ EXP-003 / 004 |

### 1.2 Slide 2 — Stage 1 / Stage 2
| Phần | Trạng thái | Bằng chứng |
|---|---|---|
| Stage 1 (ô 7–11: nháp → người sửa CVAT → đủ nhãn?) | 🟡 | **FID-006 v1.2 APPROVED** (CONS-021 Pilot / Grok / GPT 2 vòng) · CVAT dùng chung org `linevue`, **T4 khứ hồi ĐẠT** · code `stage1.py` chưa · pilot chờ E6 |
| Stage 2 (ô 12–16: train → model nháp → train lại → giữ nếu tốt hơn trên gold) | ⬜ | **FID-007 chưa viết** (PA-015 đã duyệt → được viết) |

### 1.3 Slide 3 — Phase 1
| # | Yêu cầu | Trạng thái | Bằng chứng / chặn |
|---|---|---|---|
| P1-1 | GPT trên ~50 ảnh LineVue, xem bằng mắt | ⛔ chặn | Chưa có dữ liệu LineVue (OPN-01) |
| P1-2 | Đánh giá VLM mở họ Qwen tại chỗ | ✅ (hydro_sim) | EXP-001 / 002 / 004 · Qwen3-VL 2B / 4B |
| P1-3 | Đo hiệu năng chạy tại chỗ | ✅ | 2B 2,29 s / lượt · 4B 3,23 s · VRAM 4,4 / 3,6 GB · SAM 3 1,13 GB |
| P1-4 | So độ chính xác box Qwen với model độc quyền | 🟡 | G-579: Qwen 2B 30,6 vs GPT-6 74,4 (EXP-001, dự đoán GPT đã lưu) · **chưa chạy GPT trên gold v1** (tốn phí, cần Andy duyệt) |
| P1-5…7 | Pipeline một người dùng + vòng gán nhãn lõi + hạ tầng | 🟡 | Đã có: store, gold, chấm, segmenter, CVAT client · **FID-008 chưa viết** · TEST holdout (E7) chưa khoá |

**Tóm lại:** phần **đo model ở cold start (ô 0–5)** gần xong trên hydro_sim; **Stage 1** có thiết kế đã duyệt và CVAT đã thông; **Stage 2 và pipeline** chưa có FID. **P1-1 bị chặn** vì chưa có dữ liệu LineVue.

### 1.4 Số đo dẫn tới Giai đoạn 2 (V0)
| # | Vấn đề đo được | Số |
|---|---|---|
| V1 | Box Qwen vẽ thừa nhiều | Box thừa / đúng: 2B 561 / 211 · 4B 501 / 179 |
| V2 | Box thừa phần lớn là **box bao cả sợi cáp** | 53 % (2B) / 56 % (4B) box thừa rộng ≥ 80 % ảnh |
| V3 | Lỗi **dài / mảnh** gần như không tìm được | Recall box long scratch 0,8 · spaced 3,2 · bent 4,8 % (2B) |
| V4 | **Điểm** tìm được nhiều lỗi hơn box | Recall gộp 2B: box 42,7 → **điểm 61,5** · bent 4,8 → 57,1 · crushed 26,5 → 58,8 · welded 31,5 → 92,6 |
| V5 | Điểm **thừa** nhiều, model trả **1 điểm / câu hỏi** | 1.635 / 2.023 lượt trả đúng 1 điểm; ở chỗ có ≥ 2 lỗi cùng lớp chưa lần nào trả ≥ 2 điểm; Precision 16,5 |
| V6 | Câu trả lời điểm **hỏng định dạng** | 2B: 18,2 % không đọc được (ngưỡng ≤ 5 %) |
| V7 | SAM 3 với **điểm** chọn mask cả sợi cáp | EXP-003 lượt 1: mask ~26 % ảnh với luật "điểm số cao nhất" |
| V8 | Model **có train** vượt xa zero-shot | G-579: RF-DETR 80,5 · YOLO 78,3 vs Qwen 2B 30,6 (dự đoán Auto_Label đã lưu, chấm lại) · Andy: RF + mask (Mask2Former) ~82 % ở Auto_Label (lời Andy, chưa kiểm) |

## 2. Giai đoạn 2 — cải tiến mô hình (đề xuất, V3)

### 2.1 Mục tiêu
Nâng chất lượng **nháp** để **giảm công review** (thước đo chính của FID-006), bằng cách để **mỗi loại model làm đúng việc theo cơ chế của nó**:
- **VLM (Qwen / GPT)** — zero-shot, **"chỉ chỗ"** (điểm Recall cao), không có điểm tin cậy, 1 đáp án / câu hỏi.
- **SAM 3** — không hiểu lớp, **tạo hình dạng** (mask → OBB) từ box / điểm.
- **Model phát hiện từ vựng mở (Grounding DINO / OWLv2)** — zero-shot **có điểm tin cậy, nhiều box** → lọc được.
- **Model có train (RF-DETR box · RF-DETR-Seg / Mask2Former mask)** — mạnh nhất khi đã có nhãn (Stage 2); **mask** hợp lỗi dài / mảnh.

### 2.2 Kiến trúc thử song song (ô 3 / 4 cold start và ô 8–9 / 13 Stage 1–2)
```
                 ┌─► Qwen BOX ───────────────┐
Ảnh + lớp ───────┼─► Qwen ĐIỂM ──► SAM 3 ────┤
 (cold start)    ├─► GDINO / OWLv2 (điểm tin cậy) ┼─► GHÉP (đồng thuận + cờ bất đồng) ─► nháp MAIN / SUGGEST ─► người (CVAT)
                 └─► (Stage 2) RF-DETR box / RF-DETR-Seg · Mask2Former mask ┘
Mọi nhánh ghi CÙNG tệp nháp, chấm CÙNG gold v1, CÙNG thước (F1 gộp + theo lớp @ IoU 0,3; IoU mask), chọn THEO LỚP (FID-010).
```

### 2.3 Các hướng — mỗi hướng nhắm một vấn đề §1.4
| Mã | Hướng | Nhắm | Cách | GPU | Cần trước |
|---|---|---|---|---|---|
| **H1** | **Box + điểm**: giữ box nào có điểm Qwen nằm trong | V1, V2 | Chấm lại dữ liệu EXP-002 + EXP-004 có sẵn | **không** | EXP-004 4B xong · README EXP mới |
| **H2** | **Điểm Qwen → SAM 3** (+ sửa luật chọn mask cho điểm, + lọc mask quá rộng) | V2, V3, V7 | 289 khung gold × điểm EXP-004 → SAM 3 → mask / box / OBB | ~30 phút (ước) | EXP-003 tầng (a) (SAM 3 với điểm chuẩn) |
| **H3** | **Nhiều điểm / ảnh**: cắt ảnh thành ô, hoặc hỏi lặp | V5 | Thử trên **20 khung DEV** trước, rồi gold | vài phút → ~giờ | — |
| **H4** | **Model zero-shot có điểm tin cậy**: Grounding DINO / OWLv2 song song Qwen | V1, V5 | Cùng gold v1, cùng thước; trọng số có sẵn trên máy (licence chưa kiểm) | ~giờ (ước) | **FID-010** · licence |
| **H5** | **Người bấm vài điểm → SAM tạo mask** (CVAT, hàm SAM 2 sẵn có) cho lỗi mảnh | V3 | Pilot FID-006: đo thời gian bấm điểm vs vẽ mask | không | E6 |
| **H6** | **Train model riêng**: RF-DETR (box) + RF-DETR-Seg / Mask2Former (mask) trên TRAIN v3, **đường học** 10 → 200 ảnh / lớp | V8, V3 | Pretrain **chỉ trọng số công khai** (PA-015); chấm gold v1 cuối | nhiều giờ (chưa đo) | **FID-007** · licence (Mask2Former, RF-DETR) |
| **H7** | **Song song RF + điểm Qwen + SAM 3** ở Stage 2: điểm Qwen bắt lỗi RF sót → SAM 3 tạo mask → SUGGEST | V3, V4 | Ghép đồng thuận: RF có + điểm có → MAIN; chỉ điểm → SUGGEST | ~giờ | H6 · FID-010 |

**Thứ tự đề xuất:** H1 (không GPU, ngay khi 4B xong) → H2 (sau EXP-003 tầng a) → H3 (DEV) → H5 (pilot FID-006) → **H6** (FID-007) → H4 / H7 (FID-010). Thứ tự thời gian theo hướng Andy: **C (người bấm điểm) → B (điểm → SAM 3 → nhãn mask → train RF-Seg) → A (song song RF + điểm)** = H5 → H2 + H6 → H7.

### 2.4 Cách đo chung (để so được mọi nhánh)
- **Cùng gold v1** (289 khung, 9 nhóm độc lập), không mở TEST.
- Box / điểm: F1 / P / R @ IoU 0,3 (gộp + theo lớp) + KTC theo nhóm; mask: IoU mask, IoU OBB (FID-005); điểm: luật "nằm trong box" — **ghi rõ luật dễ hơn** khi so với box.
- Mỗi kết luận kèm **số + hình** (mẫu 8 câu, EXP_TEMPLATE §0).
- Chọn câu hỏi / ngưỡng / cách cắt ô **chỉ trên DEV** (FID-001), không chọn trên gold.
- Hiệu quả thật = **thời gian review** (FID-006), không chỉ F1.

### 2.5 FID cần có
| FID | Cho hướng | Trạng thái |
|---|---|---|
| FID-006 | H5, pilot | ✅ v1.2 APPROVED |
| **FID-007** (train Stage 2, giữ nếu tốt hơn trên gold, pretrain công khai) | H6 | ⬜ viết tiếp theo |
| **FID-010** (model song song ô 3 / 4 / 13, ghép đồng thuận) | H4, H7 (+ khung chung H1–H3) | ⬜ |
| FID-008 (pipeline + TEST holdout E7) | chạy chính thức | ⬜ |

### 2.6 Rủi ro / giới hạn
- Gold chỉ **9 nhóm độc lập** → KTC rộng; khác biệt nhỏ giữa nhánh có thể không kết luận được.
- Hydro là **mô phỏng**: lỗi cáp nhỏ / dài; kết quả không suy cho LineVue.
- **Licence** chưa kiểm: Grounding DINO, OWLv2, Mask2Former, RF-DETR, YOLO (Ultralytics — theo hiểu biết là AGPL-3.0) → kiểm tệp LICENSE thật trước khi dùng, Andy quyết.
- GPU 6 GB: train mask model có thể cần batch nhỏ / laptop thứ hai; giờ train **chưa đo**.
- Con số 82 % (RF + mask, Auto_Label) là **lời Andy**, chưa kiểm; Auto_Label chỉ tham khảo.

## 3. Andy cần quyết
1. Duyệt **hướng Giai đoạn 2** (H1–H7) và **thứ tự** §2.3.
2. Cho viết **FID-007** ngay (H6) và **FID-010** sau (H4, H7).
3. Cho soạn **README EXP cho H1** (không GPU) để chạy ngay khi EXP-004 4B xong.

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-12 | Bản đầu — Andy #315: hiện trạng theo 3 slide (V0) + Giai đoạn 2 cải tiến mô hình (H1–H7, kiến trúc song song Qwen điểm · SAM 3 · GDINO / OWLv2 · RF-DETR / Mask2Former) |
