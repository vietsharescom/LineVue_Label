# SRS.md — System Requirements Specification, LineVue_Label (LVL): vấn đề · mục tiêu · yêu cầu · truy vết | ISO/IEC/IEEE 29148:2018 | v2.0 DRAFT
# Version History:
# v2.0  2026-10-11  DRAFT — đổi nội dung yêu cầu đã duyệt SRS-G0-002: chuẩn lớp tối thiểu = type + anchors + prompts (đúng slide 2.1: "type, anchors, prompts"; LineVue dùng gold set riêng từng khách thay "S1 table" — `docs/records/source/PIPELINE LINEVUE.md`:49); bỏ bắt buộc định nghĩa / thang mức độ kiểu Table S1 — Andy: "theo đề bài mới thì chỉ đề cập đến gold set mà không thấy nói phải có table s1 hay technical specification …" → "ok". Cùng v2.0 — Andy: "LVL không được dựa vào Hydro để thiết kế khuôn. Hydro chỉ là mô phỏng. Đơn vị độc lập của khách thật phải hỏi khách (OPN-08), và nếu khách không trả lời thì dùng mức chặt nhất dữ liệu cho phép. SRS phải sửa để bỏ Table S1 và anomaly_id" → sửa thêm SRS-G0-005 (đơn vị độc lập hỏi khách / mức chặt nhất), G0-006 (không chia theo ảnh lẻ), G0-110 (recall theo đơn vị độc lập, mask theo hình dạng từng lỗi); OPN-06, OPN-08 bỏ chữ riêng Hydro. Các yêu cầu khác giữ như v1.1 (đã duyệt). Chờ Andy duyệt lại.
# v1.1  2026-10-11  Sửa nhỏ (không đổi yêu cầu): thêm câu hỏi mở OPN-08 (đơn vị độc lập); ghi thông tin Andy ở OPN-06 — Andy: "Q-06 và OPN-08 phải thêm vào FID-001 và SRS v1.1 vì khách LineVue thật không có anomaly_id và không có thang mức độ như Hydro".
# v1.0  2026-10-10  APPROVED — Andy: "PA-001 ok approve" (nội dung không đổi so với bản DRAFT).
# v1.0  2026-10-10  Gộp BRS + SRS + RTM vào một file SRS duy nhất theo ISO (Andy: "chỉ cần 1 theo iso", "bỏ tên đề bài") (Andy: "có thể rút gọn không" → ok). Nguồn: đề bài James 16/09,
#                    slide James 09/10, quyết định Andy (CAL-RPT-025 §8, 19/19), số đo CAL (mã CLM).
# Trạng thái: v2.0 DRAFT — chờ Andy duyệt lại **SRS-G0-002, G0-005, G0-006, G0-110** + OPN-06 / 08 (đổi 2026-10-11, PA-007); mọi yêu cầu khác giữ như v1.1 APPROVED (Andy 2026-10-10, PA-001). Đổi yêu cầu / tiêu chí → v2.0 DRAFT, Andy duyệt lại (AIMS_MANUAL §5).
# Chuẩn tham chiếu: ISO/IEC/IEEE 29148 (yêu cầu + truy vết) — dùng làm khung, không xin chứng nhận.
# Ký hiệu nguồn: (JS) đề bài James 16/09 · (SL) slide James 09/10 · (A) Andy · (Q§8-n) CAL-RPT-025 §8 câu n ·
# (V0) đã đo ở CAL (mã CLM) · (V3) suy luận của Claude, cần xác nhận.
# Nguồn gốc: docs/records/source/ · docs/records/cal_inputs/ · D:\Auto_Label\Ref\document from Jame\20260916_cv_auto_labeling_tool_scope.docx
# Kiến trúc (THẾ NÀO): SOFTWARE_ARCHITECTURE.md · Đường dẫn về CAL: CAL_REFERENCES.md
# Thay thế: PROJECT_INFO_FORM.md (phiếu nhập liệu nháp 10/10) — nội dung đã vào file này; phiếu đã xoá theo Andy 2026-10-10 (còn trong git history).
# ============================================================================

