# ZelenTrace

**Open-source GenAI assistant that audits construction permit packages against Skopje's Green Cadastre.**

Built by IEEE SIGHT E-JUST SBAG for the GenAI for Good Challenge: Cities Edition 2026
(use case: Safeguarding Green Infrastructure, Skopje).

> **Status: early prototype.** It runs end to end on **synthetic data**. It is not yet integrated
> with a running GENIE.AI deployment and has not been evaluated on real permits.

## The problem
Permit text, plans and quantities sit in disconnected departmental files. Cross-checking is manual,
so replacement planting obligations can fall through the cracks and the city loses green cover.

## What it does
1. **Extract** trees approved for removal and the replacement planting obligation, each tied to its source text.
2. **Match** every tree to active Cadastre records by parcel ID and coordinates.
3. **Flag** unmapped, uncertain and ambiguous matches with a score and an explicit warning.
4. **Cross-check** the obligation against the Bill of Quantities.
5. **Review** side by side; staff confirm, correct or reject each row.
6. **Approve** a staged "Pending Replacement" update with a hash-chained audit trail.

**Nothing is written to the Green Cadastre by this software.** It produces an export after human approval.

## Implementation status
| Capability | State |
|---|---|
| Rule-based extractor (synthetic layout only) | Working, tested |
| LLM extractor (vLLM, JSON schema, quote verification) | Written; verification tested, model calls not run |
| Parcel + coordinate matcher, uncertainty flags | Working, tested |
| Review, approval, audit log, export (API) | Working, tested |
| Vue review screen (highlights extracted text) | Builds; prototype UI |
| Plain-language query with sources | Lexical baseline; multilingual RAG planned via ChatQnA |
| PDF/Word OCR (Docling + Tesseract) | Written, not yet tested |
| GENIE.AI integration, Keycloak, ArangoDB | Planned: [genie-integration](genie-integration/README.md) |
| Highlighting on the original PDF page, site plans, CAD | Planned |

## Quick start
Requirements: Python 3.11+, Node 20+.
```bash
make setup       # install dependencies
make test        # Python and Node tests
make demo-data   # run the pipeline on the synthetic package
make backend     # terminal 1: review API on :3001 (local demo login)
make frontend    # terminal 2: review screen on :5173
```

The synthetic package deliberately yields two matches, one uncertain tree (species conflict),
one unmapped tree and a Bill of Quantities mismatch (12 required, 10 listed).

To use a served model, set the variables in `.env.example` and add `--llm` to the pipeline command.

![Review screen on synthetic data](docs/review_screen.png)

## Architecture
![Target architecture](docs/architecture.png)

The diagram shows the **target** design. See [docs/architecture.md](docs/architecture.md)
for what exists today.

## Layout
```
services/          extraction, matching, query (Python, FastAPI)
backend/           review, approval, audit (Node, Express)
frontend/          side-by-side review screen (Vue 3)
data/synthetic/    invented permit, Bill of Quantities and Cadastre records
eval/              extraction precision/recall harness
genie-integration/ mapping onto GENIE.AI components
docs/              architecture, data audit, responsible AI, licensing, roadmap
```

## License
[Apache 2.0](LICENSE). Third-party notes: [docs/licensing.md](docs/licensing.md).
