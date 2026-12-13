"""Data contracts shared by extraction, matching and review."""
from typing import Literal

from pydantic import BaseModel, Field

ItemType = Literal["removal", "replacement_obligation"]


class Document(BaseModel):
    id: str
    name: str
    text: str  # pages separated by form feed (\f)


class Evidence(BaseModel):
    doc_id: str
    page: int
    start: int
    end: int
    quote: str


class Item(BaseModel):
    id: str
    type: ItemType
    species: str | None = None
    latin_name: str | None = None
    quantity: int = Field(ge=1, le=10_000)
    parcel_id: str | None = None
    lat: float | None = None
    lon: float | None = None
    deadline_months: int | None = None
    evidence: Evidence | None = None
    warnings: list[str] = []
