"""La orden `gvmc`. Las subórdenes (`paths`, `machine`, `runs`...) cuelgan de aquí según avanzan las versiones."""
import argparse
import sys
from collections.abc import Sequence

import json

from pathlib import Path

from gvmc import __version__, machine, paths, registry


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gvmc",
        description="Galivelop model creator: la mesa para crear modelos de IA para los repos Galivelop.",
    )
    parser.add_argument("--version", action="version", version=f"gvmc {__version__}")
    sub = parser.add_subparsers(dest="command")
    p_paths = sub.add_parser("paths", help="muestra la carpeta de datos (pesos, conjuntos, ejecuciones), fuera del repo")
    p_paths.add_argument("--create", action="store_true", help="crea las carpetas que falten")
    p_machine = sub.add_parser("machine", help="inventario de la máquina: CPU, memoria, Vulkan y motores instalados")
    p_machine.add_argument("--json", action="store_true", help="salida en JSON")
    p_runs = sub.add_parser("runs", help="registro de ejecuciones y medidas (INV-5, INV-8)")
    p_runs.add_argument("--json", action="store_true", help="salida en JSON")
    p_runs.add_argument("--check", metavar="ARCHIVO", help="valida un registro suelto (kind: run o measure) y sale 1 si no vale")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "paths":
        return _paths(args.create)
    if args.command == "machine":
        return _machine(args.json)
    if args.command == "runs":
        return _runs(args.json, args.check)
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


def _machine(as_json: bool) -> int:
    info = machine.inspect()
    if as_json:
        print(json.dumps(info.as_dict(), indent=2, ensure_ascii=False))
        return 0
    print(f"cpu     {info.cpu_model} ({info.cpu_threads} hilos)")
    print(f"memoria {info.mem_total_gib} GiB, disponibles {info.mem_available_gib} GiB")
    print(f"vulkan  {info.vulkan}")
    for gpu in info.gpus:
        print(f"gpu     {gpu.name} [{gpu.kind}] {gpu.driver}, Vulkan {gpu.api}")
    for name, version in info.engines.items():
        print(f"{name:<12} {version}")
    return 0


def _runs(as_json: bool, check: str | None) -> int:
    if check:
        kind, errors = registry.validate_file(Path(check))
        for error in errors:
            print(f"gvmc: {check}: {error}", file=sys.stderr)
        if not errors:
            print(f"{check}: {kind} válido")
        return 1 if errors else 0
    try:
        root = paths.data_root()
    except ValueError as exc:
        print(f"gvmc: {exc}", file=sys.stderr)
        return 2
    runs = registry.list_runs(root / "runs")
    if as_json:
        print(json.dumps(runs, indent=2, ensure_ascii=False))
        return 0
    if not runs:
        print("sin ejecuciones registradas")
    for run in runs:
        rec = run["record"]
        state = rec.get("status", "?") if not run["errors"] else "INVÁLIDA"
        print(f"{run['dir']:<24} {state:<9} {rec.get('started', '?')}")
        for error in run["errors"]:
            print(f"  - {error}")
    return 0
