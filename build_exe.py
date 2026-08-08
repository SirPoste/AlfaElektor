#!/usr/bin/env python3
"""Gera gif_to_jpg.exe com Tcl/Tk embutidos (corrige erro _tcl_data)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def find_tcl_tk() -> tuple[Path, Path]:
    """Localiza as pastas tcl8.x e tk8.x da instalação Python."""
    roots = [
        Path(sys.base_prefix),
        Path(sys.prefix),
        Path(sys.exec_prefix),
    ]

    candidates: list[tuple[Path, Path]] = []
    for root in roots:
        tcl_root = root / "tcl"
        if tcl_root.is_dir():
            tcl_dirs = sorted(tcl_root.glob("tcl8.*"))
            tk_dirs = sorted(tcl_root.glob("tk8.*"))
            if tcl_dirs and tk_dirs:
                candidates.append((tcl_dirs[-1], tk_dirs[-1]))

        lib = root / "lib"
        if lib.is_dir():
            tcl_dirs = sorted(lib.glob("tcl8.*"))
            tk_dirs = sorted(lib.glob("tk8.*"))
            if tcl_dirs and tk_dirs:
                candidates.append((tcl_dirs[-1], tk_dirs[-1]))

    if not candidates:
        raise SystemExit(
            "Não foi possível localizar Tcl/Tk. "
            "Instale Python com tkinter (python.org) e tente novamente."
        )

    tcl_dir, tk_dir = candidates[0]
    if not (tcl_dir / "init.tcl").is_file():
        raise SystemExit(f"init.tcl em falta em: {tcl_dir}")
    return tcl_dir, tk_dir


def main() -> int:
    root = Path(__file__).resolve().parent
    script = root / "gif_to_jpg.py"
    if not script.is_file():
        raise SystemExit(f"Script não encontrado: {script}")

    # Confirmar que tkinter funciona antes de empacotar
    try:
        import tkinter

        test = tkinter.Tk()
        test.withdraw()
        test.destroy()
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"tkinter não está utilizável: {exc}") from exc

    tcl_dir, tk_dir = find_tcl_tk()
    print(f"Tcl: {tcl_dir}")
    print(f"Tk:  {tk_dir}")

    # Garante que o hook do PyInstaller encontra as bibliotecas corretas
    env = os.environ.copy()
    env["TCL_LIBRARY"] = str(tcl_dir)
    env["TK_LIBRARY"] = str(tk_dir)

    sep = ";" if os.name == "nt" else ":"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "gif_to_jpg",
        "--collect-all",
        "tkinter",
        f"--add-data={tcl_dir}{sep}_tcl_data",
        f"--add-data={tk_dir}{sep}_tk_data",
        str(script),
    ]

    print("A executar:", " ".join(cmd))
    subprocess.run(cmd, cwd=root, env=env, check=True)

    exe = root / "dist" / ("gif_to_jpg.exe" if os.name == "nt" else "gif_to_jpg")
    print(f"\nExecutável criado: {exe}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
