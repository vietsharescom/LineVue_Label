# Yêu cầu của Andy (chủ dự án) — nguyên văn, phiên LVL 2026-10-17 (03): chỉ tiêu đánh giá theo chuẩn trong template báo cáo
> Nguồn đầu vào chỉ đọc (AIMS_MANUAL §6). Claude chép **nguyên văn** lời Andy trong chat (hàng đợi #610–#612), không sửa câu chữ.

## 1. Câu hỏi
- (#610) "đénh giá cho model detect thì thường dùng chỉ tiêu nào chuẩn"
- (#611) "vì sao trong các báo cáo khg theo chẩun này"

## 2. Yêu cầu
- (#612) "trong hệ thống iso của linvue có quy chuẩn template vè bào cáo. hãy bổ sung bộ tiêu chu6ản này vào tương ứng ví dụ detect cần bộ nào và mask dùng loại nào theo chuẩn."

## 2b. Duyệt + yêu cầu tiếp (#613–#617)
- "duyệt và cập nhật lại báo cáo theo các chỉ số mới quy định. "D:\LineVue_Label\docs\records\reports\LVL-RPT-014_20261017_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI\LVL-RPT-014_LINEVUE_KHAO_SAT_DATASET_TRIEN_KHAI_v0.5.docx" ngoài ra, báo cáo này phần dataset cách chia theo 12 khung ~12 khung gần như giống hệt. căn cứ vào đâu vàđã chia lại theo nhậ định này chưa? cập nhật kết quả mới nhất theo chỉ tiêu mới. và so cho tôi với các chỉ tiêu khác trước đây như rf yolo ground dino...thì nó đạt được mức độc nào rồi, và point mới thì thế nào? có nên áp dụng point cho thử nghiệm tiếp theo đi qua sam 3?"

## 3. Bối cảnh (Claude ghi, không phải lời Andy)
Claude trả lời #611 (V0, đọc tệp): các EXP chấm F1 @ IoU ≥ 0,3 để khớp thang Auto_Label (LVL-FID-001 T1), không theo COCO / VOC; VLM zero-shot không có điểm tin cậy nên không tính được mAP / AUROC; luật #451 báo James chỉ P / R / F1; LineVue chỉ có nhãn cấp ảnh.
