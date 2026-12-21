# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- **Leve (S7, 2026-12-20):** `doctor.py` avisa (`skill prefix`) de que `gvsd-inbox` y `gvsd-send` no llevan el prefijo
  `gvmc-`. Las instala `gvsd` y no son skills del proyecto: no se renombran. Es del flujo, no de este repo; si molesta,
  se avisa al repo `gw` con `gvsd notify`.
- **Leve (revisión de `0.0.0`, 2026-12-20):** `.claude/gw/gw-media-content.md` dice en el canal «web» «sin enlaces a
  código (repos privados)», y este repo es público; decide la persona si la nota distingue públicos de privados.
- **Leve (revisión de bloque 0.1.0, 2026-12-20):** `machine.py:19`: el `timeout` de `subprocess.run` mata solo al hijo directo; usar `Popen(start_new_session=True)` y `os.killpg`. `registry.py`: `_is_number` acepta NaN e Infinity (`math.isfinite` en `value`, `duration_s` y `loss_curve`). `paths.py:118`: un `XDG_DATA_HOME` relativo debe ignorarse, no fallar. `contract.py`: `callable()` admite una clase en vez de una instancia, y `validate_case` no comprueba que el tipo pasara por `admit`. `inv11.py`: solo ve imports estáticos (decirlo en INV-11). `inv1.py` mide el tamaño del árbol de trabajo, no del índice. `machine.py:72`: `parse_engine_version` toma el primer `N.N` de la salida; comprobar en la Deck con llama-server real. `docs/handoff.md` y `REVIEW.md:5` copian el check sin el paso de unittest ni `PATH=`.
- **Leve (revisión de `0.1.0` antes de `main`, 2026-12-21):** `registry.py`: `FINGERPRINT` acepta `"sha256:<hex>\n"` (`fullmatch`); `list_runs` solo lee `*/run.json` (no valida `measure-*.json` ni que `id` coincida con la carpeta). `contract.py`: `validate_case` lanza `TypeError` con un `type_name` no hashable. `cli.py`: `runs --check F --json` ignora `--json`; imports desordenados. `machine.py:inspect()` no trata `OSError` al leer `/proc` fuera de Linux. `inv1.py`: `FORBIDDEN_DIRS` solo mira el primer nivel y `repo_root()` falla con `gvmc` instalado no editable.
- **Leve (revisión de A1, 2026-12-21):** `tests/test_tokenizer.py:89` dice comprobar ids desde 0xD800 pero solo llama a `decode`: usar `[(0, 0)] * (0xD800 - 256) + [(97, 98)]` y afirmar `encode(b"ab") == [0xD800]`. `gvmc.types.tiny.measure` no tiene prueba de humo de `main()`. En `docs/aula/a1-tokenizador.md`, «un tokenizador que no ha visto código gastaría ahí tokens de más» no está medido.
- **Leve (revisión de A2, 2026-12-21):** `pyproject.toml`: las versiones de `torch` y `numpy` y el índice `pytorch-cpu` no dicen fecha ni fuente. DEC-15 (`docs/ddd.md`) y `layers.py` afirman que el mismo código corre en GPU y que la semilla da los mismos pesos en cualquier dispositivo: no probado en GPU; lo comprueba E1 en una máquina con GPU.
