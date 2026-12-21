"""Las piezas del transformer diminuto, con su ida y su vuelta escritas a mano (lección A2).

PyTorch es aquí solo la calculadora de matrices (DEC-15): no hay `nn.Module` ni autograd. Cada pieza tiene:

- `forward(x) -> (y, cache)`: la salida, y lo que la vuelta necesita recordar de esta ida.
- `backward(cache, dy) -> dx`: recibe el gradiente de la pérdida respecto a `y` y devuelve el de `x` (regla de la
  cadena). El de cada parámetro se suma en `grads`, para que una pieza usada varias veces reciba todas sus partes.

Los parámetros están en `params` y sus gradientes, con los mismos nombres, en `grads`. Las formas `(..., n)` indican
que da igual cuántas dimensiones haya delante (lote, posición): la pieza trabaja sobre la última.
"""
import math

import torch


def _normal(shape: tuple[int, ...], generator: torch.Generator, device, dtype) -> torch.Tensor:
    """Pesos iniciales: normal de desviación 0.02 (la de GPT-2).

    Se sortean en la CPU y luego se mueven: así la misma semilla da los mismos pesos en cualquier dispositivo.
    """
    return (torch.randn(shape, generator=generator, dtype=dtype) * 0.02).to(device)


class _Layer:
    """Lo común a las piezas con parámetros: guardarlos y tener a cero el gradiente de cada uno."""

    def __init__(self, **params: torch.Tensor):
        self.params = params
        self.grads = {name: torch.zeros_like(value) for name, value in params.items()}

    def zero_grad(self) -> None:
        for grad in self.grads.values():
            grad.zero_()


class Linear(_Layer):
    """`y = x W + b`: cada salida es una suma ponderada de las entradas. De `(..., n_in)` a `(..., n_out)`."""

    def __init__(self, n_in: int, n_out: int, *, generator: torch.Generator, device, dtype):
        super().__init__(
            weight=_normal((n_in, n_out), generator, device, dtype),
            bias=torch.zeros(n_out, device=device, dtype=dtype),
        )

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        return x @ self.params["weight"] + self.params["bias"], x

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        weight = self.params["weight"]
        n_in, n_out = weight.shape
        # Cada fila (de cualquier lote o posición) usó los mismos pesos: se juntan todas y sus partes se suman.
        x_rows, dy_rows = cache.reshape(-1, n_in), dy.reshape(-1, n_out)
        self.grads["weight"] += x_rows.T @ dy_rows
        self.grads["bias"] += dy_rows.sum(0)
        return dy @ weight.T


class Embedding(_Layer):
    """Una tabla con un vector por id. Sirve igual para los tokens y para las posiciones."""

    def __init__(self, n_ids: int, dim: int, *, generator: torch.Generator, device, dtype):
        super().__init__(weight=_normal((n_ids, dim), generator, device, dtype))

    @torch.no_grad()
    def forward(self, ids: torch.Tensor):
        return self.params["weight"][ids], ids

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> None:
        """Devuelve `None`: un id es un número entero y no tiene gradiente."""
        weight = self.grads["weight"]
        # `index_add_` suma también cuando un id se repite; `weight[ids] += dy` se quedaría con una sola de las partes.
        weight.index_add_(0, cache.reshape(-1), dy.reshape(-1, weight.shape[1]))


class LayerNorm(_Layer):
    """Deja cada vector con media 0 y varianza 1, y luego lo escala (`gain`) y lo desplaza (`bias`)."""

    def __init__(self, dim: int, *, device, dtype, eps: float = 1e-5):
        super().__init__(
            gain=torch.ones(dim, device=device, dtype=dtype),
            bias=torch.zeros(dim, device=device, dtype=dtype),
        )
        self.eps = eps

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        centered = x - x.mean(-1, keepdim=True)
        std = torch.sqrt(centered.pow(2).mean(-1, keepdim=True) + self.eps)
        normed = centered / std
        return normed * self.params["gain"] + self.params["bias"], (normed, std)

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        normed, std = cache
        dim = normed.shape[-1]
        self.grads["gain"] += (dy * normed).reshape(-1, dim).sum(0)
        self.grads["bias"] += dy.reshape(-1, dim).sum(0)
        d_normed = dy * self.params["gain"]
        # Cada entrada influye tres veces: en su propia salida, en la media y en la desviación del vector.
        through_mean = d_normed.mean(-1, keepdim=True)
        through_std = normed * (d_normed * normed).mean(-1, keepdim=True)
        return (d_normed - through_mean - through_std) / std


class GELU:
    """`y = x · Φ(x)`, con `Φ` la probabilidad acumulada de la normal: deja pasar lo positivo y frena lo negativo.

    No tiene parámetros. Es la no linealidad: sin ella, varias capas lineales seguidas valdrían lo mismo que una.
    """

    @torch.no_grad()
    def forward(self, x: torch.Tensor):
        return x * _normal_cdf(x), x

    @torch.no_grad()
    def backward(self, cache, dy: torch.Tensor) -> torch.Tensor:
        density = torch.exp(-0.5 * cache.pow(2)) / math.sqrt(2 * math.pi)
        return dy * (_normal_cdf(cache) + cache * density)


def _normal_cdf(x: torch.Tensor) -> torch.Tensor:
    return 0.5 * (1 + torch.erf(x / math.sqrt(2)))


class CrossEntropy:
    """La pérdida: softmax sobre los logits y `-log` de la probabilidad dada al token correcto, en media.

    Softmax y logaritmo van juntos para no calcular `exp` de un número grande ni `log` de cero.
    """

    @torch.no_grad()
    def forward(self, logits: torch.Tensor, targets: torch.Tensor):
        """`logits` es `(..., vocab)` y `targets`, `(...)`, el id correcto de cada fila."""
        # Restar el máximo no cambia el softmax y deja el mayor exponente en `exp(0)`.
        shifted = logits - logits.amax(-1, keepdim=True)
        log_probs = shifted - shifted.exp().sum(-1, keepdim=True).log()
        picked = log_probs.gather(-1, targets.unsqueeze(-1))
        return -picked.mean(), (log_probs, targets)

    @torch.no_grad()
    def backward(self, cache, dy: float = 1.0) -> torch.Tensor:
        """El gradiente es «lo predicho menos lo correcto»: las probabilidades menos un 1 en el token acertado."""
        log_probs, targets = cache
        grad = log_probs.exp()
        index = targets.unsqueeze(-1)
        grad.scatter_add_(-1, index, grad.new_full(index.shape, -1.0))
        return grad * (dy / targets.numel())
