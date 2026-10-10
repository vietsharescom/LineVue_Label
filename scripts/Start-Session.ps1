<#
.SYNOPSIS
    Bat dau phien lam viec co hua hen. Dat bao 80% va 90%.
    Tao file session log khi ket thuc.

.EXAMPLE
    .\scripts\Start-Session.ps1 -Code "DS" -Duration 90
    .\scripts\Start-Session.ps1 -Code "TS" -Duration 60 -FID "TS-FID-002_20260524"
#>
param(
    [Parameter(Mandatory)][string]$Code,
    [int]$Duration = 90,
    [string]$FID = ""
)

$ErrorActionPreference = "Stop"

# --- Helper: Windows toast notification ---
function Show-Toast {
    param([string]$Title, [string]$Message, [int]$Beeps = 1)
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $notify = New-Object System.Windows.Forms.NotifyIcon
        $notify.Icon = [System.Drawing.SystemIcons]::Information
        $notify.BalloonTipTitle = $Title
        $notify.BalloonTipText  = $Message
        $notify.BalloonTipIcon  = "Info"
        $notify.Visible = $true
        $notify.ShowBalloonTip(8000)
        Start-Sleep -Milliseconds 200
        $notify.Dispose()
    } catch {}
    # Beep backup
    for ($i = 0; $i -lt $Beeps; $i++) {
        [console]::beep(880, 300)
        Start-Sleep -Milliseconds 150
    }
}

# --- Tinh moc thoi gian ---
$startTime   = Get-Date
$warn80Time  = $startTime.AddMinutes([math]::Round($Duration * 0.80))
$warn90Time  = $startTime.AddMinutes([math]::Round($Duration * 0.90))
$endTime     = $startTime.AddMinutes($Duration)
$sessionDate = $startTime.ToString("yyyyMMdd")
$sessionHour = $startTime.ToString("HHmm")

# --- Xac dinh so thu tu session trong ngay ---
$recordsPath = ".\docs\records"
if (-not (Test-Path $recordsPath)) { New-Item $recordsPath -ItemType Directory -Force | Out-Null }
$todaySessions = @(Get-ChildItem $recordsPath -Filter "$Code-SES-$sessionDate-*.md" -ErrorAction SilentlyContinue)
$sessionNum  = ($todaySessions.Count + 1).ToString("000")
$sessionFile = "$recordsPath\$Code-SES-$sessionDate-$sessionNum.md"

# Luu thong tin phien vao bien moi truong tam
$env:ISO_SESSION_CODE     = $Code
$env:ISO_SESSION_START    = $startTime.ToString("yyyy-MM-dd HH:mm")
$env:ISO_SESSION_DURATION = $Duration.ToString()
$env:ISO_SESSION_FILE     = $sessionFile
$env:ISO_SESSION_FID      = $FID

# --- Tao file session log ban dau ---
@"
# $Code-SES-$sessionDate-$sessionNum.md
# Session Log | ISO/IEC 42001:2023 Clause 9.1
# ============================================================

Date:       $($startTime.ToString('yyyy-MM-dd'))
Start:      $($startTime.ToString('HH:mm'))
End:        [chua ket thuc]
Duration:   [chua ket thuc]
Project:    $Code
FID:        $(if ($FID) { $FID } else { "[dien khi ket thuc]" })
Owner:      [ten ban]

## WORK PLANNED
- [ ] [Mo ta cong viec chinh phien nay]

## WORK DONE
[Dien khi ket thuc phien -- End-Session.ps1 se tu dong tao]

## TEST RESULTS
[VD: python -m pytest tests\ -v → 137/137 PASS]

## COMMITS
[VD: feat(L1): add semantic layer [FID-001]  hash: abc1234]

## ISSUES / BLOCKERS
[None]

## NEXT SESSION
[Mo ta viec se tiep tuc phien sau]

