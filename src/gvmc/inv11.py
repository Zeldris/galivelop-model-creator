"""Guarda de INV-11: el núcleo de la mesa no importa de los tipos ni de los casos.

Núcleo es todo `src/gvmc` salvo `types/` y `cases/`. Sale en 1 si un módulo del núcleo importa `gvmc.types` o
`gvmc.cases` (también relativo o con `import gvmc.types.x`). Uso: `python -m gvmc.inv11`.
"""
import ast
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
EDGES = ("types", "cases")


def _imported(tree: ast.AST, package: tuple[str, ...]):
    """Nombres absolutos que importa un módulo; `package` es el paquete donde vive, para resolver los relativos."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, alias.name
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = package[: len(package) - (node.level - 1)]
                module = ".".join((*base, *( [node.module] if node.module else [])))
            else:
                module = node.module or ""
            yield module, module
            for alias in node.names:
                yield f"{module}.{alias.name}", module


def _is_edge(name: str) -> bool:
    return any(name == f"gvmc.{edge}" or name.startswith(f"gvmc.{edge}.") for edge in EDGES)


def violations(root: Path = SRC) -> list[tuple[str, str]]:
    found = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if rel.parts[0] in EDGES:
            continue
        package = ("gvmc", *rel.parts[:-1])
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for full, _module in _imported(tree, package):
            if _is_edge(full):
                found.append((str(rel), f"importa {full}"))
                break
    return found


def main() -> int:
    found = violations()
    for name, reason in found:
        print(f"INV-11: {name}: {reason}", file=sys.stderr)
    if found:
        print("INV-11: el núcleo no importa de tipos ni de casos; lo específico vive en su tipo o su caso.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
