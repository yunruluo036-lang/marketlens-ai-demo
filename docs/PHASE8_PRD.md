# MarketLens AI — Product requirements (v0.8)
## Goal and users
Recruiters and research-oriented users should understand the evidence, compare decision policies and inspect limitations without running the underlying research pipeline.
## Scope
Read-only historical dashboard; cost and comparison filters; source attribution; export of aggregate presentation data; standalone cloud demo; deterministic evidence interface. No live trading, portfolio advice, user accounts, live model training or autonomous agent.
## Journey
Overview → inspect data coverage → compare model scores → inspect uncertainty → compare decisions and cost scenarios → review holdout and statistical limitations → inspect planned agent evidence tool.
## Acceptance criteria
- All seven research pages and planned agent page load from a reviewed real snapshot.
- Missing or modified snapshot files show errors; no fake fallback values.
- All cost scenarios and original unsuccessful intervals remain visible.
- Statistical subset sizes and post-hoc status are shown; payoff difference convention is policy minus reference.
- Public folder contains only allowlisted aggregate reports, code and manifest; no raw API data, model binaries, credentials or private research files.
- A fresh environment can run the demo; public URL is verified in a logged-out browser.
## Success metrics (targets, not measured)
All page smoke tests pass; zero unsupported metric claims in a manual review of ten questions; user can find holdout sample size, cost assumptions and bootstrap limitation within two minutes. Phase 9 will add tool-grounding and hallucination evaluation.
## Risks
Publication rights, missing observations, historical quote timing, shared model evidence, cloud availability, and dependency drift. Preserve source research and report limitations prominently.
