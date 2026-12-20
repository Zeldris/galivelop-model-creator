# Roadmap de galivelop-model-creator

> El orden de entrega, por versiones, de `0.0.0` a `1.0.0`. El porqué de cada peldaño está en el [DDD](ddd.md);
> cómo viaja el trabajo por las ramas, en [`branches.md`](branches.md). Estado: **borrador pendiente de aprobación
> de la persona** (2026-12-20, tarea D2).

## Identificadores

Cada tarea tiene un id «letra de bloque + número» (`B4`), que no se reutiliza ni se renumera. El número crece dentro
del bloque aunque la tarea caiga en otra versión.

| Letra | Bloque | Contexto del DDD |
|---|---|---|
| `S` | Esqueleto y flujo de trabajo | — |
| `D` | Diseño y documentación | — |
| `A` | Aula: lecciones | Aula |
| `B` | Banco y medición | Medición |
| `C` | Conjuntos de datos | Datos |
| `E` | Entrenamiento | Entrenamiento |
| `P` | Paquete y servicio | Paquete |
| `I` | Integración con los vecinos | Publicación |
| `R` | Publicación | Publicación |

Las invariantes del DDD son `INV-n`, sus decisiones `DEC-n` y las preguntas `Q-n`: no son tareas.

## Regla de versiones

- Semver. **Todo `0.x` es beta**; `1.0.0` es el MVP: el modelo `galivelop-coder`.
- Cada versión tiene su rama `version/X.Y.Z` y se cierra cuando todas sus tareas están `hecho` o `descartada`; entonces
  va a `main` por pull request y el merge lleva el tag `vX.Y.Z`.
- Estados: `pendiente`, `en curso`, `hecho`, `descartada`. Una tarea se marca con
  `python3 .claude/gw/scripts/roadmap.py done <id>`.
- La versión del taller y la del modelo van juntas hasta `1.0.0`: el paquete `galivelop-coder` que sale de la versión
  `0.7.0` es `galivelop-coder` `0.7.0`.
- **Una versión puede cerrar con un «no».** Si una medida dice que un peldaño no da lo esperado (el LoRA en CPU no cabe,
  el ajuste no gana), la tarea se cierra con la medida y la siguiente versión se replantea con la persona.

## `0.0.0` «Diseño»

El problema planteado y el flujo montado. Sin código.

| Id | Tarea | Estado |
|---|---|---|
| S1 | Instalar Galivelop-workflow v0.11.0 (`gw-init`): repo público, `main` y `version/0.0.0`, licencia dual, README. | hecho (2026-12-20) |
| D1 | DDD: propósito, viabilidad en la Steam Deck, contextos, modelo, procedencia de datos, invariantes, vecinos. | hecho (2026-12-20; borrador; lo aprueba la persona en D3) |
| D2 | Roadmap por versiones de `0.0.0` a `1.0.0`. | hecho (2026-12-20; borrador; lo aprueba la persona en D3) |
| D3 | La persona aprueba el DDD y el roadmap y responde a las preguntas Q-1 a Q-5. | pendiente |

## `0.1.0` «Esqueleto»

Dónde poner código, tests y registros sin que entre un peso en git.

| Id | Tarea | Estado |
|---|---|---|
| S2 | Paquete Python `gvmc` con `uv` (orden `gvmc`, `--version`), tests y su orden en el check y en el CI. | pendiente |
| S3 | Guarda de INV-1: un script del check rechaza pesos, datasets y checkpoints versionados (extensión y tamaño). | pendiente |
| S4 | Carpeta de datos fuera del repo (pesos, conjuntos, ejecuciones): disposición y `gvmc paths`. | pendiente |
| S5 | Inventario de la máquina (`gvmc machine`): CPU, memoria, Vulkan, motores instalados y sus versiones. | pendiente |
| S6 | Registro de ejecuciones y medidas (INV-5, INV-8): esquema, validación y `gvmc runs`. | pendiente |

## `0.2.0` «Aula I: un modelo desde cero»

Un modelo diminuto entrenado en la CPU de la Deck, pieza a pieza. Cada tarea deja una lección en `docs/aula/`.

