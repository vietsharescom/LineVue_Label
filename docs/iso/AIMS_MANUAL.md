# AIMS_MANUAL.md — Sổ tay quản lý dự án LineVue_Label (LVL) | ISO/IEC 42001 + ISO 9001 Cl.7.5 + ISO/IEC/IEEE 29148 | v2.4 DRAFT
# Version History:
# v2.9  2026-10-22  **APPROVED §12 C3 Andy_Note = vùng dán tạm** — Andy #1423: "andy note là file để ghi note tạm thời các tư vấn … claude sau khi đọc xong copy vào phần quản lý tương ứng. vì andy note sẽ bị xoá và dán vào mới nhất" → chép nguyên văn vào LVL-CONS-NNN/ ngay trong lượt đọc (CA-042).
# v2.8  2026-10-22  **APPROVED §8 L3 ngoại lệ repo nhóm (QĐ 95)** — Andy #1401 "vậy claude tự di chuyển vào cho đúng và cập nhật lại readme" + #1402 "(AIMS §8, L3), sửa lại": Claude được ghi CHỈ `D:\cv-auto-labeling-tool-26f\research\andy\` + `.gitignore` của repo đó (hook_guard.py + test); commit / push repo nhóm vẫn hỏi Andy.
# v2.7  2026-10-22  **APPROVED §15** — Andy #1380 "ok all" (cả ví dụ (2) "GPT tìm được chỗ, chưa gọi đúng lớp" và (4) "GPT sót vết nhỏ / mảnh / mờ" theo số V0); áp dụng thật ở LVL-RPT-022 v0.4 → v0.17 (notebook D: Phần A chấm lại bằng code, Phần B demo).
# v2.6  2026-10-21  DRAFT — **§15 BÁO CÁO HỌP HẰNG TUẦN** (deck PPT VI + EN + Word EN từng slide): chọn điểm chính từ EXP, mỗi điểm = biểu đồ / hình + gạch ý ngay dưới + câu chốt; phần cuối = trở ngại · đề xuất · kế hoạch (có hình); dựng bằng script, QA ảnh
#                    (Andy #1351 / #1352 / #1353 — `docs/records/source/20261021_andy_quy_trinh_bao_cao_hop.md`; mẫu LVL-RPT-022 v0.3). §4 dòng RPT trỏ §15. Chờ Andy duyệt.
# v2.5  2026-10-17  **APPROVED** — §11b luật **Q4b**: đầu mỗi câu trả lời ghi `Tin #NNN` (Andy #627 "ở mỗi tin nhắn của andy andy có thể xem biết mã số mấy?" → #628 "ok").
# v2.4  2026-10-17  **APPROVED phần E10** — Andy #613 "duyệt" (các phần DRAFT v2.1–v2.3 giữ nguyên trạng thái) — §13.1 luật **E10 + bảng chỉ tiêu chuẩn theo loại đầu ra** (box có / không điểm, OBB, mask, điểm, cấp ảnh, anomaly; COCO / VOC / DOTA / MVTec AD)
#                    (Andy #612: "hãy bổ sung bộ tiêu chuẩn này vào tương ứng ví dụ detect cần bộ nào và mask dùng loại nào theo chuẩn" — `docs/records/source/20261017_andy_chuan_chi_so.md`); EXP_TEMPLATE §0 / §2 trỏ E10.
# v2.3  2026-10-17  DRAFT — §8 L3 / §12 C2 / §13 dữ liệu: **ngoại lệ dataset LineVue** (QĐ 36, Andy #523 / #524: "được toàn quyền dùng data này. kể cả đưa ra ngoài. đây đang thử nghiệm" · "được phép lên gpt git hub..."):
#                    LineVue được gửi dịch vụ AI ngoài và được đưa lên GitHub; đưa ảnh vào git vẫn hỏi Andy trước (~1 GB, L4). Dữ liệu khách khác giữ luật cũ.
# v2.2  2026-10-16  DRAFT — §4 / §13.1 nơi lưu báo cáo (Andy #442 / #443: "báo cáo hằng ngày hay báo cáo dự án lưu trong report; exp là kế hoạch và báo cáo trên từng thí nghiệm" · "daily thì cứ vậy, tôi đang nói exp và meeting"):
#                    EXP = kế hoạch + báo cáo của TỪNG thí nghiệm, Word bắt buộc khi DONE (Andy #437 "tất cả thử nghiệm đều phải báo cáo đúng quy định"); báo cáo họp / dự án → reports; luật E7–E9; check_docs kiểm (CA-015).
# v2.1  2026-10-11  DRAFT — §11c HAI MÁY (desktop chính / laptop) đồng bộ qua GitHub (M1–M6); `start` thêm `git fetch` + báo lệch origin; `end` thêm cập nhật Jira + hỏi push; §5 commit mang mã issue Jira `LVL-NN`; §14 J3 bỏ tầng dự án cũ, J8 GitHub for Jira, trạng thái thật; `.gitattributes` (LF) — kiểm laptop 2026-10-11 (#44) → Andy: "đồng ý" → "Làm S1–S6".
# v2.0  2026-10-11  DRAFT — bỏ mọi phần thiết kế từ dự án cũ (vai trò "nền tảng code" ở dự án cũ, yêu cầu gửi dự án cũ, tệp đường dẫn sang dự án cũ, thư mục chép vào, hình, dữ liệu Hydro, bước so hash ở `start`, cột "bài học gốc"); thêm luật **mọi yêu cầu / thiết kế chỉ dựa vào `docs/records/source/`** — Andy: "làm lại từ đầu xoá hết những phần của claude từ auto lable thiết kế trên dự án này" · "tất cả phải dựa vào đây D:\LineVue_Label\docs\records\source" · "ngay từ lúc này". Chờ Andy duyệt lại.
# v1.10 2026-10-10  APPROVED — Andy: "PA-001 ok approve" (nội dung như v1.10 DRAFT; giữ số v1.10 thay vì đặt lại v1.0 để khỏi lẫn với lịch sử).
# v1.10 2026-10-10  §8.4: chặn ghi cho phép thư mục tạm Claude (CA-001); chặn commit nhận cả `git -C … commit`, bỏ `"if"` (CA-002) — Andy: "bổ sung 2 ý vào AIMS_MANUAL §8.4".
# v1.9  2026-10-10  §14 Jira là nguồn duy nhất cho tiến độ (J1–J7), thử 2 tuần ở LVL — Andy: "tôi sẽ cài jira, làm như đề cập".
# v1.8  2026-10-10  §4 báo cáo phiên / ngày theo chuẩn "sống + bất biến", thư mục tháng sessions/YYYY-MM, daily/YYYY-MM — Andy: "báo cáo phiên… chuẩn mực thế nào… phải có folder cho gọn".
# v1.7  2026-10-10  §13 lưu trữ: thí nghiệm một mã một thư mục (E1–E6, run_exp.py tự ghi RUN_INFO), dataset (thẻ DS), tham khảo (REF),
#                    cửa vào `_inbox/`; bỏ `docs/records/experiments` + `exp_data` — Andy: "cùng 1 thử nghiệm lưu quá nhiều nơi… cách tối ưu của dân coding chuyên nghiệp… ghi vào quy định ISO".
# v1.6  2026-10-10  §12 tư vấn kiểm chéo (1 tệp chính + thư mục nguyên văn, luật C1–C6), loại hồ sơ LVL-CONS ở §4 / §6;
#                    `consultation/` cũ gộp vào `source/` — Andy: "tư vấn kiểm chéo, hồ sơ nhiều lên… đưa vào quy định, thư mục, tên lưu trữ".
# v1.5  2026-10-10  §11b HÀNG ĐỢI PHIÊN chống trôi việc (Q1–Q6), hook nhắc mỗi lượt in hàng đợi — Andy: "việc bị trôi… Claude cũng quên".
# v1.4  2026-10-10  §8 viết lại: nguồn gốc 5 lớp (LifeOS → Euka → CAL → LVL), thẻ nhắc 1 nơi, quy tắc O01–O09 / V / G / H / A,
#                    ai quản lý lớp nào, hook nhắc + chặn (SessionStart cả khi compact, UserPromptSubmit, chặn ghi ngoài dự án, chặn commit đỏ)
#                    — Andy: "AI hay quên… cần remind… xem lại 5 layer ở đâu và improve cho hiệu quả".
# v1.3  2026-10-10  §11 mở / đóng phiên không ngắt quãng (WORKING_ON, lưu theo hạng mục) — Andy: "quy trình khởi động hàng phiên,
#                    lưu những gì mà phiên sau có thể tiếp tục, không ngắt quãng dự án".
# v1.2  2026-10-10  Tách hồ sơ thành từng loại có mã riêng (phiên, ngày, thí nghiệm, báo cáo, quyết định, họp, gửi ngoài);
#                    quy tắc mã phiên bản; sổ đổi tên (tên cũ → tên mới); chỉ mục hồ sơ tự sinh — Andy: "đặc biệt là lưu trữ hồ sơ,
#                    tên mới tên cũ, báo cáo hàng ngày, báo cáo phiên, báo cáo thí nghiệm, mã số các phiên bản".
# v1.1  2026-10-10  §6 bảng đăng ký mọi đường dẫn (ý nghĩa · liên kết · ai cập nhật) — Andy: "file / folder nào giữ lại đều có ý nghĩa,
#                    có link và được cập nhật"; kiểm tệp mồ côi; bỏ thư viện template.
# v1.0  2026-10-10  Bản đầu — Andy: "bộ ISO tinh gọn, đủ dùng, chặt chẽ nhưng nhẹ". Gom từ CAL (5 lớp, vòng đời GOV-001 §5.2b, đặt tên
#                    GOV-002) + khuôn Euka. Chuẩn chỉ dùng làm khung, không xin chứng nhận.
# Trạng thái: v2.1 DRAFT — chờ Andy duyệt lại (PA-008); bản v1.10 APPROVED (Andy 2026-10-10, PA-001) còn trong git. NGUỒN DUY NHẤT cho "làm thế nào, ghi ở đâu, đặt tên gì, ai chịu trách nhiệm".
# ============================================================================

## 1. BỘ TÀI LIỆU NỀN (chỉ chừng này — thêm loại mới phải sửa sổ tay này trước)
| Tài liệu | Trả lời | Ai sửa | Ai duyệt |
|---|---|---|---|
| [SRS.md](SRS.md) | **Làm CÁI GÌ, vì sao** — vấn đề, mục tiêu BO, yêu cầu SRS-…, truy vết (cột FID + Trạng thái), ràng buộc, rủi ro | Claude | Andy |
| [SOFTWARE_ARCHITECTURE.md](SOFTWARE_ARCHITECTURE.md) | **Làm THẾ NÀO** — tầng, lưu đồ, luật tuyệt đối, code ở đâu, thiết kế theo tầng | Claude | Andy |
| `AIMS_MANUAL.md` (file này) | **Làm việc ra sao** — vai trò, trình tự, hồ sơ, đặt tên, phiên bản, lưu trữ, kiểm soát AI | Claude | Andy |
| [PROJECT_STATUS.md](../../PROJECT_STATUS.md) | **Đang ở đâu** — trạng thái, việc mở, quyết định, sai sót (CA), lịch sử | Claude | Andy xem đầu / cuối phiên |
| [CHANGELOG.md](../../CHANGELOG.md) | Thay đổi nào, khi nào, mã gì | Claude | — |
| `CLAUDE.md` | Con trỏ cho Claude đọc mỗi phiên (không chứa quy định riêng) | Claude | — |

## 2. VAI TRÒ
| Vai trò | Ai | Quyền / trách nhiệm |
|---|---|---|
| Chủ dự án | **Andy Phan** | Quyết định cuối: phạm vi, yêu cầu, tiêu chí, chuẩn đánh giá; duyệt SRS / FID / quyết định; cho phép commit / push / xoá / gửi ngoài |
| Lead developer + cố vấn | **Claude** | Viết tài liệu, code, test, đo; ghi hồ sơ; chủ động cảnh báo (ADVISORY); không tự quyết thay Andy |
| Tư vấn | GPT / Grok / Copilot… | Chỉ ý kiến; đồng ý với nhau ≠ kiểm chứng |
| Bên giao đề / trưởng dự án | James | Đề bài (3 slide 09/10 trong `docs/records/source/`), dữ liệu, trả lời câu hỏi mở; không quyết kỹ thuật |

## 3. TRÌNH TỰ LÀM VIỆC (bắt buộc, kể cả việc nhỏ có đụng code / số đo)
```
① GHI VIỆC      → PROJECT_STATUS "VIỆC MỞ" (PA / CT / TP) + Jira
② CÓ YÊU CẦU?   → truy về ≥ 1 dòng SRS-…, mà dòng đó truy về một tệp trong docs/records/source/; chưa có → thêm vào SRS (DRAFT) → Andy duyệt
③ ĐẶC TẢ        → tính năng / code: LVL-FID → Andy APPROVE (+ thiết kế vào SOFTWARE_ARCHITECTURE §5)
                   phép đo / thí nghiệm: thư mục experiments/LVL-EXP-…/README.md mục 1–2 (kế hoạch + tiêu chí chốt TRƯỚC) → Andy APPROVE
④ LÀM           → code ở LVL: src/ + tests (viết mới, theo FID APPROVED)
⑤ KIỂM          → test xanh + check_docs sạch; phép đo → chạy bằng `scripts/run_exp.py` (tự ghi RUN_INFO), số V0
⑥ GHI KẾT QUẢ   → README thí nghiệm mục 4–6 (kết luận ĐẠT / KHÔNG ĐẠT theo tiêu chí ③) → Status DONE; SRS cột FID + Trạng thái; FID → DONE
⑦ ĐÓNG          → CHANGELOG → Andy confirm → commit `<loại>(LVL): … [mã]` → PROJECT_STATUS → cuối phiên LVL-SES, cuối ngày LVL-DAY
```
Không làm ④ khi ③ chưa APPROVE. Sửa tài liệu / chính tả thuần → bỏ ②③. Bước nào fail → dừng, ghi PROJECT_STATUS, báo Andy.

