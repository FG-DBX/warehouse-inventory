$ErrorActionPreference = 'Continue'
$log = 'D:\deepseek\gzq1\tools\apk-build.log'
Remove-Item $log -ErrorAction SilentlyContinue
function Log($m) {
  $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
  Add-Content -Path $log -Value $line
  Write-Host $line
}

$env:ANDROID_HOME = 'D:\studio'
$env:ANDROID_SDK_ROOT = 'D:\studio'
$env:JAVA_HOME = 'D:\JAVA\jdk17'

Log 'start assembleRelease'
Push-Location 'D:\deepseek\gzq1\WarehouseApp\android'
& .\gradlew.bat assembleRelease --console=plain 2>&1 | Tee-Object -FilePath 'D:\deepseek\gzq1\tools\gradle-release.log' | Out-Null
$code = $LASTEXITCODE
Pop-Location
Log ("gradle exit: " + $code)
if ($code -ne 0) { exit 1 }

$src = 'D:\deepseek\gzq1\WarehouseApp\android\app\build\outputs\apk\release\app-release.apk'
if (-not (Test-Path $src)) { Log 'APK not found'; exit 1 }

$dist = 'D:\deepseek\gzq1\WarehouseApp\dist'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
$dst = Join-Path $dist 'Sklad-1.0-release.apk'
Copy-Item $src $dst -Force
$size = (Get-Item $dst).Length
Log ("APK: " + $dst + "  " + [math]::Round($size / 1MB, 1) + " MB")

Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [System.IO.Compression.ZipFile]::OpenRead($dst)
$entries = $zip.Entries | Where-Object { $_.FullName -match 'index\.android\.bundle|libhermes|libreactnative|libappmodules' } | Select-Object -First 8
$zip.Dispose()
foreach ($e in $entries) { Log ("  inside: " + $e.FullName + "  " + $e.Length) }

# --- проверка запуска на эмуляторе без Metro ---
adb start-server | Out-Null
$devices = (adb devices) -join "`n"
if ($devices -notmatch 'emulator-\d+\s+device') {
  Log 'booting emulator'
  Start-Process -FilePath 'D:\studio\emulator\emulator.exe' `
    -ArgumentList '-avd', 'Pixel_5', '-no-snapshot', '-no-boot-anim', '-no-window' `
    -RedirectStandardOutput 'D:\deepseek\gzq1\tools\emulator.log' `
    -RedirectStandardError 'D:\deepseek\gzq1\tools\emulator.err.log' -WindowStyle Hidden
  $ok = $false
  for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep -Seconds 3
    if ((adb devices) -join "`n" -match 'emulator-\d+\s+device') {
      if ((adb shell getprop sys.boot_completed 2>$null) -match '1') { $ok = $true; break }
    }
  }
  Log ("emulator booted: " + $ok)
  if (-not $ok) { exit 1 }
}
adb shell input keyevent 82 2>$null | Out-Null

Log 'installing APK'
adb install -r $dst 2>&1 | Tee-Object -FilePath 'D:\deepseek\gzq1\tools\adb-install-release.log' | Out-Null
adb shell am force-stop com.warehouseapp | Out-Null
adb shell am start -n com.warehouseapp/.MainActivity 2>&1 | Out-Null
Start-Sleep -Seconds 12
adb shell screencap -p /sdcard/release.png | Out-Null
adb pull /sdcard/release.png 'D:\deepseek\gzq1\tools\shots\apk_release_login.png' 2>$null | Out-Null
Log 'screenshot saved'
adb emu kill 2>&1 | Out-Null
Log 'done'