## 1. VẤN ĐỀ (TẠI SAO)

**Vấn đề:** tạo dữ liệu huấn luyện cho thị giác máy (box, **mask phân đoạn**) là phần tốn công nhất của phát
triển CV. Mỗi khách công nghiệp mới đến với **0 hoặc rất ít nhãn** cho các lớp lỗi của riêng họ, và **dữ liệu
khách không được gộp** với khách khác, nên không dùng lại được nhãn / model của khách trước (JS; SL slide 1).

**Nguyên văn đề bài gốc (James, 16/09/2026):**
> *"The goal of this project is to research and develop an AI-assisted workflow for creating computer vision
> training data … how a small amount of human-provided information can be used to help generate additional
> labeled data."* — *"Given only a small number of examples, what is the most practical and cost-effective way
> to create additional high-quality computer vision training data?"* — Dataset: *arXiv 2409.20353 (Hydro
> CableInspect-AD) — "Having ground truth already, can use that to do evaluation."*

**Quy trình James đề xuất (slide 09/10):** Cold start theo lớp (định nghĩa lớp → gold set → VLM tìm vật →
SAM 3 tạo mask → "good enough?") → **Stage 1** (chưa có model riêng: VLM + SAM 3 nháp, người sửa trong CVAT,
tới khi đủ nhãn) → **Stage 2** (train model riêng, model nháp, người sửa, train lại khi đủ N nhãn mới, giữ
model nếu tốt hơn trên gold). Việc trước mắt (slide 3): thử GPT trên ~50 ảnh LineVue; đo VLM mở họ Qwen chạy
tại chỗ; dựng pipeline một người dùng cho Phase 1.

**3 VẤN ĐỀ CỐT LÕI phải giải quyết:**
1. **Lớp mới từ 0 nhãn:** máy phải nháp được nhãn cho một lớp lỗi chưa từng thấy, đủ tốt để người **sửa**
   thay vì **vẽ từ đầu** — và biết được *khi nào* máy đủ tốt (đo trên gold, không đoán).
2. **Nhãn đúng hình dạng lỗi:** nhãn chính là **mask đường bao** (A, 08/10); box / OBB chỉ suy ra từ mask.
   Box thẳng khoanh sai diện tích lỗi gấp ~3,5 lần, mask ~1,1 lần (V0, CLM-259).
3. **Thước đo cố định và dữ liệu tách bạch:** mỗi lớp có gold **không bao giờ train**, chấm mọi model; dữ liệu,
   nhãn, checkpoint mỗi khách tách riêng; chỉ gửi ảnh ra dịch vụ ngoài khi dữ liệu công khai.

**Bằng chứng đã có (Hydro, đo ở CAL — V0):**
- Detector train trên toàn bộ 2.418 box chuyên gia: F1 80,6 %. Chỉ 9 lỗi vật lý (368 box): 72,6 % ≈ 90 % mức
  đầy đủ (CLM-221) → phần lớn giá trị đến từ vài nhãn đầu.
- VLM zero-shot chênh lệch rất lớn: GPT-6 72,1 % · Qwen2.5-VL-3B 22,4 % · GPT-4o 7,0 % (CLM-262 / 267 / 266).
- SAM 3 không hơn SAM 2 trung bình (0,587 vs 0,597); cả hai hỏng với vết mảnh dài (CLM-184 / 163).

---

## 2. MỤC TIÊU + NGHIỆM THU

