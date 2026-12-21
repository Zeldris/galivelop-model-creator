"""Entrena el transformer diminuto en la CPU (tarea A3). Uso: `python -m gvmc.types.tiny.train [--steps N] …`.

Datos: fuentes de la biblioteca estándar de Python (licencia PSF), nunca el código de este repo (Q-1 abierta),
separadas por archivo en entrenamiento y no vistas. El tokenizador es el BPE de A1 con un vocabulario pequeño.

Deja en la carpeta de datos (nunca en el repo, INV-1): `runs/<id>/recipe.json`, `run.json` (INV-5), una
`measure-*.json` por cifra (INV-8) y `weights/<id>.pt`. En el registro, `base` es la huella de los pesos iniciales
(se entrena desde cero) y `adapter` la del archivo de pesos entrenados.

Con la misma semilla, los mismos hilos y las mismas versiones, en la misma máquina sale la misma curva.
"""
import argparse
import contextlib
import hashlib
import json
import math
import platform
import shlex
import shutil
import signal
import sys
import sysconfig
import time
from collections.abc import Sequence
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import torch

from gvmc import __version__, machine, paths, registry
from gvmc.types.tiny import sensors
from gvmc.types.tiny.model import GPTConfig, TinyGPT
from gvmc.types.tiny.optim import AdamW, clip_grad_norm, lr_at
from gvmc.types.tiny.tokenizer import Tokenizer

TRAIN_FILES = (
    "argparse.py", "ast.py", "calendar.py", "configparser.py", "csv.py", "dataclasses.py", "difflib.py", "enum.py",
    "functools.py", "gettext.py", "glob.py", "inspect.py", "pickle.py", "pprint.py", "random.py", "optparse.py",
    "subprocess.py", "tarfile.py", "tokenize.py", "typing.py",
)
HELD_OUT_FILES = ("fractions.py", "heapq.py", "shlex.py", "shutil.py", "statistics.py", "textwrap.py")
PROMPT = b"def "
DTYPE = torch.float32


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m gvmc.types.tiny.train", description=__doc__.splitlines()[0])
    add = parser.add_argument
    add("--steps", type=int, default=1500, help="pasos de entrenamiento (%(default)s)")
    add("--seed", type=int, default=0, help="semilla de los pesos y de los lotes (%(default)s)")
    add("--out", metavar="CARPETA", help="carpeta de datos; por defecto, la de `gvmc paths`")
    add("--threads", type=int, default=4, help="hilos de CPU; 4 son los núcleos físicos de la Deck (%(default)s)")
    add("--batch", type=int, default=32, help="secuencias por lote (%(default)s)")
    add("--context", type=int, default=128, help="tokens por secuencia (%(default)s)")
    add("--n-embd", type=int, default=128, help="ancho (%(default)s)")
    add("--n-head", type=int, default=4, help="cabezas (%(default)s)")
    add("--n-layer", type=int, default=4, help="bloques (%(default)s)")
    add("--vocab-size", type=int, default=512, help="vocabulario del BPE (%(default)s)")
    add("--bpe-bytes", type=int, default=200_000, help="bytes con los que aprende el BPE (%(default)s)")
    add("--lr", type=float, default=3e-3, help="ritmo de aprendizaje máximo (%(default)s)")
    add("--warmup", type=int, default=100, help="pasos de subida del ritmo (%(default)s)")
    add("--clip", type=float, default=1.0, help="norma máxima del gradiente (%(default)s)")
    add("--weight-decay", type=float, default=0.1, help="decaimiento de pesos (%(default)s)")
    add("--eval-every", type=int, help="pasos entre puntos de la curva; por defecto, 20 puntos")
    add("--eval-batches", type=int, default=8, help="lotes no vistos con los que se mide (%(default)s)")
    add("--sample-tokens", type=int, default=80, help="tokens de la muestra final (%(default)s)")
    return parser


def read_files(root: Path, names: Sequence[str]) -> list[bytes]:
    return [(root / name).read_bytes() for name in names]


def fingerprint(*chunks: bytes) -> str:
    """Huella de una lista de trozos; el largo de cada uno entra para que `ab`+`c` no valga lo mismo que `a`+`bc`."""
    digest = hashlib.sha256()
    for chunk in chunks:
        digest.update(len(chunk).to_bytes(8, "big"))
        digest.update(chunk)
    return f"sha256:{digest.hexdigest()}"


def weights_fingerprint(model: TinyGPT) -> str:
    chunks = []
    for name, param, _ in model.named_params():
        chunks += [name.encode(), bytes(param.flatten().view(torch.uint8).tolist())]
    return fingerprint(*chunks)


