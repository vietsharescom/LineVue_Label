# LVL-RPT-038 — Migrate LineVue_Label sang AutoLine: được gì · mất gì · quay lại LVL thế nào · quan hệ hai bên · khi nào ra riêng
ID: LVL-RPT-038 | Version: v0.2 | Status: DRAFT | Date: 2026-10-28
Truy vết: SRS-P1-005 / 006 / 007 (pipeline một người dùng + hạ tầng Phase 1 — phần mang sang AutoLine) · SRS-CS-012 (không gộp dữ liệu khách giữa dự án) · ràng buộc SRS D-02 · QĐ 170 (+ bổ sung #2167) · [LVL-CONS-052](../../consultations/LVL-CONS-052_20261028_KIEM_PHUONG_AN_MIGRATE_AUTOLINE.md) (Grok + GPT kiểm v0.1 → v0.2) · [LVL-CONS-051](../../consultations/LVL-CONS-051_20261028_LINEVUE_NEW_ZEROSHOT_GOLD_LOP_MODEL_REQUEST.md) E8 (tổ chức linevue_new; 3 AI nghiêng C, Andy chọn B) · QĐ 161–169 · [LVL-RPT-037](../LVL-RPT-037_20261028_DATASET_GROUND_TRUTH_LINEVUE_NEW_CHUAN_HYDRO/README.md) · tag git `lvl-v1.5-final` (commit `3c4bd57`)
Yêu cầu: Andy #2163 "linevue_label dừng tại đây khi nào cần thì quay lại. linevue_new copy những gì cần qua folder mới build mới" · #2166 "cho tôi phương án tách linevuenew qua nhà mới không ảnh hưởng dự án chất lượng cao mà vẫn tốt cho linevue lable khi cần quay lại" · #2168 "VIẾT CHO TÔI BÁO CÁO MIGRAT TOÀN BỘ CÓ PHÂN TÍCH ĐƯỢC GÌ MẤT GÌ VÀ LINEVUE KHI QUAY LẠI THẾ NÀO, AUTOLINE QUA NHÀ MỚI NHƯNG LIÊN QUAN GÌ? KHI NÀO RA RIÊNG TƯƠNG TÁC HAI BÊN THẾ NÀO"
Owner: Andy Phan | Author: Claude | Đọc cho: Andy (duyệt trước khi tách) — chưa gửi ai

## 1. Tóm tắt
- **Việc gì:** LineVue_Label (LVL) **đóng băng** tại tag `lvl-v1.5-final`. Giai đoạn mới (trước gọi linevue_new) chuyển sang **nhà mới AutoLine** (`D:\AutoLine`, git riêng, GitHub private `vietsharescom/AutoLine`, mã hồ sơ `ALN-`). Chỉ chép **298 tệp, ~13,2 MB** (v0.1: 295 — thêm 3 tệp cấu hình test cần, CONS-052 §2c): code, hệ ISO, đề bài gốc, hồ sơ còn hiệu lực.
- **Kiểm chéo (CONS-052):** Grok + GPT đồng ý phương án B và giữ package `lvl`; không ai nêu rủi ro làm hỏng LVL; 7 ý bổ sung đã đưa vào v0.2.
- **Nguyên tắc:** LVL chỉ đọc. Dữ liệu, model và runs (~165 GB) **không chép, không di chuyển**; AutoLine đọc tại chỗ, có kiểm sha256. Mọi thứ mới chỉ ghi trong AutoLine.
- **Được:** bắt đầu sạch theo chuẩn Hydro (QĐ 164–169), không kéo theo nhãn và cấu hình v1.5. LVL giữ nguyên, tái lập được bất cứ lúc nào. Repo nhỏ, hồ sơ không trộn số.
- **Mất (cái giá):** lịch sử git và chuỗi truy vết bị cắt làm hai. Code lõi thành hai bản. Cải tiến ở AutoLine không tự quay về LVL. AutoLine **còn phụ thuộc dữ liệu LVL** cho đến khi ra riêng hẳn. Tốn khoảng một phiên dựng nhà.
- **Quay lại LVL:** mở `D:\LineVue_Label` → `start` → test xanh. Không có bước phục hồi nào, vì LVL không bị chạm tới.
- **Ra riêng hoàn toàn:** khi AutoLine có **gold riêng chấm theo Hydro**, **model riêng** và **kho dữ liệu riêng**. Trước mốc đó, quan hệ hai bên chỉ có **một chiều: AutoLine đọc LVL**.

Mức chắc chắn: **V0** đếm / đo trên tệp · **V1** nguồn gốc · **V2** thứ cấp · **V3** suy luận / đề xuất.

## 2. Hiện trạng trước khi tách (V0, 2026-10-28)
| Mục | Giá trị |
|---|---|
| Git LVL | `master` = `origin/master` (0 / 0), HEAD `3c4bd57`, tag `lvl-v1.5-final` đã push |
| Test | 626 passed (gồm check_docs) |
| Pipeline LineVue | FID-019 9 / 9 bước code xong (D9); nháp chưa tốt: R@10 0,52, ~4 FP / ảnh (RPT-034 v0.2) |
| Việc LVL chưa xong (kế hoạch `pipeline_map.yaml`) | N1 · N2 · K9 · K10 · E3 · E4 · D3 · D4 · D5 · D7 · D8 · D9 (phần còn) · D10 · K11 · K12 |
| Dung lượng ngoài git | `data/` 16,5 GB · `models/` 14,1 GB · `runs/` 70,4 GB · `projects/` 64,4 GB (trong đó `hydro_sim/cache` 62,9 GB) |
| Ngoài git có chủ đích | `Andy_Note/*`, 13 Word cũ sửa ngoài, `bao_cao_tong_cu/`, PDF RPT-025, 2 png drones, 4 figs khách RPT-036 (`.gitignore`) |

## 3. Phương án migrate
### 3.1 Sáu bước
| # | Bước | Ai | Ghi chú |
|---|---|---|---|
| 1 | **Đóng băng LVL:** thêm khối "LVL DỪNG — cách quay lại" vào PROJECT_STATUS; đánh dấu việc kế hoạch "chuyển ALN / treo"; commit | Claude, Andy confirm commit | không sửa code, không sửa dữ liệu |
| 2 | **Dựng nhà mới:** `D:\AutoLine` + `git init` + CLAUDE.md + AIMS_MANUAL mới (luật "chỉ làm trong D:\AutoLine; LVL chỉ đọc") | Claude, Andy cho phép ghi ngoài LVL | |
| 3 | **Chép 298 tệp** theo danh sách đã duyệt, kèm COPY_MANIFEST (đường dẫn gốc + sha256 + `@lvl-v1.5-final`). **Script kiểm trước khi chép:** đường dẫn không trùng · tệp nguồn tồn tại · sha256 nguồn = danh sách (CONS-052 GPT). **Không đổi ontology / cấu hình nhãn trong lúc chép** — đổi gì cũng qua QĐ mới ở AutoLine (GPT) | Claude | danh sách: §4 |
| 4 | **Nối dữ liệu đọc tại chỗ:** tệp cấu hình nguồn trỏ `D:\LineVue_Label\data\…`, `models\…` + sha256; lệch thì dừng | Claude | §6.2 |
| 5 | **Đổi mã:** hồ sơ mới `ALN-`; hồ sơ cũ trỏ dạng `LVL-RPT-037@lvl-v1.5-final`; QĐ 161–170 trích sang sổ quyết định mới, giữ số gốc | Claude | |
| 6 | **Cổng nghiệm thu:** test xanh ở AutoLine · check_docs xanh · sha256 tệp MANG khớp manifest · **mọi tệp MANG_SUA có diff đúng việc ghi trong danh sách** (GPT) · **test hook: lệnh ghi giả vào `D:\LineVue_Label\…` bị chặn** — test payload, không ghi thật vào LVL (Grok) · **test LVL vẫn 626 xanh** · rồi tạo + push GitHub. Copy xong chưa phải bằng chứng chạy đúng (GPT) | Claude chạy, Andy duyệt push | chưa qua cổng thì chưa làm việc mới |

### 3.2 Cần sửa khi chép (V0, grep)
- `scripts/hook_guard.py`: đường dẫn `D:\LineVue_Label` gắn cứng → đổi thành `D:\AutoLine`, **thêm luật chặn ghi vào LVL**.
- Tên dự án trong `src/lvl/__init__.py`, `scripts/progress.py`, `tests/test_hooks.py`, `.claude/settings.json` (hook digest / guard), `.claude/commands/*.md`.
- `scripts/check_docs.py`: luật tên hồ sơ `LVL-` → `ALN-` (V3: cần kiểm khi chạy).
- Tên package Python: **chờ Andy** — giữ `lvl` (đề xuất; Grok + GPT cùng khuyên; test chạy ngay, dễ mang code ngược về LVL) hay đổi `autoline` (phải sửa import toàn bộ `src` + `tests`). **Tên package ≠ danh tính dự án** — AutoLine có repo, cấu hình, hồ sơ riêng dù package vẫn là `lvl`; nếu đổi tên thì làm **sau khi tách ổn định**, là một thay đổi riêng có test, không trộn với việc di chuyển (GPT).
- **3 tệp cấu hình cho test (V0, CONS-052 §2c):** 7 tệp test đọc `configs/projects/linevue.project.yaml` / `hydro_sim.project.yaml`; `test_progress.py` đọc `configs/pipeline_map.yaml`. Hai `project.yaml` mang nguyên **chỉ làm cố định cho test** (khoá v1.5, không dùng làm cấu hình chạy AutoLine); `pipeline_map.yaml` mang rồi bỏ kế hoạch D, giữ khung.

## 4. Mang gì, không mang gì (V0, danh sách chi tiết có sha256: [aln_danh_sach_chep.csv](aln_danh_sach_chep.csv))
| Nhóm | Quyết định | Tệp | Dung lượng |
|---|---|---|---|
| A. Code: `src/lvl/`, `tests/`, `scripts/`, requirements, `.gitignore` / `.gitattributes` + 3 tệp cấu hình cho test (v0.2) | Mang 141 + mang rồi sửa 2 | 143 | 1,3 MB |
| B. Hệ ISO: AIMS_MANUAL, SRS, SOFTWARE_ARCHITECTURE, hook, `start` / `note` / `end`, 5 mẫu (FID / CONS / DS / REF / EXP) | Mang 5 + mang rồi sửa 7 | 12 | 0,1 MB |
| C. `docs/records/source/` — đề bài gốc 3 slide James + lời Andy nguyên văn | Mang nguyên | 104 | 1,7 MB |
| D. Hồ sơ còn hiệu lực: RPT-037 · CONS-051 + trả lời 3 AI + đánh giá · REF-007 · thẻ DS-001…007 · EXP-063 → ALN-EXP-001 | Mang (EXP-063 sửa) | 39 | 10,2 MB |
| E. FID cũ · PROJECT_STATUS | **Không mang** — trỏ link `@lvl-v1.5-final`; ALN viết mới | 19 | 1,9 MB |
| Dữ liệu · model · runs · `projects/` | **Không chép** — đọc tại chỗ | — | ~165 GB |

Không mang thêm (trỏ link): EXP / RPT cũ, nhãn v1.5, QĐ 158 / 160 (hết hiệu lực), Andy_Note.

**Đối chiếu số (V0, GPT hỏi):** CSV có 317 dòng (gồm cả dòng KHÔNG). Tổng cột bytes ~15,2 MB là **cả 317 dòng**; phần mang = 298 tệp ~13,2 MB. 317 đường dẫn không trùng.

## 5. Được gì — mất gì
### 5.1 Được
| # | Được | Vì sao (mức) |
|---|---|---|
| G1 | **Khởi đầu sạch theo chuẩn Hydro** — 7 lớp + `other`, chuẩn = chuyên gia Hydro, train theo lớp (QĐ 164–167) | không phải mang nhãn / cấu hình v1.5 do Andy tự định nghĩa (QĐ 168) (V0 hồ sơ) |
| G2 | **LVL an toàn tuyệt đối** — kết quả v1.5 tái lập được tại tag | LVL không bị sửa; AutoLine bị hook chặn ghi vào LVL (V3 thiết kế) |
| G3 | **Hồ sơ không trộn số** — `ALN-` riêng, sổ quyết định / việc mở gọn | PROJECT_STATUS LVL đã hơn 2.600 dòng (V0) |
| G4 | **Repo nhỏ, nhanh** — ~13 MB thay vì repo LVL dài lịch sử | V0 đếm danh sách |
| G5 | **Giữ được tài sản đã đầu tư** — lõi pipeline 9 / 9 bước + 626 test + hệ ISO + đề bài | chép nguyên, kiểm sha256 (V0) |
| G6 | **Không tốn dung lượng** — dữ liệu ~165 GB không nhân đôi | đọc tại chỗ (V0 đo) |
| G7 | **GitHub riêng** — chia quyền / chia sẻ AutoLine không lộ toàn bộ lịch sử LVL | V3 |

### 5.2 Mất (cái giá phải trả)
| # | Mất / rủi ro | Mức | Cách giảm |
|---|---|---|---|
| L1 | **Lịch sử git cắt đôi** — `git log` AutoLine bắt đầu từ 0; muốn biết "vì sao code thế này" phải sang LVL | chắc chắn | COPY_MANIFEST ghi commit gốc; comment trỏ `@lvl-v1.5-final` |
| L2 | **Chuỗi truy vết tách hai** — QĐ, CA, EXP cũ nằm ở LVL | chắc chắn | trích QĐ 161–170 + việc mở còn hiệu lực; trỏ link dạng `LVL-…@tag` |
| L3 | **Hai bản code lõi** — sửa lỗi ở AutoLine không tự sang LVL | chắc chắn, tăng dần | LVL đóng băng nên chỉ một bên đổi; quay lại LVL lâu dài thì mang ngược bằng tay có biên bản (§8.3) |
| L4 | **AutoLine còn phụ thuộc LVL** — đọc dữ liệu / model từ `D:\LineVue_Label`; xoá hay di chuyển LVL thì AutoLine hỏng | cao cho tới khi ra riêng | sha256 kiểm khi chạy; **cấm xoá / di chuyển LVL** khi chưa ra riêng (§7) |
| L5 | **Ngược khuyến nghị tư vấn** — 3 / 3 AI (CONS-051 E8) nghiêng C: một repo, `projects/linevue_hydro/` | V1 hồ sơ | giữ được ý chính của C: lõi giống nhau, cấu hình / dữ liệu / kết quả tách riêng |
| L6 | **Chi phí dựng nhà** — khoảng một phiên Claude + Andy duyệt danh sách | V3 ước | làm một lần |
| L7 | **Test cần dữ liệu có thể đỏ / skip** lúc đầu ở AutoLine (7 tệp test đọc `projects/`, `data/`, `runs/`, `models/`) | V0 grep tệp; kết quả chạy chưa biết | sửa đường dẫn đọc LVL ở bước 4; chưa xanh thì chưa qua cổng |
| L8 | **Hai nơi cùng dùng GPU / CVAT** nếu chạy song song | V3 | quy ước §8.2 |

### 5.3 So với hai cách khác (CONS-051 E8)
| Cách | Mô tả | Vì sao không chọn / chọn |
|---|---|---|
| A | Làm tiếp trong LVL, sửa cấu hình v1.5 | dễ phá kết quả đã nghiệm thu; nhãn v1.5 lẫn chuẩn Hydro |
| C | Một repo, thêm `projects/linevue_hydro/` (3 AI khuyên) | ít mất L1–L3, nhưng LVL không còn đóng băng thật; Andy muốn tách |
| **B (chọn, QĐ 170)** | **Nhà mới AutoLine, chép phần cần, LVL chỉ đọc** | sạch + LVL an toàn; trả giá L1–L4 |

## 6. AutoLine sang nhà mới nhưng liên quan gì với LVL
### 6.1 Năm sợi dây nối
| Sợi | Quan hệ | Chiều |
|---|---|---|
| **Đề bài** | Cùng 3 slide James 09/10 + lời Andy (`source/` chép nguyên). Yêu cầu AutoLine vẫn truy về đó | chép một lần |
| **Code lõi** | AutoLine bắt đầu từ code LVL tại `lvl-v1.5-final`, rồi tự phát triển | chép một lần, sau đó tách |
| **Dữ liệu + model** | Hydro, LineVue, dataset ngoài, checkpoint RF-DETR (baseline A), SAM 3… nằm ở LVL; AutoLine **chỉ đọc** | AutoLine → LVL (đọc) |
| **Quyết định** | QĐ 161–170 còn hiệu lực sang AutoLine, giữ số gốc; QĐ mới đánh số trong sổ ALN | chép một lần |
| **Hồ sơ cũ** | EXP / RPT / CONS / FID cũ ở LVL; AutoLine trỏ link `@lvl-v1.5-final` | AutoLine → LVL (tham chiếu) |

### 6.2 Luật đọc dữ liệu từ LVL (V3 thiết kế)
1. Tệp cấu hình nguồn AutoLine ghi **đường dẫn tuyệt đối + sha256** từng nguồn (thư mục: sha256 của manifest).
2. Khi chạy: sha256 lệch → **dừng, báo Andy** (không tự dùng bản đổi).
3. Kết quả mới (nhãn chấm lại theo Hydro, run, model mới, gold mới) **chỉ ghi trong AutoLine**.
4. Hook AutoLine chặn mọi lệnh ghi vào `D:\LineVue_Label`.

## 7. Khi nào AutoLine ra riêng hẳn
### 7.1 Bốn giai đoạn
| GĐ | Tên | AutoLine có | Còn cần LVL |
|---|---|---|---|
| 0 | **Tách** (sau cổng §3.1 bước 6) | code + hồ sơ + đề bài riêng | dữ liệu, model, hồ sơ cũ |
| 1 | **Độc lập nhãn** | gold (VALID + GT3) chấm lại theo Hydro — đợt A (N2, QĐ 168); chọn khung (ALN-EXP-001 = EXP-063) | ảnh gốc, model, hồ sơ cũ |
| 2 | **Độc lập model** | model train trên nhãn chuẩn Hydro thắng baseline A (RF-DETR LVL) trên gold mới | ảnh gốc, hồ sơ cũ |
| 3 | **Ra riêng hẳn** | **kho dữ liệu riêng** (chuyển hoặc chép sang kho chung, có sha256) | chỉ hồ sơ cũ để tra cứu |

### 7.2 Điều kiện vào GĐ 3 (đề xuất — Andy duyệt từng điều)
1. Đợt chấm lại A–D (RPT-037 §6) đã xong và khoá.
2. AutoLine không còn gọi checkpoint nào trong `D:\LineVue_Label\models`.
3. Andy quyết **nơi kho dữ liệu** (vd. `D:\LineVue_Data` dùng chung, chỉ đọc cho cả hai), **sau khi xác nhận dung lượng đĩa**. Việc chép / di chuyển > 1 GB phải hỏi Andy (CLAUDE.md điều 4).
4. LVL được cập nhật trỏ sang kho mới **cùng lúc**, rồi chạy lại test LVL (626 xanh). Nếu không, quay lại LVL sẽ hỏng.
5. **Kế hoạch chuyển kho có quay lui** (GPT): manifest + sha256 từng tệp · kiểm dung lượng đĩa trước · **chép trước, kiểm khớp, chỉ khi cả hai bên test xanh mới bỏ bản cũ** (xoá bản cũ phải hỏi Andy) · lỗi thì trỏ lại đường dẫn cũ.
6. **Đích kho dữ liệu** (Andy chọn khi tới GĐ 3): kho riêng của AutoLine, **hoặc** kho dùng chung có quản lý riêng, không nằm trong thư mục LVL (GPT phương án C).

Trước GĐ 3: **không xoá, không di chuyển, không đổi tên** `D:\LineVue_Label` hay thư mục dữ liệu trong đó.

## 8. Tương tác hai bên
### 8.1 Bảng quyền
| Hành động | AutoLine → LVL | LVL → AutoLine |
|---|---|---|
| Đọc dữ liệu / model | ✅ (sha256) | — (không cần) |
| Ghi / sửa / xoá bất cứ gì | ❌ (hook chặn) | ❌ |
| Tham chiếu hồ sơ | ✅ dạng `LVL-…@lvl-v1.5-final` | ✅ dạng `ALN-…@<commit>` khi LVL mở lại |
| Mang code | chỉ một lần lúc tách | bằng tay, có biên bản (§8.3) |

### 8.2 Dùng chung tài nguyên (V3 quy ước)
- **GPU:** mỗi lúc một bên chạy. PROJECT_STATUS bên đang chạy ghi WORKING_ON "GPU bận".
- **CVAT:** cùng server thì task AutoLine đặt tên bắt đầu `ALN-` và không sửa task LVL (task 40–47 là nhãn đóng băng).
- **API (GPT):** chi phí ghi riêng theo dự án.
- **Bộ nhớ Claude:** mỗi folder một bộ nhớ riêng; CLAUDE.md riêng.

### 8.3 Khi LVL mở lại mà cần cải tiến từ AutoLine
1. Mở phiên ở LVL; ghi việc vào hàng đợi LVL.
2. Ghi biên bản trong LVL: tệp nào, lấy từ `AutoLine@<commit>`, sha256.
3. Chép bằng tay, chạy test LVL; xanh mới commit (Andy confirm).
4. **Không** đồng bộ hai chiều tự động, không dùng symlink code giữa hai repo.

## 9. LVL khi quay lại thế nào
| Bước | Việc | Kết quả mong đợi |
|---|---|---|
| 1 | Mở VS Code ở `D:\LineVue_Label`, gõ `start` | đọc PROJECT_STATUS (khối "LVL DỪNG"), git 0 / 0 |
| 2 | `python -m pytest tests -q` | 626 xanh như lúc đóng băng |
| 3 | Đọc kế hoạch (`progress.py --plan`) | các việc treo: D3 → D4 → D5 → D7 (deploy), E3, E4, D8, D10 |
| 4 | Andy chọn việc tiếp | làm như trước; kết quả v1.5 tái lập được tại tag |

### 9.1 Ba tình huống nâng cấp LineVue (GPT, CONS-052)
| Tình huống | Làm thế nào | AutoLine bị ảnh hưởng? |
|---|---|---|
| A. Nâng cấp LineVue theo hướng cũ | làm trong repo LVL, **nhánh / phiên mới từ tag**; giữ chuẩn v1.5 nếu chưa có QĐ đổi | không |
| B. Lấy một cải tiến từ AutoLine về | chọn đúng commit + tệp, ghi biên bản nguồn, rà tương thích, chạy test LVL rồi mới commit (§8.3); không chép cả AutoLine | không |
| C. Cho LineVue dùng chuẩn Hydro / model mới | thay đổi có chủ đích trong LVL, kèm QĐ, phiên bản chuẩn nhãn và kết quả đánh giá; **không tự thay chuẩn v1.5** chỉ vì AutoLine đã có bản mới | không |

**Cần lưu ý khi quay lại:**
- Nếu đã sang **GĐ 3** và dữ liệu đã chuyển kho: LVL phải đã được trỏ sang kho mới (§7.2 điều 4); nếu chưa thì sửa đường dẫn trước khi chạy.
- Nếu muốn dùng **chuẩn Hydro / model mới** của AutoLine cho LVL: theo §8.3. Mặc định LVL giữ chuẩn v1.5.
- Ngày quay lại không cố định (Andy #2163 "khi nào cần thì quay lại").

## 10. Andy cần quyết
| # | Câu hỏi | Đề xuất |
|---|---|---|
| 1 | Duyệt phương án (§3) + danh sách chép (§4, 298 tệp) | đồng ý |
| 1b | Mức độc lập (GPT): **A** theo giai đoạn · **B** độc lập ngay (chép kho dữ liệu + model ngay, tốn dung lượng / thời gian) · **C** tách repo + kho dữ liệu chung lâu dài ngoài LVL | **A** (= phương án báo cáo); C để chọn khi tới GĐ 3 |
| 2 | Tên package Python | giữ `lvl` |
| 3 | Cho phép Claude ghi vào `D:\AutoLine` (ngoại lệ luật "chỉ làm trong D:\LineVue_Label") | cho phép, chỉ thư mục này |
| 4 | Điều kiện GĐ 3 (§7.2) — duyệt bây giờ hay khi tới | duyệt khi tới |
| 5 | Commit khối "LVL DỪNG" trong LVL + tạo / push GitHub AutoLine | hỏi riêng từng lần |

## Lịch sử phiên bản
| Phiên bản | Ngày | Nội dung |
|---|---|---|
| v0.1 | 2026-10-28 | Bản đầu (Andy #2168) |
| v0.2 | 2026-10-28 | Theo LVL-CONS-052 (Grok + GPT): kiểm tự động trước / sau chép + MANG_SUA · test hook chặn ghi LVL · không đổi ontology khi chép · tên package ≠ danh tính · quay lui khi chuyển kho + đích kho (§7.2) · §9.1 ba tình huống nâng cấp LVL · câu 1b mức độc lập; Claude tự kiểm: +3 tệp cấu hình test cần → 298 tệp |
