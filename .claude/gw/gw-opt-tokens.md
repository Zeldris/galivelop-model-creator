<!-- galivelop-workflow v0.11.0 -->
# gw-opt-tokens — notas del proyecto

Las lee la skill `gw-opt-tokens` antes de proponer nada, y se actualizan cuando la persona aprueba un cambio. El flujo
las crea una vez; desde entonces son del proyecto.

## Herramientas que ya ahorran

<!-- Una línea cada una, con cómo se corre. -->
- `python3 .claude/gw/scripts/recover.py --state` y `--search "<texto>"`: recuperar lo que se llevó una
  compactación.
- `gw-orchestrate-dealer`: el trabajo de más de un paso, repartido a subagentes de contexto limpio.

## Costes conocidos

<!-- Lo que se ha visto que cuesta mucho en este proyecto (archivos grandes leídos enteros, salidas largas...). -->
- Instalar el flujo y diseñar en la misma sesión (versión `0.0.0`): contexto medio de 120 k y dos compactaciones. Un
  `/clear` al cerrar cada tarea; tras una compactación el arranque ya son 80 k (41 k de resumen arrastrado).
- Arranque fijo de ~31 k por llamada con los conectores cargados (`claude-artifacts`, Claude Docs, `easel`,
  `claude-in-chrome`, docs de la plataforma): este repo no los usa; los desconecta la persona en el cliente (`/mcp`).
- Revisión de código: el encargo al revisor pide la línea de cada hallazgo como la da `grep -n`, no la de su copia; si no, el
  arreglo relee el archivo varias veces (en el cierre de `0.1.0`, `paths.py` 8 veces y `test_paths.py` 4).

## Ajustes en vigor

- Ventana de compactación automática: `CLAUDE_CODE_AUTO_COMPACT_WINDOW` en `.claude/settings.json` (200 k, corte en
  160 k). No se baja (persona, 2026-12-20): con el corte en 120 k quedarían 40 k de trabajo entre compactaciones.
- `commitRefs: true` (persona, 2026-12-20): cada commit lleva `Refs: <id>` y `metrics.py quality` reparte el gasto
  por tarea y por modelo.

## Referencias medidas

<!-- Cifras medidas con las que comparar: fecha, sesión, contexto medio, llamadas, total. -->
- 2026-12-20, versión `0.0.0` (S1, S7, D1, D2, D3 y fase 1 en una sesión, Fable 5.2): 98 llamadas, contexto medio de
  120 k (suelo 60 k, techo 157 k), 11,8 M de entrada y 169 k de salida, 24,92 USD; subagentes, 43 llamadas, 2,9 M,
  1,64 USD. Detalle: `docs/records/retro-2026-12-20-version-0.0.0.md`.
- 2026-12-21, cierre de `0.1.0` (revisión de código y arreglo; sonnet 5.5): 28 llamadas, contexto medio de 58 k (suelo 46 k,
  techo 71 k), 1,63 M de entrada y 10 k de salida; arranque fijo de ~20,5 k por llamada (35 %); subagente revisor, 5 llamadas
  y 185 k de entrada.
