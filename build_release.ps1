param(
    [Parameter(Mandatory=$true)]
    [string]$Version
)

Write-Output "=== Euro Diag AI Pro - Build Release v$Version ==="

# Clean previous builds
Write-Output "Cleaning previous builds..."
Remove-Item -Recurse -Force build, dist -ErrorAction SilentlyContinue

# Write version file
Write-Output "Writing version.txt..."
Set-Content -Path "version.txt" -Value $Version

# Run tests
Write-Output "Running tests..."
python -m pytest tests/ -v
if ($LASTEXITCODE -ne 0) {
    Write-Error "Tests failed! Aborting build."
    exit 1
}

# Build with PyInstaller
Write-Output "Building executable with PyInstaller..."
pyinstaller --onedir --name "EuroDiagAIPro" `
  --add-data "core;core" `
  --add-data "ui;ui" `
  --add-data "plugins;plugins" `
  --add-data "scripts;scripts" `
  --add-data "reports;reports" `
  --add-data "backups;backups" `
  --add-data "version.txt;." `
  --add-data "requirements.txt;." `
  --hidden-import "core.j2534" `
  --hidden-import "core.j2534.api" `
  --hidden-import "core.j2534.constants" `
  --hidden-import "core.j2534.types" `
  --hidden-import "core.uds" `
  --hidden-import "core.uds.client" `
  --hidden-import "core.uds.security" `
  --hidden-import "core.uds.services" `
  --hidden-import "core.vehicles" `
  --hidden-import "core.vehicles.base" `
  --hidden-import "core.vehicles.bmw" `
  --hidden-import "core.vehicles.mercedes" `
  --hidden-import "core.license_manager" `
  --hidden-import "core.dtc_database" `
  --hidden-import "core.live_data" `
  --hidden-import "core.i18n" `
  --hidden-import "PIL" `
  --hidden-import "PIL._imaging" `
  --hidden-import "cv2" `
  --hidden-import "pyzbar" `
  --hidden-import "qrcode" `
  --hidden-import "serial" `
  --hidden-import "websockets" `
  --hidden-import "httpx" `
  --hidden-import "reportlab" `
  --collect-all "PIL" `
  --collect-all "cv2" `
  --noconfirm `
  main.py

if ($LASTEXITCODE -ne 0) {
    Write-Error "PyInstaller build failed!"
    exit 1
}

# Verify build
Write-Output "Verifying build..."
if (-not (Test-Path "dist/EuroDiagAIPro/EuroDiagAIPro.exe")) {
    Write-Error "Executable not found!"
    exit 1
}

# Create archive
$archiveName = "EuroDiagAIPro_v$Version.zip"
Write-Output "Creating archive: $archiveName..."
Compress-Archive -Path "dist/EuroDiagAIPro/*" -DestinationPath $archiveName -Force

# Calculate hash
$hash = (Get-FileHash $archiveName -Algorithm SHA256).Hash
Write-Output ""
Write-Output "=== BUILD COMPLETE ==="
Write-Output "Archive: $archiveName"
Write-Output "Size: $((Get-Item $archiveName).Length / 1MB)N2 MB"
Write-Output "SHA256: $hash"
Write-Output ""

# GitHub CLI release (optional)
$createRelease = Read-Host "Create GitHub release? (y/N)"
if ($createRelease -eq "y") {
    $notes = Read-Host "Release notes file path (or leave blank)"
    if ($notes -and (Test-Path $notes)) {
        gh release create "v$Version" $archiveName --title "Euro Diag AI Pro v$Version" --notes-file $notes
    } else {
        gh release create "v$Version" $archiveName --title "Euro Diag AI Pro v$Version"
    }
    Write-Output "Release v$Version created on GitHub!"
}
