# LVL-CONS-029 — Cross-check LVL-FID-013 v0.5 (bản để code vòng 1) — Grok
ID: LVL-CONS-029 | Version: v0.1 | Status: DRAFT | Date: 2026-10-17
Liên quan: [LVL-FID-013](../../features/LVL-FID-013_20261017_STAGE0_THU_NGHIEM_THEM_DOI_CHUNG.md) v0.5 · [LVL-FID-012](../../features/LVL-FID-012_20261017_STAGE0_PIPELINE_CHINH_QWEN_SAM3.md) v1.1 · QĐ 38 / 39 · [LVL-CONS-028](LVL-CONS-028_20261017_FID013_VA_PHUONG_AN_ZEROSHOT_KHAC.md) · Andy tin #755
Nguồn được hỏi: Grok — nguyên văn `LVL-CONS-029/grok.md` (chép từ `docs/records/Andy_Note/GROK.md`, sha256 giống). `Andy_Note/GPT.md` lúc đọc **rỗng (0 byte)** → chưa có bài GPT vòng này.

## 1. Câu hỏi
Andy gửi FID-013 v0.5 cho Grok cross-check "đủ để code chưa".

## 2. Bảng đối chiếu
**Phán quyết Grok:** *"đủ chất lượng để đưa vào triển khai vòng 1"*; khuyến nghị đồng ý 4 câu §8 (vòng 1 · checkpoint AnomalyCLIP nội bộ · hoãn E4 · **giữ E3** vì rẻ).
| # | Ý Grok | Claude kiểm | Đánh giá | Đề xuất |
|---|---|---|---|---|
| 1 | Vai trò benchmark / trần, không đổi pipeline chính | khớp FID §0 / QĐ 38 | đúng (nhắc lại) | — |
| 2 | RQ1–RQ3 tách encoder / thuật toán / giá trị ảnh good | khớp §1 | đúng | — |
| 3 | Vòng 1 = DINOv2-kNN + PatchCore + AnomalyCLIP; WinCLIP vòng 2 | khớp §2 | đúng | — |
| 4 | Chỉ số chính AUROC trong lượt (QĐ 39) | khớp §3 | đúng | — |
| 5 | **AnomalyCLIP trên 6 GB: đo ngay; không chạy được → chuyển WinCLIP** | FID §7 chỉ ghi "không chạy được thì ghi lại", **chưa có luật dự phòng** | **điểm mới hợp lý** | thêm: AnomalyCLIP không chạy được trên 6 GB → WinCLIP lên vòng 1 thay (cùng vai zero-shot) |
| 6 | Ngưỡng vùng zero-shot (phân vị 99 trên 10 % good) phải **ghi rõ trong mọi bảng** | FID §3 có ghi "chỉ để đặt ngưỡng vùng"; chưa ghi "trong mọi bảng" | đúng, nhỏ | thêm 1 câu |
| 7 | Vòng 1 chạy detector-only (AUROC trong lượt) trước, pointing khi có P0b | khớp §8 câu 1 | đúng | — |
| 8 | "Chỉ khi vòng 1 có tín hiệu rõ mới mở vòng 2" | FID: vòng 2 khi vòng 1 **chưa trả lời đủ** *hoặc* có nhánh đáng đào sâu | **hẹp hơn FID** — nếu vòng 1 đều thấp vẫn cần vòng 2 để kết luận "giới hạn ở dữ liệu" | giữ cách viết của FID |
| 9 | Nhấn mạnh so sánh 100-shot vs zero-shot khi báo cáo | khớp §0 (G6) | đúng | — |
| — | Nguồn ngoài | không dẫn nguồn mới; không thấy lỗi thực tế về dự án ở vòng này (khác vòng trước) | — | — |

