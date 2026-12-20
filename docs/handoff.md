<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/d1-ddd` (sobre `claude/s1-flujo`, 2026-12-20), con PR a `version/0.0.0`. **Flujo de ramas** (persona, 2026-12-20): rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). |
| **Fase / tarea** | Versión `0.0.0` «Diseño». **S1**, **S7** (`gvsd` activado), **D1** (DDD) y **D2** (roadmap) hechas en segunda redacción; falta **D3**: la persona aprueba el DDD y el roadmap. Preguntas abiertas: Q-1 a Q-5, Q-7 y Q-9 ([`questions.md`](questions.md)); ninguna bloquea `0.1.0` ni `0.2.0`. |
| **Último punto estable** | El commit «DDD y roadmap finales» en `claude/d1-ddd`: [`ddd.md`](ddd.md) (**el producto es la mesa**; siete niveles de creación; núcleo de seis contextos y tipos de modelo con cuatro piezas; primer caso = familia de modelos por rol para `gvc`; INV-1 a INV-12; DEC-1 a DEC-13), [`roadmap.md`](roadmap.md) (12 versiones, `0.0.0` a `1.0.0` con `0.10.0`), glosario y README al día, `gvsd.enabled` en `.claude/gw.json` y el repo dado de alta en `gvsd` como `model-creator` (buzón vacío). |
| **Siguiente paso** | La persona pidió el DDD final, un resumen y empezar (2026-12-20). Con su aprobación (D3): `roadmap.py done D3`, fusionar los PR #1 (`claude/s1-flujo`) y #2 (`claude/d1-ddd`) en `version/0.0.0` (CI en verde; lo confirma ella), llevar `version/0.0.0` a `main` con las tres fases, crear `version/0.1.0` y empezar por **S2** (paquete `gvmc` con `uv`) en `claude/s2-paquete`. Antes de `0.3.0`, responder Q-4. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`: verde en local (2026-12-20). **Deuda:** aún no hay tests propios (no hay código); el check valida ganchos, enlaces de la documentación y el CI. Los tests entran con el esqueleto de `0.1.0`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Falta D3 (la persona aprueba
el diseño). No lleva código ni tag de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — D1 y D2, segunda redacción tras el análisis con la persona: el producto es la mesa (DEC-4 a DEC-7 son
   suyas); roadmap de 12 versiones; Q-6 y Q-8 respondidas, Q-9 nueva. S7: `gvsd` activado y repo dado de alta.
2. 2026-12-20 — D1 y D2 (primera redacción): DDD y roadmap por versiones (`0.0.0`-`1.0.0`), glosario del proyecto y preguntas Q-1 a Q-5; borrador
   hasta que la persona los apruebe (D3).
3. 2026-12-20 — S1: Galivelop-workflow v0.11.0 instalado (`gw-init`), repo público creado en GitHub con `main` y
   `version/0.0.0`, licencia dual y README.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
