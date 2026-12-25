import math
import re
import zlib

STOPWORDS = frozenset(
    "a an and are as at be by can for from has have if in is it its of on or "
    "the their there this to was we were will with you your".split()
)


class HashingEmbedder:
    """Bag-of-words embedder: each kept token adds 1 to a hashed bucket, then the vector is normalised."""

    def __init__(self, dim: int = 1024):
        if dim <= 0:
            raise ValueError("dim must be positive")
        self.dim = dim

    def tokens(self, text: str) -> list[str]:
        return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for token in self.tokens(text):
            # crc32 is stable across runs, unlike the salted built-in hash().
            vector[zlib.crc32(token.encode()) % self.dim] += 1
        length = math.sqrt(sum(x * x for x in vector))
        if length == 0:
            return vector
        return [x / length for x in vector]
