# Questions

Questions for the user, one entry each; `python3 .claude/gw/scripts/questions.py` reads and rewrites this
file (format: header of scripts/questions.py). Answer by number: `questions.py answer "5. a, 6. ok"`.

## Q-1
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Puede usarse como dato de entrenamiento el código de los repos Galivelop, que en su mayor parte se escribió con Claude Code (un modelo cerrado)?
- Recommendation: No como objetivo. El modelo solo aprende a escribir lo que escribió un modelo abierto y pasó el check, o lo que viene de datasets con licencia que lo permite. El código Galivelop hecho con Claude Code se usa como tarea, contexto y verificador (sus tests) y como reserva para medir. No es asesoría legal: si quieres usarlo como objetivo, antes lo ve un jurista (DDD, sección 6).

## Q-2
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Dónde se entrena el ajuste de la base de 4-9B, que no cabe en la Steam Deck?
- Recommendation: Como en el intento anterior: una T4 gratuita (Colab o Kaggle, 16 GB) con un trabajo portable; si no llega para la base elegida, GPU alquilada por horas con un tope de gasto que fijes tú. Si tienes otro PC con GPU de 12 GB o más, dilo: sería la primera opción.

## Q-3
- Refs: D1
- Status: answered
- Asked: 2026-12-20
- Question: ¿Dónde viven los pesos publicados de los modelos de la mesa?
- Recommendation: Solo en local (fuera del repo) hasta 0.10.0; entonces, en Hugging Face, público y con revisión fijada, que es el origen que pide el catálogo de gmod. La licencia de la base tiene que permitirlo (INV-7).
- Answer: La persona (2026-12-20): los modelos viven en local y no se suben al repo; el repo solo contiene la forma de generar, no lo generado (DEC-14). Lectura del agente: tampoco se publican pesos fuera mientras ella no lo pida
- Answered: 2026-12-20

## Q-4
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Qué tiene que cumplir la mesa para ser la 1.0.0?
- Recommendation: Tres condiciones a la vez: (a) un modelo de rol con pesos ajustados aquí pasa gvc bench gate en la Deck y gana a su línea base (la mejor base sin ajustar, con su mejor prompt y perfil) sobre la reserva, con la regla de gvc para su rol: el worker, pass^3 más de 0,15 por encima, o lo iguala con un tronco más pequeño que da al menos 1,5 veces su velocidad; el revisor, recall y precisión de 0,7 o más y falsos positivos de 0,2 o menos sobre bugs reales; (b) un segundo caso de otro tipo hecho de punta a punta en la mesa, con su veredicto registrado; (c) la guía D4 basta para rehacer los dos. Si en 0.8.0 ningún ajuste gana, se replantea contigo antes de seguir.

## Q-5
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: gvc pidió a gve un formato de artefacto de modelo (adaptador, Modelfile, evidencia) que nadie ha definido. ¿Quién lo define?
- Recommendation: Lo define la mesa (es quien lo produce) en la tarea P1, como propuesta; gve valida la evidencia que lleva dentro y gmod lo cataloga. Se lleva a los otros repos como Petición de gvsd, que aceptas tú en cada uno.

## Q-6
- Refs: D1
- Status: answered
- Asked: 2026-12-20
- Question: ¿Qué pesa más en un modelo «nuestro»: que sea útil en gvc cuanto antes (una base adaptada) o que los pesos sean propios desde cero (pequeño y de tarea estrecha)? La persona reabrió DEC-4 el 2026-12-20.
- Recommendation: Dos líneas que no se estorban: galivelop-coder como base adaptada (es lo que puede ser útil en gvc) y una línea propia desde cero que crece desde el Aula hasta un modelo pequeño de tarea estrecha con uso real. Si solo cabe una, primero la adaptada.
- Answer: La persona (2026-12-20): se olvida galivelop-coder; el producto es la mesa para crear modelos de cualquier tipo para cualquier repo, y el primer caso son modelos de desarrollo por rol (DEC-4, DEC-5). Lo de desde cero queda en el Aula y como nivel 6 de la mesa
- Answered: 2026-12-20

## Q-7
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Qué presupuesto de cómputo hay (dinero en total o al mes) para entrenar fuera de la Steam Deck?
- Recommendation: Empezar con 0 EUR (GPU gratuita) y fijar un tope total pequeño, por ejemplo 100 EUR hasta la 1.0.0, que se gasta solo con una medida que lo justifique.

## Q-8
- Refs: D1
- Status: answered
- Asked: 2026-12-20
- Question: Además del coder, ¿qué modelos «a medida para lo que quiera» tienes en la cabeza? Dos o tres ejemplos concretos de tarea.
- Recommendation: Sin recomendación: es para saber qué tareas hay que analizar. Sirven ejemplos como un revisor de diffs, un autocompletado de un lenguaje o un clasificador de encargos.
- Answer: La persona (2026-12-20): de todos los tipos y para cualquier repo; primero uno de desarrollo para el flujo. Cuál es el segundo caso concreto queda en Q-9
- Answered: 2026-12-20

## Q-9
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Cuál es el segundo caso, el modelo de otro tipo que se hace en pequeño antes de la 1.0.0 (DEC-6)?
- Recommendation: Un modelo de embeddings para buscar en el lore o la documentación de un repo Galivelop: es pequeño, su verificador no son tests (aciertos de recuperación sobre pares etiquetados) y obliga a la mesa a aguantar otro tipo. Alternativas: un narrador (verificador mucho más difícil) o un clasificador de encargos (demasiado parecido al primer caso).
