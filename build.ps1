$ErrorActionPreference = "Stop"

Write-Host "[1/2] Building TodoApp..." -ForegroundColor Cyan
$pyinstallerPath = $null
foreach ($path in @(
    ".venv\Scripts\pyinstaller.exe",
    ".venv-1\Scripts\pyinstaller.exe"
)) {
    if (Test-Path $path) {
        $pyinstallerPath = (Resolve-Path $path).Path
        break
    }
}
if (-not $pyinstallerPath) {
    $pyinstaller = Get-Command pyinstaller -ErrorAction SilentlyContinue
    if ($pyinstaller) {
        $pyinstallerPath = $pyinstaller.Source
    }
}
if (-not $pyinstallerPath) {
    throw "PyInstaller was not found. Install it with: python -m pip install pyinstaller"
}

& $pyinstallerPath --noconfirm --clean "TodoApp.spec"
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}
if (-not (Test-Path "dist\TodoApp\TodoApp.exe")) {
    throw "Build failed: dist\TodoApp\TodoApp.exe was not created"
}
Write-Host "  -> dist\TodoApp\TodoApp.exe created" -ForegroundColor Green

Write-Host "[2/2] Creating installer..." -ForegroundColor Cyan
$iscc = $null
foreach ($path in @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles}\Inno Setup 6\ISCC.exe",
    "${env:LOCALAPPDATA}\Programs\Inno Setup 6\ISCC.exe"
)) {
    if (Test-Path $path) {
        $iscc = $path
        break
    }
}

if ($iscc) {
    & $iscc "installer.iss"
    if ($LASTEXITCODE -ne 0) {
        throw "Inno Setup failed with exit code $LASTEXITCODE"
    }
    Write-Host "  -> Output\TodoApp_Setup.exe created" -ForegroundColor Green
} else {
    Write-Host "  Inno Setup not found. Skipping installer." -ForegroundColor Yellow
    Write-Host "  Install: winget install JRSoftware.InnoSetup" -ForegroundColor Yellow
}

Write-Host "Done." -ForegroundColor Green
