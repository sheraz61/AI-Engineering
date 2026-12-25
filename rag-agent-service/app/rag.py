import re
from dataclasses import dataclass, field

from app.llm import I_DONT_KNOW, LLM
from app.store import Chunk, InMemoryVectorStore

CITATION = re.compile(r"\[([^\]]+)\]")


@dataclass
class Answer:
    text: str
    citations: list[str] = field(default_factory=list)


def build_prompt(question: str, chunks: list[Chunk]) -> str:
    context = "\n".join(f"[{c.id}] {c.text}" for c in chunks)
    return (
        "Answer the question using only the context below. "
        "Cite every fact with the id of its chunk in square brackets, like [returns#0]. "
        f"If the context does not contain the answer, reply exactly: {I_DONT_KNOW}\n"
        f"Context:\n{context}\n"
        f"Question: {question}\n"
        "Answer:"
    )


def answer(
    question: str,
    store: InMemoryVectorStore,
    llm: LLM,
    k: int = 3,
    min_score: float = 0.1,
) -> Answer:
    hits = [(chunk, score) for chunk, score in store.search(question, k) if score >= min_score]
    # Decide "I don't know" before spending a model call.
    if not hits:
        return Answer(I_DONT_KNOW)

    chunks = [chunk for chunk, _ in hits]
    reply = llm.complete(build_prompt(question, chunks)).strip()

    allowed = {c.id for c in chunks}
    citations = []
    for cid in CITATION.findall(reply):
        if cid in allowed and cid not in citations:
            citations.append(cid)
    return Answer(reply, citations)
