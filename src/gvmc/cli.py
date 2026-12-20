"""La orden `gvmc`. Las subórdenes (`paths`, `machine`, `runs`...) cuelgan de aquí según avanzan las versiones."""
import argparse
import sys
from collections.abc import Sequence

from gvmc import __version__, paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gvmc",
        description="Galivelop model creator: la mesa para crear modelos de IA para los repos Galivelop.",
    )
    parser.add_argument("--version", action="version", version=f"gvmc {__version__}")
    sub = parser.add_subparsers(dest="command")
    p_paths = sub.add_parser("paths", help="muestra la carpeta de datos (pesos, conjuntos, ejecuciones), fuera del repo")
    p_paths.add_argument("--create", action="store_true", help="crea las carpetas que falten")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "paths":
        return _paths(args.create)
    parser.print_help()
    return 0


def _paths(create: bool) -> int:
    try:
        root = paths.data_root()
    except ValueError as exc:
        print(f"gvmc: {exc}", file=sys.stderr)
        return 2
    if create:
        paths.create(root)
    print(f"data    {root}")
    for name, path in paths.layout(root).items():
        print(f"{name:<7} {path}{'' if path.is_dir() else '  (no existe; gvmc paths --create)'}")
    return 0