| Id | Tarea | Estado |
|---|---|---|
| A1 | Tokenizador a mano: bytes y BPE; qué es un token y por qué importa para el código. | pendiente |
| A2 | Transformer mínimo: embeddings, atención, bloques; cada parte con su prueba. | pendiente |
| A3 | Entrenarlo en la CPU de la Deck con código de licencia permisiva: curva de pérdida, tiempo, °C y W. | pendiente |
| A4 | Muestreo: temperatura, top-k y top-p; qué cambia en lo que escribe. | pendiente |
| A5 | Lección puente: qué separa este modelo de uno de 9B (parámetros, contexto, memoria, datos). | pendiente |

## `0.3.0` «Medición: la línea base»

Cuánto rinde hoy la mejor base en la Deck, en calidad y en coste, y en qué falla. Requiere Q-4 respondida.

| Id | Tarea | Estado |
|---|---|---|
| B1 | Correr desde aquí los bancos de `gvc` (`bench gate`, `bench worker`) sobre un modelo dado y leer sus registros, sin modificar `gvc`. | pendiente |
| B2 | Medida de servicio en la Deck: tok/s de lectura y de generación, carga, memoria mínima, °C y W, por modelo y perfil. | pendiente |
| B3 | Margen de ruido: la misma medida repetida, para saber qué diferencia cuenta. | pendiente |
| B4 | Conjunto de reserva congelado: tareas que el entrenamiento nunca verá, con su huella. | pendiente |
| B5 | Candidatas a base: criterios (INV-7, pesos originales, convertible a GGUF con el motor fijado, cabe en la Deck) y medida de cada una. | pendiente |
| B6 | Línea base elegida y registrada, con la mejor variante sin ajustar (INV-10). | pendiente |
| B7 | Análisis de fallos de la base: formato, alcance, bucles, contexto. De aquí sale qué debe aprender el modelo. | pendiente |

## `0.4.0` «Paquete: exprimir la Deck»

`galivelop-coder` beta sin pesos propios: lo que se gana solo con servirlo bien.

| Id | Tarea | Estado |
|---|---|---|
| P1 | Formato del paquete de modelo: base y su huella, adaptador, cuantización, Modelfile, perfil de servicio, evidencia. | pendiente |
| P2 | Convertir y cuantizar: de pesos originales a GGUF y a varias cuantizaciones; calidad, velocidad y memoria de cada una en la Deck. | pendiente |
| P3 | Perfil de servicio: barrido de contexto, capas en la iGPU, caché, hilos y límite de potencia; el mejor punto. | pendiente |
| P4 | Modelfile (plantilla, sistema, parámetros) y `gvmc build`: crea `galivelop-coder` en Ollama desde un paquete. | pendiente |
| P5 | Comprobar si el motor sirve adaptadores en la Deck (`ADAPTER` de Ollama, `--lora` de llama.cpp, con Vulkan) o hay que fusionarlos. | pendiente |
| I1 | `galivelop-coder` `0.4.0` pasa `gvc bench gate`; propuesta de entrada en el perfil `steam-deck` de `gvc` (la aplica la persona). | pendiente |

## `0.5.0` «Datos»

Ejemplos verificados, suficientes y de procedencia limpia. Requiere Q-1 y Q-2 respondidas.

| Id | Tarea | Estado |
|---|---|---|
| C1 | Registro de fuentes con procedencia y licencia, lista de fuentes prohibidas y el script que valida un conjunto contra él (INV-2). | pendiente |
| C2 | Formato de ejemplo: la entrada tal como la ve el modelo en `gvc`, la salida, el verificador y la procedencia. | pendiente |
| C3 | Banco de tareas de trabajo: minadas de repos con licencia permisiva y generadas por mutación, cada una con su check. | pendiente |
| C4 | Fábrica de trazas: `gvc` con un modelo abierto sobre esas tareas, varios intentos, y se guardan solo los que pasan el check. | pendiente |
| C5 | Datasets abiertos con licencia que lo permite, filtrados y convertidos al formato de ejemplo. | pendiente |
| C6 | Conjuntos de entrenamiento, desarrollo y reserva congelados y disjuntos (INV-3); informe de tamaño frente al objetivo de 1 000 ejemplos verificados. | pendiente |

## `0.6.0` «Aula II: el circuito entero en pequeño»

