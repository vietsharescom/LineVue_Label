<#
.SYNOPSIS
    Tạo project ISO mới từ framework template.
.DESCRIPTION
    Copy ISO_framework sang thư mục mới, init git, tạo CHANGELOG.
.EXAMPLE
    .\New-ISOProject.ps1 -Code "DS" -Name "DentaScribe" -Path "D:\DentaScribe" -Owner "Viet"
    .\New-ISOProject.ps1 -Code "TS" -Name "TaskSync"    -Path "D:\TaskSync"    -Owner "Viet"
#>
param(
    [Parameter(Mandatory)][string]$Code,
    [Parameter(Mandatory)][string]$Name,
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Owner,
    [string]$FrameworkPath = "D:\ISO_framework"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $FrameworkPath)) {
    Write-Error "Framework khong tim thay tai: $FrameworkPath"
    exit 1
}
if (Test-Path $Path) {
    Write-Error "Thu muc da ton tai: $Path -- dat ten khac hoac xoa truoc."
    exit 1
}

$Date = Get-Date -Format "yyyy-MM-dd"

Write-Host "`n=== TAO PROJECT ISO: $Name ($Code) ===" -ForegroundColor Cyan

# 1. Copy framework (bo .git cu)
Write-Host "[1/5] Copy framework..." -ForegroundColor Yellow
Copy-Item $FrameworkPath $Path -Recurse
Remove-Item "$Path\.git" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "$Path\CHANGELOG.md" -Force -ErrorAction SilentlyContinue

# 2. Init git moi
Write-Host "[2/5] Init git moi..." -ForegroundColor Yellow
Push-Location $Path
git init -q
git add ".gitignore"
git commit -m "chore: init ISO framework for $Name [$Code]" -q 2>$null
Pop-Location

# 3. Tao CHANGELOG.md
Write-Host "[3/5] Tao CHANGELOG..." -ForegroundColor Yellow
@"
# CHANGELOG -- $Name ($Code)
# ISO/IEC 42001:2023 | Khoi tao: $Date

## [Unreleased]
- Chua co release

## [$Date] -- INIT
- Khoi tao project tu ISO_framework template
"@ | Out-File "$Path\CHANGELOG.md" -Encoding utf8

# 4. Copy PROJECT_INFO_FORM sang project moi
Write-Host "[4/5] Copy PROJECT_INFO_FORM..." -ForegroundColor Yellow
Copy-Item "$FrameworkPath\PROJECT_INFO_FORM.md" "$Path\PROJECT_INFO_FORM.md"

# 5. Copy CLAUDE_INIT_PROMPT sang project moi
Write-Host "[5/5] Copy CLAUDE_INIT_PROMPT..." -ForegroundColor Yellow
Copy-Item "$FrameworkPath\CLAUDE_INIT_PROMPT.md" "$Path\CLAUDE_INIT_PROMPT.md"

Write-Host "`n=== XONG ===" -ForegroundColor Green
Write-Host "Project: $Path" -ForegroundColor White
Write-Host ""
Write-Host "BUOC TIEP THEO:" -ForegroundColor Cyan
Write-Host "  1. Dien form  ->  $Path\PROJECT_INFO_FORM.md   (~10 phut)" -ForegroundColor White
Write-Host "  2. Mo VSCode  ->  code $Path" -ForegroundColor White
Write-Host "  3. Claude [+] ->  Add file PROJECT_INFO_FORM.md (+ bat ky doc nao khac)" -ForegroundColor White
Write-Host "  4. Dan lenh   ->  Noi dung trong CLAUDE_INIT_PROMPT.md" -ForegroundColor White
Write-Host "  5. Kiem tra   ->  Duyet 5 file setup, xac nhan APPROVED" -ForegroundColor White
Write-Host "  6. Code        ->  Tao FID-001 cho feature dau tien" -ForegroundColor White
Write-Host ""