| ID | Mục tiêu | Ưu tiên | Đo bằng | Nguồn |
|---|---|---|---|---|
| BO-01 | Đưa một **lớp lỗi mới** của một **dự án mới** từ 0 nhãn tới bộ nhãn mask đã duyệt + model pre-label | Must | số mask người sửa cần tới khi đạt mức chốt trên gold (theo lớp) | JS; SL 1 |
| BO-02 | **Dữ liệu khách không gộp**; xử lý tại chỗ; GPT chỉ cho dữ liệu công khai | Must | không có đường dữ liệu khách không công khai ra ngoài | SL 1–2 |
| BO-03 | **Người sửa nháp của máy** thay vì vẽ từ đầu (chấp nhận / sửa / thêm / xoá / đánh dấu không chắc) | Must | thời gian duyệt / ảnh; % chấp nhận / sửa / xoá | JS; SL 2 |
| BO-04 | Mỗi lớp có **gold nhỏ, không bao giờ train**, chấm mọi model "now and later"; model mới chỉ thay khi **tốt hơn trên gold** | Must | nhật ký giữ / thay model | SL 1–2 |
| BO-05 | Nhãn dùng được cho model của khách: **mask là nhãn chính**, OBB là định dạng xuất suy ra từ mask | Must | xuất COCO mask + OBB | A; SL 1 |
| BO-06 | Chứng minh giá trị: công gán nhãn tiết kiệm so với gán tay | Must | thời gian / ảnh, số ảnh tới khi đạt mức gold | JS |
| BO-07 | Chạy trên máy một người dùng, tái lập được, licence rõ ràng | Must | cài sạch chạy được; licence từng trọng số | SL 3; JS |
| BO-08 | Báo chi phí: API, thời gian, GPU, chi phí / ảnh; so sánh zero-shot ↔ few-shot | Should | bảng chi phí mỗi lượt chạy | JS |

**Tiêu chí nghiệm thu Phase 1:**
| ID | Tiêu chí | Nguồn |
|---|---|---|
| ACC-01 | Chạy trọn Giai đoạn 0 → Stage 1 → Stage 2 trên **Hydro** cho ít nhất 1 lớp, có hồ sơ mỗi lượt chạy | SL 3; JS |
| ACC-02 | Báo theo lớp: chất lượng nhãn (precision / recall, mask IoU, Dice), công người (thời gian / ảnh, % chấp nhận / sửa / xoá), chi phí, điểm model trên gold-lock | JS |
| ACC-03 | So sánh zero-shot ↔ few-shot: chất lượng đổi thế nào khi thêm ví dụ | JS |
| ACC-04 | Thử VLM trên ~50 ảnh LineVue, có gold tối thiểu để báo **số** (không chỉ xem bằng mắt) — khi có dữ liệu | SL 3; Q§8-8 |
| ACC-05 | VLM mở họ Qwen so với model độc quyền trên cùng ảnh, cùng luật chấm (box **và** mask) | SL 3; Q§8-7 |

---

## 3. YÊU CẦU (CÁI GÌ) + TRUY VẾT
Mỗi dòng: yêu cầu hệ thống phải làm (SHALL), mục tiêu BO nó phục vụ, CAL đã có gì, và **truy vết**: FID nào làm, trạng thái (chưa làm → đang làm → xong + bằng chứng). Khi một LVL-FID làm xong một yêu cầu: sửa cột FID + Trạng thái ngay tại đây (thay cho RTM riêng).

