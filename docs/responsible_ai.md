# Responsible AI and security

- **Human authority:** no permitting or enforcement decision, and no Cadastre write, is automatic.
- **Evidence first:** every extracted fact links to a source span; unverifiable output is flagged.
- **Uncertainty is visible:** unmapped or doubtful trees are never silently resolved.
- **Untrusted documents:** permits are treated as data. The prompt says so, output is schema
  constrained, and reviewers see the source. This reduces, but does not remove, prompt-injection risk.
- **Data protection:** self-hosted models; no permit data sent to third-party APIs in the target
  deployment. Personal data handling must be agreed with the city.
- **Audit:** the hash chain detects edits inside the log. It does not detect truncation of the newest
  entries or a full rewrite; deployment needs append-only storage.

## Known risks
Missed obligations (false negatives) are the most costly error and cannot be caught by reviewing
extracted rows alone. The pilot must measure recall on labelled real permits.
