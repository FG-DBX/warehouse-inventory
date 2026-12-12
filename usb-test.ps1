# -*- coding: utf-8 -*-
# USB 真机一键联调：端口反向 + 安装 APK + 启动 APP
# 用法（在项目根目录）：
#     .\tools\usb-test.ps1
#     多台设备时： .\tools\usb-test.ps1 -Serial <序列号>
#     指定端口：   .\tools\usb-test.ps1 -Port 8000
# 脚本会自动按自身位置定位项目根目录，整个文件夹拷到任何机器都能直接用。
param(
    [string]$Serial = '',
    [string]$Apk    = '',
    [int]$Port      = 8000
)

$ErrorActionPreference = 'Stop'
$Pkg = 'com.warehouseapp'

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = $here
if (-not (Test-Path (Join-Path $root 'WarehouseApp'))) {
    $maybe = Split-Path -Parent $here
    if (Test-Path (Join-Path $maybe 'WarehouseApp')) { $root = $maybe }
}
if (-not $Apk) {
    $Apk = Join-Path $root 'WarehouseApp\dist\Sklad-1.0-release.apk'
}

Write-Host ""
Write-Host "=== 1. 检查服务器 / Проверка сервера ===" -ForegroundColor Cyan
try {
    $null = Invoke-WebRequest "http://127.0.0.1:$Port/api/products/" -TimeoutSec 4 -UseBasicParsing
    Write-Host "服务器在线 (HTTP 200)" -ForegroundColor Green
} catch {
    $code = $_.Exception.Response.StatusCode.value__
    if ($code) {
        Write-Host "服务器在线 (HTTP $code，未登录属正常)" -ForegroundColor Green
    } else {
        Write-Host "服务器没起来！先运行： cd server; python manage.py runserver 0.0.0.0:$Port" -ForegroundColor Red
        Write-Host "服务端未启动，请先启动后再运行本脚本。" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "=== 2. 检查设备 / Проверка устройства ===" -ForegroundColor Cyan
$adb = Get-Command adb -ErrorAction SilentlyContinue
if (-not $adb) {
    Write-Host "找不到 adb。把 platform-tools 解压后，把其中的 adb.exe 所在目录加入 PATH，或直接在该目录运行。" -ForegroundColor Red
    Write-Host "adb не найден. Установите platform-tools и добавьте в PATH." -ForegroundColor Red
    exit 1
}

$devices = (& adb devices) | Select-Object -Skip 1 | Where-Object { $_ -match '\sdevice\s*$' }
if (-not $devices) {
    Write-Host "没有已授权的设备。检查：数据线是否支持传输、USB 调试是否打开、手机上是否点了“允许调试”。" -ForegroundColor Red
    & adb devices
    exit 1
}
if ($Serial -eq '') {
    if (($devices | Measure-Object).Count -gt 1) {
        Write-Host "检测到多台设备，请用 -Serial 指定：" -ForegroundColor Yellow
        $devices | ForEach-Object { Write-Host ("  " + ($_ -split '\s+')[0]) }
        exit 1
    }
    $Serial = ($devices[0] -split '\s+')[0]
}
Write-Host "设备: $Serial" -ForegroundColor Green

Write-Host ""
Write-Host "=== 3. 端口反向 / adb reverse ===" -ForegroundColor Cyan
& adb -s $Serial reverse --remove-all 2>$null | Out-Null
& adb -s $Serial reverse "tcp:$Port" "tcp:$Port" | Out-Null
Write-Host "已建立（手机的 localhost:$Port → 电脑的 $Port）："
& adb -s $Serial reverse --list

Write-Host ""
Write-Host "=== 4. 安装 APK / Установка ===" -ForegroundColor Cyan
if (Test-Path $Apk) {
    Write-Host "安装 $(Split-Path -Leaf $Apk) ..."
    & adb -s $Serial install -r $Apk | Select-Object -Last 2
} else {
    Write-Host "APK 不存在，跳过安装: $Apk" -ForegroundColor Yellow
    Write-Host "从 Releases 下载，或从开发机拷到 WarehouseApp\dist\ 。" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== 5. 启动 APP / Запуск ===" -ForegroundColor Cyan
& adb -s $Serial shell monkey -p $Pkg -c android.intent.category.LAUNCHER 1 2>$null | Out-Null
Write-Host "已尝试启动 $Pkg" -ForegroundColor Green

Write-Host ""
Write-Host "完成。登录账号： ckadmin / 123456" -ForegroundColor Green
Write-Host "注意：拔线或手机重启后 adb reverse 会失效，重跑本脚本即可。" -ForegroundColor Yellow
