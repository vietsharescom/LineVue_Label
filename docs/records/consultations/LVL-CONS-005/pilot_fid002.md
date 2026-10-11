FID‑002 rồi—đây chính là “xương sống” cho cold start theo lớp và theo dự án. Giờ mình siết lại cho sát đề bài LineVue, tránh chỗ mơ hồ sau này James bắt lỗi.

1. Chỗ FID‑002 đã khớp đề bài (giữ nguyên)
a) Khái niệm “một dự án = một khách / một bộ dữ liệu; không gộp”

“project: \<mã dự án> — một dự án = một khách / một bộ dữ liệu; không gộp (SL1-a)”

Đoạn này đúng tinh thần slide: client data is never pooled. Giữ nguyên, chỉ cần sau này ghi rõ hơn “mỗi dự án là một LineVue site / feeder / khách”.

b) Đơn vị độc lập do khách khai

“independence_unit: \<trường đơn vị> — khách khai (OPN-06); không có → group (video / lượt chụp), D-04”

Đây là điểm rất quan trọng, đúng với FID‑001: bootstrap, split, sampling đều dựa trên đơn vị độc lập. Giữ nguyên, nhưng nên thêm ví dụ cụ thể cho LineVue (ví dụ: span_id, tower_id, inspection_run).

c) Lớp vào lúc khác nhau, trạng thái riêng từng lớp

“Mỗi lớp đi qua cold start riêng và vào vòng gán nhãn ở thời điểm khác nhau (‘Runs once per class, per project … Classes join the loop at different times’).”

Flow trạng thái:

text
DEFINED → GOLD_READY → DRAFTED → SCORED → { STAGE1_WITH_DRAFTS (YES) | STAGE1_FROM_SCRATCH (NO) } → STAGE2
Đúng tinh thần slide 1 ô 1–3–5 + ô YES/NO. Giữ nguyên, chỉ cần sau này FID‑005/FID‑006/FID‑007 bám vào flow này.

2. Những chỗ nên siết lại cho sát đề bài hơn
2.1. data_root + cô lập dữ liệu
Hiện tại:

“data_root: projects/\<mã>/data — mọi ảnh / nhãn của dự án nằm dưới đây”  
“Mọi đường dẫn dữ liệu được phân giải bên trong data_root của dự án. Đường dẫn ra ngoài (.., ổ khác) bị chặn.”

Gợi ý chỉnh:

Ghi rõ:

Ảnh thô: data_root/images/

Nhãn / gold / dev / stored preds: data_root/labels/, data_root/gold/, data_root/dev/, data_root/preds/.

Thêm một câu:

“Mọi module LVL (VLM, chấm, SAM, Stage 2) chỉ được phép đọc qua project.py, không được tự mở đường dẫn ngoài data_root.”

Để sau này dễ test “không đọc chéo dự án”.

2.2. Định nghĩa lớp: thêm ví dụ sát LineVue
Hiện tại:

yaml
classes:
  - name: <tên lớp>
    type: box
    prompts: ["<câu mô tả>"]
    anchors: []
    added: YYYY-MM-DD
Gợi ý thêm ví dụ cụ thể:

yaml
classes:
  - name: broken insulator
    type: box
    prompts:
      - "broken insulator on the transmission line"
      - "damaged insulator on the power line"
    anchors:
      - images/anchors/broken_insulator_01.jpg
    added: 2026-10-11
  - name: vegetation near conductor
    type: box
    prompts:
      - "trees or branches close to the power line"
    anchors: []
    added: 2026-10-15
Để James nhìn vào là thấy đúng “LineVue world”, không còn mùi Hydro.

2.3. Trạng thái lớp: bổ sung trường cho quyết định YES/NO
Hiện tại:

“Mỗi lớp có một dòng trong classes_state.json: trạng thái, ngày chuyển, ai chuyển, mã bằng chứng (EXP / tệp chấm).”  
“YES / NO cần quyết định của người, ghi tên. Công cụ không tự quyết (OPN-04).”

Gợi ý format rõ ràng hơn:

json
{
  "broken insulator": {
    "state": "STAGE1_WITH_DRAFTS",
    "history": [
      {"from": "DEFINED", "to": "GOLD_READY", "at": "2026-10-12", "by": "James", "evidence": "EXP-101"},
      {"from": "GOLD_READY", "to": "DRAFTED", "at": "2026-10-13", "by": "Van", "evidence": "LVL-EXP-001"},
      {"from": "DRAFTED", "to": "SCORED", "at": "2026-10-14", "by": "Van", "evidence": "LVL-EXP-001"},
      {"from": "SCORED", "to": "STAGE1_WITH_DRAFTS", "at": "2026-10-15", "by": "James", "decision": "YES", "threshold": "F1>=0.6"}
    ]
  }
}
Để sau này FID‑005/FID‑006 có chỗ bám: decision, threshold.

2.4. Kiểm hợp lệ: thêm ràng buộc theo đề bài
Hiện tại T1:

“type ngoài {box, point} → lỗi; thiếu data_root → lỗi”

Gợi ý thêm:

Tên lớp:

Không trùng trong cùng dự án

Không rỗng

Cho phép dấu, khoảng trắng (đã ghi ở T5).

Prompts:

Ít nhất 1 câu

Không toàn khoảng trắng

Câu đầu là câu dùng cho VLM zero‑shot (ghi rõ).

independence_unit:

Nếu khai, phải tồn tại trong metadata dataset

Nếu không khai, project.py phải log rõ “fallback to group by video/run”.

3. Những câu nên thêm để “khóa” đúng đề bài LineVue
Anh có thể thêm vài câu kiểu “statement” để sau này không bị hiểu lệch:

Về không gộp khách:

“Một project.yaml tương ứng với một khách / một site / một bộ dữ liệu LineVue. LVL không bao giờ gộp dữ liệu từ hai khách khác nhau vào cùng dự án.”

Về lớp vào loop ở thời điểm khác nhau:

“Các lớp trong cùng một dự án không bắt buộc đi cùng tiến độ. Một lớp có thể đang ở STAGE2 trong khi lớp khác vẫn ở GOLD_READY.”

Về cold start per class:

“Mọi phép đo VLM zero‑shot và quyết định YES/NO được thực hiện riêng cho từng lớp, không gộp lớp khi đánh giá ‘good enough’.”

4. Gợi ý bước tiếp theo cho FID‑002
Nếu anh muốn FID‑002 “v0.2 sát đề bài”, em đề xuất:

Thêm một mục 3.4 “Ví dụ dự án LineVue giả”  
Một project.yaml + classes_state.json nhỏ, đúng kiểu James hay thích nhìn.

Thêm 1–2 test case mô phỏng LineVue  
tests/test_lvl_project.py:

Dự án “linevue_demo” với 3 lớp (broken insulator, vegetation, missing spacer).

Thêm lớp thứ 4 sau khi 3 lớp đã vào STAGE2, kiểm T3.