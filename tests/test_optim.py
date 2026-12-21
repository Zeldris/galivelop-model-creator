"""`optim.py` contra `torch.optim.AdamW` y `clip_grad_norm_`, con los mismos gradientes."""
import unittest

import torch

from gvmc.types.tiny.model import GPTConfig, TinyGPT
from gvmc.types.tiny.optim import AdamW, clip_grad_norm, lr_at

CONFIG = GPTConfig(vocab_size=11, context=6, n_embd=8, n_head=2, n_layer=1)


def model() -> TinyGPT:
    return TinyGPT(CONFIG, seed=0, device="cpu", dtype=torch.float64)


def rand(shape, generator) -> torch.Tensor:
    return torch.randn(shape, generator=generator, dtype=torch.float64)


class AdamWTest(unittest.TestCase):
    def test_matches_torch_adamw_over_several_steps_and_rates(self):
        params = list(model().named_params())
        reference = [param.clone() for _, param, _ in params]
        theirs = torch.optim.AdamW(
            [{"params": [p for p in reference if p.dim() >= 2], "weight_decay": 0.1},
             {"params": [p for p in reference if p.dim() < 2], "weight_decay": 0.0}],
            lr=0.01, betas=(0.8, 0.95), eps=1e-8,
        )
        ours = AdamW(params, lr=0.01, betas=(0.8, 0.95), eps=1e-8, weight_decay=0.1)
        generator = torch.Generator().manual_seed(1)
        for lr in (0.01, 0.02, 0.005, 0.01, 0.001):
            for (_, _, grad), other in zip(params, reference):
                grad.copy_(rand(grad.shape, generator))
                other.grad = grad.clone()
            for group in theirs.param_groups:
                group["lr"] = lr
            theirs.step()
            ours.step(lr)
        for (name, param, _), other in zip(params, reference):
            with self.subTest(name):
                torch.testing.assert_close(param, other, rtol=1e-10, atol=1e-12)


class ClipTest(unittest.TestCase):
    def check(self, max_norm: float):
        params = list(model().named_params())
        generator = torch.Generator().manual_seed(2)
        reference = []
        for _, param, grad in params:
            grad.copy_(rand(grad.shape, generator))
            reference.append(param.clone())
            reference[-1].grad = grad.clone()
        expected = torch.nn.utils.clip_grad_norm_(reference, max_norm)
        self.assertAlmostEqual(clip_grad_norm(params, max_norm), expected.item(), places=9)
        for (name, _, grad), other in zip(params, reference):
            torch.testing.assert_close(grad, other.grad, msg=name)

    def test_large_gradients_are_scaled_like_torch(self):
        self.check(0.5)

    def test_small_gradients_are_left_alone(self):
        self.check(1e6)


class RateTest(unittest.TestCase):
    def test_warmup_then_cosine_down_to_the_floor(self):
        rates = [lr_at(step, 20, 1.0, 5, floor=0.1) for step in range(20)]
        for got, expected in zip(rates, (0.2, 0.4, 0.6, 0.8, 1.0)):
            self.assertAlmostEqual(got, expected)
        self.assertEqual(rates[5:], sorted(rates[5:], reverse=True))
        self.assertAlmostEqual(rates[-1], 0.1)

    def test_no_warmup_starts_at_the_peak(self):
        self.assertAlmostEqual(lr_at(0, 10, 2.0, 0), 2.0)


if __name__ == "__main__":
    unittest.main()
