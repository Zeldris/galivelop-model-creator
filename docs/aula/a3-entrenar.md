# A3. ¿Qué es entrenar?

El transformer de [A2](a2-transformer.md) nace con pesos sorteados casi en cero: apuesta casi por igual por todos los
tokens. **Entrenar** es repetir muchas veces el mismo paso, hasta que puntúe mejor el token que de verdad venía:

1. Coger un lote de texto.
2. Ida: calcular los logits y la pérdida.
3. Vuelta: calcular el gradiente de cada parámetro.
4. Mover cada parámetro un poco contra su gradiente.

## El lote

Los datos son una sola tira de tokens. Cada **secuencia** es un trozo de ella que empieza en un sitio al azar, y lo que
el modelo tiene que acertar es el mismo trozo desplazado un token: en cada posición, el siguiente. Un **lote** son varias
secuencias a la vez; por defecto, 32 de 128 tokens. El gradiente de un lote es una media: más ruidoso que el de todos
los datos, pero mucho más barato. Los sorteos salen de la semilla, así que repetirla repite los lotes.

## La pérdida y su curva

La pérdida es la de A2, `-log` de la probabilidad dada al token correcto, promediada en el lote. Se mide en
*nats* por token. Con un vocabulario de 512, repartir la apuesta a partes iguales da `ln(512)`, unos 6,24: ese es el
punto de salida aproximado.

La **curva** es la pérdida anotada cada cierto número de pasos (por defecto, unos 20 puntos, más el paso 0). Cada punto
lleva dos cifras:

- **entrenamiento:** la media de los lotes desde el punto anterior;
- **no vistos:** la media sobre 8 lotes de archivos con los que no se entrena, siempre los mismos.

Si las dos bajan, el modelo aprende algo que sirve fuera de sus datos. Si baja la primera y la segunda se estanca o
sube, se está aprendiendo los datos de memoria (**sobreajuste**). Si la pérdida deja de ser un número, la ejecución se
corta con un error.

## Lo que no ve

Los datos son fuentes de la biblioteca estándar de Python (licencia PSF), nunca el código de este repo. Se separan **por
archivo**: 20 para entrenar (`argparse.py`, `ast.py`, `calendar.py`, ...) y 6 que no se ven (`fractions.py`, `heapq.py`,
`shlex.py`, `shutil.py`, `statistics.py`, `textwrap.py`). Separar por trozos al azar dejaría en los dos lados código casi
igual del mismo archivo. El tokenizador de [A1](a1-tokenizador.md), con 512 tokens, también aprende solo de los de
entrenamiento (del principio de cada uno).

Los dos grupos son de la misma biblioteca: «no vistos» no dice nada de cómo le iría con código de otro estilo.

## AdamW, y por qué

El paso más simple es `parámetro -= ritmo · gradiente`. Falla en que un solo ritmo no le va bien a todos: unos
gradientes son mucho más grandes que otros, y cada lote tira hacia un lado distinto. **AdamW** guarda dos medias móviles
por parámetro:

- `m`, la del gradiente: hacia dónde va, sin el ruido de cada lote;
- `v`, la de su cuadrado: cuánto se mueve.

El paso es `m / √v`, así que todos avanzan a un ritmo parecido. Las dos medias empiezan en cero y se corrigen para que
los primeros pasos no salgan pequeños. La **W** es el decaimiento de pesos: en cada paso el parámetro se encoge un poco,
aparte del gradiente. Solo se aplica a las matrices (pesos y tablas), no a sesgos ni ganancias.

## Recorte y ritmo

- **Recorte del gradiente.** Si la norma de todos los gradientes juntos pasa de 1,0, se encogen en la misma proporción.
  La dirección no cambia; un lote raro no puede dar un salto enorme.
- **Ritmo de aprendizaje** (*learning rate*). Sube en línea recta durante los primeros 100 pasos hasta 0,003 y luego
  baja siguiendo un coseno hasta la décima parte. Al principio `m` y `v` aún no son de fiar; al final interesan pasos
  finos.

## El código

