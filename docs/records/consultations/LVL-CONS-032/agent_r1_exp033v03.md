# Agent phản biện độc lập — EXP-033 v0.3 + rubric r2 + FID-014 v1.1 (Andy #896, 2026-10-18)
> Nguyên văn báo cáo của agent (Claude subagent, chỉ đọc, không mở ảnh, không đọc `hold` / `test`). Lưu không sửa nội dung; Claude kiểm V0 ở CONS-032 §2f.

Đã đọc đủ README v0.3, rubric r2, FID-014 v1.1, CONS-032, `label_audit.py` + test, `linevue_cable_mask.py`, DS-002, EXP-022, EXP-031, và `exp033.py` (đã có trong repo, chưa track, mới có `roles --dry`). Có chạy `exp033.py roles --dry` + vài lệnh đếm tổng chỉ trên `split == "train"` — tất cả chỉ đọc (`-B`, không ghi tệp), không mở ảnh, không in dòng `hold` / `test`. **Kết luận chính: chưa nên `roles --lock`** — `exposed` đang sót toàn bộ ảnh `old_video` / `old_defect` mà Andy đã xem qua ảnh ghép, nên 18 / 49 nhóm Gold rút thử là nhóm đã lộ (C1).

## A. Mâu thuẫn giữa 3 tài liệu
1. Trạng thái README: dòng 2 "APPROVED" nhưng dòng 6 vẫn ghi "**v0.3 DRAFT**".
2. Rubric dòng 3 trỏ "FID-014 v1.0" và "README EXP-033 v0.2" (hiện hành là v1.1 / v0.3).
3. "Trước" vs "song song": FID §8.2 (dòng 100) "Chấm điểm **trước**, niêm phong"; README §2.6 (dòng 69) "Chạy **song song** lúc Andy xem đợt 0 (GPU sau EXP-025)"; C2 chỉ đòi hash "trước đợt 0 **mở điểm**" → lợi ích CONS-032 §2e ("hash có thời điểm trước khi xem") mất. Số bước cũng đảo: FID bước 2 = chấm, bước 3 = đợt 0; README bước 2 = đợt 0, 3a/3b = chấm.
4. Phụ thuộc bị sót: đợt 0 hiển thị "ảnh gốc + dải cáp phóng to" (README dòng 74) — ảnh anomaly `train_fit` chưa có crop → **3a phải xong trước `batch0`**; README không ghi.
5. Nhóm điều tra là `calib`: README §2.8 (dòng 80) cho Andy "xem cả nhóm" 3 nhóm lẫn nhãn, nhưng dry-run: 1 / 3 nhóm (24 ảnh: 17 anomaly / 7 good) có vai trò **`calib`** (`assign_roles` xét calib trước exposed — `label_audit.py` dòng 87–90); `ALLOWED["review"]` không có `calib` → RoleGuard từ chối. Đồng thời 58 ảnh good đặt ngưỡng FID-012 có ảnh từ một nhóm nghi lẫn nhãn.
6. `near_duplicate_exposed` (README dòng 43) nhưng câu sau "**không** mở rộng sang nhóm khác" → trạng thái không có định nghĩa.
7. U2 vs `visually-hard`: rubric §3 (dòng 27–28) gắn `visually-hard` cho ca U2 (chưa quyết); rubric §5 (dòng 45) + FID §4 định nghĩa `visually-hard` = lỗi tinh vi thật / biến thể hợp lệ (đã quyết) → yield ca biên trộn với Uncertain, trái FID §6.
8. U4 "bất đồng" người xem một mình lượt đầu không chọn được — là trạng thái hệ thống khi xem lại / phân xử.
9. Rubric dòng 17 lấy ví dụ Good từ nhóm `inspection_09:a000` = nhóm lẫn nhãn.
10. Đợt 0 "≤ 1 ảnh / nhóm" + "KTC bootstrap theo nhóm" → xác suất chọn ảnh ∝ 1 / N_g → đợt 0 cũng cần trọng số kiểu R8 (R8 chỉ áp Gold).

