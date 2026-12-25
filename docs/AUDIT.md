# Release readiness audit — 2026-12-25

Status: private review, not a public release. The local review ZIP was inspected; the remote repository was not accessed.

- 48/48 selected source manifest SHA-256 digests matched.
- 42/42 Python files parsed successfully using Python AST.
- A pattern scan of all 50 files found no email addresses, common OpenAI/GitHub/AWS token patterns or Windows user-directory paths. This is not a comprehensive privacy or rights audit.
- PRUDENTIA-P3-Revue/Calculs_analytiques.py executed successfully and emitted valid JSON. This checks an analytical calculation script, not the historical experiment.
- No historical campaign was rerun.

## Reproduction blockers

- APORIA: campagne.py expects additional protocol documents, lancer.py and REFERENCES.md. Do not run the historical campaign from this subset.
- PRUDENTIA Endurance: worker.py and other referenced modules (laboratoire, lecture, VERIFIER) are absent from the selected directory; dynamic dependencies need review.
- MNEMOS: banc31, fonds, logos and noter29 are absent; historical model dependencies remain unresolved.
- CONTINUITAS raw dialogue is deliberately withheld.

## Release gate

Confirm ownership and third-party rights, review privacy and Git history, resolve or explicitly document missing dependencies, and obtain owner approval before changing visibility. Apache-2.0 is proposed, not granted by this audit. Reported synthetic results are not independently reproduced. No claim of external adoption or program eligibility is made.
