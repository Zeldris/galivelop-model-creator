"""El optimizador escrito a mano: AdamW, recorte del gradiente y ritmo de aprendizaje (tarea A3).

Sigue DEC-15: PyTorch es solo la calculadora de matrices. `torch.optim` solo se usa en los tests, para comprobarlo.
Todo trabaja sobre las ternas `(nombre, parámetro, gradiente)` de `named_params()` y cambia los tensores en el sitio.
"""
import math
from collections.abc import Iterable

import torch

Params = Iterable[tuple[str, torch.Tensor, torch.Tensor]]


class AdamW:
    """Adam con el decaimiento de pesos aparte.

    Por cada parámetro guarda la media móvil del gradiente (`m`, hacia dónde va) y la de su cuadrado (`v`, cuánto se
    mueve): el paso es `m / √v`, así que todos avanzan a un ritmo parecido aunque sus gradientes sean muy distintos.
    El decaimiento encoge un poco el parámetro en cada paso y solo se aplica a las matrices (pesos y tablas), no a los
    vectores (sesgos y ganancias).
    """

    def __init__(self, params: Params, *, lr: float, betas: tuple[float, float] = (0.9, 0.99), eps: float = 1e-8,
                 weight_decay: float = 0.1):
        self.params = [(param, grad) for _, param, grad in params]
        self.lr, self.betas, self.eps, self.weight_decay = lr, betas, eps, weight_decay
        self.steps = 0
        self.means = [torch.zeros_like(param) for param, _ in self.params]
        self.squares = [torch.zeros_like(param) for param, _ in self.params]

    @torch.no_grad()
    def step(self, lr: float | None = None) -> None:
        """Un paso con los gradientes que haya; `lr` cambia el ritmo solo para este paso."""
        lr = self.lr if lr is None else lr
        beta1, beta2 = self.betas
        self.steps += 1
        # Las dos medias empiezan en cero: se corrigen para que los primeros pasos no salgan pequeños.
        mean_fix, square_fix = 1 - beta1 ** self.steps, 1 - beta2 ** self.steps
        for (param, grad), mean, square in zip(self.params, self.means, self.squares):
            if param.dim() >= 2:
                param.mul_(1 - lr * self.weight_decay)
            mean.mul_(beta1).add_(grad, alpha=1 - beta1)
            square.mul_(beta2).addcmul_(grad, grad, value=1 - beta2)
            denom = square.sqrt().div_(math.sqrt(square_fix)).add_(self.eps)
            param.addcdiv_(mean, denom, value=-lr / mean_fix)


@torch.no_grad()
def clip_grad_norm(params: Params, max_norm: float) -> float:
    """Si la norma de todos los gradientes juntos pasa de `max_norm`, los encoge en proporción. Devuelve la norma."""
    grads = [grad for _, _, grad in params]
    norm = math.sqrt(sum(grad.pow(2).sum().item() for grad in grads))
    if norm > max_norm:
        scale = max_norm / (norm + 1e-6)
        for grad in grads:
            grad.mul_(scale)
    return norm


def lr_at(step: int, total: int, peak: float, warmup: int, floor: float = 0.1) -> float:
    """El ritmo del paso `step` (desde 0): sube en línea recta durante `warmup` pasos y luego baja en coseno.

    Termina en `floor * peak`. Al principio las medias de AdamW aún no son de fiar, y al final interesan pasos finos.
    """
    if step < warmup:
        return peak * (step + 1) / warmup
    done = min(1.0, (step - warmup) / max(1, total - 1 - warmup))
    return peak * (floor + (1 - floor) * 0.5 * (1 + math.cos(math.pi * done)))