## B. Kiểm số
| Số | Kết luận | Bằng chứng |
|---|---|---|
| 1.579 / 613; 1.283 (586 / 697) + 296 (139 / 157) | đúng | manifest v4 (đếm tổng) |
| 882 mask có sẵn | đúng | EXP-022 dòng 56 |
| "thiếu 697" cho ảnh cần chấm | sai một phần | 697 = tổng anomaly `train_fit`; ảnh cần chấm thiếu **551**; 146 ảnh còn lại thuộc nhóm Gold / calib |
| ~17 phút S0 | đúng phép tính | 21 phút / 882 → 697 ≈ 16,6 phút; 551 ≈ 13 phút |
| ~1.400 ảnh chấm | sai | dry-run **1.281** (708 / 573) |
| AnomalyCLIP ≈ 3,7 s / ảnh, ~85 phút | sai (ước quá cao) | EXP-031 dòng 47 cột thời gian ghi "**(880 ảnh)**" (526 + 58 + 296) → 1.084 s / 880 ≈ 1,23 s / ảnh → ~26 phút / 1.281 ảnh; DINOv2 129 s / 880 → ~3 phút; tổng bước 3 ~**45 phút** |
| κ n = 17 → ± 0,29; n = 50 → ± 0,17 | đúng số học | SE = 0,3 / (0,5 √n); xấp xỉ bỏ phương sai pₑ |
| 84 nhóm lỗi | đúng | — |
| "405 nhóm good" (FID dòng 65) | sai nhẹ | 402 nhóm good thuần; 405 đếm 3 nhóm lẫn nhãn hai lần |
| "nhóm 79 ảnh" | sai nhẹ | lớn nhất 80 ảnh (79 anomaly + 1 good) |
| 819 nhóm toàn bộ | không kiểm | cần đọc `hold` / `test` (luật khoá) |
| calib 58 nhóm | đúng | có 1 nhóm phía anomaly (A5) |
| ảnh ví dụ rubric "9 ảnh" | lệch | máy quét bắt 8 ảnh / 7 nhóm; "`inspection_22` vòng đỏ" không có mã khung |
| "Gold ~100–130 ảnh" (FID dòng 68) | lỗi thời | dry-run sau khi trừ exposed, 0,25 / 0,10: 19 nhóm (59) + 30 nhóm (32) = **91 ảnh**; xem lại 50 ≈ 55 % |
| số dry 0,25 / 0,15 và 0,20 / 0,10 (chưa trừ exposed) | không kiểm lại | — |

## C. Lỗ hổng 3 AI và Claude chưa nêu
1. **[P0] `exposed` sót cả miền `old_video` / `old_defect`.** `scripts/linevue_contact_sheets.py` đã ghép **toàn bộ** 39 ảnh old_defect + 200 ảnh old_video vào `RPT-012/figs/linevue_old_defect_39_1.jpg` và `linevue_old_video_200_[1-5].jpg`; mã ảnh chỉ nằm trong pixel → regex `exp033.py` dòng 26–28 / 51–57 không bắt (dry: exposed thuộc `old_*` = 0). Gold rút thử có **7 / 19 nhóm anomaly old_defect** + **11 / 30 nhóm good old_video**. Sửa: thêm nguồn "chạy lại logic chọn ảnh của mọi script vẽ hình" (contact_sheets, good_suspects, `--qa20` EXP-022, hình EXP-031) + quét mọi `*.csv` / `*.json` dưới `results/` và `figs/` (vd `cable_map_qa20.csv`).
2. **[P0] Nhãn lộ ngay trong ảnh, mã trung tính không che được.** 36 / 36 ảnh cỡ ≠ 1920 × 1080 phần train đều là anomaly old_defect (cỡ lệch, bị cắt, viền đen — DS-002 dòng 43, 86). Chỉ biết lượt đã cho AUROC 0,843; 11 / 17 lượt `train_fit` chỉ một nhãn; old_video toàn good, nền khác hẳn → nhánh "ẩn" + Gold "mù" không thật mù. Sửa: nhánh ẩn / Gold chỉ hiện bgfill / crop + chuẩn hoá cỡ, hoặc loại old_defect khỏi phép thử mù; ít nhất báo riêng lượt một nhãn.
3. **[P1] 4 nhóm anomaly đủ điều kiện (49 ảnh) có π = 0** — `_allocate` làm tròn theo lượt → lượt ít nhóm nhận 0 → 1 / π không phủ quần thể. Sửa: rút hệ thống xác suất đều trong từng phía (sắp theo lượt), hoặc ghi rõ giới hạn phủ.
4. **[P1] Nhật ký làm hỏng niêm phong:** log stdout (`run_exp.py`) không được in điểm từng ảnh; Claude đọc log = mở niêm phong. Hash `SEAL_MANIFEST` ghi vào PROJECT_STATUS (hoặc commit khi Andy cho) trước đợt 0.
5. **[P1] `linevue_cable_mask.py --scope missing` sửa tối thiểu sẽ phá artefact EXP-022:** `tag="full"` ghi đè `cable_map_full.csv` (dòng 80, 108); `boxes_qwen.json` dùng chung bị ghi thêm (84–103); `qa_grid` ghi đè `EXP-022/figs/qa20_cable_mask.png` (27, 204); `--qa20` hiện chọn tất định và kéo ảnh **đề thi** f81744 (dòng 58, CA-021); script **không có RoleGuard** (README dòng 60 "giữ RoleGuard" sai); ra `data/clean/LineVue_v1_cable/`, không phải `cable_mask_extra/`. Ảnh QA20 Claude xem phải vào `exposed` **trước** khi rút `batch0` (hoặc rút `batch0` trước rồi loại khỏi bể QA20).
6. **[P1] Fold OOF nên leave-one-group-out:** nhóm anomaly không vào bộ nhớ → nhóm 80 ảnh không ảnh hưởng fold; nhóm good lớn nhất 12 ảnh. K = 5 làm mỗi fold mất ~20 % bộ nhớ → điểm giữa fold không cùng thang, lệch phân vị trong lượt. kNN leave-one-group-out (che patch của chính nhóm khi truy vấn) chính xác, rẻ, không có `unavailable`. `dev-select` chấm trên bộ nhớ `train_fit`, không cần fold. Bộ nhớ nên loại thêm nhóm lẫn nhãn + ảnh có cờ S0.
7. **[P2]** Ảnh kèm câu hỏi khách (2–3 / câu) chọn sau khi khoá = ảnh lộ thêm → chọn xong + đưa vào `exposed` trước `batch0`, hash ảnh chụp `exposed` vào manifest `batch0`.
8. **[P2]** 6 dấu hiệu rubric r2: (1)–(3), (6) quan sát được; (4) "vẫn thấy khi đổi đoạn" và (5) "khối có viền" cần ảnh mẫu dương / âm từng dấu hiệu + ngưỡng cỡ tối thiểu theo mức phóng (gắn U3); thiếu → ranh giới U3 / U2 / Anomaly vẫn cảm tính.

