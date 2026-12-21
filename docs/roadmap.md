# Roadmap de galivelop-model-creator

> El orden de entrega, por versiones, de `0.0.0` a `1.0.0`. El porqué de cada peldaño está en el [DDD](ddd.md);
> cómo viaja el trabajo por las ramas, en [`branches.md`](branches.md). Estado: **segunda redacción (la mesa como
> producto), aprobada por la persona** (2026-12-20, tarea D3).

## Identificadores

Cada tarea tiene un id «letra de bloque + número» (`B4`), que no se reutiliza ni se renumera. El número crece dentro
del bloque aunque la tarea caiga en otra versión.

| Letra | Bloque | Contexto del DDD |
|---|---|---|
| `S` | Esqueleto y flujo de trabajo | — |
| `D` | Diseño y documentación | — |
| `T` | Tipos de modelo y casos | Los bordes de la mesa |
| `A` | Aula: lecciones | Aula |
| `B` | Banco y medición | Medición |
| `C` | Conjuntos de datos | Datos |
| `E` | Entrenamiento | Entrenamiento |
| `P` | Paquete y servicio | Paquete |
| `I` | Integración con los vecinos | Publicación |
| `R` | Publicación | Publicación |

Las invariantes del DDD son `INV-n`, sus decisiones `DEC-n` y las preguntas `Q-n`: no son tareas.

## Regla de versiones

- Semver. **Todo `0.x` es beta**; `1.0.0` es el MVP: la mesa probada de punta a punta con un modelo de rol que gana a su
  línea base en la Steam Deck y un segundo caso de otro tipo.
- Cada versión tiene su rama `version/X.Y.Z` y se cierra cuando todas sus tareas están `hecho` o `descartada`; entonces
  va a `main` por pull request y el merge lleva el tag `vX.Y.Z`.
- Estados: `pendiente`, `en curso`, `hecho`, `descartada`. Una tarea se marca con
  `python3 .claude/gw/scripts/roadmap.py done <id>`.
- La versión de la mesa y la de sus paquetes van juntas hasta `1.0.0`: el paquete `galivelop-reviewer` que sale de la
  versión `0.7.0` es `galivelop-reviewer` `0.7.0`.
- **«El primer rol»** es el que elija la medida de `0.3.0` (tarea B7); el DDD apuesta por el revisor y, después, el
  worker. Hasta entonces las tareas hablan del primer rol sin nombrarlo.
- **Una versión puede cerrar con un «no».** Si una medida dice que un peldaño no da lo esperado (el motor no cambia de
  adaptador, el ajuste no gana), la tarea se cierra con la medida y la siguiente versión se replantea con la persona.

## `0.0.0` «Diseño»

El problema planteado y el flujo montado. Sin código.

| Id | Tarea | Estado |
|---|---|---|
| S1 | Instalar Galivelop-workflow v0.11.0 (`gw-init`): repo público, `main` y `version/0.0.0`, licencia dual, README. | hecho (2026-12-20) |
| D1 | DDD: la mesa, los niveles de creación, contextos, tipos y casos, primer caso por roles, procedencia, invariantes, vecinos. | hecho (2026-12-20; aprobado en D3) |
| D2 | Roadmap por versiones de `0.0.0` a `1.0.0`. | hecho (2026-12-20; aprobado en D3) |
| S7 | Activar GVSDealer (`gvsd`): skills `gvsd-send` y `gvsd-inbox`, alta del repo como `model-creator`. | hecho (2026-12-20) |
| D3 | La persona aprueba el DDD y el roadmap; las preguntas abiertas se responden antes de la versión que las necesita. | hecho (2026-12-20) |

## `0.1.0` «Esqueleto de la mesa»

Dónde enchufar un tipo de modelo, con sus registros y sin que entre un peso en git.