### G0_CONFIG — Dự án, lớp, dữ liệu (dùng chung mọi tầng)
| ID | Yêu cầu | BO | Ưu tiên | CAL đã có | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-G0-001 | SHALL có **cấu hình dự án**: các lớp, nguồn dữ liệu, chính sách dữ liệu (`public` / `on-prem`), licence dữ liệu, phiên bản gold, ngưỡng | BO-01, BO-02 | Must | chưa (CALREQ-001) | — | chưa làm |
| SRS-G0-002 | Mỗi lớp SHALL có **chuẩn lớp tối thiểu đúng slide 2.1** — **type** (tên lớp), **anchors** (ảnh mẫu khách đưa), **prompts** (có phiên bản) — cùng `version` + `state`; định nghĩa bằng lời **tuỳ chọn** (khách tự viết nếu có); phân biệt lớp gần quyết ở G0_TRIAL bằng số đo + ảnh thật, không suy luận trước; **không khai nhóm hình dạng** — làn mask theo lớp là kết quả đo ở G0_TRIAL (SRS-G0-106), chấm theo hình dạng từng lỗi (SRS-G0-110). SHALL NOT đòi bảng định nghĩa / technical specification / thang mức độ (khách LineVue không có — A, OPN-06); khuôn SHALL NOT dựa vào cấu trúc dataset thử (Hydro chỉ là mô phỏng) | BO-01 | Must | — (bản mô phỏng Hydro: LVL-FID-001 §3b) | LVL-FID-001 (DRAFT) | chưa làm |
| SRS-G0-003 | Đổi định nghĩa lớp SHALL tạo phiên bản mới; nhãn cũ giữ phiên bản lúc tạo | BO-04 | Must | chưa | — | chưa làm |
| SRS-G0-004 | Lớp SHALL vào vòng ở các thời điểm khác nhau; mỗi lớp có trạng thái riêng COLD → STAGE 1 → STAGE 2 | BO-01 | Must | chưa | — | chưa làm |
| SRS-G0-005 | Mỗi ảnh SHALL ghi nguồn, sha256, **đơn vị độc lập** và lineage. Đơn vị độc lập SHALL **hỏi khách** (OPN-08: mã khách ghi sẵn — mã lỗi, số serial, vị trí…); khách không trả lời được → **mức chặt nhất dữ liệu cho phép**: lượt chụp / tệp video (cả video / phiên là một khối) → cụm ảnh gần trùng (so ảnh) | BO-07 | Must | manifest FID-101 | — | chưa làm |
| SRS-G0-006 | Gold, lô Stage 1 và dữ liệu train SHALL chia theo **đơn vị độc lập** (SRS-G0-005), gom thêm ảnh gần trùng giữa các khối; SHALL NOT chia theo từng ảnh / khung lẻ khi ảnh từ video | BO-04 | Must | FID-102 | — | chưa làm |
| SRS-G0-007 | Mỗi nhãn SHALL có **vai trò** (gold / reviewed / unverified / pseudo) + nguồn (ai / model nào, lúc nào, phiên bản mask) | BO-04 | Must | D.2 `label_role` (fa021f0) | — | chưa làm |
| SRS-G0-008 | Lượt chạy của dự án này SHALL NOT đọc dữ liệu dự án khác; checkpoint SHALL NOT khởi tạo từ model khách khác | BO-02 | Must | chưa (CALREQ-005) | — | chưa làm |
| SRS-G0-009 | Kiểm chất lượng dữ liệu (trùng, mask rỗng / hỏng, box ngoài ảnh) SHALL chạy trước khi dùng nhãn | BO-07 | Must | FID-106 / 112 | — | chưa làm |
| SRS-G0-010 | Hydro SHALL đọc tại chỗ qua `CAL_REFERENCES.md`, không chép | BO-07 | Must | — | — | chưa làm |

