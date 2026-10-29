# QĐ 163 — Andy 2026-10-28: gom dataset ngoài về LVL ("tất cả nếu cần dùng")

Nguồn: chat phiên LVL 2026-10-28 (SES-20261028-01), lời Andy nguyên văn, hàng đợi #2065 — sau RPT-036 v0.6 §10.6–§10.7 (khảo sát `D:\Auto_Label\data\raw` + `C:\Users\PC\Downloads\NewData`).

- #2065: "ok tập trung dataset lại"
- Claude hỏi lại (câu ngắn hai nghĩa, L4): (1) "Tập trung dataset lại" nghĩa là việc nào? → Andy chọn **"Gom về LVL (Recommended)"** (mô tả lựa chọn: chép các bộ đã chọn vào `D:\LineVue_Label\data\raw\` (ngoài git) + thẻ DS mới + bảng tổng hợp một chỗ; nguồn giữ nguyên — sao chép, không di chuyển). (2) Nếu gom về LVL: chép những bộ nào? (cable damage · cable-damage-algo · transmission-line.v3i · high-voltage-lines + MPCD) → Andy: **"all nếu cần dùng"**.
- Andy nhắn tiếp: **"đồng ý"**

Ghi chú Claude (không phải lời Andy): "cần dùng" hiểu theo RPT-036 §10.6–§10.7 = 5 bộ: RF100 cable damage (DS-003) · cable-damage-algo (DS-004) · transmission-line.v3i (DS-005) · high-voltage-transmission-lines (DS-006) · MPCD (DS-007). **Không chép:** cable-damage-fsod-clca (⊂ cable damage), araz (trùng bản Auto_Label, miền xa / drone), Furnas (linh kiện), bộ ống / kim loại kinectrics_general_sector2, Wire Rope (cáp thép — chỉ khi cần). Tổng ~464 MB (< 1 GB).
