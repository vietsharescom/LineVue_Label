# session_end.ps1 -- ISO/IEC 42001:2023 Clause 9.1
param([string]$summary = "")
Write-Host "=== SESSION END ===" -ForegroundColor Cyan

$testResult = python -m pytest tests\ -v --tb=short 2>&1
$testPassed = $LASTEXITCODE -eq 0
if (-not $testPassed) { Write-Host "[FAIL] Tests failed. Fix before committing." -ForegroundColor Red; exit 1 }
Write-Host "[OK] All tests passed." -ForegroundColor Green

$date = Get-Date -Format "yyyyMMdd"
$logFile = "docs\records\LOG-$date.md"
"# Session Log $date`n## Summary`n$summary`n## Test Result`nALL PASS" | Set-Content $logFile -Encoding utf8
Write-Host "[OK] Log: $logFile" -ForegroundColor Green
