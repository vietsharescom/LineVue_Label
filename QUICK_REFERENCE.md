# QUICK_REFERENCE.md -- ISO Framework Cheat Sheet
# In ra dan man hinh hoac doc moi khi can
# ============================================================================

##############################################################################
## A. DU AN MOI -- LAM DUNG 1 LAN
##############################################################################

### A1. CHON 1 TRONG 2 CACH TAO PROJECT

**Cach 1 -- Khong Git (don gian, chi o cung):**
```powershell
# Mo PowerShell, chay lenh nay:
D:\ISO_framework\scripts\New-Project-NoGit.ps1 `
  -Name "TenProject" `
  -Path "D:\TenProject"
```

**Cach 2 -- Co Git (clone tu GitHub):**
```powershell
D:\ISO_framework\scripts\New-Project-WithGit.ps1 `
  -Name "TenProject" `
  -Path "D:\TenProject" `
  -GitHubUser "vietshares"
```

---

### A2. DIEN FORM THONG TIN PROJECT (~15 phut)

```
1. Mo file:   D:\TenProject\PROJECT_INFO_FORM.md
2. Doc mau:   D:\TenProject\PROJECT_INFO_FORM_EXAMPLE.md  (de biet cach dien)
3. Dien het 8 sections -- xoa [ ] thay bang thong tin that
4. Luu file
```

**8 Sections can dien:**
| # | Section | Dien gi | Maps to |
|---|---------|---------|---------|
| 1 | IDENTITY | Code, Name, Owner, Stack, Path | CLAUDE.md |
| 2 | PROBLEM & GOALS | Problem, Value, Hills, Metrics, Out-scope | BRS.md |
| 3 | USERS & DOMAIN | Persona, As-Is, Domain vocab | AIMS_SCOPE.md + L1 |
| 4 | DATA & AI | Input type, Dataset, Model, Thresholds | L2/L6 config |
| 5 | REGULATORY | EU AI Act tier, GDPR/HIPAA, Human oversight | AI_POLICY.md |
| 6 | CONSTRAINTS | Legal, Technical, Budget, Timeline | BRS.md |
| 7 | RISKS | 3 risks + control | RISK_REGISTER.md |
| 8 | ATTACHED FILES | File nao them qua [+] | context |

---

### A3. DE AI DIEN 5 SETUP DOCS (chi lam 1 lan)

```
1. Mo VSCode:    code D:\TenProject
2. Trong Claude Code: nhan [+] → chon PROJECT_INFO_FORM.md
3. Neu co them file (Excel, PDF...): nhan [+] chon them
4. Mo file:      D:\TenProject\CLAUDE_INIT_PROMPT.md
5. COPY TOAN BO noi dung trong do
6. DAN vao Claude Code chat → Enter
7. Doi Claude dien xong, hien bang tom tat
8. Doc ky bang tom tat, neu OK → goi: APPROVED
```

**Claude se tu dong dien:**
- `CLAUDE.md` (Identity)
- `docs/cl04_context/AIMS_SCOPE.md`
- `docs/cl08_operation/BRS.md`
- `docs/cl05_leadership/AI_POLICY.md`
- `docs/cl06_planning/RISK_REGISTER.md` (R-P01+)

---

### A4. BAT DAU FEATURE DAU TIEN

```
1. Copy:  docs/features/FID_TEMPLATE.md
      →   docs/features/[CODE]-FID-001_[YYYYMMDD].md
          (VD: DS-FID-001_20260523.md)

2. Dien 9 sections trong FID
3. Set: Status = APPROVED
4. Noi voi Claude: "Build DS-FID-001_20260523"
```

---

##############################################################################
## B. PHAT TRIEN THUONG NGAY -- MOI PHIEN LAM VIEC
##############################################################################

### B1. BAT DAU PHIEN

```powershell
# Mo PowerShell trong thu muc project, chay:
.\scripts\Start-Session.ps1 -Code "DS" -Duration 90

# Duration la so phut (mac dinh 90 phut)
# Script se: log gio bat dau, dat bao 80%, bao 90%, tao report khi ket thuc
```

**Sau do trong Claude Code:**
```
Neu chua pin project: File → Open Folder → D:\TenProject
Nhac Claude context: "Continue [CODE]-FID-00N. Current status: [mo ta ngan]"
```

---

### B2. LAM VIEC VOI FID

```
1. Tao FID:    Copy FID_TEMPLATE → [CODE]-FID-00N_[DATE].md, dien, APPROVED
2. Ra lenh:    "Build [CODE]-FID-00N_[DATE]"
3. Test:       python -m pytest tests\ -v  (phai 100% PASS)
4. CHANGELOG:  Them dong moi vao CHANGELOG.md (bat buoc)
5. Commit:     git add . && git commit -m "feat(L{N}): mo ta [FID-00N]"
```

---

### B3. KET THUC PHIEN

```powershell
# Chay lenh nay TRUOC khi dong VSCode:
.\scripts\End-Session.ps1 -Code "DS"

