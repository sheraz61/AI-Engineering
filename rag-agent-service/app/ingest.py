import pathlib

from app.chunking import chunk_words
from app.store import Chunk


def load_chunks(folder: str | pathlib.Path, size: int = 60, overlap: int = 10) -> list[Chunk]:
    """Chunk every .md file in folder, in file-name order. Chunk ids look like "shipping#0"."""
    chunks = []
    for path in sorted(pathlib.Path(folder).glob("*.md")):
        doc_id = path.stem
        text = path.read_text(encoding="utf-8")
        for i, piece in enumerate(chunk_words(text, size, overlap)):
            chunks.append(Chunk(id=f"{doc_id}#{i}", doc_id=doc_id, text=piece))
    return chunks
