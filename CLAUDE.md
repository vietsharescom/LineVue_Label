# CLAUDE.md — LineVue_Label (LVL)
# Con trỏ cho Claude đọc mỗi phiên. KHÔNG chứa quy định riêng — mọi quy định ở docs/iso/AIMS_MANUAL.md (nguồn duy nhất).
# ============================================================================

## ⛔ LVL ĐÃ ĐÓNG BĂNG (2026-10-28, QĐ 170 sửa lần 3)
Dự án làm tiếp ở **`D:\AutoLine`** (LVL-RPT-040 v0.8; bàn giao: LVL-RPT-041). Ở LVL **không làm việc mới, không sửa code / cấu hình / dữ liệu**; chỉ tra cứu. Mốc: tag `lvl-v1.5-final` + manifest đóng băng `docs/records/reports/LVL-RPT-041_…/manifest_dong_bang_lvl_20261028.json` (sha256 tổng `b83a6d90…`). Mở lại = QĐ mới của Andy. **Cấm xoá `D:\Auto_Label`** (bản duy nhất Hydro / DS-005 / DS-006 + model SAM 3).

## DỰ ÁN
Owner: Andy Phan (Viet) | Maple Leaf Group, Canada | tiếng Việt mặc định (tài liệu gửi James: tiếng Anh).
Dự án mới theo **3 slide James 09/10**: cold start cho lớp mới (VLM + SAM 3 + gold set) → vòng gán nhãn 2 stage với model pre-label riêng của dự án; Phase 1: thử GPT, đo VLM mở họ Qwen tại chỗ, pipeline một người dùng. Code viết mới trong LVL.
**MỌI YÊU CẦU / THIẾT KẾ CHỈ DỰA VÀO `docs/records/source/`** (Andy 2026-10-11, "ngay từ lúc này"). Dự án cũ `D:\Auto_Label` **không phải nguồn yêu cầu**. Hydro: ~~chỉ làm dataset thử~~ → **chuẩn nhãn + nền huấn luyện** (QĐ 161 / 162 / 164 / 166; sửa 2026-10-28, RPT-039 B1).

## ĐỌC GÌ
```
PROJECT_STATUS.md                 ĐẦU MỖI PHIÊN — WORKING_ON, việc tiếp, việc mở
docs/iso/AIMS_MANUAL.md           Sổ tay: vai trò · trình tự §3 · hồ sơ §4 · đặt tên + phiên bản §5 · lưu trữ §6 · truy vết §7
                                  · kiểm soát AI 5 lớp §8 · kiểm tra bằng code §9 · mở / đóng phiên §11
docs/iso/SRS.md                   Yêu cầu + truy vết (CÁI GÌ)
docs/iso/SOFTWARE_ARCHITECTURE.md Kiến trúc + thiết kế (THẾ NÀO)
docs/records/source/              ĐỀ BÀI GỐC — 3 slide James + lời Andy nguyên văn (+ mô tả Andy, chỉ tham khảo)
```

## 5 ĐIỀU KHÔNG BAO GIỜ QUÊN (tóm tắt AIMS_MANUAL §8 — bản đầy đủ ở đó)
1. Không claim khi chưa có bằng chứng (V0–V3); không bịa đường dẫn, lệnh, số.
2. Không làm khi việc chưa có trong SRS / FID chưa APPROVED; mỗi yêu cầu truy về một tệp trong `docs/records/source/`.
3. Chỉ làm trong `D:\LineVue_Label`; dự án khác chỉ đọc, không ghi (ngoại lệ QĐ 95: `D:\cv-auto-labeling-tool-26f\research\andy\` + `.gitignore` repo nhóm; commit / push repo nhóm hỏi Andy); không secrets; dữ liệu khách ngoài git, không gộp; GPT chỉ dữ liệu công khai (ngoại lệ LineVue — QĐ 36: được gửi AI ngoài + GitHub; ảnh vẫn ngoài git, chỉ commit thẻ DS + sha256).
4. Hỏi Andy trước: commit · push · xoá / di chuyển tệp · gửi ngoài · tải > 1 GB · tiêu tiền · licence · đổi quyết định.
5. Ghi ngay (WORKING_ON, việc, quyết định, sai sót) vào PROJECT_STATUS; cuối phiên `end`.

`start` / `note` / `end` → `.claude/commands/`.

## BẪY MÔI TRƯỜNG
Git Bash nuốt `\` trong path Windows và heredoc → PowerShell hoặc script file · `PYTHONIOENCODING=utf-8` khi in tiếng Việt · không có LibreOffice / pandoc: Word COM + python-docx · commit message nhiều dòng: PowerShell 5.1 `Out-File -Encoding utf8` ghi **BOM** → dính vào đầu message (`git commit -F`); ghi bằng tool Write vào scratchpad, hoặc `[IO.File]::WriteAllText(p, t, (New-Object Text.UTF8Encoding $false))`; `git commit -F -` + here-string không chạy (gặp ở commit `685582e`, 2026-10-10).
