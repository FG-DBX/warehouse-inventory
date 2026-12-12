<#
.SYNOPSIS
    Один скрипт для запуска сервера Django на новом компьютере.
    一键在新电脑上跑起服务端。

.DESCRIPTION
    Создаёт виртуальное окружение, ставит зависимости из requirements.txt,
    применяет миграции, загружает демо-данные и запускает runserver.
    自动建 venv、装依赖、建表、灌演示数据、启动服务。

.PARAMETER Port
    Порт (по умолчанию 8000).

.PARAMETER SkipSeed
    Не загружать демо-данные (если база уже есть).

.PARAMETER UseMirror
    Ставить пакеты через зеркало Tsinghua (быстрее в Китае).

.PARAMETER NoVenv
    Не создавать venv, использовать системный Python.

.EXAMPLE
    .\run-server.ps1
    .\run-server.ps1 -Port 8001 -UseMirror
    .\run-server.ps1 -SkipSeed
#>
param(
    [int]$Port = 8000,
    [switch]$SkipSeed,
    [switch]$UseMirror,
    [switch]$NoVenv
)

$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$srv = Join-Path $root 'server'
if (-not (Test-Path $srv)) {
    throw "Не найдена папка server рядом со скриптом. 找不到 server 目录：$srv"
}
Set-Location $srv

function Write-Step($text) {
    Write-Host ""
    Write-Host "=== $text ===" -ForegroundColor Cyan
}

# ---------------------------------------------------------------- 1. Python
Write-Step "1/5 Проверка Python"
$pythonExe = $null
foreach ($name in @('python', 'python3', 'py')) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue
    if ($cmd) { $pythonExe = $cmd.Source; break }
}
if (-not $pythonExe) {
    throw "Python не найден. Установите Python 3.10+ и отметьте 'Add Python to PATH'. 请先装 Python 3.10+ 并勾选 Add to PATH"
}
$ver = & $pythonExe -c "import sys; print('%d.%d' % sys.version_info[:2])"
Write-Host "Python: $pythonExe ($ver)"
if ([version]$ver -lt [version]'3.10') {
    throw "Нужен Python 3.10 или новее, найден $ver. 需要 Python 3.10 或更新版本"
}

# ---------------------------------------------------------------- 2. venv
$py = $pythonExe
if (-not $NoVenv) {
    Write-Step "2/5 Виртуальное окружение .venv"
    $venvDir = Join-Path $srv '.venv'
    $venvPy = Join-Path $venvDir 'Scripts\python.exe'
    if (-not (Test-Path $venvPy)) {
        Write-Host "Создаю .venv ..."
        & $pythonExe -m venv $venvDir
    }
    if (-not (Test-Path $venvPy)) {
        throw "Не удалось создать .venv. 创建 venv 失败"
    }
    $py = $venvPy
    Write-Host "venv: $py"
} else {
    Write-Step "2/5 venv пропущен (-NoVenv)"
}

# ---------------------------------------------------------------- 3. зависимости
Write-Step "3/5 Установка зависимостей"
$pipArgs = @('-m', 'pip', 'install', '-r', 'requirements.txt', '--disable-pip-version-check')
if ($UseMirror) {
    $pipArgs += @('-i', 'https://pypi.tuna.tsinghua.edu.cn/simple')
}
& $py @pipArgs
if ($LASTEXITCODE -ne 0) {
    throw "pip install завершился с ошибкой. 依赖安装失败"
}

# ---------------------------------------------------------------- 4. база
Write-Step "4/5 Миграции и демо-данные"
$dbFile = Join-Path $srv 'db.sqlite3'
& $py manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw "migrate завершился с ошибкой. 建表失败" }

if ($SkipSeed) {
    Write-Host "Демо-данные пропущены (-SkipSeed)"
} else {
    & $py manage.py seed_demo
    if ($LASTEXITCODE -ne 0) { throw "seed_demo завершился с ошибкой. 演示数据加载失败" }
}

if (Test-Path $dbFile) {
    Write-Host ("База: " + $dbFile + " (" + [math]::Round((Get-Item $dbFile).Length / 1KB) + " KB)")
}

# ---------------------------------------------------------------- 5. сервер
Write-Step "5/5 Запуск сервера"
Write-Host "  Локально:        http://127.0.0.1:$Port/api/"
Write-Host "  Эмулятор:        http://10.0.2.2:$Port/api/"
Write-Host "  Телефон по USB:  adb reverse tcp:$Port tcp:$Port"
Write-Host "  Аккаунты:        ckadmin / 123456   admin / 123456"
Write-Host ""
Write-Host "Остановить: Ctrl+C" -ForegroundColor Yellow
Write-Host ""

& $py manage.py runserver "0.0.0.0:$Port"
