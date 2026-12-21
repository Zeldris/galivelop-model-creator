"""`model.py` contra PyTorch: el mismo cálculo escrito con `torch.nn.functional` y derivado por autograd."""
import math
import unittest

import torch
import torch.nn.functional as F

from gvmc.types.tiny.model import MLP, Block, CausalSelfAttention, GPTConfig, TinyGPT

CPU = {"device": "cpu", "dtype": torch.float64}
CONFIG = GPTConfig(vocab_size=11, context=6, n_embd=8, n_head=2, n_layer=2)


def rand(*shape: int, seed: int = 0) -> torch.Tensor:
    return torch.randn(shape, generator=torch.Generator().manual_seed(seed), dtype=torch.float64)


def rand_ids(*shape: int, seed: int = 0) -> torch.Tensor:
    return torch.randint(CONFIG.vocab_size, shape, generator=torch.Generator().manual_seed(seed))


def randomize(piece, seed: int = 100) -> None:
    """Pesos grandes y distintos: con los iniciales (casi cero) un error de la vuelta podría no notarse."""
    for offset, (_, param, _) in enumerate(piece.named_params()):
        param.copy_(rand(*param.shape, seed=seed + offset) * 0.5)


def leaves(piece) -> dict:
    return {name: param.clone().requires_grad_() for name, param, _ in piece.named_params()}


def linear_ref(params, name, x):
    return F.linear(x, params[f"{name}.weight"].T, params[f"{name}.bias"])


def norm_ref(params, name, x):
    return F.layer_norm(x, (x.shape[-1],), params[f"{name}.gain"], params[f"{name}.bias"], eps=1e-5)