def bpe_sample(files: list[bytes], limit: int) -> bytes:
    """El principio de cada archivo, a partes iguales: aprender el BPE con todo tardaría mucho más."""
    share = max(1, limit // len(files))
    return b"".join(data[:share] for data in files)


def batch_at(data: torch.Tensor, batch: int, context: int, generator: torch.Generator):
    """Trozos al azar de `data` y, desplazados un token, lo que sigue a cada posición."""
    starts = torch.randint(len(data) - context, (batch,), generator=generator)
    index = starts[:, None] + torch.arange(context)
    return data[index], data[index + 1]


def held_out_loss(model: TinyGPT, batches: list) -> float:
    total = 0.0
    for ids, targets in batches:
        logits, _ = model.forward(ids)
        total += model.cross_entropy.forward(logits, targets)[0].item()
    return total / len(batches)


def greedy(model: TinyGPT, tokenizer: Tokenizer, prompt: bytes, count: int) -> bytes:
    """Sigue `prompt` eligiendo siempre el token más probable."""
    ids = tokenizer.encode(prompt)
    for _ in range(count):
        logits, _ = model.forward(torch.tensor(ids[-model.config.context:]))
        ids.append(int(logits[-1].argmax()))
    return tokenizer.decode(ids)


def _write_json(path: Path, record: dict) -> None:
    path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _checked(errors: list[str]) -> None:
    if errors:
        raise ValueError("registro inválido: " + "; ".join(errors))


class Terminated(BaseException):
    """SIGTERM (`timeout`, `kill`) o SIGHUP (se cierra la terminal)."""


@contextlib.contextmanager
def signals_as_exceptions():
    """SIGTERM y SIGHUP, que matarían el proceso sin pasar por `except` ni `finally`, lanzan `Terminated`.

    Una señal ya ignorada (`nohup`) se sigue ignorando.
    """
    previous = {}

    def terminate(number, frame):
        for caught in previous:  # una segunda señal no corta el registro de la primera
            signal.signal(caught, signal.SIG_IGN)
        raise Terminated(signal.Signals(number).name)

    try:
        for number in (signal.SIGTERM, signal.SIGHUP):
            if signal.getsignal(number) != signal.SIG_IGN:
                previous[number] = signal.signal(number, terminate)
        yield
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)


def write_run(run_dir: Path, record: dict) -> None:
    _checked(registry.validate_run(record))
    _write_json(run_dir / "run.json", {"kind": "run", **record})


def write_measure(run_dir: Path, name: str, record: dict) -> None:
    _checked(registry.validate_measure(record))
    _write_json(run_dir / f"measure-{name}.json", {"kind": "measure", **record})


