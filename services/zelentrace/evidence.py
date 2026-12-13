"""Tie every extracted fact to a verbatim span of its source document."""
from .schema import Document, Evidence


def locate(doc: Document, quote: str) -> Evidence | None:
    """Return the span of `quote` in `doc`, or None if it is not there verbatim."""
    start = doc.text.find(quote) if quote else -1
    if start < 0:
        return None
    return Evidence(
        doc_id=doc.id,
        page=doc.text.count("\f", 0, start) + 1,
        start=start,
        end=start + len(quote),
        quote=quote,
    )
