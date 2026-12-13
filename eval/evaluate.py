"""Field-level precision and recall of an extractor against a labelled gold file.

One synthetic document only checks the harness works; it says nothing about accuracy.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services"))
from zelentrace import extract_llm, extract_rules
from zelentrace.ingest import ingest

FIELDS = ("type", "latin_name", "quantity", "parcel_id", "lat", "lon", "deadline_months")


def facts(items: list[dict]) -> set:
    return {(n, k, item.get(k)) for n, item in enumerate(items)
            for k in FIELDS if item.get(k) is not None}


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    extractor = extract_llm if "--llm" in sys.argv else extract_rules
    doc = ingest(root / "data/synthetic/permit.txt")
    predicted = facts([i.model_dump() for i in extractor.extract(doc)])
    gold = facts(json.loads((root / "eval/gold.json").read_text(encoding="utf-8")))
    correct = len(predicted & gold)
    print(f"precision {correct / max(len(predicted), 1):.2f}  "
          f"recall {correct / max(len(gold), 1):.2f}  facts {len(gold)}")


if __name__ == "__main__":
    main()
