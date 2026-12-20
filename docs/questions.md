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
- Status: open
- Asked: 2026-12-20
- Question: ¿Dónde viven los pesos publicados de galivelop-coder?
- Recommendation: Solo en local (fuera del repo) hasta 0.9.0; entonces, en Hugging Face, público y con revisión fijada, que es el origen que pide el catálogo de gmod. La licencia de la base tiene que permitirlo (INV-7).

## Q-4
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Qué tiene que cumplir galivelop-coder para ser la 1.0.0?
- Recommendation: Tres condiciones a la vez: (a) pasa gvc bench gate en la Deck; (b) sobre la reserva gana a la línea base (la mejor base sin ajustar, con su mejor prompt y perfil) con la regla de gvc, pass^3 más de 0,15 por encima, o iguala su pass^3 con un modelo más pequeño que da al menos 1,5 veces su velocidad; (c) lleva pesos ajustados en este taller. Si en 0.8.0 ningún ajuste gana, se replantea contigo antes de seguir.

## Q-5
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: gvc pidió a gve un formato de artefacto de modelo (adaptador, Modelfile, evidencia) que nadie ha definido. ¿Quién lo define?
- Recommendation: Lo define este taller (es quien lo produce) en la tarea P1, como propuesta; gve valida la evidencia que lleva dentro y gmod lo cataloga. Se lleva a los otros repos como propuesta, en sus propias sesiones.

## Q-6
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Qué pesa más en un modelo «nuestro»: que sea útil en gvc cuanto antes (una base adaptada) o que los pesos sean propios desde cero (pequeño y de tarea estrecha)? La persona reabrió DEC-4 el 2026-12-20.
- Recommendation: Dos líneas que no se estorban: galivelop-coder como base adaptada (es lo que puede ser útil en gvc) y una línea propia desde cero que crece desde el Aula hasta un modelo pequeño de tarea estrecha con uso real. Si solo cabe una, primero la adaptada.

## Q-7
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: ¿Qué presupuesto de cómputo hay (dinero en total o al mes) para entrenar fuera de la Steam Deck?
- Recommendation: Empezar con 0 EUR (GPU gratuita) y fijar un tope total pequeño, por ejemplo 100 EUR hasta la 1.0.0, que se gasta solo con una medida que lo justifique.

## Q-8
- Refs: D1
- Status: open
- Asked: 2026-12-20
- Question: Además del coder, ¿qué modelos «a medida para lo que quiera» tienes en la cabeza? Dos o tres ejemplos concretos de tarea.
- Recommendation: Sin recomendación: es para saber qué tareas hay que analizar. Sirven ejemplos como un revisor de diffs, un autocompletado de un lenguaje o un clasificador de encargos.
