<#
.SYNOPSIS
    Ket thuc phien, chay test, tao session log, cap nhat LATEST_SESSION.md.
    LATEST_SESSION.md la "bo nho" giua cac phien -- Claude doc file nay dau moi phien.

.EXAMPLE
    .\scripts\End-Session.ps1 -Code "DS"
    .\scripts\End-Session.ps1 -Code "DS" -FID "DS-FID-001_20260523"
#>
param(
    [Parameter(Mandatory)][string]$Code,
    [string]$FID = ""
)

$ErrorActionPreference = "Stop"
$endTime     = Get-Date
$sessionDate = $endTime.ToString("yyyyMMdd")
$recordsPath = ".\docs\records"

# --- Tim session file hien tai ---
$sessionFile = $env:ISO_SESSION_FILE
if (-not $sessionFile -or -not (Test-Path $sessionFile)) {
    $latest = Get-ChildItem $recordsPath -Filter "$Code-SES-$sessionDate-*.md" -ErrorAction SilentlyContinue |
              Sort-Object LastWriteTime -Descending | Select-Object -First 1
    $sessionFile = if ($latest) { $latest.FullName } else { "$recordsPath\$Code-SES-$sessionDate-001.md" }
}

$startTime = if ($env:ISO_SESSION_START) {
    try { [datetime]::Parse($env:ISO_SESSION_START) } catch { $endTime.AddHours(-1) }
} else {
    $item = Get-Item $sessionFile -ErrorAction SilentlyContinue
    if ($item) { $item.CreationTime } else { $endTime.AddHours(-1) }
}
$durationMin = [math]::Round(($endTime - $startTime).TotalMinutes)

Write-Host ""
Write-Host "=== KET THUC PHIEN -- $Code ===" -ForegroundColor Cyan
Write-Host "  Thoi luong: $durationMin phut | $($startTime.ToString('HH:mm')) - $($endTime.ToString('HH:mm'))"
Write-Host ""

# --- BUOC 1: Chay test ---
Write-Host "[1/4] Chay tests..." -ForegroundColor Yellow
$testOutput = & python -m pytest tests\ -v --tb=short 2>&1
$testPassed = $LASTEXITCODE -eq 0
$testLines  = $testOutput | Select-String "passed|failed|error" | Select-Object -Last 1
$testResult = if ($testLines) { $testLines.ToString().Trim() } else { "Khong chay duoc" }
$testStatus = if ($testPassed) { "[PASS]" } else { "[FAIL]" }
Write-Host "  $testStatus $testResult" -ForegroundColor $(if ($testPassed) {"Green"} else {"Red"})
if (-not $testPassed) {
    Write-Host "  [!!] Tests FAIL -- can sua truoc khi commit!" -ForegroundColor Red
}
Write-Host ""

# --- BUOC 2: Lay thong tin ---
Write-Host "[2/4] Thong tin phien lam viec:" -ForegroundColor Yellow
if (-not $FID) {
    Write-Host "  FID da lam (Enter neu khong co): " -NoNewline; $FID = Read-Host
}
Write-Host "  Viec da hoan thanh (1 dong): " -NoNewline; $workDone    = Read-Host
Write-Host "  Van de / Blocker (Enter neu khong): " -NoNewline; $issues = Read-Host
Write-Host "  Viec se lam phien sau: " -NoNewline; $nextTask    = Read-Host
Write-Host "  Git commit hash (Enter neu chua commit): " -NoNewline; $commitHash = Read-Host

# --- BUOC 3: Xac dinh so session ---
$existingSessions = @(Get-ChildItem $recordsPath -Filter "$Code-SES-$sessionDate-*.md" -ErrorAction SilentlyContinue)
$sessionNum = [math]::Max(1, $existingSessions.Count).ToString("000")
$sessionId  = "$Code-SES-$sessionDate-$sessionNum"
$sessionFile = "$recordsPath\$sessionId.md"

Write-Host ""
Write-Host "[3/4] Ghi session log: $sessionId.md" -ForegroundColor Yellow

# --- Tao session log ---
$workSection   = if ($workDone)    { $workDone }    else { "Khong ghi chu" }
$issueSection  = if ($issues)      { $issues }      else { "None" }
$nextSection   = if ($nextTask)    { $nextTask }     else { "Chua xac dinh" }
$fidSection    = if ($FID)         { $FID }          else { "N/A" }
$commitSection = if ($commitHash)  { $commitHash }   else { "Chua commit" }

