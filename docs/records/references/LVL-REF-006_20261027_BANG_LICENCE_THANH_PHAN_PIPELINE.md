# LVL-REF-006 — Bảng licence mọi thành phần pipeline LineVue (trọng số model · thư viện · dữ liệu) trước pilot nội bộ / bàn giao khách
ID: LVL-REF-006 | Version: v0.3 | Status: DRAFT | Date: 2026-10-27
Nguồn: tệp licence / model card **có trên máy** (V1 — đọc 2026-10-27): `projects/linevue/models/pretrain/LICENSE_rfdetr*.txt` · `D:/Auto_Label/models/sam3/{LICENSE, README.md}` (chỉ đọc) · `models/hf/models--Qwen--Qwen3-VL-{2B,4B}-Instruct/…/README.md` · `pip show` (metadata gói) · `configs/projects/linevue.project.yaml` `model_licences` · QĐ 36 / 40 / 78 · yêu cầu: QĐ 157 ([CONS-049](../consultations/LVL-CONS-049_20261027_GIAI_PHAP_TIEP_THEO_SAU_D9_REQUEST.md) GPT T9: "bảng kiểm license của toàn bộ trọng số và thành phần triển khai, không chỉ SAM 3; không đợi D7") | Độ tin cậy: V1 = đọc tệp licence / metadata; V2 = suy từ nguồn thứ cấp / hiểu biết chung, **chưa** đọc tệp licence gốc; **không phải ý kiến pháp lý** | Thẻ: licence, deploy, D7, FID-019 §3.7

## 1. Tóm tắt (điều cần nhớ)
- **Chặn bàn giao khách: SAM 3** — licence riêng của Meta ("SAM License", cập nhật 19/11/2025, V1), không phải Apache / MIT; dự án đang dùng theo **QĐ 78 (thử nghiệm nội bộ, `allowed_for_client: false`)**. Đọc V1: cấp quyền *"non-exclusive, worldwide, non-transferable and royalty-free limited license … to use, reproduce, distribute …"* kèm điều kiện phân phối lại, kiểm soát xuất khẩu, cấm ITAR / quân sự — **cần Andy (và nếu cần, pháp chế) quyết** có dùng cho khách không; trong lúc chờ: thiết kế mask provider thay được (giao diện đã tách — `linevue_models.Sam3Masker` nhận hàm tiêm vào, V0).
- **Phần lõi còn lại là licence dễ dãi (V1 / V2):** RF-DETR Small (gói + trọng số **Apache-2.0**, V1) · DINOv2-small (Apache-2.0, V2) · Qwen3-VL 2B / 4B (**apache-2.0** trong model card, V1) · transformers (Apache-2.0, V1) · OpenCV (Apache-2.0, V1) · pycocotools (FreeBSD, V1).
- **Chưa kiểm:** dữ liệu pretrain gốc của RF-DETR (COCO / Objects365) và DINOv2 (LVD-142M) có điều kiện gì khi dùng thương mại · licence các gói pip ghi trống metadata (torch, numpy, pillow, scikit-learn, cvat_sdk, supervision — V2 là BSD / MIT / HPND, cần đọc tệp LICENSE gốc).
- Dữ liệu khách LineVue: QĐ 36 (được gửi AI ngoài + GitHub; ảnh ngoài git). CableInspect-AD (Hydro-Québec) **CC BY-NC-SA 4.0** — ~~**không** nằm trong pipeline LineVue (chỉ tham khảo, REF-005; CT-094)~~ → **QĐ 161 (Andy 2026-10-27): Kinectrics có giấy phép** → được dùng làm dữ liệu huấn luyện model LineVue, kể cả giao khách (QĐ 162: nền huấn luyện, LVL-RPT-036); văn bản giấy phép chưa có trong repo.

## 2. Dùng cho
FID-019 §3.7 (provenance: "nguồn trọng số pretrain + licence — ADD-03") · pilot nội bộ (QĐ 157: được dùng SAM 3 nội bộ) · **D7 / deploy khách** (QĐ 154 / 157: HOLD tới khi licence hợp lệ) · RPT-034 R5 · CT-094.

