@echo off
setlocal
cd /d "%~dp0"

if not exist "build_exe.py" (
  echo Erro: build_exe.py em falta.
  echo Descarregue o codigo com git, ou o ficheiro RAW do GitHub:
  echo   https://raw.githubusercontent.com/SirPoste/AlfaElektor/cursor/gif-to-jpg-converter-aec6/build_exe.py
  echo.
  echo Mais simples: use o .exe ja compilado na Action "Build Windows EXE".
  pause
  exit /b 1
)

findstr /C:"<title>" /C:"<!DOCTYPE" /C:"<html" "build_exe.py" >nul
if not errorlevel 1 (
  echo Erro: build_exe.py esta corrompido ^(parece uma pagina HTML do GitHub^).
  echo.
  echo Nao grave a pagina do browser. Use uma destas opcoes:
  echo   1^) git pull
  echo   2^) Descarregar o RAW:
  echo      https://raw.githubusercontent.com/SirPoste/AlfaElektor/cursor/gif-to-jpg-converter-aec6/build_exe.py
  echo   3^) Usar o .exe ja compilado da Action "Build Windows EXE" no GitHub
  echo      https://github.com/SirPoste/AlfaElektor/actions/runs/31255369126
  pause
  exit /b 1
)

echo A instalar dependencias...
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
  echo Falha ao instalar dependencias. Nao execute requirements.txt com python.
  echo Use: python -m pip install -r requirements.txt
  pause
  exit /b 1
)

echo.
echo A gerar o executavel com Tcl/Tk embutidos...
python build_exe.py
if errorlevel 1 (
  echo Falha ao criar o executavel.
  pause
  exit /b 1
)

echo.
echo Executavel criado em: dist\gif_to_jpg.exe
echo Coloque o .exe na pasta onde faz download dos .gif e execute-o.
pause
