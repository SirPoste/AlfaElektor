# AlfaElektor

Programa com **interface gráfica** que converte ficheiros `.gif` para `.jpg` e elimina os `.gif` originais.

Trabalha na **pasta do próprio `.exe`**: coloque o executável onde faz download das imagens `.gif` e clique em **Iniciar conversão**.

## Forma mais simples: usar o `.exe`

Não precisa de Python, nem de pasta `tcl`, nem de `requirements.txt`.

1. Abra a Action **Build Windows EXE** e descarregue o artefacto `gif_to_jpg-exe`  
   (exemplo: https://github.com/SirPoste/AlfaElektor/actions/runs/31255586538).
2. Extraia `gif_to_jpg.exe` e coloque-o na pasta dos downloads `.gif`.
3. Abra `gif_to_jpg.exe` e clique em **Iniciar conversão**.

### Sem pasta `tcl` no Python?

Isso é normal em algumas instalações (Microsoft Store / Python incompleto).  
**Não tente compilar localmente** nesse caso — use o `.exe` da Action (já traz Tcl/Tk dentro).

Só para gerar o `.exe` no seu PC: precisa do Python de https://www.python.org com a opção **tcl/tk and IDLE** marcada. Depois: `build_exe.bat`.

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
