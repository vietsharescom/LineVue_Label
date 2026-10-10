# LineVue_Label (LVL)
Dự án auto-label khách số 1 — nhãn mask cho lớp lỗi mới từ 0 nhãn (slide James 09/10). Code gán nhãn lõi: CAL `D:\Auto_Label` (theo tag).

| Cần | Ở đâu |
|---|---|
| **Yêu cầu dự án (SRS)** — vấn đề, mục tiêu, yêu cầu, truy vết | [docs/iso/SRS.md](docs/iso/SRS.md) |
| Kiến trúc + thiết kế + lưu đồ | [docs/iso/SOFTWARE_ARCHITECTURE.md](docs/iso/SOFTWARE_ARCHITECTURE.md) |
| **Sổ tay quản lý** — trình tự, hồ sơ, đặt tên, phiên bản, lưu trữ, kiểm soát AI, mở / đóng phiên | [docs/iso/AIMS_MANUAL.md](docs/iso/AIMS_MANUAL.md) |
| Trạng thái + việc đang làm + việc mở | [PROJECT_STATUS.md](PROJECT_STATUS.md) |
| Chỉ mục mọi hồ sơ (FID, phiên, ngày, thí nghiệm, báo cáo…) | [docs/records/INDEX.md](docs/records/INDEX.md) |
| Tên cũ → tên mới | [docs/records/NAME_MAP.md](docs/records/NAME_MAP.md) |
| **Thí nghiệm** — mỗi mã một thư mục (kế hoạch, kết quả, hình, Word) | `experiments/LVL-EXP-…/` (mẫu `EXP_TEMPLATE.md`; chạy `python scripts/run_exp.py LVL-EXP-NNN -- <lệnh>`) |
| Đưa tài liệu / ảnh / dataset vào | thả vào `_inbox/` (hoặc dán chat + `lưu tham khảo: <chủ đề>`) — AIMS_MANUAL §13.3 |
| Thẻ dataset · tài liệu tham khảo | `docs/records/datasets/` · `docs/records/references/` |
| Tư vấn kiểm chéo (AI khác / dev) | `docs/records/consultations/` (mẫu `CONS_TEMPLATE.md`, quy định AIMS_MANUAL §12) |
| Nguồn chép từ CAL | [docs/records/COPY_MANIFEST.md](docs/records/COPY_MANIFEST.md) |
| Đường dẫn về Auto_Label | [docs/iso/CAL_REFERENCES.md](docs/iso/CAL_REFERENCES.md) |
| Thay đổi | [CHANGELOG.md](CHANGELOG.md) |

Kiểm quy định: `python -m pytest tests -q` (chạy `scripts/check_docs.py`). Template ISO gốc: `D:\ISO_framework` tag `iso-framework-v1.1`.
