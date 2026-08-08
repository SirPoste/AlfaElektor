@echo off
setlocal
cd /d "%~dp0"

echo A instalar dependencias...
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
  echo Falha ao instalar dependencias. Nao execute requirements.txt com python.
  echo Use: python -m pip install -r requirements.txt
  pause
  exit /b 1
)

python -m PyInstaller --noconfirm --clean --onefile --windowed --name gif_to_jpg gif_to_jpg.py
if errorlevel 1 (
  echo Falha ao criar o executavel.
  pause
  exit /b 1
)

echo.
echo Executavel criado em: dist\gif_to_jpg.exe
echo Coloque o .exe na pasta onde faz download dos .gif e execute-o.
pause
