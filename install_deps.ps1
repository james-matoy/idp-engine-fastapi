<#
.SYNOPSIS
    Install Tesseract OCR and Poppler for Windows via Chocolatey (RUN AS ADMINISTRATOR).
.DESCRIPTION
    1. Right-click this file and select "Run with PowerShell" (or open PowerShell as Administrator and run it).
    2. This script installs Tesseract and Poppler via Chocolatey.
    3. Adds them to system PATH.
    4. Verifies the installation.
#>

Write-Host "=== Installing Tesseract OCR ===" -ForegroundColor Green
choco install tesseract -y --no-progress

Write-Host "`n=== Installing Poppler ===" -ForegroundColor Green
choco install poppler -y --no-progress

# Refresh environment variables in this session
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

Write-Host "`n=== Verification ===" -ForegroundColor Cyan

Write-Host "`nTesseract:" -ForegroundColor Yellow
try { tesseract --version } catch { Write-Host "Tesseract NOT in PATH" -ForegroundColor Red }

Write-Host "`nPoppler (pdftoppm):" -ForegroundColor Yellow
try { pdftoppm -v 2>&1 } catch { Write-Host "pdftoppm NOT in PATH" -ForegroundColor Red }

Write-Host "`nPoppler (pdfinfo):" -ForegroundColor Yellow
try { pdfinfo -v 2>&1 } catch { Write-Host "pdfinfo NOT in PATH" -ForegroundColor Red }

Write-Host "`nPython packages:" -ForegroundColor Yellow
try {
    py -c "import pytesseract; tesseract_cmd = pytesseract.pytesseract.tesseract_cmd; print(f'pytesseract OK (will use: {tesseract_cmd})')"
} catch {
    Write-Host "pytesseract not installed" -ForegroundColor Red
}
try {
    py -c "from pdf2image import pdf2image; print('pdf2image OK')"
} catch {
    Write-Host "pdf2image not installed" -ForegroundColor Red
}

Write-Host "`n=== ALL DONE ===" -ForegroundColor Green
Write-Host "You may need to restart VS Code for the PATH changes to take effect." -ForegroundColor Cyan