## 4. HỆ THỐNG HỒ SƠ — loại nào, ghi gì, khi nào, ở đâu
| Loại hồ sơ | Mã / tên tệp | Khi nào viết | Nội dung tối thiểu | Ở đâu |
|---|---|---|---|---|
| **Báo cáo phiên** | `LVL-SES-YYYYMMDD-NN.md` (NN = phiên thứ mấy trong ngày) | **cuối mỗi phiên** (`end`) | 1 Tóm tắt (đầu → cuối) · 2 Đã làm (tệp tạo / sửa, lệnh chạy, test) · 3 Quyết định · 4 Việc tiếp · 5 Rủi ro / mang sang | `docs/records/sessions/YYYY-MM/` |
| **Báo cáo hằng ngày** | `LVL-DAY-YYYYMMDD.md` | **cuối ngày làm việc** (phiên cuối ngày) | các phiên trong ngày (link LVL-SES) · việc xong / chưa xong · số đo mới (link LVL-EXP) · kế hoạch ngày mai · cần Andy quyết | `docs/records/daily/YYYY-MM/` |
| **Đặc tả tính năng / code** | `LVL-FID-NNN_YYYYMMDD_TEN.md` | trước khi làm | mẫu `docs/features/FID_TEMPLATE.md` | `docs/features/` |
| **Thí nghiệm / đánh giá** — kế hoạch + báo cáo của **TỪNG** thí nghiệm (kết quả + chỉ tiêu + hình + Word, **một thư mục**; Andy #442) | thư mục `LVL-EXP-NNN_YYYYMMDD_TEN/` (README.md · config.yaml · RUN_INFO.json · results/ · figs/ · report_vX.Y.docx) | **mở thư mục trước khi chạy** (kế hoạch), điền kết quả khi xong | mẫu `experiments/EXP_TEMPLATE.md` (§13.1) | `experiments/` (trong git); phần nặng `runs/LVL-EXP-NNN/` ngoài git |
| **Báo cáo dự án / họp / tổng hợp** | thư mục `LVL-RPT-NNN_YYYYMMDD_TEN/` (README.md + figs/ + `_vX.Y.docx`) | báo cáo **họp**, báo cáo **dự án**, tổng hợp **≥ 2** thí nghiệm, gửi James (Andy #442 / #443). **Không** làm RPT cho một thí nghiệm đơn lẻ, **không** để báo cáo họp trong thư mục EXP | tóm tắt cho người đọc đó; số trích từ LVL-EXP (link); **báo cáo họp hằng tuần (deck + Word EN) theo §15** | `docs/records/reports/` |
| **Quyết định lớn** | `LVL-DEC-NNN_YYYYMMDD_TEN.md` | khi Andy chốt điều đổi phạm vi / kiến trúc / chuẩn | bối cảnh · phương án · quyết định · ai, ngày · hệ quả | `docs/records/decisions/` |
| **Tư vấn kiểm chéo** (AI khác / dev) | `LVL-CONS-NNN_YYYYMMDD_TEN.md` + thư mục nguyên văn `LVL-CONS-NNN/` | khi cần ý kiến ngoài cho quyết định khó (§12) | mẫu `consultations/CONS_TEMPLATE.md`: 1 Câu hỏi · 2 Bảng đối chiếu · 3 Kết luận + việc · 4 Không nhận vì sao | `docs/records/consultations/` |
| **Thẻ dataset** | `LVL-DS-NNN_YYYYMMDD_TEN.md` | khi đưa một bộ dữ liệu vào dự án | mẫu `datasets/DS_TEMPLATE.md`: nguồn · licence · số ảnh / nhãn · sha256 · đường dẫn trong `data/` · dùng cho | `docs/records/datasets/` (dữ liệu ở `data/raw/<tên>/`, ngoài git) |
| **Tài liệu tham khảo** (ngoài, học, Claude giải thích) | `LVL-REF-NNN_YYYYMMDD_TEN.md` (+ thư mục tệp gốc `LVL-REF-NNN/`) | khi Andy `lưu tham khảo` / xử lý inbox | mẫu `references/REF_TEMPLATE.md`: nguồn · ngày · độ tin cậy V1/V2/V3 · thẻ chủ đề · tóm tắt · dùng cho · nội dung | `docs/records/references/` |
| **Biên bản họp** | `LVL-MOM-YYYYMMDD-NN.md` | sau họp (James…) | người dự · nội dung · quyết định · việc (PA / CT / TP) | `docs/records/meetings/` |
| **Bản đã gửi ra ngoài** | thư mục `YYYYMMDD_<MÃ>/` (bản chép y nguyên) | **cùng lượt** Andy báo đã gửi | tệp đã gửi + 1 dòng ở `docs/records/sent/SENT_LOG.md` (ngày, gửi ai, mã, version) | `docs/records/sent/` — **không bao giờ sửa** |
| Việc / câu hỏi / sai sót / quyết định nhỏ | PA / CT / TP / CA-NNN | ngay khi phát sinh | — | `PROJECT_STATUS.md` |
| Thay đổi tệp | dòng CHANGELOG | mỗi thay đổi | ngày · việc · mã | `CHANGELOG.md` |
| Đổi tên / chuyển chỗ tệp | dòng NAME_MAP | **cùng commit** với lần đổi tên | tên cũ → tên mới · ngày · lý do · commit | `docs/records/NAME_MAP.md` |
**Báo cáo phiên / ngày — chuẩn "sống + bất biến"** (Andy 2026-10-10): trạng thái HIỆN TẠI là tài liệu sống, sửa đè (`PROJECT_STATUS.md`); hồ sơ TỪNG PHIÊN / TỪNG NGÀY là bất biến, mỗi phiên một tệp, không sửa (ISO 9001 §7.5.3), gom theo loại rồi **theo tháng** (`sessions/2026-10/`, `daily/2026-10/`); tệp sống chỉ trỏ link tới tệp bất biến, không chép lại.
**Số thứ tự NNN:** mỗi loại một dãy riêng, tăng dần, không dùng lại số đã cấp (kể cả khi tệp bị bỏ). Tra số kế tiếp ở [INDEX.md](../records/INDEX.md).

## 5. ĐẶT TÊN, MÃ PHIÊN BẢN, TÊN CŨ / TÊN MỚI
**Tên tệp:** chữ HOA không dấu cho phần TEN, nối `_`, không dấu cách; ngày `YYYYMMDD` = ngày tạo (không đổi khi sửa). Nguồn đầu vào giữ tên gốc.
**Header bắt buộc** (FID, EXP, RPT, DEC — dòng 2 và 3):
```
ID: LVL-<LOẠI>-NNN | Version: vX.Y | Status: DRAFT / APPROVED / DONE / SUPERSEDED | Date: YYYY-MM-DD
Truy vết: SRS-… [, SRS-…]   (EXP thêm: FID LVL-FID-NNN)
```
SES / DAY / MOM: dòng 2 `ID: LVL-SES-YYYYMMDD-NN | Date: YYYY-MM-DD` (không cần Truy vết).
**Mã phiên bản `vX.Y`:**
| Tình huống | Version | Status |
|---|---|---|
| Bản nháp đầu | v0.1 | DRAFT |
| Sửa nháp (chưa duyệt) | v0.2, v0.3… | DRAFT |
| Andy duyệt | **v1.0** | APPROVED |
| Sửa nhỏ sau duyệt (chữ, làm rõ, không đổi nội dung quyết định) | v1.1, v1.2… | APPROVED (ghi dòng lịch sử) |
| Đổi nội dung đã duyệt (yêu cầu, tiêu chí, quyết định) | v2.0 | DRAFT → Andy duyệt lại |
| Hết hiệu lực | giữ số cuối | SUPERSEDED — thay bằng `<mã>` |
Mỗi lần đổi version: thêm dòng lịch sử (version · ngày · thay đổi). Bản Word / PDF xuất ra mang đúng version: `<tên>_vX.Y.docx`; bản đã gửi đi là bản đóng băng trong `sent/`.
**Tên cũ / tên mới:** đổi tên hoặc chuyển chỗ tệp → dùng `git mv` + **một dòng trong [NAME_MAP.md](../records/NAME_MAP.md)** cùng commit + sửa mọi liên kết trỏ tới tên cũ (check_docs bắt liên kết hỏng). Mã tài liệu (ID) **không bao giờ đổi** khi đổi tên tệp.
**Mã trong văn bản:** BO-NN · SRS-<TẦNG>-NNN (tầng theo SRS: CS / ST1 / ST2 / P1) · ADD-NN (đề xuất ngoài slide) · ô slide SL1-1… · Q-n trong LVL-CONS · ACC-NN · OPN-NN · R-NN · CA-NNN · PA / CT / TP-NNN.
**Commit:** `<feat|fix|docs|test|chore>(LVL): <mô tả> [<mã>, LVL-NN]` — `LVL-NN` = issue Jira của việc (§14 J8: Jira tự gắn commit vào issue); việc không có issue → chỉ `[<mã>]`. **Cấm:** tên "master / final / synthesis / new / copy".

## 6. LƯU TRỮ — BẢNG ĐĂNG KÝ MỌI ĐƯỜNG DẪN (không có ở đây = thừa → xoá hoặc đăng ký)
Andy 2026-10-10: *"folder hay file nào giữ lại đều có ý nghĩa và có link và có được tương tác cập nhật"*. `check_docs.py` báo tệp không thuộc dòng nào.

| Đường dẫn | Ý nghĩa | Liên kết từ | Ai cập nhật · khi nào |
|---|---|---|---|
| `CLAUDE.md` | con trỏ Claude đọc mỗi phiên | tự nạp | Claude · khi bộ tài liệu đổi |
| `README.md` | lối vào: cái gì ở đâu | — (trang đầu) | Claude · khi bộ tài liệu đổi |
| `PROJECT_STATUS.md` | trạng thái, việc mở, quyết định, sai sót, lịch sử | CLAUDE.md, README, start / end | Claude · đầu / cuối phiên, sau mỗi hạng mục |
| `CHANGELOG.md` | nhật ký thay đổi có mã | README, §4 | Claude · mỗi thay đổi |
| `.gitignore` | giữ `data/ models/ runs/ _inbox/` ngoài git | §6 | Claude · khi thêm loại dữ liệu |
| `.gitattributes` | tệp chữ lưu LF trên mọi máy (desktop / laptop) | §11c | Claude · khi thêm loại tệp nhị phân |
| `requirements.txt` | thư viện chạy test (`pytest`) | §9 | Claude · khi thêm thư viện |
| `.claude/commands/` (`start`, `note`, `end`) | quy trình mở / ghi nhanh / đóng phiên | CLAUDE.md, §3 | Claude · khi §3 / §4 đổi |
| `docs/iso/SRS.md` · `SOFTWARE_ARCHITECTURE.md` · `AIMS_MANUAL.md` | tài liệu nền (§1) | README, CLAUDE.md | Claude sửa, Andy duyệt |
| `docs/iso/fig/` *(chưa có)* | lưu đồ, hình kiến trúc | SOFTWARE_ARCHITECTURE (từng hình) | Claude · khi kiến trúc đổi |
| `docs/features/` | FID + `FID_TEMPLATE.md` | SRS §3 cột FID, §3 bước ③ | Claude · đến DONE rồi đóng băng |
| `docs/records/sessions/` (thư mục tháng `YYYY-MM/`) | báo cáo phiên LVL-SES, bất biến | INDEX, LVL-DAY | Claude · cuối mỗi phiên |
| `docs/records/daily/` (thư mục tháng `YYYY-MM/`) | báo cáo ngày LVL-DAY, bất biến | INDEX, PROJECT_STATUS | Claude · cuối ngày |
| `experiments/` (+ `EXP_TEMPLATE.md`, thư mục `LVL-EXP-…/`) | thí nghiệm, mỗi mã một thư mục (§13.1) | SRS cột Trạng thái, INDEX "sổ kết quả" | Claude · mở khi lập kế hoạch, đóng băng khi DONE |
| `docs/records/datasets/` (+ `DS_TEMPLATE.md`) | thẻ dataset | INDEX, FID / EXP dùng dữ liệu | Claude · khi đưa dữ liệu vào |
| `docs/records/references/` (+ `REF_TEMPLATE.md`, thư mục `LVL-REF-…/`) | tài liệu tham khảo | INDEX (thẻ chủ đề) | Claude · khi Andy `lưu tham khảo` / xử lý inbox |
| `docs/records/reports/` (thư mục `LVL-RPT-…/`) · `decisions/` · `meetings/` | LVL-RPT · LVL-DEC · LVL-MOM | INDEX, PROJECT_STATUS | Claude · khi phát sinh |
| `docs/records/sent/` (+ `SENT_LOG.md`) | bản đã gửi ra ngoài, đóng băng | INDEX, LVL-RPT | Claude · cùng lượt Andy báo đã gửi; không sửa |
| `docs/records/consultations/` (+ `CONS_TEMPLATE.md`, **`CONS_CONTEXT_LINEVUE.md`** = bối cảnh dự án dán một lần đầu mỗi phiên tư vấn, dùng lại cho mọi AI — Andy #1886, thư mục nguyên văn `LVL-CONS-NNN/`) | tư vấn kiểm chéo §12 | INDEX, ý được nhận ghi mã CONS ở SRS / FID / DEC | Claude · mỗi lượt tư vấn; nguyên văn không sửa |
| `docs/records/source/` | **nguồn đầu vào duy nhất** — 3 slide James 09/10, mô tả Andy (tham khảo), lời Andy nguyên văn; mọi yêu cầu / thiết kế chỉ dựa vào đây (Andy 2026-10-11) | [COPY_MANIFEST.md](../records/COPY_MANIFEST.md) (từng tệp + sha256) | không sửa; thêm nguồn → thêm dòng COPY_MANIFEST |
| `docs/records/Andy_Note/` | ghi chú tay của Andy | §6 | Andy |
| `docs/records/COPY_MANIFEST.md` | danh sách nguồn đầu vào + sha256 | SRS phần đầu, README | Claude · khi chép thêm |
| `docs/records/NAME_MAP.md` | sổ tên cũ → tên mới | §5, README | Claude · cùng commit mỗi lần đổi tên |
| `docs/records/INDEX.md` | chỉ mục mọi hồ sơ có mã (tự sinh) | README, §4 | `python scripts/check_docs.py --index` · mỗi khi thêm / sửa hồ sơ |
| `scripts/run_exp.py` · `tests/test_run_exp.py` | chạy thí nghiệm + tự ghi RUN_INFO (§13.1) + test | §13.1 | Claude · khi quy định chạy đổi |
| `scripts/check_docs.py` · `tests/test_check_docs.py` | kiểm quy định bằng code + test của nó | §9 | Claude · khi quy định đổi |
| `scripts/progress.py` · `configs/pipeline_map.yaml` · `tests/test_progress.py` | **theo dõi tiến độ (QĐ 57):** bản đồ bước pipeline → FID / EXP (`pipeline_map.yaml`, sửa tay phần trạng thái + ghi chú) → script đọc README EXP / FID, **sinh** khối tự động LVL-RPT-018 + `pipeline.html`; `--check` + test đỏ khi lệch; artifact chỉ khi Andy yêu cầu (#957) | QĐ 57 · LVL-RPT-018 | Claude · **bắt buộc mỗi `end`** (#957) + khi EXP DONE / FID đổi trạng thái |
| `tests/test_lvl_linevue_source.py` | kiểm `src/lvl/linevue_source.py` (FID-019 D9 bước 2): nguồn nháp LineVue với detector / namer / masker giả — quy về ảnh gốc · luật cả dải + ghi bản thô (`raw_out`) · lớp top-1 chưa ở chế độ nháp → `_region` + `needs_review` + `ten_goi_y` (H24) · thiếu khung cáp → `needs_s0` · tất định · `stage1.prepare_drafts` giữ gợi ý tên | FID-019 §2 (2) · §3.4 | Claude · khi sửa nguồn nháp |
| `tests/test_lvl_stage2_rfdetr_tile.py` | kiểm `src/lvl/stage2_rfdetr_tile.py` (D9 bước 3): **checkpoint cuối, không bao giờ `best`** (chỉ còn best → lỗi) · dữ liệu ô + mẫu âm + R0 một lớp · adapter chạy với `rfdetr` giả (không GPU) | FID-019 §3.4 `train` · CT-080 | Claude · khi sửa adapter |
| `tests/test_lvl_promotion.py` | kiểm `src/lvl/promotion.py` (D9 bước 4 + 9): khối `stage2` của `linevue.project.yaml` (cổng · `min_gain` 0 · `max_reads` 3 · khối 120) + từ chối giá trị sai · sổ ứng viên: một lần đọc = một quyết định, không đọc lại, `MAX_READS_REACHED` một lần, ứng viên sau = shadow · classifier khoá tới khi `KEPT` · rollback trả model trước, giữ lịch sử · ba trạng thái + `NOT_VALIDATED_FOR_CLASS` | FID-019 §3.4 / §3.5b · QĐ 149 / 150 | Claude · khi sửa luật giữ model LineVue |
| `tests/test_lvl_batch_select.py` | kiểm `src/lvl/batch_select.py` (D9 bước 5): lô phân tầng video (video ít ảnh train trước) · targeted chỉ từ vòng 2, ≤ 30 %, trong pool · 8 canary · lô dự phòng · sổ vai trò (`canary_round` / `canary_measured` / `negative`) · assertion trước train (EXP-059 §2.2) | FID-019 §3.4 `batch` · EXP-059 v1.0 | Claude · khi sửa chọn lô |
| `tests/test_lvl_provenance_monitor.py` | kiểm `src/lvl/provenance.py` (D9 bước 7: trường bắt buộc theo loại, `source` ∈ {`stage2_kept`, `o5A`}, N3 bị chặn) + `src/lvl/monitor.py` (D9 bước 6: safety trigger tức thời · drift nhiều lô theo ngưỡng `stage2.monitor`, nhãn `uncalibrated`) | FID-019 §3.6 / §3.7 · EXP-060 §2.4 | Claude · khi sửa provenance / giám sát |
| `tests/test_lvl_pipeline_linevue.py` | **test tích hợp D9 bước 8** (FID-019 §4 (i) / §5, dữ liệu giả, không GPU / CVAT): trọn `Pipeline` LineVue `select` (sổ vai trò + canary) → `draft` (`LineVueDraftSource` giả + kiểm provenance) → `push` (thuộc tính `ten_goi_y` / `needs_review` / `nguon`, lớp chưa bật → `chua_ho_tro`, canary vẽ mù không nháp) → `pull` (round-trip top-3 / OBB) → `monitor` → `enough` → `train` → `register` → `keep` qua sổ ứng viên ra đủ KEPT / REJECTED / INCONCLUSIVE → `MAX_READS_REACHED` + shadow (không đẩy CVAT) → luật dừng `stop` → `rollback` giữ nhãn người · khôi phục lỗi: push một phần · pull mất kết nối · sửa CVAT sau pull · keep bị ngắt | FID-019 §3.4 / §4 (i) · CONS-046 GPT r2 P0-4 | Claude · khi sửa tích hợp pipeline LineVue |
| `tests/test_lvl_linevue_models.py` | kiểm `src/lvl/linevue_models.py` (D9 bước 9, không GPU): bank ảnh mẫu khoá sha (sửa → từ chối) · `AnchorNamer` knn / logistic cùng phép tính EXP-053 `naming` (top-3 giảm dần) · `Sam3Masker` mask rỗng → không mask · chuỗi namer → `LineVueDraftSource` → `prepare_drafts` → `cvat_shapes` · `build` từ chối checkpoint `*best*` | FID-019 §2 (2) · §3.4 `draft` · QĐ 152 / 154 | Claude · khi sửa thành phần model nguồn nháp |
| `scripts/linevue_namer_bank.py` | dựng bank ảnh mẫu cho namer pipeline **từ kết quả EXP-052 đã khoá** (anchors + vector E-crop0 + `selection.json`; CPU, không tính lại) → `projects/linevue/models/namer/bank_exp052_v1.{npz,json}` (ngoài git); có rồi → dừng | FID-019 D9 bước 9 · QĐ 154 | Claude · khi đổi bộ ảnh mẫu (tên v2) |
| `scripts/linevue_pool_tiers.py` | **bảng tầng kho Stage 1** (QĐ 157 (e), CA-070): train_fit → chưa người xét → không nằm task / bộ nào → không sổ mục đích → bỏ video VALID → có khung cáp; mỗi tầng số ảnh + số loại + thư mục khách → `projects/linevue/data/stage1_pool_tiers.json` — **mẫu số chung** cho mọi báo cáo về kho lô D4 / D5 | QĐ 157 · FID-019 §3.2 | Claude · trước mỗi lần chọn lô / khi kho đổi |
| `scripts/linevue_d9_smoke.py` | **chạy thử GPU** nguồn nháp LineVue thật (R1-tile `last.ckpt` → ô dải cáp → tên ảnh mẫu → SAM 3 M0 → `prepare_drafts` + `cvat_shapes`) trên N ảnh train_fit chưa vẽ ngoài VALID; **không** đẩy CVAT, **không** ghi trạng thái dự án, không chấm điểm → `runs/D9_smoke/<giờ>/` (giây / ảnh, VRAM, provenance) | FID-019 §4 (vi) · D9 bước 9 | Claude · khi đổi thành phần model |
| `scripts/gom_dataset_ngoai.py` | **gom dataset ngoài về LVL** (QĐ 163): sao chép (giữ nguồn) 5 bộ → `data/raw/<tên>/` ngoài git; zip giải nén **an toàn** (chặn đường dẫn tuyệt đối / `..`), chỉ lấy ảnh / nhãn / README / PDF, bỏ `.py` / `.ipynb` / `.cache`; ghi `COPY_MANIFEST.json` (kích thước từng tệp + sha256 nhãn + zip) rồi kiểm lại; đích đã có → bỏ qua (không ghi đè); `--dry-run` | LVL-DS-003…007 · RPT-036 §10.6–§10.7 | Claude · khi thêm / bớt bộ |
| `tests/test_lvl_rfdetr_tiles.py` | kiểm `src/lvl/rfdetr_tiles.py` (FID-019 v1.1 D9 bước 1): `square_tiles` / `boxes_in_tile` / `nms_keep` cho **kết quả y hệt** bản EXP-056 (200 khung ngẫu nhiên) · luật "box cả dải" (cạnh ngắn ≥ 0,8 bề rộng dải — RPT-032 §6.6) tách giữ / bỏ, không xoá bản thô · `tile_predict` quy về ảnh gốc + NMS + top K (det giả, không GPU) | FID-019 §2 (3) · FID-018 §3.5.2 | Claude · khi sửa hàm ô dải cáp |
| `tests/test_linevue_split_v2.py` | kiểm `scripts/linevue_split_v2.py` trên manifest giả (không ảnh): gộp cluster thành khối · hai tập không chung khối / ảnh · 4 / 4 khối anomaly · I-gold ≥ 15 khối / ≥ 30 ảnh · bàn giao 25 / 25 · 10 ảnh mù 5 / 5 + 5 chấm lại ngoài ảnh mù · tất định theo seed · không khả thi → `SPLIT_INFEASIBLE` (không nới luật) | FID-019 §3.2b · QĐ 149 | Claude · khi sửa script chia |
| `tests/test_fid017_trace.py` | **truy vết ý tư vấn → FID-017** (Andy #1440 "không được để sót"): mọi mã trong bảng CONS-039 / CONS-040 / RPT-023 §7 phải có dòng ở FID-017 §6b; đỏ khi thiếu | FID-017 §6b | Claude · khi thêm dòng vào bảng CONS-039 / 040 |
| `scripts/session_digest.py` · `scripts/hook_guard.py` · `tests/test_hooks.py` | nhắc (thẻ §8.1, trạng thái) + chặn (ghi ngoài dự án, commit đỏ) + test | §8.4 | Claude · khi §8 / §11 đổi |
| `scripts/cvat_roundtrip.py` | FID-006 bước 1 / T4: kiểm CVAT nhập / xuất lại trên ảnh tổng hợp (org `linevue`), kết quả `projects/_cvat_test/` ngoài git | FID-006 §5 | Claude · khi định dạng CVAT đổi |
| `scripts/fid018_gt3_task.py` | FID-018 v1.0 §3.0 S4: `push` task CVAT D1 + D2 trên GT3 (ảnh gốc + 132 box v1.1, lớp ontology LineVue v1.0, không nháp) · `pull --confirm` → `gt3_v1_2.json` + `gt3_changes.csv` (ngoài git, `projects/linevue/data/labels/`) + kiểm hình học box cũ | FID-018 §3.0 | Claude · khi Andy làm xong task D1 + D2 |
| `scripts/fid018_m0_task.py` | FID-018 §3.1 D4: `select` 60 ảnh lớp hiếm từ dấu Andy (`m0_candidates/andy_marks.json`, QĐ 123) · `push` 2 task CVAT vẽ tay · `pull --confirm` → `projects/linevue/data/labels/m0_rare_labels.json` (ngoài git) | FID-018 §3.1 · QĐ 123 | Claude · khi Andy vẽ xong task 41 / 42 |
| `scripts/fid018_ra54_task.py` | FID-018 v1.4 §3.4.5 3b (CONS-044 r2-6): `push` CVAT task 44 rà 53 ảnh mẫu cũ (s1b002 + task 39, ảnh gốc + 220 box cũ, không nháp, tag `da_ra_het`) · `pull --confirm` → `projects/linevue/data/labels/ra54_v1_5.json` + `ra54_changes.csv` (ngoài git), kiểm box cũ không đổi | FID-018 v1.4 · CONS-044 · Andy #1830 | Claude · khi Andy rà xong task 44 |
| `scripts/linevue_igold_task.py` | FID-019 v1.1 §3.2b E1 / §3.3 bước 3: `push` task CVAT **I-gold vẽ mù** (30 ảnh `igold_v1.json`, kiểm sha khoá + vai trò `test`; không nháp / không box; label `vet` lớp v1.5 + `sure` / `unsure`; tag `da_ve_het`; thứ tự khung xáo theo seed) → `runs/LVL-FID-019/igold_cvat_task.json` · `pull --confirm` → `projects/linevue/data/labels/igold_v1_labels.json` (khoá không ghi đè) + số vết / số khối có vết theo lớp | FID-019 · EXP-059 · QĐ 151 | Claude · `push` một lần (task 45, 26/10) · `pull` khi Andy vẽ xong |
| `scripts/linevue_split_v2.py` | FID-019 v1.0 §3.2b E1 (QĐ 149 / 150 / 151): chia `inspection_14` (vai trò `test`) **theo khối** (cluster liền kề < 120 khung) → `projects/linevue/data/splits/igold_v1.json` (I-gold ≥ 15 khối / ≥ 30 ảnh) + `projects/linevue/handover/handover50_v2.json` (bàn giao 50 ảnh 25 / 25, đánh dấu 10 ảnh `blind_first` + 5 ảnh `recheck`) — chỉ đọc manifest, không mở ảnh; không khả thi → `SPLIT_INFEASIBLE` (exit 2); **khoá không ghi đè**; `dry` / `build` | FID-019 · EXP-059 / 060 · CONS-046 / 047 | Claude · một lần (khoá 26/10) |
| `scripts/valid_selection.py` | FID-018 v1.4 §3.4.2 (1) (QĐ 142–144): `build` manifest VALID_SELECTION chung EXP-054 / 055 / 056 — chỉ ảnh `annotation_complete`, **tách theo video**, ràng buộc ghi trước + seed, kiểm GT3 / gần trùng dHash → `projects/linevue/data/splits/valid_selection_v1.json` (ngoài git, **khoá không ghi đè**) · `show` · `extend` (sau task 44: ảnh mới vào train nếu khác video VALID) | FID-018 v1.4 · CONS-044 P0-02 · QĐ 144 | Claude · một lần (khoá) · `extend` sau task 44 |
| `scripts/linevue_m0_candidates.py` | FID-018 §3.1 D4 / lô M0: lọc ảnh `train_fit` (hoặc `--role train_dev`, `--all` cho lớp rất hiếm) **chưa người xét** (không có trong sổ mục đích QĐ 118), 1 ảnh / cụm khung, seed cố định, **không dùng model chọn** → tấm dải cáp đánh số + `candidates.csv` (ngoài git, `projects/linevue/data/m0_candidates/`) để Andy chọn ảnh lớp hiếm | FID-018 §3.1 | Claude · khi cần lô ứng viên mới |
| `scripts/linevue_handover50.py` | QĐ 65 (SRS-P1-001): chọn **mù** 50 ảnh LineVue làm **test bàn giao** từ phần khoá `test` v4 (25 good / 25 anomaly, mỗi đơn vị tối đa 1 ảnh trước, seed 20261019) — chỉ đọc manifest, không mở ảnh, không chạy model; ghi `projects/linevue/handover/handover50_v1.json` ngoài git, không ghi đè | QĐ 65 · FID-011 | Claude · chạy một lần |
| `scripts/pipeline_hydro_args.py` | FID-008 §3.8 pilot Hydro (Q1 = A): sinh tệp tham số JSON cho `python -m lvl.pipeline hydro_sim <bước>` — khung DEV20 (TRAIN v3) + sha256 tệp ảnh + vai trò / đơn vị split v3 + hash gold mọi lớp (chặn) + dự đoán lưu EXP-008; chỉ đọc, ghi `runs/pipeline_hydro/` ngoài git | FID-008 v1.0 | Claude · khi đổi lô pilot |
| `scripts/fetch_rfdetr_weights.py` | FID-007 bước 0 (cổng 2, Andy #352): tải checkpoint RF-DETR NANO (box + Seg) theo URL / md5 của `rfdetr` đã cài, ghi sha256 + LICENSE + `fetch_record.json` vào `projects/<id>/models/pretrain/` ngoài git | FID-007 §3.2 · LVL-EXP-007 | Claude · khi đổi checkpoint / bản `rfdetr` |
| `scripts/linevue_contact_sheets.py` | ảnh ghép 2 nhóm phụ LineVue (`old_defect_folder` 39, `old_video` 200) cho người xem → `figs/` của LVL-RPT-012 (Andy #531 / #532) | FID-011 S0-A · RPT-012 §2.2 | Claude · khi đổi nhóm ảnh |
| `scripts/linevue_manifest.py` · `src/lvl/manifest.py` · `configs/projects/linevue.project.yaml` · `tests/test_lvl_manifest.py` | S0-A LineVue: manifest (sha256, dHash, lượt, khung) + nhóm ứng viên + phép chia v1 bằng `Splitter` FID-009 → `projects/linevue/` (ngoài git); không chạy lại khi `split/v1/events.jsonl` đã có | FID-011 S0-A · LVL-DS-002 | Claude · khi đổi luật nhóm / split_version |
| `scripts/linevue_s0a_check.py` | kiểm thêm S0-A: bộ ảnh trùng tuyệt đối + cặp dHash gần trùng theo cặp tập | FID-011 S0-A · LVL-DS-002 | Claude |
| `scripts/linevue_frame_quality.py` | khung chồng lấp (khoảng cách khung + dHash giữa khung kề) + khung trống / tối / mờ trên bộ sạch LineVue → `projects/linevue/frame_quality.csv` + 2 ảnh ghép figs RPT-014 (Andy #602) | LVL-RPT-014 §1.4 | Claude |
| `scripts/linevue_cable_mask.py` | bộ LineVue **chỉ dây cáp** → `data/clean/LineVue_v1_cable/{crop, bgfill, mask}/` (ngoài git): Qwen 2B box "the cable" → SAM 3 mask nới 12 px → crop xoay 90° không nội suy + thay nền xám; PNG không nén mất; nguồn chất lượng cao nhất (PNG gốc cho `old_defect_folder`); `cable_map_*.csv` sha256 + cờ; ảnh ghép kiểm 20 ảnh; không sửa `data/raw` / `LineVue_v1` (Andy #658 / #662) | LVL-EXP-022 · LVL-RPT-015 §7.2 · LVL-DS-002 | Claude |
| `scripts/linevue_split_similarity.py` | kiểm "~12 khung giống hệt" + rò giữa các tập của phép chia LineVue: cỡ nhóm, dHash khung kề trong nhóm, cặp gần giống khác tập, khung kề khác tập (Andy #615); chỉ đọc manifest | LVL-RPT-014 §2.3 | Claude |
| `scripts/linevue_clean.py` | P0' làm sạch LineVue → `data/clean/LineVue_v1/` (ngoài git): bỏ ảnh trùng (giữ 1), PNG → JPEG RGB giữ cỡ, còn lại hardlink; `clean_map.csv`; không sửa `data/raw/` | FID-011 v2.2 · LVL-DS-002 · LVL-RPT-014 | Claude · không sinh lại v1 |
| `scripts/linevue_inventory.py` | kiểm kê từng ảnh LineVue (định dạng thật, mode, cỡ, đọc hỏng, trùng, nguồn, lượt, khung, nhãn, vai trò split v3) → `projects/linevue/inventory.csv` + bảng vấn đề (Andy #573) | FID-011 · LVL-DS-002 | Claude |
| `scripts/linevue_image_meta.py` | in metadata bên trong tệp ảnh LineVue (định dạng thật, mode, EXIF, info) — kiểm ảnh có ghi lượt / khung không (Andy #545) | FID-011 S0-A · LVL-DS-002 | Claude |
| `scripts/linevue_good_suspects.py` · `scripts/linevue_pair_zoom.py` | ảnh `good` nghi có lỗi (khung sát ảnh lỗi cùng lượt / dHash gần ảnh lỗi) → ảnh ghép cặp + phóng to dải cáp, cho người xem → `figs/` RPT-012 (Andy #538) | FID-011 §6 · LVL-DS-002 | Claude |
| `scripts/ct018_dv2_hydro_sim.py` | CT-018 (#298, Andy #385): hydro_sim sang `definition_version` 2 (`type` [box, point]) — gold v2 từ cùng nhãn (kiểm hash = v1) + sổ dv 2 kế thừa E6 #336 qua `e6_record_hydro_sim.run`; `--dry-run` trên bản sao | FID-002 §3.2 · FID-007 v1.3 §3.7b bước 4 | Claude · chạy một lần |
| `scripts/e6_record_hydro_sim.py` | E6 hydro_sim: ghi quyết định "Good enough?" của Andy (DRAFTED → SCORED → `decide.record`) từ kết quả EXP-002 / 003 / 004, có `--dry-run` trên bản sao; ghi vào `projects/hydro_sim/` ngoài git | FID-005 §3.7 · Andy #336 | Claude · khi Andy quyết lại E6 |
| `scripts/hydro_vet_chuan.py` | đo chuẩn vết chuyên gia Hydro quy về bề rộng sợi (bề rộng cáp / sợi px, box theo lớp × cấp, cỡ nhỏ nhất) + 16 hình ví dụ → `projects/linevue/chuan_vet/` (ngoài git); nguồn số LVL-DEC-001 (Andy #1509 / #1510) | LVL-DEC-001 · QĐ 104 | Claude |
| `scripts/hydro_vet_bang_chuan.py` | bảng chuẩn vết LineVue 1 trang cho người vẽ / chấm: luật C1–C8 + 16 ô lớp × cấp (hình Hydro + định nghĩa Table S1 + cỡ box theo sợi) → `projects/linevue/chuan_vet/bang_chuan_vet.png` (ngoài git; Andy #1512) | LVL-DEC-001 | Claude |
| `.claude/settings.json` | cấu hình hook §8.4 + quyền | §8.4 | Claude · Andy duyệt khi đổi |
| `src/` · `tests/test_lvl_score.py` · `test_lvl_split.py` · `test_lvl_project.py` · `test_lvl_store.py` · `test_lvl_gold.py` · `test_lvl_score_mask.py` · `test_lvl_decide.py` · `test_lvl_geometry.py` · `test_lvl_sam3_gate.py` · `test_lvl_cvat_rle.py` · `test_lvl_stage2.py` · `test_lvl_stage2_models.py` · `test_lvl_stage0.py` · `test_lvl_label_audit.py` · `test_lvl_exp033.py` · `test_lvl_score033.py` · `test_linevue_cable_mask_scope.py` · `test_lvl_exp034.py` · `test_lvl_anchors.py` · `test_lvl_class_card.py` · `test_lvl_stage1.py` · `test_lvl_pipeline.py` · `test_lvl_stage2_rfdetr.py` · `test_lvl_data_roles.py` · `test_lvl_prep.py` · `test_lvl_region.py` · `test_lvl_audit.py` · `test_lvl_region_score.py` · `test_lvl_gold_provenance.py` · `test_lvl_qwen_verify.py` · `test_lvl_split_audit.py` · `test_lvl_sam3_mode.py` · `test_lvl_gpt_region.py` · `test_lvl_anomaly_region.py` · `test_lvl_fuse.py` · `test_lvl_stage0_e2e.py` · `test_lvl_round2.py` · `_lvl_world.py` | code của LVL (viết mới): phân tách dữ liệu 3 tầng + cờ `SPLIT_UNVERIFIED` + quyền chạy nguồn `split_audit.py` (FID-017 F0, T0) · nhánh Qwen đổi vai trò `qwen_verify.py` (FID-017 v1.0 F8, T9: ô vuông, xoay 90°, điểm YES / NO, AUROC, luật ba trạng thái) · lệnh nối bước pipeline một người dùng (`pipeline.py` — FID-008 v1.1, P1–P16; v1.2 §3.10 `cancel` + vai trò dữ liệu `data_roles.py`, chuẩn bị ảnh + cổng K5 `prep.py`, nguồn tìm vùng `region.py` + nhãn CVAT `vung_nghi`, kiểm xuyên suốt K9 `audit.py`, hai thước + phễu + cổng GP5 `region_score.py`, gold minh bạch `gold.check_provenance`, P17–P28) · adapter train RF-DETR thật cho `pipeline.train` (`stage2_rfdetr.py` — LVL-EXP-040, QĐ 77) · `src/lvl/` = công cụ đo VLM (LVL-FID-001) + chia dữ liệu (FID-009), dự án / store (FID-002), gold (FID-003), mask + OBB qua segmenter (FID-004), chấm mask + quyết định (FID-005), kết nối CVAT dùng chung trong org `linevue` (FID-006, `cvat_client.py`), Stage 1 lô → nháp → CVAT → kho nhãn đã duyệt → "đủ nhãn?" (`stage1.py` — FID-006 T1–T9), kiểm nhãn / nhóm dự trữ Gold / kiểm quyền theo vai trò (`label_audit.py` — FID-014), gợi ý nhãn lớp bằng ảnh mẫu (`anchors.py` — FID-015), Class Card 2 tầng + bỏ phiếu lỗi vật lý (`class_card.py` — FID-016), Stage 0 LineVue hàm thuần (`stage0.py` — FID-012: toạ độ, điểm ảnh, gom vùng, chỉ số vị trí, cảnh báo mask, baseline P0a) — từ 2026-10-11 — + test của chúng | SOFTWARE_ARCHITECTURE §4b, FID | Claude · theo FID APPROVED |
| `configs/` | cấu hình dự án `project.yaml` (FID-002) — vd `configs/projects/hydro_sim.project.yaml`; dữ liệu + kết quả của dự án ở `projects/<project_id>/` (ngoài git) | FID-002, FID-009 | Claude · Andy duyệt khi đổi `split:` (đổi = `split_version` mới) |
| `data/`, `models/`, `runs/`, `_inbox/` *(ngoài git)* | dữ liệu (`data/raw/<tên>/` + thẻ DS), checkpoint, phần nặng lượt chạy, cửa vào tạm | thẻ DS, RUN_INFO, §13.3 | Claude · khi chạy / xử lý inbox |
- **Sống** (tài liệu nền, PROJECT_STATUS, CHANGELOG, NAME_MAP, INDEX): sửa thẳng, ghi version / lịch sử.
- **Đóng băng** (FID sau DONE, SES, DAY, EXP, DEC, MOM, sent, nguồn): không sửa đè; sửa FID → thêm mục version cuối file; đổi EXP / DEC → bản mới mã mới, bản cũ ghi SUPERSEDED.
- **Không xoá** tài liệu đã duyệt; tệp nháp / thừa xoá khi Andy bảo (còn trong git, ghi NAME_MAP "đã xoá").
- Dữ liệu khách không gộp giữa dự án.

## 7. TRUY VẾT
```
nguồn (`docs/records/source/`: 3 slide James, lời Andy) → SRS §0 ô slide → SRS §1–2 (BO) → SRS §3 (SRS-…) → LVL-FID (Truy vết: SRS-…)
→ code @req SRS-… / test @verifies SRS-… / LVL-EXP (FID + Truy vết) → SRS §3 cột FID + Trạng thái → CHANGELOG → commit [mã]
→ LVL-SES (phiên) → LVL-DAY (ngày)
```
Truy ngược: commit → CHANGELOG → FID / EXP → SRS → ô slide / tệp trong `docs/records/source/`. Tên tệp đổi → NAME_MAP.

## 8. KIỂM SOÁT AI — 5 LỚP, AI QUẢN LÝ, VÀ CƠ CHẾ NHẮC
**Nguồn gốc thiết kế (Andy):** khung 5 lớp kiểm soát AI dùng qua nhiều dự án của Andy, thêm cưỡng chế bằng code (hook).
**Vấn đề cần giải (Andy 2026-10-10):** *"AI hay bị quên và trí nhớ bị suy giảm, cần phải remind nhằm giúp AI làm việc consistent memory và không hallucination."*
→ Không dựa vào việc AI tự nhớ: (a) **thẻ nhắc** tự nạp vào ngữ cảnh đúng lúc dễ quên; (b) **chặn bằng code** việc cấm; (c) trạng thái nằm **trên đĩa** (§11).

### 8.1 THẺ NHẮC (script đọc nguyên văn khối này — sửa ở đây là đổi lời nhắc; không chép ra nơi khác)
<!-- REMIND-CARD-START -->
LVL — 5 LỚP KIỂM SOÁT AI (docs/iso/AIMS_MANUAL.md §8)
L1 OUTPUT: chỉ nói số / nội dung tệp / "đã làm" khi đã đọc hoặc chạy TRONG PHIÊN NÀY; ghi nguồn + mức V0 đã kiểm · V1 nguồn chính · V2 thứ cấp · V3 giả thuyết; không bịa đường dẫn, lệnh, URL, số, ngưỡng; không chắc → nói "chưa kiểm".
L2 VALIDATION: trước khi làm — việc có trong SRS (truy về `docs/records/source/`) và FID đã APPROVED chưa? sau khi làm — kiểm lại bằng cách độc lập (chạy lại / đọc lại). Fail → dừng, báo Andy.
L3 GOVERNANCE: chỉ làm trong D:\LineVue_Label; dự án khác chỉ ĐỌC (**ngoại lệ repo nhóm — QĐ 95:** được ghi CHỈ trong `D:\cv-auto-labeling-tool-26f\research\andy\` + `.gitignore` của repo đó, branch `van/progress_update_r6`, chỉ tài liệu đã qua cổng riêng tư §15.5d; không đụng thư mục người khác / README gốc; commit / push repo nhóm vẫn hỏi Andy (L4)); yêu cầu / thiết kế chỉ dựa vào `docs/records/source/`; không secrets; dữ liệu khách ngoài git, không gộp; GPT chỉ dữ liệu công khai (**ngoại lệ LineVue — QĐ 36:** được gửi AI ngoài + lên GitHub; đưa ảnh vào git vẫn hỏi Andy); tóm tắt ngữ cảnh = CHƯA KIỂM → đọc tệp thật.
L4 HUMAN GATE: HỎI ANDY TRƯỚC commit · push · xoá / di chuyển tệp · gửi ngoài · tải > 1 GB · tiêu tiền · licence · đổi quyết định; câu ngắn hai nghĩa → hỏi lại.
L5 AUDIT: ghi NGAY vào PROJECT_STATUS (WORKING_ON trước mỗi việc, việc mở, quyết định, sai sót CA); cuối phiên `end` (LVL-SES).
HÀNG ĐỢI (§11b): mọi việc Andy giao → ghi ngay 1 dòng; chỉ 1 việc ĐANG LÀM; việc mới chen vào → CHỜ; cuối mỗi câu trả lời 1 dòng "Hàng đợi: …"; cuối phiên việc chưa xong → PA / CT.
<!-- REMIND-CARD-END -->
<!-- REMIND-LINE-START -->
[LVL nhắc] Đọc tệp thật, ghi nguồn V0–V3, không bịa · việc phải có SRS + FID APPROVED · chỉ dựa vào docs/records/source · chỉ làm trong D:\LineVue_Label · hỏi Andy trước commit/xoá/gửi · việc mới → ghi HÀNG ĐỢI trước, 1 việc đang làm, cuối câu trả lời ghi dòng "Hàng đợi" · cập nhật WORKING_ON.
<!-- REMIND-LINE-END -->

### 8.2 QUY TẮC CHI TIẾT (mã để ghi vào CA khi vi phạm)
| Mã | Lớp | Quy tắc |
|---|---|---|
| O01 | L1 | Nêu số / kết quả chạy → đã chạy / đọc trong phiên này; ghi lệnh hoặc tệp nguồn |
| O02 | L1 | Nói về nội dung tệp → đã Read tệp trong phiên này |
| O03 | L1 | Nói "đã commit / push / tạo tệp" → đối chiếu `git log` / `ls` thật |
| O04 | L1 | Công nghệ / licence / pháp lý → đọc nguồn chính; chỉ có tóm tắt → V2 |
| O05 | L1 | Trích ý kiến AI khác → từ tệp gốc lưu nguyên văn; kiểm ai nói |
| O06 | L1 | Ngưỡng, %, mốc thời gian chưa đo → ghi "ước tính / giả thuyết" hoặc không nêu |
| O07 | L1 | URL / đường dẫn / lệnh → chỉ dùng cái đã lấy hoặc đã kiểm |
| O08 | L1 | Sau khi sửa một bản ghi → kiểm lại chính bản sửa |
| O09 | L1 | Báo "kiểm tra PASS" → kiểm tra phải có test chứng minh nó bắt được lỗi (canary) |
| V01 | L2 | Trước: phạm vi đã duyệt? tệp trạng thái đã đọc? phụ thuộc xong? |
| V02 | L2 | Sau: kiểm độc lập; cập nhật SRS cột truy vết / PROJECT_STATUS |
| G01 | L3 | Hai nguồn mâu thuẫn → dừng, báo Andy, không tự quyết |
| G02 | L3 | Quyết định đã chốt chỉ đổi qua LVL-DEC mới, không sửa âm thầm |
| H01 | L4 | Câu ngắn hai nghĩa dẫn tới đổi chính sách → hỏi lại trước khi ghi |
| A01 | L5 | Ghi ngay khi phát sinh, không dồn cuối phiên |

### 8.3 AI QUẢN LÝ TỪNG LỚP
| Lớp | Claude làm | Andy làm | Máy kiểm (§8.4) |
|---|---|---|---|
| L1 Output | ghi nguồn + mức cho mọi số / trạng thái | đọc lướt, hỏi lại khi nghi | check_docs: liên kết, mã SRS có thật |
| L2 Validation | kiểm trước / sau bước ③–⑤ (§3) | duyệt SRS, FID | test + check_docs xanh trước commit |
| L3 Governance | tuân thủ, báo khi phải vượt | cho phép ngoại lệ | hook chặn ghi ngoài dự án (trừ ngoại lệ QĐ 95: `research/andy/` + `.gitignore` repo nhóm — `scripts/hook_guard.py`, test `tests/test_hooks.py`); `.gitignore`; check_docs (tên, nơi lưu, mồ côi) |
| L4 Human gate | dừng và hỏi | **quyết định**; giữ / thay model, duyệt gold → ghi người + lý do (LVL-DEC hoặc PROJECT_STATUS) | hook chặn commit / push khi đỏ |
| L5 Audit trail | ghi theo §4, WORKING_ON theo §11 | xem PROJECT_STATUS, LVL-DAY | `start` đối chiếu git ↔ PROJECT_STATUS |
**Andy sở hữu cả 5 lớp.** Claude vận hành L1–L3, L5 và **dừng ở L4**. Vi phạm → CA-NNN trong PROJECT_STATUS (mã quy tắc §8.2, nguyên nhân, khắc phục, bằng chứng đóng).

### 8.4 CƠ CHẾ NHẮC VÀ CHẶN (cấu hình `.claude/settings.json`)
| Lúc dễ quên / dễ sai | Hook | Làm gì | Script |
|---|---|---|---|
| Mở phiên, **sau khi ngữ cảnh bị nén (compact)**, clear, resume | `SessionStart` | nạp WORKING_ON, 3 việc tiếp, việc mở, sai sót mở + **thẻ nhắc §8.1** | `scripts/session_digest.py --json` |
| Mỗi lượt Andy gửi tin | `UserPromptSubmit` | thêm **1 dòng nhắc** (§8.1 REMIND-LINE) + **hàng đợi phiên** (§11b) | `scripts/session_digest.py --line` |
| Trước khi sửa / ghi tệp | `PreToolUse` (Edit / Write / NotebookEdit) | **chặn** nếu đường dẫn ngoài `D:\LineVue_Label`; **ngoại lệ duy nhất:** thư mục tạm của Claude Code `%TEMP%\claude\` (scratchpad — tệp tạm như commit message), chỉ đường dẫn tuyệt đối, `..` thoát ra vẫn bị chặn (CA-001) | `scripts/hook_guard.py path` |
| Trước `git commit` / `git push` | `PreToolUse` (Bash / PowerShell, **mọi lệnh**, không dùng `"if"`) | script tự đọc lệnh, nhận `git [tùy chọn toàn cục: -C <thư mục>, -c k=v, --no-pager…] commit\|push` ở bất kỳ vị trí nào (sau `;`, `&&`; có `git.exe`) → chạy `pytest` (gồm check_docs); **chặn** nếu đỏ; lệnh khác cho qua ngay. Không dùng `"if": "Bash(git commit*)"` vì nó chỉ khớp tiền tố — `git -C … commit` đã lọt (CA-002) | `scripts/hook_guard.py commit` |
Hook không thay được việc Andy duyệt (L4) — chỉ bảo đảm lời nhắc luôn có mặt và việc cấm không lọt.

## 9. KIỂM TRA BẰNG CODE (nhẹ)
`python scripts/check_docs.py` (0 vi phạm = sạch) chạy trong `python -m pytest tests -q` → **test đỏ = vi phạm quy định**. `--index` sinh lại [INDEX.md](../records/INDEX.md). Kiểm:
1. tên hồ sơ đúng mẫu §4 / §5; FID / EXP / RPT / DEC có header dòng 2 + `Truy vết:` dòng 3; SES / DAY / MOM có dòng `ID:`;
2. **truy vết:** mã SRS trong hồ sơ có thật trong SRS; FID ghi ở cột truy vết SRS có tệp thật;
3. `docs/iso/` chỉ chứa tệp ở §1; thư mục con `docs/records/` chỉ là loại ở §6;
4. liên kết tương đối trong tài liệu sống / hồ sơ trỏ tới tệp có thật;
5. **mọi tệp đều đăng ký ở §6** (không mồ côi); mọi tệp nguồn có dòng trong COPY_MANIFEST; mọi hình trong `fig/` được SOFTWARE_ARCHITECTURE liên kết;
6. INDEX khớp đĩa; không tên cấm.
Chạy ở `start` và trước mọi commit.

## 10. XEM LẠI SỔ TAY
**Dùng lại:** Andy 2026-10-10 — bộ này sẽ được sao làm **template ISO cải tiến** cho các dự án sau thay bản gốc nặng (PROJECT_STATUS CT-006). Vì vậy giữ phần quy định CHUNG tách khỏi nội dung riêng LVL (riêng LVL chỉ ở SRS, SOFTWARE_ARCHITECTURE, `docs/records/source/`, hồ sơ). Template: `D:\ISO_lean_template` (đã tách 2026-10-10).
Thêm loại hồ sơ, đổi trình tự hoặc vai trò → sửa file này trước (version history), Andy duyệt, rồi mới áp dụng.

## 11. MỞ / ĐÓNG PHIÊN — để phiên sau tiếp tục, không ngắt quãng
**Nguyên tắc:** trạng thái nằm **trên đĩa**, không nằm trong trí nhớ chat. Phiên có thể bị cắt bất cứ lúc nào → lưu theo từng hạng mục, không dồn cuối phiên.

**Phải luôn có trên đĩa để phiên sau làm tiếp:**
| Cái gì | Ở đâu | Ghi khi nào |
|---|---|---|
| **`WORKING_ON`** — việc đang dở · đã làm tới bước nào · **bước kế tiếp cụ thể** (lệnh / tệp) · tệp đang sửa chưa commit | `PROJECT_STATUS.md` mục WORKING_ON | **trước khi bắt đầu** một việc; cập nhật **sau mỗi bước**; đưa về `(none)` khi xong |
| 3 việc tiếp theo (theo thứ tự) | `PROJECT_STATUS.md` "VIỆC CẦN LÀM TIẾP" | cuối mỗi hạng mục / cuối phiên |
| Việc mở + quyết định + sai sót | `PROJECT_STATUS.md` | ngay khi phát sinh |
| Việc dài đang chạy nền (train, đo) | WORKING_ON: lệnh, PID, log, giờ bắt đầu, giờ dự kiến xong, kết quả ghi ở đâu | khi khởi chạy |
| Phiên đã làm gì | `LVL-SES-YYYYMMDD-NN` | cuối phiên (`end`) |
| Ngày đã làm gì + mai làm gì | `LVL-DAY-YYYYMMDD` | phiên cuối ngày |

**`start` (mở phiên) — lệnh `.claude/commands/start.md`:**
1. Đọc `PROJECT_STATUS.md`: **WORKING_ON trước tiên** — khác `(none)` = phiên trước dở → báo ALERT, hỏi Andy làm tiếp hay bỏ.
2. Đọc LVL-SES mới nhất (và LVL-DAY hôm trước nếu là phiên đầu ngày).
3. `git fetch origin` + đếm lệch `HEAD…origin/master` (§11c M2): origin mới hơn → ALERT, hỏi Andy cho `git pull --ff-only` **trước khi đọc / sửa gì**; rồi `git status` + `git log -5` đối chiếu PROJECT_STATUS; lệch → ALERT + CA.
4. `python -m pytest tests -q` (gồm check_docs) — đỏ → ALERT.
5. `_inbox/` có tệp → liệt kê, hỏi Andy (§13.3).
6. Báo 1 khối (trạng thái · WORKING_ON · hàng đợi · inbox · test · git + máy · 3 việc tiếp · việc mở · ALERTS) → hỏi Andy bắt đầu từ đâu.

**Trong phiên:** trước mỗi việc ghi WORKING_ON; sau mỗi bước cập nhật WORKING_ON; quyết định / việc mới ghi ngay (`note`).

### 11b. HÀNG ĐỢI PHIÊN — không để việc trôi khi việc mới chen vào
**Vấn đề (Andy 2026-10-10):** *"nhiều việc đang chat thì bị trôi do phát sinh việc khác và Claude cũng quên… khởi động nói rất nhiều việc,
mới vừa làm 1 việc thì việc khác nhảy tới thế là toàn bộ việc kia quên."*
**Nơi lưu:** `PROJECT_STATUS.md` mục **HÀNG ĐỢI PHIÊN** (bảng `# | Việc | Giao lúc | Trạng thái`). Trạng thái: `ĐANG LÀM` · `CHỜ` · `XONG` · `CHUYỂN → PA/CT-NNN`.
| Luật | Nội dung |
|---|---|
| Q1 Ghi ngay | Mọi việc Andy giao (đầu phiên nói nhiều việc → **tách từng việc một dòng**; nhắn giữa chừng → thêm dòng) ghi vào hàng đợi **trước khi làm bất cứ gì khác**; trả lời 1 dòng: *"Đã đưa vào hàng đợi #N (đang làm #K)"* |
| Q2 Một việc | Tối đa **1** dòng `ĐANG LÀM`. Việc mới chen vào → `CHỜ`, làm tiếp việc đang dở; chỉ chuyển ngay khi Andy nói "gấp / làm ngay" — khi đó việc đang dở về `CHỜ` và ghi **làm tới đâu** vào WORKING_ON |
| Q3 Câu hỏi nhanh | Câu hỏi trả lời được ngay (giải thích, "file này làm gì") → trả lời luôn, không cần dòng hàng đợi, rồi quay lại việc đang làm |
| Q4 Dòng tình trạng | **Cuối mỗi câu trả lời** có 1 dòng: `Hàng đợi: đang làm #K · chờ #… · xong #…` |
| Q4b Số tin hiển thị | **Đầu mỗi câu trả lời** ghi số tin của Andy vừa nhận: `Tin #NNN` (cùng số dòng hàng đợi; Andy nhắc lại bằng "#NNN"). Mọi tin của Andy đều được cấp số, kể cả câu hỏi nhanh (Q3). Không gọi phương án / việc bằng số tin — ghi vào tài liệu có mã rồi gọi bằng mã (Andy #626–#628) |
| Q5 Xong việc | Đánh `XONG` + bằng chứng ngắn, lấy việc `CHỜ` kế tiếp (theo thứ tự, trừ khi Andy đổi) |
| Q6 Cuối phiên | Việc chưa xong **không được mất**: chuyển thành PA / CT trong VIỆC MỞ (`CHUYỂN → CT-NNN`); `end` báo danh sách này cho Andy |
**Máy nhắc:** hook `UserPromptSubmit` in **hàng đợi hiện tại** (đang làm + các việc chờ) cùng dòng nhắc §8.1 ở **mỗi lượt** → việc chờ luôn nằm trước mắt Claude; `SessionStart` (kể cả sau compact) nạp cả hàng đợi.

**`end` (đóng phiên) — lệnh `.claude/commands/end.md`; Andy gõ `end` / nói dừng, hoặc xong hạng mục lớn → chạy ngay:**
1. `python -m pytest tests -q` (gồm check_docs) — đỏ thì sửa hoặc ghi rõ vào WORKING_ON.
2. `PROJECT_STATUS.md`: WORKING_ON (`(none)` nếu xong; còn dở → ghi rõ bước kế tiếp), TRẠNG THÁI, 3 việc tiếp, VIỆC MỞ (đóng việc xong + bằng chứng), thêm 1 dòng LỊCH SỬ.
3. Viết `LVL-SES-YYYYMMDD-NN` (5 mục §4); phiên cuối ngày → thêm `LVL-DAY-YYYYMMDD`.
4. CHANGELOG; `python scripts/check_docs.py --index`.
5. Jira (§14 J4): mỗi issue đã động tới trong phiên → đúng trạng thái + 1 comment (đã làm gì, tệp, commit nếu có).
6. Báo Andy: đã làm gì, tệp đổi, việc mở; hỏi commit **và push** (không tự làm) — chưa push thì máy kia không thấy (§11c M3).

### 11c. HAI MÁY — desktop (chính) / laptop, đồng bộ qua GitHub
**Bối cảnh (Andy 2026-10-11):** máy chính = desktop (`D:\LineVue_Label`, GPU); laptop = máy thứ 2 (`C:\Projects\LineVue_Label`), thử làm việc giống desktop. Remote: `origin` = `github.com/vietsharescom/LineVue_Label`.
| Luật | Nội dung |
|---|---|
| M1 Nguồn chung | GitHub `origin/master` là bản chung; trạng thái phiên nằm trong repo (PROJECT_STATUS, LVL-SES) nên máy nào cũng làm tiếp được |
| M2 Mở phiên | `start` bước 3: `git fetch` + báo lệch; origin mới hơn → `git pull --ff-only` (Andy cho) trước khi làm |
| M3 Đóng phiên | `end` bước 6: commit + **push** (Andy cho); chưa push = máy kia làm trên bản cũ |
| M4 Một máy một lúc | không sửa cùng lúc trên hai máy; đổi máy = `end` (push) ở máy cũ → `start` (pull) ở máy mới |
| M5 Theo máy | **desktop:** mọi việc, gồm chạy model GPU (Qwen / SAM 3), dữ liệu `data/`, template `D:\ISO_lean_template`. **laptop** (không GPU NVIDIA — V0 2026-10-11): tài liệu, Jira, thử GPT qua API (chỉ dữ liệu công khai) |
| M6 Ngoài git | `data/`, `models/`, `runs/` không lên GitHub → không tự sang máy kia; cần thì Andy chép tay, ghi trong thẻ DS. Đường dẫn ghi cứng `D:\…` trong tài liệu: chỉ là chữ, hook dùng thư mục thật của repo (CT-008 `[PROJECT_DIR]`) |
Ký tự xuống dòng: `.gitattributes` cố định LF cho tệp chữ → hai máy không lệch dù `core.autocrlf` khác nhau.

## 12. TƯ VẤN KIỂM CHÉO (AI khác / dev) — ít hồ sơ, kiểm chéo thật
**Vấn đề (Andy 2026-10-10):** hay gửi *consultation request* cho AI khác / dev để kiểm chéo, hồ sơ nhiều lên. Bài học dự án trước: mỗi lượt 5–7 tệp rời,
tên không thống nhất, kết luận rải rác, AI tư vấn từng trích sai nguồn.
**Hình thức:** mỗi lượt = **1 tệp chính** `docs/records/consultations/LVL-CONS-NNN_YYYYMMDD_TEN.md` (mẫu `CONS_TEMPLATE.md`) + **1 thư mục nguyên văn**
`LVL-CONS-NNN/` (`gpt.md`, `grok.md`, `copilot.md`, `dev_<tên>.md` — dán y nguyên, không sửa).
| Luật | Nội dung |
|---|---|
| C1 Khi nào hỏi | Chỉ cho quyết định tốn kém / khó đảo ngược, hoặc thiết kế còn mơ hồ. Điều **đo được / đọc được** → Claude tự kiểm (chạy, đọc nguồn gốc), không hỏi AI |
| C2 Câu hỏi | Claude soạn: bối cảnh + bằng chứng (mã CLM / EXP / SRS), câu hỏi đánh số Q1…, khuôn trả lời (quan điểm · lý do · nguồn có link · độ tin cậy) + câu bắt buộc "chỉ ra chỗ chúng tôi có thể sai". **Không** đưa dữ liệu khách không công khai ra ngoài (L3; ngoại lệ LineVue — QĐ 36) |
| C3 Nguyên văn | Andy dán trả lời vào chat + "lưu CONS-NNN <nguồn>" → Claude lưu nguyên văn vào thư mục `LVL-CONS-NNN/`, ghi tên nguồn đúng (O05). **`docs/records/Andy_Note/*.md` là vùng dán TẠM** (Andy #1423): Andy ghi đè bản mới nhất vào đó (`GPT.md`, `GROK.md`, `Pilot.md`) — **không phải nơi lưu**. Mỗi lần Andy chỉ tới một tệp `Andy_Note/`, Claude **ngay trong lượt đó**: kiểm giờ sửa + sha256 (CA-038) → chép nguyên văn vào `LVL-CONS-NNN/<nguồn>[_rN_<chủ đề>].md` → rồi mới phân tích; không để "chép sau" (CA-042) |
| C4 Kiểm chứng | Mỗi ý một dòng bảng đối chiếu; **cột kiểm chứng bắt buộc** (V0 đo lại / V1 đọc nguồn gốc / SAI / V3 chưa kiểm). **Hai AI cùng ý ≠ đúng.** Ý V3 không được đưa vào SRS / FID |
| C5 Đóng vòng | Ý nhận → vào SRS / FID / DEC **kèm mã CONS**; ý không nhận → mục 4 "vì sao"; việc mới → PA / CT. Status: DRAFT (đã soạn câu hỏi) → DONE (đã đối chiếu xong) |
| C6 Không hỏi lại | Trước khi soạn lượt mới, đọc mục 4 các CONS cũ cùng chủ đề (tra INDEX) |
`check_docs` kiểm: tên đúng mẫu, header, đủ 4 mục, CONS đã DONE phải có thư mục nguyên văn không rỗng.

## 13. LƯU TRỮ THÍ NGHIỆM, DATASET, THAM KHẢO, CỬA VÀO
**Vấn đề (Andy 2026-10-10):** ở dự án trước *"cùng 1 thử nghiệm lưu quá nhiều nơi khó truy vết"*; *"hình ảnh dataset, tài liệu ngoài… lúc thì lưu dataset lúc thì mở thư mục riêng"*. Cách chuyên nghiệp (kiểu MLflow / W&B / Hydra):
**gom theo MÃ, không chia theo loại tệp**; mọi nơi khác chỉ trỏ bằng mã.

### 13.1 Thí nghiệm / đánh giá — một mã, một thư mục
```
experiments/LVL-EXP-001_20261015_QWEN3VL_BENCH/     TRONG GIT
  README.md        header + 1 Mục tiêu (Truy vết SRS) · 2 Kế hoạch + TIÊU CHÍ ĐẠT chốt trước · 3 Cách chạy · 4 Kết quả (hình chèn tại chỗ)
                   · 5 Kết luận ĐẠT / KHÔNG ĐẠT · 6 Đánh giá, bài học, vì sao không chọn phương án khác
  config.yaml      tham số (seed, model, dữ liệu, ngưỡng) — chốt cùng kế hoạch
  RUN_INFO.json    TỰ SINH bởi scripts/run_exp.py: commit code (+ có sửa chưa commit không), lệnh, mã thoát, giờ bắt đầu / kết thúc, Python, máy, GPU
  results/         metrics.json, mẫu dự đoán nhỏ
  figs/            hình — README phải liên kết từng hình
  report_vX.Y.docx bản Word (nếu cần) — cùng thư mục, đúng version
runs/LVL-EXP-001/  NGOÀI GIT: checkpoint, dự đoán đầy đủ, log (stdout.log)
```
| Luật | Nội dung |
|---|---|
| E1 | Một mã → một thư mục; không tách báo cáo / hình / Word / số liệu ra nơi khác. SRS, INDEX, LVL-RPT chỉ **trỏ bằng mã** |
| E2 | Kế hoạch và kết quả cùng README: Status `DRAFT` (soạn) → `APPROVED` (Andy duyệt kế hoạch + tiêu chí) → chạy → `DONE` (có kết luận). Phép đo không cần FID riêng; FID chỉ cho tính năng / code |
| E3 | Chạy **bằng** `python scripts/run_exp.py LVL-EXP-NNN -- <lệnh>`: từ chối nếu README chưa APPROVED; tự ghi RUN_INFO.json + `runs/<mã>/stdout.log`. Không ghi tay commit / seed / giờ |
| E4 | DONE = đóng băng. Chạy lại / đổi tiêu chí → mã mới, README ghi "thay cho LVL-EXP-NNN"; bản cũ Status SUPERSEDED |
| E5 | Số trong README ghi mức V0–V3; hình trong `figs/` đều được README liên kết |
| E6 | INDEX tự sinh **sổ kết quả**: mã · tên · Status · kết luận ĐẠT / KHÔNG ĐẠT · ngày |
| E7 | **DONE ⇒ đủ bộ** (Andy #437, CA-015 R1): `config.yaml` (EXP dùng lại cấu hình EXP khác → `config.yaml` trỏ `uses_config` + hằng số trong mã) · `RUN_INFO.json` · `results/` (chỉ tiêu) · `figs/` (hình, README liên kết) · **`report_vX.Y.docx` đúng version README** (bản tiếng Anh thêm `_EN`). check_docs kiểm |
| E8 | Tệp Word trong thư mục EXP chỉ được tên `report_vX.Y[_EN].docx` (CA-015 R3). Báo cáo **họp / dự án** → `docs/records/reports/` (LVL-RPT); bản đã gửi / trình bày → `docs/records/sent/` (§4). check_docs kiểm |
| E9 | Một thí nghiệm **chỉ một nơi** báo cáo: không chép số / hình của một EXP ra RPT riêng; RPT chỉ tổng hợp ≥ 2 EXP hoặc cho buổi họp và **trỏ bằng mã** (E1) |
| E10 | **Chỉ tiêu theo chuẩn, chọn theo loại đầu ra** (Andy #612): mọi EXP / RPT có số đo ghi **chỉ số chính chuẩn** ở bảng E10 dưới đây cho đúng loại đầu ra; chỉ số riêng LVL (vd F1 @ IoU 0,3 thang cũ) chỉ là **số phụ**, ghi rõ "phụ". Không tính được chỉ số chuẩn → ghi vì sao (vd "VLM không có điểm tin cậy") |

**Bảng E10 — chỉ tiêu chuẩn theo loại đầu ra** (mức V2: chuẩn công khai COCO / PASCAL VOC / DOTA / MVTec AD; công cụ đã có trong dự án: `pycocotools`, `anomalib`)
| Loại đầu ra (ví dụ model) | Chỉ số chính (chuẩn) | Bắt buộc kèm | Cách tính |
|---|---|---|---|
| **Box có điểm tin cậy** — detect (RF-DETR, YOLO, SAM 3 khi tìm bằng chữ) | **mAP@[.5:.95]** (chuẩn COCO) | **AP50** (chuẩn VOC) · AP75 · AP từng lớp · AR@100 · P / R / F1 tại ngưỡng vận hành (ngưỡng chọn trên dev, không chọn trên test) | `pycocotools` `COCOeval(iouType="bbox")` |
| **Box không có điểm** — VLM zero-shot (Qwen, GPT) | **P / R / F1 @ IoU 0,5** (ghép 1-1) | P / R / F1 @ IoU 0,3 (phụ, so số cũ) · số box / ảnh · tỉ lệ ảnh không có box · báo nhầm trên ảnh tốt. **Không dựng mAP bằng điểm tự đặt**; lấy được xác suất token → coi là điểm → dòng trên | `src/lvl` chấm Hungarian 1-1 |
| **Box xoay (OBB)** | **mAP@0.5** theo IoU đa giác (chuẩn DOTA) | P / R / F1 @ IoU 0,5 | IoU đa giác |
| **Mask instance có điểm** — segment + detect (SAM 3, RF-DETR seg) | **mask AP@[.5:.95]** (chuẩn COCO) | mask AP50 · AP75 · AR@100 | `COCOeval(iouType="segm")` |
| **Mask từ prompt cho trước** — SAM 3 nhận box / điểm gold (không có bài toán tìm vật) | **mIoU** (IoU mask trung bình theo vật) | **Dice** trung bình · tỉ lệ vật IoU ≥ 0,5 / ≥ 0,75 · vật mảnh (cáp, vết nứt): clDice tuỳ chọn | IoU / Dice từng mask với gold |
| **Phân vùng ngữ nghĩa (pixel)** | **mIoU theo lớp** | Dice / F1 pixel từng lớp | ma trận nhầm lẫn pixel |
| **Điểm (point)** — VLM chỉ điểm | **P / R / F1 point-in-box** (ghép 1-1) | point-in-mask (khi có mask gold) · số điểm / ảnh. Không có chuẩn công khai → ghi "chuẩn nội bộ LVL" | điểm nằm trong box / mask gold |
| **Cấp ảnh, có điểm** — ảnh lỗi / tốt | **AUROC cấp ảnh** | AP (AUPR) · Recall @ FPR cố định (vd FPR 5 %) · P / R / F1 tại ngưỡng vận hành · ma trận TP / FN / FP / TN | `sklearn.metrics` |
| **Cấp ảnh, chỉ có / không** — VLM trả lời yes / no | **P / R / F1** (lớp dương = lỗi) | TPR · FPR · TPR − FPR (chỉ số Youden J) · ma trận TP / FN / FP / TN | đếm |
| **Phát hiện bất thường** (anomalib) | **AUROC cấp ảnh** + **AUPRO** (FPR ≤ 0,3; chuẩn MVTec AD) | AUROC pixel · F1 cấp ảnh tại ngưỡng vận hành | `anomalib` metrics |

Luật chung bảng E10: (a) **KTC 95 % bootstrap theo nhóm** (khung / lượt; FID-011) cho chỉ số chính; (b) ghi **đơn vị đếm** (box / vật / ảnh / pixel) và **lớp dương**; (c) báo **theo lớp** khi có lớp, kèm bản gộp; (d) báo cáo gửi James vẫn chỉ P / R / F1 + 1 câu kết (#451), chỉ số chuẩn đầy đủ nằm ở README / Word của EXP; (e) EXP đã DONE không sửa (E4) — chấm lại theo E10 → mã EXP mới.

Báo cáo tổng hợp (LVL-RPT) cùng kiểu: thư mục `docs/records/reports/LVL-RPT-NNN_YYYYMMDD_TEN/` (README + figs + docx). Bản đã gửi → chép thêm vào `sent/` (§4).

### 13.2 Dataset
Dữ liệu (ảnh, nhãn) ở `data/raw/<tên_nguồn>/` — **không bao giờ vào git**. Mỗi bộ có **thẻ** `docs/records/datasets/LVL-DS-NNN_…md` (nguồn, licence, số ảnh / nhãn,
sha256 tệp nhãn, đường dẫn, dùng cho FID / EXP nào). Dữ liệu khách không gộp giữa dự án; không công khai → không ra dịch vụ ngoài. **Ngoại lệ LineVue (QĐ 36, 2026-10-17):** được gửi dịch vụ AI ngoài và được đưa lên GitHub; việc đưa ảnh vào git (sửa `.gitignore` `data/`, ~1 GB) vẫn hỏi Andy trước.
**Kho dữ liệu LineVue luôn mới (Andy #1951, 2026-10-27; CA-068):** mỗi khi **thêm hoặc đổi dữ liệu** — kéo task CVAT về (`pull`), tạo / sửa tệp nhãn `projects/linevue/data/labels/`, split `splits/`, tập bàn giao `handover/` — **trong cùng lượt** Claude chạy `python projects/linevue/data/rebuild_data_store.py [--pull]` (bản chụp CVAT → nhãn người → sổ mục đích → kiểm kê → `LINEVUE_DATA_TABLE.xlsx`), thêm task mới vào `TASKS` + `SETS` (`build_human_labels.py`, đặt đúng **vai trò**: thước = không train), rồi cập nhật khối "Cập nhật <ngày>" đầu `LINEVUE_DATA_REPORT.md` và đối chiếu tập dữ liệu kế hoạch dùng (RPT-033 §I / `pipeline_map`). **`check_docs` báo đỏ** khi tệp nhãn / split / bản chụp mới hơn Excel. Tổng vết lỗi đếm theo lớp lỗi, **không** lấy số box (shadow không phải lỗi — CA-068).

### 13.3 Tài liệu tham khảo + cửa vào duy nhất
- **Cửa vào:** Andy thả **mọi thứ** (ảnh, dataset, PDF, trang web, ảnh chụp màn hình, trả lời AI) vào `_inbox/` (ngoài git) — hoặc dán vào chat + `lưu tham khảo: <chủ đề>`.
- `start` thấy `_inbox/` có tệp → liệt kê, hỏi Andy; Andy gõ `xử lý inbox` bất cứ lúc nào. Claude phân loại rồi **làm trống** inbox:
| Loại | Về đâu | Hồ sơ |
|---|---|---|
| dataset | `data/raw/<tên>/` (ngoài git) | thẻ LVL-DS |
| tài liệu đọc thêm / học | `docs/records/references/LVL-REF-NNN/` (tệp gốc) | LVL-REF (nguồn, V1 / V2, thẻ chủ đề) |
| lời Claude giải thích đáng giữ | — | LVL-REF gắn **V3 "Claude giải thích, chưa kiểm"** |
| trả lời AI / dev cho một câu hỏi | `consultations/LVL-CONS-NNN/` | bảng đối chiếu LVL-CONS (§12) |
| hình cho thí nghiệm / báo cáo | `experiments/<mã>/figs/` hoặc `reports/<mã>/figs/` | README liên kết |
| ghi chú riêng Andy | `docs/records/Andy_Note/` | — |
- `end` thấy `_inbox/` còn tệp → báo Andy. Phân biệt: **references** = kiến thức dùng lâu · **consultations** = hỏi để quyết một việc · **Andy_Note** = ghi chú riêng.

## 14. THEO DÕI TIẾN ĐỘ BẰNG JIRA — "ghi một lần, hiển thị nhiều nơi" (THỬ NGHIỆM 2 TUẦN)
> **QĐ 147 (2026-10-26) — KẾT THÚC THỬ NGHIỆM, CHỌN J7 PHƯƠNG ÁN THAY:** Jira **dừng** (board đứng từ 12/10 — connector chưa xác thực, không ai cập nhật); **board tiến độ duy nhất = `configs/pipeline_map.yaml` → `docs/records/reports/LVL-RPT-018_…/pipeline.html`** (sinh tự động bởi `scripts/progress.py`). Bảng J1–J8 dưới giữ làm lịch sử; mở lại Jira cần QĐ mới. Epic theo stage: CT-084.
> **TẠM DỪNG (QĐ 57, Andy #956, 2026-10-18):** connector Jira chưa xác thực từ ≥ 17-10, phiên vẫn chạy → Jira lệch mà không ai biết. Tiến độ nay = **repo + bản đồ sinh tự động** (`configs/pipeline_map.yaml` → `scripts/progress.py` → LVL-RPT-018 + `pipeline.html` artifact; `tests/test_progress.py` đỏ khi lệch). J1–J8 dưới đây **không áp dụng** cho tới khi Andy quyết bỏ hẳn hoặc khôi phục.
**Vấn đề (Andy 2026-10-10):** tiến độ bị viết tay ở 4–5 nơi (ở dự án trước) →
không theo kịp, tốn thời gian, rối. Andy đã học Jira, có phần mềm; quyết định **cài Jira và thử ở LVL trước** (gói Free đủ cho ≤ 10 người — V2, kiểm trang chính thức).
| Luật | Nội dung |
|---|---|
| J1 Nguồn duy nhất | **Jira là nguồn DUY NHẤT cho trạng thái việc** (To Do → In Progress → Review → Done). Không viết tiến độ tay ở tệp khác. PROJECT_STATUS chỉ giữ WORKING_ON + hàng đợi phiên + quyết định |
| J2 Repo giữ chi tiết | SRS, FID, EXP, hồ sơ ở repo. Issue Jira **trỏ** bằng mã + link tệp, **không chép nội dung** |
| J3 Ánh xạ | Epic = nhóm yêu cầu SRS (DOC · CS · ST1 · ST2 · P1) · Story / Task = LVL-FID hoặc LVL-EXP (tên issue bắt đầu bằng mã LVL) · Bug = lỗi code / CA · Sprint = 2 tuần · Definition of Ready = §3 bước ②③ · Definition of Done = §3 bước ⑤–⑦ |
| J4 Claude cập nhật tự động | qua connector Jira cho Claude Code (MCP Atlassian / API). Mỗi bước §3 → chuyển trạng thái issue + comment link commit / tệp. **Token là secret: Andy tự nhập, Claude không đọc / in** |
| J5 Báo cáo | tiến độ cho Andy / James = board + dashboard + sprint report của Jira; Word chỉ khi gửi chính thức, sinh từ dữ liệu Jira; bản gửi → `sent/` |
| J6 L4 | tạo / sửa issue trên Jira là ghi lên dịch vụ ngoài: Andy cho phép một lần khi bật connector (ghi PROJECT_STATUS "QUYẾT ĐỊNH"); không đưa dữ liệu khách không công khai lên Jira |
| J7 Thước đo sau 2 tuần | (a) Andy chỉ nhìn board, không đọc tệp tiến độ; (b) không còn tệp tiến độ viết tay; (c) báo cáo James vài phút. Đạt → giữ Jira, đưa vào template ISO; không đạt → BOARD.md tự sinh trong repo |
| J8 Jira ↔ GitHub | Commit mang mã `LVL-NN` (§5) → app **GitHub for Jira** (Andy cài, miễn phí) tự hiện commit trong issue. Chưa cài → Claude comment link commit vào issue ở `end` (§11 bước 5) |
**Trạng thái (2026-10-11):** Jira Cloud Free + connector Atlassian MCP chạy (V0: đọc issue, chuyển trạng thái — cả desktop và laptop); kế hoạch S1–S4 = LVL-23…58. Cập nhật Jira **không tự động**: Claude làm theo J4 / `end` bước 5. GitHub for Jira: chưa cài (J8). Đo J7 cuối sprint S1 (CT-005).

## 15. BÁO CÁO HỌP HẰNG TUẦN — deck PPT + Word tiếng Anh (v2.7 APPROVED)
> Nguồn: Andy #1351 / #1352 / #1353 ([nguyên văn](../records/source/20261021_andy_quy_trinh_bao_cao_hop.md)). Mẫu tham chiếu: [LVL-RPT-022](../records/reports/LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/README.md) v0.3 (deck họp 21/10). Hồ sơ loại LVL-RPT (§4): thư mục `LVL-RPT-NNN_YYYYMMDD_MEETING_<CHU_DE>/`.

**Đầu ra**
| Mã | Tệp | Dùng để |
|---|---|---|
| A | `…_MEETING_<CHU_DE>_vX.Y.pptx` (VI) + `…_vX.Y_EN.pptx` | trình chiếu trong họp |
| B | `…_KICH_BAN_THUYET_TRINH_vX.Y_EN.docx` (+ bản VI nếu Andy cần) | mô tả **từng slide** bằng tiếng Anh cho team đọc trước / sau họp |
| C | `…_BAO_CAO_TIEN_DO_vX.Y_EN.docx` | **báo cáo quá trình làm gửi James** (tiếng Anh), dựng theo deck A (#1354) — 15.5b |
| D | `…_CODE_vX.Y.ipynb` (+ tệp phụ chung nếu cần) | **code gửi James khi được yêu cầu** — notebook đọc trên Colab, chỉ code theo bài trình bày (#1356) — 15.5c |

### 15.1 Chọn nội dung — chỉ vấn đề chính
| Luật | Nội dung |
|---|---|
| R1 Điểm chính | Đọc README các EXP liên quan trong kỳ (vd chủ đề GPT: EXP-037 / 038 + phần GPT của EXP-040 / 041). Rút **điểm chính (strong point)**: sự việc có ý nghĩa — kết quả tốt, kết quả **tệ**, hoặc **giải pháp**. Không tóm tắt cả thí nghiệm; mỗi phần ~4–6 điểm. |
| R2 Một điểm = một câu khẳng định | Câu đó làm **tiêu đề slide**. Ví dụ deck 21/10: (1) *box tốt hơn điểm* · (2) *hỏi theo từng lớp tạo "đồng ý giả" — GPT tìm được chỗ, chưa gọi đúng lớp* · (3) *cắt dải cáp ×2 giúp GPT tìm gấp đôi* · (4) *GPT sót vết nhỏ / mảnh / mờ* |
| R3 Bảng chọn trước | Trước khi dựng deck: bảng `điểm · EXP nguồn (§ / tệp results) · số V0 · biểu đồ / hình · câu chốt` → **Andy duyệt bảng** rồi mới dựng. |
| R4 Trung thực | Có cả điều chưa được và hạn chế (cỡ mẫu nhỏ, không KTC, gold vòng tròn, so sánh không cùng điều kiện) — ghi ở gạch ý hoặc chân slide. |

### 15.2 Cấu trúc slide
| Luật | Nội dung |
|---|---|
| S1 Có hình ngay | Mỗi điểm chính = 1 slide số liệu (**biểu đồ gốc PowerPoint** hoặc ô số), ngay sau là slide **hình minh hoạ** (ảnh thật từ `figs/` EXP) khi có. |
| S2 Gạch ý ngay dưới | Ngay dưới biểu đồ / hình: khung **2–3 gạch ý**, mỗi ý ~1 dòng, chữ đậm đầu ý — người trình bày nói theo mà **không cần mở Notes** (#1351). |
| S3 Hình nhiều cột | Dải chú thích dưới hình, **mỗi cột một ô** mô tả cột đó (cột là gì, màu nào nghĩa gì). Chữ trong hình bản EN phải **toàn tiếng Anh**, kể cả chữ in sẵn trong ảnh gốc. |
| S4 Câu chốt | Mỗi slide nội dung có **1 câu chốt ngắn**, đánh dấu rõ (`Takeaway:` / `Ý chính:`): slide này đem lại gì cho người nghe; nếu là bài học → nói **LineVue nên làm gì**. |
| S5 Chân slide | Nguồn (EXP + § / tệp results) · cỡ mẫu · hạn chế. |
| S6 Nhãn rõ nghĩa | Nhãn cột / thanh nói đủ điều kiện (vd `GPT full frame · point`, không `GPT points only`); thanh không cùng điều kiện → dấu `*` + giải thích ở chân. |
| S7 Trình tự deck | Bìa → **3 ý chính** → các phần (slide ngăn phần; mỗi phần: điểm chính theo S1–S6) → **phần cuối** (15.3). |
| S8 Trình chiếu | Ghi chú người nói = lời thuyết trình đầy đủ; họp Teams dùng **PowerPoint Live** để Notes không lộ. |

### 15.3 Phần cuối deck — trở ngại · đề xuất · kế hoạch (#1353)
| Slide | Nội dung bắt buộc |
|---|---|
| E1 Trở ngại | Mỗi trở ngại: 1 câu + **hình minh hoạ** (ảnh thật / biểu đồ) + hậu quả cho dự án (vd LineVue không có gold mức vết → không đo được, phải tự dựng gold). |
| E2 Đề xuất | Mỗi đề xuất: giải pháp cho trở ngại nào + **hình kèm theo** (kết quả thử, sơ đồ) + bằng chứng V0 hay chỉ là giả thuyết (V3). |
| E3 Kế hoạch dự kiến | Việc tiếp (mã CT / PA / EXP), thứ tự, điều kiện xong, việc cần Andy / James quyết. |

### 15.4 Số liệu, dựng, kiểm
| Luật | Nội dung |
|---|---|
| N1 Số V0 | Mọi số đọc từ tệp kết quả trong phiên làm deck, ghi nguồn; không có tệp → không đưa lên slide. |
| N2 Dựng bằng script | Trong thư mục RPT: `prep_figs.py` (cắt hình + dải chú thích) → `build_deck.py` / `build_deck_en.py` → `make_script_docx.py` (lời ở `script_text.py`). Sửa một chỗ, dựng lại cả VI / EN / Word — không sửa tay tệp `.pptx`. |
| N3 QA ảnh | Xuất ảnh từng slide đã sửa qua PowerPoint, xem không tràn / đè chữ trước khi giao Andy. |
| N4 Phiên bản | Theo §5; mỗi lần dựng lại → version mới (tệp đang mở trong Office không ghi đè được). Dòng lịch sử trong README RPT. |

### 15.5 Word tiếng Anh (B)
Mỗi slide một mục: **số + tiêu đề slide · lời thuyết trình (giống Notes) · gạch ý / Takeaway · nguồn**. Viết cho team dự án (không đọc repo): câu ngắn, giải thích thuật ngữ lần đầu. Sinh từ cùng `script_text.py` — không viết tay bản riêng.

### 15.5b Báo cáo quá trình gửi James (C, #1354)
Văn bản đọc độc lập (James không ngồi nghe thuyết trình), **cùng nội dung và số với deck A** — không thêm số mới. **Tập trung đúng các vấn đề deck nêu** — không kể lan man quá trình, không thêm chủ đề ngoài deck; **mỗi vấn đề có hình** (cùng biểu đồ / hình minh hoạ của deck) ngay cạnh lời giải thích (#1355).
| Mục | Nội dung |
|---|---|
| 1 Summary | 3 ý chính của deck (S7), mỗi ý 1–2 câu |
| 2 What we did | các thí nghiệm trong kỳ: mục đích · làm gì · dữ liệu (mã EXP, ngày) |
| 3 Key findings | mỗi điểm chính của deck = 1 mục: câu khẳng định · số V0 · hình (cùng hình deck) · Takeaway · hạn chế |
| 4 Obstacles | trở ngại + hình + hậu quả (15.3 E1) |
| 5 Proposals | đề xuất + hình + mức bằng chứng (15.3 E2) |
| 6 Plan + questions for James | kế hoạch (15.3 E3) + câu hỏi cần James trả lời |
| Phụ lục | nguồn (EXP + § / tệp results) |
Sinh bằng script từ cùng dữ liệu deck (N2). Andy duyệt trước khi gửi; gửi xong → bản chép đóng băng `sent/` + 1 dòng SENT_LOG (§4).

### 15.5c Code gửi James (D, #1356)
| Luật | Nội dung |
|---|---|
| D1 Chỉ theo bài trình bày | Notebook chỉ gồm code tái hiện **đúng các kết quả đã trình bày** (vd cắt dải cáp ×2 → hỏi GPT bằng box → SAM 3 → chấm F1 @ IoU 0,3). Không gửi cả repo, không gửi code của việc chưa trình bày. |
| D2 Tự chứa, chạy Colab | Một `.ipynb` tự đủ: cài thư viện công khai (`pip`), hàm cần thiết **chép gọn vào notebook** (không import `lvl.*` nội bộ), đọc dữ liệu từ đường dẫn tham số (Drive / URL James có) — không đường dẫn máy Andy. API key nhập lúc chạy (`getpass`), **không bao giờ** nằm trong tệp. |
| D3 Tệp chung | Chỉ tệp dùng chung không lộ quy trình: config tối thiểu, prompt đã trình bày, ví dụ vài ảnh LineVue nếu Andy cho (QĐ 36). Ô đã chạy: xoá output có đường dẫn / thông tin máy trước khi gửi. |

### 15.5d Riêng tư — kiểm trước khi in / gửi (#1356, bắt buộc với C, D và mọi bản gửi James / người ngoài)
Andy: *"tôi không muốn James hay mọi người biết tôi làm gì phía sau. Đó là riêng tư."* Bản gửi ra **chỉ** có kết quả và cách làm đã trình bày.
| Không được có trong bản gửi | Ví dụ |
|---|---|
| Hệ thống làm việc nội bộ | mã việc / hàng đợi (PA / CT / TP / CA-NNN, `#NNNN`, QĐ NN), PROJECT_STATUS, LVL-SES / DAY, AIMS_MANUAL, quy trình phiên |
| Ghi chú riêng + tư vấn | `Andy_Note/`, CONS-NNN, ý kiến GPT / Grok / Pilot / Claude về kế hoạch, "Claude soạn / drafted by Claude" |
| Thông tin máy / đường dẫn | `D:\…`, `C:\Users\…`, tên máy, email, token, đường dẫn `runs/` / `projects/` |
| Sai sót nội bộ | CA-NNN, "đính chính", lỗi AI đã sửa |
| Ghi chú người nói chưa xem | Notes của deck: xoá hoặc làm sạch trước khi gửi tệp `.pptx` |

**Cổng nhắc:** trước khi **in** hoặc **gửi** C, D (hoặc deck A cho người ngoài), Claude **phải dừng và nhắc Andy kiểm riêng tư**: chạy dò chữ (`grep` các mẫu bảng trên trong văn bản, Notes, ô notebook, metadata tác giả tệp Office) → báo danh sách chỗ trúng → sửa → Andy xác nhận "đã kiểm riêng tư" → mới gửi. Ghi xác nhận vào dòng SENT_LOG.

### 15.6 Trình tự
```
① ghi hàng đợi (§11b) → ② bảng chọn điểm R3 → Andy duyệt → ③ dựng deck VI + EN + Word B + báo cáo C (+ code D nếu James cần) (N2)
→ ④ QA ảnh (N3) → ⑤ Andy xem, sửa lời → version mới → ⑥ commit (hỏi Andy)
→ ⑦ CỔNG RIÊNG TƯ 15.5d: Claude dò + nhắc → Andy xác nhận → ⑧ Andy gửi James → `sent/` + SENT_LOG (ghi "đã kiểm riêng tư")
```

*AIMS_MANUAL v2.9 (§15 APPROVED · §8 L3 ngoại lệ QĐ 95 · §12 C3 Andy_Note tạm) | LineVue_Label | 2026-10-22*
