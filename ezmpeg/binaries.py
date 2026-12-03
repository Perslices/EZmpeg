"""Localización de los ejecutables de ffmpeg incluidos con la aplicación."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

_EXTENSION = ".exe" if sys.platform == "win32" else ""
NAMES = {
    "ffmpeg": f"ffmpeg{_EXTENSION}",
    "ffprobe": f"ffprobe{_EXTENSION}",
}


def bundled_directory() -> Path:
    """Carpeta con los binarios empaquetados junto a la aplicación."""

    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    else:
        base = Path(__file__).resolve().parent.parent
    return base / "vendor" / "ffmpeg"


def resolve(name: str) -> str | None:
    """Devuelve la ruta a ``ffmpeg`` o ``ffprobe``.

    Se prefiere el binario incluido en ``vendor/ffmpeg`` y, si no existe, se
    recurre al que esté instalado en el ``PATH``.
    """

    filename = NAMES[name]
    candidate = bundled_directory() / filename
    if candidate.is_file():
        return str(candidate)
    return shutil.which(name)
