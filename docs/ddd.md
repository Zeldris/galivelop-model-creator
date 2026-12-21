# DDD de galivelop-model-creator

> Diseño del dominio (tarea D1). Segunda redacción, 2026-12-20, tras el análisis con la persona: **el producto es la
> mesa**, no un modelo. Aprobado por la persona el 2026-12-20 (tarea D3). El orden de entrega está en [`roadmap.md`](roadmap.md);
> el vocabulario, en [`GLOSSARY.md`](../GLOSSARY.md); lo que queda por decidir, en [`questions.md`](questions.md).

## 1. Propósito

**Una mesa para crear modelos de cualquier tipo para cualquier repo Galivelop**, y para aprender cómo funcionan mientras
se construyen. Un modelo hecho en la mesa:

- está **adaptado** a quien lo usa (un rol de un flujo de trabajo, una búsqueda, una voz narrativa);
- **exprime la máquina** donde corre; la primera es la Steam Deck;
- **se sigue mejorando** con lo que deja su uso, y **se clona**: otro modelo es la misma receta con otros datos y otro
  verificador.

**El repo contiene la forma de generar, no lo generado** (persona, 2026-12-20). Aquí viven el código, las recetas, las
lecciones y los documentos; los modelos y todo lo que sale de una orden (pesos, adaptadores, GGUF, conjuntos,
checkpoints, ejecuciones) viven en local, en la carpeta de datos de cada máquina, y se rehacen con lo que hay aquí.

El **primer caso** son los modelos de desarrollo para el flujo de `galivelop-developer` (`gvc`), uno por rol. Se elige
primero porque el código tiene el mejor verificador que existe, los tests; si la mesa no funciona ahí, no funciona en
ningún sitio. El nombre `galivelop-coder` se abandona: no es un modelo, es una familia.

## 2. Qué significa crear un modelo

Siete niveles, de menos a más «propio». La mesa tiene que servir para los seis primeros.

| Nivel | Qué se cambia | Qué se consigue | Coste |
|---|---|---|---|
| 1. Adaptador (LoRA) | Se añade menos del 1 % de pesos a una base | Hábitos: un formato, un estilo, ceñirse al encargo | Horas en una GPU gratuita |
| 2. Ajuste completo | Todos los pesos de la base | Cambios más hondos, con riesgo de que olvide lo que sabía | GPU grande alquilada; cabe bien hasta 1-2B |
| 3. Preentrenamiento continuado | La base sigue leyendo material en bruto | Conocimiento de un dominio | Como el 2, con muchos más datos |
| 4. Destilación | Un alumno pequeño imita a un maestro abierto | Un modelo pequeño y rápido en una tarea | Nube para generar y GPU para entrenar |
| 5. Cirugía | Quitar o duplicar capas, fusionar, cambiar vocabulario | Otro tamaño; por sí sola no mejora nada | Barata, de resultado incierto |
| 6. Desde cero, pequeño y estrecho | Todo: arquitectura, tokenizador y datos | Una tarea estrecha bien hecha, con pesos 100 % propios | De la CPU de la Deck a unos 100 € |
| 7. Desde cero, generalista | Todo | Lo que hace hoy una base de 9B | Fuera de alcance |

