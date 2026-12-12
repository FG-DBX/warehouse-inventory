$SkipBuild = $false
$ErrorActionPreference = 'Continue'
$log = 'D:\deepseek\gzq1\tools\android-run.log'
function Log($msg) {
  $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg
  Add-Content -Path $log -Value $line
  Write-Host $line
}

$env:ANDROID_HOME = 'D:\studio'
$env:ANDROID_SDK_ROOT = 'D:\studio'
$env:JAVA_HOME = 'D:\JAVA\jdk17'

Log 'start'

# 1. эмулятор
adb start-server | Out-Null
$booted = $false
$devices = (adb devices) -join "`n"
if ($devices -notmatch 'emulator-\d+\s+device') {
  Log 'starting emulator'
  Start-Process -FilePath 'D:\studio\emulator\emulator.exe' `
    -ArgumentList '-avd', 'Pixel_5', '-no-snapshot', '-no-boot-anim', '-no-window' `
    -RedirectStandardOutput 'D:\deepseek\gzq1\tools\emulator.log' `
    -RedirectStandardError 'D:\deepseek\gzq1\tools\emulator.err.log' `
    -WindowStyle Hidden
  for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep -Seconds 3
    $state = (adb devices) -join "`n"
    if ($state -match 'emulator-\d+\s+device') {
      $b = adb shell getprop sys.boot_completed 2>$null
      if ($b -match '1') { $booted = $true; break }
    }
  }
  Log ("emulator booted: " + $booted)
} else {
  $booted = $true
  Log 'emulator already running'
}
adb shell input keyevent 82 2>$null | Out-Null

# 2. Metro
$metro = $false
try {
  $tcp = Test-NetConnection -ComputerName 127.0.0.1 -Port 8081 -InformationLevel Quiet -WarningAction SilentlyContinue
  $metro = $tcp
} catch { $metro = $false }
if (-not $metro) {
  Log 'starting metro'
  Start-Process -FilePath 'cmd.exe' `
    -ArgumentList '/c', 'npx react-native start --port 8081 > D:\deepseek\gzq1\tools\metro.log 2>&1' `
    -WorkingDirectory 'D:\deepseek\gzq1\WarehouseApp' -WindowStyle Hidden
  Start-Sleep -Seconds 12
}
adb reverse tcp:8081 tcp:8081 | Out-Null

# 3. сборка
if (-not $SkipBuild) {
  Log 'gradle assembleDebug'
  Push-Location 'D:\deepseek\gzq1\WarehouseApp\android'
  & .\gradlew.bat assembleDebug --console=plain 2>&1 | Tee-Object -FilePath 'D:\deepseek\gzq1\tools\gradle.log' | Out-Null
  $code = $LASTEXITCODE
  Pop-Location
  Log ("gradle exit: " + $code)
  if ($code -ne 0) { exit 1 }
}

# 4. установка и запуск
$apk = 'D:\deepseek\gzq1\WarehouseApp\android\app\build\outputs\apk\debug\app-debug.apk'
if (-not (Test-Path $apk)) { Log 'APK not found'; exit 1 }
Log 'installing'
adb install -r $apk 2>&1 | Tee-Object -FilePath 'D:\deepseek\gzq1\tools\adb-install.log' | Out-Null
adb shell am force-stop com.warehouseapp | Out-Null
adb shell am start -n com.warehouseapp/.MainActivity 2>&1 | Out-Null
Start-Sleep -Seconds 6
Log 'done'