| Id | Tarea | Estado |
|---|---|---|
| S2 | Paquete Python `gvmc` con `uv` (orden `gvmc`, `--version`), tests y su orden en el check y en el CI. | hecho (2026-12-20) |
| S3 | Guarda de INV-1 (el repo guarda cómo se genera, no lo generado): un script del check rechaza pesos, adaptadores, GGUF, datasets, checkpoints y salidas de ejecuciones versionados (extensión y tamaño). | hecho (2026-12-20) |
| S4 | Carpeta de datos fuera del repo (pesos, conjuntos, ejecuciones): disposición y `gvmc paths`. | hecho (2026-12-20) |
| S5 | Inventario de la máquina (`gvmc machine`): CPU, memoria, Vulkan, motores instalados y sus versiones. | hecho (2026-12-20) |
| S6 | Registro de ejecuciones y medidas (INV-5, INV-8): esquema, validación y `gvmc runs`. | hecho (2026-12-20) |
| T1 | Contrato de tipo de modelo (fuente de datos, verificador, entrenador, servidor) y de caso; guardas de INV-11 (el núcleo no importa de tipos ni casos) e INV-12 (sin verificador no hay tipo). | hecho (2026-12-20) |

## `0.2.0` «Aula I: un modelo desde cero»

Un modelo diminuto entrenado en la CPU de la Deck, pieza a pieza. Cada tarea deja una lección en `docs/aula/`.

| Id | Tarea | Estado |
|---|---|---|
| A1 | Tokenizador a mano: bytes y BPE; qué es un token y por qué importa para el código. | hecho (2026-12-21) |
| A2 | Transformer mínimo: embeddings, atención, bloques; cada parte con su prueba. | hecho (2026-12-21) |
| A3 | Entrenarlo en la CPU de la Deck con código de licencia permisiva: curva de pérdida, tiempo, °C y W. | pendiente |
| A4 | Muestreo: temperatura, top-k y top-p; qué cambia en lo que escribe. | pendiente |
| A5 | Lección puente: qué separa este modelo de uno de 9B (parámetros, contexto, memoria, datos). | pendiente |
| T2 | El modelo diminuto pasa por la mesa como su primer tipo: conjunto, receta, ejecución y medida registrados con el contrato de T1. | pendiente |
| S8 | Barrido de leves de `contract.py`: `callable()` admite una clase, `validate_case` no comprueba que el tipo pasara por `admit` y lanza `TypeError` con un `type_name` no hashable. | pendiente |

## `0.3.0` «Medición: la línea base por rol»

Cuánto rinde y cuánto cuesta hoy cada rol en la Deck, y cuál merece modelo propio primero. Requiere Q-4 respondida.

| Id | Tarea | Estado |
|---|---|---|
| B1 | Correr desde aquí los bancos de `gvc` por rol (`bench gate`, `worker`, `reviewer`, `role`) sobre un modelo dado y leer sus registros, sin modificar `gvc`. | pendiente |
| B2 | Medida de servicio en la Deck: tok/s de lectura y de generación, carga, memoria mínima, °C y W, por modelo y perfil. | pendiente |
| B3 | Margen de ruido: la misma medida repetida, para saber qué diferencia cuenta. | pendiente |
| B4 | Reserva congelada por rol: tareas que el entrenamiento nunca verá; la del revisor, con bugs reales y no solo sembrados. | pendiente |
| B5 | Candidatas a tronco: criterios (INV-7, pesos originales, convertible a GGUF con el motor fijado, cabe en la Deck) y medida de cada una, de 2B a 9B, más una de 12-14B nativa para ver el techo. | pendiente |
| P5 | Comprobar si el motor cambia de adaptador en caliente en la Deck (`ADAPTER` de Ollama, `--lora` de llama.cpp, con Vulkan) y cuánto tarda, o si hay que fusionar y recargar. | pendiente |
| B6 | Línea base de cada rol registrada, con la mejor variante sin ajustar (INV-10). | pendiente |
| B7 | Análisis de fallos por rol (formato, alcance, bucles, contexto) y elección del primer rol con la regla de entrada del DDD. | pendiente |

