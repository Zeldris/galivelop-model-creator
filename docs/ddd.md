# DDD de galivelop-model-creator

> Diseño del dominio. Estado: **borrador pendiente de aprobación de la persona** (2026-12-20, tarea D1).
> El orden de entrega está en [`roadmap.md`](roadmap.md); el vocabulario, en [`GLOSSARY.md`](../GLOSSARY.md);
> las preguntas que este diseño deja abiertas, en [`questions.md`](questions.md).

## 1. Propósito

Un taller con dos fines que se alimentan entre sí:

1. **Aprender** cómo funciona un modelo de lenguaje construyendo cada pieza a pequeña escala (tokenizador, atención,
   entrenamiento, muestreo, adaptadores, cuantización) y dejando escrito lo aprendido.
2. **Crear modelos a medida** para los repos Galivelop, cada uno con evidencia de que mejora a lo que ya había.

El primer modelo, y el MVP (`1.0.0`), es **`galivelop-coder`**: un modelo de código que corre en la Steam Deck y que el
agente de programación local de `galivelop-developer` (`gvc`) puede elegir como uno más.

## 2. ¿Es posible?

**Sí, con una condición sobre qué significa «crear»: se adapta un modelo abierto pequeño, no se entrena uno desde cero.**

### 2.1 La máquina (medido)

Steam Deck LCD: APU AMD Van Gogh (Zen 2, 4 núcleos y 8 hilos), 16 GB de memoria unificada, iGPU por Vulkan (RADV), sin
CUDA. Cifras ya medidas por `galivelop-developer` en esta máquina (sus registros `n24*`, 2026-11-26 a 28):

| Modelo | Generación | Memoria | Calor y potencia |
|---|---|---|---|
| `qwen3.5:9b` Q4_K_M, contexto 16k | ≈ 10,5 tok/s; lectura ≈ 158 tok/s (calculada) | pesos 4,6 GiB en la iGPU; `MemAvailable` baja a 2,5 GiB | 90,5 °C, 17 W |
| `qwen2.5:1.5b` Q4_K_M | ≈ 48 tok/s | `MemAvailable` mínima 8,7 GiB | 74 °C, 15 W |

Una tarea pequeña de la escalera de `gvc` (H1) le cuesta al modelo de 9B unos 11 minutos de generación. La puerta de
`gvc` exige ≥ 5 tok/s y ≤ 20 minutos por intento. **Hay más margen en velocidad y memoria que en tamaño de modelo:** 9B
es el techo práctico de esta máquina.

### 2.2 Qué se puede y qué no

| Camino | ¿En la Deck? | Veredicto |
|---|---|---|
| Entrenar desde cero un modelo de código útil | No | Fuera de alcance: pide órdenes de magnitud más de datos y cómputo. |
| Entrenar desde cero un modelo diminuto (millones de parámetros) | Sí, en CPU | Es el **Aula**: no sirve para programar, sirve para entender. |
| Ajustar con LoRA un modelo de ≤ 1,5B | Por medir (CPU) | Experimento de `0.6.0`; no se cuenta con él hasta medirlo. |
| Ajustar con QLoRA una base de 4-9B | No | Necesita una GPU de 12-16 GB: GPU ajena, y el resultado vuelve como GGUF. |
| Servir el modelo ajustado (GGUF cuantizado, Ollama o llama.cpp con Vulkan) | Sí | Es lo que ya hace `gvc` con la base. |
| Exprimir el servicio (cuantización, contexto, capas en la iGPU, Modelfile) | Sí | Se mide entero en la Deck; no toca pesos. |

### 2.3 Los tres riesgos reales

