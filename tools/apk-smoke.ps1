$ErrorActionPreference = 'Continue'
$env:ANDROID_HOME = 'D:\studio'
$env:ANDROID_SDK_ROOT = 'D:\studio'
$apk = 'D:\deepseek\gzq1\WarehouseApp\dist\Sklad-1.0-release.apk'
$before = (Get-FileHash $apk -Algorithm SHA256).Hash
"apk sha before: $before"

adb start-server | Out-Null
$devices = (adb devices) -join "`n"
if ($devices -notmatch 'emulator-\d+\s+device') {
  "booting emulator"
  Start-Process -FilePath 'D:\studio\emulator\emulator.exe' `
    -ArgumentList '-avd', 'Pixel_5', '-no-snapshot', '-no-boot-anim', '-no-window' `
    -RedirectStandardOutput 'D:\deepseek\gzq1\tools\emulator.log' `
    -RedirectStandardError 'D:\deepseek\gzq1\tools\emulator.err.log' -WindowStyle Hidden
  $ok = $false
  for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 3
    if ((adb devices) -join "`n" -match 'emulator-\d+\s+device') {
      if ((adb shell getprop sys.boot_completed 2>$null) -match '1') { $ok = $true; break }
    }
  }
  "emulator booted: $ok"
  if (-not $ok) { exit 1 }
} else { "emulator already running" }

adb shell input keyevent 82 2>$null | Out-Null
"installing"
adb install -r $apk 2>&1 | Select-Object -Last 3
adb shell am force-stop com.warehouseapp | Out-Null
adb shell am start -n com.warehouseapp/.MainActivity 2>&1 | Select-Object -First 2
Start-Sleep -Seconds 14

adb shell screencap -p /sdcard/r.png | Out-Null
adb pull /sdcard/r.png 'D:\deepseek\gzq1\tools\shots\apk_release.png' 2>$null | Out-Null
"screenshot: " + (Test-Path 'D:\deepseek\gzq1\tools\shots\apk_release.png')

"--- focus ---"
adb shell dumpsys window 2>$null | Select-String 'mCurrentFocus|mFocusedApp' | Select-Object -First 3
"--- JS errors ---"
adb logcat -d -s ReactNativeJS:V AndroidRuntime:E 2>$null | Select-Object -Last 25
"--- crash buffer ---"
adb logcat -d -b crash 2>$null | Select-Object -Last 20

adb emu kill 2>&1 | Out-Null
$after = (Get-FileHash $apk -Algorithm SHA256).Hash
"apk sha after:  $after"
if ($before -eq $after) { "APK intact" } else { "APK CHANGED!" }
