<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/cierre-0.0.0` (desde `version/0.0.0`, 2026-12-20), con PR a `version/0.0.0`: lleva la retro, la bitácora y la marca de revisión del cierre. **Flujo de ramas** (persona, 2026-12-20): rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). Presupuesto de compactaciones: 0 (cierre de versión, sin código). |
| **Fase / tarea** | Versión `0.0.0` «Diseño», **todas sus tareas hechas** (S1, S7, D1, D2, D3) y sus PR #1 y #2 **fusionados en `version/0.0.0`** con el CI en verde (2026-12-20). Publicándola: `version/0.0.0` → `main`, **fase 2 presentada a la persona y sin decidir**. Preguntas abiertas: Q-1, Q-2, Q-4, Q-5, Q-7 y Q-9 ([`questions.md`](questions.md)); ninguna bloquea `0.1.0` ni `0.2.0`. |
| **Último punto estable** | El commit «D3» en `claude/d1-ddd`: [`ddd.md`](ddd.md) aprobado (**el producto es la mesa**; primer caso = familia de modelos por rol para `gvc`; INV-1 a INV-12; DEC-1 a DEC-14) con la regla de la persona **«el repo contiene la forma de generar, no lo generado»** (DEC-14: los modelos viven en local, no se publican pesos); [`roadmap.md`](roadmap.md) de 12 versiones; `gvsd` activado, repo dado de alta como `model-creator`. |
| **Siguiente paso** | **La persona decide la retro** ([`retro-2026-12-20-version-0.0.0.md`](records/retro-2026-12-20-version-0.0.0.md): P1 a P4 y T1 a T5, cada una con su recomendación). Con su respuesta: escribirla en la línea `**Estado:**`, aplicar lo aprobado en `claude/cierre-0.0.0`, `bash .claude/gw/scripts/reviewed.sh`, PR de esta rama a `version/0.0.0` y, fusionado con el CI en verde, PR de `version/0.0.0` a `main` con la skill `pr` y la confirmación de la persona; tag `v0.0.0` sobre el merge; crear `version/0.1.0` desde `main` y empezar por **S2** (paquete `gvmc` con `uv`) en `claude/s2-paquete`. Las fases 1 y 2 ya están hechas; antes de `0.3.0`, responder Q-4. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`: verde en local (2026-12-20). **Deuda:** aún no hay tests propios (no hay código); el check valida ganchos, enlaces de la documentación y el CI. Los tests entran con el esqueleto de `0.1.0`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Diseño aprobado (D3); falta el PR a `main`
con sus tres fases. No lleva código ni tag de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — Cierre de `0.0.0`: PR #1 y #2 fusionados en `version/0.0.0`; fase 1 hecha (1 hallazgo medio, arreglado); fase 2
   (`gw-opt-tokens` y retro) escrita y presentada a la persona.
2. 2026-12-20 — D3: la persona aprueba el DDD y el roadmap y añade DEC-14 (el repo guarda cómo se genera, no lo generado;
   los modelos viven en local), que responde a Q-3.
3. 2026-12-20 — D1 y D2, segunda redacción tras el análisis con la persona: el producto es la mesa (DEC-4 a DEC-7 son
   suyas); roadmap de 12 versiones; Q-6 y Q-8 respondidas, Q-9 nueva. S7: `gvsd` activado y repo dado de alta.
4. 2026-12-20 — D1 y D2 (primera redacción): DDD y roadmap por versiones (`0.0.0`-`1.0.0`), glosario del proyecto y preguntas Q-1 a Q-5; borrador
   hasta que la persona los apruebe (D3).
5. 2026-12-20 — S1: Galivelop-workflow v0.11.0 instalado (`gw-init`), repo público creado en GitHub con `main` y
   `version/0.0.0`, licencia dual y README.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
