"""Cada pieza de `layers.py` contra PyTorch: la salida con `torch.nn.functional` y los gradientes con autograd."""
import unittest

import torch
import torch.nn.functional as F

from gvmc.types.tiny.layers import GELU, CrossEntropy, Embedding, LayerNorm, Linear

CPU = {"device": "cpu", "dtype": torch.float64}


def rand(*shape: int, seed: int = 0) -> torch.Tensor:
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)


def generator(seed: int = 1) -> torch.Generator:
    return torch.Generator().manual_seed(seed)


class LayerCase(unittest.TestCase):
    def assert_close(self, got: torch.Tensor, expected: torch.Tensor):
        self.assertEqual(got.shape, expected.shape)
        self.assertEqual(got.dtype, expected.dtype)
        torch.testing.assert_close(got, expected, rtol=1e-10, atol=1e-10)

    def check(self, layer, reference, x, dy, params=()):
        """Ida y vuelta de `layer` contra `reference(x, *parámetros)`, con los parámetros en el orden de `params`."""
        y, cache = layer.forward(x)
        dx = layer.backward(cache, dy)
        x_ref = x.clone().requires_grad_()
        params_ref = [layer.params[name].clone().requires_grad_() for name in params]
        y_ref = reference(x_ref, *params_ref)
        y_ref.backward(dy)
        self.assert_close(y, y_ref.detach())
        self.assert_close(dx, x_ref.grad)
        for name, param in zip(params, params_ref):
            self.assert_close(layer.grads[name], param.grad)


def linear(seed: int = 1) -> Linear:
    layer = Linear(4, 3, generator=generator(seed), **CPU)
    layer.params["weight"] = rand(4, 3, seed=10)
    layer.params["bias"] = rand(3, seed=11)
    return layer


def linear_reference(x, weight, bias):
    return F.linear(x, weight.T, bias)


class LinearTest(LayerCase):
    def test_gradients_match_autograd(self):
        self.check(linear(), linear_reference, rand(2, 5, 4), rand(2, 5, 3, seed=2), ("weight", "bias"))

    def test_two_backwards_accumulate_until_zero_grad(self):
        layer = linear()
        weight, bias = (layer.params[name].clone().requires_grad_() for name in ("weight", "bias"))
        for seed in (3, 4):
            x, dy = rand(5, 4, seed=seed), rand(5, 3, seed=seed + 10)
            layer.backward(layer.forward(x)[1], dy)
            linear_reference(x, weight, bias).backward(dy)
        self.assert_close(layer.grads["weight"], weight.grad)
        self.assert_close(layer.grads["bias"], bias.grad)
        layer.zero_grad()
        self.assertEqual(sum(grad.abs().sum().item() for grad in layer.grads.values()), 0)

    def test_init_is_seeded(self):
        first, again, other = (Linear(4, 3, generator=generator(seed), **CPU) for seed in (7, 7, 8))
        self.assert_close(first.params["weight"], again.params["weight"])
        self.assertFalse(torch.equal(first.params["weight"], other.params["weight"]))


class EmbeddingTest(LayerCase):
    def test_repeated_ids_accumulate_over_two_backwards(self):
        layer = Embedding(6, 3, generator=generator(), **CPU)
        weight = layer.params["weight"].clone().requires_grad_()
        for seed in (3, 4):
            ids = torch.tensor([[1, 1, 4], [4, 1, 0]])
            dy = rand(2, 3, 3, seed=seed)
            y, cache = layer.forward(ids)
            self.assertIsNone(layer.backward(cache, dy))
            y_ref = F.embedding(ids, weight)
            y_ref.backward(dy)
            self.assert_close(y, y_ref.detach())
        self.assert_close(layer.grads["weight"], weight.grad)


class LayerNormTest(LayerCase):
    def test_gradients_match_autograd(self):
        layer = LayerNorm(4, **CPU)
        layer.params["gain"] = rand(4, seed=10)
        layer.params["bias"] = rand(4, seed=11)

        def reference(x, gain, bias):
            return F.layer_norm(x, (4,), gain, bias, eps=layer.eps)

        self.check(layer, reference, rand(2, 5, 4) * 3 + 1, rand(2, 5, 4, seed=2), ("gain", "bias"))


class GELUTest(LayerCase):
    def test_gradients_match_autograd(self):
        self.check(GELU(), F.gelu, rand(2, 5, 4) * 3, rand(2, 5, 4, seed=2))


class CrossEntropyTest(LayerCase):
    def check_loss(self, logits, targets):
        loss = CrossEntropy()
        value, cache = loss.forward(logits, targets)
        grad = loss.backward(cache)
        logits_ref = logits.clone().requires_grad_()
        value_ref = F.cross_entropy(logits_ref.reshape(-1, logits.shape[-1]), targets.reshape(-1))
        value_ref.backward()
        self.assert_close(value, value_ref.detach())
        self.assert_close(grad, logits_ref.grad)
        return value

    def test_gradients_match_autograd(self):
        self.check_loss(rand(2, 3, 5), torch.tensor([[0, 4, 2], [2, 2, 1]]))

    def test_huge_logit_stays_finite(self):
        logits = rand(2, 5)
        logits[0, 3] = 1000.0
        value = self.check_loss(logits, torch.tensor([1, 2]))
        self.assertTrue(torch.isfinite(value))
        self.assertGreater(value.item(), 100)


if __name__ == "__main__":
    unittest.main()
