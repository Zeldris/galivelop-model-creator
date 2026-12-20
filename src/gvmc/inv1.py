"""Guarda de INV-1: el repo guarda cómo se genera, nunca lo generado.

Rechaza lo versionado que parece un peso, un adaptador, un GGUF, un dataset, un
checkpoint o la salida de una ejecución, por extensión, por carpeta de primer
nivel y por tamaño. Sale en 1 si algo incumple. Uso: `python -m gvmc.inv1`.
"""
import os
import subprocess
import sys
from pathlib import PurePosixPath

# Mismas extensiones que el .gitignore, más lo que se le parece.
FORBIDDEN_SUFFIXES = frozenset({
    ".safetensors", ".gguf", ".ggml", ".bin", ".pt", ".pth", ".ckpt", ".onnx",
    ".h5", ".npz", ".npy", ".parquet", ".arrow", ".lora",
})
# Carpetas de primer nivel donde vive lo generado.
FORBIDDEN_DIRS = frozenset({"checkpoints", "runs", "outputs", "weights", "datasets"})
# Un archivo versionado más grande que esto es un dato, no código ni texto.
MAX_BYTES = 1024 * 1024


def violations(files, size_of):
    """Devuelve `(ruta, motivo)` por cada archivo que incumple INV-1.

    `size_of(ruta)` da el tamaño en bytes o `None` si el archivo no existe.
    """
    found = []
    for name in files:
        path = PurePosixPath(name)
        if path.parts and path.parts[0] in FORBIDDEN_DIRS:
            found.append((name, f"carpeta de lo generado: {path.parts[0]}/"))
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            found.append((name, f"extensión de lo generado: {path.suffix.lower()}"))
        size = size_of(name)
        if size is not None and size > MAX_BYTES:
            found.append((name, f"pesa {size} bytes (máximo {MAX_BYTES})"))
    return found


def repo_root():
    """Raíz del repo: la de este archivo, nunca el directorio desde el que se llama."""
    here = os.path.dirname(os.path.abspath(__file__))
    return subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=here, check=True, capture_output=True, text=True
    ).stdout.strip()


def tracked_files(root=None):
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root or repo_root(), check=True, capture_output=True, text=True
    ).stdout
    return [name for name in out.split("\0") if name]


def _size(name, root=None):
    try:
        return os.path.getsize(os.path.join(root or repo_root(), name))
    except OSError:
        return None


def main():
    root = repo_root()
    found = violations(tracked_files(root), lambda name: _size(name, root))
    for name, reason in found:
        print(f"INV-1: {name}: {reason}", file=sys.stderr)
    if found:
        print(
            "INV-1: el repo guarda cómo se genera, no lo generado; "
            "va a la carpeta de datos local (docs/ddd.md).",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
