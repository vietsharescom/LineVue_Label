# LVL-RPT-023 — Đọc repo nhóm `cv-auto-labeling-tool-26f`: thành viên đang làm gì, báo cáo thế nào, so với LVL; phân tích sâu SAM 3 box → mask của Tomi (0,559 · 0,441 → 0,663) và cách chia dữ liệu
ID: LVL-RPT-023 | Version: v0.1 | Status: DRAFT | Date: 2026-10-22
Truy vết: SRS-CS-007 (SAM 3 mask từ box) · SRS-CS-003 / 004 (gold không dùng để train, chấm mọi model — rò dữ liệu §6) · Andy #1389–#1393 (hàng đợi SES-20261022-02, sáng 22/10) · [LVL-DS-001](../../datasets/LVL-DS-001_20261011_HYDRO_CABLEINSPECT_AD.md) (bảng chia Hydro LVL) · [EXP-037](../../../../experiments/LVL-EXP-037_20261019_GPT_LINEVUE_50_ANH/README.md) (SAM 3 từ box chuyên gia 0,483) · [RPT-021](../LVL-RPT-021_20261020_VI_SAO_QWEN_SAM3_GHEP_KHONG_DETECT/README.md) §3c (K6: SAM 3 ép méo 1008²) · [RPT-022](../LVL-RPT-022_20261021_MEETING_GPT_PIPELINE_LINEVUE/README.md) (số LVL dùng để so)
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy** (nội bộ — KHÔNG gửi nhóm / James nguyên văn; muốn gửi → soạn bản EN riêng, qua cổng riêng tư AIMS §15.5d)

> **Không phải nguồn yêu cầu.** Repo nhóm là dự án CableInspect-AD (Hydro) của nhóm James. Mọi yêu cầu / thiết kế LVL vẫn chỉ từ [docs/records/source/](../../source/). Báo cáo này chỉ **ghi nhận + so sánh**; mọi việc đề xuất cho LVL ở §7 cần README EXP / FID và Andy duyệt trước khi làm.

**Mức bằng chứng:**
- **V0** — đọc trực tiếp: code / tệp trong git (`git show origin/<branch>:<path>`), và số Claude tự đếm từ dữ liệu trên máy bằng [split_check.py](split_check.py) → [results/split_check.txt](results/split_check.txt), [split_check2.py](split_check2.py) → [results/split_check2.txt](results/split_check2.txt).
- **V2** — số trong báo cáo của thành viên mà repo không cho kiểm lại (notebook đã xoá output; CSV / trọng số nằm trên Google Drive của họ). Mọi số IoU / F1 của Tomi ở đây là **V2**.

---

## 0. Tóm tắt
1. **Repo nhóm** = `github.com/ProbablyJames24700/cv-auto-labeling-tool-26f` (của James). Cả nhóm làm trên **một repo, mỗi người một branch** — không cần fork, chỉ `git fetch`. Bản clone trên máy: `D:\cv-auto-labeling-tool-26f` (Andy đứng branch `van/progress_update_r6`).
2. **4 branch:** `main` (James, chỉ README) · `van/progress_update_r6` (Andy, 1 README + 1 zip) · `tomi/box-to-mask` (Tomi — SAM 3 box → mask + bộ chia nhóm v3) · `akshita` (3 notebook + 1 docx). Commit cuối: Tomi 06/10, Akshita 10/10.
3. **Tomi** làm hẹp nhưng chắc nhất: SAM 3 biến box chuyên gia thành mask, IoU **0,559** zero-shot (976 vết); fine-tune riêng mask decoder trên cáp 1+2 → cáp 3 **0,441 → 0,663**. Báo cáo tốt (phương pháp, bảng theo lớp, hạn chế, việc tiếp). Phát hiện chính: **độ nặng của vết** (light / important), không phải loại vết, quyết định điểm.
4. **Akshita** quét rộng nhiều model (GDINO, OWLv2, DINOv2 few-shot, CLIP, Qwen2-VL-2B, SAM 2) — tìm box AP50 chỉ ~0,1–0,2. Bản 2 fine-tune Qwen2-VL-7B LoRA: **đánh giá hỏng** (mọi AP / AR = −1,000 sau 1 giờ 24 phút suy luận), không ai ghi nhận. Ít văn bản; số trong docx lệch số trong notebook.
5. **0,559 đến chủ yếu từ cách đưa ảnh vào SAM 3**: box chuyên gia + **cắt ô vuông 6× box, phóng ~1024** (không ép méo) — khác LVL EXP-037 chạy SAM 3 **nguyên khung 1920×1080** (bị ép méo về 1008², RPT-021 K6). **0,441 → 0,663**: decoder học **quy ước vẽ mask của chuyên gia Hydro** (vết nhẹ +0,212 > vết nặng +0,122). Có rủi ro mốc 0,441 thấp oan: đo mốc lấy **mask số 0**, còn E1 chọn mask `iou_scores` cao nhất.
6. **Chia dữ liệu:** Hydro gốc **không có** bảng chia. Bảng LVL (`hydro_split_seed0`, đã gửi nhóm): val **579 khung / 29 lỗi vật lý / 101 mask**. Fine-tune E1b **không dùng** bảng nào (chia theo cáp, không có val): train lẫn **57 mask val + 128 mask test** của bảng LVL. E1b tự nó không rò, nhưng **dùng lại trọng số decoder đó để chấm trên val / test LVL sẽ rò** → số cao hơn thật.
7. **Andy gần như "vô hình" trên repo nhóm** — kết quả LVL (gold LineVue, GPT + SAM 3, Stage 2) không có ở đó.

