# USB 真机联调一键脚本：adb reverse + 覆盖安装 + 启动
# 用法：在 PowerShell 里执行  .\tools\usb-test.ps1
#      多台设备时： .\tools\usb-test.ps1 -Serial <设备序列号>
param(
    [string]$Serial = '',
    [string]$Apk    = 'D:\deepseek\gzq1\WarehouseApp\dist\Sklad-1.0-release.apk',
    [int]$Port      = 8000
)

$ErrorActionPreference = 'Stop'
$Pkg  = 'com.warehouseapp'

# 1) 检查 adb 与设备
$devices = (& adb devices) | Select-Object -Skip 1 | Where-Object { $_ -match '\sdevice\s*$' }
if (-not $devices) {
    Write-Host "没有已授权的设备。请插好 USB、开启 USB 调试，并在手机上点「允许调试」。" -ForegroundColor Red
    & adb devices
    exit 1
}
if ($Serial -eq '') {
    if ($devices.Count -gt 1) {
        Write-Host "检测到多台设备，请用 -Serial 指定：" -ForegroundColor Yellow
        $devices | ForEach-Object { Write-Host ("  " + ($_ -split '\s+')[0]) }
        exit 1
    }
    $Serial = ($devices[0] -split '\s+')[0]
}
Write-Host "设备: $Serial" -ForegroundColor Cyan

# 2) 端口反向：手机的 localhost:8000 → 电脑的 8000
& adb -s $Serial reverse --remove-all 2>$null | Out-Null
& adb -s $Serial reverse "tcp:$Port" "tcp:$Port" | Out-Null
Write-Host "adb reverse 已建立：" -NoNewline
& adb -s $Serial reverse --list

# 3) 覆盖安装（同签名的 debug keystore，无需卸载）
if (Test-Path $Apk) {
    Write-Host "安装 $Apk ..." -ForegroundColor Cyan
    & adb -s $Serial install -r $Apk | Select-Object -Last 3
} else {
    Write-Host "APK 不存在，跳过安装: $Apk" -ForegroundColor Yellow
}

# 4) 启动应用
& adb -s $Serial shell monkey -p $Pkg -c android.intent.category.LAUNCHER 1 2>$null | Out-Null
Write-Host "已尝试启动 $Pkg" -ForegroundColor Green

Write-Host ""
Write-Host "提醒：拔线或手机重启后 adb reverse 会失效，重跑本脚本即可。" -ForegroundColor Yellow
Write-Host "服务器记得单独启动： cd D:\deepseek\gzq1\server; python manage.py runserver 0.0.0.0:8000" -ForegroundColor Yellow
