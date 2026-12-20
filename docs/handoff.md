<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/s5-maquina` (desde `version/0.1.0`, 2026-12-20), con PR a `version/0.1.0` ([`branches.md`](branches.md)). Presupuesto de compactaciones: 0. |
| **Fase / tarea** | Versión `0.1.0` «Esqueleto de la mesa»: S2 (PR #5), S3 (PR #6) y S4 (PR #7) fusionadas con CI verde; **S5 hecha** (`src/gvmc/machine.py` y `gvmc machine [--json]`: CPU, memoria, GPU por `vulkaninfo`, y ollama, llama-server y llama-cli con versión o «no instalado»; `tests/test_machine.py`; en esta Deck no hay ningún motor instalado). Antes, **S4** (PR #7) (`src/gvmc/paths.py` y `gvmc paths [--create]`: carpeta de datos `$GVMC_DATA`, si no `$XDG_DATA_HOME/gvmc`, si no `~/.local/share/gvmc`, con `weights/`, `datasets/` y `runs/`; se niega dentro de un repo git; `tests/test_paths.py`). Antes, S3 (guarda de INV-1: `src/gvmc/inv1.py`, `python -m gvmc.inv1`, rechaza por extensión, carpeta de primer nivel y tamaño > 1 MiB lo versionado; `tests/test_inv1.py` la corre sobre el repo, así que va en el check y el CI). La `0.0.0` está publicada (tag `v0.0.0`). Preguntas abiertas: Q-1, Q-2, Q-4, Q-5, Q-7 y Q-9 ([`questions.md`](questions.md)); ninguna bloquea `0.1.0` ni `0.2.0`. |
| **Último punto estable** | El commit de S5 en `claude/s5-maquina`: check completo en verde en local; CI de la rama sin mirar. |
| **Siguiente paso** | Tras fusionar el PR de `claude/s5-maquina` en `version/0.1.0`: **S6** (registro de ejecuciones y medidas, `gvmc runs`) en `claude/s6-registro`, sesión nueva, `sonnet medium`. Antes de `0.3.0`, responder Q-4, empezando por `grilling`. |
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
