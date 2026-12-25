from dataclasses import dataclass

from app.embedding import HashingEmbedder


@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    text: str


class InMemoryVectorStore:
    def __init__(self, embedder: HashingEmbedder):
        self.embedder = embedder
        self._items: list[tuple[Chunk, list[float]]] = []

    def add(self, chunks: list[Chunk]) -> None:
        for chunk in chunks:
            self._items.append((chunk, self.embedder.embed(chunk.text)))

    def search(self, query: str, k: int = 3) -> list[tuple[Chunk, float]]:
        """Return the k best chunks by cosine score; ties go to the smaller chunk id."""
        if k <= 0:
            return []
        q = self.embedder.embed(query)
        scored = [(chunk, sum(a * b for a, b in zip(q, vec))) for chunk, vec in self._items]
        scored.sort(key=lambda pair: (-pair[1], pair[0].id))
        return scored[:k]