def attention_ref(params, x, n_head, prefix=""):
    qkv = linear_ref(params, prefix + "qkv", x)
    q, k, v = (
        part.reshape(*part.shape[:-1], n_head, part.shape[-1] // n_head).transpose(-3, -2)
        for part in qkv.chunk(3, dim=-1)
    )
    mixed = F.scaled_dot_product_attention(q, k, v, is_causal=True)
    return linear_ref(params, prefix + "proj", mixed.transpose(-3, -2).flatten(-2))


def mlp_ref(params, x, prefix=""):
    return linear_ref(params, prefix + "down", F.gelu(linear_ref(params, prefix + "up", x)))


def block_ref(params, x, n_head, prefix=""):
    x = x + attention_ref(params, norm_ref(params, prefix + "norm_attn", x), n_head, prefix + "attn.")
    return x + mlp_ref(params, norm_ref(params, prefix + "norm_mlp", x), prefix + "mlp.")


def model_ref(params, ids, config):
    """Los logits y los vectores que entran al primer bloque, con su gradiente guardado."""
    positions = torch.arange(ids.shape[-1])
    embedded = F.embedding(ids, params["tokens.weight"]) + F.embedding(positions, params["positions.weight"])
    embedded.retain_grad()
    x = embedded
    for i in range(config.n_layer):
        x = block_ref(params, x, config.n_head, f"blocks.{i}.")
    return linear_ref(params, "head", norm_ref(params, "norm", x)), embedded


class Case(unittest.TestCase):
    def assert_close(self, got: torch.Tensor, expected: torch.Tensor):
        self.assertEqual(got.shape, expected.shape)
        self.assertEqual(got.dtype, expected.dtype)
        torch.testing.assert_close(got, expected, rtol=1e-9, atol=1e-10)

    def assert_grads(self, piece, params):
        for name, _, grad in piece.named_params():
            with self.subTest(name):
                self.assert_close(grad, params[name].grad)

    def check(self, piece, reference, x):
        randomize(piece)
        params = leaves(piece)
        y, cache = piece.forward(x)
        dy = rand(*y.shape, seed=2)
        dx = piece.backward(cache, dy)
        x_ref = x.clone().requires_grad_()
        y_ref = reference(params, x_ref)
        y_ref.backward(dy)
        self.assert_close(y, y_ref.detach())
        self.assert_close(dx, x_ref.grad)
        self.assert_grads(piece, params)


def kw() -> dict:
    return {"generator": torch.Generator().manual_seed(1), **CPU}


class PiecesTest(Case):
    def test_attention_matches_autograd(self):
        self.check(CausalSelfAttention(8, 2, **kw()), lambda p, x: attention_ref(p, x, 2), rand(3, 5, 8))

    def test_mlp_matches_autograd(self):
        self.check(MLP(8, **kw()), mlp_ref, rand(3, 5, 8))

    def test_block_matches_autograd(self):
        self.check(Block(8, 2, **kw()), lambda p, x: block_ref(p, x, 2), rand(3, 5, 8))


class ModelTest(Case):
    def test_gradients_match_autograd(self):
        model = TinyGPT(CONFIG, seed=0, **CPU)
        randomize(model)
        params = leaves(model)
        ids = rand_ids(3, CONFIG.context)
        ids[0, :3] = 4  # un id repetido tiene que sumar todas sus partes
        logits, cache = model.forward(ids)
        dlogits = rand(*logits.shape, seed=2)
        dx = model.backward(cache, dlogits)
        logits_ref, embedded = model_ref(params, ids, CONFIG)
        logits_ref.backward(dlogits)
        self.assert_close(logits, logits_ref.detach())
        self.assert_close(dx, embedded.grad)
        self.assert_grads(model, params)

    def test_loss_and_backward_matches_autograd(self):
        model = TinyGPT(CONFIG, seed=0, **CPU)
        randomize(model)
        params = leaves(model)
        ids, targets = rand_ids(2, 5), rand_ids(2, 5, seed=1)
        loss = model.loss_and_backward(ids, targets)
        logits_ref, _ = model_ref(params, ids, CONFIG)
        loss_ref = F.cross_entropy(logits_ref.reshape(-1, CONFIG.vocab_size), targets.reshape(-1))
        loss_ref.backward()
        self.assert_close(loss, loss_ref.detach())
        self.assert_grads(model, params)
        model.zero_grad()
        self.assertEqual(sum(grad.abs().sum().item() for _, _, grad in model.named_params()), 0)

    def test_later_tokens_do_not_reach_earlier_logits(self):
        model = TinyGPT(CONFIG, seed=0, **CPU)
        randomize(model)
        ids = rand_ids(CONFIG.context)
        changed = ids.clone()
        changed[4] = (changed[4] + 1) % CONFIG.vocab_size
        logits, cache = model.forward(ids)
        other, _ = model.forward(changed)
        self.assert_close(other[:4], logits[:4])
        self.assertFalse(torch.allclose(other[4:], logits[4:]))
        dlogits = torch.zeros_like(logits)
        dlogits[:4] = rand(4, CONFIG.vocab_size)
        dx = model.backward(cache, dlogits)
        self.assertEqual(dx[4:].abs().sum().item(), 0)
        self.assertGreater(dx[:4].abs().sum().item(), 0)

    def test_sequence_longer_than_context_is_rejected(self):
        model = TinyGPT(CONFIG, seed=0, **CPU)
        with self.assertRaisesRegex(ValueError, "7 tokens y el contexto es de 6"):
            model.forward(rand_ids(2, CONFIG.context + 1))

    def test_width_not_divisible_by_heads_is_rejected(self):
        with self.assertRaisesRegex(ValueError, r"n_embd \(8\) no es divisible por n_head \(3\)"):
            TinyGPT(GPTConfig(vocab_size=11, context=6, n_embd=8, n_head=3, n_layer=1), seed=0, **CPU)

    def test_named_params_cover_every_parameter_once(self):
        n, v, c, layers = CONFIG.n_embd, CONFIG.vocab_size, CONFIG.context, CONFIG.n_layer
        names, params, grads = zip(*TinyGPT(CONFIG, seed=0, **CPU).named_params())
        self.assertEqual(len(set(names)), len(names))
        self.assertEqual(len({id(param) for param in params}), len(params))
        self.assertEqual([grad.shape for grad in grads], [param.shape for param in params])
        # La fórmula de la lección A2: tablas, bloques, última norma y cabeza.
        expected = v * n + c * n + layers * (12 * n * n + 13 * n) + 2 * n + n * v + v
        self.assertEqual(sum(param.numel() for param in params), expected)

    def test_init_is_seeded_and_keeps_device_and_dtype(self):
        first, again, other = (TinyGPT(CONFIG, seed=seed, device="cpu", dtype=torch.float32) for seed in (7, 7, 8))
        for (name, a, grad), (_, b, _) in zip(first.named_params(), again.named_params()):
            self.assertTrue(torch.equal(a, b), name)
            self.assertEqual((a.dtype, a.device.type, grad.dtype), (torch.float32, "cpu", torch.float32))
        self.assertFalse(torch.equal(first.tokens.params["weight"], other.tokens.params["weight"]))
        self.assertEqual(first.forward(rand_ids(2, 3))[0].dtype, torch.float32)

    def test_initial_loss_is_near_uniform_and_gradient_steps_lower_it(self):
        model = TinyGPT(CONFIG, seed=0, **CPU)
        ids, targets = rand_ids(4, CONFIG.context), rand_ids(4, CONFIG.context, seed=1)
        losses = []
        for _ in range(6):
            model.zero_grad()
            losses.append(model.loss_and_backward(ids, targets).item())
            for _, param, grad in model.named_params():
                param -= 0.1 * grad
        self.assertAlmostEqual(losses[0], math.log(CONFIG.vocab_size), delta=0.1)
        self.assertEqual(losses, sorted(losses, reverse=True))
        self.assertLess(losses[-1], losses[0] - 0.1)


if __name__ == "__main__":
    unittest.main()
