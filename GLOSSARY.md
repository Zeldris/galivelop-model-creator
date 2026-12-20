<!-- galivelop-workflow v0.11.0 -->
# Glosario

Vocabulario de galivelop-model-creator. Primero van los términos del flujo; el proyecto añade debajo los de su dominio y los
mantiene al día (skill `domain-modeling`). El flujo nunca sobrescribe este archivo una vez creado.

## Términos del flujo

- **Bitácora**: `docs/handoff.md`, el estado del trabajo para la siguiente sesión: rama, tarea en curso, siguiente paso,
  check.
- **Relevo**: una sesión que se acaba y otra que sigue desde la bitácora, sin preguntar por dónde iba.
- **Punto estable**: un estado con el check en verde, con commit y subido.
- **Check**: las órdenes del proyecto que tienen que pasar en cada commit que se sube: `for f in .githooks/pre-commit .githooks/pre-push .githooks/commit-msg; do bash -n "$f"; done`, `python3 .claude/gw/scripts/md-links.py`, `python3 .claude/gw/scripts/agent-map.py`, `python3 .claude/gw/scripts/ci-local.py --validate`, `python3 .claude/gw/scripts/tests-after-main.py`.
- **Commit `WIP:`**: un commit subido con algo a medias o en rojo; la bitácora dice qué falla y por qué.
- **Rama protegida**: `main`, lo publicado; solo recibe trabajo revisado, con confirmación
  de la persona.
- **Marca de revisión**: `docs/records/reviewed.txt`, el archivo versionado con el sha del último commit revisado; los ganchos
  aceptan código hasta él.
- **Contenido frente a código**: el contenido (lo que casa con `content` de `.claude/gw.json`) no necesita revisión
  de código; todo lo demás es código.
- **Encargo a un subagente**: lo que recibe un subagente: objetivo, rutas, restricciones, el check que debe pasar y
  qué tiene que devolver.
- **Retro**: la retrospectiva de la sesión antes de ir a la rama protegida; sus propuestas se presentan a la persona y
  lo que confirme se aplica en la rama.
- **Propuesta (`.gw-new`)**: un archivo del flujo que la actualización no pudo aplicar sin perder cambios locales;
  se fusiona a mano y luego se borra.

## Términos del proyecto

Los define el [DDD](docs/ddd.md); aquí está cada uno una sola vez.

### La mesa

- **Mesa**: este repo como producto: lo que hace falta para crear, medir y publicar un modelo de cualquier tipo.
  Su **núcleo** no nombra a ningún consumidor. _Evitar_: taller, fábrica, pipeline.
- **Tipo de modelo**: una clase de modelo que la mesa sabe hacer, definida por sus cuatro piezas: fuente de datos,
  verificador, entrenador y servidor. _Evitar_: modalidad, plugin.
- **Caso**: un modelo concreto para un consumidor, con su tipo, su línea base y su criterio de aceptación.
  _Evitar_: proyecto, experimento.
- **Consumidor**: el programa o el repo que usa un modelo hecho en la mesa (`gvc` en el primer caso).
- **Familia**: un tronco y sus adaptadores, servidos en una misma máquina.
- **Tronco**: el modelo base que comparte una familia y que se carga una sola vez.
- **Modelo de rol**: el paquete de una familia para un rol de un flujo de trabajo (`galivelop-reviewer`).
- **Ciclo de mejora**: uso → salidas verificadas → nuevo ajuste → medida; es por tandas, el modelo no aprende solo.
  _Evitar_: aprendizaje continuo.

### Modelos

- **Modelo base**: el modelo abierto de partida, identificado por la huella de sus pesos originales.
  _Evitar_: modelo original, checkpoint.
- **Adaptador**: los pesos pequeños que un ajuste añade a un modelo base (LoRA); solo valen con la base con que se
  entrenaron. _Evitar_: LoRA (es una técnica, no la cosa), fine-tune.
- **Paquete de modelo**: lo que se genera en local con un nombre y una versión: base, adaptador si lo hay, cuantización,
  Modelfile y perfil de servicio. `galivelop-reviewer` es un paquete. _Evitar_: el modelo, los pesos.
- **Candidato**: un paquete de modelo que aún no tiene veredicto favorable.
- **Perfil de servicio**: cómo se sirve un paquete en una máquina (contexto, capas en la GPU, hilos, potencia) y lo
  que cuesta allí (velocidad, memoria, temperatura). _Evitar_: configuración, ajustes.
- **Máquina objetivo**: la máquina en la que tiene que rendir un paquete; la primera, la Steam Deck.
- **Ficha de modelo**: el documento público de un paquete: base, licencia, datos, medidas, límites y cómo rehacerlo.
  _Evitar_: model card, README del modelo.

### Datos

- **Ejemplo**: una entrada tal como la ve el modelo y la salida que se le enseña, con su verificador y su
  procedencia. _Evitar_: muestra, par.
- **Procedencia**: de dónde sale un ejemplo y con qué licencia; decide si puede enseñarse.
- **Verificador**: la comprobación determinista (unos tests, un check, una métrica sobre casos etiquetados) que dice
  si una salida es buena.
  _Evitar_: juez, evaluador.
- **Conjunto**: una lista congelada de ejemplos con una huella y un solo papel: **entrenamiento** (enseñar),
  **desarrollo** (elegir entre candidatos) o **reserva** (el veredicto final, sin tocar hasta entonces).
  _Evitar_: dataset (es el archivo de una fuente), split.
- **Traza verificada**: la ejecución registrada de un agente sobre una tarea cuyo resultado pasó el verificador.

### Entrenamiento y medición

- **Ajuste**: entrenar un adaptador sobre un modelo base con un conjunto. _Evitar_: fine-tuning, reentrenar.
- **Receta**: el archivo que fija un ajuste: base, conjunto, hiperparámetros y semilla.
- **Ejecución**: una receta corrida una vez en una máquina; deja un adaptador o un fallo, y su registro.
  _Evitar_: run, experimento.
- **Línea base**: lo mejor que hay sin ajustar pesos (la base con su mejor prompt y perfil); contra ella compite
  todo candidato. _Evitar_: baseline, referencia.
- **Veredicto**: el resultado de medir un candidato contra la línea base sobre un conjunto: `gana`, `empata` o
  `pierde`, con sus cifras y su margen de ruido.
- **Margen de ruido**: la diferencia que sale al repetir la misma medida; por debajo de él, dos resultados empatan.

### Aula

- **Lección**: una pregunta sobre cómo funciona un modelo, el código mínimo que la responde, una medida y lo
  aprendido. _Evitar_: tutorial, experimento.