---

## 1. Nguồn đã đọc (chỉ đọc — không checkout, không ghi vào repo nhóm)
| Branch | Commit (V0) | Tệp chính |
|---|---|---|
| `main` | `64a5c32` 2026-09-17 James "Initial commit" | `README.md` (1 dòng tiêu đề) |
| `van/progress_update_r6` | `63a057d` 25/09 · `0407cde` / `8eb5a8b` 06/10 (Andy) | `research/andy/README.md`, `research/andy/gpt_zero_shot_test.zip`, `.gitignore` |
| `tomi/box-to-mask` | `5b8a4f1` 2026-10-06 (Moyinoluwa Ogunde, ký tên báo cáo "Tomi Ajibola") | `tomi_box_to_mask/`: `docs/E1_report.md` + `.pdf`, `docs/candidate_datasets.md`, `notebooks/E1_v2.ipynb`, `E1b_finetune.ipynb`, `kaggle_E1c_figure.ipynb`, `autolabel/` (loader, segmenter, crop, metrics), `scripts/make_team_splits.py`, `splits/manifest_v3.json` + `README_v3.md` |
| `akshita` | 5 commit 07–10/10 "Add files via upload" (akshitatakk) | `notebooks/Dataset_Exploration.ipynb`, `AutoLabelModel.ipynb`, `AutoLabelModel2.ipynb`, `Dataset Overview.docx` |

Lệnh xem nhanh khi quay lại: §8.

---

## 2. Mỗi người đang làm gì
### 2.1 Tomi — `tomi/box-to-mask`
- **E1 (zero-shot):** SAM 3 (`facebook/sam3`, `Sam3TrackerModel` qua transformers) nhận **box chuyên gia** → mask, chấm IoU với mask chuyên gia; 976 vết có mask, 3 cáp. Ba cách so: box làm mask 0,384 · SAM 3 0,554 · SAM 3 + cắt về trong box **0,559** (F1 0,673) — V2.
- **E1b (fine-tune):** đóng băng encoder (454M), train **mask decoder 4,22M (0,9 %)**; train cáp 1+2 (616 vết), test cáp 3 (360 vết); ô 512 px; **0,441 → 0,618 (1 epoch) → 0,663 (4 epoch)**, F1 0,567 → 0,770; ~26 phút Colab T4 — V2.
- **Bộ chia nhóm v3** (`make_team_splits.py`, seed `20261003`): 70 / 15 / 15 theo lỗi vật lý (`anomaly_id`), cả 3 cáp; train lồng nhau 10 / 25 / 44 box mỗi lớp (+ `train_100_cap`); val 362 ảnh / 474 box, test 363 / 488 (V0 `manifest_v3.json`).
- **Rà dataset ngoài** (`candidate_datasets.md`): đề xuất trước hết **centreline IoU** cho vết mảnh (theo OmniCrack30k), sau đó corrosion instance segmentation (CC BY 4.0). Chưa tải gì.

