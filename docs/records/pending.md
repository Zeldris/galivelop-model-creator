# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- **Leve (S7, 2026-12-20):** `doctor.py` avisa (`skill prefix`) de que `gvsd-inbox` y `gvsd-send` no llevan el prefijo
  `gvmc-`. Las instala `gvsd` y no son skills del proyecto: no se renombran. Es del flujo, no de este repo; si molesta,
  se avisa al repo `gw` con `gvsd notify`.
- **Leve (revisión de `0.0.0`, 2026-12-20):** `.claude/gw/gw-media-content.md` dice en el canal «web» «sin enlaces a
  código (repos privados)», y este repo es público; decide la persona si la nota distingue públicos de privados.
- **Leve (revisión de bloque 0.1.0, 2026-12-20):** `machine.py:19`: el `timeout` de `subprocess.run` mata solo al hijo directo; usar `Popen(start_new_session=True)` y `os.killpg`. `registry.py`: `_is_number` acepta NaN e Infinity (`math.isfinite` en `value`, `duration_s` y `loss_curve`). `paths.py:118`: un `XDG_DATA_HOME` relativo debe ignorarse, no fallar. `contract.py`: `callable()` admite una clase en vez de una instancia, y `validate_case` no comprueba que el tipo pasara por `admit`. `inv11.py`: solo ve imports estáticos (decirlo en INV-11). `inv1.py` mide el tamaño del árbol de trabajo, no del índice. `machine.py:72`: `parse_engine_version` toma el primer `N.N` de la salida; comprobar en la Deck con llama-server real. `docs/handoff.md` y `REVIEW.md:5` copian el check sin el paso de unittest ni `PATH=`.
