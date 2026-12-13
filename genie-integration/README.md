# GENIE.AI integration plan

Upstream: https://opensource.unicc.org/un/itu/genie-ai.git (Apache 2.0). Not vendored here.

| Upstream path | Planned change |
|---|---|
| `genie-ai-overlay/dataprep` | OCR languages `mkd`, `sqi`, `eng`; keep page offsets for evidence spans |
| `genie-ai-overlay/chatqna` | route permit questions; return source spans and per-field warnings |
| `components/document-repository` | used as is for upload and virus scan |
| `components/gov-chat-backend/routes` | mount the review routes behind Keycloak roles `cadastre_reviewer`, `cadastre_approver` |
| `components/gov-chat-frontend/src/views` | add the side-by-side review view |

Nothing in this folder is wired up yet.
