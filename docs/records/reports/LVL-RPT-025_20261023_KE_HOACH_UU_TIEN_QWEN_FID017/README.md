# LVL-RPT-025 — Kế hoạch thực hiện FID-017 ưu tiên nhánh Qwen (F8): làm gì · khi nào · bao lâu · ai · cổng
ID: LVL-RPT-025 | Version: v0.2 | Status: DRAFT | Date: 2026-10-23
Truy vết: SRS-P1-002 (VLM mở họ Qwen tại chỗ) · SRS-CS-005 / 008 · [FID-017 v1.2](../../../features/LVL-FID-017_20261022_CAI_THIEN_NGUON_NHAP_LOCAL_LINEVUE.md) APPROVED (§0 cổng · §3.8 thứ tự · §3.9 F8 · §4 T9 · §6 Q13–Q15) · [EXP-041](../../../../experiments/LVL-EXP-041_20261020_CHAY_LAI_E2E_LINEVUE_KIEM_DAU_VAO/README.md) §4e (Q0 / Q1) + §4f (Q3) · QĐ 96–101 · CA-044 · CA-045 · Andy #1482
Owner: Andy Phan | Author: Claude | Đọc cho: **Andy + dev + AI theo dõi FID-017** | Số: **V0** = đọc / chạy trong phiên 23/10 · **V3** = ước lượng thời gian (chưa đo)

> **Nguyên tắc (CA-045):** kế hoạch này **không thêm việc ngoài FID-017**, chỉ xếp lại các việc FID đã duyệt theo đường phụ thuộc của nhánh Qwen. Mọi cổng giữ nguyên: README EXP Andy duyệt trước GPU · F8.2 / F8.3 chỉ sau F8.1 có tín hiệu (§0) · không chạy gì trên `inspection_14` · tiền GPT Andy duyệt từng lô.

## 0. Tóm tắt
| Câu hỏi | Trả lời |
|---|---|
| Qwen đang ở đâu | **F8.0 xong** (22/10): Q0 PASS — Qwen **nhận dạng** vùng khoanh sẵn (AUROC 0,783) · Q1 FAIL — Qwen **không tự tìm** vùng · Q3 (mốc F8.1 trên bản đồ cũ): lọc bản đồ K = 3 INCONCLUSIVE (nháp trên ảnh lành 15 → 9), lọc GPT S2 FAIL → **vai trò chốt: điểm số thứ hai kết hợp với bản đồ (V1-rank)** (QĐ 100) |
| Bước Qwen tiếp theo FID chỉ định | **F8.1 chạy thật**: V1-rank trên **bản đồ F3 đã sửa** + **dev mới F8.5** → luật ba trạng thái. Kèm **F8.4** audit mù gold v1 (thước công bằng) |
| Cái đang chặn | (1) **F3** cần F0 khoá (Andy điền 30 cặp) + Andy audit kho ảnh lành B1 · (2) **F8.5** cần F0 + Andy vẽ mù 20–30 ảnh · (3) **F8.4** cần Andy duyệt mẫu ~30–60 phút |
| Hạn nhánh Qwen | F8.0 + F8.1 tối đa **4–6 ngày làm việc từ Q0 (22/10)** → **28/10 – 30/10** (V3: không tính thứ 7 / CN). Quá hạn chưa kết luận → INCONCLUSIVE, Andy gia hạn hoặc dừng (Q13) |
| Công Andy cần (tổng) | ~15 phút (30 cặp) + ~1,5–2 giờ (B1 + hiệu chỉnh) + ~30–60 phút (F8.4) + ~1–1,5 giờ (F8.5 vẽ mù 20–30 ảnh) ≈ **3,5–4,5 giờ**, trải 23–27/10 |
| GPU / tiền | ~1 giờ GPU tổng (F3 coreset ~25 phút + F3 chấm + F8.1 ~10 phút) · **0 USD** cho nhánh Qwen |

## 1. Đường phụ thuộc (vì sao thứ tự này)
```
F0 khoá (Andy 30 cặp) ──┬──> F3 bản đồ đã sửa ──(B1 audit Andy)──┐
                        └──> F8.5 dev mới (Andy vẽ mù 20–30 ảnh) ─┼──> F8.1 V1-rank CHẠY THẬT ──> quyết PASS / FAIL / INCONCLUSIVE
F8.4 audit mù gold v1 (Andy 30–60 phút) ──> thước công bằng cho dev ─┘            │
                                                                                  ├─ PASS → F8.2 cách hỏi / F8.3 (a) bộ phân loại → (b) QLoRA (Andy duyệt từng việc)
                                                                                  └─ FAIL / hết hạn → dừng nhánh Qwen làm bộ xác minh (ghi phạm vi)
```
- **F8.1 không đo lại trên bản đồ cũ** — đã có mốc Q3; FID §3.9: "kết luận trên bản đồ F3 + dev mới F8.5".
- **F8.4 trước mọi phép đo mới trên gold v1** (bài học CA-044: gold v1 có thể nghiêng về nguồn đã sinh ra nó).
- **EXP-043 (F8.3 a) tạm dừng** (CA-045) — chỉ mở sau F8.1 có tín hiệu.

