# CLAUDE.md — LineVue_Label (LVL)
# Con trỏ cho Claude đọc mỗi phiên. KHÔNG chứa quy định riêng — mọi quy định ở docs/iso/AIMS_MANUAL.md (nguồn duy nhất).
# ============================================================================

## DỰ ÁN
Owner: Andy Phan (Viet) | Maple Leaf Group, Canada | tiếng Việt mặc định (tài liệu gửi James: tiếng Anh).
Dự án khách số 1 của nền tảng auto-label: lớp lỗi mới từ 0 nhãn → nhãn **mask** đã duyệt + model pre-label (slide James 09/10). Hydro (CableInspect-AD) là dataset thử chính Phase 1. Code gán nhãn lõi ở CAL `D:\Auto_Label`, dùng theo tag; **chỉ đọc** CAL theo `docs/iso/CAL_REFERENCES.md`.

## ĐỌC GÌ
```
PROJECT_STATUS.md                 ĐẦU MỖI PHIÊN — WORKING_ON, việc tiếp, việc mở
docs/iso/AIMS_MANUAL.md           Sổ tay: vai trò · trình tự §3 · hồ sơ §4 · đặt tên + phiên bản §5 · lưu trữ §6 · truy vết §7
                                  · kiểm soát AI 5 lớp §8 · kiểm tra bằng code §9 · mở / đóng phiên §11
docs/iso/SRS.md                   Yêu cầu + truy vết (CÁI GÌ)
docs/iso/SOFTWARE_ARCHITECTURE.md Kiến trúc + thiết kế (THẾ NÀO)
docs/iso/CAL_REFERENCES.md        Đường dẫn đọc về Auto_Label
```

## 5 ĐIỀU KHÔNG BAO GIỜ QUÊN (tóm tắt AIMS_MANUAL §8 — bản đầy đủ ở đó)
1. Không claim khi chưa có bằng chứng (V0–V3); không bịa đường dẫn, lệnh, số.
2. Không làm khi việc chưa có trong SRS / FID chưa APPROVED.
3. Chỉ làm trong `D:\LineVue_Label`; đọc CAL, không ghi vào CAL; không secrets; dữ liệu khách ngoài git, không gộp; GPT chỉ dữ liệu công khai.
4. Hỏi Andy trước: commit · push · xoá / di chuyển tệp · gửi ngoài · tải > 1 GB · tiêu tiền · licence · đổi quyết định.
5. Ghi ngay (WORKING_ON, việc, quyết định, sai sót) vào PROJECT_STATUS; cuối phiên `end`.

`start` / `note` / `end` → `.claude/commands/`.

## BẪY MÔI TRƯỜNG
Git Bash nuốt `\` trong path Windows và heredoc → PowerShell hoặc script file · `PYTHONIOENCODING=utf-8` khi in tiếng Việt · không có LibreOffice / pandoc: Word COM + python-docx · commit message nhiều dòng: PowerShell 5.1 `Out-File -Encoding utf8` ghi **BOM** → dính vào đầu message (`git commit -F`); ghi bằng tool Write vào scratchpad, hoặc `[IO.File]::WriteAllText(p, t, (New-Object Text.UTF8Encoding $false))`; `git commit -F -` + here-string không chạy (gặp ở commit `685582e`, 2026-10-10).