- [`src/gvmc/types/tiny/train.py`](../../src/gvmc/types/tiny/train.py): datos, bucle, curva y registro.
- [`src/gvmc/types/tiny/optim.py`](../../src/gvmc/types/tiny/optim.py): AdamW, recorte y ritmo, a mano; las pruebas los
  comparan con los de PyTorch.
- [`src/gvmc/types/tiny/sensors.py`](../../src/gvmc/types/tiny/sensors.py): temperatura y vatios.

## Cómo se ejecuta

Tras `uv sync`, con la máquina en reposo para que el tiempo, los °C y los W sean del entrenamiento y no de otros
programas:

```
.venv/bin/python -m gvmc.types.tiny.train
```

Por defecto son 1500 pasos en la CPU con 4 hilos, sobre un modelo de 941 312 parámetros (ancho 128, 4 cabezas,
4 bloques, contexto 128, vocabulario 512). `--help` lista las opciones; `--steps` sirve para una prueba corta, `--seed`
cambia pesos y lotes, y `--out` la carpeta de datos. Al acabar escribe una **muestra**: sigue `def ` durante 80 tokens,
eligiendo siempre el más probable (otras formas de elegir son A4).

## Qué queda registrado

Todo va a la carpeta de datos, fuera de git: `GVMC_DATA` si está definida; si no, `$XDG_DATA_HOME/gvmc` y, si tampoco,
`~/.local/share/gvmc`. Una carpeta dentro de un repo se rechaza.

| Archivo | Qué guarda |
|---|---|
| `runs/<id>/recipe.json` | Las opciones y los nombres de los archivos de datos |
| `runs/<id>/run.json` | Semilla, versiones, máquina, orden, huellas, curva, muestra, resumen de sensores y si acabó bien |
| `runs/<id>/measure-*.json` | Una cifra por archivo, con máquina, fecha y orden: segundos por paso, pérdidas, tiempo total y, si se pudo medir, temperatura y potencia (media y máximo) |
| `weights/<id>.pt` | Los pesos entrenados, la configuración y el tokenizador |

Una ejecución cortada o rota queda como `failed`, con el motivo y sin medidas. Si se rompe antes de crear el modelo no
deja nada, y un `SIGKILL` o un corte de luz no dan tiempo a escribir el registro. Con la misma semilla, los mismos
hilos y las mismas versiones, en la misma máquina sale la misma curva.

«Segundos por paso» cuenta solo el paso (lote, ida, vuelta y AdamW). El tiempo total incluye además preparar los datos
y el tokenizador, medir los no vistos y escribir la muestra.

## Qué miden los sensores

Se leen de `/sys/class/hwmon` cada segundo durante toda la ejecución, preparación incluida. Los chips son los que se
miraron en una Steam Deck LCD:

- **°C:** `k10temp`, `Tctl`, la temperatura de control de la CPU.
- **W:** `amdgpu`, la potencia de la **APU** (CPU y GPU integradas). **No es el consumo de la máquina entera:** quedan
  fuera pantalla, disco, ventilador y pérdidas. Tampoco se descuenta lo que gasten otros programas.

Un sensor que falta, no se lee o da 0 queda «sin medir»; no se inventa la cifra. Los °C y W que salen en cada línea de
la curva son la última lectura, no la media del tramo.

## La medida

Todavía no se ha hecho la ejecución medida. Todas las cifras de esta tabla salen de la orden de arriba, sin opciones,
con la Deck en reposo.

| Cifra | Valor |
|---|---|
| Curva de pérdida (entrenamiento y no vistos) | pendiente de la ejecución medida |
| Segundos por paso y tiempo total | pendiente de la ejecución medida |
| Temperatura (media y máximo) | pendiente de la ejecución medida |
| Potencia de la APU (media y máximo) | pendiente de la ejecución medida |
| Muestra de texto | pendiente de la ejecución medida |

## Las pruebas

```
.venv/bin/python -m unittest discover -s tests -p 'test_optim.py'
.venv/bin/python -m unittest discover -s tests -p 'test_train.py'
.venv/bin/python -m unittest discover -s tests -p 'test_sensors.py'
```
