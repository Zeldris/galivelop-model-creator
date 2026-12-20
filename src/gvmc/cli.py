"""La orden `gvmc`. Las subórdenes (`paths`, `machine`, `runs`...) cuelgan de aquí según avanzan las versiones."""
import argparse
from collections.abc import Sequence

from gvmc import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gvmc",
        description="Galivelop model creator: la mesa para crear modelos de IA para los repos Galivelop.",
    )
    parser.add_argument("--version", action="version", version=f"gvmc {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0
