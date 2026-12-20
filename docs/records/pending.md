# Pendiente

Lo que queda abierto; la bitácora solo apunta aquí. Se añade y se quita en este archivo.

## Pendiente

- **Leve (S7, 2026-12-20):** `doctor.py` avisa (`skill prefix`) de que `gvsd-inbox` y `gvsd-send` no llevan el prefijo
  `gvmc-`. Las instala `gvsd` y no son skills del proyecto: no se renombran. Es del flujo, no de este repo; si molesta,
  se avisa al repo `gw` con `gvsd notify`.
- **Leve (retro de `0.0.0`, 2026-12-20; para S2):** `ci-local.py --validate` no comprueba las claves ni las expresiones
  del workflow del CI porque falta `actionlint`: añadir `actionlint-py==1.7.12.*` a las dependencias de desarrollo del
  paquete `gvmc`.
- **Leve (revisión de `0.0.0`, 2026-12-20):** `.claude/gw/gw-media-content.md` dice en el canal «web» «sin enlaces a
  código (repos privados)», y este repo es público; decide la persona si la nota distingue públicos de privados.
