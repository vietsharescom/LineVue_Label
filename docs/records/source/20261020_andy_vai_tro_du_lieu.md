# Andy — vai trò từng tập dữ liệu LineVue cho lần chạy lại (2026-10-20, #1255)
Nguồn: tin nhắn Andy trong phiên SES-20261020-01 (#1255), khi yêu cầu "viết cập nhật mới fid" (FID-008 v1.2) sau README EXP-041. Nguyên văn (Andy dán bảng, mất định dạng cột):

> viết cập nhật mới fid. lưu ý các câu hỏi về gold_andy✅⚠️ đã bị lộ nhiều lầnDev / Validationhold → gold mới✅✅Final evaluationtrain_fit❌❌Traintest (inspection_14)thường giữ khóa✅ cuối cùngBàn giao / đề thi

Claude đọc lại thành bảng (cột 2 / 3 theo thứ tự ký hiệu Andy ghi; tên cột do Claude suy — V3, Andy sửa nếu sai):
| Tập | Dùng để chấm | Sạch (chưa lộ) | Vai trò |
|---|---|---|---|
| gold_andy | ✅ | ⚠️ đã bị lộ nhiều lần | Dev / Validation |
| hold → gold mới | ✅ | ✅ | Final evaluation |
| train_fit | ❌ | ❌ | Train |
| test (inspection_14) | thường giữ khoá | ✅ (dùng cuối cùng) | Bàn giao / đề thi |

Liên quan: tên "gold_andy" (Andy #1247) = Gold LineVue v1 (`projects/linevue/gold_linevue/v1`, EXP-038, QĐ 67 / 68); EXP-041 Q1; RPT-021.
