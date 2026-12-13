"""Package folder -> staged review record. Run: python -m zelentrace.pipeline DIR -o OUT"""
import argparse
import csv
import json
from pathlib import Path

from . import extract_llm, extract_rules, matcher
from .ingest import ingest


def boq_saplings(path: Path) -> int | None:
    """Total quantity of Bill of Quantities rows in the `tree_planting` category."""
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["category"] == "tree_planting"]
    return sum(int(r["quantity"]) for r in rows)


def run(folder: Path, use_llm: bool = False) -> dict:
    docs = [ingest(p) for p in sorted(folder.iterdir())
            if p.suffix.lower() in {".txt", ".pdf", ".docx"}]
    extractor = extract_llm.extract if use_llm else extract_rules.extract
    items = [item for doc in docs for item in extractor(doc)]

    owed = sum(i.quantity for i in items if i.type == "replacement_obligation")
    planned = boq_saplings(folder / "boq.csv")
    for item in items:
        if item.type == "replacement_obligation" and planned is not None and planned != owed:
            item.warnings.append(
                f"BOQ MISMATCH: permit requires {owed} saplings, Bill of Quantities lists {planned}"
            )
    if not any(i.type == "replacement_obligation" for i in items):
        package_warnings = ["No replacement planting obligation found. Check the permit manually."]
    else:
        package_warnings = []

    cadastre = json.loads((folder / "cadastre.geojson").read_text(encoding="utf-8"))
    return {
        "package_id": folder.name,
        "documents": [d.model_dump() for d in docs],
        "items": [i.model_dump() for i in items],
        "matches": matcher.match(items, matcher.load_trees(cadastre)),
        "warnings": package_warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("-o", "--out", type=Path, default=Path("out/package.json"))
    parser.add_argument("--llm", action="store_true", help="use the vLLM extractor")
    args = parser.parse_args()
    result = run(args.folder, args.llm)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    for row in result["matches"]:
        print(f"{row['status']:>9}  {row['confidence']:.2f}  {row['tree_id']}  {row['warnings']}")
    for item in result["items"]:
        for warning in item["warnings"]:
            print(f"  warning  {warning}")


if __name__ == "__main__":
    main()
