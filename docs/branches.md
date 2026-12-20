# Flujo de ramas

Decisión de la persona (2026-12-20). Completa lo que `AGENTS.md` dice en «Ramas y `main`», que solo conoce una rama
protegida: aquí hay una rama intermedia por versión.

```text
claude/<id>-<tema>  ──PR──▶  version/X.Y.Z  ──PR──▶  main  (tag vX.Y.Z)
```

## Las tres ramas

| Rama | Qué lleva | Quién escribe en ella |
|---|---|---|
| `claude/<id>-<tema>` | Una tarea del roadmap (o un bloque pequeño de ellas). | La sesión que hace la tarea. |
| `version/X.Y.Z` | Todo lo que entra en esa versión, ya revisado tarea a tarea. | Solo los PR de las ramas de trabajo. |
| `main` | Lo publicado. | Solo el PR de la rama de versión, con confirmación de la persona. |

## Reglas

1. La rama de trabajo sale de la rama de la versión en curso:
   `git switch -c claude/<id>-<tema> --no-track origin/version/X.Y.Z`. El `<id>` es el de la tarea en
   [roadmap](roadmap.md), en minúscula (`claude/d1-ddd`).
2. Su pull request va a `version/X.Y.Z`, **nunca a `main`**: `gh pr create --base version/X.Y.Z`.
3. Al empezar cada tarea se trae la rama de versión, con merge y nunca con rebase:
   `git fetch origin version/X.Y.Z && git merge origin/version/X.Y.Z`. `merge-main.py` trae `main`, que solo cambia
   al publicar una versión.
4. La rama de versión se crea desde `main` al abrir la versión (`git branch version/X.Y.Z origin/main`) y se sube
   antes que ninguna rama de trabajo.
5. Una versión se cierra cuando todas sus tareas están `hecho` o `descartada` en el roadmap. Entonces va a `main` el
   PR de `version/X.Y.Z`, con las tres fases de `AGENTS.md` («Antes de ir a `main`»), el CI en verde y la confirmación
   de la persona. Tras fusionar, el tag `vX.Y.Z` sobre el merge.
6. El check completo corre también en la rama de versión como si fuera la subida a `main` (`releaseCheckBranches` de
   `.claude/gw.json` ya trae `version/*`), para que lo que fallaría al publicar salga antes.
7. Un arreglo de algo ya publicado es una versión de parche: `version/X.Y.(Z+1)` desde `main`, con el mismo camino.
8. El último commit de una rama de trabajo escribe el *Siguiente paso* de la bitácora como queda **tras** fusionar su
   PR: `version/X.Y.Z` solo admite PR, así que la fusión no deja nada por apuntar.

## Por qué

Cada versión del roadmap entrega algo que se puede medir (un modelo, un banco, una receta). La rama de versión deja
juntar y medir ese conjunto antes de publicarlo, y `main` solo se mueve cuando hay una versión entera que enseñar.
