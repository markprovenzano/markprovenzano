# Mark Provenzano

AI agents fail silently when models grade their own homework. [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) enforces deterministic zero-token gates, paired poisoned/clean canaries, and a derived SQLite eval warehouse so reliability is measured, not assumed.

Built by Mark Provenzano, systems architect; previously scaled and exited a $1.8M e-commerce business.

[GitHub](https://github.com/markprovenzano) · [Pages](https://markprovenzano.github.io/markprovenzano/) · [X @markprovenzano8](https://x.com/markprovenzano8) · [LinkedIn](https://www.linkedin.com/in/markprovenzano8) · [Linktree](https://linktr.ee/mproven)

## Headline proof

- **+67% defect-catch lift** on Groq (0% false positives) via declarative skill contracts.
- **75% checker rubber-stamping caught live** (3 of 4 rubric-failed drafts approved by uncalibrated critics).
- **$0.00 API spend** across 140 live desk sweep runs (0 HTTP 429s, 0 catalog mutations).

## mprovenAI

Declarative multi-agent OS. Behavior is selected from Draft 2020-12 JSON catalogs in third normal form. Vendor and model rules live in those catalogs. The runtime carries zero hardcoded vendor or model rules.

Each step runs a Drafter-Checker-Gate loop. Self-improvement applies one atomic diff. A regression triggers auto-revert and leaves catalogs unchanged.

<!-- AUTO-SYNC:SNAPSHOT:START -->
Live CI and catalog metrics from [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` at `587ff50` (public, Apache-2.0, 2026-12-26). Snapshot schema `1.0.0` generated at `2026-12-26T03:57:44Z` from commit `8d73914` / PR #153.

| Surface | Verified result |
| --- | --- |
| Deterministic gate checks | 43 active deterministic gates in CI; 54 cataloged gates |
| Unit tests | 590 |
| Test coverage | 88% |
| Golden trajectories & ratchet canaries | 5/5 golden trajectories pass; 2/2 shadow-mode gate-ratchet canaries promotable |
| CI | Live `main` HEAD `587ff50` on 2026-12-26 |
| Catalog footprint | 54 gates, 23 skills, 34 tools, 23 models, 10 roles, 5 input formats, 7 output formats |
| Continuous discovery & analytics warehouse | 492 rows projected in the derived eval warehouse |
| Latest live desk sweep (`17450ec`) | 140 runs (49 benchmark + 91 canaries) at $0.00; 0 HTTP 429s; 0 catalog mutations |
| Cloud Golden Benchmark | 92% pass rate; 3,153ms median latency; 100% AuditVerdict compliance across 7 slots |
| Empirical Skill-Lift & Verifier-Bias catches | +67% defect-catch lift on Groq (0% FP); +50% lift on OpenRouter (100% balanced); +39% local RTX 5090 lift; live guard flagged 75% checker rubber-stamping (3 of 4 rubric-failed drafts) |
| Local RTX 5090 baseline | `muse-glimmer-1.5:latest` — 86% pass rate; 91% verdict compliance |

Eval provenance is pinned to verified snapshot `17450ec` (PR #143) because upstream `verified_runs_total` is 0. CI, catalog, license, and `main` HEAD metrics reflect live `mprovenAI` `main` at `587ff50` (snapshot `8d73914` / PR #153). The next verified desk sweep refresh is queued.
<!-- AUTO-SYNC:SNAPSHOT:END -->

## Verification architecture

Closed-loop path from catalog selection through deterministic gates, warehouse logging, auto-revert, and paired canary review:

```mermaid
flowchart LR
  catalogs["Draft 2020-12 JSON Catalogs"]
  loop["Drafter-Checker-Gate Loop"]
  gates["101 Deterministic Zero-Token Gates"]
  pass["Pass: Log to Kimball SQLite Warehouse"]
  fail["Fail: Atomic Auto-Revert"]
  canaries["Paired Canaries & Verifier-Bias Guard"]
  catalogs --> loop --> gates
  gates --> pass
  gates --> fail
  pass --> canaries
  fail --> canaries
```

## Design principles

- **3NF declarative catalogs.** Skills, models, routers, gates, and schemas are Draft 2020-12 JSON with explicit keys. Runtime state lives in the ledger. Catalogs remain the source of truth.
- **Deterministic gates before LLM calls.** Schema, boundary, secret, and claim checks run before a model is invoked. A failed gate stops the step.
- **Local RTX 5090 and multi-cloud routing.** Local inference on an NVIDIA RTX 5090 workstation runs beside cataloged cloud slots, including Cohere, NVIDIA NIM, OpenRouter, Z.ai GLM, Gemini Flash-Lite, and Groq.
- **Empirical RL/ML telemetry.** Trajectories record routing outcomes, defect catch rate, false-positive rate, rubber-stamp rate, and skill lift. Skill bindings follow measured lift from paired canaries.

## Public artifacts

- [`artifacts/eval-sweep-scorecard.md`](artifacts/eval-sweep-scorecard.md) — PR #143 (`17450ec`) per-slot Cloud Golden Benchmark, paired Skill-Lift telemetry, live Verifier-Bias catch, and 492-row Kimball star-schema warehouse.
- [`artifacts/three-skill-starter-pack.md`](artifacts/three-skill-starter-pack.md) — Three sanitized Draft 2020-12 skill contracts with typed inputs, exit conditions, and failure modes prevented.
- [`artifacts/verification-walkthrough.md`](artifacts/verification-walkthrough.md) — 60-second reproducible verification guide & SQL/canary proof receipts.
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml) — Submit a model slot, local quantization, or prompt contract for deterministic gate evaluation.
- [GitHub Pages](https://markprovenzano.github.io/markprovenzano/) — Portfolio landing page with the verified `17450ec` snapshot, architecture flow, and artifact links.

## Current focus

- Public evaluation scorecards for local and cloud slots on the Golden Benchmark.
- Curated skill catalogs with explicit inputs, exit conditions, and failure modes.
- Startup cloud infrastructure for multi-model evaluation and routing.
