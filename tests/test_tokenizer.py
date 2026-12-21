"""El tokenizador a mano del Aula (A1): ida y vuelta sin pérdida, determinista y con errores que se explican."""
import random
import unittest

from gvmc.types.tiny.tokenizer import Tokenizer


class TokenizerTest(unittest.TestCase):
    def assert_round_trip(self, tokenizer, data):
        ids = tokenizer.encode(data)
        self.assertEqual(tokenizer.decode(ids), data)
        return ids

    def test_vocab_256_is_one_token_per_byte(self):
        tokenizer = Tokenizer.train(b"abababab", 256)
        self.assertEqual(tokenizer.merges, [])
        self.assertEqual(tokenizer.encode(b"abab"), [97, 98, 97, 98])

    def test_vocab_below_256_is_refused(self):
        with self.assertRaisesRegex(ValueError, "vocab_size.*256.*255"):
            Tokenizer.train(b"abc", 255)

    def test_empty_input(self):
        tokenizer = Tokenizer.train(b"", 300)
        self.assertEqual(tokenizer.vocab_size, 256)
        self.assertEqual(tokenizer.encode(b""), [])
        self.assertEqual(tokenizer.decode([]), b"")

    def test_input_shorter_than_a_pair(self):
        tokenizer = Tokenizer.train(b"a", 300)
        self.assertEqual(tokenizer.merges, [])
        self.assertEqual(self.assert_round_trip(tokenizer, b"a"), [97])

    def test_trained_merge_shortens_the_text(self):
        tokenizer = Tokenizer.train(b"ababab", 257)
        self.assertEqual(tokenizer.merges, [(97, 98)])
        self.assertEqual(tokenizer.encode(b"ababab"), [256, 256, 256])

    def test_merges_build_on_merges(self):
        tokenizer = Tokenizer.train(b"abcabcabc", 258)
        self.assertEqual(tokenizer.encode(b"abc"), [257])
        self.assertEqual(tokenizer.decode([257]), b"abc")

    def test_vocab_larger_than_the_merges_available(self):
        # "abab" da una fusión; después el par que queda solo aparece una vez y no se fusiona.
        tokenizer = Tokenizer.train(b"abab", 1000)
        self.assertEqual(tokenizer.vocab_size, 257)

    def test_overlapping_pairs_count_once_per_replacement(self):
        # "aaa" solo admite un reemplazo de "aa": no se repite, no hay fusión.
        self.assertEqual(Tokenizer.train(b"aaa", 300).merges, [])
        tokenizer = Tokenizer.train(b"aaaa", 257)
        self.assertEqual(tokenizer.merges, [(97, 97)])
        self.assertEqual(self.assert_round_trip(tokenizer, b"aaaa"), [256, 256])
        self.assertEqual(self.assert_round_trip(tokenizer, b"aaaaa"), [256, 256, 97])

    def test_tie_goes_to_the_smallest_pair(self):
        # "xy" y "ab" aparecen dos veces; "xy" va antes en el texto, "ab" tiene ids menores.
        tokenizer = Tokenizer.train(b"xy_xy.ab-ab", 257)
        self.assertEqual(tokenizer.merges, [(97, 98)])

    def test_training_is_deterministic(self):
        data = b"def f(x):\n    return f(x)\n" * 20
        self.assertEqual(Tokenizer.train(data, 290).merges, Tokenizer.train(data, 290).merges)

    def test_first_merges_are_the_smaller_training(self):
        data = b"def f(x):\n    return f(x)\n" * 20
        self.assertEqual(Tokenizer.train(data, 270).merges, Tokenizer.train(data, 290).merges[:14])

    def test_all_byte_values_and_non_utf8(self):
        every = bytes(range(256))
        data = every * 3 + b"\xff\xfe\x80\x00\xc3"
        tokenizer = Tokenizer.train(data, 600)
        self.assert_round_trip(tokenizer, data)
        self.assert_round_trip(tokenizer, every[::-1])

    def test_multibyte_characters(self):
        data = "año, niño, 🙂🙂".encode()
        tokenizer = Tokenizer.train(data, 300)
        self.assert_round_trip(tokenizer, data)
        self.assertEqual(len(Tokenizer.train(b"", 256).encode("ñ".encode())), 2)

    def test_random_bytes_round_trip(self):
        rng = random.Random(1)
        tokenizer = Tokenizer.train(bytes(rng.randrange(8) for _ in range(5000)), 400)
        for size in (0, 1, 2, 17, 1000):
            self.assert_round_trip(tokenizer, rng.randbytes(size))

    def test_ids_beyond_the_surrogate_range(self):
        # Los ids se guardan como caracteres; a partir de 0xD800 son sustitutos sueltos y deben seguir valiendo.
        tokenizer = Tokenizer([(97, 98)] * (0xD800 - 256 + 1))
        self.assertEqual(tokenizer.decode([0xD800]), b"ab")

    def test_unknown_id_is_refused(self):
        tokenizer = Tokenizer.train(b"abab", 257)
        for bad in (257, -1):
            with self.assertRaisesRegex(ValueError, f"id {bad} desconocido"):
                tokenizer.decode([97, bad])


if __name__ == "__main__":
    unittest.main()