1. **Que el ajuste no gane a la base.** La investigación de `galivelop-developer` (2026-11-21) concluye que la mayor
   parte de la calidad de un agente pequeño viene del arnés y la verificación, no de los pesos. Un intento anterior
   de ajuste en otro proyecto Galivelop (317 ejemplos, una T4 gratuita) se descartó porque el resultado no servía:
   tenía pocos datos y no dejó ninguna métrica numérica. Por eso aquí **se mide antes de entrenar** (`0.3.0`) y un candidato solo se publica si gana (INV-4).
2. **Los datos.** Hoy hay unas pocas decenas de ejecuciones registradas de `gvc`, no los cientos o miles que pide un
   ajuste. Hay que fabricarlos (`0.5.0`) y su procedencia tiene una restricción seria (sección 6).
3. **El techo de la base.** Si la base ya aprueba las tareas actuales, mejorar «calidad» no se puede demostrar con ellas.
   Queda la otra mitad del encargo, «aprovechar la Deck»: que un modelo **más pequeño** ajustado haga lo que hoy solo
   hace el de 9B (el de 4B se quedó sin editar en el hito H6 de `gvc`), más rápido (por medir) y con unos 4 GiB más
   de memoria libre.

Dónde ayuda de verdad un ajuste pequeño: en conducta **estrecha y repetida**, que es justo el fallo registrado de los
modelos locales en `gvc` (su ficha N19: «no es techo del modelo, es formato y realimentación»): escribir el formato de
edición exacto, no salirse del encargo, no repetir la misma acción.

## 3. Lenguaje del dominio

Los términos viven en [`GLOSSARY.md`](../GLOSSARY.md) («Términos del proyecto») y solo allí. Los que sostienen el diseño:
**modelo base**, **adaptador**, **candidato**, **paquete de modelo**, **perfil de servicio**, **receta**, **ejecución**,
**ejemplo**, **procedencia**, **conjunto** (entrenamiento, desarrollo, reserva), **verificador**, **línea base**,
**veredicto**, **ficha de modelo**, **máquina objetivo** y **lección**.

## 4. Contextos acotados

```
   Aula ─────────────(lo aprendido orienta)────────────┐
                                                        ▼
   Datos ──conjuntos──▶ Entrenamiento ──adaptador──▶ Paquete ──candidato──▶ Medición ──veredicto──▶ Publicación
     ▲                                                                         │
     └──────────────────────(fallos medidos: qué datos faltan)─────────────────┘
```

| Contexto | Qué decide | Entra | Sale |
|---|---|---|---|
| **Aula** | Qué se construye a mano para entenderlo. | Una pregunta («¿qué hace la atención?»). | Una lección: código pequeño, medida y texto. |
| **Datos** | Qué puede enseñarse al modelo y con qué derecho. | Fuentes, tareas, trazas verificadas. | Conjuntos congelados con huella y procedencia. |
| **Entrenamiento** | Cómo se ajustan los pesos. | Receta, conjunto, base con su huella. | Adaptador y registro de la ejecución. |
| **Paquete** | Cómo se sirve en la máquina objetivo. | Base, adaptador (o ninguno), cuantización. | Paquete de modelo: GGUF, Modelfile, perfil de servicio. |
| **Medición** | Si un candidato es mejor que la línea base. | Candidato, conjunto de desarrollo o reserva. | Veredicto con sus cifras. |
| **Publicación** | Qué sale del taller y con qué papeles. | Candidato con veredicto favorable. | Ficha, pesos publicados, propuestas para los vecinos. |

El **Aula** es un contexto de pleno derecho, no un anexo: cada pieza del resto (LoRA, cuantización, muestreo) tiene antes
su lección a pequeña escala.

### 4.1 Vecinos

Los otros repos Galivelop se leen y se usan como herramientas; **nunca se modifican desde aquí** (INV-9).

