"""HTTP interface for the extraction, matching and query services (internal network only)."""
from fastapi import FastAPI
from pydantic import BaseModel

from . import extract_llm, extract_rules, matcher, query
from .schema import Document, Item

app = FastAPI(title="ZelenTrace services")


class MatchRequest(BaseModel):
    items: list[Item]
    cadastre: dict


class QueryRequest(BaseModel):
    question: str
    documents: list[Document]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/extract")
def extract(doc: Document, llm: bool = False) -> list[Item]:
    return (extract_llm if llm else extract_rules).extract(doc)


@app.post("/match")
def match(request: MatchRequest) -> list[dict]:
    return matcher.match(request.items, matcher.load_trees(request.cadastre))


@app.post("/query")
def ask(request: QueryRequest) -> dict:
    return {"sources": query.search(request.question, request.documents)}