### 2.2 Akshita — `akshita`
- **Dataset_Exploration:** thống kê 3 cáp (4.798 ảnh, 2.159 sạch, 856 ảnh nhiều vết), chia train_10 / 30 / 56 + val / test.
- **AutoLabelModel (bản 1):** benchmark trên 200 ảnh (DEV 100 + TEST 100): GDINO / OWLv2 hỏi bằng chữ, DINOv2 few-shot K = 2 / 10 / 50, tiling, CLIP / DINOv2 phân loại, Qwen2-VL-2B hỏi ảnh có lỗi, gộp WBF, SAM 2 các cỡ. Số đáng chú ý (V0 output notebook): AP50 tìm box ~0,02–0,20; SAM 2 từ box chuyên gia mIoU ~0,50–0,54; cả chuỗi end-to-end mIoU ~0,16; 54 vết / 100 khung: trúng IoU ≥ 0,5 **28 %**, sót hẳn **59 %**.
- **AutoLabelModel2:** chia lại (cụm vết nối nhau bằng disjoint-set, ~60 / 20 / 20; train_10 / 25 / 50 bằng bộ tối ưu nhiều mục tiêu), rồi **Qwen2-VL-7B + LoRA** (4-bit trên T4; một lần OOM). Đánh giá test_gold 981 ảnh bằng checkpoint train_10: **AP / AR = −1,000 mọi dòng** → pycocotools không ghép được dự đoán nào (nhiều khả năng parse output Qwen hỏng hoặc lệch `category_id`). Không có số dùng được.

### 2.3 James — `main`: chỉ tạo repo. Andy — `van/…`: README + zip thử GPT zero-shot (25/09 – 06/10).

---

## 3. Họ báo cáo thế nào
| | Tomi | Akshita |
|---|---|---|
| Dạng | `E1_report.md` + PDF, README thư mục, README bộ chia | Notebook; `Dataset Overview.docx` mô tả cách chia |
| Có | tóm tắt · phương pháp · bảng theo cáp / lớp / ngưỡng · 2 hình · hạn chế · việc tiếp · thuật ngữ (zero-shot / fine-tune / few-shot) | output notebook (bảng in ra, vài hình) |
| Thiếu | CSV kết quả + trọng số chỉ ở Drive; notebook xoá output → **không kiểm lại số được**; hình định tính "pending"; bảng theo lớp của bản 4 epoch chưa chạy | văn bản kết luận; commit không mô tả; **số docx lệch notebook** (train_10: docx 26 ảnh / 72 box ↔ notebook 31 / 71; train_25: 66 / 175 ↔ 81 / 176; train_50: 158 / 362 ↔ 194 / 368); kết quả hỏng không được ghi |
| Đánh giá | tốt nhất nhóm — viết cho người đọc, nêu cả điều chưa được | chưa đủ để người khác dùng lại |

---

## 4. So với LVL (Andy)
| | Tomi | Akshita | Andy (LVL) |
|---|---|---|---|
| Khâu | box → mask (+ fine-tune) | tìm box / phân loại, thử Qwen-7B LoRA | cả chuỗi: GPT / Qwen tìm vết → SAM 3 mask → CVAT sửa → train model riêng (Stage 2) |
| Dữ liệu | Hydro | Hydro | Hydro **+ LineVue (dữ liệu khách)**, gold LineVue v1 tự dựng (50 ảnh / 188 vết) |
| Cỡ mẫu đo | 976 vết; test 360 vết cáp 3 | 200 ảnh (bản 1) | Hydro 20 ảnh (8 vết có mask); LineVue 50 ảnh |
| Số chính | 0,559 · 0,441 → 0,663 (V2) | AP50 ~0,1–0,2; Qwen-7B hỏng | GPT hỏi mở + box F1 0,69 (Hydro) / 0,44 (LineVue); SAM 3 từ box chuyên gia 0,483, từ box GPT 0,425, từ điểm 0,137; dải cáp ×2: 29 → 58 vết; GPT sót 130 / 188 (V0, RPT-022 v0.18) |
| Team thấy được | có | có | **gần như không** |

