# AlfaElektor

Programa com **interface gráfica** que converte ficheiros `.gif` para `.jpg` e elimina os `.gif` originais.

Trabalha na **pasta do próprio `.exe`**: coloque o executável onde faz download das imagens `.gif` e clique em **Iniciar conversão**.

## Executável Windows (`.exe`)

1. Descarregue `gif_to_jpg.exe` (artefacto da Action **Build Windows EXE**, ou gere com `build_exe.bat`).
2. Coloque o `.exe` na pasta dos downloads `.gif`.
3. Abra `gif_to_jpg.exe` (sem janela de linha de comandos).
4. Clique em **Iniciar conversão**.

Para gerar o `.exe` no Windows:

```bat
build_exe.bat
```

O ficheiro fica em `dist\gif_to_jpg.exe`.

## Utilização com Python

```bash
pip install -r requirements.txt
python gif_to_jpg.py
```

Modo linha de comandos (opcional):

```bash
python gif_to_jpg.py --cli
python gif_to_jpg.py --cli --dry-run
python gif_to_jpg.py --cli -q 95
```

Em GIFs animados é usado o primeiro frame. Transparência é convertida com fundo branco.
