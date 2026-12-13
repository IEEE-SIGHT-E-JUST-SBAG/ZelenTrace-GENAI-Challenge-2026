from pathlib import Path

from zelentrace import extract_llm, matcher, query
from zelentrace.pipeline import run
from zelentrace.schema import Document, Item

DATA = Path(__file__).resolve().parents[2] / "data" / "synthetic"


def test_end_to_end_flags_every_doubt():
    result = run(DATA)
    assert [r["status"] for r in result["matches"]] == [
        "matched", "matched", "uncertain", "unmapped"]
    obligation = result["items"][-1]
    assert obligation["quantity"] == 12 and obligation["deadline_months"] == 18
    assert obligation["warnings"][0].startswith("BOQ MISMATCH")


def test_evidence_spans_are_verbatim():
    result = run(DATA)
    texts = {d["id"]: d["text"] for d in result["documents"]}
    for item in result["items"]:
        e = item["evidence"]
        assert texts[e["doc_id"]][e["start"]:e["end"]] == e["quote"]


def test_hallucinated_quote_is_flagged():
    doc = Document(id="d", name="d.txt", text="2 стебла")
    items = extract_llm.validate(doc, [{"type": "removal", "quantity": 9, "quote": "9 стебла"}])
    assert items[0].warnings[0].startswith("UNVERIFIED")


def test_tree_is_never_assigned_twice():
    tree = {"tree_id": "A", "latin_name": "Tilia cordata", "parcel_id": "1", "lat": 42.0,
            "lon": 21.4}
    item = Item(id="i", type="removal", quantity=2, latin_name="Tilia cordata", parcel_id="1",
                lat=42.0, lon=21.4)
    assert [r["tree_id"] for r in matcher.match([item], [tree])] == ["A", None]


def test_query_returns_sources():
    doc = Document(id="d", name="d.txt", text="должен да засади 12 садници")
    assert query.search("Колку садници треба да засади?", [doc])[0]["quote"] == doc.text
    assert query.search("unrelated question", [doc]) == []
