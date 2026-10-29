# LVL-CONS-052 — Kiểm chéo phương án migrate LVL sang AutoLine (LVL-RPT-038 v0.1)
ID: LVL-CONS-052 | Version: v0.8 | Status: DRAFT | Date: 2026-10-28
Liên quan: [LVL-RPT-038 v0.1](../reports/LVL-RPT-038_20261028_MIGRATE_LVL_SANG_AUTOLINE/README.md) (tài liệu được kiểm) · [aln_danh_sach_chep.csv](../reports/LVL-RPT-038_20261028_MIGRATE_LVL_SANG_AUTOLINE/aln_danh_sach_chep.csv) · QĐ 170 · [LVL-CONS-051](LVL-CONS-051_20261028_LINEVUE_NEW_ZEROSHOT_GOLD_LOP_MODEL_REQUEST.md) E8
Nguồn được hỏi: Grok · GPT (Andy #2169 "TÔI GỬI GPT CHECK") — cả hai đã trả lời — Andy dán trả lời vào `docs/records/Andy_Note/` → Claude chép nguyên văn vào `LVL-CONS-052/` (không sửa)

## 1. Câu hỏi
**Andy tự gửi** (#2169), đính kèm Word LVL-RPT-038 v0.1. Câu hỏi gợi ý Claude đưa (Andy có thể đã sửa — **nguyên văn câu Andy gửi chưa có trong hồ sơ**):
- Q1 Có rủi ro nào làm hỏng LVL khi quay lại không?
- Q2 Danh sách mang / không mang có thiếu gì không?
- Q3 Quan hệ một chiều AutoLine đọc LVL có lỗ hổng không?
- Q4 Điều kiện ra riêng (RPT-038 §7) có đủ không?
- Q5 Có gì nên đổi trước khi thực hiện?

## 2. Bảng đối chiếu — Grok
Tệp nguyên văn: [LVL-CONS-052/grok.md](LVL-CONS-052/grok.md) (chép từ `Andy_Note/GROK.md`, sửa lúc 2026-10-28 21:54, sha256 `6dbec28e48778…a877da`, khớp bản chép — V0).

| Q | Ý kiến Grok (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| Q5 | Phương án B đúng hướng; C ít mất lịch sử hơn nhưng không đáp ứng "LVL dừng hẳn" | khớp RPT-038 §5.3 (V1) | Nhận (xác nhận, không đổi) | — |
| Q1 | Được / mất: giống RPT-038 §5 (G1–G4, L1–L4, L6); "cái giá hợp lý" | không nêu rủi ro mới (V1 so §5.2) | Nhận (xác nhận) | — |
| Q5 | Giữ package `lvl` (test chạy ngay, dễ mang ngược code về LVL) | đúng với đề xuất RPT-038 §10 câu 2; lý do "dễ mang ngược" là điểm thêm hợp lý (V3) | Nhận | câu hỏi §10.2 cho Andy |
| Q5 | Cổng cứng: test AutoLine xanh · LVL 626 xanh · sha256 khớp · rồi mới push | đã có §3.1 bước 6 (V1) | Đã có | — |
| Q3 | **Thêm vào cổng: kiểm hook thực sự chặn ghi vào LVL** ("thử touch một file trong LVL") | **ý mới, đúng** — RPT-038 chỉ ghi "hook chặn", chưa có phép thử. Sửa cách làm: **không ghi thật vào LVL**; dùng test tự động gửi payload Edit / Write / lệnh shell có đường dẫn `D:\LineVue_Label\…` vào `hook_guard.py` → phải bị chặn (như `tests/test_hooks.py` hiện làm cho luật cũ) (V3) | **Nhận (sửa cách thử)** | RPT-038 v0.2 §3.1 bước 6 |
| Q3 | CLAUDE.md AutoLine ghi rõ "LVL chỉ đọc, kết quả mới chỉ ghi trong AutoLine" | đã có §3.1 bước 2 (V1); nhận làm câu chữ cụ thể | Đã có | — |
| Q4 | GĐ 3 phải cập nhật cả hai bên cùng lúc khi chuyển kho | đã có §7.2 điều 4 (V1) | Đã có | — |
| Q4 | Bảng 4 giai đoạn + "quy tắc vàng" cấm xoá / di chuyển / đổi tên LVL trước GĐ 3 | chép lại §7.1 / §7 cuối (V1) | Đã có | — |
| Q2 | "Đã đọc kỹ danh sách 295 tệp" — **không nêu tệp nào thiếu / thừa** | không kiểm được Grok có đọc CSV không (V3); Q2 coi như **chưa được trả lời** | Chờ GPT | — |
| Q3 | Mang ngược code theo §8.3, không symlink, không đồng bộ hai chiều | đã có §8.3 (V1) | Đã có | — |

## 2b. Bảng đối chiếu — GPT
Tệp nguyên văn: [LVL-CONS-052/gpt.md](LVL-CONS-052/gpt.md) (chép từ `Andy_Note/GPT.md`, sửa lúc 2026-10-28 21:54, sha256 `f3254fc8d9561…4ef0b952`, khớp bản chép — V0). Bản dán còn sót chữ "Pasted text.txt" (dấu trích nguồn của giao diện GPT) — giữ nguyên.

| Q | Ý kiến GPT (tóm tắt) | Claude kiểm chứng | Nhận? | Đưa vào |
|---|---|---|---|---|
| Q5 | Kiến trúc hai repo độc lập + kho dữ liệu; "đọc qua đường dẫn LVL thì chưa độc lập hoàn toàn về vận hành" | khớp RPT-038 §6–§7 (GĐ 0–2 còn phụ thuộc) (V1) | Đã có | — |
| Q1 | Nguyên tắc 1: LVL giữ tag; nâng cấp LineVue = **mở nhánh / phiên mới trong LVL**, không lấy AutoLine làm bản thay thế mặc định; mang ngược phải chọn lọc + ghi commit + test | §8.3 có phần mang ngược; **thiếu**: cách nâng cấp LVL (ý "nhánh mới") (V1) | Nhận | RPT-038 v0.2 §9.1 |
| Q3 | Nguyên tắc 2: không đổi ontology / cấu hình nhãn âm thầm trong lúc migrate; LVL giữ chuẩn v1.5 | đúng; migrate chỉ chép, không chép cấu hình nhãn v1.5 làm cấu hình chạy (V1) | Nhận (ghi rõ) | RPT-038 v0.2 §3.1 |
| Q4 | Nguyên tắc 3: 3 mốc M1 / M2 / M3; chuyển dữ liệu phải có manifest, SHA-256, **kiểm dung lượng, kế hoạch quay lui** | M1–M3 ≈ GĐ 0–3 (V1); **thiếu "kế hoạch quay lui"** ở §7.2 | Nhận phần quay lui | RPT-038 v0.2 §7.2 |
| Q2 | Đếm CSV: 317 dòng · MANG 286 · MANG_SUA 9 · KHONG 22 · 295 mang · tổng cột bytes ~15,15 MB "cần đối chiếu" | **Đúng V0** (Claude đếm lại: 317 / 286 / 9 / 22; 15,15 MB = **cả 317 dòng gồm KHONG**; phần mang = 13,18 MB = "~13 MB" báo cáo); 317 đường dẫn không trùng | Nhận (giải thích số) | RPT-038 v0.2 §4 |
| Q2 | **Kiểm tự động trước / sau khi chép:** đường dẫn không trùng · tệp nguồn tồn tại · sha256 khớp · mọi tệp MANG_SUA đã sửa đúng; "copy thành công ≠ dự án chạy đúng" | ý mới, đúng — RPT-038 v0.1 chỉ có "sha256 khớp" (V1) | **Nhận** | RPT-038 v0.2 §3.1 bước 3 / 6 |
| Q5 | Lộ trình 5 bước; bước 2 tạo GitHub private ngay khi dựng | lệch: RPT-038 + Grok push **sau cổng**; giữ push sau cổng (tạo repo rỗng sớm không có lợi) (V3) | Không (giữ thứ tự) | — |
| Q5 | Giữ package `lvl` khi migrate; **tách danh tính dự án khỏi tên package**; đổi `autoline` là thay đổi riêng sau, có test | khớp đề xuất; thêm ý "không trộn đổi tên với di chuyển" (V3) | Nhận | RPT-038 v0.2 §3.2 |
| Q4 | Hỏi Andy: mức độc lập **A** theo giai đoạn (khuyên) · **B** độc lập ngay · **C** tách repo + kho dữ liệu chung lâu dài không nằm trong LVL | A = phương án RPT-038; C = một lựa chọn đích cho GĐ 3 (§7.2 điều 3 đã nêu `D:\LineVue_Data`) (V1) | Chuyển Andy quyết | RPT-038 v0.2 §10 |

## 2c. Claude tự kiểm Q2 (cả hai AI chưa chỉ ra tệp thiếu) — V0
- **Thiếu thật:** 7 tệp test đọc `configs/projects/linevue.project.yaml` / `hydro_sim.project.yaml` (test_lvl_promotion · provenance_monitor · pipeline_linevue · stage0_e2e · split · sam3_gate) và `test_progress.py` đọc `configs/pipeline_map.yaml` — v0.1 ghi 3 tệp này **KHÔNG mang** → test AutoLine sẽ đỏ.
- Sửa (danh sách v0.2): 2 tệp `project.yaml` → **MANG** (chỉ làm cố định cho test, khoá v1.5, không dùng làm cấu hình chạy AutoLine) · `pipeline_map.yaml` → **MANG_SUA** (bỏ kế hoạch D, giữ khung). Danh sách mới: **298 tệp mang, ~13,2 MB** (KHONG còn 19).

## 2d. GPT lượt 2 (sau khi Claude báo phụ thuộc `experiments/` + đọc code cô lập dự án)
Tệp nguyên văn: [LVL-CONS-052/gpt_r2.md](LVL-CONS-052/gpt_r2.md) (Andy dán trong chat #2177; Claude chép nguyên văn — nguồn GPT do Claude suy từ nội dung, Andy không ghi tên).

| Ý GPT | Claude kiểm chứng | Nhận? |
|---|---|---|
| Chưa chuyển `src/lvl/` sang folder mới lúc này | khớp đề xuất "ở lại" của Claude (#2174–#2176, V0 đọc code: cô lập theo dự án có chặn cứng) | Nhận |
| Bảo vệ nguyên trạng LVL v1.5 | tag `lvl-v1.5-final` đã push + dự án mới tên riêng, không sửa `linevue.project.yaml` / `projects/linevue/` | Nhận (đã có) |
| Cải thiện trên **nhánh phát triển riêng** | tag đã giữ v1.5; làm trên `master` với dự án tên riêng là đủ. Nhánh git dài hạn thêm việc gộp nhánh, không thêm an toàn cho dữ liệu ngoài git (`projects/`, `data/` không theo nhánh) (V3) | Không bắt buộc — Andy chọn |
| Thiết kế ranh giới nhãn / cấu hình / dữ liệu / model trước khi tách | = 4 điểm lưu ý + bảng xung đột (#2175 / #2176) | Nhận |
| Đánh giá lại chi phí tách sau | hợp lý; RPT-038 giữ làm phương án dự phòng | Nhận |
| Hỏi: ưu tiên số một = độ chính xác pipeline hay AutoLine thành sản phẩm riêng | đề bài trong `source/` (3 slide James) = Phase 1 pipeline + vòng gán nhãn; **không có** yêu cầu sản phẩm phát hành riêng (V1) → theo đề bài: độ chính xác pipeline trước | Chuyển Andy quyết |

## 2e. GPT lượt 3 (trả lời 2 câu Claude hỏi Andy: ưu tiên + tên dự án)
Tệp nguyên văn: [LVL-CONS-052/gpt_r3.md](LVL-CONS-052/gpt_r3.md) (chép từ `Andy_Note/GPT.md`, sửa lúc 2026-10-28 22:11, sha256 `72a0e7c3…8cf2d57e`, khớp — V0).

| Ý GPT | Claude kiểm chứng | Nhận? |
|---|---|---|
| Ưu tiên: pipeline trước, ở lại; không di chuyển `src/lvl/`, không đổi package | khớp đề bài `source/` (Phase 1 pipeline) + đề xuất Claude | Nhận — **chờ Andy xác nhận là quyết định của Andy** |
| Tên hướng mới `linevue_hydro`; AutoLine = tên sản phẩm độc lập tương lai | hợp lệ với `project_id` mẫu `[a-z0-9_-]` (project.py:24, V0) | Nhận — chờ Andy xác nhận |
| Tạo **nhánh phát triển mới** từ mốc đã xác nhận | lần 2 GPT nêu; nhánh không bảo vệ dữ liệu ngoài git — tên dự án mới mới bảo vệ (§2d); nhánh là tuỳ chọn thêm | Chuyển Andy chọn (nhánh `linevue_hydro` / làm trên `master`) |
| Test xác nhận thay đổi mới không làm hỏng baseline cũ | = 626 test hiện có (khoá hành vi v1.5) | Nhận (đã có) |
| Đánh giá lại tách AutoLine khi gold + model + kết quả Hydro ổn định | = điều kiện GĐ 1–2 RPT-038 §7 | Nhận |

## 2f. GPT lượt 4 (chép chọn lọc) và lượt 5 (kiểm LVL-RPT-040)
Nguyên văn: [gpt_r4_chep_chon_loc.md](LVL-CONS-052/gpt_r4_chep_chon_loc.md) (sha256 `f0243b44c7ad5914…`, Andy #2186 trỏ làm câu trả lời "code") · [gpt_r5_rpt040.md](LVL-CONS-052/gpt_r5_rpt040.md) (sha256 `de8a7fd72534b715…`, sửa 22:40, Andy #2189 "check double"). Đối chiếu chi tiết + phân tích: [LVL-RPT-040 §9](../reports/LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md).
- Lượt 4: chọn **chép chọn lọc** (không viết mới 100 %, không chép nguyên repo); namespace `autoline`; chuyển một pipeline đại diện trước; 3 nhóm Reuse / Adapt / Rewrite → thành RPT-040 §3.
- Lượt 5: **đồng ý hướng RPT-040**; siết 3 điểm: (A) đóng băng LVL phải có **bằng chứng** (commit thật, working tree, manifest sha256; hook là lớp phụ) · (B) 30 module là **ứng viên**, kiểm import / phụ thuộc / đường dẫn / mặc định trước mỗi giai đoạn · (C) **quyền đọc ≠ quyền train**. Bước tiếp: QĐ 170 bản sửa lần 3 có phạm vi, điều kiện chấp thuận, bằng chứng GĐ 0.

## 2g. Grok lượt 2 (kiểm LVL-RPT-040)
Nguyên văn: [grok_r2_rpt040.md](LVL-CONS-052/grok_r2_rpt040.md) (sha256 `61a2593b7e0f4b5a…`, Andy #2191). Grok chọn RPT-040; 5 rủi ro + 3 điểm bị đánh giá thấp. Đối chiếu + phân tích: [LVL-RPT-040 §9.2](../reports/LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md) (nhận: cổng cứng GĐ 0 → GĐ 1, grep `lvl` = 0, chạy thử thật so LVL ở GĐ 6).

## 2h. GPT lượt 6 (dataset)
Nguyên văn: [gpt_r6_dataset.md](LVL-CONS-052/gpt_r6_dataset.md) (sha256 `45f726cf4a9fb3f0…`, Andy #2192). Kho dữ liệu riêng AutoLine; LVL chỉ là nguồn chuyển tiếp; 3 vùng (Hydro / LineVue cách ly / 5 bộ ngoài); manifest có trạng thái dùng; kiểm kê trước. Đối chiếu + phân tích: [LVL-RPT-040 §9.3](../reports/LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md) — **đổi phương án dữ liệu** (nhập ~13,7 GB vào kho AutoLine); GPT không biết QĐ 36 → hỏi Andy QĐ 36 có áp cho AutoLine.

## 2i. GPT lượt 7 (kế thừa gì từ LineVue)
Nguyên văn: [gpt_r7_ke_thua.md](LVL-CONS-052/gpt_r7_ke_thua.md) (sha256 `cb2ad2d2fb02d783…`, Andy #2193). Sổ "kết quả được kế thừa" + đợt chép đầu nhỏ. Đối chiếu: [LVL-RPT-040 §9.4](../reports/LVL-RPT-040_20261028_PHUONG_AN_AUTOLINE_LAM_MOI/README.md) — Claude kiểm import V0: `score_mask` phụ thuộc `gold` / `store` → không vào đợt đầu.

## 3. Kết luận + việc
- Hai AI **đồng ý phương án B + giữ `lvl`**, không ai nêu rủi ro làm hỏng LVL.
- Nhận vào RPT-038 v0.2: (1) test hook chặn ghi vào LVL (Grok) · (2) kiểm tự động trước / sau chép, gồm MANG_SUA đã sửa (GPT) · (3) cách nâng cấp LVL bằng nhánh / phiên mới trong LVL (GPT) · (4) kế hoạch quay lui + kiểm dung lượng khi chuyển kho (GPT) · (5) không đổi ontology / nhãn âm thầm (GPT) · (6) tách danh tính khỏi tên package (GPT) · (7) sửa danh sách: 3 tệp cấu hình (Claude tự kiểm).
- Andy quyết: mức độc lập A / B / C (GPT).

## 4. Không nhận — vì sao
- "Thử touch một file trong LVL" làm nguyên văn: không làm — ghi thật vào LVL trái nguyên tắc LVL chỉ đọc; thay bằng test payload (§2).
- Tạo / push GitHub ngay ở bước dựng nhà (GPT): giữ push **sau** cổng nghiệm thu như RPT-038 + Grok.

## 5. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-28 | Tạo hồ sơ (Andy #2169 gửi GPT, #2170 dán Grok); chép Grok nguyên văn + bảng đối chiếu |
| v0.8 | 2026-10-28 | GPT lượt 7 kế thừa (#2193): `gpt_r7_ke_thua.md` + §2i |
| v0.7 | 2026-10-28 | GPT lượt 6 dataset (#2192): `gpt_r6_dataset.md` + §2h |
| v0.6 | 2026-10-28 | Grok lượt 2 kiểm RPT-040 (#2191): `grok_r2_rpt040.md` + §2g |
| v0.5 | 2026-10-28 | GPT lượt 4 (#2186) + lượt 5 kiểm RPT-040 (#2189): `gpt_r4_chep_chon_loc.md`, `gpt_r5_rpt040.md` + §2f |
| v0.4 | 2026-10-28 | Andy #2178 mở `Andy_Note/GPT.md` (GPT lượt 3): `gpt_r3.md` + §2e |
| v0.3 | 2026-10-28 | Andy #2177 dán GPT lượt 2: `gpt_r2.md` + §2d đối chiếu (GPT đổi sang "chưa tách") |
| v0.2 | 2026-10-28 | Andy #2171 dán GPT: chép nguyên văn + §2b đối chiếu GPT + §2c Claude tự kiểm danh sách (3 tệp cấu hình test cần) + §3 kết luận gộp |