## 3. Nội dung
### 3.1 Bảng thành phần
| Thành phần | Vai trò trong pipeline | Phiên bản / tệp (V0) | Licence | Mức | Nội bộ (pilot) | Giao khách | Ghi chú |
|---|---|---|---|---|---|---|---|
| **rfdetr** (gói) | detector box nháp | 1.8.3 (`pip show`) | Apache License 2.0 | V1 (metadata + `LICENSE_rfdetr.txt`) | ✅ | ✅ (V1) | — |
| **RF-DETR Small trọng số pretrain** | khởi tạo train | `projects/linevue/models/pretrain/rf-detr-small.pth` (386 MB) | Apache-2.0 ("Detection Nano/Small/Medium/Large = Apache 2.0"; XL / 2XL / Atto… = PML 1.0 — **không dùng**) | V1 (`LICENSE_rfdetr_weights_note.txt`, đọc README Roboflow 13/10) | ✅ | ✅ trọng số; **dữ liệu pretrain COCO / Objects365 chưa kiểm** | model train lại (R1-tile `last.ckpt`) = sản phẩm phái sinh trên dữ liệu khách |
| **SAM 3** (`facebook/sam3`) | mask + OBB từ box | `D:/Auto_Label/models/sam3` (đọc, không ghi — QĐ 95) | **SAM License** (Meta, 19/11/2025), model card `license: other`, tải có cổng đăng ký | V1 (LICENSE + README) | ✅ QĐ 78 | ❓ **chưa quyết** (QĐ 78: `allowed_for_client: false`) | phương án thay: mask tay CVAT → provider có licence → train seg (GPT T9) |
| **DINOv2-small** (`facebook/dinov2-small`) | vector ảnh mẫu (tên gợi ý — **đã dừng đầu tư**, QĐ 157; chỉ metadata) | `models/hf/…dinov2-small` | Apache-2.0 | V2 (ghi chú config EXP-034 "Apache-2.0, nội bộ (QĐ 40)"; model card không có trong cache) | ✅ | ✅ nếu V1 xác nhận; có thể bỏ khỏi bản giao (tên = danh sách cố định) | dữ liệu pretrain LVD-142M chưa kiểm |
| **Qwen3-VL-2B / 4B-Instruct** | tách khung cáp S0 (`linevue_cable_mask.py`); D8 benchmark | `models/hf/models--Qwen--…` | apache-2.0 | V1 (model card front-matter) | ✅ | ✅ (V1) | S0 hiện **chưa** trong pipeline (RPT-034 R1) |
| transformers | nạp SAM 3 / DINOv2 / Qwen | 5.14.1 | Apache 2.0 | V1 (metadata) | ✅ | ✅ | — |
| torch | chạy model | 2.13.0+cu130 | BSD-3 (V2 — metadata trống) | V2 | ✅ | cần V1 | — |
| opencv-python | đọc ảnh | 5.0.0.93 | Apache 2.0 | V1 | ✅ | ✅ | — |
| pycocotools | RLE mask | 2.0.11 | FreeBSD | V1 | ✅ | ✅ | — |
| numpy · pillow · scikit-learn · supervision | tính toán · ảnh · logistic gọi tên · tiện ích RF-DETR | 2.4.4 · 12.2.0 · 1.9.0 · 0.29.1 | BSD · HPND / MIT-CMU · BSD-3 · MIT (V2 — metadata trống) | V2 | ✅ | cần V1 | scikit-learn chỉ cho gọi tên (đã dừng) |
| cvat_sdk | push / pull CVAT | 2.77.0 | MIT (V2 — metadata trống) | V2 | ✅ | cần V1 | máy chủ CVAT của nhóm — điều khoản dùng riêng |
| **Dữ liệu khách LineVue** | train / gold / pilot | `data/clean/LineVue_v1` (ngoài git) | theo thoả thuận khách | QĐ 36 | ✅ | ✅ (của khách) | ảnh ngoài git, chỉ thẻ DS + sha256 |
| CableInspect-AD (Hydro-Québec) | **nền huấn luyện** model LineVue (QĐ 162, LVL-RPT-036) | `data/raw/cableinspect_ad` (DS-001) | CC BY-NC-SA 4.0 (`license.txt`; trang open data ghi CC-BY-NC 4.0) **+ giấy phép của Kinectrics (QĐ 161, lời Andy)** | V0 tệp + lời Andy | ✅ | ✅ theo QĐ 161 — **lưu văn bản giấy phép khi có**; ghi nguồn Hydro-Québec | trước 27/10: chỉ tham khảo (CT-094) |
| anomalib · EfficientAD · PatchCore / PaDiM backbone | **không dùng** trong pipeline hiện tại | `model_licences` trong project.yaml | Apache-2.0 / ImageNet (phi thương mại) | V1 / V2 (đã ghi #571) | thử nghiệm cũ | `allowed_for_client: false` | — |

### 3.2 Việc tiếp (đề xuất — chờ Andy)
1. **SAM 3 cho khách: Andy quyết** (đọc LICENSE V1 §1 a–b; nếu cần, hỏi pháp chế) → ghi vào `model_licences.sam3` của `linevue.project.yaml` (khi có khối này, `sam3_run.check_licence` tự kiểm trước khi nạp — V0 code).
2. Claude đọc tệp LICENSE gốc của các gói ghi V2 (torch, numpy, pillow, scikit-learn, cvat_sdk, supervision) → nâng lên V1.
3. Kiểm điều kiện dữ liệu pretrain (COCO / Objects365 cho RF-DETR; LVD-142M cho DINOv2) — V2 từ trang chính thức.
4. Thêm trường `licence` vào `provenance.json` model / draft_source (FID-019 §3.7 ADD-03) khi chốt.

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-27 | QĐ 161 / 162 (Andy #2058): Kinectrics có giấy phép dùng CableInspect-AD → dòng Hydro đổi "không dùng / ❌" thành nền huấn luyện / ✅ (văn bản chưa có trong repo) |
| v0.2 | 2026-10-27 | Đính chính licence CableInspect-AD: CC-BY-NC 4.0 → **CC BY-NC-SA 4.0** (đính chính CA-072, 27/10: bản gốc `license.txt` = Attribution-NonCommercial-ShareAlike 4.0, V0) |
| v0.1 | 2026-10-27 | Tạo (QĐ 157 việc (d); Andy #1988 "ok"): 14 dòng thành phần, mức V1 / V2, nội bộ / giao khách; SAM 3 = điểm chặn duy nhất đã biết |
