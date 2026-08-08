@echo off
setlocal
cd /d "%~dp0"
python gif_to_jpg.py
if errorlevel 1 (
  echo.
  echo Se faltarem dependencias, execute primeiro install.bat
  pause
)
