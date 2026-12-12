$ErrorActionPreference = 'Continue'
$Global:UiDump = 'D:\deepseek\gzq1\tools\ui.xml'

function Dump-Ui {
  adb shell uiautomator dump /sdcard/ui.xml 2>$null | Out-Null
  adb pull /sdcard/ui.xml $Global:UiDump 2>$null | Out-Null
  return [xml](Get-Content $Global:UiDump -Raw -Encoding UTF8)
}

function Find-UiNode($needle) {
  $xml = Dump-Ui
  foreach ($n in $xml.SelectNodes('//node')) {
    if ($n.text -and $n.text.Contains($needle)) { return $n }
  }
  foreach ($n in $xml.SelectNodes('//node')) {
    if ($n.'content-desc' -and $n.'content-desc'.Contains($needle)) { return $n }
  }
  return $null
}

function Get-Center($bounds) {
  if ($bounds -match '\[(\d+),(\d+)\]\[(\d+),(\d+)\]') {
    return @([int](([int]$matches[1] + [int]$matches[3]) / 2), [int](([int]$matches[2] + [int]$matches[4]) / 2))
  }
  return $null
}

function Tap-Text($needle) {
  $node = Find-UiNode $needle
  if (-not $node) { Write-Host "NOT FOUND: $needle"; return $false }
  $c = Get-Center $node.bounds
  adb shell input tap $c[0] $c[1] | Out-Null
  Start-Sleep -Milliseconds 700
  Write-Host "tapped: $needle at $($c[0]),$($c[1])"
  return $true
}

function Type-Text($value) {
  adb shell input text $value | Out-Null
  Start-Sleep -Milliseconds 500
}

function Shot($name) {
  Start-Sleep -Milliseconds 600
  adb shell screencap -p /sdcard/shot.png | Out-Null
  adb pull /sdcard/shot.png ("D:\deepseek\gzq1\tools\shots\" + $name + ".png") 2>$null | Out-Null
  Write-Host "shot: $name"
}

function Back-App {
  adb shell input keyevent 4 | Out-Null
  Start-Sleep -Milliseconds 800
}
