# LVL-RPT-013 — Email gửi James: phép chia dữ liệu LineVue + 9 câu hỏi (bản nháp, Andy gửi)
ID: LVL-RPT-013 | Version: v0.2 | Status: DRAFT | Date: 2026-10-17
Truy vết: SRS §5b D-06 / D-07 / D-09 / D-10 · SRS-CS-002 / 003 · Andy #572 "viết tôi email kèm hình ảnh kèm theo. và đề xuất cách split làm hiện nay" · #606 "sửa email. cập nhật lại báo cáo. có hình ảnh đính kèm" · [LVL-FID-011 v3.1](../../../features/LVL-FID-011_20261017_STAGE0_DETECT_DISCOVER.md) · [LVL-DS-002](../../datasets/LVL-DS-002_20261017_LINEVUE.md) · [LVL-RPT-014](../LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI/README.md) · nguồn Andy [quyền dữ liệu](../../source/20261017_andy_quyen_du_lieu_linevue.md) (QĐ 36: được gửi ra ngoài) · [vùng kiểm tra](../../source/20261017_andy_vung_kiem_tra.md) · [đánh giá ảnh](../../source/20261017_andy_danh_gia_f670.md)
Hình: `make_figs.py` (fig1 vẽ từ `projects/linevue/split/v4/manifest.json`; fig2–fig4 chép từ figs LVL-RPT-012; fig5–fig6 = ảnh Andy khoanh, chép từ figs LVL-RPT-014). Khi Andy gửi → chép bản đã gửi vào `docs/records/sent/` + 1 dòng `SENT_LOG.md`.

## Email (tiếng Anh — Andy chép, đính kèm 6 hình)
**To:** James · **Subject:** LineVue dataset — proposed data split + 9 questions before we interpret results

Hi James,

We have finished a first pass on the LineVue images. Before we interpret detection results, I'd like to share how we propose to split the data and ask nine questions that change how the results should be read.

**1. Dataset after cleaning**

- 2,241 files received: 1,250 "anomaly", 991 "good", 13 inspection runs (`inspection_NN`), 4 older videos, and 39 extra defect images.
- We removed 11 exact duplicates and converted 36 PNG files saved with a `.jpg` name to JPEG. This leaves **2,230 images** (1,239 anomaly / 991 good).
- The original files are kept untouched.

**2. Proposed split (attachment 1)**

Consecutive frames of the same spot look almost identical. We therefore split by **groups of frames** (frames ≤ 30 apart, plus exact look-alikes merged), never by single image. These groups are our best proxy for independent defects and are not yet confirmed.

| Set | Defect images (groups) | Good images | Purpose |
|---|---|---|---|
| Train – fit | 697 (84) | 586 | learn "normal cable", discover defect types |
| Train – dev | 157 (20) | 139 | compare tools, choose prompts / thresholds |
| Hold-out (validation + metric test) | 265 (22) | 159 | re-check the chosen tool |
| Exam | 120 (8) | 106 | the whole run inspection_14, opened once at the end |

- Without box-level labels, we currently score at **image level** against your anomaly / good labels.
- Only the cable is inspected. Clamp, bar and background are out of scope.
- **Limits:** about 100 defect groups in total, so per-type numbers will be uncertain. The exam is a single run.

**3. Nine questions**

1. **"anomaly" label:** does it mean (a) a confirmed product defect, (b) any visually unusual condition, or (c) a flag raised by the inspection system? Some anomaly images show only a very light scratch (attachment 3; attachment 2 shows clear cases).
2. **"good" label:** was each image inspected and confirmed defect-free under your criteria, or does it simply mean no anomaly was recorded?
3. **Training use:** can these image-level labels be used for model training, not only for evaluation?
4. **39 extra defect images ("old_defect_folder"):** they are cropped, saved as PNG, and carry no run or frame number (attachment 4). Where do they come from, and do they belong to one of the 13 runs?
5. **Runs:** is each `inspection_NN` a separate cable, day or robot run? Can the same physical defect appear in more than one run? Five runs (20, 22, 46, 47, 49) contain only anomaly images. Were their good frames left out on purpose?
6. **Labelling unit:** is "anomaly" set per frame, or for a whole stretch of video while the robot passes a defect? In run 22 we can see the defect in some frames of a stretch but not in others (attachment 5, red circles = visible defect).
7. **Discoloration:** is metal discoloration or staining on the cable a defect? In run 14, 17 of 18 "good" images we checked show visible discoloration (attachment 6, red circles).
8. **Non-cable objects:** some frames show a steel pipe or fitting instead of the cable (for example run 14, frame 81744, in attachment 6). Should these be ignored?
9. **More data:** all file names start with `val_`. Is there a separate training portion of the LineVue dataset we could receive?