**Khớp nhau:** box tốt hơn điểm và SAM 3 vẽ mask khá từ box (LVL + Tomi cùng chiều; mẫu Tomi lớn hơn nhiều); **vết mảnh / nhẹ là khó nhất** (Tomi: spaced strand light, long scratch light; LVL: GPT sót vết nhỏ / mờ / khe sợi). **Bù nhau:** Tomi có fine-tune decoder mà LVL chưa có; LVL có khâu **tìm box** (GPT + dải cáp) mà Tomi ghi rõ chưa làm ("Boxes are given, not predicted").
**Không xếp hạng được:** các số đo trên những tập khác nhau (§6) — chỉ so được chiều.

---

## 5. Phân tích sâu Tomi — vì sao 0,559 và 0,441 → 0,663 (đọc từng dòng code, V0)
### 5.1 Zero-shot 0,559 — 4 yếu tố (xếp theo đánh giá ảnh hưởng)
1. **Gợi ý là box chuyên gia** — đã khoanh đúng đầu / cuối vết; SAM 3 chỉ còn tách vết khỏi nền trong box.
2. **Cắt ô vuông + phóng** (`CropSegmenter`, `E1_v2` ô 14): ô = **6× cạnh dài box**, tối thiểu 256 px, luôn vuông, chạm mép thì dịch chứ không thu; phóng lên ~1024 rồi mới vào SAM 3; mask thu về và dán lại khung gốc → vết luôn ~1/6 cạnh ảnh vào (~170 px), **không méo**. LVL EXP-037 chạy nguyên khung → SAM 3 ép 1920×1080 về 1008×1008 (ngang nén ~1,8× so dọc — RPT-021 §3c). Chính Tomi đo: cùng cáp 3, ô 1024 = 0,520, ô 512 = 0,441 → riêng độ phân giải ~0,08.
3. **Chọn mask theo `iou_scores` cao nhất** khi SAM 3 trả nhiều mask (`segmenter.py` `_split`). LVL đặt `multimask_output=False` cho box.
4. **Cắt về trong box, rỗng thì dùng box** (`ClipToBox`): chỉ +0,005, tác dụng là làm sàn.
Cách tính: trung bình theo từng annotation trên 976 khung — video 10 hình / giây nên 976 khung chỉ ứng với số vết vật lý ít hơn nhiều; lớp spaced strand light (214) chi phối.

### 5.2 Fine-tune 0,441 → 0,663 — `E1b_finetune.ipynb`
| Ô | Nội dung |
|---|---|
| 8 | Dataset CableInspect-AD zip ~12 GB (URL Hydro-Québec; licence CC BY-NC-SA 4.0) |
| 17 / 19 | `Sam3TrackerModel` + `Sam3TrackerProcessor` `facebook/sam3`; đóng băng tất cả, mở khoá module tên chứa "mask" + "decoder" (4,22M / 458,3M) |
| 21 | Train = mọi mask `cable_1_seg.json` + `cable_2_seg.json` (616); test = `cable_3_seg.json` (360); mỗi mẫu cắt ô 6× box (≥ 256 px) → resize **512 × 512** |
| 25 | `evaluate` — đo **mốc 0,441** trước khi train; output lấy **`m[:, :1]` (mask số 0)**, sigmoid > 0,5, cắt về trong box |
| 27 | Vòng train: 1 mẫu / bước, gộp 4 bước, AdamW lr 1e-4, fp16, loss **BCE + Dice** trên mask số 0; lưu riêng trọng số decoder. Code trên GitHub để `EPOCHS = 1` — bản 4 epoch (0,663) Tomi sửa tay, không lưu |
| 29 | Đo lại cáp 3 sau train |
**Vì sao tăng:** encoder đã "thấy" vết; decoder học **chỗ đặt đường biên theo quy ước chuyên gia Hydro** (spaced strand = khe giữa sợi; long scratch = đường mảnh) thay vì kiểu "tô cả vật" của SAM 3. Khớp bằng chứng: vết nhẹ +0,212 > vết nặng +0,122; epoch 1 +0,177, ba epoch sau chỉ +0,045.

