import re
from typing import Protocol

I_DONT_KNOW = "I don't know based on the documents."

# A context line in a prompt looks like: "[returns#1] Refunds take 5 days."
CONTEXT_LINE = re.compile(r"^\[([^\]]+)\]\s*(.+)$")


class LLM(Protocol):
    def complete(self, prompt: str) -> str: ...


class FakeLLM:
    """Offline stand-in for a model: answers with the first sentence of the first context line, cited."""

    def complete(self, prompt: str) -> str:
        for line in prompt.splitlines():
            match = CONTEXT_LINE.match(line.strip())
            if match:
                chunk_id, text = match.groups()
                first_sentence = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
                return f"{first_sentence} [{chunk_id}]"
        return I_DONT_KNOW
