@echo off
setlocal
cd /d "%~dp0"

echo A instalar dependencias com pip...
echo (NAO execute requirements.txt com python — use este ficheiro ou o comando abaixo.)
echo.

python -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Falha na instalacao. Confirme que o Python esta instalado e no PATH.
  pause
  exit /b 1
)

echo.
echo Instalacao concluida. Para abrir a interface:
echo   run.bat
echo   ou:  python gif_to_jpg.py
echo.
pause
