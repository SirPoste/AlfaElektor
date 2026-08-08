# AlfaElektor

Programa com **interface gráfica** que converte ficheiros `.gif` para `.jpg` e elimina os `.gif` originais.

Trabalha na **pasta do próprio `.exe`**: coloque o executável onde faz download das imagens `.gif` e clique em **Iniciar conversão**.

## Forma mais simples: usar o `.exe`

Não precisa de Python nem de `requirements.txt`.

1. Descarregue `gif_to_jpg.exe` no artefacto da Action **Build Windows EXE**.
2. Coloque o `.exe` na pasta dos downloads `.gif`.
3. Abra `gif_to_jpg.exe` e clique em **Iniciar conversão**.

Para gerar o `.exe` no Windows: execute `build_exe.bat` (usa `build_exe.py` para embutir Tcl/Tk e evitar o erro `_tcl_data`). O ficheiro fica em `dist\gif_to_jpg.exe`.

Se o build local não encontrar Tcl/Tk, use o `.exe` da Action do GitHub, ou defina:

```bat
set TCL_LIBRARY=C:\Path\para\Python\tcl\tcl8.6
set TK_LIBRARY=C:\Path\para\Python\tcl\tk8.6
build_exe.bat
```

## Utilização com Python

**Não** execute `requirements.txt` com o Python (`python requirements.txt` dá SyntaxError).

No Windows, o mais fácil:

```bat
install.bat
run.bat
```

Ou na linha de comandos:

```bat
python -m pip install -r requirements.txt
python gif_to_jpg.py
```

Modo linha de comandos (opcional):

```bat
python gif_to_jpg.py --cli
python gif_to_jpg.py --cli --dry-run
python gif_to_jpg.py --cli -q 95
```

Em GIFs animados é usado o primeiro frame. Transparência é convertida com fundo branco.