# Script se: tinh thoi gian, tao file SES report, hoi ban nhung gi da lam
```

---

##############################################################################
## C. KHI THAY DOI FORM PROJECT_INFO_FORM.md
##############################################################################

```
Khi nao dung: Owner thay doi thong tin project (ten, stack, risks, regulatory...)

BUOC 1 -- Sua form (bang tay):
  Mo:  D:\TenProject\PROJECT_INFO_FORM.md
  Sua: Thay doi thong tin can cap nhat
  Luu file

BUOC 2 -- Chay sync script (tu dong cap nhat CLAUDE.md):
  PowerShell trong thu muc project:
  .\scripts\Sync-ProjectInfo.ps1

  -> Script tu dong cap nhat CLAUDE.md IDENTITY
  -> Script in ra sẵn lenh de dan vao chat

BUOC 3 -- Sync 4 docs con lai (qua Claude Code):
  Mo:  D:\TenProject\CLAUDE_SYNC_PROMPT.md
  1. Nhan [+] → add PROJECT_INFO_FORM.md
  2. Copy toan bo noi dung CLAUDE_SYNC_PROMPT.md
  3. Dan vao Claude Code chat → Enter
  4. Doi Claude cap nhat 4 docs, hien bang tom tat
  5. Kiem tra → xac nhan OK
```

**So sanh INIT vs SYNC:**
| | CLAUDE_INIT_PROMPT | CLAUDE_SYNC_PROMPT |
|--|--|--|
| Dung khi | Lan DAU tao project | Moi lan SUA form |
| Lam gi | Viet moi 5 docs tu form | Chi update nhung gi thay doi |
| Nguy co | Ghi de het (ok khi init) | An toan, giu nguyen phan khac |

---

##############################################################################
## D. LENH GIT THUONG DUNG
##############################################################################

```powershell
# Kiem tra trang thai
git status

# Xem lich su commit
git log --oneline -10

# Them file va commit
git add [ten-file]        # them file cu the
git add docs\ src\        # them ca thu muc
git commit -m "feat(L1): mo ta ngan [FID-001]"

# Ket noi GitHub (chi lam 1 lan):
git remote add origin https://github.com/vietshares/[repo-name].git
git push -u origin master

# Push sau do:
git push

# Kiem tra remote:
git remote -v

# Xem thay doi truoc khi commit:
git diff
```

---

##############################################################################
## E. MA SO TAI LIEU -- BANG TRA CUU NHANH
##############################################################################

| Loai tai lieu | Format | Vi du |
|---------------|--------|-------|
| Feature (FID) | `[CODE]-FID-[NNN]_[YYYYMMDD]` | `DS-FID-001_20260523` |
| Session log | `[CODE]-SES-[YYYYMMDD]-[NNN]` | `DS-SES-20260523-001` |
| Bien ban hop | `[CODE]-MOM-[YYYYMMDD]-[NNN]` | `DS-MOM-20260601-001` |
| Audit report | `[CODE]-AUD-[YYYYMMDD]-[NNN]` | `DS-AUD-20260701-001` |
| Test report | `[CODE]-TST-[NNN]_[YYYYMMDD]` | `DS-TST-001_20260523` |
| Corrective action | `CA-[NNN]_[YYYYMMDD]` | `CA-001_20260708` |
| Risk entry | `R-[A/S/D/G/P][NN]` | `R-P01` |
| Requirement | `SRS-L[N]-[NNN]` | `SRS-L1-003` |
| Business obj | `BO-[NNN]` | `BO-001` |

---

##############################################################################
## F. THUOC TINH TUYET DOI (khong bao gio vi pham)
##############################################################################

- NEVER code truoc khi FID Status = APPROVED
- NEVER commit khi test chua 100% PASS
- NEVER sua src/core/ hoac src/audit/
- NEVER de AI tu dong luu ket qua (phai human approve)
- NEVER truy cap thu muc project khac khi dang lam viec o day
- ALWAYS cap nhat CHANGELOG.md khi commit feat/fix

*QUICK_REFERENCE v1.0 | ISO_framework*
