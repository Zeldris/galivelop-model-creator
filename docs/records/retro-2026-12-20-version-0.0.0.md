# Retro de la versión 0.0.0 «Diseño» (2026-12-20)

**Estado:** decidida por la persona el 2026-12-20, que sigue todas las recomendaciones. Aplicadas en
`claude/cierre-0.0.0`: P2 (regla 8 de `docs/branches.md`), P3 (`commitRefs: true`), P4 (apuntada para S2) y T5.
Aprobadas sin cambio de archivos: P1, T1 y T3, que son práctica de cada sesión, y T2, que hace la persona en el
cliente. T4 rechazada: la ventana de compactación se queda como está. Las notas W1 a W4 quedan aprobadas para el
flujo.

Cubre S1, S7, D1, D2 y D3 y la fase 1 de `version/0.0.0` → `main`. Fuentes: el registro de la sesión que hizo la
versión (98 llamadas, 2 compactaciones), los 9 commits de `origin/main..version/0.0.0`, la bitácora,
[`pending.md`](pending.md) y `task.py deviations` (vacío). Las propuestas van por gravedad; las de gasto (T) salen de
`gw-opt-tokens`.

## Medida

| Qué | Cifra |
|---|---|
| Sesión principal (`claude-fable-5-2`) | 98 llamadas, 11,8 M de tokens de entrada (97 % de caché), 169 k de salida, 24,92 USD |
| Subagentes | 2 `Explore` en Sonnet (37 llamadas, 2,6 M) y 1 `gw-reviewer` en Opus (6 llamadas, 0,25 M): 1,64 USD |
| Contexto medio por llamada | 120 k; suelo 60 k y techo 157 k entre compactaciones (corte en 160 k) |
| Arranque fijo (sistema, herramientas, MCP) | ~31 k por llamada: 3,1 M, el 26 % de la entrada |
| Arranque tras cada compactación | 80 k: 41 k de resumen arrastrado más el arranque fijo |

El 94 % del dinero es la sesión principal: contexto medio × llamadas en el modelo grande.

## Propuestas

### P1. El diseño se escribió antes de interrogar a la persona (grave; del flujo)

El primer DDD y su roadmap se subieron con PR a las 19:33 UTC, veinte minutos después de empezar. Entre las 19:38 y
las 19:46 la persona cambió el producto dos veces (de `galivelop-coder` a modelos por rol, y de ahí a «la mesa») y
reabrió DEC-4; la segunda redacción es de las 19:55. La sesión no cargó ninguna skill: ni `gw-selector` (no hay línea
`Session:` ni presupuesto de compactaciones en la bitácora) ni `grilling`, que es la fila «Diseño» del selector. El
flujo se instaló dentro de la misma sesión (S1) y la comprobación de la línea del selector solo corre al abrirla.

- **En el proyecto:** nada que parchear; la regla ya está en `CLAUDE.md`. Las tareas de diseño que quedan (responder
  Q-4 antes de `0.3.0`, Q-1, Q-2, Q-5, Q-7, Q-9) empiezan por `grilling` antes de tocar `ddd.md`.
- **Para el flujo:** ver «Para Galivelop-workflow», W1 y W2.

### P2. La bitácora quedó obsoleta al fusionar los PR (media; del proyecto)

El último commit de `claude/d1-ddd` decía «Siguiente: fusionar los PR #1 y #2», y la fusión se hizo después con
`gh pr merge`: `version/0.0.0` solo admite PR, así que nadie pudo corregir la bitácora. Esta sesión lo descubrió
mirando GitHub.

- **Cambio:** una regla más en [`docs/branches.md`](../branches.md): «El último commit de una rama de trabajo escribe
  el *Siguiente paso* de la bitácora como queda **tras** fusionar su PR; la fusión no deja nada por apuntar».
- **Coste:** una línea. **Riesgo:** ninguno.

### P3. Las métricas no saben qué tarea gastó qué (media; del proyecto)

`metrics.py quality` sale con cero ids: con `commitRefs: false` ningún commit lleva `Refs:`, así que el gasto no se
reparte por tarea y el selector no tiene con qué comparar modelos («No data in the period»).

- **Cambio:** `commitRefs: true` en `.claude/gw.json` desde `0.1.0`, donde empieza el código.
- **Coste:** un trailer `Refs: <id>` en cada commit; lo exige `commit-msg`. **Riesgo:** ninguno para el resultado.

### P4. `actionlint` no está instalado (leve; del proyecto)

`ci-local.py --validate` avisa de que no comprueba las claves ni las expresiones del workflow del CI.

- **Cambio:** apuntarlo en [`pending.md`](pending.md) para S2: `actionlint-py==1.7.12.*` como dependencia de
  desarrollo del paquete `gvmc`. **Riesgo:** ninguno.

