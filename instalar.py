"""Prepara el entorno local del scraper en Windows y Linux."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
WINDOWS = os.name == "nt"
PYTHON = ENV / ("Scripts/python.exe" if WINDOWS else "bin/python")


def run(python, *args):
    subprocess.run([python, "-m", *args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sin-sistema", action="store_true",
                        help="Omitir la instalación de paquetes del sistema en Linux.")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("Se necesita Python 3.10 o posterior.")
    if not PYTHON.is_file() or not (PYTHON.parent / ("pip.exe" if WINDOWS else "pip")).exists():
        try:
            if shutil.which("virtualenv"):
                subprocess.run(["virtualenv", "--python", sys.executable, ENV], check=True)
            else:
                run(sys.executable, "venv", ENV)
        except subprocess.CalledProcessError:
            sys.exit("No se pudo crear .venv. En Debian/Ubuntu verificá que tengas python3-venv.")

    run(PYTHON, "pip", "install", "-r", "requirements.txt")
    run(PYTHON, "pip", "check")
    options = []
    if sys.platform.startswith("linux") and not args.sin_sistema:
        if not shutil.which("apt-get"):
            sys.exit("Instalá las bibliotecas de Chromium y Xvfb con tu gestor de paquetes "
                     "y repetí con --sin-sistema.")
        options.append("--with-deps")
    run(PYTHON, "playwright", "install", *options, "chromium")
    if sys.platform.startswith("linux") and not shutil.which("Xvfb"):
        sys.exit("Falta Xvfb para el BID. Instalalo con el gestor de paquetes del sistema.")
    print("Instalación completa. Probá desde la raíz del proyecto:")
    print(f"{PYTHON.relative_to(ROOT)} src/main.py --help")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except OSError as error:
        sys.exit(str(error))