### 5.3 Rủi ro Tomi chưa nêu
| Rủi ro | Chi tiết | Hệ quả |
|---|---|---|
| **Mốc 0,441 có thể thấp oan** | E1 chọn mask `iou_scores` cao nhất; E1b lấy mask số 0 cả khi đo mốc lẫn khi train | một phần +0,22 có thể là "dạy mask số 0 thành mask tốt"; cần đo lại mốc có chọn `iou_scores` |
| Chọn epoch trên chính test | không có val; 4 epoch chọn khi nhìn cáp 3 | 0,663 hơi lạc quan |
| 1 lần chạy, 1 cách chia | không seed khác, không xoay cáp | không có khoảng tin cậy (Tomi có ghi) |
| Báo cáo ≠ code | báo cáo: "split by `anomaly_id`"; code: chia theo cáp (`cab == 3`) | vẫn không rò (cáp khác nhau) nhưng mô tả sai |
| Không kiểm lại được | notebook xoá output; CSV / trọng số trên Drive | số chỉ V2 |

---

## 6. Cách chia dữ liệu — V0 ([results/split_check.txt](results/split_check.txt), [results/split_check2.txt](results/split_check2.txt))
**Hydro gốc không có bảng chia** (`readme.txt` không nhắc train / val / test). Bảng LVL `data/share/LVL-DS-001_hydro_split_v1/hydro_split_seed0.csv` (đã gửi nhóm, #64):

| Phần | Khung | Lỗi vật lý | Mask chuyên gia |
|---|---|---|---|
| train | 2.514 | 128 | 613 |
| **val** | **579** | **29** | **101** |
| test | 790 | 35 | 200 |
| excluded | 915 | 1 | 58 |

**Bốn cách chia đang tồn tại:**
| | Đơn vị | Tỉ lệ | Val | Dùng cho |
|---|---|---|---|---|
| LVL `hydro_split_seed0` | lỗi vật lý (tiền tố cáp) | khung 2.514 / 579 / 790 | có | LVL EXP, gói gửi nhóm |
| Tomi v3 | lỗi vật lý (`anomaly_id`) | 70 / 15 / 15 → 135 / 29 / 29 lỗi | có (474 box) | train detector nhóm |
| **Tomi E1b** | **cáp** | 616 / 360 mask | **không** | fine-tune decoder |
| Akshita | cụm vết nối nhau | ~60 / 20 / 20 | có (1.205 box) | Qwen-7B LoRA |

**E1b × bảng LVL:** train 616 mask = 393 train + **57 val + 128 test** + 38 excluded; test 360 mask cáp 3 = **224 train** + 44 val + 72 test + 20 excluded. **E1b × v3:** 360 mask cáp 3 = 187 train v3 + 101 val + 72 test.
**Đã kiểm, không phải lỗi:** `anomaly_id` không trùng giữa 3 cáp (cáp 1 từ `000`, cáp 2 từ `039`, cáp 3 từ `080`; 193 vết) → v3 trộn 3 cáp không tiền tố vẫn đúng.

**Hệ quả:**
1. **E1b tự nó hợp lệ** — cáp 3 chưa thấy khi train; chia theo cáp còn là phép thử "thiết bị mới" khó và trung thực (điểm cộng).
2. **Dùng lại trọng số decoder E1b để chấm trên val / test LVL (hoặc v3) → rò dữ liệu**, số cao hơn thật. Muốn dùng → train lại decoder chỉ trên phần train của bảng chia đã chốt.
3. **Ba tập test khác nhau** (E1b 360 mask · LVL 790 khung / 35 lỗi · v3 488 box / 29 lỗi) → không so trực tiếp được (vd 0,663 Tomi ≠ cùng thước với 0,483 LVL).
4. **Đề xuất cho nhóm:** chốt **một** bảng chia theo lỗi vật lý (LVL hoặc v3); mọi thí nghiệm train — kể cả fine-tune decoder — nằm trong phần train của bảng đó; thí nghiệm chia theo cáp ghi rõ là phép đo riêng.

---

## 7. Ý nghĩa cho LVL — đề xuất (chưa làm; cần README EXP / FID + Andy duyệt)
| # | Đề xuất | Vì sao | Chi phí |
|---|---|---|---|
| P1 | `sam3_run`: bước **cắt ô vuông 6× quanh box → phóng ~1008** trước SAM 3, chấm lại H20 (box chuyên gia + box GPT) | khoảng cách 0,483 ↔ 0,559 nhiều khả năng do nguyên khung bị méo + không phóng (§5.1) | CPU / GPU nhỏ, không tiền |
| P2 | Đo lại với chọn mask theo `iou_scores` (multimask) cho box | yếu tố 3 §5.1 | nhỏ |
| P3 | Fine-tune decoder SAM 3 — **chỉ khi** có đủ mask chuyên gia LineVue, train trong phần train của bảng chia LVL | học quy ước vẽ của khách; Tomi ghi rõ không chuyển được sang thiết bị khác | GPU ~30 phút / lần |
| P4 | Centreline IoU cho vết mảnh (spaced strand, long scratch) cạnh mask IoU | IoU thường phạt oan vết mảnh | nhỏ |
| P5 | Đưa bản tóm tắt kết quả LVL (từ bộ RPT-022 v0.18, không phần nội bộ) lên branch `van/…` | nhóm hiện không thấy việc Andy làm | Andy quyết + cổng riêng tư §15.5d |
| P6 | Nhắc nhóm (qua Andy): Akshita sửa phần chấm trước khi chạy lại Qwen-7B; Tomi đo lại mốc E1b có chọn `iou_scores`; nhóm chốt một bảng chia | §2.2, §5.3, §6 | Andy quyết |

---

## 8. Khi quay lại — làm tiếp từ đâu
1. **Cập nhật repo nhóm** (Andy tự chạy — repo ngoài LVL): `git -C D:\cv-auto-labeling-tool-26f fetch origin` → `git -C D:\cv-auto-labeling-tool-26f ls-remote --heads origin` (branch mới?).
2. **Xem có gì mới mà không checkout:** `git -C D:\cv-auto-labeling-tool-26f log origin/<branch> --since=2026-10-22 --format="%h %ad %an | %s" --date=short` · đọc tệp: `git -C D:\cv-auto-labeling-tool-26f show origin/<branch>:<đường dẫn>` · tìm chữ: `git -C D:\cv-auto-labeling-tool-26f grep -n "<từ>" origin/<branch>`. Lưu ý: ô tìm kiếm GitHub chỉ tìm branch `main`.
3. **Chạy lại kiểm đếm chia dữ liệu** (cần `data/raw/cableinspect_ad` + bản clone đã fetch): `python docs/records/reports/LVL-RPT-023_20261022_REVIEW_REPO_NHOM_CV_AUTO_LABELING/split_check.py` và `split_check2.py` (chỉ đọc).
4. **Câu cần trả lời lần sau:** Tomi đã đo lại mốc E1b có chọn `iou_scores` chưa? bảng theo lớp bản 4 epoch + hình định tính? Akshita sửa chấm Qwen-7B chưa? nhóm chốt bảng chia nào? Có ai dùng decoder E1b trên val / test LVL không (rò)?
5. **Việc LVL liên quan:** P1–P4 §7 → viết README EXP trước (Andy duyệt), không làm thẳng.
Link nhanh: [E1_report.md mục 4](https://github.com/ProbablyJames24700/cv-auto-labeling-tool-26f/blob/tomi/box-to-mask/tomi_box_to_mask/docs/E1_report.md#4-results-fine-tuned) · [E1b_finetune.ipynb](https://github.com/ProbablyJames24700/cv-auto-labeling-tool-26f/blob/tomi/box-to-mask/tomi_box_to_mask/notebooks/E1b_finetune.ipynb) · [manifest_v3.json](https://github.com/ProbablyJames24700/cv-auto-labeling-tool-26f/blob/tomi/box-to-mask/tomi_box_to_mask/splits/manifest_v3.json)

## Lịch sử
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-22 | Tạo từ trao đổi sáng 22/10 (Andy #1389–#1393): đọc 4 branch repo nhóm, so sánh Tomi / Akshita / LVL, phân tích sâu E1 / E1b, đếm chia dữ liệu V0 (split_check.py / split_check2.py) |