Until we hear back, we will report results as "measured against the current image labels".

Thanks,
Andy

**Attachments**
1. fig1_split_v4.png — proposed split
2. fig2_clear_defects_marked.png — clear defects (red circles, right column)
3. fig3_light_scratch_labelled_anomaly.png — "anomaly" image with only a very light scratch
4. fig4_old_defect_folder_39.jpg — the 39 "old_defect_folder" images
5. fig5_andy_marked_defects_only_some_frames.png — run 22, defect visible in some frames only
6. fig6_andy_marked_discoloration_good_images.png — run 14 "good" images with discoloration; frame 81744 shows a steel pipe

## Hình đính kèm (xem trong báo cáo)
![Đính kèm 1 — phép chia v4, 2.230 ảnh sau làm sạch](figs/fig1_split_v4.png)

![Đính kèm 2 — lỗi rõ (Andy khoanh đỏ, cột phải)](figs/fig2_clear_defects_marked.png)

![Đính kèm 3 — ảnh "anomaly" chỉ có sước rất nhẹ (insp_05 f670)](figs/fig3_light_scratch_labelled_anomaly.png)

![Đính kèm 4 — 39 ảnh old_defect_folder](figs/fig4_old_defect_folder_39.jpg)

![Đính kèm 5 — lượt 22: Andy khoanh đỏ chỗ thấy lỗi; một số khung anomaly không thấy lỗi](figs/fig5_andy_marked_defects_only_some_frames.png)

![Đính kèm 6 — lượt 14: ảnh "good" có ố màu kim loại (Andy khoanh đỏ); f81744 là ống thép](figs/fig6_andy_marked_discoloration_good_images.png)

## Ghi chú cho Andy (không gửi)
- Số trong bảng = phép chia **v4** trên bộ sạch (V0, LVL-DS-002). Không còn ghi "gold do người gán" vì FID-011 v3.1 hoãn gold người gán — chấm theo nhãn khách.
- Ảnh LineVue được gửi ra ngoài theo QĐ 36. fig2 / fig3 / fig5 / fig6 là ảnh Andy khoanh trong phiên (#539 / #540 / #603 / #604–#605).
- Tổng dung lượng 6 hình ≈ 11 MB (fig5 ~4 MB, fig6 ~5 MB) — nếu email giới hạn, gửi qua link thư mục.
- Không đính kèm nữa (giữ hồ sơ bản v0.1): [fig1_split_v3.png](figs/fig1_split_v3.png) · [fig5_old_video_sample_40_of_200.jpg](figs/fig5_old_video_sample_40_of_200.jpg) — câu hỏi về `old_video` đã bỏ (Andy #573: không khác ảnh mới).

## Lịch sử
| Version | Date | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-17 | Bản nháp email (Andy #572): phép chia v3 + 6 câu hỏi + 5 hình |
| v0.2 | 2026-10-17 | Andy #606: số phép chia **v4** (bộ sạch 2.230 ảnh); chấm cấp ảnh theo nhãn khách (bỏ "gold người gán"); câu 4 chỉ về 39 ảnh PNG; câu 5 thêm 5 lượt không có ảnh tốt; **thêm câu 6** (nhãn theo khung hay theo đoạn), **7** (ố màu), **8** (ống thép); 6 hình (thêm 2 ảnh Andy khoanh), **nhúng hình trong báo cáo** |