### G0_TRIAL — Giai đoạn 0: thử nghiệm theo lớp (slide 1 + slide 3 việc 1–2)
| ID | Yêu cầu | BO | Ưu tiên | CAL đã có | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-G0-101 | Mỗi lớp SHALL có gold do người có thẩm quyền gán theo chuẩn lớp; **không bao giờ train** | BO-04 | Must | holdout v0.3 (Hydro) | — | chưa làm |
| SRS-G0-102 | Gold SHALL chia **gold-dev** (cổng good-enough, giữ / thay model) và **gold-lock** (chỉ đọc ở mốc bàn giao) | BO-04 | Must | chưa (CALREQ-003) | — | chưa làm |
| SRS-G0-103 | Mọi lần đọc gold SHALL ghi nhật ký (ai, model nào, phần nào) | BO-04 | Must | chưa | — | chưa làm |
| SRS-G0-104 | Anchors SHALL NOT lấy từ gold | BO-04 | Must | — | — | chưa làm |
| SRS-G0-105 | SHALL chạy **nhiều làn tìm vật song song** trên gold-dev, chọn làn tốt nhất **theo lớp**: Qwen-VL tại chỗ, GPT (chỉ khi `public`), SAM 3 (chữ + ảnh mẫu), detector train trên anchors | BO-01, BO-02 | Must | thí nghiệm rời (CAL-EXP-051…054); CALREQ-002 | — | chưa làm |
| SRS-G0-106 | SHALL chạy **làn mask** SAM 2 (mặc định) và SAM 3 (tuỳ chọn, licence chấp nhận), chọn theo lớp; lớp mảnh-dài SHALL NOT tự động mask bằng SAM ở cold start | BO-01, BO-05 | Must | SAM 2 FID-204; CLM-184 / 185 | — | chưa làm |
| SRS-G0-107 | Gọi API bên ngoài SHALL bị chặn khi chính sách dữ liệu = `on-prem` | BO-02 | Must | chưa (CALREQ-005) | — | chưa làm |
| SRS-G0-108 | Prompt SHALL có phiên bản, chọn trên anchors, không dò trên gold | BO-04 | Must | — (CLM-267: đổi prompt 0 → 22,4 %) | — | chưa làm |
| SRS-G0-109 | Làn VLM tại chỗ SHALL được đo (Qwen3-VL 4B / 8B, cùng luật chấm CAL) trước khi chốt | BO-08 | Must | Qwen2.5-VL-3B đã đo (CLM-267) | — | chưa làm |
| SRS-G0-110 | Luật chấm SHALL chốt **trước** khi chấm: recall theo **đơn vị độc lập** (SRS-G0-005), báo nhầm / ảnh, chất lượng mask theo hình dạng **từng lỗi** (mask IoU; lỗi dài / mảnh: phủ chiều dài); IoU box báo kèm | BO-04, BO-05 | Must | FID-601, GOV-004 | — | chưa làm |
| SRS-G0-111 | Cổng good-enough SHALL trả PASS / FAIL / **INCONCLUSIVE** (gold quá ít); INCONCLUSIVE → chế độ gán tay + cờ "lớp chưa đủ bằng chứng" | BO-01 | Must | mức bằng chứng FID-611; CALREQ-004 | — | chưa làm |

### S1_DRAFT_REVIEW — Stage 1: chưa có model riêng
| ID | Yêu cầu | BO | Ưu tiên | CAL đã có | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-S1-001 | SHALL nháp lô ảnh **mới** bằng làn đã chọn cho lớp (không chạy lại ảnh đã duyệt) | BO-03 | Must | — | — | chưa làm |
| SRS-S1-002 | Cổng FAIL / INCONCLUSIVE → Stage 1 SHALL chạy **chế độ gán tay** trong CVAT (SAM 2 bằng điểm) | BO-03 | Must | CVAT FID-501…506; CALREQ-008 | — | chưa làm |
| SRS-S1-003 | Người duyệt SHALL chấp nhận / sửa / thêm / xoá / đánh dấu không chắc trong CVAT; mỗi nhãn ghi kết quả duyệt | BO-03 | Must | FID-503 | — | chưa làm |
| SRS-S1-004 | SHALL tính **tỉ lệ sửa** mỗi lô | BO-06 | Must | dữ liệu có từ FID-503 | — | chưa làm |
| SRS-S1-005 | Lô SHALL chọn tránh gần trùng (≤ 3 khung / lỗi vật lý, ưu tiên ca khó / đa dạng) | BO-06 | Should | hàm chọn FID-218 (chưa code) | — | chưa làm |
| SRS-S1-006 | Hàng đợi duyệt SHALL đưa nháp nghi sai lên trước (ý kiến thứ hai lệch, điểm thấp) | BO-06 | Should | FID-502 / 212 | — | chưa làm |
| SRS-S1-007 | Nhãn duyệt SHALL qua cổng chất lượng (trùng, rỗng, sai lớp) trước khi vào kho train | BO-07 | Must | FID-112 | — | chưa làm |
| SRS-S1-008 | Chuyển Stage 2 khi lớp đủ **N** nhãn; N SHALL **đo**, không đặt tay (giả lập cold start trên Hydro, đường cong học) | BO-01 | Must | FID-218 / 113 (chưa chạy); CLM-221 | — | chưa làm |

