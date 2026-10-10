# START_ENGINE.md -- Huong dan su dung ISO Framework
# GitHub: https://github.com/vietsharescom/iso-framework
# Dung cho MOI MAY: Desktop (D:\) | Laptop (C:\) | Bat ky o nao
# Claude doc file nay bat ky luc nao can context
# ============================================================================

##############################################################################
## PHAN 0 -- CAI DAT LAN DAU (1 LAN tren moi may)
##############################################################################

**CACH A -- May moi / Laptop (lay tu GitHub):**
```powershell
# Laptop -- dat vao C:\Projects\
git clone https://github.com/vietsharescom/iso-framework C:\Projects\ISO_framework

# Desktop -- dat vao D:\
git clone https://github.com/vietsharescom/iso-framework D:\ISO_framework
```

**CACH B -- Da co folder tren Desktop D:\:**
```
Khong can lam gi them -- da san sang su dung.
```

**Setup Python sau khi clone (1 lan):**
```powershell
cd C:\Projects\ISO_framework     # hoac D:\ISO_framework
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest tests\ -v       # phai: 137/137 PASS
```

---

##############################################################################
## PHAN 1 -- DU AN MOI (1 lan cho moi project)
##############################################################################

### B1.1 -- Tao thu muc project

```powershell
# Desktop (D:\):
D:\ISO_framework\scripts\New-Project-NoGit.ps1 `
  -Name "TenProject" -Path "D:\TenProject"

# Laptop (C:\):
C:\Projects\ISO_framework\scripts\New-Project-NoGit.ps1 `
  -Name "TenProject" -Path "C:\Projects\TenProject"

# Script tu dong nhan duong dan -- khong phan biet o C:\ hay D:\
```

### B1.2 -- Dien form thong tin (~15 phut)

```
Mo  :  [ProjectPath]\PROJECT_INFO_FORM.md
Mau :  [ProjectPath]\PROJECT_INFO_FORM_EXAMPLE.md  (xem de biet cach dien)

8 sections can dien -- xoa [ ] thay bang thong tin that:
  1. IDENTITY     Code, Name, Owner, Stack, Path dung duong dan thuc tren may nay
  2. PROBLEM      Van de, gia tri, Hills, Metrics, Out-scope
  3. USERS/DOMAIN Persona, As-Is, Domain vocabulary chuyen nganh
  4. DATA/AI      Input type, Dataset link, Model, Nguong chinh xac
  5. REGULATORY   EU AI Act tier, GDPR/HIPAA/PDPA, Human oversight
  6. CONSTRAINTS  Legal, Technical, Budget, Timeline
  7. RISKS        3 rui ro + bien phap kiem soat (L0-L10)
  8. ATTACHED     Ten file se add qua [+] trong Claude Code
```

### B1.3 -- AI tu dong dien 5 setup docs

```
1. Mo VSCode:   code D:\TenProject   hoac   code C:\Projects\TenProject
2. Nhan [+]  -> chon PROJECT_INFO_FORM.md (+ file bo sung neu co)
3. Mo file   -> CLAUDE_INIT_PROMPT.md
4. Copy TOAN BO noi dung -> Dan vao Claude Code chat -> Enter
5. Doi Claude dien xong, hien bang tom tat
6. Kiem tra bang -> goi: APPROVED
```

Claude tu dong dien 5 file nay:
```
CLAUDE.md                            AI doc moi session (tu dong)
docs/cl04_context/AIMS_SCOPE.md      Pham vi he thong
docs/cl08_operation/BRS.md           Yeu cau nghiep vu
docs/cl05_leadership/AI_POLICY.md    Chinh sach AI
docs/cl06_planning/RISK_REGISTER.md  Danh sach rui ro (R-P01+)
```

### B1.4 -- Feature dau tien

```
1. Copy:   docs/features/FID_TEMPLATE.md
       ->  docs/features/[CODE]-FID-001_[YYYYMMDD].md
2. Dien 9 sections trong FID -> Status = APPROVED
3. Claude: "Build [CODE]-FID-001_[YYYYMMDD]"
4. Test:   python -m pytest tests\ -v   (100% PASS)
5. Log:    Cap nhat CHANGELOG.md
6. Commit: git commit -m "feat(L1): mo ta [FID-001]"
```

