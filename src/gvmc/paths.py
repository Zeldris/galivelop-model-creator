"""La carpeta de datos: dónde viven pesos, conjuntos y ejecuciones, siempre fuera del repo (INV-1)."""
import os
from pathlib import Path

ENV_VAR = "GVMC_DATA"
SUBDIRS = ("weights", "datasets", "runs")  # pesos y adaptadores, conjuntos de datos, ejecuciones y sus salidas


class DataDirInRepoError(ValueError):
    """La carpeta de datos cae dentro de un repositorio git: lo generado acabaría versionable."""


def data_root(env: dict[str, str] | None = None) -> Path:
    """`GVMC_DATA` si está; si no, `$XDG_DATA_HOME/gvmc`; si no, `~/.local/share/gvmc`."""
    env = os.environ if env is None else env
    if env.get(ENV_VAR):
        root = Path(env[ENV_VAR]).expanduser()
    elif env.get("XDG_DATA_HOME"):
        root = Path(env["XDG_DATA_HOME"]).expanduser() / "gvmc"
    else:
        root = Path.home() / ".local" / "share" / "gvmc"
    if not root.is_absolute():
        raise ValueError(f"la carpeta de datos tiene que ser una ruta absoluta, no {str(root)!r}")
    root = root.resolve()
    home = Path.home().resolve()
    for parent in (root, *root.parents):
        if parent == home or parent in home.parents:
            break  # un repo de dotfiles en `~` no cuenta: se mira solo lo que hay por debajo de la casa
        if (parent / ".git").exists():
            raise DataDirInRepoError(f"la carpeta de datos {root} está dentro del repo {parent}: INV-1 lo prohíbe")
    return root


def layout(root: Path) -> dict[str, Path]:
    return {name: root / name for name in SUBDIRS}


def create(root: Path) -> None:
    for path in layout(root).values():
        path.mkdir(parents=True, exist_ok=True)
