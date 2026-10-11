# LVL-RPT-002 — Khảo sát SL3-2: kết quả VLM / detector đã đo ở Auto_Label và phần còn thiếu của họ Qwen
ID: LVL-RPT-002 | Version: v0.1 | Status: DRAFT | Date: 2026-10-11
Truy vết: SRS-P1-002, SRS-P1-003, SRS-P1-004 (slide 3 ô 2 — SL3-2) · quyết định 14 · CT-011 · Jira LVL-60

## Version History
| Version | Ngày | Thay đổi |
|---|---|---|
| v0.1 | 2026-10-11 | Bản đầu (desktop). Andy: "lấy kết quả từ auto lable và bổ sung phần còn thiếu qwen. phần này xem như là khảo sát báo cáo thêm cho đủ theo yêu cầu" (#50, #53) |

## 0. Đọc trước — phạm vi và giới hạn
- **Dataset là Hydro-Québec CableInspect-AD, KHÔNG phải LineVue.** Licence: **CC BY-NC-SA 4.0** (V0, đọc `D:\Auto_Label\data\raw\CableInspect-AD\license.txt` dòng 1). Mọi số dưới đây chỉ là **tham khảo**. Chúng không thay cho phép đo SRS-P1-002…004 trên dữ liệu LineVue (SRS R-02).
- Auto_Label chỉ được **đọc**, không ghi (quyết định 14). Auto_Label **không** phải nguồn yêu cầu hay thiết kế (quyết định 1, 2). Không đưa trọng số model của Auto_Label vào LVL.
- Mức tin: mọi số là **V1**, ghi kèm tệp gốc. Phần "đề xuất" là **V3** và chờ Andy duyệt. Phiên này **không chạy đo mới** (quyết định 13).

## 1. Cách đo chung ở Auto_Label (để đọc đúng các bảng)
| Mục | Giá trị | Nguồn (trong `D:\Auto_Label\`) |
|---|---|---|
| Tập chấm | **579 khung val**: C01 258, C02 173, C03 148. Có **441 box** lỗi trên **336 khung có lỗi**; 29 lỗi vật lý. Không đọc tập test | `docs/records/exp_data/CAL-EXP-051-gpt6-full-val/summary.json` · CLM-273 |
| Lớp | Gộp 7 lớp thành 1 lớp "defect" (class-agnostic) | `scripts/exp054_local_vlm.py` (Proposal label "defect") · CAL-EXP-014 §2 |
| Hàm chấm | `evaluate_cfg` (RPT-008): NMS 0,5, ghép theo **IoU 0,3**, ngưỡng điểm chọn tốt nhất trên val. Cách chọn ngưỡng này **lạc quan như nhau** cho mọi model | CLM-262 |
| GPU tại chỗ | RTX 2060 6 GB. VLM nạp 4-bit nf4, tính fp16 (máy không có bf16) | `scripts/exp054_local_vlm.py` dòng 8, 51 |
| ⚠️ Đáp án cũ | Bộ đọc đáp án cũ bỏ mất góc xoay của 31/441 box val. Các detector đã được **chấm lại** (EXP-084, tăng 0–3,7 điểm, thứ tự giữa các model không đổi). **Các VLM (GPT, Qwen, InternVL) CHƯA được chấm lại** | `docs/records/CAL-EXP-084_…md` §2, §4 |

## 2. VLM zero-shot (không train) — tìm lỗi bằng box
| Model | Chạy ở | Số khung | P % | R % | **F1 % (IoU 0,3)** | AUROC ảnh | Tốc độ · VRAM | Nguồn |
|---|---|---|---|---|---|---|---|---|
| **GPT-6 Astra** | API | 579 | 84,2 | 63,0 | **72,1** | 0,922 | ~2.600 token vào/khung; thời gian/khung **chưa ghi** | EXP-051 `summary.json` · CLM-262 |
| GPT-6.1 Sol | API | 234 (hết credit) | 85,3 | 71,3 | 77,7 (Astra cùng khung: 81,7) | 0,984 | — | EXP-055 `family_partial.json` |
| GPT-5.6 Sol | API | 194 (hết credit) | 93,7 | 57,4 | 71,2 (Astra cùng khung: 82,2) | 0,945 | ~360 token ra/khung | như trên · CLM-268 |
| GPT-4o | API | 579 | 15,0 | 4,5 | **7,0** | 0,646 | 727.803 token vào | EXP-053 `summary.json` · CLM-266 |
| **Qwen2.5-VL-3B-Instruct**, prompt v1 | **tại chỗ** 4-bit | 579 | — | 0 | **0 box** (luôn trả `[]`) | 0,5 | 1,48 s/khung · 2,9 GB | EXP-054 `summary_qwen3b.json` |
| **Qwen2.5-VL-3B-Instruct**, prompt v2 | **tại chỗ** 4-bit | 579 | 23,6 | 21,3 | **22,4** (KTC95 12,3–32,7) | 0,642 | **3,64 s/khung · 2,9 GB** | EXP-054 `summary_qwen3b_v2.json` · CLM-267 |
| InternVL3-2B-hf | tại chỗ 4-bit | 579 | 6,7 | 2,0 | **3,1** | 0,608 | 1,35 s/khung · 2,6 GB | EXP-054 `summary_internvl2b.json` · CLM-269 |

Ghi chú (V1):
- GPT-6 tìm được box thì box khá sát: IoU trung vị 0,73, gần RF-DETR (0,77). Điểm yếu chính là **sót lỗi**. Ở IoU 0,5, F1 của GPT-6 là 57,3%, RF-DETR train đủ là 72,7% (CLM-263).
- Lợi thế của GPT-6 trên 400 khung đầu (F1 80,2%) đến từ việc tập đó dễ. Trên 179 khung còn lại (phần lớn là C03), F1 chỉ còn 58,5% (EXP-051 `summary.json` subsets `old400` / `new179`).
- Qwen 3B **rất nhạy prompt**. Prompt v2 được chọn sau khi xem 6 khung **val**, nên số đo **hơi lạc quan** (ghi chú trong script, dòng 35–36). Qwen không trả confidence, mọi box đều 0,5, nên **AP không có ý nghĩa**. Có 181/579 khung trả lời không đọc được. Báo nhầm ở 52% khung sạch. Nhiều box gần như bao cả sợi cáp.
- Theo **lỗi vật lý** (29 lỗi, tìm thấy ≥ 1 khung): GPT-6 26 · RF-DETR full 25 · YOLO full 23 · GPT-4o 13 · Qwen 3B 13 · InternVL 6 (CLM-273).
- LLaVA-NeXT, Phi-4, MiniCPM-V, Molmo **không chạy**: model card không có grounding, hoặc không vừa 6 GB (CLM-269).

## 3. Đối chứng — model có train (cùng 579 khung, cùng hàm chấm)
| Model | Số nhãn train | F1 % đáp án cũ | F1 % đáp án đúng góc xoay | Nguồn |
|---|---|---|---|---|
| RF-DETR Small (production) | đủ (2.514 khung) | 80,6 | **83,05** | EXP-051 · EXP-084 §4 |
| YOLO11n | đủ | 74,0 | 77,62 | như trên |
| RF-DETR Small | 44 box/lớp, TB 3 seed | 72,1 | TB ≈ 74,3 (75,16 / 73,18 / 74,68) | như trên |
| YOLO11n | 44 box/lớp, TB 3 seed | 64,4 | TB ≈ 65,0 (65,18 / 62,67 / 67,04) | như trên |
| RF-DETR 7 lớp / YOLO 7 lớp | đủ | tìm lỗi 78,5 / 75,1; đúng lớp khi tìm thấy 87,9% / 88,8% | — | CLM-271 |

**Đọc cùng mục 2:** GPT-6 zero-shot (72,1) ngang RF-DETR train với 44 box/lớp (72,1). Cả hai đều so trên đáp án cũ.

**Model mở khác đã thử (không phải VLM sinh văn bản):**
- Grounding DINO tiny + SAM 2: 26 ảnh, P 9,4%, R 8,6% (CAL-EXP-001 §4).
- SAM 3 (`facebook/sam3`, transformers): chỉ đo tài nguyên. 1 khung 1920×1080 mất 1,97 s, VRAM 3,96 GB. **Không đo chất lượng** (CAL-EXP-006 §1, §4).
- EXP-017 / 025 (SAM 3) có thư mục dữ liệu nhưng không có báo cáo (INDEX Auto_Label ghi "⚠ không có"). **Chưa đọc.**

**Vẽ hình dạng lỗi bằng polygon** (80 khung, 101 mask; CAL-EXP-052). Mask IoU:

| Model | Tổng | Lỗi gọn | Lỗi dài |
|---|---|---|---|
| GPT-6 Astra | 0,366 | 0,494 | 0,170 |
| GPT-6.1 Sol | 0,346 | — | — |
| GPT-5.6 Sol | 0,262 | — | — |
| Pipeline RF-DETR → Mask2Former | 0,472 | 0,545 | 0,361 |

## 4. Phần còn thiếu của họ Qwen (so với SL3-2: *Focus on Qwen model family · Benchmark local execution performance · Compare bounding box accuracy against proprietary models*)
| Thế hệ / cỡ | Auto_Label đã làm? | Licence | Chạy được trên RTX 2060 6 GB? | Ghi chú |
|---|---|---|---|---|
| Qwen2.5-VL-**3B** | ✅ EXP-054 (2 prompt) | Docstring script Auto_Label ghi "Qwen Research License, phi thương mại" (V1 thứ cấp, **chưa đối chiếu model card**) | ✅ đã chạy (4-bit, 2,9 GB) | Yếu (22,4%) và nhạy prompt |
| Qwen2.5-VL-**7B** | ❌ Chỉ có kế hoạch (CAL-PLN-008, Colab; PENDING PA-135 khuyến nghị bỏ, chuyển sang đo Qwen3-VL ở LVL) | Apache-2.0 (PLN-008, V2) | chưa kiểm (4-bit ≈ 4–5 GB, V3) | — |
| Qwen2.5-VL-32B / 72B | ❌ | chưa kiểm (72B có licence riêng, theo PLN-008) | ❌ (V3) | ngoài tầm máy tại chỗ |
| Qwen3-VL-**2B**-Instruct | ❌ | **Apache-2.0** (LVL-REF-001, V1) | ✅ fp16 ≈ 4 GB (V3) | thế hệ mới nhất, nhỏ nhất |
| Qwen3-VL-**4B**-Instruct | ❌ | **Apache-2.0** (REF-001) | ✅ khi nén 4-bit ≈ 2,5–3 GB (V3) | — |
| Qwen3-VL-**8B**-Instruct | ❌ | **Apache-2.0** (REF-001) | ⚠️ 4-bit ≈ 5–6 GB, sát giới hạn (V3) | nếu không vừa thì phải chạy nơi khác, chỉ với dữ liệu được phép |
| Qwen3-VL 30B-A3B / 32B / 235B-A22B | ❌ | chưa kiểm | ❌ (V3) | ngoài tầm máy tại chỗ |
| Qwen2-VL (thế hệ trước) | ❌ | chưa kiểm | — | REF-001 chưa đọc. Đề xuất bỏ qua vì đã có hai thế hệ mới hơn (V3) |

**Thiếu về phương pháp** (để so cho công bằng với GPT theo SL3-2):
1. **Hiệu năng tại chỗ** (SRS-P1-003) mới chỉ ghi s/khung trung vị và VRAM đỉnh. Chưa có thời gian nạp model, thông lượng, so fp16 với 4-bit. Phía GPT không ghi thời gian/khung, nên **chưa so được tốc độ** giữa hai phía.
2. **Prompt**: mới thử 2 prompt, và prompt được chọn trên **val**. Cần chọn prompt trên khung **train** và giữ cố định trước khi chấm val.
3. **Confidence**: Qwen không trả điểm tin cậy, nên AP và đường cong không dùng được. Cần cách lấy điểm, ví dụ xác suất token, hoặc chấp nhận chỉ báo F1 tại một điểm.
4. **Thang toạ độ**: Qwen2.5-VL trả toạ độ pixel. Qwen3-VL dùng toạ độ **tương đối** nhưng README không nói thang (REF-001). Phải kiểm thang trên vài khung train trước khi chấm.
5. **Đáp án**: VLM chưa được chấm lại bằng đáp án đúng góc xoay. Dự đoán GPT-6 / Qwen / InternVL đã được lưu (`raw_*.json`), nên **chấm lại được mà không tốn GPU hay API**.
6. **Dữ liệu LineVue**: chưa có. Mọi số đều là của Hydro.

## 5. Đề xuất bổ sung (V3 — Andy duyệt; theo quyết định 13 sẽ chạy sau cổng BASELINE, trừ khi Andy cho chạy sớm)
| # | Việc | Chi phí | Bước tiếp |
|---|---|---|---|
| E1 | Chấm lại dự đoán GPT-6 / Qwen2.5-3B / InternVL **đã lưu** bằng đáp án đúng góc xoay, để mọi model có cùng mốc với RF-DETR 83,05 | 0 GPU, 0 API | LVL-EXP. Cần thẻ LVL-DS cho dữ liệu Hydro (CT-010, licence NC) |
| E2 | Đo **Qwen3-VL-2B fp16** và **Qwen3-VL-4B 4-bit** tại chỗ trên đúng 579 khung val: prompt cố định chọn trên train, kiểm thang toạ độ, ghi s/khung + VRAM + thời gian nạp | Tải ≈ 4 + 8 GB (V3, **> 1 GB → hỏi Andy**); khoảng 1 h GPU/model (V3, theo 3,6 s × 579) | LVL-EXP sau PA-009 / BASELINE |
| E3 | (tuỳ chọn) Qwen3-VL-8B 4-bit tại chỗ nếu vừa 6 GB. Nếu không vừa, chạy nơi khác chỉ với dữ liệu được phép | tải ≈ 18 GB (V3) | Andy chọn |
| E4 | Bảng so cuối cho SL3-2: Qwen (các bản) với GPT-6 trên **cùng ảnh, cùng hàm chấm**, kèm cột tốc độ. Lặp lại trên ~50 ảnh LineVue khi có dữ liệu (SL3-1) | — | báo cáo Phase 1 (D1) |

## 6. Kết luận khảo sát (V1 cho số, V3 cho nhận định)
- Trên Hydro, VLM **độc quyền mạnh nhất (GPT-6 Astra)** đạt F1 72,1%, ngang detector train với 44 box/lớp. VLM **mở cỡ nhỏ đã thử (Qwen2.5-VL-3B, InternVL3-2B)** yếu hơn nhiều (22,4% / 3,1%) và rất nhạy prompt.
- Auto_Label **chưa đo thế hệ Qwen3-VL** (Apache-2.0, có grounding mạnh hơn theo model card) và **chưa đo bản Qwen > 3B**. Đây là phần thiếu chính so với yêu cầu *Focus on Qwen model family* của slide 3.
- Phần đo bổ sung rẻ nhất là E1 (chấm lại, không tốn gì). Phần có giá trị nhất cho SL3-2 là E2 (Qwen3-VL 2B / 4B tại chỗ).

## 7. Câu hỏi cho Andy
1. Đo E1 / E2 chờ cổng BASELINE (quyết định 13) hay chạy sớm vì đây là khảo sát?
2. ✅ Andy trả lời 2026-10-11: "kinetric là công ty của jam trưởng dụ án" → **Kinectrics = công ty của James** (trưởng dự án). Câu còn lại: "pretrain cùng ngành như kinetric" là model hay dữ liệu của Kinectrics? Nếu là dữ liệu hay trọng số của Kinectrics thì phải hỏi James trước khi dùng (SL1-a, không gộp dữ liệu khách). Câu hỏi gốc: "kinetric" có phải **Kinectrics** không? Kiến trúc Auto_Label ghi "James / Kinectrics" là bên đặt tiêu chí và nhận deliverable, và ghi "Ảnh Kinectrics" là ảnh đích thật chưa có nhãn (`docs/architecture/CAL-ARC-001_PIPELINE_ARCHITECTURE.md` dòng 32, 116; V1). Nếu đúng vậy thì "pretrain cùng ngành như kinetric" nghĩa là gì: model hay dữ liệu của Kinectrics?
3. Trong E2 có thêm Qwen2.5-VL-7B không, hay chỉ đo Qwen3-VL?
