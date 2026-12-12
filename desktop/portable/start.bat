@echo off
setlocal
cd /d "%~dp0"

if not exist "deno.exe" (
  echo deno.exe tidak ditemukan. Silakan unduh ulang bundle aplikasi.
  pause
  exit /b 1
)

deno.exe run --allow-all launcher.js
if errorlevel 1 (
  echo.
  echo Aplikasi berhenti dengan error.
  pause
)
