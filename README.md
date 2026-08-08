# AlfaElektor

Programa que converte ficheiros `.gif` para `.jpg` e elimina os `.gif` originais.

Por predefinição trabalha na **pasta do próprio ficheiro** (`.exe` ou `.py`): coloque o executável na pasta onde faz download das imagens `.gif` e execute-o.

## Executável Windows (`.exe`)

1. Descarregue `gif_to_jpg.exe` (artefacto da Action **Build Windows EXE**, ou gere localmente com `build_exe.bat`).
2. Coloque o `.exe` na pasta dos downloads `.gif`.
3. Faça duplo clique em `gif_to_jpg.exe`.
4. Os `.gif` dessa pasta passam a `.jpg` e os `.gif` são apagados.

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

Opções:

```bash
python gif_to_jpg.py --dry-run
python gif_to_jpg.py -q 95
python gif_to_jpg.py "D:\outra\pasta"
```

Em GIFs animados é usado o primeiro frame. Transparência é convertida com fundo branco.
