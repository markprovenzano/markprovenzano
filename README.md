# Mark Provenzano

AI Systems Architect building [`mprovenAI`](https://github.com/markprovenzano/mprovenAI), a deterministic, catalog-driven multi-agent operating system.

[GitHub](https://github.com/markprovenzano) · [X @markprovenzano8](https://x.com/markprovenzano8) · [LinkedIn](https://www.linkedin.com/in/markprovenzano8) · [Linktree](https://linktr.ee/mproven)

## mprovenAI

Declarative multi-agent OS. Behavior is selected from Draft 2020-12 JSON catalogs in third normal form. Vendor and model rules live in those catalogs. The runtime carries zero hardcoded vendor or model rules.

Each step runs a Drafter-Checker-Gate loop. Self-improvement applies one atomic diff. A regression triggers auto-revert and leaves catalogs unchanged.

Snapshot after [PR #143](https://github.com/markprovenzano/mprovenAI/pull/143), on `main` at `17450ec` (public, Apache-2.0, 2026-12-24). GitHub Actions `gates-and-tests` succeeded on that commit.

| Surface | Verified result |
| --- | --- |
| Deterministic gate checks | 101 passed in CI |
| Unit tests | 505 |
| Test coverage | 88% |
| Golden trajectories & ratchet canaries | 5/5 golden trajectories pass; 2/2 shadow-mode gate-ratchet canaries promotable |
| CI | Green on `main` after PR #143 |
| Continuous discovery & analytics warehouse | 8 local RTX 5090 Ollama models + 619 discovered cloud models across 6 providers; 492 rows projected across 11 star-schema tables and 4 SQL views |
| Latest live desk sweep (`17450ec`) | 140 runs (49 benchmark + 91 canaries) at $0.00; 0 HTTP 429s; 0 catalog mutations |
| Cloud Golden Benchmark | 92% pass rate; 3,153ms median latency; 100% AuditVerdict compliance across 7 slots |
| Empirical Skill-Lift & Verifier-Bias catches | +67% defect-catch lift on Groq (0% FP); +50% lift on OpenRouter (100% balanced); +39% local RTX 5090 lift; live guard flagged 75% checker rubber-stamping (3 of 4 rubric-failed drafts) |
| Local RTX 5090 baseline | `muse-glimmer-1.5:latest` — 86% pass rate; 91% verdict compliance |

## Design principles

- **3NF declarative catalogs.** Skills, models, routers, gates, and schemas are Draft 2020-12 JSON with explicit keys. Runtime state lives in the ledger. Catalogs remain the source of truth.
- **Deterministic gates before LLM calls.** Schema, boundary, secret, and claim checks run before a model is invoked. A failed gate stops the step.
- **Local RTX 5090 and multi-cloud routing.** Local inference on an NVIDIA RTX 5090 workstation runs beside cataloged cloud slots, including Cohere, NVIDIA NIM, OpenRouter, Z.ai GLM, Gemini Flash-Lite, and Groq.
- **Empirical RL/ML telemetry.** Trajectories record routing outcomes, defect catch rate, false-positive rate, rubber-stamp rate, and skill lift. Skill bindings follow measured lift from paired canaries.

## Public artifacts

- [`artifacts/eval-sweep-scorecard.md`](artifacts/eval-sweep-scorecard.md) — PR #143 (`17450ec`) per-slot Cloud Golden Benchmark, paired Skill-Lift telemetry, live Verifier-Bias catch, and 492-row Kimball star-schema warehouse.
- [`artifacts/three-skill-starter-pack.md`](artifacts/three-skill-starter-pack.md) — Three sanitized Draft 2020-12 skill contracts with typed inputs, exit conditions, and failure modes prevented.
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml) — Submit a model slot, local quantization, or prompt contract for deterministic gate evaluation.

## Current focus

- Public evaluation scorecards for local and cloud slots on the Golden Benchmark.
- Curated skill catalogs with explicit inputs, exit conditions, and failure modes.
- Startup cloud infrastructure for multi-model evaluation and routing.
