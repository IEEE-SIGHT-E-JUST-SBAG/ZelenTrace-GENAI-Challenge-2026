"""Plain-language lookup that always returns source passages.

Lexical baseline for offline use. The deployed system routes this through the
GENIE.AI ChatQnA pipeline (multilingual embeddings, retrieval, reranking).
"""
import re

from .evidence import locate
from .schema import Document

WORD = re.compile(r"\w{3,}")


def search(question: str, docs: list[Document], top_k: int = 3) -> list[dict]:
    terms = {w.casefold()[:5] for w in WORD.findall(question)}  # crude stemming
    hits = []
    for doc in docs:
        for line in doc.text.splitlines():
            line = line.strip()
            shared = terms & {w.casefold()[:5] for w in WORD.findall(line)}
            if shared:
                hits.append((len(shared), locate(doc, line)))
    hits.sort(key=lambda h: -h[0])
    return [evidence.model_dump() for _, evidence in hits[:top_k]]