*Session log | $Code-SES-$sessionDate-$sessionNum | NAMING_CONVENTION v2.0*
"@ | Out-File $sessionFile -Encoding UTF8

# --- Thong bao bat dau ---
Write-Host ""
Write-Host "╔══════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  PHIEN LAM VIEC BAT DAU                  ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "  Project   : $Code"
Write-Host "  Bat dau   : $($startTime.ToString('HH:mm'))"
Write-Host "  Thoi gian : $Duration phut"
Write-Host "  Bao 80%%  : $($warn80Time.ToString('HH:mm'))  ($([math]::Round($Duration*0.8)) phut)"
Write-Host "  Bao 90%%  : $($warn90Time.ToString('HH:mm'))  ($([math]::Round($Duration*0.9)) phut)"
Write-Host "  Ket thuc  : $($endTime.ToString('HH:mm'))"
Write-Host "  Log file  : $sessionFile"
if ($FID) { Write-Host "  FID       : $FID" }
Write-Host ""
Write-Host "  Chay lenh nay khi ket thuc phien:" -ForegroundColor Yellow
Write-Host "  .\scripts\End-Session.ps1 -Code `"$Code`"" -ForegroundColor White
Write-Host ""

Show-Toast "PHIEN BAT DAU -- $Code" "$Duration phut | Bao luc $($warn80Time.ToString('HH:mm'))" 1

# --- Chay timer trong background ---
$timerScript = {
    param($w80, $w90, $end, $code, $dur)

    function BeepAlert {
        param([int]$n)
        for ($i = 0; $i -lt $n; $i++) {
            [console]::beep(1000, 400)
            Start-Sleep -Milliseconds 200
        }
    }

    function ToastAlert {
        param([string]$title, [string]$msg)
        try {
            Add-Type -AssemblyName System.Windows.Forms
            $n = New-Object System.Windows.Forms.NotifyIcon
            $n.Icon = [System.Drawing.SystemIcons]::Warning
            $n.BalloonTipTitle = $title
            $n.BalloonTipText  = $msg
            $n.BalloonTipIcon  = "Warning"
            $n.Visible = $true
            $n.ShowBalloonTip(10000)
            Start-Sleep -Milliseconds 300
            $n.Dispose()
        } catch {}
    }

    $now = Get-Date
    $sleep80 = [math]::Max(0, ($w80 - $now).TotalSeconds)
    if ($sleep80 -gt 0) { Start-Sleep -Seconds $sleep80 }
    BeepAlert 2
    ToastAlert "⚠ 80% THOI GIAN -- $code" "Con lai: $([math]::Round(($end - (Get-Date)).TotalMinutes)) phut. Chuan bi tom tat!"

    $now = Get-Date
    $sleep90 = [math]::Max(0, ($w90 - $now).TotalSeconds)
    if ($sleep90 -gt 0) { Start-Sleep -Seconds $sleep90 }
    BeepAlert 3
    ToastAlert "🔴 90% THOI GIAN -- $code" "Con lai: $([math]::Round(($end - (Get-Date)).TotalMinutes)) phut. DUNG LAI VA CHAY End-Session!"

    $now = Get-Date
    $sleepEnd = [math]::Max(0, ($end - $now).TotalSeconds)
    if ($sleepEnd -gt 0) { Start-Sleep -Seconds $sleepEnd }
    BeepAlert 5
    ToastAlert "⛔ HET GIO -- $code" "Phien $dur phut da ket thuc. Chay: .\scripts\End-Session.ps1"
}

$job = Start-Job -ScriptBlock $timerScript -ArgumentList $warn80Time, $warn90Time, $endTime, $Code, $Duration
Write-Host "  [Timer ID: $($job.Id)] -- chay ngam, tu dong bao luc $($warn80Time.ToString('HH:mm'))" -ForegroundColor Gray
Write-Host ""
Write-Host "  BAT DAU LAM VIEC NGAY BEY →" -ForegroundColor Cyan
Write-Host ""
