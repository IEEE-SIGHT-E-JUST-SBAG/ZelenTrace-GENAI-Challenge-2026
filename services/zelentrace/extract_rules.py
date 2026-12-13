"""Deterministic baseline extractor for the synthetic Macedonian permit layout.

It lets the pipeline run without a GPU and gives the LLM extractor a baseline to beat.
It is NOT expected to generalise to real permits.
"""
import re

from .evidence import locate
from .schema import Document, Item

PARCEL = re.compile(r"КП\s*(\d+(?:/\d+)?)")
REMOVAL = re.compile(
    r"отстранување на (?P<qty>\d+) (?:стебло|стебла) од видот (?P<species>[^(]+?)\s*"
    r"\((?P<latin>[^)]+)\)"
    r"(?:, координати (?P<lat>\d+\.\d+), (?P<lon>\d+\.\d+))?"
)
PLANTING = re.compile(r"должен да засади (?P<qty>\d+) [^\n]*?(?:рок од (?P<months>\d+) месеци)?\.")


def extract(doc: Document) -> list[Item]:
    items: list[Item] = []
    parcel = None
    offset = 0
    for line in doc.text.splitlines(keepends=True):
        clean = line.strip()
        if found := PARCEL.search(clean):
            parcel = found.group(1)
        removal, planting = REMOVAL.search(clean), PLANTING.search(clean)
        match = removal or planting
        if match:
            item = Item(
                id=f"{doc.id}-{offset}",
                type="removal" if removal else "replacement_obligation",
                quantity=int(match["qty"]),
                parcel_id=parcel,
                evidence=locate(doc, clean),
            )
            if removal:
                item.species = removal["species"].strip()
                item.latin_name = removal["latin"].strip()
                if removal["lat"]:
                    item.lat, item.lon = float(removal["lat"]), float(removal["lon"])
            elif planting["months"]:
                item.deadline_months = int(planting["months"])
            items.append(item)
        offset += len(line)
    return items