## D. Ghi chú cho người viết code
- `label_audit.py` thiếu: cờ `exposed` cho cả `train_dev` (hiện chỉ `train_fit`, dòng 87) + cột `exposed` / `mixed_label` trong `roles_csv`; op `mask` / `preprocess` trong `ALLOWED` + quyết Gold có được tạo crop; quy tắc nhóm lẫn nhãn rơi vào `calib`; `gold_images` trả `pi_g`, `m_g`, `N_g` riêng (hiện chỉ `p_image`, dòng 127); seed riêng từng luồng RNG; `sample_round0(eligible, n, seed)` trả π_i; xử lý tầng π = 0.
- `exp033.py`: `roles --dry` in thêm π = 0, số `unavailable`, phân bổ theo miền `old_*` · `roles --lock` ghi `group_role.csv`, `exposed.csv` (đủ cột), `gold_reserve.csv`, `targeted.csv` + sha256, từ chối ghi đè · `batch0` đọc `exposed` đã hash, ≤ 1 ảnh / nhóm, chia hiện / ẩn phân tầng theo nhãn, chép ảnh sang mã ngẫu nhiên, bỏ EXIF, cỡ đồng nhất, `cvat_map.csv` ngoài CVAT, thứ tự `predefined` / xáo · `collect0` chỉ append `decisions_v5r1.jsonl` · `score --sealed` leave-one-group-out, không in điểm, `SEAL_MANIFEST.json`, chạy tiếp được.
- Test nên có: exposed `train_dev` bị loại khỏi `batch0`; ảnh từ contact sheet bị bắt (fixture); không nhóm đủ điều kiện nào π = 0; `gold_reserve` đủ π_g / m_g / N_g + tổng trọng số ≈ N; `batch0` ∩ (`exposed` ∪ `gold` ∪ `calib`) = ∅; tên tệp + metadata CVAT không chứa `anomaly|normal|defect|unspecified|cable_deform`; leave-one-group-out không dùng patch của chính nhóm; `--scope missing` không đụng `cable_map_full.csv` / `boxes_qwen.json` (hash trước / sau); không dòng `hold` / `test` nào lọt qua lệnh nào.

## E. Kết luận
`roles --dry` (1a–1c, CPU) an toàn và đã chạy. **Chưa nên `roles --lock`.**
- **P0 trước khi khoá:** (1) bổ sung `exposed` cho ảnh ghép `old_video` / `old_defect` + mọi hình chọn ảnh tất định (C1) · (2) quyết xử lý ảnh old_defect + lượt một nhãn trong phép thử mù / Gold (C2) · (3) quyết nhóm lẫn nhãn đang `calib` (A5) · (4) lưu cờ `exposed` cho `train_dev`.
- **P1 trước GPU / đợt 0:** bỏ π = 0 (C3) · sửa script mask không ghi đè artefact + RoleGuard + bỏ f81744 (C5) · ghi 3a xong trước `batch0`, thống nhất "trước" / "song song" với FID (A3–A4) · trọng số đợt 0 (A10) · leave-one-group-out (C6) + log không in điểm (C4) · sửa số (551 / 1.281 / ~45 phút / 91 ảnh Gold).
- **P2:** tách U2 khỏi `visually-hard`, U4 khỏi mã người chọn; bỏ ví dụ Good từ nhóm lẫn nhãn; ảnh mẫu cho 6 dấu hiệu; sửa phiên bản header rubric + chữ "DRAFT" README.
Bằng chứng vs ý kiến: số ở B và C1–C3, C5 = đếm / đọc trực tiếp; C4, C6, C8 = ý kiến phản biện.
