#!/usr/bin/env python3
"""Converte ficheiros .gif da pasta do executável para .jpg e remove os .gif."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def app_dir() -> Path:
    """Pasta onde está o .exe (PyInstaller) ou o script .py."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def convert_gif_to_jpg(gif_path: Path, quality: int = 90) -> Path:
    """Converte um GIF para JPG (usa o primeiro frame se for animado)."""
    jpg_path = gif_path.with_suffix(".jpg")

    with Image.open(gif_path) as img:
        frame = img.convert("RGBA")
        background = Image.new("RGB", frame.size, (255, 255, 255))
        background.paste(frame, mask=frame.split()[3])
        background.save(jpg_path, "JPEG", quality=quality)

    return jpg_path


def process_folder(folder: Path, quality: int, dry_run: bool) -> int:
    """Converte todos os .gif da pasta e elimina os originais após sucesso."""
    if not folder.is_dir():
        print(f"Erro: '{folder}' não é uma pasta válida.", file=sys.stderr)
        return 1

    gifs = sorted(folder.glob("*.gif")) + sorted(folder.glob("*.GIF"))
    # Remover duplicados em sistemas case-insensitive
    seen: set[Path] = set()
    unique_gifs: list[Path] = []
    for gif in gifs:
        key = gif.resolve()
        if key not in seen:
            seen.add(key)
            unique_gifs.append(gif)

    if not unique_gifs:
        print(f"Nenhum ficheiro .gif encontrado em: {folder}")
        return 0

    print(f"Encontrados {len(unique_gifs)} ficheiro(s) .gif em: {folder}")
    converted = 0
    failed = 0

    for gif_path in unique_gifs:
        jpg_path = gif_path.with_suffix(".jpg")
        if dry_run:
            print(f"[dry-run] {gif_path.name} -> {jpg_path.name} (e eliminar .gif)")
            converted += 1
            continue

        try:
            convert_gif_to_jpg(gif_path, quality=quality)
            gif_path.unlink()
            print(f"OK: {gif_path.name} -> {jpg_path.name}")
            converted += 1
        except Exception as exc:  # noqa: BLE001 — reportar e continuar
            print(f"Falha: {gif_path.name} ({exc})", file=sys.stderr)
            failed += 1

    print(f"\nConcluído: {converted} convertido(s), {failed} falha(s).")
    return 1 if failed else 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Converte todos os ficheiros .gif da pasta do programa para .jpg "
            "e elimina os .gif, mantendo só os .jpg."
        )
    )
    parser.add_argument(
        "pasta",
        nargs="?",
        default=None,
        help="Pasta com os ficheiros .gif (predefinição: pasta do .exe / script)",
    )
    parser.add_argument(
        "-q",
        "--quality",
        type=int,
        default=90,
        metavar="1-100",
        help="Qualidade JPEG de 1 a 100 (predefinição: 90)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra o que seria feito sem converter nem apagar ficheiros",
    )
    parser.add_argument(
        "--no-pause",
        action="store_true",
        help="Não espera por Enter no fim (útil em scripts)",
    )
    return parser.parse_args()


def pause_if_needed(no_pause: bool) -> None:
    """Mantém a janela aberta ao fazer duplo clique no .exe."""
    if no_pause or not getattr(sys, "frozen", False):
        return
    try:
        input("\nPressione Enter para fechar...")
    except EOFError:
        pass


def main() -> int:
    args = parse_args()
    if not 1 <= args.quality <= 100:
        print("Erro: a qualidade deve estar entre 1 e 100.", file=sys.stderr)
        pause_if_needed(args.no_pause)
        return 1

    folder = Path(args.pasta).expanduser().resolve() if args.pasta else app_dir()
    print(f"Pasta de trabalho: {folder}")
    code = process_folder(folder, quality=args.quality, dry_run=args.dry_run)
    pause_if_needed(args.no_pause)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
