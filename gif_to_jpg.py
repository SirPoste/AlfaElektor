#!/usr/bin/env python3
"""Converte ficheiros .gif da pasta do executável para .jpg — com interface gráfica."""

from __future__ import annotations

import argparse
import sys
import threading
import tkinter as tk
from collections.abc import Callable
from pathlib import Path
from tkinter import messagebox, ttk

from PIL import Image

LogFn = Callable[[str], None]


def app_dir() -> Path:
    """Pasta onde está o .exe (PyInstaller) ou o script .py."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def list_gifs(folder: Path) -> list[Path]:
    gifs = sorted(folder.glob("*.gif")) + sorted(folder.glob("*.GIF"))
    seen: set[Path] = set()
    unique: list[Path] = []
    for gif in gifs:
        key = gif.resolve()
        if key not in seen:
            seen.add(key)
            unique.append(gif)
    return unique


def convert_gif_to_jpg(gif_path: Path, quality: int = 90) -> Path:
    """Converte um GIF para JPG (usa o primeiro frame se for animado)."""
    jpg_path = gif_path.with_suffix(".jpg")

    with Image.open(gif_path) as img:
        frame = img.convert("RGBA")
        background = Image.new("RGB", frame.size, (255, 255, 255))
        background.paste(frame, mask=frame.split()[3])
        background.save(jpg_path, "JPEG", quality=quality)

    return jpg_path


def process_folder(
    folder: Path,
    quality: int = 90,
    dry_run: bool = False,
    log: LogFn | None = None,
) -> tuple[int, int, int]:
    """
    Converte todos os .gif da pasta e elimina os originais após sucesso.

    Devolve (encontrados, convertidos, falhas).
    """
    write = log or (lambda msg: print(msg))

    if not folder.is_dir():
        write(f"Erro: '{folder}' não é uma pasta válida.")
        return 0, 0, 1

    unique_gifs = list_gifs(folder)
    if not unique_gifs:
        write(f"Nenhum ficheiro .gif encontrado em:\n{folder}")
        return 0, 0, 0

    write(f"Encontrados {len(unique_gifs)} ficheiro(s) .gif.")
    converted = 0
    failed = 0

    for gif_path in unique_gifs:
        jpg_path = gif_path.with_suffix(".jpg")
        if dry_run:
            write(f"[dry-run] {gif_path.name} → {jpg_path.name}")
            converted += 1
            continue

        try:
            convert_gif_to_jpg(gif_path, quality=quality)
            gif_path.unlink()
            write(f"OK: {gif_path.name} → {jpg_path.name}")
            converted += 1
        except Exception as exc:  # noqa: BLE001
            write(f"Falha: {gif_path.name} ({exc})")
            failed += 1

    write(f"Concluído: {converted} convertido(s), {failed} falha(s).")
    return len(unique_gifs), converted, failed


class ConverterApp(tk.Tk):
    def __init__(self, folder: Path, quality: int = 90) -> None:
        super().__init__()
        self.folder = folder
        self.quality = quality
        self._busy = False

        self.title("GIF → JPG")
        self.minsize(460, 360)
        self.geometry("520x420")
        self.configure(bg="#1f2a24")

        self._build_style()
        self._build_ui()
        self.refresh_count()
        self.after(200, self._center)

    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Root.TFrame", background="#1f2a24")
        style.configure(
            "Title.TLabel",
            background="#1f2a24",
            foreground="#f3efe6",
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background="#1f2a24",
            foreground="#c7d1c8",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Path.TLabel",
            background="#2a3830",
            foreground="#e8f0ea",
            font=("Consolas", 9),
            padding=8,
        )
        style.configure(
            "Start.TButton",
            font=("Segoe UI", 12, "bold"),
            padding=(16, 10),
        )

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="Root.TFrame", padding=20)
        root.pack(fill=tk.BOTH, expand=True)

        ttk.Label(root, text="GIF → JPG", style="Title.TLabel").pack(anchor=tk.W)
        ttk.Label(
            root,
            text="Converte os .gif desta pasta para .jpg e elimina os originais.",
            style="Body.TLabel",
        ).pack(anchor=tk.W, pady=(4, 14))

        ttk.Label(root, text="Pasta de trabalho", style="Body.TLabel").pack(anchor=tk.W)
        self.path_var = tk.StringVar(value=str(self.folder))
        path_label = ttk.Label(root, textvariable=self.path_var, style="Path.TLabel")
        path_label.pack(fill=tk.X, pady=(4, 10))

        self.count_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.count_var, style="Body.TLabel").pack(anchor=tk.W)

        buttons = ttk.Frame(root, style="Root.TFrame")
        buttons.pack(fill=tk.X, pady=14)

        self.start_btn = ttk.Button(
            buttons,
            text="Iniciar conversão",
            style="Start.TButton",
            command=self.start_conversion,
        )
        self.start_btn.pack(side=tk.LEFT)

        ttk.Button(buttons, text="Atualizar", command=self.refresh_count).pack(
            side=tk.LEFT, padx=(10, 0)
        )

        ttk.Label(root, text="Registo", style="Body.TLabel").pack(anchor=tk.W)
        log_frame = ttk.Frame(root, style="Root.TFrame")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        self.log_text = tk.Text(
            log_frame,
            height=10,
            wrap=tk.WORD,
            bg="#142019",
            fg="#dce8df",
            insertbackground="#dce8df",
            relief=tk.FLAT,
            font=("Consolas", 9),
            padx=8,
            pady=8,
        )
        scroll = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scroll.set)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.configure(state=tk.DISABLED)

    def _center(self) -> None:
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"+{x}+{y}")

    def append_log(self, message: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def refresh_count(self) -> None:
        count = len(list_gifs(self.folder)) if self.folder.is_dir() else 0
        self.count_var.set(f"{count} ficheiro(s) .gif prontos a converter.")

    def start_conversion(self) -> None:
        if self._busy:
            return

        gifs = list_gifs(self.folder) if self.folder.is_dir() else []
        if not gifs:
            messagebox.showinfo(
                "Sem ficheiros",
                "Não há ficheiros .gif nesta pasta.\n\n"
                f"{self.folder}",
            )
            self.refresh_count()
            return

        if not messagebox.askyesno(
            "Confirmar",
            f"Converter {len(gifs)} ficheiro(s) .gif para .jpg "
            "e eliminar os .gif originais?",
        ):
            return

        self._busy = True
        self.start_btn.configure(state=tk.DISABLED)
        self.append_log("— Início da conversão —")

        def worker() -> None:
            found, converted, failed = process_folder(
                self.folder,
                quality=self.quality,
                log=lambda msg: self.after(0, self.append_log, msg),
            )

            def done() -> None:
                self._busy = False
                self.start_btn.configure(state=tk.NORMAL)
                self.refresh_count()
                if failed:
                    messagebox.showwarning(
                        "Concluído com erros",
                        f"Convertidos: {converted}\nFalhas: {failed}",
                    )
                elif found == 0:
                    messagebox.showinfo("Concluído", "Nenhum ficheiro .gif encontrado.")
                else:
                    messagebox.showinfo(
                        "Concluído",
                        f"{converted} ficheiro(s) convertido(s) com sucesso.",
                    )

            self.after(0, done)

        threading.Thread(target=worker, daemon=True).start()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Converte ficheiros .gif da pasta do programa para .jpg "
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
        "--cli",
        action="store_true",
        help="Executar em modo linha de comandos (sem interface gráfica)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra o que seria feito sem converter nem apagar ficheiros",
    )
    return parser.parse_args(argv)


def run_cli(folder: Path, quality: int, dry_run: bool) -> int:
    _found, _converted, failed = process_folder(folder, quality=quality, dry_run=dry_run)
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not 1 <= args.quality <= 100:
        print("Erro: a qualidade deve estar entre 1 e 100.", file=sys.stderr)
        return 1

    folder = Path(args.pasta).expanduser().resolve() if args.pasta else app_dir()

    # Interface gráfica por predefinição; --cli para terminal.
    if args.cli or args.dry_run:
        print(f"Pasta de trabalho: {folder}")
        return run_cli(folder, quality=args.quality, dry_run=args.dry_run)

    app = ConverterApp(folder, quality=args.quality)
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
