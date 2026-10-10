# SOFTWARE_ARCHITECTURE.md — Kiến trúc + thiết kế LineVue_Label | ISO/IEC/IEEE 42010 + 1016 | v1.0 DRAFT
# Version History:
# v1.0  2026-10-10  Gộp SOFTWARE_ARCHITECTURE + SOFTWARE_DESIGN (Andy: rút gọn). Lưu đồ A / B từ CAL-RPT-025 §5c;
#                    ánh xạ tầng LVL ↔ tầng CAL L0–L6. Yêu cầu (CÁI GÌ): SRS.md.
# Chuẩn tham chiếu: ISO/IEC/IEEE 42010 (kiến trúc), 1016 (thiết kế) — khung, không xin chứng nhận.
# ============================================================================

## 1. TỔNG QUAN
LVL là **dự án khách** chạy trên **nền tảng auto-label CAL** (`D:\Auto_Label`). LVL giữ: cấu hình dự án,
dữ liệu khách, gold, kết quả, tài liệu. CAL giữ: code gán nhãn lõi (đọc dữ liệu, máy nháp, CVAT, chấm, train).

- Lưu đồ A — đúng slide: [fig/figA_linevue_as_intended.png](fig/figA_linevue_as_intended.png)
- Lưu đồ B — tối ưu (khung chính để xây): [fig/figB_linevue_optimized.png](fig/figB_linevue_optimized.png)
- Bổ trợ (CAL-RPT-024): [fig1 pipeline dự án mới](fig/fig1_pipeline_new_project.png) · [fig2 cách tách dự án](fig/fig2_project_split.png) · [fig3 sơ đồ EN theo slide](fig/fig3_linevue_pipeline_en.png) · [fig4 so sánh LineVue ↔ CAL](fig/fig4_compare_linevue_cal.png) · [fig5 CAL + phần đầu vào](fig/fig5_cal_with_client_frontend.png).

## 2. CÁC TẦNG
```
G0_CONFIG ──► G0_TRIAL ──► S1_DRAFT_REVIEW ──► S2_MODEL_LOOP ──► OUT_EXPORT
(dự án,       (gold,        (máy nháp lô mới,    (train model,      (COCO mask,
 lớp, dữ liệu) làn song song, người duyệt CVAT,   nháp, duyệt,      OBB suy ra,
               cổng good-     đủ N?)               train lại, giữ    gói bàn giao)
               enough)                             nếu tốt hơn,
                                                   luật dừng)
```
| Tầng LVL | Việc | Yêu cầu | Code ở CAL (tầng / FID) |
|---|---|---|---|
| G0_CONFIG | cấu hình dự án, chuẩn lớp, manifest, vai trò nhãn, tách dự án | SRS §3 SRS-G0-001…010 | L0 (FID-101 / 102 / 106 / 112); mới: FID-114, 906 |
| G0_TRIAL | gold-dev / lock, làn tìm vật + làn mask song song, cổng PASS / FAIL / INCONCLUSIVE | SRS §3 SRS-G0-101…111 | L1 (chế độ zero-shot mới FID-220), L5 (FID-601 / 611, mới FID-612 / 613) |
| S1_DRAFT_REVIEW | nháp lô mới, CVAT, tỉ lệ sửa, chọn lô, đủ N | SRS §3 SRS-S1-001…008 | L4 (FID-501…506), FID-218 / 113 |
| S2_MODEL_LOOP | train, nháp, train lại, giữ theo lớp, luật dừng | SRS §3 SRS-S2-001…006 | L1 production (205 / 211 / 204), L6 (701 / 702 / 703) |
| OUT_EXPORT | xuất mask + OBB + gói giao | SRS §3 SRS-OUT-001…003 | FID-505; mới FID-508 |

## 3. LUẬT TUYỆT ĐỐI (ABSOLUTE RULES)
1. **Thứ tự tầng cố định** G0_CONFIG → G0_TRIAL → S1 → S2 → OUT; một lớp mới đến sau đi lại từ G0 cho riêng lớp đó.
2. **Gold không bao giờ train**; chỉ gold-dev dùng cho quyết định; gold-lock chỉ đọc ở mốc bàn giao.
3. **Nhãn chính = mask đường bao**; OBB / box chỉ suy ra; không chấm bằng OBB.
4. **Không gộp** dữ liệu / nhãn / checkpoint giữa khách; GPT / Colab chỉ cho dữ liệu công khai.
5. **Code lõi chỉ ở CAL**, dùng theo tag; cần sửa lõi → CALREQ → FID ở CAL. Không chép, không fork.
6. Mọi lượt chạy qua Orchestrator CAL, có hồ sơ (RunRecord).
7. Người duyệt quyết định cuối mọi nhãn; giữ / thay model ghi người duyệt.

## 4. NGOÀI PHẠM VI KIẾN TRÚC
Detector triển khai trên dây chuyền (ý định B) · nhiều người dùng · sinh dữ liệu tổng hợp 2D. Động cơ agent LLM của template ISO (pipeline L0_INPUT…L10, orchestrator, adapter LLM, prompts, schema) **đã xoá** 2026-10-10 (Andy: "dư thì xoá").

## 4b. CODE Ở ĐÂU
- **Lõi gán nhãn** (đọc dữ liệu, làn VLM / SAM, cổng, CVAT, train, chấm gold): CAL `D:\Auto_Label\src\autolabel\` + `tests\`, theo CAL-FID (yêu cầu từ LVL → CALREQ trong PROJECT_STATUS).
- **Phần riêng LineVue** (cấu hình dự án, script gọi CLI CAL, báo cáo): `src\lvl\` + `tests\` + `config\projects\`, theo LVL-FID.
- Thư viện quản trị của template (human_gate, audit…) đã xoá 2026-10-10 (chưa dùng); cần thì lấy lại từ `D:\ISO_framework` tag `iso-framework-v1.1` qua FID.
- Sau khi tách lõi (CAL CT-141): lõi chuyển sang LVL hoặc thành gói riêng — quyết định bằng CAL-DEC.

## 5. THIẾT KẾ CHI TIẾT THEO TẦNG (điền khi viết FID)
Mỗi LVL-FID mới PHẢI thêm vào mục tầng của mình, **trước khi làm**: lệnh / hàm CAL dùng, cấu hình, model, thuật toán, đầu vào / đầu ra.

### 5.1 G0_CONFIG
*(chưa có — lõi: CAL L0, lệnh `python -m autolabel run L0 -c <config>`)*

### 5.2 G0_TRIAL
*(chưa có)*

### 5.3 S1_DRAFT_REVIEW
*(chưa có)*

### 5.4 S2_MODEL_LOOP
*(chưa có)*

### 5.5 OUT_EXPORT
*(chưa có)*

*SOFTWARE_ARCHITECTURE v1.0 DRAFT | LineVue_Label | 2026-10-10*
