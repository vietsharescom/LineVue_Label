# LVL-REF-007 — Nguồn tìm được + bộ từ khoá tìm kiếm: chuẩn phân loại hư hại dây dẫn, dataset, quy trình gold
ID: LVL-REF-007 | Version: v0.3 | Status: DRAFT | Date: 2026-10-27
Nguồn: tìm kiếm web phiên SES-20261027-03 (Andy #2050 "search tìm nguồn … cho tôi từ khoá nếu Claude không vào được"); **V1** = Claude mở / đọc tệp gốc trong phiên (PG&E TD-1001M tr. 22, PDF tại `LVL-REF-007/goc/`); **V2** = tóm tắt kết quả tìm kiếm, chưa đọc toàn văn | Thẻ: chuẩn ngành, mức nghiêm trọng, dataset, gold, đồng thuận nhãn, Class Card v1.6 (RPT-035 Phụ lục A)

## 1. Tóm tắt (điều cần nhớ)
- **Tìm được nguồn có ngưỡng số thật cho dây dẫn (V1):** sổ tay **PG&E TD-1001M** *Electric Transmission Preventive Maintenance Manual* (rev 05, 31/08/2020), bảng mã ưu tiên tr. 22 (PDF tr. 28) — áp cho **Conductor-Steel / Conductor-Wood / Shield wire / Jumpers / Ground wire**:
  | Mã | Thời hạn sửa | Điều kiện dây dẫn (nguyên văn) |
  |---|---|---|
  | **A** | ngay | *Corrosion > 50 % material loss* · *Gunshot > 40 % of strands broken* · ***Arcing*** · tie wire hỏng (dây không nằm đúng rãnh sứ) |
  | **B** | 3 tháng | ***Broken strands and out-of-lay strands (e.g., gunshot) 15 – 40 %*** · *Corrosion 40 % – 50 % material loss* · *Twisted bundled conductor* · khoảng cách an toàn |
  | **E** | 12 tháng | *Corrosion 10 – 40 % material loss* · ***Broken strands and out-of-lay strands 5 – 15 %*** · *Conductor kinked / pinched at clamp* · võng không đều · rung |
  → **Cơ sở thực hành của chủ lưới** cho mức nghiêm trọng 3 tham số Kinectrics: **damage / bird caging** (sợi đứt + sợi lệch lớp theo **% số sợi**: 5–15 / 15–40 / > 40 %) · **corrosion** (theo **% mất vật liệu**: 10–40 / 40–50 / > 50 %) · **overheating** (**arcing = sửa ngay**). Giới hạn: % số sợi và % mất vật liệu là **của cả dây** — ảnh một phía chỉ thấy sợi lớp ngoài → cần quy ước ước lượng (V3).
- **SCE TIMP** (Southern California Edison): kiểm tra chi tiết *"close-proximity assessment … to identify broken, missing or worn conductors"* (V1 tr. 29); **V1 — PDF tr. 48, trang in 5–4, mục IN-5 "Inspection and Maintenance Guidelines" (hiệu lực 17/12/2021), checklist "5. Conductors":** *"Signs of bird-caging, broken strands, corrosion, burn / flash / arc mark on wires or splices"*; cùng trang (phần phụ kiện): *"Signs of abnormal wear, vandalism, or broken / damaged strands"* · *"Contamination"* · *"Old or new flashovers"* — **gần trùng 7 tham số Kinectrics** (hình: `goc/SCE_TIMP_trang48_dau_hieu_day_dan.png`); sửa trong 72 giờ cho một số điều kiện, mức ưu tiên theo ma trận rủi ro.
- **CIGRE (trả phí, V2):** **TB 905** (2023) *Sustainability of OHL conductors and fittings — conductor condition assessment and life extension, Vol. 1* — cơ chế lão hoá, **phân loại ăn mòn**, thử nghiệm dây cũ · **TB 708** (2017) *Guide on repair of conductors and conductor-fitting systems* — **các loại hư hại phổ biến** + cách sửa · **WG B2.94** (đang làm) — *damage classification Types 1–4* cho dây nhiệt độ cao (ToR công khai).
- **Không tìm thấy dataset ảnh công khai** về hư hại dây dẫn **đã vận hành, cận cảnh, nhãn chuyên gia** ngoài CableInspect-AD (phòng thí nghiệm). Gần nhất: arXiv 2311.00979 (287 ảnh đường dây, 87 có lỗi — chưa rõ tải được) · MPCD / PowerLine-MTYOLO (drone, sợi đứt) · PTL-AI Furnas (drone, phụ kiện).
- **Gold / đồng thuận (V2):** dataset lỗi công nghiệp mở (arXiv 2512.24160): 23 người gán chuyên gia 5–15 năm QC, **3 tầng** (người gán → người rà → hội đồng ≥ 3), **Cohen κ 0,87 (lớp) / 0,81 (vùng)**, từ điển thuật ngữ > 500 mục · VISION (arXiv 2306.07890): tập luyện tới khi đồng thuận đạt, ranh giới mơ hồ gắn cờ cho người khác kiểm · đồng thuận mask đo bằng **Dice / Hausdorff**, không dùng κ · quy tắc thực hành (blog nhà cung cấp): κ < ~0,8 → hướng dẫn còn mơ hồ.

## 2. Dùng cho
RPT-035 Phụ lục A §A0 (cơ sở ngưỡng mức) · R3 / R3.5 (từ khoá tìm mẫu) · R4 (quy trình gold nội bộ — QĐ 159; chỉ số đồng thuận κ / Dice) · câu hỏi CONS-050 Q2.1 / Q2.4. **Chưa là quyết định** — đổi ngưỡng trong Phụ lục A = Andy duyệt.

## 3. Nội dung
### 3.1 Nguồn đã tìm (theo nhóm)
| Nhóm | Nguồn | Nội dung liên quan | Mức | Truy cập |
|---|---|---|---|---|
| Sổ tay chủ lưới | [PG&E TD-1001M (2020)](https://www.pge.com/assets/pge/docs/outages-and-safety/outage-preparedness-and-support/td-1001m-etpmm.pdf) | bảng mã ưu tiên A / B / E / F cho dây dẫn (§1); job aid **TD-1001M-JA14** (*Identifying Levels of Damage and Condition of Splices*), JA07, JA04 — **chưa có trong tệp**, cần tìm riêng | **V1** | miễn phí — `goc/PGE_TD-1001M_…pdf` + hình tr. 22 |
| Sổ tay chủ lưới | [SCE TIMP](https://www.sce.com/sites/default/files/AEM/Supporting%20Documents/2023-2025/Transmission%20Inspection%20and%20Maintenance%20Program%20(TIMP).pdf) | checklist **"5. Conductors"** tr. 5–4 (PDF tr. 48): bird-caging, broken strands, corrosion, burn / flash / arc mark; kiểm tra chi tiết tr. 29 | **V1** | miễn phí — `goc/SCE_…pdf` |
| Sổ tay chủ lưới | [Joint New England Transmission Owner — Asset Condition Process Guide (2024 draft)](https://www.iso-ne.com/static-assets/documents/100010/2024_04_25_pac_asset_condition_process_guide_draft.pdf) | liệt kê sợi đứt trong điều kiện báo cáo | V2 | miễn phí |
| Sổ tay sửa chữa | [PLP Transmission Line Repair Manual EN-TM-1000-5 (2017)](https://plp.com/images/pdfs/Energy/Transmission/EN-TM-1000-5_TransmissionManual.pdf) | nguyên nhân, loại hư hại, kiểm tra + đánh giá, phục hồi; mỏi rung gần kẹp / tạ | V2 | **đã có** `LVL-REF-004/goc/04_Preformed_…pdf` |
| Quy định | [USDA RUS 1724D-106](https://www.rd.usda.gov/files/UEP_Bulletin_1724D-106.pdf) · [USDA RUS 1728F-810](https://www.rd.usda.gov/files/UEP_Bulletin_1728F-810.pdf) | điều kiện thay dây; dây *kinked, twisted, abraded, birdcaged, flattened* không được để lại (thi công) | V2 | miễn phí |
| CIGRE | [TB 905 (2023)](https://www.e-cigre.org/publications/detail/905-sustainability-of-overhead-line-conductors-and-fittings-conductor-condition-assessment-and-life-extension-volume-1-state-of-the-art.html) · [TB 708 (2017)](https://www.e-cigre.org/publications/detail/708-guide-on-repair-of-conductors-and-conductor-fitting-systems.html) · [WG B2.94 ToR](https://www.cigre.org/userfiles/files/News/2024/TOR-WG%20B2_94_Inspection%20after%20installation,%20maintenance%20and%20end%20of%20life%20of%20high%20temperature%20conductors%20and%20fittings-rev1(1).pdf) · [TB 916](https://www.e-cigre.org/publications/detail/916-correct-handling-of-fittings-and-conductors-for-overhead-lines.html) | phân loại ăn mòn · loại hư hại phổ biến · phân loại Types 1–4 (dây nhiệt độ cao) | V2 | **trả phí** (e-cigre) — Andy quyết |
| Chuẩn ngành gần | ISO 4309:2017 (cáp thép cẩu) | sợi đứt theo chiều dài, giảm đường kính, ăn mòn, biến dạng | V2 | **trả phí** |
| Hydro-Québec | [Mila — AI-powered inspections, Hydro-Québec case study](https://mila.quebec/en/news/ai-powered-inspections-hydro-quebec-case-study) · [LineScout](https://hydroquebec.com/robotics/transmission-solutions-linescout.html) | CableInspect-AD (IREQ) 7 lỗi nhiều mức; LineScout 4 camera + hồng ngoại + LineCore ăn mòn; sợi đứt dưới kẹp bằng X-quang (đang phát triển) | V2 | miễn phí |
| Dataset | [arXiv 2311.00979](https://arxiv.org/pdf/2311.00979) | 287 ảnh đường dây, 87 có lỗi (vỡ cách điện do sét, đứt dây) | V2 | xem mục data availability |
| Gold / đồng thuận | [arXiv 2512.24160](https://arxiv.org/pdf/2512.24160) · [VISION arXiv 2306.07890](https://arxiv.org/pdf/2306.07890) · [IMA++ arXiv 2512.21472](https://arxiv.org/pdf/2512.21472) | quy trình 3 tầng, κ 0,87 / 0,81; luyện tới khi đồng thuận; Dice / Hausdorff cho mask | V2 | miễn phí |

### 3.2 Bộ từ khoá cho Andy (nơi Claude không vào được / cần đăng nhập / trả phí)
**A. Chuẩn và tiêu chí mức nghiêm trọng (ngưỡng sửa chữa)**
| Kho | Từ khoá (dán nguyên) |
|---|---|
| Google (lọc PDF) | `"conductor" "broken strands" "priority" maintenance manual filetype:pdf` · `"out-of-lay strands" conductor inspection` · `"bird caging" conductor inspection criteria utility` · `transmission line "condition assessment" conductor "visual" "severity" filetype:pdf` · `"TD-1001M-JA14"` · `"conductor damage" "percent of strands" repair sleeve armor rod criteria` |
| e-cigre.org (đăng nhập / mua) | `TB 905` · `TB 708` · `TB 916` · `B2.94 damage classification` · `conductor condition assessment visual` · `aged conductors corrosion classification` |
| EPRI (epri.com, cần tài khoản thành viên) | `Overhead Transmission Inspection, Assessment, and Rating Guidelines` · `conductor field guide damage` · `ACSR corrosion assessment` · `transmission line inspection field guide` |
| IEEE Xplore | `"overhead conductor" visual inspection damage classification` · `IEEE guide inspection overhead transmission line conductor` · `ACSR conductor deterioration assessment` |
| ISO / chuẩn quốc gia | `ISO 4309:2017` (cáp thép) · `AS 2759` (cáp thép, Úc) · `ASME B30.30` (wire rope) |
| Chủ lưới công bố (rate case / hồ sơ quản lý tài sản) | `"asset condition" conductor "broken strands" transmission "inspection program" pdf` · `"conductor replacement" "condition assessment" rate case` · `Transgrid conductor condition OER` · `Hydro One conductor condition assessment` |

**B. Dataset ảnh dây dẫn / cáp**
| Kho | Từ khoá |
|---|---|
| Google Dataset Search · Kaggle · Zenodo · Mendeley Data · IEEE DataPort | `power line conductor defect dataset` · `transmission line broken strand dataset` · `overhead conductor surface defect images` · `aged conductor surface images` · `power cable strand damage dataset` · `inspection robot conductor images` |
| Roboflow Universe | `broken strand` · `conductor damage` · `power cable damage` · `strand break` · `bird caging` · `cable corrosion` · `overhead line defect` |
| GitHub / Papers with Code / Hugging Face | `PowerLine-MTYOLO` · `MPCD power cable` · `CableInspect-AD` · `InsPLAD` · `PTL-AI Furnas` · `power line inspection dataset` |
| Google Scholar | `"broken strand" detection dataset UAV` · `"loose strand" transmission line deep learning` · `conductor "aging" image classification` · `"inspection robot" conductor defect detection images` · `arc damage conductor image` |

**C. Gold / quy trình gán nhãn / đồng thuận**
| Kho | Từ khoá |
|---|---|
| Google Scholar · arXiv | `defect annotation guideline inter-annotator agreement` · `"defect severity" annotation protocol` · `ordinal severity inter-rater reliability` · `industrial defect dataset expert annotation protocol` · `label noise industrial inspection consensus` · `single annotator test-retest reliability image annotation` |
| Chuẩn chất lượng dữ liệu | `ISO/IEC 25012 data quality model` · `ISO/IEC 5259 data quality for analytics and machine learning` |
**Lưu ý:** mỗi tệp tải về → đặt vào `_inbox/` (AIMS §13.3) → Claude lập REF / thẻ DS; dataset có licence → Andy quyết trước khi đưa vào `data/raw/` (L4).

### 3.3 Định nghĩa 7 loại + mức của Hydro-Québec — trang dữ liệu mở (Andy #2053 dán nguyên văn từ [hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor/](https://www.hydroquebec.com/documents-data/open-data/images-defects-electrical-conductor/); V1 — trang chính thức, Andy "định nghĩa rất hay, học từ họ rồi tìm liên quan")
> The seven defect categorization values [category_id] that we define are also classified according to a grading level specific to each category as follows:
> **[1-Melted strands]** Superficial: The strands are still distinct. · Partial: The strands are fused. The lower layer is visible, but the electrical continuity of the strand remains, even if it is deformed. · Deep: A strand is severed by melting. The strands of the lower layer are generally visible.
> **[2-Deposits]** Slight: The cable is stained, but the individual strands are still discernible. · Major: The cable is stained, and it is difficult, if not impossible, to perceive the strands.
> **[3-Broken strands]** Partial: The strand is damaged, but not completely severed. · Complete: The strand is completely severed, but still in place. · Protruding: The strand is severed and has moved. It is sticking out of the conductor.
> **[4-Spaced strands]** Slight: Presence of slight spreading, without being able to make out the strands of the lower layer. · Major: The strands of the lower layer are discernible.
> **[5-Crushing]** Slight: Presence of crushing less than the width of a strand. · Major: Presence of crushing larger than the width of a strand.
> **[6-Long scratch]** (scratches along the electrical conductor) Slight: Presence of a scratch whose width is less than one third (1/3) of a strand. · Major: Presence of a scratch wider than one third (1/3) of a strand.
> **[7-Twisted strands]** Slight: Presence of deformation less than the width of a strand. · Major: Presence of deformation greater than the width of a strand.

**Đối chiếu nhanh với bảng S1 bài báo CableInspect-AD (V1, RPT-035 §3) — cùng tổ chức, khác bản:**
| Trang dữ liệu mở | Bài báo (S1) | Khác biệt quan trọng |
|---|---|---|
| Melted strands (superficial / partial / deep) | Welded strand (cùng 3 mức) | tên "melted" rõ cơ chế **chảy do nhiệt** → khớp `overheating` Kinectrics |
| **Deposits: slight = cáp bị ố, vẫn thấy sợi · major = ố, khó / không thấy sợi** | Deposit: light / important theo **bề rộng một sợi** | trang đo theo **mức che khuất sợi** — **hợp với mảng bẩn / mốc lan toả** (vấn đề mold / deposit của LineVue) hơn bài báo |
| Broken strands (partial / complete / protruding) | Broken (partial / complete / extracted) | "protruding" = sợi đứt **chĩa ra** → `bird_caging` / popped strands |
| Spaced strands (thấy lớp dưới hay không) | Spaced (light / important) | giống |
| Crushing (< / > bề rộng sợi) | Crushed | giống |
| Long scratch (< / > ⅓ sợi) | Long scratch | giống |
| **Twisted strands** (< / > bề rộng sợi) | **Bent strand** | tên khác, cùng ngưỡng |
**Gợi ý cho Phụ lục A (chưa áp — phiên sau):** dùng mức "ố — còn / không còn thấy sợi" của trang này cho lớp phụ `surface_dirt` (thay box từng mảng) và làm tiêu chí phân biệt `deposit` / `surface_dirt`; đổi `damage/bent` → "twisted" theo trang. **Việc tiếp (#2053):** tìm tài liệu trích / dùng định nghĩa này (từ khoá: `"Melted strands" "Spaced strands" "Twisted strands" conductor`, `CableInspect-AD severity grading`, `Hydro-Québec IREQ conductor defect classification`).

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.3 | 2026-10-27 | Andy #2053: §3.3 định nghĩa 7 loại + mức Hydro-Québec **trang dữ liệu mở** (nguyên văn Andy dán) + đối chiếu bảng S1 bài báo (melted ↔ welded, twisted ↔ bent, deposit theo che khuất sợi) — "tìm liên quan" chuyển phiên sau |
| v0.2 | 2026-10-27 | Andy #2051 "trang nào": SCE TIMP checklist dây dẫn = **PDF tr. 48 / trang in 5–4, IN-5** (V2 → V1) + hình `goc/` |
| v0.1 | 2026-10-27 | Tạo (Andy #2050): 5 hướng tìm web + đọc V1 PG&E TD-1001M tr. 22 (bảng mã ưu tiên dây dẫn) + SCE TIMP tr. 29; PDF + hình vào `goc/` (gitignore); bộ từ khoá A / B / C theo kho |
