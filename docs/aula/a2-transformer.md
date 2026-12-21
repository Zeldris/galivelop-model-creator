# A2. ¿Qué hay dentro de un transformer?

El modelo recibe la lista de tokens de [A1](a1-tokenizador.md) y devuelve, para cada posición, una puntuación por cada
token del vocabulario: cuánto apuesta por él como el siguiente. Esas puntuaciones se llaman **logits**. Entrenar es
mover los números del modelo para que puntúe mejor el token que de verdad venía ([A3](a3-entrenar.md)).

## Las piezas

- **Embedding.** Una tabla con un vector (una lista de números) por cada token. El id no dice nada por sí mismo; su
  vector sí puede, porque se aprende. Otra tabla igual da un vector a cada **posición**, y se suman: así `a b` y
  `b a` no son lo mismo.
- **Atención.** Cada posición mira las anteriores y decide cuánto copiar de cada una. De su vector salen una consulta
  (qué busco), una clave (qué ofrezco) y un valor (qué entrego); el parecido entre la consulta de una y la clave de
  otra, pasado por un softmax, es el peso. Es **causal**: el futuro se tapa antes del softmax, porque al escribir no
  existe todavía. Con varias **cabezas**, el ancho se reparte y cada una mira cosas distintas.
- **MLP.** Lo que cada posición hace por su cuenta, sin mirar a las demás: ensanchar el vector cuatro veces, aplicar
  una función no lineal (GELU) y volver al ancho de antes.
- **Bloque.** `x + atención(norm(x))` y después `x + mlp(norm(x))`. La `norm` (LayerNorm) deja cada vector con media 0
  y varianza 1 antes de cada parte (*pre-norm*). La suma con `x` es el **atajo**: cada parte solo añade una
  corrección, y el gradiente llega a las primeras capas sin atravesarlo todo.
- **El modelo.** Los dos embeddings, `n_layer` bloques, una última norma y una capa lineal que convierte cada vector
  en los logits. La pérdida es la entropía cruzada: `-log` de la probabilidad dada al token correcto.

## El código

- [`src/gvmc/types/tiny/layers.py`](../../src/gvmc/types/tiny/layers.py): las piezas sueltas.
- [`src/gvmc/types/tiny/model.py`](../../src/gvmc/types/tiny/model.py): atención, MLP, bloque y modelo.

No hay dropout, optimizador, bucle de entrenamiento ni muestreo: son de A3 y A4.

## Por qué la vuelta está escrita a mano

Entrenar necesita saber cuánto cambia la pérdida al mover cada número: su **gradiente**. PyTorch lo calcula solo
(*autograd*), pero entonces la lección se la salta. Aquí cada pieza tiene su ida (`forward`), que da la salida y
guarda lo que hará falta, y su vuelta (`backward`), que aplica la regla de la cadena de la salida a la entrada.
PyTorch solo hace las cuentas con matrices (DEC-15 del [DDD](../ddd.md)).

Escrita a mano, la vuelta puede estar mal sin que nada falle: el modelo aprendería peor y ya está. Por eso las pruebas
usan autograd como juez: escriben el mismo cálculo con las funciones de PyTorch, en `float64`, y comparan la salida y
los gradientes de cada parámetro y de la entrada de cada pieza. Con dos detalles:

- Los pesos de esas comparaciones se sortean grandes. Con los iniciales, casi cero, un error podría pasar por ruido.
- Además se comprueba la causalidad: cambiar un token no cambia los logits anteriores, y los logits anteriores no
  mandan gradiente a las posiciones posteriores.

## Cuántos números tiene

Con ancho `n`, vocabulario `V`, contexto `C` y `L` bloques:

| Parte | Parámetros |
|---|---|
| Embedding de tokens | `V·n` |
| Embedding de posiciones | `C·n` |
| Cada bloque: atención (`4n² + 4n`), MLP (`8n² + 5n`) y dos normas (`4n`) | `12n² + 13n` |
| Última norma | `2n` |
| Capa de salida | `n·V + V` |

El número de cabezas no cambia la cuenta. Un ejemplo, `n = 64`, `C = 128`, `L = 2` y 4 cabezas:

| Vocabulario | Tablas de entrada | Bloques | Norma y salida | Total |
|---|---|---|---|---|
| 256 | 24 576 | 99 968 | 16 768 | 141 312 |
| 512 | 40 960 | 99 968 | 33 408 | 174 336 |
| 2048 | 139 264 | 99 968 | 133 248 | 372 480 |

Calculado el 2026-12-21 en la Steam Deck, sumando `numel()` de todo lo que devuelve `named_params()` (es una cuenta
exacta, no una medida: sale igual cada vez). Para repetirlo, con 2048:

```
.venv/bin/python -c 'import torch; from gvmc.types.tiny.model import GPTConfig, TinyGPT; print(sum(p.numel() for _, p, _ in TinyGPT(GPTConfig(2048, 128, 64, 4, 2), seed=0, device="cpu", dtype=torch.float32).named_params()))'
```

Aquí se ve lo que anunciaba A1: con este ancho, pasar de 256 a 2048 tokens multiplica el total por 2,6, y todo lo que
crece está fuera de los bloques.

## Las pruebas

Tras `uv sync`:

```
.venv/bin/python -m unittest discover -s tests -p 'test_layers.py'
.venv/bin/python -m unittest discover -s tests -p 'test_model.py'
```

Además de los gradientes y la causalidad, comprueban que una secuencia más larga que el contexto y un ancho que no se
reparte entre las cabezas dan un error claro, que la misma semilla da el mismo modelo, que la pérdida inicial está a
menos de 0,1 de `ln(V)` (lo que da repartir la apuesta a partes iguales) y que cinco pasos a mano contra el gradiente,
sobre un mismo lote, la bajan. Eso último solo dice que los gradientes apuntan bien: entrenar de verdad, con datos,
tiempo y temperatura medidos, es [A3](a3-entrenar.md).