## 2. Lịch chi tiết
Ngày = lịch dự kiến (V3); "Claude" = việc CPU / code / README làm được ngay; "Andy" = công người; "GPU" chỉ sau README APPROVED.
| # | Việc (mã FID) | Ai | Khi | Bao lâu | Đầu ra | Cổng / điều kiện xong |
|---|---|---|---|---|---|---|
| **1** | **README EXP-044 F8.1** — V1-rank trên bản đồ F3 + F8.5: đề xuất, ô + câu (Q0 M), luật kết hợp hạng, K = 3, so sánh chính vs "chỉ bản đồ F3 top 3", luật ba trạng thái `decide_cascade`, hạn chót | Claude | **23/10 (ngay)** | ~1 giờ | `experiments/LVL-EXP-044_…/README.md` DRAFT | Andy duyệt README (không GPU tới khi có F3 + F8.5) |
| **2** | **F8.4 code + task CVAT** — chọn mẫu (82 A11_vote2 + 30 S2 + 30 bản đồ chưa ghép + 20 ngẫu nhiên, seed 0), khử trùng lặp → `source_ids` ẩn, trộn, che nguồn; test T9 F8.4 | Claude | 23/10 | ~2–3 giờ | `src/lvl/qwen_verify.py` (hàm audit) + test · README EXP-045 · task CVAT local | Andy duyệt README → đẩy task |
| 3 | **F0 30 cặp** `projects/linevue/f0/neighbor_review.csv` | **Andy** | 23–24/10 | ~15 phút | CSV điền | Claude nạp `review_ok` → tắt `SPLIT_UNVERIFIED` cho gold_final (nếu 0 `same_physical`, ≤ 2 `unsure`) |
| **4** | **README EXP-046 F3** + `src/lvl/anomaly_region.py` + test T3 (kho ∩ hiệu chỉnh = ∅, tái lập S3 / S4 EXP-038 (a) tất định (b) ≤ 2 px) | Claude | 23–24/10 | ~3–4 giờ | code + test + README DRAFT | Andy duyệt README |
| 5 | **Chọn mẫu audit B1** (~100 ảnh good `train_fit` phân tầng `run` + ~40 `normal_calibration` khác nhóm) → task CVAT | Claude | 24/10 (sau #3) | ~1 giờ | danh sách + task | F0 khoá |
| 6 | **Audit B1 + hiệu chỉnh** (`verified_good` / có vết) | **Andy** | 24–26/10 | ~1,5–2 giờ | nhãn audit | — |
| 7 | **F8.4 audit mù** (`real_defect` / `not_defect` / `uncertain`) | **Andy** | 24–26/10 | ~30–60 phút | `gold_v1_audit` (không sửa gold v1) | Claude chấm P trước / sau phân xử mọi nguồn |
| 8 | **F8.5 chọn 20–30 ảnh dev mới** — xem §3 Q2 (không có `run` tách được) | Claude chọn · **Andy vẽ mù** | 24–27/10 | Claude ~30 phút · Andy ~1–1,5 giờ | `gold_dev_v2` (blind-first, một lớp) | F0 khoá + rubric FID-008 v1.3 |
| 9 | **F3 chạy** — T3 (a)(b) (~5 phút, coreset B0 đã lưu) → kho B1 coreset (~25 phút GPU, V0 EXP-031 1.520 s) → ngưỡng hai tầng → đề xuất top K | GPU | 26–27/10 | ~45 phút | bản đồ F3 + `results` | README EXP-046 APPROVED + B1 xong; luật dừng §3.3 |
| **10** | **F8.1 chạy thật** — Qwen NF4 (+ fp16 phụ) trên đề xuất F3 top 10 / ảnh (gold v1 dev + F8.5) → V1-rank K = 3 → `decide_cascade` | GPU | **27–28/10** | ~15 phút GPU (V0 Q3 ~9 phút / 50 ảnh) + chấm CPU | `results/f81.json` + báo cáo | README EXP-044 APPROVED; trong hạn 28–30/10 |
| 11 | **Quyết nhánh Qwen** | **Andy** | 28–30/10 | — | QĐ mới | PASS → mở F8.2 / F8.3 (a) (EXP-043 sẵn) · FAIL / INCONCLUSIVE → dừng hoặc gia hạn |
| 12 | F8.2 / F8.3 (chỉ khi PASS) — (a) bộ phân loại nhẹ (EXP-043, ~15 phút GPU) → (b) QLoRA thử VRAM ≤ 1–2 ngày | Claude + GPU | sau 30/10 | 0,5–2 ngày | EXP riêng | Andy duyệt từng việc; không làm chậm F6 |

**Song song (FID §3.8 Tuần 1, không thuộc đường Qwen):** F1 `scripts/gold_sample_size.py` (Claude, ~2 giờ, CPU) · F2 lô 1 GPT S2 (code xong; cần Andy giá token + "ok lô 1", ~0,60 USD) · V7 hỏi James · EXP-042 F5 chờ mask độc lập.

## 2b. Trạng thái (cập nhật 2026-10-23 chiều, V0)
| # | Việc | Trạng thái | Kết quả / báo cáo |
|---|---|---|---|
| 1 | README F8.1 | ✅ | [EXP-044](../../../../experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/README.md) |
| 2 | F8.4 code + mẫu | ✅ phần CPU · ⏳ đẩy CVAT | [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md): 124 mục / 47 ảnh (GPT S2 chỉ 17 thay 30) |
| 4 + 9 | F3 code + chạy **vòng B0** (bản đồ EXP-031 đã lưu, CPU; Andy #1484) | ✅ B0 · ⏳ B1 | [EXP-046](../../../../experiments/LVL-EXP-046_20261023_F3_BAN_DO_HAI_TANG_B0/README.md) v0.2 + hình + Word: S4 hai tầng FP / ảnh Good 2,94 → 0,45 (−85 %); R@3 gold v1 0,287 → 0,144 (vòng tròn CA-044); **23 / 50 ảnh dev 0 đề xuất** (chặn ở ngưỡng ô / độ thô lưới — đính chính theo C2) |
| 10 | F8.1 trên F3 B0, **chỉ gold v1 dev** (F8.5 chưa có) | ✅ dev | [EXP-044](../../../../experiments/LVL-EXP-044_20261023_QWEN_XAC_MINH_VUNG_F3_V1RANK/README.md) v0.4 + hình + Word: AUROC xếp hạng map 0,653 = map + Qwen 0,653 (Δ 0,000 [−0,12; +0,12]); V1-rank ΔF1 −0,024 → **FAIL (dev)**; Qwen trung vị `s` 0,041 (nghiêng NO) |
| 3, 6, 7, 8 | công Andy (30 cặp · B1 · F8.4 · F8.5) | ⏳ chờ Andy | — |

## 2c. Bước tiếp theo + đề xuất mới (xếp hàng — Andy chọn ưu tiên)
| Ưu tiên đề xuất | Việc | Nguồn | Ai · chi phí | Vì sao |
|---|---|---|---|---|
| **A1** | **Andy quyết nhánh Qwen F8.1** | kết quả #10 | Andy | ✅ **(b) giữ tới F8.5 — QĐ 102** |
| **A2** | Andy điền **30 cặp F0** | §2 #3 | Andy ~15 phút | mở F3-B1 + F8.5 (đường găng) |
| **C1** | **S2 + bản đồ F3** (gộp F4 — mục tiêu A): bản đồ có thêm vết GPT bỏ sót không? | FID §3.4 + §3.6 (A) — **mới đề xuất** (#1486) | Claude, CPU vài phút | ✅ XONG ([EXP-047](../../../../experiments/LVL-EXP-047_20261023_F4_S2_CONG_BAN_DO_F3_KADD/README.md)): K_add = 1 F1 0,441 → 0,460 (+8 TP), ΔF1 +0,019 [−0,013; +0,059], +0,26 FP / ảnh Good |
| **C2** | **Quét ngưỡng F3**: mục tiêu FPR ảnh 0,20 / 0,30 / 0,40 × q 99 / 99,5 × K 3 / 5 (đường recall–FP, dev) | FID §3.3 "chọn theo đánh đổi" — **mới** (#1486) | Claude, CPU vài phút | ✅ XONG (EXP-046 §4b): hạ ngưỡng không tăng recall, chỉ tăng FP → giữ mặc định; giới hạn = độ thô lưới → C5 |
| C3 | **F8.4 `push` / `pull`** task CVAT local (124 mục) | §2 #2 | Claude ~1 giờ → Andy ~30–40 phút | thước công bằng cho mọi nguồn |
| C4 | **F1** `scripts/gold_sample_size.py` + T1 | FID §3.8 Tuần 1 | Claude ~2 giờ, CPU | còn nợ từ Tuần 1 (CA-045) |
| C5 | **Bản đồ mịn hơn** (bước ½ ô + đa tỉ lệ), vết nhỏ | FID §3.3 (T10) — **mới** (#1486) | GPU ~30 phút (coreset B0 có sẵn) | vết nhỏ bị bỏ sót |
| C6 | Đính chính EXP-041 §4c + FID-017 §3.5 (thước SAM 3 vòng tròn) + K-check "nguồn gốc thước" vào AIMS §13.1 | CA-044 | Claude, tài liệu | Andy duyệt sửa FID / AIMS |
| — | F2 lô 1 GPT S2 | FID §3.8 | cần giá token + "ok lô 1" | ~0,60 USD |

| **C7** *(mới — từ kết quả F8.4)* | **Chấm lại trên "gold v1 + vết Andy xác nhận"** (`gold_v1_audit`: thêm 59 vết `loi_chua_ghi`, bỏ qua `uncertain`) cho **mọi nguồn đã đo**: thang Qwen A0–A11 / Q-S2 / Q-S2r · GPT S2 · bản đồ cũ / F3 · S2 + bản đồ · V1-rank — **độ nhạy dev**, không sửa gold v1 (QĐ 86) | [EXP-045](../../../../experiments/LVL-EXP-045_20261023_F84_AUDIT_MU_GOLD_V1/README.md) §3: gold v1 thiếu nhiều vết (35 % vùng ngẫu nhiên có lỗi); P Qwen 0,26 → 0,75 | Claude, CPU ~1 giờ | ✅ XONG [EXP-048](../../../../experiments/LVL-EXP-048_20261023_CHAM_LAI_GOLD_V1_AUDIT/README.md) v0.3: Qwen A11_vote2 ≈ GPT S2 **chỉ khi** tính vết rất nhỏ (~24 px, Andy gắn lỗi 93 %); bỏ vết < 1.500 px² → kém GPT rõ (ΔF1 −0,24) — **CA-046** · cần rubric cỡ tối thiểu + F8.5 vẽ mù |

| **C8** *(mới — Andy #1501)* | **GT3 (CT-059):** ảnh ngẫu nhiên (`hold` sạch, 20–30 ảnh = F8.5), Andy vẽ mù theo quy ước "một vết = cả vùng lỗi" + cỡ tối thiểu → xét pool mọi nguồn → chấm lại GPT S2 / Qwen A11_vote2 / bản đồ F3 / S2 + F3 | QĐ 103 (gold v2 tạm) · [RPT-026](../LVL-RPT-026_20261023_THUOC_DO_GT1_GT2_GOLD_V2/README.md) | Claude chọn ảnh ~30 phút → Andy vẽ ~1,5–2 giờ | cần 30 cặp F0 + quy ước cỡ vết (James V7) |

**Đề xuất thứ tự (cập nhật sau F8.4):** **C7 lên đầu** (rẻ, có thể đổi hướng nhánh Qwen) → C4 / C5. Trước đó: A1 → A2 (Andy) song song C1 → C2 → C3 → C4 → C5 (Claude). Andy đổi thứ tự thì Claude làm theo.

## 3. Rủi ro + câu hỏi cho Andy
| Q | Rủi ro / câu hỏi | Đề xuất |
|---|---|---|
| Q1 | Thứ tự 1 → 2 → 4 (Claude) và 3 → 6 / 7 → 8 (Andy) như §2? | **Duyệt** |
| Q2 | **F8.5 không có `run` tách được** (V0 F0: `train_fit` / dev / `hold` chung 17 / 18 run; chỉ `inspection_14` tách — đó là gold_final, cấm dùng). Chọn F8.5 từ đâu? (a) `hold` phần **không** gần trùng `train_fit` (≈ 37 % `hold`, V0 F0 / CT-058) → ghi `SPLIT_UNVERIFIED` · (b) chờ video mới (CT-057) · (c) bỏ F8.5, F8.1 chỉ trên gold v1 dev + bản F8.4 | **(a)** — 20–30 ảnh từ `hold` sạch theo dHash + khác `group_id`, vẽ mù; ghi rõ "dev, SPLIT_UNVERIFIED" |
| Q3 | Hạn 28–30/10 phụ thuộc công Andy (#3, #6, #7, #8 ≈ 3,5–4,5 giờ trong 23–27/10) | Andy xếp lịch; trễ → Claude báo, Andy gia hạn (Q13) |
| Q4 | F8.4 dùng 82 nháp **A11_vote2** (Qwen) — nhánh Qwen tự tìm box đã dừng (Q1 FAIL); vẫn giữ như FID? | **Giữ** (FID §3.9) — đo P của mọi nguồn trên cùng thước |

## 4. Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-23 | Bản đầu (Andy #1482) sau CA-045 |
| v0.2 | 2026-10-23 | §2b trạng thái (F3 B0 + F8.1 dev xong) · §2c bước tiếp + đề xuất mới C1 / C2 / C5 xếp hàng (Andy #1487) |
