"""gvmc: la mesa para crear modelos de IA para los repos Galivelop."""
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("gvmc")
except PackageNotFoundError:  # fuente sin instalar: no hay metadatos que leer
    __version__ = "0+unknown"
