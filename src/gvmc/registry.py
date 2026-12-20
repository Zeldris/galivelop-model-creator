"""Registro de ejecuciones y medidas: el esquema que hace cumplir INV-5 (rehacer una ejecución) e INV-8 (toda cifra con su medida).

Cada ejecución vive en `<datos>/runs/<id>/run.json` y cada medida en `<datos>/runs/<id>/measure-*.json`; nada de esto entra en git.
"""
import json
import re
from datetime import datetime
from pathlib import Path

FINGERPRINT = re.compile(r"^sha256:[0-9a-f]{64}$")
RUN_STATUSES = ("ok", "failed")

# campo -> descripción del tipo esperado, solo para los mensajes
RUN_REQUIRED = ("id", "recipe", "dataset", "base", "seed", "versions", "machine", "started", "duration_s", "status")
MEASURE_REQUIRED = ("metric", "value", "unit", "machine", "date", "command", "repetitions")


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_date(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.fromisoformat(value)
    except ValueError:
        return False
    return True


def _nonempty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_run(record: object) -> list[str]:
    """Problemas del registro de una ejecución (INV-5); lista vacía si se puede rehacer."""
    if not isinstance(record, dict):
        return ["el registro de ejecución tiene que ser un objeto JSON"]
    errors = [f"falta el campo {name!r}" for name in RUN_REQUIRED if name not in record]
    for name in ("recipe", "dataset", "base"):
        if name in record and not (isinstance(record[name], str) and FINGERPRINT.match(record[name])):
            errors.append(f"{name!r} tiene que ser una huella «sha256:<64 hex>»")
    if "id" in record and not _nonempty_str(record["id"]):
        errors.append("'id' tiene que ser un texto no vacío")
    if "seed" in record and not _is_int(record["seed"]):
        errors.append("'seed' tiene que ser un entero")
    versions = record.get("versions")
    if "versions" in record and not (
        isinstance(versions, dict) and versions and all(_nonempty_str(k) and _nonempty_str(v) for k, v in versions.items())
    ):
        errors.append("'versions' tiene que ser un objeto no vacío de nombre -> versión")
    if "machine" in record and not _nonempty_str(record["machine"]):
        errors.append("'machine' tiene que ser un texto no vacío")
    if "started" in record and not _is_date(record["started"]):
        errors.append("'started' tiene que ser una fecha ISO 8601")
    if "duration_s" in record and not (_is_number(record["duration_s"]) and record["duration_s"] >= 0):
        errors.append("'duration_s' tiene que ser un número >= 0")
    status = record.get("status")
    if "status" in record and status not in RUN_STATUSES:
        errors.append(f"'status' tiene que ser uno de {', '.join(RUN_STATUSES)}")
    if status == "ok":
        adapter = record.get("adapter")
        if not (isinstance(adapter, str) and FINGERPRINT.match(adapter)):
            errors.append("una ejecución 'ok' deja un 'adapter' con su huella «sha256:<64 hex>»")
    if status == "failed" and not _nonempty_str(record.get("failure")):
        errors.append("una ejecución 'failed' dice en 'failure' qué falló")
    if "loss_curve" in record:
        curve = record["loss_curve"]
        if not (isinstance(curve, list) and all(_is_number(x) for x in curve)):
            errors.append("'loss_curve' tiene que ser una lista de números")
    return errors


def validate_measure(record: object) -> list[str]:
    """Problemas de una medida (INV-8): máquina, fecha, orden y repeticiones o no es una cifra publicable."""
    if not isinstance(record, dict):
        return ["la medida tiene que ser un objeto JSON"]
    errors = [f"falta el campo {name!r}" for name in MEASURE_REQUIRED if name not in record]
    if "value" in record and not _is_number(record["value"]):
        errors.append("'value' tiene que ser un número")
    for name in ("metric", "unit", "machine", "command"):
        if name in record and not _nonempty_str(record[name]):
            errors.append(f"{name!r} tiene que ser un texto no vacío")
    if "date" in record and not _is_date(record["date"]):
        errors.append("'date' tiene que ser una fecha ISO 8601")
    if "repetitions" in record and not (_is_int(record["repetitions"]) and record["repetitions"] >= 1):
        errors.append("'repetitions' tiene que ser un entero >= 1")
    return errors


def validate_file(path: Path) -> tuple[str, list[str]]:
    """Valida un JSON suelto: su `kind` (`run` o `measure`) dice qué esquema le toca."""
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return "?", [f"no se puede leer {path}: {exc}"]
    kind = record.get("kind") if isinstance(record, dict) else None
    body = {k: v for k, v in record.items() if k != "kind"} if isinstance(record, dict) else record
    if kind == "run":
        return kind, validate_run(body)
    if kind == "measure":
        return kind, validate_measure(body)
    return "?", ["falta 'kind': tiene que ser 'run' o 'measure'"]


def list_runs(runs_dir: Path) -> list[dict]:
    """Las ejecuciones de la carpeta de datos, cada una con sus problemas (vacíos si el registro vale)."""
    out = []
    if not runs_dir.is_dir():
        return out
    for run_file in sorted(runs_dir.glob("*/run.json")):
        kind, errors = validate_file(run_file)
        try:
            record = json.loads(run_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            record = {}
        if not isinstance(record, dict):
            record = {}
        if kind != "run" and not errors:
            errors = ["no es un registro de ejecución"]
        out.append({"dir": run_file.parent.name, "record": record, "errors": errors})
    return out
