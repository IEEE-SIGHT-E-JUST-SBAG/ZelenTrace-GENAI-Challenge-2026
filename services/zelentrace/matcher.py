"""Deterministic parcel + coordinate matching against Green Cadastre records.

`confidence` is a transparent heuristic, not a calibrated probability.
"""
from math import asin, cos, radians, sin, sqrt

from .schema import Item

SEARCH_RADIUS_M = 25.0
MATCH_THRESHOLD = 0.8
AMBIGUITY_MARGIN = 0.05
WEIGHTS = {"parcel": 0.4, "species": 0.3, "distance": 0.3}


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6_371_000 * asin(sqrt(a))


def load_trees(geojson: dict) -> list[dict]:
    """Active trees only; GeoJSON coordinates are [lon, lat]."""
    return [
        {**f["properties"], "lon": f["geometry"]["coordinates"][0],
         "lat": f["geometry"]["coordinates"][1]}
        for f in geojson["features"]
        if f["properties"].get("status") == "active"
    ]


def score(item: Item, tree: dict) -> dict | None:
    same_parcel = bool(item.parcel_id) and item.parcel_id == tree.get("parcel_id")
    dist = None
    if item.lat is not None and item.lon is not None:
        dist = distance_m(item.lat, item.lon, tree["lat"], tree["lon"])
    if not same_parcel and (dist is None or dist > SEARCH_RADIUS_M):
        return None
    same_species = (item.latin_name or "").casefold() == tree.get("latin_name", "").casefold()
    value = WEIGHTS["parcel"] * same_parcel + WEIGHTS["species"] * same_species
    if dist is not None:
        value += WEIGHTS["distance"] * max(0.0, 1 - dist / SEARCH_RADIUS_M)
    warnings = []
    if not same_parcel:
        warnings.append("Parcel ID differs or is missing")
    if not same_species:
        warnings.append("Species differs or is missing")
    if dist is None:
        warnings.append("Permit gives no coordinates")
    elif dist > SEARCH_RADIUS_M:
        warnings.append(f"Nearest record is {dist:.0f} m away")
    return {"tree_id": tree["tree_id"], "confidence": round(value, 2),
            "distance_m": None if dist is None else round(dist, 1), "warnings": warnings}


def match(items: list[Item], trees: list[dict]) -> list[dict]:
    """One row per tree to be removed. A Cadastre tree is never assigned twice."""
    used: set[str] = set()
    rows = []
    for item in items:
        if item.type != "removal":
            continue
        candidates = [s for t in trees if (s := score(item, t))]
        candidates.sort(key=lambda c: (-c["confidence"], c["tree_id"]))
        for n in range(item.quantity):
            free = [c for c in candidates if c["tree_id"] not in used]
            row = {"item_id": item.id, "row_id": f"{item.id}#{n + 1}", "candidates": free[:5]}
            if not free:
                row |= {"status": "unmapped", "tree_id": None, "confidence": 0.0,
                        "distance_m": None,
                        "warnings": ["UNMAPPED: no active Cadastre record found. Verify on site."]}
            else:
                best = free[0]
                used.add(best["tree_id"])
                warnings = list(best["warnings"])
                # More equally good trees than are still needed: the pick is arbitrary.
                rivals = [c for c in free
                          if best["confidence"] - c["confidence"] <= AMBIGUITY_MARGIN]
                if len(rivals) > item.quantity - n:
                    warnings.append("AMBIGUOUS: other records fit about equally well")
                sure = best["confidence"] >= MATCH_THRESHOLD and not warnings
                row |= {"status": "matched" if sure else "uncertain", "tree_id": best["tree_id"],
                        "confidence": best["confidence"], "distance_m": best["distance_m"],
                        "warnings": warnings}
            rows.append(row)
    return rows