### S2_MODEL_LOOP — Stage 2: model riêng của dự án
| ID | Yêu cầu | BO | Ưu tiên | CAL đã có | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-S2-001 | SHALL train model v1 (box + mask) trên **mọi nhãn đã duyệt** của dự án | BO-01 | Must | FID-205 / 211, 701 / 702 | — | chưa làm |
| SRS-S2-002 | Model SHALL nháp lô mới; người duyệt như SRS-S1-003 | BO-03 | Must | L1 production + CVAT | — | chưa làm |
| SRS-S2-003 | Train lại SHALL kích hoạt khi đủ N nhãn mới **hoặc** tỉ lệ sửa tăng | BO-06 | Must | chưa (CALREQ-007) | — | chưa làm |
| SRS-S2-004 | Model mới SHALL thay model đang dùng chỉ khi tốt hơn trên gold-dev **ở mọi lớp**; quyết định ghi người duyệt | BO-04 | Must | FID-703 (chấm toàn tập) | — | chưa làm |
| SRS-S2-005 | Trọng số khởi đầu SHALL là trọng số công khai (vd COCO), không lấy model khách khác | BO-02 | Must | — | — | chưa làm |
| SRS-S2-006 | Mỗi dự án SHALL có **luật dừng**: đạt mục tiêu gold-lock + tỉ lệ sửa thấp 2 lô liên tiếp, hoặc hết ảnh | BO-06 | Must | chưa (slide không có) | — | chưa làm |

### OUT_EXPORT — Xuất và bàn giao
| ID | Yêu cầu | BO | Ưu tiên | CAL đã có | FID | Trạng thái |
|---|---|---|---|---|---|---|
| SRS-OUT-001 | SHALL xuất nhãn đã duyệt dạng COCO mask + lineage + vai trò nhãn | BO-05 | Must | FID-505 | — | chưa làm |
| SRS-OUT-002 | OBB SHALL suy ra từ mask (hình chữ nhật xoay nhỏ nhất, ghi quy ước góc); không vẽ tay, không dùng để chấm | BO-05 | Must | M2 FID-101; CALREQ-006 | — | chưa làm |
| SRS-OUT-003 | Gói bàn giao mỗi mốc: nhãn, model, bảng điểm gold-lock theo lớp, hồ sơ lượt chạy | BO-06 | Must | chưa | — | chưa làm |

### NFR — Phi chức năng
| ID | Yêu cầu | BO | Ưu tiên | FID | Trạng thái |
|---|---|---|---|---|---|
| SRS-NFR-001 | Mỗi lượt chạy SHALL sinh hồ sơ (đầu vào, phiên bản, hash, đầu ra) | BO-07 | Must | — | chưa làm |
| SRS-NFR-002 | Lượt chạy SHALL tái lập được từ hồ sơ (cùng hash dữ liệu, cấu hình, seed) | BO-07 | Must | — | chưa làm |
| SRS-NFR-003 | Phase 1 SHALL chạy trên Windows 11 + RTX 2060 6 GB | BO-07 | Must | — | chưa làm |
| SRS-NFR-004 | Mọi trọng số / dataset SHALL ghi licence trước khi dùng hoặc giao | BO-07 | Must | — | chưa làm |
| SRS-NFR-005 | Code lõi SHALL lấy từ CAL theo tag; LVL chỉ giữ cấu hình, dữ liệu, kết quả, tài liệu | BO-07 | Must | — | chưa làm |
| SRS-NFR-006 | Mọi test SHALL xanh trước commit | BO-07 | Must | — | chưa làm |
| SRS-NFR-007 | Mỗi lượt chạy SHALL ghi chi phí: API, thời gian, GPU | BO-08 | Should | — | chưa làm |


---

## 4. RÀNG BUỘC