def train(args: argparse.Namespace, run_dir: Path, weights: Path, record: dict, sampler: sensors.Sampler) -> dict:
    """Entrena, completa `record` y devuelve las cifras que se guardan como medidas: nombre -> (valor, unidad, extra)."""
    stdlib = Path(sysconfig.get_paths()["stdlib"])
    train_files, held_files = read_files(stdlib, TRAIN_FILES), read_files(stdlib, HELD_OUT_FILES)
    record["dataset"] = fingerprint(
        *(part for name, data in zip(TRAIN_FILES, train_files) for part in (b"train:" + name.encode(), data)),
        *(part for name, data in zip(HELD_OUT_FILES, held_files) for part in (b"held:" + name.encode(), data)),
    )
    tokenizer = Tokenizer.train(bpe_sample(train_files, args.bpe_bytes), args.vocab_size)
    data = torch.tensor(tokenizer.encode(b"".join(train_files)))
    held = torch.tensor(tokenizer.encode(b"".join(held_files)))
    print(f"datos: {len(data)} tokens de {len(TRAIN_FILES)} archivos; "
          f"no vistos, {len(held)} de {len(HELD_OUT_FILES)}", flush=True)

    config = GPTConfig(tokenizer.vocab_size, args.context, args.n_embd, args.n_head, args.n_layer)
    model = TinyGPT(config, seed=args.seed, device="cpu", dtype=DTYPE)
    record["base"] = weights_fingerprint(model)
    params = list(model.named_params())
    count = sum(param.numel() for _, param, _ in params)
    print(f"modelo: {count} parámetros, vocabulario {tokenizer.vocab_size}, contexto {args.context}", flush=True)
    optimizer = AdamW(params, lr=args.lr, weight_decay=args.weight_decay)
    batches = torch.Generator().manual_seed(args.seed + 1)
    held_generator = torch.Generator().manual_seed(args.seed + 2)  # los mismos lotes en cada punto de la curva
    held_batches = [batch_at(held, args.batch, args.context, held_generator) for _ in range(args.eval_batches)]
    every = args.eval_every or max(1, args.steps // 20)

    curve = [{"step": 0, "train": None, "held_out": held_out_loss(model, held_batches)}]
    record["curve"] = curve
    print(f"paso {0:6d} | no vistos {curve[0]['held_out']:.3f}", flush=True)
    losses, stepping = [], 0.0
    started = time.perf_counter()
    for step in range(args.steps):
        begin = time.perf_counter()
        ids, targets = batch_at(data, args.batch, args.context, batches)
        model.zero_grad()
        loss = model.loss_and_backward(ids, targets).item()
        if not math.isfinite(loss):
            raise ArithmeticError(f"la pérdida dejó de ser un número en el paso {step + 1}: {loss}")
        clip_grad_norm(params, args.clip)
        optimizer.step(lr_at(step, args.steps, args.lr, args.warmup))
        stepping += time.perf_counter() - begin
        losses.append(loss)
        if (step + 1) % every == 0 or step + 1 == args.steps:
            point = {"step": step + 1, "train": sum(losses) / len(losses), "held_out": held_out_loss(model, held_batches),
                     "elapsed_s": round(time.perf_counter() - started, 2), **sampler.last}
            losses = []
            if not math.isfinite(point["held_out"]):
                raise ArithmeticError(f"la pérdida no vista dejó de ser un número en el paso {step + 1}")
            curve.append(point)
            record["loss_curve"] = [p["train"] for p in curve[1:]]
            print(f"paso {step + 1:6d} | entrenamiento {point['train']:.3f} | no vistos {point['held_out']:.3f} | "
                  f"{point['elapsed_s']:.0f} s | {sensors.format_reading('temperature', point['temperature'])} | "
                  f"{sensors.format_reading('power', point['power'])}", flush=True)

    torch.save({"config": asdict(config), "merges": tokenizer.merges,
                "params": {name: param.clone() for name, param, _ in params}}, weights)
    record["adapter"] = fingerprint(weights.read_bytes())
    sample = greedy(model, tokenizer, PROMPT, args.sample_tokens).decode("utf-8", errors="replace")
    record["sample"] = sample
    print(f"\nmuestra (voraz, desde {PROMPT.decode()!r}):\n{sample}\n")
    return {
        "step-time": (stepping / args.steps, "s/paso", {}),
        "train-loss": (curve[-1]["train"], "nats/token", {}),
        "held-out-loss": (curve[-1]["held_out"], "nats/token", {}),
    }


def main(argv: Sequence[str] | None = None, *, hwmon: Path = sensors.HWMON) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.steps < 1 or args.eval_batches < 1 or args.threads < 1:
        parser.error("--steps, --eval-batches y --threads tienen que ser al menos 1")
    try:
        root = paths.data_root({paths.ENV_VAR: str(Path(args.out).expanduser().resolve())} if args.out else None)
    except ValueError as exc:
        print(f"gvmc: {exc}", file=sys.stderr)
        return 2
    paths.create(root)

    started = datetime.now()
    run_id = f"tiny-{started:%Y%m%dT%H%M%S%f}-s{args.seed}"
    run_dir = root / "runs" / run_id
    command = shlex.join(["python", "-m", "gvmc.types.tiny.train", *argv])
    recipe = {key: value for key, value in vars(args).items() if key != "out"}
    recipe.update(train_files=TRAIN_FILES, held_out_files=HELD_OUT_FILES, device="cpu", dtype=str(DTYPE))
    cpu = machine.parse_cpu_model(Path("/proc/cpuinfo").read_text()) if Path("/proc/cpuinfo").exists() else ""
    record = {
        "id": run_id,
        "seed": args.seed,
        "versions": {"python": platform.python_version(), "torch": torch.__version__, "gvmc": __version__},
        "machine": f"{cpu or platform.machine()} ({args.threads} hilos)",
        "started": started.isoformat(timespec="seconds"),
        "command": command,
    }

    threads = torch.get_num_threads()
    clock = time.perf_counter()
    sampler = sensors.Sampler(hwmon)
    figures, failure = {}, None
    with signals_as_exceptions():
        run_dir.mkdir()
        try:
            _write_json(run_dir / "recipe.json", recipe)
            record["recipe"] = fingerprint((run_dir / "recipe.json").read_bytes())
            torch.set_num_threads(args.threads)
            with sampler:
                figures = train(args, run_dir, root / "weights" / f"{run_id}.pt", record, sampler)
        except BaseException as exc:  # una ejecución cortada o rota también queda registrada
            failure = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            torch.set_num_threads(threads)
            record["duration_s"] = round(time.perf_counter() - clock, 2)
            record["sensors"] = sampler.summary()
            record["status"] = "failed" if failure else "ok"
            if failure:
                record["failure"] = failure
            # Sin la huella de los datos o del modelo el registro no sería válido y `gvmc runs` no vería la carpeta:
            # una ejecución rota antes de tenerlas no deja nada. SIGKILL o un corte de luz no pasan por aquí.
            if "base" in record:
                write_run(run_dir, record)
            else:
                shutil.rmtree(run_dir)

    figures["wall-time"] = (record["duration_s"], "s", {})
    for kind, stats in record["sensors"].items():
        if stats is None:
            print(f"{kind}: sin medir")
            continue
        extra = {"samples": stats["samples"], "covers": stats["covers"]}
        figures[f"{kind}-mean"] = (stats["mean"], stats["unit"], extra)
        figures[f"{kind}-max"] = (stats["max"], stats["unit"], extra)
        print(f"{kind}: media {stats['mean']} {stats['unit']}, máximo {stats['max']} {stats['unit']} "
              f"({stats['samples']} lecturas; {stats['covers']})")
    for name, (value, unit, extra) in figures.items():
        write_measure(run_dir, name, {
            "metric": name, "value": value, "unit": unit, "machine": record["machine"],
            "date": record["started"], "command": command, "repetitions": 1, **extra,
        })
    print(f"tiempo: {record['duration_s']:.0f} s; {figures['step-time'][0]:.3f} s/paso")
    print(f"registro: {run_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
