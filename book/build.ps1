# Build script for《阿基米德全集》LaTeX editions (Windows PowerShell 5.1)
param(
    [ValidateSet("public", "complete", "private", "all")]
    [string]$Target = "public"
)

$BookDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BuildDir = Join-Path $BookDir "build"
New-Item -ItemType Directory -Force -Path $BuildDir | Out-Null

function Build-Tex([string]$Name) {
    Write-Host "=== Compiling $Name.tex (Pass 1/2) ===" -ForegroundColor Cyan
    Push-Location $BookDir
    try {
        xelatex -interaction=nonstopmode -halt-on-error -output-directory=build "$Name.tex" | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Pass 1 FAILED for $Name.tex. Check build\$Name.log" -ForegroundColor Red
            exit $LASTEXITCODE
        }
        Write-Host "=== Compiling $Name.tex (Pass 2/2) ===" -ForegroundColor Cyan
        xelatex -interaction=nonstopmode -halt-on-error -output-directory=build "$Name.tex" | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "Pass 2 FAILED for $Name.tex. Check build\$Name.log" -ForegroundColor Red
            exit $LASTEXITCODE
        }
        Write-Host "OK: build\$Name.pdf generated." -ForegroundColor Green
    } finally {
        Pop-Location
    }
}

switch ($Target) {
    "public"   { Build-Tex "main_public_domain" }
    "complete" { Build-Tex "main_complete_personal" }
    "private"  { Build-Tex "main_private_supplement" }
    "all"      {
        Build-Tex "main_public_domain"
        Build-Tex "main_complete_personal"
        Build-Tex "main_private_supplement"
    }
}