| Vecino | Relación | Contrato que ya existe |
|---|---|---|
| `galivelop-developer` (`gvc`) | **Consumidor** del modelo y **proveedor** de bancos y trazas. | Perfil de máquina: `models[]` con `name`, `minAvailableGiB`, `think`. Catálogo de celdas rol × modelo. Bancos: `gvc bench gate` (puerta de entrada), `worker` (escalera H1-H6), `propose` (umbrales). Trazas `gdev.event/1`. |
| `galivelop-evaluator` (`gve`) | **Da fe** de la evidencia: registra, valida y compara. No ejecuta. | `gve.agent-run/1` (resultado por tarea con `passed`), `gve.taskset/1` (lotes de trabajo y reserva), `gve compare`. |
| `galivelop-models` (`gmod`) | **Cataloga** el modelo publicado. | Modelo con campo `base`; cada variante con origen de huella fija, licencia, bytes y motor. |

Reparto: **este taller fabrica, `gve` da fe, `gmod` cataloga, `gvc` usa.** Lo que falta en los contratos (Q-5): nadie
ha definido aún el formato de artefacto de modelo que `gvc` pidió a `gve`; `gvc` no tiene plantilla de Modelfile ni
usa adaptadores.

## 5. Modelo

```
ModeloBase ──1:n──▶ Adaptador ◀──produce── Ejecución ──usa──▶ Receta
    │                   │                      │
    │                   │                      └──usa──▶ Conjunto(entrenamiento) ──n:1──▶ Ejemplo ──▶ Procedencia
    ▼                   ▼
 PaqueteDeModelo = base + adaptador? + cuantización + Modelfile + PerfilDeServicio(máquina)
    │
    ▼
 Candidato ──medido con──▶ Conjunto(desarrollo | reserva) ──▶ Veredicto(frente a LíneaBase) ──▶ FichaDeModelo
```

| Entidad | Identidad | Lo esencial |
|---|---|---|
| **Modelo base** | Huella de sus pesos originales (revisión fijada). | Licencia que permite obras derivadas y redistribuirlas; pesos originales disponibles, no solo GGUF. |
| **Ejemplo** | Huella de su contenido. | Entrada **tal como la ve el modelo en `gvc`** (el prompt del arnés), salida esperada, verificador que la aprobó, procedencia. |
| **Conjunto** | Huella de la lista de ejemplos. | Uno de tres papeles: entrenamiento, desarrollo (elegir) o reserva (el veredicto final). Congelado al crearse. |
| **Receta** | Huella del archivo. | Base, conjunto, hiperparámetros, semilla. Sin receta no hay ejecución. |
| **Ejecución** | Id propio. | Receta, máquina, versiones, duración, curva de pérdida; produce un adaptador o un fallo registrado. |
| **Adaptador** | Huella de sus pesos. | Ligado a la huella exacta de **su** base; no vale para otra. |
| **Perfil de servicio** | Máquina + paquete. | Contexto, capas en la iGPU, caché, hilos, límite de potencia; y lo que cuesta: tok/s, memoria, °C, W. |
| **Paquete de modelo** | Nombre y versión (`galivelop-coder` `0.7.0`). | Todo lo necesario para servirlo y rehacerlo. Es lo que se publica. |
| **Veredicto** | Candidato + línea base + conjunto. | `gana`, `empata` o `pierde`, con las cifras, el margen de ruido y la máquina. |
| **Lección** | Número y título. | Una pregunta, el código mínimo que la responde, una medida y lo aprendido. |

**`galivelop-coder` es un paquete, no un archivo de pesos.** Su primera beta (`0.4.0`) es la base elegida con su mejor
Modelfile y perfil de servicio, sin pesos propios: da desde pronto algo usable y la vara con la que se mide el ajuste.

## 6. Procedencia de los datos

Regla heredada de `galivelop-developer` y de las condiciones de uso de los proveedores: **las salidas de modelos cerrados
(Claude, GPT y similares) no son datos de entrenamiento.** Consecuencia incómoda que este diseño no esconde: **casi todo
el código de los repos Galivelop se ha escrito con Claude Code**, así que su historial no puede ser, sin más, lo que el
modelo aprende a escribir. Hasta que la persona decida (Q-1), el diseño toma el camino conservador:

| Fuente | Como objetivo (lo que el modelo aprende a escribir) | Como tarea, contexto o verificador |
|---|---|---|
| Trazas de `gvc` con un modelo abierto que **pasan el check** | Sí | Sí |
| Datasets abiertos con licencia que lo permite | Sí, con la licencia apuntada | Sí |
| Salidas del propio candidato, verificadas (autodestilación) | Sí | Sí |
| Código y textos de los repos Galivelop escritos con un modelo cerrado | **No** (Q-1) | Sí: sus tests hacen de verificador y sus tareas, de reserva |
| Salidas de un modelo cerrado pedidas para entrenar | **Nunca** | No |

El maestro, entonces, no es un modelo mayor: es **el verificador**. Se generan muchos intentos con un modelo abierto y
solo se guardan los que pasan los tests (muestreo por rechazo).

## 7. Invariantes

Cada una se convierte en una comprobación en la versión indicada; hasta entonces es una regla.

| Id | Invariante | Cómo se comprueba | Versión |
|---|---|---|---|
| INV-1 | Ni pesos, ni datasets, ni checkpoints entran en git. | Script en el check: extensiones y tamaño de lo versionado. | `0.1.0` |
| INV-2 | Todo ejemplo lleva procedencia y licencia; una fuente prohibida se rechaza. | Validación del conjunto contra el registro de fuentes. | `0.5.0` |
| INV-3 | La reserva no entra en entrenamiento ni en la elección de candidato. | Conjuntos disjuntos por huella; la reserva se mide una vez por candidato final. | `0.5.0` |
| INV-4 | Un candidato solo se publica con veredicto `gana` frente a la línea base, medido en la máquina objetivo y por encima del margen de ruido. | La publicación exige el veredicto de ese mismo paquete. | `0.6.0` |
| INV-5 | Toda ejecución se puede rehacer: receta, huella de datos y de base, semilla y versiones quedan registradas. | Esquema del registro de ejecución; test que lo valida. | `0.1.0` |
| INV-6 | Un adaptador solo se empaqueta con la base de la huella con que se entrenó. | El empaquetado compara huellas y se niega. | `0.6.0` |
| INV-7 | La licencia de la base permite obras derivadas y redistribuirlas, y la ficha lo dice. | Campo obligatorio de la ficha, contrastado con la licencia apuntada. | `0.3.0` |
| INV-8 | Toda cifra publicada dice máquina, fecha, orden y número de repeticiones. | Esquema de las medidas; una cifra suelta en un documento no cuenta. | `0.1.0` |
| INV-9 | Los repos vecinos no se modifican: la integración se entrega como propuesta que aplica la persona en su repo. | Regla del proyecto; las propuestas son archivos de este repo. | `0.0.0` |
| INV-10 | La línea base incluye la mejor variante **sin ajustar** (mejor prompt, mejor perfil): el ajuste compite contra ella. | El veredicto nombra contra qué se midió. | `0.3.0` |

## 8. Alcance

**Dentro:** modelos de texto de ≤ 9B para la Steam Deck; adaptación con LoRA y QLoRA (y DPO si los datos lo permiten);
conversión a GGUF, cuantización y Modelfile; medir con los bancos de `gvc`; lecciones del Aula.

**Fuera, hasta después de `1.0.0`:** otros modelos a medida (un revisor, un planificador, embeddings); otras máquinas
objetivo; entrenamiento por refuerzo con tests (pide GPU sostenida); fusiones de modelos; modelos de imagen o voz.

**Nunca:** entrenar con salidas de modelos cerrados; versionar pesos o datos; modificar los repos vecinos; publicar una
cifra sin su medida.

## 9. Escalera de hitos

Cada peldaño se sube solo si el anterior deja una medida. El detalle por tareas está en el [roadmap](roadmap.md).

