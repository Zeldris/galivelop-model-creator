"""Inventario de la máquina: CPU, memoria, GPU por Vulkan y motores instalados con su versión."""
import os
import re
import shutil
import subprocess
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path

ENGINES = {  # motor -> (ejecutable, argumentos que imprimen la versión)
    "ollama": ("ollama", ["--version"]),
    "llama-server": ("llama-server", ["--version"]),
    "llama-cli": ("llama-cli", ["--version"]),
}

Run = Callable[[list[str]], str]


def _run(cmd: list[str]) -> str:
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    return done.stdout + done.stderr


@dataclass
class Gpu:
    name: str
    kind: str
    driver: str
    api: str


@dataclass
class Machine:
    cpu_model: str
    cpu_threads: int
    mem_total_gib: float
    mem_available_gib: float
    gpus: list[Gpu] = field(default_factory=list)
    vulkan: str = "no disponible"  # versión de la instancia, o el motivo de que falte
    engines: dict[str, str] = field(default_factory=dict)  # motor -> versión; «no instalado» si falta

    def as_dict(self) -> dict:
        return asdict(self)


def parse_cpu_model(cpuinfo: str) -> str:
    match = re.search(r"^model name\s*:\s*(.+)$", cpuinfo, re.M)
    return match.group(1).strip() if match else "desconocida"


def parse_meminfo(meminfo: str) -> tuple[float, float]:
    """(total, disponible) en GiB."""
    def kib(key: str) -> int:
        match = re.search(rf"^{key}:\s+(\d+) kB", meminfo, re.M)
        return int(match.group(1)) if match else 0
    return round(kib("MemTotal") / 1048576, 1), round(kib("MemAvailable") / 1048576, 1)


def parse_vulkan(summary: str) -> tuple[str, list[Gpu]]:
    """Versión de la instancia y GPUs de la salida de `vulkaninfo --summary`."""
    instance = re.search(r"Vulkan Instance Version:\s*(\S+)", summary)
    gpus = []
    for block in re.split(r"^GPU\d+:\s*$", summary, flags=re.M)[1:]:
        def get(key: str) -> str:
            match = re.search(rf"^\s*{key}\s*=\s*(.+)$", block, re.M)
            return match.group(1).strip() if match else "?"
        kind = get("deviceType").removeprefix("PHYSICAL_DEVICE_TYPE_").lower()
        gpus.append(Gpu(get("deviceName"), kind, f"{get('driverName')} {get('driverInfo')}", get("apiVersion")))
    return (instance.group(1) if instance else "desconocida"), gpus


def parse_engine_version(output: str) -> str:
    match = re.search(r"\d+\.\d+(?:\.\d+)?(?:[-+\w.]*)?|version:?\s*\d+\S*", output)
    return match.group(0) if match else "versión no reconocida"


def inspect(run: Run = _run, which: Callable[[str], str | None] = shutil.which, proc: Path = Path("/proc")) -> Machine:
    mem_total, mem_available = parse_meminfo((proc / "meminfo").read_text())
    machine = Machine(
        cpu_model=parse_cpu_model((proc / "cpuinfo").read_text()),
        cpu_threads=os.cpu_count() or 0,
        mem_total_gib=mem_total,
        mem_available_gib=mem_available,
    )
    if which("vulkaninfo"):
        try:
            machine.vulkan, machine.gpus = parse_vulkan(run(["vulkaninfo", "--summary"]))
        except (OSError, subprocess.SubprocessError) as exc:
            machine.vulkan = f"vulkaninfo falló: {exc}"
    else:
        machine.vulkan = "vulkaninfo no instalado"
    for name, (exe, args) in ENGINES.items():
        if not which(exe):
            machine.engines[name] = "no instalado"
            continue
        try:
            machine.engines[name] = parse_engine_version(run([exe, *args]))
        except (OSError, subprocess.SubprocessError) as exc:
            machine.engines[name] = f"falló: {exc}"
    return machine