| Loại | Ràng buộc |
|---|---|
| Phạm vi | Phase 1: một người dùng (Andy), máy local; Hydro là **dataset thử chính** (James chỉ định; Q§8-4) |
| Kỹ thuật | Windows 11, RTX 2060 6 GB (dùng chung với CAL, CAL ưu tiên GPU); VLM lớn chỉ chạy Colab với dữ liệu được phép |
| Code | **Code gán nhãn lõi ở CAL** (`D:\Auto_Label`), dùng theo tag, không chép, không fork; sau này tách lõi khi đủ điều kiện (Q§8-15) |
| Dữ liệu | Hydro CableInspect-AD: công khai, CC BY-NC-SA 4.0, Andy nhận qua Kinectrics; đọc tại chỗ, không chép (licence chỉ ghi làm thông tin — A) |
| Pháp lý | PIPEDA chỉ khi ảnh khách có người (xét theo từng khách); EU không áp dụng trực tiếp |
| Licence model | Ghi licence từng trọng số trước khi dùng / giao: RF-DETR Apache-2.0, SAM 2 Apache-2.0, SAM 3 licence Meta, Mask2Former checkpoint cần kiểm, Qwen theo cỡ |

### Ngoài phạm vi (Phase 1)
Nhiều người dùng · gộp dữ liệu / nhãn / checkpoint giữa khách · cloud cho dữ liệu khách không công khai ·
detector triển khai trên dây chuyền (ý định B — chờ James) · sinh dữ liệu tổng hợp 2D (phần 2 đề bài James —
nghiên cứu ở CAL) · code lõi gán nhãn (ở CAL).

---

## 5. RỦI RO
| ID | Rủi ro | Mức | Kiểm soát |
|---|---|---|---|
| R-P01 | Checkpoint khách bị model mới kém hơn ghi đè | Cao | thư mục model theo dự án + khoá riêng; giữ / bỏ model ghi người duyệt + lý do |
| R-P02 | Dữ liệu khách lẫn với Hydro / khách khác | Cao | repo riêng mỗi khách; dữ liệu ngoài git trong `data/`; chặn đọc ngoài thư mục dự án |
| R-P03 | Không kiểm toán được lượt chạy | Cao | hồ sơ mỗi lượt chạy (RunRecord CAL) |
| R-P04 | Không bàn giao được (không điểm dừng, không gói giao) | Trung bình | luật dừng + gói bàn giao (§3 SRS-S2-006, SRS-OUT-002) |
| R-P05 | Code lõi trôi thành 2 bản | Cao | lõi chỉ ở CAL theo tag; tách bằng quyết định CAL khi đủ điều kiện |
*(Andy duyệt Q§8-16; rủi ro licence Hydro đã bỏ theo Andy 10/10.)*

## 6. CÂU HỎI MỞ (không chặn việc duyệt)
| ID | Câu hỏi | Ai |
|---|---|---|
| OPN-01 | LineVue là gì (dữ liệu / sản phẩm), ngành nào, được gửi cloud không? | James |
| OPN-02 | Đầu ra bắt buộc: mask, OBB hay cả hai? | James |
| OPN-03 | Gold của khách thật do ai gán, cỡ bao nhiêu? | James / khách |
| OPN-04 | Ngưỡng "good enough" theo lớp | Andy / khách |
| OPN-05 | Hạn Phase 1, ngân sách (API / Colab) | Andy / James |
| OPN-06 | Khách có bảng định nghĩa / mức độ lỗi riêng không? — **(A, 2026-10-11): khách LineVue thật không có thang mức độ**; còn hỏi James: khách có bảng định nghĩa lớp nào không | James / khách |
| OPN-07 | Model Stage 2 có dùng làm detector thật trên dây chuyền không (ý định B)? | James |
| OPN-08 | Khách thật có **đơn vị độc lập** không (mã lỗi, số serial, vị trí; ảnh từ video hay chụp rời)? Nếu không có, dùng đơn vị nào để chia gold / train / lô? — **(A, 2026-10-11): khách LineVue thật không có mã đánh dấu từng lỗi.** Mặc định khi chưa có câu trả lời: mức chặt nhất dữ liệu cho phép (SRS-G0-005, G0-006) | James / khách |

*SRS v2.0 DRAFT | ISO/IEC/IEEE 29148:2018 | LineVue_Label | 2026-10-11*