@"
# $sessionId.md
# Session Log | ISO/IEC 42001:2023 Clause 9.1
# ============================================================

Date:       $($endTime.ToString('yyyy-MM-dd'))
Start:      $($startTime.ToString('HH:mm'))
End:        $($endTime.ToString('HH:mm'))
Duration:   $durationMin phut
Project:    $Code
FID:        $fidSection
Commit:     $commitSection

## WORK DONE
$workSection

## TEST RESULTS
$testStatus $testResult

## ISSUES
$issueSection

## NEXT SESSION
$nextSection

*$sessionId | NAMING_CONVENTION v2.0 | ISO/IEC 42001:2023 Cl9.1*
"@ | Out-File $sessionFile -Encoding UTF8

# --- BUOC 4: Cap nhat LATEST_SESSION.md ---
Write-Host "[4/4] Cap nhat LATEST_SESSION.md (bo nho cho Claude)..." -ForegroundColor Yellow

$latestFile = "$recordsPath\LATEST_SESSION.md"

# Doc git log gan nhat
$gitLog = git log --oneline -5 2>$null | Out-String

@"
# LATEST_SESSION.md -- Bo nho AI giua cac phien
# Claude PHAI DOC file nay dau tien moi session moi
# Cap nhat luc: $($endTime.ToString('yyyy-MM-dd HH:mm'))
# ============================================================

## 1. SESSION VỪA KẾT THÚC
Session ID : $sessionId
Date       : $($endTime.ToString('yyyy-MM-dd'))
Duration   : $durationMin phut
FID        : $fidSection
Commit     : $commitSection

## 2. TRANG THAI TEST
$testStatus $testResult

## 3. DA LAM TRONG PHIEN NAY
$workSection

## 4. VAN DE / BLOCKER
$issueSection

## 5. BAT DAU PHIEN SAU -- LAM VIEC NAY TRUOC
$nextSection

## 6. GIT LOG GAN NHAT (5 commits)
$gitLog

## 7. LUU Y QUAN TRONG CHO PHIEN SAU
- NEVER code truoc khi FID Status = APPROVED
- NEVER commit khi test chua 100% PASS
- NEVER sua src/core/ hoac src/audit/
- STAY trong thu muc project nay -- khong truy cap project khac
- Pipeline L0->L10 FROZEN -- khong thay doi thu tu

## 8. CACH KHOI DONG PHIEN SAU
```powershell
# 1. Mo PowerShell trong thu muc project
.\scripts\Start-Session.ps1 -Code "$Code" -Duration 90
# 2. Kich hoat venv
.\venv\Scripts\Activate.ps1
# 3. Kiem tra test
python -m pytest tests\ -v
# 4. Trong Claude Code chat -- dan lenh warm-up:
```
WARM-UP: Resume project $Code.
Read: CLAUDE.md (done automatically) and docs/records/LATEST_SESSION.md.
Last session: $workSection
Next task: $nextSection
FID to continue: $fidSection

---
*LATEST_SESSION v1.0 | Tu dong ghi boi End-Session.ps1 | ISO 42001 Cl9.1*
"@ | Out-File $latestFile -Encoding UTF8

# --- Stop background jobs ---
Get-Job | Stop-Job  -ErrorAction SilentlyContinue
Get-Job | Remove-Job -ErrorAction SilentlyContinue
Remove-Item Env:\ISO_SESSION_* -ErrorAction SilentlyContinue

# --- Ket qua ---
Write-Host ""
Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  PHIEN HOAN THANH                        ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "  Session : $sessionId" -ForegroundColor Cyan
Write-Host "  Tests   : $testStatus $testResult"
Write-Host "  Log     : $sessionFile"
Write-Host "  Memory  : $latestFile  <-- Claude doc file nay phien sau"
Write-Host ""
Write-Host "  CHECKLIST TRUOC KHI DONG:" -ForegroundColor Yellow
Write-Host "   $(if($testPassed){'[V]'}else{'[X]'}) Tests 100% PASS"
Write-Host "   $(if($commitHash){'[V]'}else{'[ ]'}) git commit da chay"
Write-Host "   [ ] CHANGELOG.md da cap nhat"
Write-Host "   [ ] FID Status = DONE (neu hoan thanh tinh nang)"
Write-Host ""

try { [console]::beep(600,250); Start-Sleep -ms 150; [console]::beep(800,400) } catch {}
