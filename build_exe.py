#!/usr/bin/env python3
"""Gera gif_to_jpg.exe com Tcl/Tk embutidos (corrige erro _tcl_data)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _valid_pair(tcl_dir: Path, tk_dir: Path) -> bool:
    return tcl_dir.is_dir() and (tcl_dir / "init.tcl").is_file() and tk_dir.is_dir()


def _from_env() -> tuple[Path, Path] | None:
    tcl = os.environ.get("TCL_LIBRARY", "").strip()
    tk = os.environ.get("TK_LIBRARY", "").strip()
    if not tcl or not tk:
        return None
    pair = (Path(tcl), Path(tk))
    return pair if _valid_pair(*pair) else None


def _from_tkinter() -> tuple[Path, Path] | None:
    """Pergunta ao Tcl/Tk em execução onde estão as bibliotecas."""
    import tkinter

    root = tkinter.Tk()
    root.withdraw()
    try:
        tcl_dir = Path(root.tk.exprstring("$tcl_library"))
        tk_dir = Path(root.tk.exprstring("$tk_library"))
        # Em alguns layouts, $tcl_library aponta para .../tcl8.6
        if _valid_pair(tcl_dir, tk_dir):
            return tcl_dir, tk_dir

        # Fallback: pasta pai comum (ex.: .../tcl)
        parent = tcl_dir.parent
        tcl_dirs = sorted(parent.glob("tcl8.*"))
        tk_dirs = sorted(parent.glob("tk8.*"))
        if tcl_dirs and tk_dirs and _valid_pair(tcl_dirs[-1], tk_dirs[-1]):
            return tcl_dirs[-1], tk_dirs[-1]
    finally:
        root.destroy()
    return None


def _from_filesystem() -> tuple[Path, Path] | None:
    roots = [
        Path(sys.base_prefix),
        Path(sys.prefix),
        Path(sys.exec_prefix),
    ]
    # python.org / embeddable / venv → base_prefix real
    try:
        import sysconfig

        roots.append(Path(sysconfig.get_config_var("base") or sys.base_prefix))
        roots.append(Path(sysconfig.get_paths().get("data") or sys.base_prefix))
    except Exception:  # noqa: BLE001
        pass

    seen: set[Path] = set()
    for root in roots:
        root = root.resolve()
        if root in seen:
            continue
        seen.add(root)

        for base in (root / "tcl", root / "lib", root / "Library" / "lib", root):
            if not base.is_dir():
                continue
            tcl_dirs = sorted(base.glob("tcl8.*"))
            tk_dirs = sorted(base.glob("tk8.*"))
            if tcl_dirs and tk_dirs and _valid_pair(tcl_dirs[-1], tk_dirs[-1]):
                return tcl_dirs[-1], tk_dirs[-1]

            # Às vezes tk8.x está dentro de tcl8.x
            for tcl_dir in tcl_dirs:
                nested_tk = sorted(tcl_dir.glob("tk8.*"))
                if nested_tk and _valid_pair(tcl_dir, nested_tk[-1]):
                    return tcl_dir, nested_tk[-1]
    return None


def find_tcl_tk() -> tuple[Path, Path]:
    """Localiza as pastas tcl8.x e tk8.x da instalação Python."""
    for finder in (_from_env, _from_tkinter, _from_filesystem):
        found = finder()
        if found:
            return found

    roots = [Path(sys.base_prefix), Path(sys.prefix), Path(sys.exec_prefix)]
    listing = []
    for root in roots:
        listing.append(f"- {root}")
        for sub in ("tcl", "lib"):
            p = root / sub
            if p.is_dir():
                names = ", ".join(sorted(x.name for x in p.iterdir())[:20])
                listing.append(f"  {sub}/: {names or '(vazio)'}")

    raise SystemExit(
        "Não foi possível localizar Tcl/Tk automaticamente.\n"
        "Se na pasta do Python não existe a pasta 'tcl', esta instalação "
        "não serve para gerar o .exe (comum no Python da Microsoft Store).\n\n"
        "Recomendado: descarregue o .exe já compilado da Action "
        "'Build Windows EXE' no GitHub — não precisa de pasta tcl local.\n\n"
        "Alternativa: instale Python de https://www.python.org marcando "
        "'tcl/tk and IDLE', e volte a correr build_exe.bat.\n\n"
        "Pastas analisadas:\n" + "\n".join(listing)
    )


def main() -> int:
    root = Path(__file__).resolve().parent
    script = root / "gif_to_jpg.py"
    if not script.is_file():
        raise SystemExit(f"Script não encontrado: {script}")

    print(f"Python: {sys.version}")
    print(f"Prefix: {sys.prefix}")
    print(f"Base:   {sys.base_prefix}")

    # Confirmar que tkinter funciona antes de empacotar
    try:
        import tkinter

        test = tkinter.Tk()
        test.withdraw()
        test.destroy()
        print(f"tkinter OK (Tcl/Tk {tkinter.TclVersion}/{tkinter.TkVersion})")
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            f"tkinter não está utilizável: {exc}\n"
            "Instale Python de https://www.python.org (com tcl/tk) "
            "ou use o .exe da Action do GitHub."
        ) from exc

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
