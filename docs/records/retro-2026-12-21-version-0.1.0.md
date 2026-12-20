# Retro de la versión 0.1.0 «Esqueleto de la mesa» (2026-12-21)

**Estado:** decidida por la persona el 2026-12-21, que sigue todas las recomendaciones. Aprobadas: P1 (aplicada: fila `S8`
en `0.2.0`), P2 (práctica de cada sesión, sin archivos), P3 y P4 (para el flujo). Aplicadas T2, T3 y T4 de `gw-opt-tokens`.
Rechazada: acortar `docs/branches.md`; se lee por tramos con `sed -n`.

Cubre S2 a S6 y T1, y la fase 1 de `version/0.1.0` → `main` (revisión sin graves; un medio arreglado en el PR #11).
Fuentes: el cierre de la versión (28 llamadas y un subagente revisor), [`pending.md`](pending.md) y `task.py deviations`
(vacío). Las propuestas van por gravedad.

## Proyecto

- **P1. Barrido de leves en `contract.py`** (tarea `S8`, para `0.2.0`; el bloque cambió T1 y este script tiene tres
  leves abiertos). Limpia: `callable()` admite una clase en vez de una instancia; `validate_case` no comprueba que el
  tipo pasara por `admit` y lanza `TypeError` con un `type_name` no hashable. Los otros scripts tienen cada uno tres o
  menos y no entran: `registry.py` (`FINGERPRINT`, `list_runs`, NaN) y `machine.py` (`timeout`, `OSError`,
  `parse_engine_version`). Riesgo: ninguno; son pequeños y con test.
- **P2. La bitácora iba un paso por detrás** (decía «fusionar el PR de T1» cuando ya estaba fusionado, y costó una
  llamada fallida de `gh pr create`). Remedio en el proyecto: en la regla 8 de `docs/branches.md`, el último commit de la
  rama escribe el siguiente paso «tras fusionar», y T1 lo hizo a medias. Propuesta: nada nuevo; basta que la sesión
  compruebe `gh pr list --head <rama> --state all` antes de actuar sobre «fusionar el PR».

## Para Galivelop-workflow

- **P3. `recover.py --state` debería avisar si el PR de la rama ya está fusionado** (línea «PR: #10 fusionado»), para
  que el relevo no actúe sobre un siguiente paso viejo. Es el remedio de fondo de P2.
- **P4. El rechazo de `commit-msg` llega en dos tandas** (primero `Findings:` fuera del bloque, luego falta `Refs:`),
  y cada una costó un commit fallido y un push. Propuesta: que el gancho diga todo lo que falta en un solo mensaje.

## Gasto (de `gw-opt-tokens`, ya aplicadas)

- **T2.** `docs/records/pending.md` y las notas: el encargo al revisor pide la línea según `grep -n`; en el cierre,
  `paths.py` se leyó 8 veces y `test_paths.py` 4.
- **T3.** `AGENTS.md`: `version/*` solo admite PR; se parte de `origin/version/X.Y.Z`, sin `checkout` de ella.
- **T4.** Referencia medida nueva en `.claude/gw/gw-opt-tokens.md`. Propuesta T1, aplazada a la persona: acortar
  `docs/branches.md` (22 k arrastrados en 2 lecturas).