---

##############################################################################
## PHAN 2 -- MOI PHIEN LAM VIEC (hang ngay)
##############################################################################

### 2.1 Bat dau phien

```powershell
# Mo PowerShell TRONG THU MUC PROJECT (khong phai ISO_framework)
cd D:\TenProject                 # Desktop
cd C:\Projects\TenProject        # Laptop

.\scripts\Start-Session.ps1 -Code "DS" -Duration 90   # bat timer tu dong
.\venv\Scripts\Activate.ps1                            # kich hoat Python
python -m pytest tests\ -v                             # kiem tra baseline
```

Trong Claude Code chat -- dan 1 lan dau phien:
```
Resume project [CODE].
Read CLAUDE.md (done automatically) + docs/records/LATEST_SESSION.md.
Continue: [FID-00N hoac mo ta viec can lam]
```

**Timer tu dong bao (sau khi chay Start-Session.ps1):**
```
80% gio -> Beep 2 lan + Windows notification: "Chuan bi tom tat"
90% gio -> Beep 3 lan + notification: "DUNG LAI, chay End-Session"
Het gio -> Beep 5 lan + notification: "HET GIO"
```

### 2.2 Lam viec voi FID

```
[+] Add file FID dang lam vao chat
Claude: "Build [CODE]-FID-00N_[DATE]"
python -m pytest tests\ -v        (100% PASS)
Cap nhat CHANGELOG.md
git commit -m "feat(L{N}): mo ta [FID-00N]"
```

### 2.3 Ket thuc phien

```powershell
.\scripts\End-Session.ps1 -Code "DS"
# Script hoi 5 cau ngan -> tu dong tao 2 file:
```

```
docs/records/[CODE]-SES-[YYYYMMDD]-[NNN].md   <- Session log (luu tru)
docs/records/LATEST_SESSION.md                 <- Bo nho Claude phien sau
```

---

##############################################################################
## PHAN 3 -- KHI THAY DOI FORM PROJECT_INFO_FORM.md
##############################################################################

```powershell
# Buoc 1: Sua form (tay)
# Mo PROJECT_INFO_FORM.md -> sua -> luu

# Buoc 2: Auto-sync CLAUDE.md
.\scripts\Sync-ProjectInfo.ps1          # cap nhat CLAUDE.md tu dong
                                        # in ra lenh de dan vao chat

# Buoc 3: Sync 4 docs con lai qua Claude
# [+] add PROJECT_INFO_FORM.md
# Mo CLAUDE_SYNC_PROMPT.md -> copy -> dan vao chat -> Enter
# Xac nhan bang tom tat
```

---

##############################################################################
## PHAN 4 -- DONG BO DESKTOP <-> LAPTOP
##############################################################################

**Hang ngay -- sau khi lam xong:**
```powershell
git add .
git commit -m "..."
git push                    # day len GitHub
```

**Sang may khac:**
```powershell
git pull                    # keo ve, tiep tuc lam
```

**Lan dau tao GitHub repo cho project moi:**
```powershell
# Tren GitHub web: tao repo moi -> lay URL
git remote add origin https://github.com/vietsharescom/[ten-project].git
git push -u origin master

# May thu 2 clone ve:
git clone https://github.com/vietsharescom/[ten-project] [duong-dan-local]
```

**Khi doi may -- cap nhat Local Path:**
```
Mo PROJECT_INFO_FORM.md -> sua dong "Local Path" -> luu
Chay: .\scripts\Sync-ProjectInfo.ps1
```

---

##############################################################################
## PHAN 5 -- LENH GIT THUONG DUNG
##############################################################################

```powershell
git status                                          # Trang thai hien tai
git log --oneline -10                               # 10 commit gan nhat
git diff                                            # Thay doi chua stage
git add [file hoac thu-muc]                         # Stage file
git commit -m "feat(L1): mo ta [FID-001]"           # Commit
git push                                            # Day len GitHub
git pull                                            # Keo tu GitHub
git remote -v                                       # Kiem tra remote

# Ket noi GitHub lan dau (thay [ten-project]):
git remote add origin https://github.com/vietsharescom/[ten-project].git
git push -u origin master
```