**Nhận định:** bài Grok vòng này **không có lỗi**, chủ yếu xác nhận FID; 2 bổ sung nhỏ đáng nhận (#5 luật dự phòng AnomalyCLIP → WinCLIP, #6 ghi ngưỡng zero-shot trong mọi bảng); 1 ý hẹp hơn FID (#8) — không nhận. Là **1 nguồn**, không có GPT / Pilot vòng này.

### 2b. Pilot + GPT (Andy #756, nguyên văn `pilot.md`, `gpt.md` — 22:57)
**Phán quyết:** Pilot — *APPROVE WITH MINOR COMMENTS* · GPT — *duyệt phạm vi, chưa duyệt chạy; phát hành v0.6 "protocol locked" trước* · Grok — đủ để code.
**Kiểm V0 / V1 Claude:** raw baseline Qwen-kNN **có** (`EXP-030/results/drafts_A_train_dev.jsonl`, 296 ảnh, điểm từng ảnh) · định nghĩa AUROC trong lượt **có** ở FID-012 v1.1 §3.4 (`stage0.auroc_within_runs`, trọng số nhóm, lượt 1 nhãn "undefined") · **GPT đọc sai "AUPR 0,843"** — 0,843 là AUROC của baseline **chỉ lượt** · anomalib 2.7.0 WinCLIP backbone `ViT-B-16-plus-240` (V0 đọc code `.venv-ad`) → ảnh vào 240 × 240 · HF `facebook/dinov2-small` model card **Apache-2.0** (V1); điều khoản upstream khác — **chưa kiểm**.
| # | Ý | Ai | Đánh giá | Sửa v0.6 |
|---|---|---|---|---|
| 1 | Khoá định nghĩa pointing hit trong FID-013 (Pilot đề xuất nhóm = **max**; FID-012 đã khoá **trung bình**) | Pilot, GPT | đúng phải ghi rõ; giữ **trung bình** (FID-012 v1.1, đã duyệt), báo max làm phụ | chép định nghĩa FID-012 §3.4 |
| 2 | Không dùng ký hiệu "A = 0,612"; ghi "Qwen-kNN AUROC trong lượt = 0,612; gộp 0,604; chỉ lượt 0,843" | Pilot, GPT | đúng | sửa |
| 3 | RQ2 (PatchCore WRN vs DINOv2-kNN) **gián tiếp** — khác cả encoder lẫn thuật toán | Pilot, GPT | đúng | ghi chú; tuỳ chọn vòng 2: PatchCore trên backbone DINOv2 |
| 4 | Tách **zero-shot detector** khỏi **ngưỡng hiệu chỉnh bằng ảnh LineVue**; AUROC (không cần ngưỡng) là zero-shot thuần | Pilot, GPT | đúng | sửa thuật ngữ |
| 5 | Đổi tên E1-B "DINOv2-small patch-feature kNN (baseline LVL)", bỏ "kiểu AnomalyDINO" | GPT | đúng | sửa |
| 6 | Bỏ quy tắc "patch ≤ ~16 px"; thay **bảng tiền xử lý từng model** (cỡ ô, resize / letterbox, normalize, cỡ vào: DINOv2 448, PatchCore 224–256, WinCLIP 240, AnomalyCLIP theo repo; lưới; chiếu về gốc) | GPT | đúng | sửa |
| 7 | "Vòng 1 = 3 nhánh" → ghi "3 nhánh **mới** + baseline Qwen đã có" | GPT | đúng | sửa |
| 8 | PatchCore = anomalib **chuẩn**, không "giống Enhanced" | GPT | đúng | sửa |
| 9 | WinCLIP = dự phòng vòng 1 (khi AnomalyCLIP không chạy / map hỏng) | GPT, Grok | đúng | sửa |
| 10 | E4 gọi "**mốc tham chiếu VLM lớn**", không gọi "trần" | GPT | đúng | sửa |
| 11 | Bảng licence tách code / weights / dữ liệu train / dependency | GPT | đúng | sửa |
| 12 | E3 xuống cuối | Pilot | hợp lý | thứ tự E1 → E2 → E4 → E3 |
| 13 | Câu kết luận RQ không nhân quả mạnh ("gợi ý", "trong thiết lập đã khoá") | GPT | đúng | sửa §4.2 |

## 3. Kết luận + việc (chờ Andy)
- Đề xuất: FID-013 v0.5 → **v0.6** thêm #5, #6 (2 câu) **và** chuyển **APPROVED** nếu Andy duyệt 4 câu §8 → Claude viết README + code **vòng 1** (EXP mới), chạy GPU.

## 4. Không nhận — vì sao
- #8: thu hẹp điều kiện mở vòng 2 sẽ không kết luận được trường hợp "mọi nhánh đều thấp".

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Andy #755: đối chiếu bài Grok về FID-013 v0.5; GPT.md rỗng |
