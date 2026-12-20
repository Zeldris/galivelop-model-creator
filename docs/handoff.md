<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/s1-flujo` (desde `version/0.0.0`, 2026-12-20). **Flujo de ramas** (persona, 2026-12-20): rama de trabajo → PR → `version/X.Y.Z` → PR → `main`. |
| **Fase / tarea** | Versión `0.0.0` «Diseño». **S1** (instalar Galivelop-workflow v0.11.0): hecha, PR a `version/0.0.0`. Siguen **D1** (DDD) y **D2** (roadmap por versiones `0.0.0`-`1.0.0`). |
| **Último punto estable** | El commit de S1 en `claude/s1-flujo`: flujo v0.11.0 aplicado desde el tag (236 archivos), licencia dual (MIT y CC BY-NC-SA 4.0, Galivelop 2026), README en inglés y español, reglas del proyecto en `AGENTS.md`. |
| **Siguiente paso** | Escribir `docs/ddd.md` (D1) y `docs/roadmap.md` (D2) en `claude/d1-ddd`, con PR a `version/0.0.0`. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`: verde en local (2026-12-20). **Deuda:** aún no hay tests propios (no hay código); el check valida ganchos, enlaces de la documentación y el CI. Los tests entran con el esqueleto de `0.1.0`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Espera a que la persona apruebe el DDD y el roadmap; no lleva código ni tag de publicación de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — S1: Galivelop-workflow v0.11.0 instalado (`gw-init`), repo público creado en GitHub con `main` y
   `version/0.0.0`, licencia dual y README.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