## `0.4.0` «Paquete: exprimir la Deck»

La familia sin pesos propios: lo que se gana solo con servir bien el tronco.

| Id | Tarea | Estado |
|---|---|---|
| P1 | Formato del paquete de modelo y de la familia: base y su huella, adaptador, cuantización, Modelfile, perfil de servicio, evidencia (Q-5). | pendiente |
| P2 | Convertir y cuantizar: de pesos originales a GGUF y a varias cuantizaciones; calidad, velocidad y memoria de cada una en la Deck. | pendiente |
| P3 | Perfil de servicio: barrido de contexto, capas en la iGPU, caché, hilos y límite de potencia; el mejor punto. | pendiente |
| P4 | Modelfile (plantilla, sistema, parámetros) y `gvmc build`: crea en Ollama un paquete `galivelop-<rol>`. | pendiente |
| P7 | La familia servida: un tronco y el cambio de rol (adaptador en caliente o modelos fusionados, según P5), con el coste del cambio medido. | pendiente |
| I1 | El paquete del primer rol, aún sin adaptador, pasa `gvc bench gate` y no pierde frente a su línea base. | pendiente |

## `0.5.0` «Datos del primer rol»

Ejemplos verificados, suficientes y de procedencia limpia. Requiere Q-1, Q-2 y Q-7 respondidas.

| Id | Tarea | Estado |
|---|---|---|
| C1 | Registro de fuentes con procedencia y licencia, lista de fuentes prohibidas y el script que valida un conjunto contra él (INV-2). | pendiente |
| C2 | Formato de ejemplo: la entrada tal como la ve el modelo en su consumidor, la salida, el verificador y la procedencia. | pendiente |
| C3 | Banco de tareas de trabajo: minadas de repos con licencia permisiva y generadas por mutación, cada una con su check. | pendiente |
| C4 | Fábrica de ejemplos del primer rol: para el revisor, diffs con bugs sembrados y su etiqueta; para el worker, intentos de un modelo abierto de los que solo se guardan los que pasan el check. | pendiente |
| C5 | Datasets abiertos con licencia que lo permite, filtrados y convertidos al formato de ejemplo. | pendiente |
| C6 | Conjuntos de entrenamiento, desarrollo y reserva congelados y disjuntos (INV-3); informe de tamaño frente al objetivo de 1 000 ejemplos verificados. | pendiente |

## `0.6.0` «Aula II: el circuito entero en pequeño»

Dato → adaptador → GGUF → medida, con un modelo de ≤ 1,5B, antes de gastar una GPU.

| Id | Tarea | Estado |
|---|---|---|
| A6 | Lección LoRA: qué es un adaptador, rango y capas, hecho a mano sobre el modelo de `0.2.0`. | pendiente |
| E1 | Receta y trabajo de entrenamiento portable: el mismo guion en la CPU de la Deck o en una GPU ajena; deja su ejecución registrada. | pendiente |
| E2 | Adaptador de un modelo de ≤ 1,5B de extremo a extremo, en la CPU de la Deck si la medida de A3 dice que cabe. | pendiente |
| E3 | Puerta de comparación (`gvmc compare`): veredicto de un candidato frente a la línea base, con margen de ruido y regresiones nuevas (INV-4). | pendiente |
| P6 | El empaquetado se niega si la huella de la base no es la del adaptador (INV-6). | pendiente |
| A7 | Lección de cuantización: qué se pierde de f16 a Q4, medido sobre el modelo pequeño. | pendiente |
| A8 | Lección de cirugía: duplicar y quitar capas de un modelo pequeño y medir qué pasa. | pendiente |

## `0.7.0` «El primer modelo de rol»

Un `galivelop-<rol>` con pesos propios, medido contra su línea base.

