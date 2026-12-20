<!-- galivelop-workflow v0.11.0 -->
# Bitácora (traspaso)

> Léela entera al empezar cualquier sesión. Lo que no está subido no existe: commit + push en cada punto estable,
> con esta bitácora actualizada en el mismo commit. El flujo nunca la sobrescribe una vez creada.

## Estado actual

| Campo | Valor |
|---|---|
| **Rama** | `claude/d1-ddd` (sobre `claude/s1-flujo`, 2026-12-20), con PR a `version/0.0.0`. **Flujo de ramas** (persona, 2026-12-20): rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). |
| **Fase / tarea** | Versión `0.0.0` «Diseño», **todas sus tareas hechas** (S1, S7, D1, D2, D3): la persona aprobó el DDD y el roadmap el 2026-12-20. Falta publicarla: `version/0.0.0` → `main`. Preguntas abiertas: Q-1, Q-2, Q-4, Q-5, Q-7 y Q-9 ([`questions.md`](questions.md)); ninguna bloquea `0.1.0` ni `0.2.0`. |
| **Último punto estable** | El commit «D3» en `claude/d1-ddd`: [`ddd.md`](ddd.md) aprobado (**el producto es la mesa**; primer caso = familia de modelos por rol para `gvc`; INV-1 a INV-12; DEC-1 a DEC-14) con la regla de la persona **«el repo contiene la forma de generar, no lo generado»** (DEC-14: los modelos viven en local, no se publican pesos); [`roadmap.md`](roadmap.md) de 12 versiones; `gvsd` activado, repo dado de alta como `model-creator`. |
| **Siguiente paso** | Fusionar los PR #1 y #2 en `version/0.0.0` (confirmado por la persona, 2026-12-20; con el CI en verde). Después, `version/0.0.0` → `main`: la **fase 1 ya está hecha** (revisión del diff contra `origin/main`, 2026-12-20: 1 hallazgo medio, arreglado en `.gitignore`); faltan la fase 2 (`gw-opt-tokens` y retro **presentadas a la persona**), `reviewed.sh`, el PR con la skill `pr` y su confirmación; tag `v0.0.0`; crear `version/0.1.0` desde `main` y empezar por **S2** (paquete `gvmc` con `uv`) en `claude/s2-paquete`. Antes de `0.3.0`, responder Q-4. |
| **Check** | `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`: verde en local (2026-12-20). **Deuda:** aún no hay tests propios (no hay código); el check valida ganchos, enlaces de la documentación y el CI. Los tests entran con el esqueleto de `0.1.0`. |

## Para la próxima publicación

La `0.0.0` «Diseño»: el flujo, el DDD y el roadmap, en un PR de `version/0.0.0` a `main`. Diseño aprobado (D3); falta el PR a `main`
con sus tres fases. No lleva código ni tag de modelo.

## Hecho (5 últimas)

1. 2026-12-20 — D3: la persona aprueba el DDD y el roadmap y añade DEC-14 (el repo guarda cómo se genera, no lo generado;
   los modelos viven en local), que responde a Q-3.
2. 2026-12-20 — D1 y D2, segunda redacción tras el análisis con la persona: el producto es la mesa (DEC-4 a DEC-7 son
   suyas); roadmap de 12 versiones; Q-6 y Q-8 respondidas, Q-9 nueva. S7: `gvsd` activado y repo dado de alta.
3. 2026-12-20 — D1 y D2 (primera redacción): DDD y roadmap por versiones (`0.0.0`-`1.0.0`), glosario del proyecto y preguntas Q-1 a Q-5; borrador
   hasta que la persona los apruebe (D3).
4. 2026-12-20 — S1: Galivelop-workflow v0.11.0 instalado (`gw-init`), repo público creado en GitHub con `main` y
   `version/0.0.0`, licencia dual y README.

## Pendiente

Lo pendiente está en [`docs/records/pending.md`](records/pending.md); se añade y se quita allí.

## Comprobar el estado

- Últimos commits: `git fetch origin <rama> && git log --oneline -5 origin/<rama>`.
- El check: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- Flujo bien montado: `python3 .claude/gw/scripts/doctor.py`.
- Estado de la bitácora tal como lo recibe una sesión nueva: `python3 .claude/gw/scripts/recover.py --state`.
