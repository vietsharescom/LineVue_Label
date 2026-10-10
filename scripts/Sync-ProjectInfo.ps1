<#
.SYNOPSIS
    Doc PROJECT_INFO_FORM.md va cap nhat dong bo cac setup doc.
    Chay moi khi owner thay doi thong tin trong form.

.DESCRIPTION
    Buoc 1: Cap nhat CLAUDE.md IDENTITY section tu form (tu dong).
    Buoc 2: In ra CLAUDE_SYNC_PROMPT -- dan vao chat Claude Code de sync 4 doc con lai.

.EXAMPLE
    .\scripts\Sync-ProjectInfo.ps1
    .\scripts\Sync-ProjectInfo.ps1 -FormPath ".\PROJECT_INFO_FORM.md"
#>
param(
    [string]$FormPath     = ".\PROJECT_INFO_FORM.md",
    [string]$ClaudeMdPath = ".\CLAUDE.md"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $FormPath))     { Write-Error "Khong tim thay: $FormPath";     exit 1 }
if (-not (Test-Path $ClaudeMdPath)) { Write-Error "Khong tim thay: $ClaudeMdPath"; exit 1 }

# --- Helper: trich xuat gia tri tu form ---
function Get-Field {
    param([string]$Content, [string]$Label)
    # Match:  Label:   [value]  hoac  Label:   value
    if ($Content -match "$Label\s*:\s*\[?([^\]\r\n]+?)\]?\s*$") {
        $val = $matches[1].Trim()
        if ($val -match "^\[" -or $val -eq "" -or $val -match "^VD:") { return "N/A" }
        return $val
    }
    return "N/A"
}

Write-Host ""
Write-Host "=== SYNC PROJECT INFO ===" -ForegroundColor Cyan

$form = Get-Content $FormPath -Raw -Encoding UTF8

# Trich xuat cac truong chinh
$code    = Get-Field $form "Project Code"
$name    = Get-Field $form "Project Name"
$owner   = Get-Field $form "Owner"
$org     = Get-Field $form "Organization"
$path    = Get-Field $form "Local Path"
$github  = Get-Field $form "GitHub URL"
$stack   = Get-Field $form "Stack"
$start   = Get-Field $form "Start Date"
$mvp     = Get-Field $form "MVP Deadline"
$output  = Get-Field $form "Output Type"
$deploy  = Get-Field $form "Deployment"

Write-Host "  Doc tu form:"
Write-Host "    Code    : $code"
Write-Host "    Name    : $name"
Write-Host "    Owner   : $owner | $org"
Write-Host "    Path    : $path"
Write-Host "    GitHub  : $github"
Write-Host "    Stack   : $stack"
Write-Host ""

# --- BUOC 1: Cap nhat CLAUDE.md IDENTITY (tu dong) ---
Write-Host "[1/2] Cap nhat CLAUDE.md IDENTITY..." -ForegroundColor Yellow

$claudeContent = Get-Content $ClaudeMdPath -Raw -Encoding UTF8

# Thay the dong IDENTITY
$newLine1 = "Project: $name ($code) | Owner: $owner | $org"
$newLine2 = "Path: $path | GitHub: $github | Stack: $stack"

$claudeContent = $claudeContent -replace `
    "(?m)^Project:.*$",  $newLine1
$claudeContent = $claudeContent -replace `
    "(?m)^Path:.*$",     $newLine2

Set-Content $ClaudeMdPath $claudeContent -Encoding UTF8

Write-Host "    [OK] CLAUDE.md IDENTITY updated" -ForegroundColor Green
Write-Host ""

# --- BUOC 2: In prompt de sync 4 doc con lai ---
Write-Host "[2/2] 4 tai lieu con lai can Claude sync:" -ForegroundColor Yellow
Write-Host "    docs/cl04_context/AIMS_SCOPE.md"
Write-Host "    docs/cl08_operation/BRS.md"
Write-Host "    docs/cl05_leadership/AI_POLICY.md"
Write-Host "    docs/cl06_planning/RISK_REGISTER.md (R-P01+)"
Write-Host ""
Write-Host "=== DAN LENH NAY VAO CLAUDE CODE CHAT ===" -ForegroundColor Cyan
Write-Host ""
Write-Host @"
Sync project info from updated PROJECT_INFO_FORM.md.

The form has been updated by the owner. CLAUDE.md IDENTITY is already synced.
Now update these 4 files to match the current form values:

1. docs/cl04_context/AIMS_SCOPE.md
   -> Organization, Project, Owner (Section 1)
   -> Scope description (Section 2 Value)
   -> Boundaries: Out scope (Section 2 Not in scope)
   -> Interested Parties: update End Users row (Section 3 Primary User)

2. docs/cl08_operation/BRS.md
   -> Problem, Value (Section 2)
   -> Business Objectives: update from Hills + Success Metrics (Section 2)
   -> Constraints: Regulatory (Section 5 Data Protection + Sector Reg)
   -> Constraints: Technical (Section 6 Technical)

3. docs/cl05_leadership/AI_POLICY.md
   -> AI scope + purpose (Section 2 Value/Solution)
   -> Human oversight policy (Section 5 Human Oversight)
   -> Regulatory compliance (Section 5 EU AI Act Tier)

4. docs/cl06_planning/RISK_REGISTER.md
   -> Update or add R-P01, R-P02, R-P03 (Section 7 Risks)
   -> Keep all R-A, R-S, R-D, R-G rows unchanged

Rules:
- Replace only changed values -- do not restructure files
- Show a summary table: File | Fields updated | Fields unchanged
- Do NOT mark anything as APPROVED until I confirm
"@

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "HOAN TAT:" -ForegroundColor Green
Write-Host "  CLAUDE.md      -- Da cap nhat tu dong"
Write-Host "  4 docs con lai -- Dan lenh tren vao Claude Code chat"
Write-Host ""
