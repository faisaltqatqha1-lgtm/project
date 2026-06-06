# خدّامك — تشغيل التطبيق محلياً (PowerShell)
# انقر بزر الماوس الأيمن ← Run with PowerShell   أو نفّذ: .\run.ps1

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  خدّامك Khadamak - Starting..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$python = "backend\venv\Scripts\python.exe"
$pip = "backend\venv\Scripts\pip.exe"

# إنشاء بيئة Python إن لم تكن موجودة
if (-not (Test-Path $python)) {
    Write-Host "[1/4] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv backend\venv
    if ($LASTEXITCODE -ne 0) { throw "Python not found. Install Python 3.10+" }
}

# تثبيت مكتبات الخادم
Write-Host "[2/4] Backend packages..." -ForegroundColor Yellow
& $pip install -q -r backend\requirements.txt 2>$null
if ($LASTEXITCODE -ne 0) {
    & $pip install -q Django djangorestframework djangorestframework-simplejwt `
        django-cors-headers django-filter channels daphne Pillow python-decouple `
        drf-spectacular phonenumbers django-phonenumber-field
}

# نسخ ملف الإعدادات من المثال
if (-not (Test-Path "backend\.env")) {
    Copy-Item "backend\.env.example" "backend\.env"
}

# تجهيز قاعدة البيانات وبيانات التجربة
Write-Host "[3/4] Database..." -ForegroundColor Yellow
Push-Location backend
& $python manage.py makemigrations accounts services orders chat notifications payments --noinput 2>$null
& $python manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) {
    Write-Host "Resetting database and retrying..." -ForegroundColor Yellow
    Remove-Item -Force db.sqlite3 -ErrorAction SilentlyContinue
    & $python manage.py migrate --noinput
}
& $python manage.py seed_data
Pop-Location

# تثبيت حزم الواجهة (أول مرة فقط)
if (-not (Test-Path "frontend\node_modules")) {
    Write-Host "[4/4] npm install (first time)..." -ForegroundColor Yellow
    Push-Location frontend
    npm install
    Pop-Location
} else {
    Write-Host "[4/4] Frontend OK." -ForegroundColor Green
}

Write-Host ""
Write-Host "Starting servers..." -ForegroundColor Green
Write-Host "  Backend:  http://localhost:8000"
Write-Host "  Frontend: http://localhost:5173"
Write-Host ""

$backendCmd = "Set-Location '$Root\backend'; & '$Root\backend\venv\Scripts\Activate.ps1'; python manage.py runserver 0.0.0.0:8000"
$frontendCmd = "Set-Location '$Root\frontend'; npm run dev"

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd -WindowStyle Normal
Start-Sleep -Seconds 2
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd -WindowStyle Normal

Write-Host "Demo: admin/admin123456 | customer1/test123456 | provider_plumber1/test123456" -ForegroundColor DarkGray
Write-Host "Open http://localhost:5173" -ForegroundColor Cyan
