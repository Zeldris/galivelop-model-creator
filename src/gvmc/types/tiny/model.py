"""El transformer diminuto: atención, MLP, bloque y modelo (lección A2, `docs/aula/a2-transformer.md`).

Sigue las mismas reglas que `layers.py` (DEC-15): `forward` devuelve la salida y lo que la vuelta necesita, y
`backward` recibe el gradiente de la salida, suma el de cada parámetro y devuelve el de la entrada. Aquí las piezas
se encadenan, así que la vuelta recorre la ida al revés.

Las formas: `T` es la longitud de la secuencia (posiciones) y `n` el ancho (`n_embd`); delante de `T` puede haber
un lote.
"""
import math
from collections.abc import Iterator
from dataclasses import dataclass

import torch

from gvmc.types.tiny.layers import GELU, CrossEntropy, Embedding, LayerNorm, Linear


class _Composite:
    """Una pieza hecha de piezas: sus parámetros son los de sus hijas, con el nombre de la hija delante."""

    children: dict

    def named_params(self) -> Iterator[tuple[str, torch.Tensor, torch.Tensor]]:
        """`(nombre, parámetro, gradiente)` de todo lo que se entrena.

        Son los tensores de verdad: cambiar uno en el sitio (`param -= ...`) cambia el modelo.
        """
        for prefix, child in self.children.items():
            if isinstance(child, _Composite):
                for name, param, grad in child.named_params():
                    yield f"{prefix}.{name}", param, grad
            else:
                for name, param in child.params.items():
                    yield f"{prefix}.{name}", param, child.grads[name]

    def zero_grad(self) -> None:
        for child in self.children.values():
            child.zero_grad()


