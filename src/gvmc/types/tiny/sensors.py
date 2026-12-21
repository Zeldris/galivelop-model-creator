"""°C y W durante una ejecución, leídos de `/sys/class/hwmon` (Linux).

Qué se lee, mirado en una Steam Deck LCD el 2026-12-21 (`/sys/class/hwmon/*/name`):

- Temperatura: `k10temp`, `temp1_input` (`Tctl`): la de control de la CPU, en milésimas de °C.
- Potencia: `amdgpu`, `power1_average` (o `power1_input`), etiqueta `slowPPT`, en microvatios. Es la de la **APU**
  (CPU y GPU integradas), **no la de la máquina entera**: quedan fuera pantalla, disco, ventilador y pérdidas.

No valen como potencia consumida: `steamdeck_hwmon` (`curr1`/`in0` son el contrato USB-PD con el cargador, el máximo
pactado) ni `BAT1` enchufada (no se descarga: su corriente es 0). Un sensor que falta, no se lee o da 0 queda sin
medir: nunca se inventa una cifra.
"""
import threading
from pathlib import Path

HWMON = Path("/sys/class/hwmon")
# magnitud -> (nombre del chip, archivos por orden de preferencia, divisor hasta la unidad, qué cubre)
SENSORS = {
    "temperature": ("k10temp", ("temp1_input",), 1000, "CPU (k10temp Tctl)"),
    "power": ("amdgpu", ("power1_average", "power1_input"), 1_000_000,
              "APU, CPU y GPU integradas (amdgpu PPT), no la máquina entera"),
}
UNITS = {"temperature": "°C", "power": "W"}


def find_chip(root: Path, name: str) -> Path | None:
    """La carpeta `hwmonN` del chip `name`; el número cambia de un arranque a otro, el nombre no."""
    for chip in sorted(root.glob("hwmon*")):
        try:
            if (chip / "name").read_text().strip() == name:
                return chip
        except OSError:
            continue
    return None


def read(root: Path, kind: str) -> float | None:
    """Una lectura en °C o W, o `None` si no se puede medir."""
    chip_name, files, divisor, _ = SENSORS[kind]
    chip = find_chip(root, chip_name)
    if chip is None:
        return None
    for name in files:
        try:
            value = int((chip / name).read_text().strip())
        except (OSError, ValueError):
            continue
        if value > 0:
            return value / divisor
    return None


class Sampler:
    """Lee los sensores cada `interval` segundos en un hilo aparte, además de al empezar y al acabar."""

    def __init__(self, root: Path = HWMON, interval: float = 1.0):
        self.root, self.interval = root, interval
        self.samples: dict[str, list[float]] = {kind: [] for kind in SENSORS}
        self.last: dict[str, float | None] = dict.fromkeys(SENSORS)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def sample(self) -> None:
        for kind in SENSORS:
            self.last[kind] = value = read(self.root, kind)
            if value is not None:
                self.samples[kind].append(value)

    def _loop(self) -> None:
        while not self._stop.wait(self.interval):
            self.sample()

    def __enter__(self) -> "Sampler":
        self.sample()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._stop.set()
        self._thread.join()
        self.sample()

    def summary(self) -> dict[str, dict | None]:
        """Media, máximo y número de lecturas de cada magnitud; `None` en la que no se pudo medir."""
        return {
            kind: {"mean": round(sum(values) / len(values), 2), "max": max(values), "samples": len(values),
                   "unit": UNITS[kind], "covers": SENSORS[kind][3]} if values else None
            for kind, values in self.samples.items()
        }


def format_reading(kind: str, value: float | None) -> str:
    return "sin medir" if value is None else f"{value:.1f} {UNITS[kind]}"
