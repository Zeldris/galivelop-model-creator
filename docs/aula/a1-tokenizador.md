# A1. ¿Qué es un token y por qué importa para el código?

Un modelo no lee letras ni palabras: lee una lista de números. Cada número es un **token**, un trozo de texto, y el
tokenizador es quien convierte el texto en esa lista y la lista otra vez en texto.

## El código mínimo

[`src/gvmc/types/tiny/tokenizer.py`](../../src/gvmc/types/tiny/tokenizer.py), sin dependencias:

1. **Bytes.** El punto de partida son 256 tokens, uno por byte. Sirve para cualquier archivo, hasta los que no son
   UTF-8, y nunca hay un «token desconocido». La contrapartida: la lista es tan larga como el archivo.
2. **BPE** (*byte pair encoding*). Se busca la pareja de tokens vecinos que más se repite, se le da un número nuevo
   (256, 257, ...), se sustituye en todo el texto y se repite. Cada fusión puede usar tokens de fusiones anteriores,
   así que los trozos crecen: de `de` a `def `.
3. **Codificar** texto nuevo es aplicar las mismas fusiones en el mismo orden. **Decodificar** es pegar los bytes de
   cada token. La ida y vuelta no pierde nada.

Tres detalles que hay que decidir:

- **Empates:** gana la pareja de números menores, así que entrenar dos veces da el mismo tokenizador.
- **Solapes:** en `aaaa` hay tres parejas `aa`, pero solo dos sustituciones posibles; se cuentan las sustituciones.
- **Cuándo parar:** si ninguna pareja se repite, no se añaden más tokens aunque se hayan pedido.

Como el método es voraz, las primeras 256 fusiones de un tokenizador de 2048 tokens son exactamente el tokenizador de
512. Por eso la medida entrena una sola vez.

Sus pruebas, con los casos raros, están en [`tests/test_tokenizer.py`](../../tests/test_tokenizer.py).

## La medida

```
python -m gvmc.types.tiny.measure
```

(tras `uv sync`, con `.venv/bin/python`). Aprende con fuentes de la biblioteca estándar de Python (licencia PSF) y
mide sobre otras que no ha visto y sobre dos documentos en español de este repo. No aprende con el código de este repo.

Medido el 2026-12-21 en la CPU de la Steam Deck, con Python 3.13.18:

| Conjunto | Bytes | Archivos |
|---|---|---|
| Entrenamiento | 269 020 | `argparse.py`, `ast.py`, `calendar.py`, `configparser.py`, `csv.py` |
| Código no visto | 216 185 | `fractions.py`, `heapq.py`, `shlex.py`, `shutil.py`, `statistics.py`, `textwrap.py` |
| Prosa en español | 25 985 | `docs/branches.md`, `docs/ddd.md` |

| Vocabulario | Bytes por token, código | Bytes por token, prosa |
|---|---|---|
| 256 | 1,00 | 1,00 |
| 512 | 2,02 | 1,42 |
| 1024 | 2,46 | 1,57 |
| 2048 | 2,84 | 1,69 |

Entrenar hasta 2048 tokens tardó **121 s**. La máquina no estaba en reposo (carga media entre 18 y 29 por otros
programas), así que en reposo debería tardar menos; no se ha medido. Las cifras de bytes por token no dependen de la
carga. Sí dependen de la versión de Python, porque cambian sus fuentes, y las de prosa, de lo que digan esos dos
documentos el día que se midan.

Dos trozos con el vocabulario de 2048:

| Texto | Bytes | Tokens | Trozos |
|---|---|---|---|
| `    def __init__(self):` y salto de línea | 24 | 6 | cuatro espacios · `def ` · `__init__` · `(self` · `):` · salto |
| `La atención mira atrás.` | 25 | 18 | `L` `a ` `a` `ten` `c` `i` · dos bytes de `ó` · `n` espacio `mi` `r` `a ` `at` `r` · dos bytes de `á` · `s.` |

## Lo aprendido

- **Un token no es una palabra ni una letra.** Es lo que se repetía en los datos con los que se entrenó el
  tokenizador. `__init__` es un solo token y `atención` son siete.
- **El tokenizador decide cuánto texto cabe.** El contexto de un modelo se cuenta en tokens: con los mismos tokens,
  este de 2048 mete 2,84 veces más código que el de bytes, y 1,69 veces más prosa en español.
- **Para el código importan la sangría y los nombres.** Cuatro espacios son un token, no cuatro; lo mismo pasa con
  `def ` o `(self`. Un tokenizador que no ha visto código gastaría ahí tokens de más.
- **Lo que no ha visto le sale caro.** La `ó` y la `á` se quedan en dos tokens cada una: el modelo tendría que
  aprender que esos dos bytes van juntos.
- **Cuidado con la comparación código/prosa:** aquí cambian a la vez el idioma y el tipo de texto (y la prosa es
  Markdown, con tablas), y la muestra de prosa es pequeña. La medida dice que este tokenizador trata peor esos
  documentos, no que la prosa o el español sean peores por sí mismos.
- **Cada token nuevo rinde menos:** de 256 a 512 el código pasa de 1,00 a 2,02 bytes por token; de 1024 a 2048, de
  2,46 a 2,84. Y un vocabulario mayor hace más grande el modelo, que es lo que se ve en [A2](a2-transformer.md).
