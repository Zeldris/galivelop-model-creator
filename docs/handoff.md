<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/r1-revision-010` (desde `version/0.1.0`, 2026-12-21), con PR a `version/0.1.0` ([`branches.md`](branches.md)). Presupuesto de compactaciones: 0. |
| **Fase / tarea** | Versión `0.1.0` «Esqueleto de la mesa»: S2 a S6 fusionadas (PR #5 a #9); **T1 hecha** (`src/gvmc/contract.py`: `ModelType` con sus cuatro piezas, `Case`, `admit` que se niega sin verificador, INV-12; `src/gvmc/inv11.py`: el núcleo no importa de `gvmc.types` ni `gvmc.cases`; `tests/test_contract.py`). Con T1 se cierra `0.1.0`. Preguntas abiertas: Q-1, Q-2, Q-4, Q-5, Q-7 y Q-9 ([`questions.md`](questions.md)); ninguna bloquea `0.2.0`. |
| **Último punto estable** | PR #10 (T1) fusionado en `version/0.1.0`, CI verde. Fase 1 de `main` hecha: revisión sin graves; el medio (`paths.py`, un repo de dotfiles en `~` rechazaba la carpeta de datos) arreglado con test; los leves, en `pending.md`. |
| **Siguiente paso** | Fusionar el PR de `claude/r1-revision-010` en `version/0.1.0`; fase 2 (`gw-opt-tokens` y `retro`, presentadas a la persona); fase 3 (`reviewed.sh`) y PR de `version/0.1.0` a `main` con confirmación. Después `0.2.0`: **A1** en `claude/a1-tokenizador`. Antes de `0.3.0`, responder Q-4, empezando por `grilling`. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `PATH="$PWD/.venv/bin:$PATH" python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`, `.venv/bin/python -m unittest discover -s tests -p 'test_*.py'` (tras `uv sync`): verde en local (2026-12-20). Primeros tests propios: los de `tests/test_cli.py`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Diseño aprobado (D3); falta el PR a `main`
con sus tres fases. No lleva código ni tag de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — Cierre de `0.0.0`: PR #1 y #2 fusionados en `version/0.0.0`; fase 1 hecha (1 hallazgo medio, arreglado); fase 2
   (`gw-opt-tokens` y retro) decidida por la persona y aplicada: regla 8 de `branches.md`, `commitRefs: true`.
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
