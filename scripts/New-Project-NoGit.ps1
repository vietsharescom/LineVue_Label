<#
.SYNOPSIS
    Tao project moi -- KHONG DUNG GIT, chi copy tren o cung.
.EXAMPLE
    .\New-Project-NoGit.ps1 -Name "DentaScribe" -Path "D:\DentaScribe"
#>
param(
    [Parameter(Mandatory)][string]$Name,
    [Parameter(Mandatory)][string]$Path,
    [string]$FrameworkPath = (Split-Path $PSScriptRoot -Parent)
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $FrameworkPath)) {
    Write-Error "Khong tim thay ISO_framework tai: $FrameworkPath"; exit 1
}
if (Test-Path $Path) {
    Write-Error "Thu muc da ton tai: $Path"; exit 1
}

Write-Host "`n[1/3] Copy framework -> $Path ..." -ForegroundColor Yellow

# Copy tat ca, bo .git
Copy-Item $FrameworkPath $Path -Recurse
Remove-Item "$Path\.git"     -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "$Path\scripts"  -Recurse -Force -ErrorAction SilentlyContinue

Write-Host "[2/3] Tao CHANGELOG..." -ForegroundColor Yellow
@"
# CHANGELOG -- $Name
# Bat dau: $(Get-Date -Format 'yyyy-MM-dd')

## [Unreleased]
"@ | Out-File "$Path\CHANGELOG.md" -Encoding utf8

Write-Host "[3/3] Xong!" -ForegroundColor Green
Write-Host ""
Write-Host "Project o: $Path" -ForegroundColor Cyan
Write-Host ""
Write-Host "BUOC TIEP THEO:" -ForegroundColor White
Write-Host "  1. Mo file:  $Path\PROJECT_INFO_FORM.md" -ForegroundColor White
Write-Host "     Doc mau:  $Path\PROJECT_INFO_FORM_EXAMPLE.md  (de hieu cach dien)" -ForegroundColor Gray
Write-Host "  2. Dien het cac [ ] bang thong tin that cua project" -ForegroundColor White
Write-Host "  3. Mo VSCode: code `"$Path`"" -ForegroundColor White
Write-Host "  4. Trong Claude Code: nhan [+] add PROJECT_INFO_FORM.md" -ForegroundColor White
Write-Host "  5. Dan noi dung file: $Path\CLAUDE_INIT_PROMPT.md vao chat" -ForegroundColor White
Write-Host ""