- **El 7 queda fuera** porque seguir instrucciones abiertas y razonar sobre código cualquiera aparece con la escala: la
  familia Qwen2.5-Coder declara más de 5,5 billones de tokens de preentrenamiento
  ([informe técnico](https://arxiv.org/abs/2409.12186)).
- **El 6 es real**: el proyecto público [nanochat](https://github.com/karpathy/nanochat) entrena desde cero un modelo de
  chat pequeño en unas 4 horas de 8 GPU, por unos 100 $. Conversa, pero no sirve como agente de código.
- **Agrandar una base (nivel 5) no la mejora**: las capas duplicadas no traen conocimiento nuevo y hay que
  reentrenarlas; en la Deck, además, un 12B deja sin memoria y va más lento.
- **Lo que perdura y es propio no son los pesos**: son los datos verificados, el verificador y la receta. Las bases
  pequeñas mejoran cada pocos meses; cuando sale una mejor se le vuelve a aplicar todo.

### 2.1 La primera máquina (medido)

Steam Deck LCD: APU AMD Van Gogh (Zen 2, 4 núcleos y 8 hilos), 16 GB de memoria unificada, iGPU por Vulkan (RADV), sin
CUDA. Cifras medidas por `galivelop-developer` en esta máquina (sus registros `n24*`, 2026-11-26 a 28):

| Modelo | Generación | Memoria | Calor y potencia |
|---|---|---|---|
| `qwen3.5:9b` Q4_K_M, contexto 16k | ≈ 10,5 tok/s; lectura ≈ 158 tok/s (calculada) | pesos 4,6 GiB en la iGPU; `MemAvailable` baja a 2,5 GiB | 90,5 °C, 17 W |
| `qwen2.5:1.5b` Q4_K_M | ≈ 48 tok/s | `MemAvailable` mínima 8,7 GiB | 74 °C, 15 W |

La puerta de `gvc` exige ≥ 5 tok/s y ≤ 20 minutos por intento. **9B es el techo práctico; el margen está en velocidad y
memoria.** La Deck sirve y mide cualquier modelo de ese tamaño y entrena los diminutos (nivel 6, en CPU). El ajuste de una
base de 4-9B pide una GPU de 12-16 GB: se hace fuera y vuelve como GGUF.

### 2.2 Riesgos

1. **Que el ajuste no gane a la base.** La investigación de `galivelop-developer` (2026-11-21) concluye que la mayor
   parte de la calidad de un agente pequeño viene del arnés y la verificación, no de los pesos. Un intento anterior de
   ajuste en otro proyecto Galivelop (317 ejemplos, una T4 gratuita) se descartó porque el resultado no servía: tenía
   pocos datos y no dejó ninguna métrica numérica. Por eso **se mide antes de entrenar** y un candidato solo se publica
   si gana (INV-4).
2. **Los datos.** Hacen falta cientos o miles de ejemplos verificados por modelo; hoy hay unas pocas decenas de
   ejecuciones registradas de `gvc`. Hay que fabricarlos, con una restricción seria de procedencia (sección 7).
3. **El verificador fuera del código.** Un narrador o una búsqueda no tienen tests. Cada tipo de modelo nuevo trae
   este problema, y el caso de desarrollo no lo resuelve; por eso hay un segundo caso distinto antes de `1.0.0`.
4. **Generalizar con un solo caso.** Con uno, cualquier abstracción de la mesa es una apuesta.

## 3. Lenguaje del dominio

Los términos viven en [`GLOSSARY.md`](../GLOSSARY.md) («Términos del proyecto») y solo allí. Los que sostienen el diseño:
**mesa**, **tipo de modelo**, **caso**, **consumidor**, **familia**, **tronco**, **modelo de rol**, **adaptador**,
**paquete de modelo**, **perfil de servicio**, **receta**, **ejecución**, **ejemplo**, **procedencia**, **conjunto**,
**verificador**, **línea base**, **veredicto**, **ciclo de mejora** y **lección**.

## 4. Contextos acotados

### 4.1 El núcleo de la mesa

Seis contextos que valen para cualquier tipo de modelo y **no nombran a ningún consumidor** (INV-11):

```
   Aula ─────────────(lo aprendido orienta)────────────┐
                                                        ▼
   Datos ──conjuntos──▶ Entrenamiento ──adaptador──▶ Paquete ──candidato──▶ Medición ──veredicto──▶ Publicación
     ▲                                                                         │
     └───────────────(ciclo de mejora: fallos medidos y trazas del uso)────────┘
```

| Contexto | Qué decide | Entra | Sale |
|---|---|---|---|
| **Aula** | Qué se construye a mano para entenderlo. | Una pregunta («¿qué hace la atención?»). | Una lección: código pequeño, medida y texto. |
| **Datos** | Qué puede enseñarse y con qué derecho. | Fuentes, tareas, trazas verificadas. | Conjuntos congelados con huella y procedencia. |
| **Entrenamiento** | Cómo se cambian los pesos. | Receta, conjunto, base con su huella. | Adaptador o pesos, y el registro de la ejecución. |
| **Paquete** | Cómo se sirve en la máquina objetivo. | Base, adaptador (o ninguno), cuantización. | Paquete de modelo con su perfil de servicio. |
| **Medición** | Si un candidato es mejor que la línea base. | Candidato, conjunto de desarrollo o reserva. | Veredicto con sus cifras. |
| **Publicación** | Qué sale de la mesa y con qué papeles. | Candidato con veredicto favorable. | Ficha con receta y huellas para rehacerlo, peticiones a los vecinos. Los pesos se quedan en local. |

### 4.2 Tipos de modelo y casos

Lo específico entra por los bordes. Un **tipo de modelo** se enchufa a la mesa con cuatro piezas:

| Pieza | Pregunta que responde | En el primer caso (rol de `gvc`) | En un tipo sin tests |
|---|---|---|---|
| **Fuente de datos** | ¿De dónde salen los ejemplos? | Trazas de `gvc` y bugs sembrados por mutación. | Pares etiquetados de consulta y documento. |
| **Verificador** | ¿Cómo se sabe que una salida es buena? | El check del repo; el catálogo de bugs. | Una métrica sobre casos etiquetados. |
| **Entrenador** | ¿Cómo se cambian los pesos? | LoRA o QLoRA sobre el tronco. | El suyo. |
| **Servidor** | ¿Cómo se sirve y qué cuesta? | Ollama o llama.cpp con Vulkan. | El suyo. |

Un **caso** es un modelo concreto para un **consumidor**: su tipo, su línea base y su criterio de aceptación. El armazón
(procedencia, conjuntos, recetas, registro, veredicto, ficha) se reutiliza entero; entrenador y servidor, solo entre
modelos de la misma modalidad. Para imagen o voz se reaprovecha, como mucho, el armazón.

### 4.3 Vecinos

Los otros repos Galivelop se leen y se usan como herramientas; **nunca se modifican desde aquí** (INV-9). Lo que se
necesita de ellos se pide con GVSDealer (`gvsd`): una Petición, que acepta la persona en el repo destino.

| Vecino | Relación | Contrato que ya existe |
|---|---|---|
| `galivelop-developer` (`gvc`) | **Consumidor** del primer caso y **proveedor** de bancos y trazas. | Perfil de máquina: `models[]` con `name`, `minAvailableGiB`, `think`. Catálogo de celdas rol × modelo. Bancos por rol: `gvc bench gate`, `worker`, `reviewer`, `role`, `propose`. Trazas `gdev.event/1`. |
| `galivelop-evaluator` (`gve`) | **Da fe** de la evidencia: registra, valida y compara. No ejecuta. | `gve.agent-run/1` (resultado por tarea con `passed`), `gve.taskset/1` (lotes de trabajo y reserva), `gve compare`. |
| `galivelop-models` (`gmod`) | **Cataloga** el modelo. | Modelo con campo `base`; cada variante con origen de huella fija, licencia, bytes y motor. |
| `galivelop-shared-dealer` (`gvsd`) | **Mensajería** entre repos. | Petición, Aviso, Entrega y Buzón; este repo está dado de alta como `model-creator`. |

Reparto: **la mesa fabrica, `gve` da fe, `gmod` cataloga, el consumidor usa.** Falta en los contratos (Q-5): nadie ha
definido el formato de artefacto de modelo que `gvc` pidió a `gve`; `gvc` no tiene plantilla de Modelfile ni usa
adaptadores.

## 5. Modelo

```
TipoDeModelo = fuente de datos + verificador + entrenador + servidor
     │
     ▼
   Caso(consumidor, criterio) ──▶ Familia = Tronco(ModeloBase) + n × Adaptador(rol)
                                                │                     ▲
                                                │                     └──produce── Ejecución ──usa──▶ Receta
                                                ▼                                      └──usa──▶ Conjunto ──▶ Ejemplo ──▶ Procedencia
 PaqueteDeModelo = base + adaptador? + cuantización + plantilla + PerfilDeServicio(máquina)
     │
     ▼
 Candidato ──medido con──▶ Conjunto(desarrollo | reserva) ──▶ Veredicto(frente a LíneaBase) ──▶ FichaDeModelo
```

| Entidad | Identidad | Lo esencial |
|---|---|---|
| **Tipo de modelo** | Nombre (`rol-de-agente`, `embeddings`). | Sus cuatro piezas. Añadir un tipo no toca el núcleo. |
| **Caso** | Consumidor + nombre (`gvc` / `reviewer`). | Tipo, línea base y criterio de aceptación; es lo que se entrega. |
| **Modelo base** | Huella de sus pesos originales (revisión fijada). | Licencia que permite obras derivadas y redistribuirlas; pesos originales disponibles, no solo GGUF. |
| **Familia** | Tronco + máquina. | Un tronco cargado una vez y un adaptador por rol: lo que cabe en una máquina con memoria para un solo modelo. |
| **Ejemplo** | Huella de su contenido. | Entrada **tal como la ve el modelo en su consumidor**, salida esperada, verificador que la aprobó, procedencia. |
| **Conjunto** | Huella de la lista de ejemplos. | Un papel: entrenamiento, desarrollo (elegir) o reserva (el veredicto final). Congelado al crearse. |
| **Receta** | Huella del archivo. | Base, conjunto, hiperparámetros, semilla. Clonar un modelo es copiar su receta y cambiarle datos y verificador. |
| **Ejecución** | Id propio. | Receta, máquina, versiones, duración, curva de pérdida; deja un adaptador o un fallo registrado. |
| **Adaptador** | Huella de sus pesos. | Ligado a la huella exacta de **su** base; no vale para otra. |
| **Perfil de servicio** | Máquina + paquete. | Contexto, capas en la GPU, caché, hilos, límite de potencia; y lo que cuesta: tok/s, memoria, °C, W. |
| **Paquete de modelo** | Nombre y versión (`galivelop-reviewer` `0.7.0`). | Todo lo necesario para servirlo y rehacerlo. Es lo que se publica. |
| **Veredicto** | Candidato + línea base + conjunto. | `gana`, `empata` o `pierde`, con las cifras, el margen de ruido y la máquina. |
| **Lección** | Número y título. | Una pregunta, el código mínimo que la responde, una medida y lo aprendido. |

## 6. Primer caso: modelos de rol para el flujo de desarrollo

Los roles de `gvc` son worker, revisor, orquestador, planificador y ddd. Estado según sus registros de noviembre de 2026
(no es una medida hecha para este diseño: la hace `0.3.0`):

| Rol | Hoy en la Deck | ¿Modelo propio? |
|---|---|---|
| **Revisor** | Sin modelo confirmado; tres probados, ninguno pasó. | **Primer candidato.** Su banco siembra bugs por mutación: los datos se fabrican solos, con etiqueta exacta y sin ningún modelo cerrado. Tarea estrecha: puede bastar un tronco pequeño. |
| **Worker** | `qwen3.5:9b` confirmado; el de 4B se quedó sin editar en el hito H6. | **Segundo.** La ganancia probable es de coste: que un tronco de 4B ajustado al formato de edición haga lo del de 9B. |
| **Planificador y ddd** | El de 9B saca pass^3 del 100 % en sus casos. | No por ahora: sus bancos no dejan margen que demostrar. |
| **Orquestador** | `gvc` no permite orquestador local. | El último: es el que más razonamiento general pide, lo que un ajuste no da. |

«Publicar» y «escribir líneas» no son roles de `gvc`. Publicar es casi todo comprobable por script y no debe ser un
modelo; el autocompletado es un buen candidato a nivel 6, pero solo cuando algo lo consuma.

**Regla de entrada: un rol recibe modelo propio solo si** (1) la línea base falla o es lenta en él, (2) existe un
verificador y (3) sus datos se pueden fabricar con procedencia limpia. Si no, se queda la base con un buen prompt.

**Forma: una familia.** En la Deck cabe un solo modelo de 9B en memoria; un adaptador pesa decenas o cientos de MB.
Un tronco cargado y un adaptador por rol da varios modelos al precio de uno.

**Tres incógnitas sin medir**, que el roadmap adelanta: si el motor cambia de adaptador en caliente con Vulkan en la Deck
(si no, cada rol es un modelo fusionado y hay que cargar y descargar); cuánto margen hay de verdad en cada rol; y si un
revisor entrenado con bugs sembrados detecta bugs reales, lo que exige una reserva con bugs de verdad.

## 7. Procedencia de los datos

Regla heredada de `galivelop-developer` y de las condiciones de uso de los proveedores: **las salidas de modelos cerrados
(Claude, GPT y similares) no son datos de entrenamiento.** Casi todo el código de los repos Galivelop se ha escrito con
Claude Code, así que su historial no puede ser, sin más, lo que un modelo aprende a escribir. Hasta que la persona decida
(Q-1), el diseño toma el camino conservador:

| Fuente | Como objetivo (lo que el modelo aprende a producir) | Como tarea, contexto o verificador |
|---|---|---|
| Etiquetas que pone un programa (un bug sembrado por mutación) | Sí | Sí |
| Trazas de un modelo abierto que **pasan el verificador** | Sí | Sí |
| Datasets abiertos con licencia que lo permite | Sí, con la licencia apuntada | Sí |
| Salidas del propio candidato, verificadas | Sí | Sí |
| Código y textos Galivelop escritos con un modelo cerrado | **No** (Q-1) | Sí: sus tests verifican y sus tareas sirven de reserva |
| Salidas de un modelo cerrado pedidas para entrenar | **Nunca** | No |

El maestro no es un modelo mayor: es **el verificador**. Se generan muchos intentos y solo enseñan los que pasan.

## 8. Invariantes

Cada una se convierte en una comprobación en la versión indicada; hasta entonces es una regla.

| Id | Invariante | Cómo se comprueba | Versión |
|---|---|---|---|
| INV-1 | El repo contiene la forma de generar, no lo generado: ni pesos, ni adaptadores, ni GGUF, ni datasets, ni checkpoints, ni salidas de ejecuciones entran en git; viven en la carpeta de datos local. | Script en el check: extensiones y tamaño de lo versionado. | `0.1.0` |
| INV-2 | Todo ejemplo lleva procedencia y licencia; una fuente prohibida se rechaza. | Validación del conjunto contra el registro de fuentes. | `0.5.0` |
| INV-3 | La reserva no entra en entrenamiento ni en la elección de candidato. | Conjuntos disjuntos por huella; la reserva se mide una vez por candidato final. | `0.5.0` |
| INV-4 | Un candidato solo se publica con veredicto `gana` frente a la línea base, medido en la máquina objetivo y por encima del margen de ruido. | La publicación exige el veredicto de ese mismo paquete. | `0.6.0` |
| INV-5 | Toda ejecución se puede rehacer: receta, huella de datos y de base, semilla y versiones quedan registradas. | Esquema del registro de ejecución; test que lo valida. | `0.1.0` |
| INV-6 | Un adaptador solo se empaqueta con la base de la huella con que se entrenó. | El empaquetado compara huellas y se niega. | `0.6.0` |
| INV-7 | La licencia de la base permite obras derivadas y redistribuirlas, y la ficha lo dice. | Campo obligatorio de la ficha, contrastado con la licencia apuntada. | `0.3.0` |
| INV-8 | Toda cifra publicada dice máquina, fecha, orden y número de repeticiones. | Esquema de las medidas; una cifra suelta en un documento no cuenta. | `0.1.0` |
| INV-9 | Los repos vecinos no se modifican: lo que se necesita de ellos es una Petición de `gvsd` que acepta la persona allí. | Regla del proyecto; la bitácora apunta el id de cada Petición. | `0.0.0` |
| INV-10 | La línea base incluye la mejor variante **sin ajustar** (mejor prompt, mejor perfil): el ajuste compite contra ella. | El veredicto nombra contra qué se midió. | `0.3.0` |
| INV-11 | El núcleo de la mesa no nombra a ningún consumidor ni tipo de modelo: lo específico vive en su tipo y en su caso. | Script en el check: el núcleo no importa de los tipos ni de los casos. | `0.1.0` |
| INV-12 | Un tipo de modelo no entra en la mesa sin verificador. | El contrato del tipo lo exige; sin él, no hay línea base ni veredicto. | `0.1.0` |

## 9. Alcance

**Dentro, hasta `1.0.0`:** la mesa con sus seis contextos; modelos de texto de ≤ 9B para la Steam Deck; niveles de
creación 1 (adaptador) y 6 (desde cero, en el Aula), y los demás como lecciones cuando aporten; conversión a GGUF,
cuantización y plantilla; el primer caso (roles de `gvc`) y un segundo caso de otro tipo, en pequeño.

**Después de `1.0.0`:** más roles y más consumidores; otras máquinas objetivo; ajuste completo, destilación y
preentrenamiento continuado como recetas de la mesa; imagen y voz; entrenamiento por refuerzo con tests.

**Nunca:** entrenar con salidas de modelos cerrados; versionar nada generado (pesos, datos, ejecuciones); modificar los repos vecinos; publicar una
cifra sin su medida; un modelo sin verificador.

## 10. Escalera de hitos

Cada peldaño se sube solo si el anterior deja una medida. El detalle por tareas está en el [roadmap](roadmap.md).

| Versión | Peldaño | Qué demuestra |
|---|---|---|
| `0.0.0` | Diseño | Que el problema está bien planteado y sus riesgos, a la vista. |
| `0.1.0` | Esqueleto de la mesa | Que hay dónde enchufar un tipo de modelo, con sus registros y sin un peso en git. |
| `0.2.0` | Aula I | Que se entiende un modelo: uno diminuto, desde cero, en la Deck y por la mesa. |
| `0.3.0` | Línea base por rol | Cuánto rinde y cuánto cuesta hoy cada rol, qué rol va primero y si el motor cambia de adaptador. |
| `0.4.0` | Paquete | Lo que da exprimir el servicio sin tocar pesos, y la familia servida en la Deck. |
| `0.5.0` | Datos | Que hay ejemplos verificados, suficientes y limpios, para el primer rol. |
| `0.6.0` | Aula II | El circuito entero (dato → adaptador → GGUF → medida) con un modelo pequeño. |
| `0.7.0` | Primer modelo de rol | Un modelo con pesos propios, medido contra su línea base. |
| `0.8.0` | Mejorar y clonar | Que el ciclo de mejora sube el modelo y que la receta se clona para un segundo rol. |
| `0.9.0` | Segundo caso | Que la mesa sirve para otro tipo de modelo, con un verificador que no son tests. |
| `0.10.0` | Candidata | Papeles, peticiones a los vecinos y la medida final sobre la reserva. |
| `1.0.0` | MVP | La mesa probada de punta a punta: un modelo de rol que gana a su línea base en la Deck y un segundo caso de otro tipo. |

## 11. Decisiones

| Id | Fecha | Decisión | De quién |
|---|---|---|---|
| DEC-1 | 2026-12-20 | Ramas: rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). | Persona |
| DEC-2 | 2026-12-20 | Versiones `0.0.0` a `1.0.0`; todo `0.x` es beta. | Persona |
| DEC-3 | 2026-12-20 | Repo público; licencia dual (MIT el código, CC BY-NC-SA 4.0 el contenido); ids «letra de bloque + número»; skills propias `gvmc-`. | Persona |
| DEC-4 | 2026-12-20 | **El producto es la mesa**: crea modelos de cualquier tipo para cualquier repo. Sustituye a «no se entrena desde cero». | Persona |
| DEC-5 | 2026-12-20 | El primer caso son modelos de desarrollo por rol para el flujo de `gvc`; se abandona el nombre `galivelop-coder`. | Persona |
| DEC-6 | 2026-12-20 | Antes de `1.0.0` hay un segundo caso de otro tipo, en pequeño, para no generalizar con uno solo. | Persona |
| DEC-7 | 2026-12-20 | GVSDealer (`gvsd`) activado para pedir y recibir de otros repos. | Persona |
| DEC-8 | 2026-12-20 | La Deck sirve y mide; el ajuste de 4-9B se hace en una GPU ajena con un trabajo portable. | Propuesta |
| DEC-9 | 2026-12-20 | Se mide antes de entrenar, y la línea base incluye la mejor variante sin ajustar. | Propuesta |
| DEC-10 | 2026-12-20 | Forma del primer caso: una familia (un tronco y un adaptador por rol), con paquetes `galivelop-<rol>`. | Propuesta |
| DEC-11 | 2026-12-20 | Un rol recibe modelo propio solo con la regla de entrada de la sección 6; qué rol va primero lo decide la medida de `0.3.0`. | Propuesta |
| DEC-12 | 2026-12-20 | El tronco se elige por medida, no por nombre, entre las bases que cumplen INV-7. | Propuesta |
| DEC-13 | 2026-12-20 | El verificador es el maestro: solo enseña lo que pasa una comprobación (sección 7). | Propuesta |
| DEC-14 | 2026-12-20 | Los modelos viven en local: el repo solo contiene la forma de generarlos, nunca lo generado (INV-1). Responde a Q-3. | Persona |
| DEC-15 | 2026-12-21 | En el aula, PyTorch es solo la calculadora de matrices: cada pieza del transformer diminuto tiene su `forward` y su `backward` escritos a mano, y `torch.autograd` solo se usa en los tests, para comprobarlos. CPU ahora (A3); el mismo código corre en GPU cambiando el dispositivo (E1). | Persona |

La persona aprobó este documento el 2026-12-20 (tarea D3): las propuestas quedan firmes.

## 12. Preguntas abiertas

En [`questions.md`](questions.md), cada una con su recomendación: **Q-1** datos escritos con modelos cerrados, **Q-2**
dónde se entrena, **Q-4** el criterio de aceptación del MVP, **Q-5** quién
define el formato de artefacto de modelo, **Q-7** presupuesto de cómputo y **Q-9** cuál es el segundo caso. Ninguna
bloquea `0.1.0` ni `0.2.0`; Q-4 se cierra antes de `0.3.0`; Q-1, Q-2 y Q-7, antes de `0.5.0`; Q-9, antes de `0.9.0`.