---

##############################################################################
## PHAN 6 -- MA SO TAI LIEU (tra cuu nhanh)
##############################################################################

| Loai tai lieu    | Format                        | Vi du                  |
|------------------|-------------------------------|------------------------|
| Feature (FID)    | [CODE]-FID-[NNN]_[YYYYMMDD]   | DS-FID-001_20260523    |
| Session log      | [CODE]-SES-[YYYYMMDD]-[NNN]   | DS-SES-20260523-001    |
| Bien ban hop     | [CODE]-MOM-[YYYYMMDD]-[NNN]   | DS-MOM-20260601-001    |
| Audit report     | [CODE]-AUD-[YYYYMMDD]-[NNN]   | DS-AUD-20260701-001    |
| Test report      | [CODE]-TST-[NNN]_[YYYYMMDD]   | DS-TST-001_20260523    |
| Corrective       | CA-[NNN]_[YYYYMMDD]           | CA-001_20260708        |
| Risk entry       | R-[A/S/D/G/P][NN]             | R-P01                  |
| Requirement      | SRS-L[N]-[NNN]                | SRS-L1-003             |
| Business obj     | BO-[NNN]                      | BO-001                 |

---

##############################################################################
## PHAN 7 -- XU LY SU CO
##############################################################################

**Claude bi confused / pending -- dan vao chat:**
```
RESET. Re-read CLAUDE.md and docs/records/LATEST_SESSION.md.
Ignore previous confused state.
Report: current project, active FID, last test result, next task.
```

**Tests that bi fail truoc khi commit:**
```powershell
python -m pytest tests\ -v --tb=short    # xem chi tiet loi
# Sua loi -> chay lai -> 100% PASS moi commit
```

**Quen dang o FID nao:**
```powershell
Get-ChildItem docs\features\ -Filter "*.md" | Sort-Object LastWriteTime -Descending
# File moi nhat = FID dang lam
```

---

##############################################################################
## PHAN 8 -- QUY TAC TUYET DOI
##############################################################################

```
[X] KHONG code truoc khi FID Status = APPROVED
[X] KHONG commit khi test chua 100% PASS
[X] KHONG sua src/core/ hoac src/audit/
[X] KHONG de AI tu dong luu ket qua -- phai nguoi review + approve
[X] KHONG mo thu muc project khac khi dang lam viec trong project nay
[V] LUON cap nhat CHANGELOG.md truoc khi commit feat hoac fix
[V] LUON chay End-Session.ps1 truoc khi dong VSCode
[V] LUON git push sau moi phien lam viec co commit
```

---

##############################################################################
## PHU LUC -- FILE CAN BIET
##############################################################################

| File | Vi tri | Dung khi nao |
|------|--------|--------------|
| START_ENGINE.md | Root | Doc nay -- huong dan tong the |
| PROJECT_INFO_FORM.md | Root | Dien thong tin project moi |
| PROJECT_INFO_FORM_EXAMPLE.md | Root | Xem mau da dien san |
| CLAUDE_INIT_PROMPT.md | Root | Dan vao chat LAN DAU khoi tao |
| CLAUDE_SYNC_PROMPT.md | Root | Dan vao chat KHI SUA form |
| CLAUDE.md | Root | Claude tu doc -- khong can dan tay |
| docs/records/LATEST_SESSION.md | docs/records/ | Bo nho Claude giua cac phien |
| docs/features/FID_TEMPLATE.md | docs/features/ | Mau cho moi feature |
| docs/cl07_support/NAMING_CONVENTION.md | docs/cl07_support/ | Quy tac dat ten |

---

*START_ENGINE v2.0 | GitHub: https://github.com/vietsharescom/iso-framework*
*Desktop: D:\ISO_framework | Laptop: C:\Projects\ISO_framework*
*ISO/IEC 42001:2023 + EU AI Act + IBM Design Thinking*