| Id | Tarea | Estado |
|---|---|---|
| E4 | Entorno de GPU ajena (según Q-2): guion reproducible; datos y adaptador viajan sin pasar por git. | pendiente |
| E5 | QLoRA del tronco elegido con el conjunto de `0.5.0`: ejecución registrada, checkpoints fuera del repo. | pendiente |
| E6 | Exportar a GGUF, cuantizar y empaquetar: candidato `galivelop-<rol>` `0.7.0`. | pendiente |
| B8 | Veredicto en la Deck sobre el conjunto de desarrollo: frente a la base y frente a su mejor variante sin ajustar. | pendiente |

## `0.8.0` «Mejorar y clonar»

El ciclo de mejora sobre el primer rol y la misma receta para el segundo.

| Id | Tarea | Estado |
|---|---|---|
| B9 | Análisis de fallos del candidato: qué sigue fallando y qué datos faltan. | pendiente |
| C7 | Segunda tanda de datos dirigida a esos fallos, con salidas verificadas del propio candidato. | pendiente |
| E7 | Barrido de hiperparámetros y de tamaño de tronco: ¿un modelo de 4B ajustado iguala al de 9B sin ajustar? | pendiente |
| E8 | DPO con pares «pasa / no pasa», si los datos alcanzan. | pendiente |
| E9 | Clonar la receta para el segundo rol: sus datos, su adaptador y su veredicto; apuntar qué hubo que cambiar. | pendiente |
| B10 | Candidato final de cada rol elegido por medida sobre el conjunto de desarrollo; la reserva sigue sin tocar. | pendiente |

## `0.9.0` «El segundo caso»

Otro tipo de modelo, en pequeño, con un verificador que no son tests. Requiere Q-9 respondida.

| Id | Tarea | Estado |
|---|---|---|
| T3 | Enchufar el segundo tipo de modelo con sus cuatro piezas sin tocar el núcleo; lo que obligue a tocarlo se apunta y se arregla en el núcleo. | pendiente |
| T4 | Segundo caso de punta a punta: línea base, modelo, veredicto en la Deck e informe de qué se reutilizó y qué no. | pendiente |
| D4 | Guía «crear un modelo en la mesa»: de los datos al paquete, orden por orden, y cómo clonar uno existente. | pendiente |

## `0.10.0` «Candidata a publicación»

Todo lo que rodea a los modelos: papeles, integración y la medida final. Se publica la forma de hacerlos, no los pesos.

| Id | Tarea | Estado |
|---|---|---|
| B11 | Medida final sobre la reserva en la Deck, por rol: calidad en español y en inglés, servicio y prueba a potencia limitada. | pendiente |
| B12 | Prueba en uso real: tareas reales de un repo Galivelop con `gvc` y los modelos de rol. | pendiente |
| R1 | Ficha de cada modelo en inglés y español: base, licencia, datos, medidas y límites. | pendiente |
| R2 | Cada modelo se rehace desde el repo: receta, huellas de base y de conjuntos y la orden que lo genera en local; los pesos no salen de la máquina (DEC-14). | pendiente |
| I2 | Petición de `gvsd` a `galivelop-developer`: entrada del perfil `steam-deck` y celdas del catálogo con su evidencia (`gvc bench propose`). | pendiente |
| I3 | Petición de `gvsd` a `galivelop-models`: entrada de cada modelo con su `base`, variantes, licencia y huellas. | pendiente |
| I4 | Evidencia para `gve`: ejecuciones en `gve.agent-run/1` y su comparación antes/después. | pendiente |

## `1.0.0` «MVP: la mesa probada»

Fin de la beta.

| Id | Tarea | Estado |
|---|---|---|
| R3 | Criterio de aceptación (Q-4) cumplido y registrado con sus veredictos. | pendiente |
| R4 | Paquetes `1.0.0` generados en local desde el repo y el modelo de rol elegible en `gvc` en la Steam Deck; tag `v1.0.0`. | pendiente |
| R5 | Retro de la beta: qué peldaños rindieron, qué se reutilizó entre casos y qué modelo va después. | pendiente |
