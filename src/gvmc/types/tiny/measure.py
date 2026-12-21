"""Medida de la lección A1: cuántos bytes cubre un token. Uso: `python -m gvmc.types.tiny.measure`.

Aprende con fuentes de la biblioteca estándar de Python (licencia PSF), nunca con el código de este repo (Q-1 abierta),
y mide sobre otras fuentes de la biblioteca que no ha visto. Los documentos en español de este repo solo se miden.
Las cifras dependen de la versión de Python, porque sus fuentes cambian: por eso se imprimen versión, archivos y bytes.
"""
import platform
import sysconfig
import time
from pathlib import Path

from gvmc.types.tiny.tokenizer import Tokenizer

TRAIN_FILES = ("argparse.py", "ast.py", "calendar.py", "configparser.py", "csv.py")
HELD_OUT_FILES = ("fractions.py", "heapq.py", "shlex.py", "shutil.py", "statistics.py", "textwrap.py")
PROSE_FILES = ("docs/branches.md", "docs/ddd.md")
VOCAB_SIZES = (256, 512, 1024, 2048)
SAMPLES = ("    def __init__(self):\n", "La atención mira atrás.")

REPO = Path(__file__).resolve().parents[4]


def _read(root: Path, names: tuple[str, ...]) -> bytes:
    return b"".join((root / name).read_bytes() for name in names)


def main() -> None:
    stdlib = Path(sysconfig.get_paths()["stdlib"])
    train = _read(stdlib, TRAIN_FILES)
    code = _read(stdlib, HELD_OUT_FILES)
    prose = _read(REPO, PROSE_FILES)
    print(f"Python {platform.python_version()}")
    for label, names, data in (("entrenamiento", TRAIN_FILES, train), ("código no visto", HELD_OUT_FILES, code),
                               ("prosa en español", PROSE_FILES, prose)):
        print(f"{label}: {len(data)} bytes: {' '.join(names)}")

    # Se entrena una sola vez, con el mayor: las primeras n fusiones son justo las de un entrenamiento de 256 + n.
    start = time.perf_counter()
    largest = Tokenizer.train(train, max(VOCAB_SIZES))
    print(f"\nentrenar hasta {largest.vocab_size} tokens: {time.perf_counter() - start:.1f} s")

    print("\nvocabulario | bytes/token código | bytes/token prosa")
    for size in VOCAB_SIZES:
        tokenizer = Tokenizer(largest.merges[:size - 256])
        ratios = []
        for data in (code, prose):
            ids = tokenizer.encode(data)
            if tokenizer.decode(ids) != data:
                raise AssertionError(f"la ida y vuelta pierde datos con vocabulario {size}")
            ratios.append(len(data) / len(ids))
        print(f"{tokenizer.vocab_size:11} | {ratios[0]:18.2f} | {ratios[1]:17.2f}")

    print(f"\ntrozos con el vocabulario de {tokenizer.vocab_size}:")
    for sample in SAMPLES:
        ids = tokenizer.encode(sample.encode())
        pieces = " ".join(repr(tokenizer.token_bytes(i)) for i in ids)
        print(f"{sample!r}: {len(sample.encode())} bytes, {len(ids)} tokens: {pieces}")


if __name__ == "__main__":
    main()
