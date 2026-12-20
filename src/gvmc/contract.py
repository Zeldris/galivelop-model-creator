"""Contrato de tipo de modelo y de caso (docs/ddd.md §4.2); hace cumplir INV-12.

Un tipo se enchufa a la mesa con cuatro piezas: fuente de datos, verificador, entrenador y servidor. Sin verificador no
hay línea base ni veredicto, así que `admit` se niega. Un caso es un modelo concreto para un consumidor. Este módulo es
núcleo: no importa de `gvmc.types` ni de `gvmc.cases` (INV-11, `gvmc.inv11`).
"""
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol


class DataSource(Protocol):
    def examples(self) -> Iterable[Mapping[str, Any]]:
        """Ejemplos con su entrada, salida esperada y procedencia."""


class Verifier(Protocol):
    def verify(self, task: Mapping[str, Any], output: str) -> bool:
        """Dice si una salida resuelve la tarea."""


class Trainer(Protocol):
    def train(self, recipe: Mapping[str, Any], dataset: Path, out: Path) -> Mapping[str, Any]:
        """Cambia los pesos y devuelve el registro de la ejecución (`gvmc.registry`)."""


class Server(Protocol):
    def serve_command(self, package: Path) -> list[str]:
        """Orden que sirve el paquete en la máquina objetivo."""


# pieza -> método que el contrato exige; verifier va primero porque es lo que INV-12 pide.
PIECES: dict[str, tuple[str, str]] = {
    "verifier": ("verificador", "verify"),
    "data_source": ("fuente de datos", "examples"),
    "trainer": ("entrenador", "train"),
    "server": ("servidor", "serve_command"),
}


@dataclass(frozen=True)
class ModelType:
    name: str
    data_source: DataSource | None = None
    verifier: Verifier | None = None
    trainer: Trainer | None = None
    server: Server | None = None


@dataclass(frozen=True)
class Case:
    consumer: str
    name: str
    type_name: str
    baseline: str
    acceptance: str


def _nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_type(model_type: ModelType) -> list[str]:
    errors = []
    if not _nonempty(model_type.name):
        errors.append("nombre: obligatorio")
    for attr, (label, method) in PIECES.items():
        piece = getattr(model_type, attr)
        if piece is None:
            errors.append(
                f"{label}: obligatorio" + (" (INV-12: sin verificador no hay línea base ni veredicto)" if attr == "verifier" else "")
            )
        elif not callable(getattr(piece, method, None)):
            errors.append(f"{label}: le falta el método {method}()")
    return errors


def admit(model_type: ModelType) -> ModelType:
    """Deja entrar un tipo en la mesa; se niega con `ValueError` si incumple el contrato."""
    errors = validate_type(model_type)
    if errors:
        raise ValueError(f"tipo {model_type.name!r} rechazado: " + "; ".join(errors))
    return model_type


def validate_case(case: Case, types: Mapping[str, ModelType]) -> list[str]:
    errors = []
    for attr in ("consumer", "name", "baseline", "acceptance"):
        if not _nonempty(getattr(case, attr)):
            errors.append(f"{attr}: obligatorio")
    if case.type_name not in types:
        errors.append(f"tipo {case.type_name!r}: no está admitido")
    return errors