class CausalSelfAttention(_Composite):
    """Cada posición mira las anteriores y ella misma, y mezcla sus valores según cuánto le interesan.

    De cada vector salen tres: la consulta `q` (qué busca), la clave `k` (qué ofrece) y el valor `v` (qué entrega).
    El peso de mirar de `i` a `j` es el softmax de `q_i · k_j / √d`; las posiciones futuras se quitan antes del
    softmax (causalidad). Con varias cabezas, el ancho `n` se reparte y cada una mira por su cuenta.
    """

    def __init__(self, n_embd: int, n_head: int, *, generator: torch.Generator, device, dtype):
        if n_embd % n_head != 0:
            raise ValueError(f"n_embd ({n_embd}) no es divisible por n_head ({n_head}): no se reparte entre cabezas")
        kw = {"generator": generator, "device": device, "dtype": dtype}
        self.n_head = n_head
        self.qkv = Linear(n_embd, 3 * n_embd, **kw)
        self.proj = Linear(n_embd, n_embd, **kw)
        self.children = {"qkv": self.qkv, "proj": self.proj}

    def _split(self, x: torch.Tensor) -> torch.Tensor:
        """De `(..., T, n)` a `(..., cabezas, T, n / cabezas)`."""
        return x.reshape(*x.shape[:-1], self.n_head, x.shape[-1] // self.n_head).transpose(-3, -2)

    def _merge(self, x: torch.Tensor) -> torch.Tensor:
        """Lo contrario de `_split`."""
        return x.transpose(-3, -2).flatten(-2)

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        qkv, qkv_cache = self.qkv.forward(x)
        q, k, v = (self._split(part) for part in qkv.chunk(3, dim=-1))
        scale = 1 / math.sqrt(q.shape[-1])
        scores = q @ k.transpose(-2, -1) * scale
        length = x.shape[-2]
        future = torch.ones(length, length, dtype=torch.bool, device=x.device).triu(1)
        # `-inf` se convierte en un peso 0 exacto en el softmax.
        weights = scores.masked_fill(future, -math.inf).softmax(-1)
        y, proj_cache = self.proj.forward(self._merge(weights @ v))
        return y, (qkv_cache, q, k, v, weights, scale, proj_cache)

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        qkv_cache, q, k, v, weights, scale, proj_cache = cache
        d_mixed = self._split(self.proj.backward(proj_cache, dy))
        d_weights = d_mixed @ v.transpose(-2, -1)
        d_v = weights.transpose(-2, -1) @ d_mixed
        # La vuelta del softmax. Donde el peso es 0 (el futuro) el gradiente también lo es: no hace falta la máscara.
        d_scores = weights * (d_weights - (weights * d_weights).sum(-1, keepdim=True))
        d_q = d_scores @ k * scale
        d_k = d_scores.transpose(-2, -1) @ q * scale
        d_qkv = torch.cat([self._merge(part) for part in (d_q, d_k, d_v)], dim=-1)
        return self.qkv.backward(qkv_cache, d_qkv)


class MLP(_Composite):
    """Lo que cada posición hace por su cuenta: ensanchar a `4n`, no linealidad y volver a `n`."""

    def __init__(self, n_embd: int, *, generator: torch.Generator, device, dtype):
        kw = {"generator": generator, "device": device, "dtype": dtype}
        self.up = Linear(n_embd, 4 * n_embd, **kw)
        self.gelu = GELU()
        self.down = Linear(4 * n_embd, n_embd, **kw)
        self.children = {"up": self.up, "down": self.down}

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        wide, up_cache = self.up.forward(x)
        active, gelu_cache = self.gelu.forward(wide)
        y, down_cache = self.down.forward(active)
        return y, (up_cache, gelu_cache, down_cache)

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        up_cache, gelu_cache, down_cache = cache
        d_active = self.down.backward(down_cache, dy)
        return self.up.backward(up_cache, self.gelu.backward(gelu_cache, d_active))


class Block(_Composite):
    """Un bloque *pre-norm*: `x + atención(norm(x))` y después `x + mlp(norm(x))`.

    La suma con la entrada (el atajo o residuo) hace que cada parte solo añada una corrección, y en la vuelta deja
    pasar el gradiente intacto hasta las primeras capas.
    """

    def __init__(self, n_embd: int, n_head: int, *, generator: torch.Generator, device, dtype):
        kw = {"generator": generator, "device": device, "dtype": dtype}
        self.norm_attn = LayerNorm(n_embd, device=device, dtype=dtype)
        self.attn = CausalSelfAttention(n_embd, n_head, **kw)
        self.norm_mlp = LayerNorm(n_embd, device=device, dtype=dtype)
        self.mlp = MLP(n_embd, **kw)
        self.children = {"norm_attn": self.norm_attn, "attn": self.attn, "norm_mlp": self.norm_mlp, "mlp": self.mlp}

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        normed, norm_attn_cache = self.norm_attn.forward(x)
        attended, attn_cache = self.attn.forward(normed)
        x = x + attended
        normed, norm_mlp_cache = self.norm_mlp.forward(x)
        thought, mlp_cache = self.mlp.forward(normed)
        return x + thought, (norm_attn_cache, attn_cache, norm_mlp_cache, mlp_cache)

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        norm_attn_cache, attn_cache, norm_mlp_cache, mlp_cache = cache
        # En una suma, el gradiente llega igual a los dos sumandos; los dos caminos se vuelven a sumar en la entrada.
        dx = dy + self.norm_mlp.backward(norm_mlp_cache, self.mlp.backward(mlp_cache, dy))
        return dx + self.norm_attn.backward(norm_attn_cache, self.attn.backward(attn_cache, dx))


@dataclass(frozen=True)
class GPTConfig:
    """Las medidas del modelo."""

    vocab_size: int  # tokens distintos (los del tokenizador)
    context: int  # longitud máxima de una secuencia, en tokens
    n_embd: int  # ancho de cada vector
    n_head: int  # cabezas de atención; `n_embd` se reparte entre ellas
    n_layer: int  # bloques


class TinyGPT(_Composite):
    """Ids de tokens a logits: para cada posición, una puntuación por cada token que podría venir después."""

    def __init__(self, config: GPTConfig, *, seed: int, device, dtype):
        generator = torch.Generator().manual_seed(seed)
        kw = {"generator": generator, "device": device, "dtype": dtype}
        self.config = config
        self.tokens = Embedding(config.vocab_size, config.n_embd, **kw)
        self.positions = Embedding(config.context, config.n_embd, **kw)
        self.blocks = [Block(config.n_embd, config.n_head, **kw) for _ in range(config.n_layer)]
        self.norm = LayerNorm(config.n_embd, device=device, dtype=dtype)
        self.head = Linear(config.n_embd, config.vocab_size, **kw)
        self.cross_entropy = CrossEntropy()
        self.children = {
            "tokens": self.tokens,
            "positions": self.positions,
            **{f"blocks.{i}": block for i, block in enumerate(self.blocks)},
            "norm": self.norm,
            "head": self.head,
        }

    @torch.no_grad()
    def forward(self, ids: torch.Tensor):
        """`ids` es `(..., T)`, enteros en el dispositivo del modelo; los logits, `(..., T, vocab_size)`."""
        length = ids.shape[-1]
        if length > self.config.context:
            raise ValueError(f"la secuencia tiene {length} tokens y el contexto es de {self.config.context}")
        token_vectors, token_cache = self.tokens.forward(ids)
        position_ids = torch.arange(length, device=ids.device).expand(ids.shape)
        position_vectors, position_cache = self.positions.forward(position_ids)
        x = token_vectors + position_vectors
        block_caches = []
        for block in self.blocks:
            x, cache = block.forward(x)
            block_caches.append(cache)
        x, norm_cache = self.norm.forward(x)
        logits, head_cache = self.head.forward(x)
        return logits, (token_cache, position_cache, block_caches, norm_cache, head_cache)

    @torch.no_grad()
    def backward(self, cache, dlogits: torch.Tensor) -> torch.Tensor:
        """Suma el gradiente de cada parámetro; devuelve el de los vectores que entran al primer bloque."""
        token_cache, position_cache, block_caches, norm_cache, head_cache = cache
        dx = self.norm.backward(norm_cache, self.head.backward(head_cache, dlogits))
        for block, block_cache in zip(reversed(self.blocks), reversed(block_caches)):
            dx = block.backward(block_cache, dx)
        # La entrada fue la suma de dos vectores: cada tabla recibe el gradiente entero.
        self.tokens.backward(token_cache, dx)
        self.positions.backward(position_cache, dx)
        return dx

    @torch.no_grad()
    def loss_and_backward(self, ids: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        """La pérdida de un lote (`targets[..., i]` es el token que sigue a `ids[..., i]`), sumando los gradientes."""
        logits, cache = self.forward(ids)
        loss, loss_cache = self.cross_entropy.forward(logits, targets)
        self.backward(cache, self.cross_entropy.backward(loss_cache))
        return loss
