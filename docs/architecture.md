# Architecture

## Today (prototype)
```mermaid
flowchart LR
  A[Permit + BoQ] --> B[ingest] --> C[extractor<br/>rules or LLM] --> D[matcher]
  G[(Synthetic Cadastre GeoJSON)] --> D
  D --> E[staged package JSON] --> F[Review API] <--> H[Vue review screen]
  F --> I[approved export, no write-back]
```

## Target
See `architecture.png`: GENIE.AI document repository, ClamAV, Dataprep, ArangoDB, TEI, vLLM,
ChatQnA and NGINX/Kong/Keycloak, plus the new extraction, matching and review elements.
Any write-back to the Cadastre depends on an interface agreed with PE Parks and Greenery.

## Review API
| Method and path | Role | Purpose |
|---|---|---|
| `GET /api/packages` | reviewer, approver | list staged packages |
| `GET /api/packages/:id` | reviewer, approver | record, rows and audit check |
| `POST /api/packages` | reviewer, approver | stage pipeline output |
| `POST /api/packages/:id/rows/:rowId` | reviewer, approver | confirm, correct or reject |
| `POST /api/packages/:id/approve` | approver | lock the record |
| `GET /api/packages/:id/export` | reviewer, approver | approved update |

## Planned ArangoDB collections
`pending_replacements` (one document per package), `audit_events` (append-only).

## Matching score
`0.4 × same parcel + 0.3 × same species + 0.3 × (1 − distance / 25 m)`.
A row is `matched` only at 0.8 or above with no warnings. The weights and radius are starting
assumptions to be tuned with Cadastre staff. The score is not a probability.
