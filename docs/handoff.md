<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/d1-ddd` (sobre `claude/s1-flujo`, 2026-12-20), con PR a `version/0.0.0`. **Flujo de ramas** (persona, 2026-12-20): rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). |
| **Fase / tarea** | Versión `0.0.0` «Diseño». **S1**, **D1** (DDD) y **D2** (roadmap `0.0.0`-`1.0.0`) escritas; D1 y D2 son borrador hasta **D3**: la persona aprueba el DDD y el roadmap y responde a Q-1 a Q-5 ([`questions.md`](questions.md)). |
| **Último punto estable** | El commit de D1 y D2 en `claude/d1-ddd`: [`ddd.md`](ddd.md) (viabilidad, seis contextos, modelo, procedencia de datos, INV-1 a INV-10, DEC-1 a DEC-9), [`roadmap.md`](roadmap.md) (11 versiones, 58 tareas), términos del proyecto en `GLOSSARY.md`, `plan` y `roadmapFiles` en `.claude/gw.json`. |
| **Siguiente paso** | **D3, de la persona:** leer el DDD y el roadmap, responder Q-1 a Q-5 (`questions.py answer "1. ok, 2. ..."`) y decir si se fusionan los PR #1 y #2 en `version/0.0.0`. Con eso: aplicar sus cambios, cerrar D3 y preparar el PR `version/0.0.0` → `main` (tres fases de `AGENTS.md`). Después, `0.1.0`: S2 en `claude/s2-paquete` desde `origin/version/0.1.0`. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`: verde en local (2026-12-20). **Deuda:** aún no hay tests propios (no hay código); el check valida ganchos, enlaces de la documentación y el CI. Los tests entran con el esqueleto de `0.1.0`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Falta D3 (la persona aprueba
el diseño y responde a las preguntas). No lleva código ni tag de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — D1 y D2: DDD y roadmap por versiones (`0.0.0`-`1.0.0`), glosario del proyecto y preguntas Q-1 a Q-5; borrador
   hasta que la persona los apruebe (D3).
2. 2026-12-20 — S1: Galivelop-workflow v0.11.0 instalado (`gw-init`), repo público creado en GitHub con `main` y
   `version/0.0.0`, licencia dual y README.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
