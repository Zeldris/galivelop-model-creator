"""Tokenizador a mano: bytes y BPE (lección A1, `docs/aula/a1-tokenizador.md`).

Un token es un número. Aquí los 256 primeros son los 256 bytes, así que cualquier archivo se puede escribir sin
preparar nada. BPE («byte pair encoding») añade tokens: busca la pareja de tokens vecinos que más se repite, le da un
número nuevo, la sustituye en todo el texto y vuelve a empezar.

Para que sustituir y contar lo haga Python en C, cada token se guarda como un carácter: el token `n` es `chr(n)`.
Decodificar bytes como `latin-1` hace justo eso con los 256 primeros (el byte `n` pasa a `chr(n)`), sin fallar nunca.
"""
from collections import Counter


def _best_pair(text: str) -> tuple[str | None, int]:
    """La pareja de vecinos más repetida y cuántas veces se puede sustituir; a igualdad, la de números menores."""
    counts = Counter(zip(text, text[1:]))
    best, best_count = None, 0
    for (left, right), count in counts.items():
        if count < best_count:
            continue
        if left == right:
            # En "aaaa" hay tres parejas "aa" solapadas, pero solo dos sustituciones: se cuentan esas.
            count = text.count(left + right)
        pair = left + right
        if count > best_count or (count == best_count and pair < best):
            best, best_count = pair, count
    return best, best_count


class Tokenizer:
    """Los 256 bytes más una lista ordenada de fusiones: la fusión `i` crea el token `256 + i`."""

    def __init__(self, merges: list[tuple[int, int]]):
        self.merges = list(merges)
        self._bytes = [bytes([n]) for n in range(256)]
        for left, right in self.merges:
            self._bytes.append(self._bytes[left] + self._bytes[right])

    @property
    def vocab_size(self) -> int:
        return len(self._bytes)

    @classmethod
    def train(cls, data: bytes, vocab_size: int) -> "Tokenizer":
        """Aprende hasta `vocab_size - 256` fusiones; para antes si ya ninguna pareja se repite."""
        if vocab_size < 256:
            raise ValueError(f"vocab_size tiene que ser al menos 256 (un token por byte), no {vocab_size}")
        text = data.decode("latin-1")
        merges = []
        for new_id in range(256, vocab_size):
            pair, count = _best_pair(text)
            if count < 2:
                break
            merges.append((ord(pair[0]), ord(pair[1])))
            text = text.replace(pair, chr(new_id))
        return cls(merges)

    def encode(self, data: bytes) -> list[int]:
        """Aplica las fusiones en el orden en que se aprendieron."""
        text = data.decode("latin-1")
        for new_id, (left, right) in enumerate(self.merges, start=256):
            text = text.replace(chr(left) + chr(right), chr(new_id))
        return [ord(symbol) for symbol in text]

    def token_bytes(self, token: int) -> bytes:
        if not 0 <= token < self.vocab_size:
            raise ValueError(f"id {token} desconocido: este tokenizador tiene ids de 0 a {self.vocab_size - 1}")
        return self._bytes[token]

    def decode(self, ids: list[int]) -> bytes:
        return b"".join(self.token_bytes(token) for token in ids)
