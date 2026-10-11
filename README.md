# LineVue_Label (LVL)
Dự án mới theo đề bài **3 slide James 09/10** (họp với trưởng dự án): cold start cho lớp mới bằng **VLM + SAM 3 + gold set**, rồi vòng gán nhãn 2 stage với **model pre-label riêng của dự án**; Phase 1: thử GPT, đánh giá VLM mở họ Qwen tại chỗ, dựng pipeline một người dùng.
**Mọi yêu cầu / thiết kế chỉ dựa vào [docs/records/source/](docs/records/source/)** (Andy 2026-10-11).

| Cần | Ở đâu |
|---|---|
| **Đề bài gốc** — 3 slide James | [docs/records/source/20261009_james_slides/all.jpg](docs/records/source/20261009_james_slides/all.jpg) |
| Lời Andy nguyên văn · mô tả của Andy (tham khảo) | [docs/records/source/20261011_andy_yeu_cau.md](docs/records/source/20261011_andy_yeu_cau.md) · `docs/records/source/PIPELINE LINEVUE.md` |
| **Yêu cầu (SRS)** — mỗi yêu cầu truy về một ô slide | [docs/iso/SRS.md](docs/iso/SRS.md) |
| Kiến trúc + thiết kế | [docs/iso/SOFTWARE_ARCHITECTURE.md](docs/iso/SOFTWARE_ARCHITECTURE.md) |
| **Sổ tay quản lý** — trình tự, hồ sơ, đặt tên, phiên bản, lưu trữ, kiểm soát AI, mở / đóng phiên | [docs/iso/AIMS_MANUAL.md](docs/iso/AIMS_MANUAL.md) |
| Trạng thái + việc đang làm (tiến độ việc: Jira project `LVL`) | [PROJECT_STATUS.md](PROJECT_STATUS.md) |
| Chỉ mục mọi hồ sơ | [docs/records/INDEX.md](docs/records/INDEX.md) |
| Tên cũ → tên mới / tệp đã xoá | [docs/records/NAME_MAP.md](docs/records/NAME_MAP.md) |
| Thí nghiệm — mỗi mã một thư mục | `experiments/LVL-EXP-…/` (mẫu `EXP_TEMPLATE.md`; chạy `python scripts/run_exp.py LVL-EXP-NNN -- <lệnh>`) |
| Đưa tài liệu / ảnh / dataset vào | thả vào `_inbox/` — AIMS_MANUAL §13.3 |
| Thẻ dataset · tham khảo · tư vấn | `docs/records/datasets/` · `docs/records/references/` · `docs/records/consultations/` |
| Nguồn đầu vào + sha256 | [docs/records/COPY_MANIFEST.md](docs/records/COPY_MANIFEST.md) |
| Thay đổi | [CHANGELOG.md](CHANGELOG.md) |

Kiểm quy định: `python -m pytest tests -q` (chạy `scripts/check_docs.py`). Template ISO: `D:\ISO_lean_template`.