| Versión | Peldaño | Qué demuestra |
|---|---|---|
| `0.0.0` | Diseño | Que el problema está bien planteado y sus riesgos, a la vista. |
| `0.1.0` | Esqueleto | Que hay dónde poner código, tests y registros sin que entre un peso en git. |
| `0.2.0` | Aula I | Que se entiende un modelo: uno diminuto entrenado desde cero en la Deck. |
| `0.3.0` | Línea base | Cuánto rinde hoy la mejor base, en calidad y en coste, y en qué falla. |
| `0.4.0` | Paquete | `galivelop-coder` beta sin pesos propios: lo que da exprimir el servicio. |
| `0.5.0` | Datos | Que hay ejemplos verificados suficientes y limpios para ajustar. |
| `0.6.0` | Aula II | El circuito entero (dato → adaptador → GGUF → medida) con un modelo pequeño. |
| `0.7.0` | Primer ajuste | Un `galivelop-coder` con pesos propios, medido contra la línea base. |
| `0.8.0` | Iteración | Que el candidato mejora al cerrar sus fallos medidos. |
| `0.9.0` | Candidata | Integración propuesta a `gvc`, `gmod` y `gve`; ficha; medida final en reserva. |
| `1.0.0` | MVP | `galivelop-coder` publicado, mejor que la línea base y usable con `gvc` en la Deck. |

## 10. Decisiones

| Id | Fecha | Decisión | Por qué |
|---|---|---|---|
| DEC-1 | 2026-12-20 | Ramas: rama de trabajo → PR → `version/X.Y.Z` → PR → `main` ([`branches.md`](branches.md)). | Persona. |
| DEC-2 | 2026-12-20 | Versiones `0.0.0` a `1.0.0`; todo `0.x` es beta; `1.0.0` es el MVP `galivelop-coder`. | Persona. |
| DEC-3 | 2026-12-20 | Repo público; licencia dual (MIT el código, CC BY-NC-SA 4.0 el contenido); ids «letra de bloque + número»; skills propias `gvmc-`. | Persona. |
| DEC-4 | 2026-12-20 | Se adapta un modelo abierto; no se entrena desde cero un modelo de código. | Sección 2.2. |
| DEC-5 | 2026-12-20 | La Deck sirve y mide; el ajuste de 4-9B se hace en una GPU ajena con un trabajo portable. | Sección 2.2; sin CUDA y 16 GB compartidos. |
| DEC-6 | 2026-12-20 | Se mide antes de entrenar, y la línea base incluye la mejor variante sin ajustar. | Riesgo 1; INV-4 e INV-10. |
| DEC-7 | 2026-12-20 | `galivelop-coder` es un paquete (base, adaptador, cuantización, Modelfile, perfil), con una beta sin pesos propios en `0.4.0`. | Da algo usable pronto y la vara de medir. |
| DEC-8 | 2026-12-20 | La base se elige por medida en `0.3.0`, no por nombre, entre las que cumplen INV-7. | Los modelos pequeños cambian cada pocos meses. |
| DEC-9 | 2026-12-20 | El verificador es el maestro: solo enseñan los intentos de un modelo abierto que pasan el check. | Sección 6. |

DEC-4 a DEC-9 son propuestas de diseño de esta tarea: quedan firmes cuando la persona apruebe el DDD (tarea D3).

## 11. Preguntas abiertas

Están en [`questions.md`](questions.md), con la recomendación de cada una: **Q-1** datos escritos con modelos cerrados,
**Q-2** dónde se entrena, **Q-3** dónde viven los pesos publicados, **Q-4** el criterio de aceptación del MVP y **Q-5**
quién define el formato de artefacto de modelo. Ninguna bloquea `0.1.0` ni `0.2.0`; Q-4 hay que cerrarla antes de
`0.3.0` y Q-1 y Q-2, antes de `0.5.0`.
