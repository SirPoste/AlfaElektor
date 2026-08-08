@echo off
setlocal
cd /d "%~dp0"

python -m pip install -r requirements.txt pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name gif_to_jpg gif_to_jpg.py

echo.
echo Executavel criado em: dist\gif_to_jpg.exe
echo Coloque o .exe na pasta onde faz download dos .gif e execute-o.
pause