Dato → adaptador → GGUF → medida, con un modelo de ≤ 1,5B, antes de gastar una GPU.

| Id | Tarea | Estado |
|---|---|---|
| A6 | Lección LoRA: qué es un adaptador, rango y capas, hecho a mano sobre el modelo de `0.2.0`. | pendiente |
| E1 | Receta y trabajo de entrenamiento portable: el mismo guion en la CPU de la Deck o en una GPU ajena; deja su ejecución registrada. | pendiente |
| E2 | LoRA de un modelo de ≤ 1,5B de extremo a extremo, en la CPU de la Deck si la medida de A3 dice que cabe. | pendiente |
| E3 | Puerta de comparación (`gvmc compare`): veredicto de un candidato frente a la línea base, con margen de ruido y regresiones nuevas (INV-4). | pendiente |
| P6 | El empaquetado se niega si la huella de la base no es la del adaptador (INV-6). | pendiente |
| A7 | Lección de cuantización: qué se pierde de f16 a Q4, medido sobre el modelo pequeño. | pendiente |

## `0.7.0` «Entrenamiento: el primer ajuste»

Un `galivelop-coder` con pesos propios, medido contra la línea base.

| Id | Tarea | Estado |
|---|---|---|
| E4 | Entorno de GPU ajena (según Q-2): guion reproducible; datos y adaptador viajan sin pasar por git. | pendiente |
| E5 | QLoRA de la base elegida con el conjunto de `0.5.0`: ejecución registrada, checkpoints fuera del repo. | pendiente |
| E6 | Exportar a GGUF, cuantizar y empaquetar: candidato `galivelop-coder` `0.7.0`. | pendiente |
| B8 | Veredicto en la Deck sobre el conjunto de desarrollo: frente a la base y frente a su mejor variante sin ajustar. | pendiente |

## `0.8.0` «Iteración»

Cerrar los fallos medidos del candidato.

| Id | Tarea | Estado |
|---|---|---|
| B9 | Análisis de fallos del candidato: qué sigue fallando y qué datos faltan. | pendiente |
| C7 | Segunda tanda de datos dirigida a esos fallos, con trazas verificadas del propio candidato. | pendiente |
| E7 | Barrido de hiperparámetros y de tamaño de base: ¿un modelo de 4B ajustado iguala al de 9B sin ajustar? | pendiente |
| E8 | DPO con pares «pasa / no pasa», si los datos alcanzan. | pendiente |
| B10 | Candidato final elegido por medida sobre el conjunto de desarrollo; la reserva sigue sin tocar. | pendiente |

## `0.9.0` «Candidata a publicación»

Todo lo que rodea al modelo: papeles, integración y la medida final.

| Id | Tarea | Estado |
|---|---|---|
| B11 | Medida final sobre la reserva en la Deck: pass^3 en español y en inglés, servicio y prueba a potencia limitada. | pendiente |
| B12 | Prueba en uso real: tareas reales de un repo Galivelop con `gvc` y `galivelop-coder`. | pendiente |
| R1 | Ficha de modelo en inglés y español: base, licencia, datos, medidas y límites. | pendiente |
| R2 | Pesos publicados con revisión fijada (según Q-3). | pendiente |
| I2 | Propuesta para `gvc`: entrada del perfil `steam-deck` y celdas del catálogo con su evidencia (`gvc bench propose`). | pendiente |
| I3 | Propuesta para `gmod`: entrada del modelo con su `base`, variantes, licencia y huellas. | pendiente |
| I4 | Evidencia para `gve`: ejecuciones en `gve.agent-run/1` y su comparación antes/después. | pendiente |
| D4 | Guía «rehacer `galivelop-coder` desde cero»: de los datos al paquete, orden por orden. | pendiente |

## `1.0.0` «MVP: galivelop-coder»

Fin de la beta.

| Id | Tarea | Estado |
|---|---|---|
| R3 | Criterio de aceptación (Q-4) cumplido y registrado con su veredicto. | pendiente |
| R4 | `galivelop-coder` `1.0.0` publicado y elegible en `gvc` en la Steam Deck; tag `v1.0.0`. | pendiente |
| R5 | Retro de la beta: qué peldaños rindieron y qué modelo a medida va después. | pendiente |
