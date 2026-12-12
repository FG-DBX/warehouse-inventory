@echo off
chcp 65001 >nul
title Sklad - test on phone
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\usb-test.ps1" %*
echo.
pause
