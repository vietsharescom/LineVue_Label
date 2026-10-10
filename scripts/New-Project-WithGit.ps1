<#
.SYNOPSIS
    Tao project moi TU GIT -- clone tu GitHub template, tao repo moi.
.DESCRIPTION
    Yeu cau: ISO_framework phai da duoc push len GitHub truoc.
    Buoc chuan bi (chi lam 1 LAN DUY NHAT):
      cd [thu-muc-iso-framework]
      git remote add origin https://github.com/USER/iso-framework.git
      git push -u origin master
    Sau do moi chay script nay cho cac project moi.
.EXAMPLE
    .\scripts\New-Project-WithGit.ps1 -Name "DentaScribe" -Path "C:\Projects\DentaScribe" -GitHubUser "vietshares"
    .\scripts\New-Project-WithGit.ps1 -Name "TaskSync"    -Path "D:\TaskSync"             -GitHubUser "vietshares"
#>
param(
    [Parameter(Mandatory)][string]$Name,
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$GitHubUser,
    [string]$TemplateRepo    = "iso-framework",
    [string]$NewRepoName     = ""
)

$ErrorActionPreference = "Stop"

if (Test-Path $Path) {
    Write-Error "Thu muc da ton tai: $Path"; exit 1
}

$TemplateURL = "https://github.com/$GitHubUser/$TemplateRepo.git"

Write-Host "`n[1/4] Clone tu GitHub: $TemplateURL" -ForegroundColor Yellow
git clone $TemplateURL $Path
if (-not $?) { Write-Error "Clone that bai. Kiem tra URL va ket noi mang."; exit 1 }

Write-Host "[2/4] Tao git repo moi (tach khoi template)..." -ForegroundColor Yellow
Remove-Item "$Path\.git" -Recurse -Force
Push-Location $Path
git init -q
git add .
git commit -m "chore: init project $Name from iso-framework template" -q

Write-Host "[3/4] Tao CHANGELOG..." -ForegroundColor Yellow
@"
# CHANGELOG -- $Name
# Bat dau: $(Get-Date -Format 'yyyy-MM-dd')

## [Unreleased]
"@ | Out-File "$Path\CHANGELOG.md" -Encoding utf8
git add CHANGELOG.md
git commit -m "chore: add CHANGELOG" -q

# Tuy chon: tao GitHub repo moi va push
if ($NewRepoName -ne "") {
    Write-Host "[4/4] Tao GitHub repo va push..." -ForegroundColor Yellow
    gh repo create "$GitHubUser/$NewRepoName" --private --source=. --push 2>$null
    if ($?) {
        Write-Host "    GitHub repo: https://github.com/$GitHubUser/$NewRepoName" -ForegroundColor Green
    } else {
        Write-Host "    [!] Tao GitHub repo that bai -- da skip (can cai gh CLI)" -ForegroundColor Gray
    }
} else {
    Write-Host "[4/4] Skip tao GitHub repo (khong truyen -NewRepoName)" -ForegroundColor Gray
}

Pop-Location

Write-Host ""
Write-Host "=== XONG ===" -ForegroundColor Green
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
