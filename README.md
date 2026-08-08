# AlfaElektor

Programa para converter ficheiros `.gif` de uma pasta para `.jpg` e eliminar os `.gif` originais.

## Instalação

```bash
pip install -r requirements.txt
```

## Utilização

```bash
# Converter todos os .gif da pasta atual
python gif_to_jpg.py

# Converter os .gif de uma pasta específica
python gif_to_jpg.py /caminho/para/pasta

# Ver o que seria feito sem alterar ficheiros
python gif_to_jpg.py /caminho/para/pasta --dry-run

# Definir qualidade JPEG (1–100)
python gif_to_jpg.py /caminho/para/pasta -q 95
```

Após cada conversão bem-sucedida, o ficheiro `.gif` correspondente é apagado. Em GIFs animados, é usado o primeiro frame.