### T1. Un `/clear` al cerrar cada tarea (el mayor ahorro; sin cambio de archivos)

La sesión encadenó S1, D1, D2, S7, D3 y la fase 1: el contexto medio fue de 120 k y hubo dos compactaciones. El
gancho `Stop` pidió el `/clear` a las 20:01, tras D3, y la sesión siguió con el arreglo de la fase 1 y la fusión de los PR. Con un `/clear` tras S1 y otro tras
D3, el contexto medio habría rondado los 85 k: unos 3,4 M de tokens de entrada menos (~29 %).

- **Cambio:** ninguno en archivos; la regla y el gancho existen. Se cumple: cada cierre pide el `/clear` y no encadena.
- **Riesgo:** un detalle de la conversación que no esté en la bitácora se pierde; contrapeso, `recover.py --search`.

### T2. Desconectar los conectores que este repo no usa (lo hace la persona)

El arranque fijo son ~31 k por llamada (26 % de la entrada). La sesión no llamó a ninguna herramienta de un conector; hoy cargan
`claude-artifacts`, Claude Docs, `easel`, `claude-in-chrome` y los docs de la plataforma.

- **Cambio:** la persona los desconecta para este proyecto en el cliente (`/mcp`; `/context` enseña el peso de cada
  uno). Negar sus herramientas no los saca del arranque.
- **Ahorro:** el que diga `/context`; cada 5 k menos son ~0,5 M por sesión como esta. **Riesgo:** ninguno aquí.

### T3. El modelo de la sesión según el caso (sin cambio de archivos)

Toda la sesión principal corrió en Fable 5.2: 2,08 USD por millón de tokens medidos, frente a 0,47 de Sonnet. El
diseño (D1 a D3) pide el modelo grande; S1 y S7 (aplicar el flujo, activar `gvsd`) son la fila «medium» del selector.
Desde `0.1.0`, S2 y S3 son cambios acotados: «medium medium».

- **Cambio:** ninguno en archivos: la línea del selector al empezar cada tarea para la sesión si el modelo no casa, y
  la persona cambia con `/model`.
- **Riesgo:** más arreglos en un modelo menor; contrapeso, la revisión de la fase 1 y los trailers `Findings:` y
  `Retries:`, que con P3 se ven por tarea.

### T4. No bajar la ventana de compactación (se descarta, con su porqué)

El techo (157 k) queda lejos del suelo (60 k), pero tras una compactación el arranque ya son 80 k. Con el corte en
120 k quedarían 40 k de trabajo entre compactaciones, una cada 15 llamadas, y cada una pierde detalle. El suelo se
baja con T1 y T2, no con la ventana.

### T5. Apuntar la medida en `.claude/gw/gw-opt-tokens.md`

Las cifras de «Medida» como referencia, y el coste conocido «instalar el flujo y diseñar en la misma sesión».
**Riesgo:** ninguno.

## Barrido

Ningún script tiene dos o más leves abiertos: `pending.md` trae dos leves, uno de `doctor.py` (del flujo) y otro de
`.claude/gw/gw-media-content.md` (lo decide la persona). No se propone tarea de barrido para `0.1.0`.

## Qué funcionó

- La revisión de la fase 1 en un `gw-reviewer` de contexto limpio: 6 llamadas y un hallazgo medio real (el
  `.gitignore` no ignoraba pesos en un repo público), arreglado antes de fusionar.
- Leer los otros repos con un `Explore` en Sonnet: 2,3 M de tokens que no entraron en la sesión principal.
- `questions.py`: las nueve preguntas y sus respuestas quedaron en `questions.md`, no en la conversación.

## Para Galivelop-workflow

- **W1.** `gw-init` acaba pidiendo un `/clear`: la primera tarea tras instalar el flujo empieza en una sesión nueva,
  con el gancho de inicio y la comprobación del selector cargados. En esta versión el diseño siguió en la sesión que
  instaló el flujo y ninguna skill se cargó.
- **W2.** La línea `Session:` se comprueba también a mitad de sesión, al primer commit de un id de tarea nuevo, no
  solo en `SessionStart`: una sesión larga cambia de caso (de «aplicar el flujo» a «diseño») sin que nada lo mire.
- **W3.** Con una rama intermedia por versión (`version/X.Y.Z` solo admite PR), la bitácora no puede apuntar la
  fusión de un PR de trabajo. La guía de ramas del flujo debería decir cómo se escribe el *Siguiente paso* en ese caso
  (P2 es el arreglo local).
- **W4.** `doctor.py` (`skill prefix`) cuenta las skills que instala `gvsd` como skills del proyecto sin prefijo; ya
  está en `pending.md`.
