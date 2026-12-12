# 真机联调诊断：一次跑完，逐项定位「连不上」到底是哪一层的问题
# 用法： .\tools\diag-device.ps1
param([string]$Serial = '')

$ErrorActionPreference = 'Continue'
$sel = if ($Serial) { @('-s', $Serial) } else { @() }

function Line($t) { Write-Host ""; Write-Host "=== $t ===" -ForegroundColor Cyan }

Line "1. 设备"
& adb devices

Line "2. 端口反向 (手机 localhost:8000 -> 电脑 8000)"
& adb @sel reverse --list
if (-not (& adb @sel reverse --list)) {
    Write-Host "反向通道不存在，执行： adb reverse tcp:8000 tcp:8000" -ForegroundColor Yellow
}

Line "3. 电脑端服务器是否在听 8000"
try {
    $r = Invoke-WebRequest 'http://127.0.0.1:8000/api/products/' -TimeoutSec 5 -UseBasicParsing
    Write-Host "HTTP $($r.StatusCode)"
} catch {
    $code = $_.Exception.Response.StatusCode.value__
    if ($code) { Write-Host "HTTP $code（401 = 服务器正常，只是未登录）" -ForegroundColor Green }
    else { Write-Host "连不上电脑的 8000，先启动： python manage.py runserver 0.0.0.0:8000" -ForegroundColor Red }
}

Line "4. 手机上装的 APK 版本"
$pkg = & adb @sel shell dumpsys package com.warehouseapp
($pkg | Select-String 'versionName|lastUpdateTime' | Select-Object -First 2) -join "`n"
$path = (& adb @sel shell pm path com.warehouseapp) -replace '^package:', '' -replace "`r", ''
if ($path) {
    $tmp = Join-Path $env:TEMP 'diag_base.apk'
    & adb @sel pull $path $tmp 2>$null | Out-Null
    if (Test-Path $tmp) {
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $z = [System.IO.Compression.ZipFile]::OpenRead($tmp)
        $e = $z.Entries | Where-Object { $_.FullName -like '*index.android.bundle' }
        if ($e) {
            $b = Join-Path $env:TEMP 'diag_bundle'
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($e, $b, $true)
            $t = [System.IO.File]::ReadAllText($b, [System.Text.Encoding]::UTF8)
            $urls = [regex]::Matches($t, 'http://[A-Za-z0-9\.\[\]:\-]+/api') | ForEach-Object { $_.Value } | Sort-Object -Unique
            Write-Host ("bundle 内地址: " + ($urls -join ', '))
            # bundle 里含 localhost 说明是 USB 版（新 config.ts）；只有 10.0.2.2 的是旧模拟器版
            if ($urls -match 'localhost') {
                Write-Host "→ USB 版 APK（默认连 localhost:8000），配合 adb reverse 使用" -ForegroundColor Green
            } elseif ($urls -match '10\.0\.2\.2') {
                Write-Host "⚠ 这是模拟器版 APK（只认 10.0.2.2），真机装它必然连不上，装 dist\Sklad-1.0-release.apk" -ForegroundColor Yellow
            }
        }
        $z.Dispose()
    }
}

Line "5. APP 进程 / 前台窗口"
"pid = " + (& adb @sel shell pidof com.warehouseapp)
(& adb @sel shell dumpsys window | Select-String 'mCurrentFocus' | Select-Object -First 1)

Line "6. 最近的网络类错误日志"
& adb @sel logcat -d 2>$null |
    Select-String -Pattern 'CLEARTEXT|ECONNREFUSED|Network request failed|Unable to resolve host|UnknownHost' |
    Select-Object -Last 10

Write-Host ""
Write-Host "第 3、4 项都正常时，APP 报错就是应用层的事（多半是账号密码：系统密码保险箱会往里填旧密码）。" -ForegroundColor Green
Write-Host "处理办法：进登录页，把密码框清空，用英文键盘重输 123456，再点 ВОЙТИ。" -ForegroundColor Green
