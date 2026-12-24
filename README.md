# Mark Provenzano

AI Systems Architect building [`mprovenAI`](https://github.com/markprovenzano/mprovenAI), a deterministic, catalog-driven multi-agent operating system.

[GitHub](https://github.com/markprovenzano) · [X @markprovenzano8](https://x.com/markprovenzano8) · [LinkedIn](https://www.linkedin.com/in/markprovenzano8) · [Linktree](https://linktr.ee/mproven)

## mprovenAI

Declarative multi-agent OS. Behavior is selected from Draft 2020-12 JSON catalogs in third normal form. Vendor and model rules live in those catalogs. The runtime carries zero hardcoded vendor or model rules.

Each step runs a Drafter-Checker-Gate loop. Self-improvement applies one atomic diff. A regression triggers auto-revert and leaves catalogs unchanged.

Snapshot after [PR #140](https://github.com/markprovenzano/mprovenAI/pull/140), on `main` at `cb6975b` (public, Apache-2.0). GitHub Actions `gates-and-tests` succeeded on that commit on 2026-12-24.

| Surface | Verified result |
| --- | --- |
| Deterministic gate checks | 99 passed in CI |
| Unit tests | 480 |
| Test coverage | 88% |
| CI | Green on `main` after PR #140 |
| Live multi-model evaluation | 110 runs at $0.00; 0 HTTP 429s; 0 catalog mutations |
| Cloud Golden Benchmark | 93% pass rate |
| Tier 1 Cohere `command-a-03-2025` | 100% pass; 0.90s |
| Cloud slots on that benchmark | NVIDIA NIM, OpenRouter, Z.ai GLM, Gemini Flash-Lite, Groq |
| Local Golden Benchmark | 86% pass on NVIDIA RTX 5090 (`muse-glimmer-1.5:latest`) |
| Local verdict compliance | 91% |
| Review path | 3-specialist micro-reviewer pipeline; paired poisoned/clean canaries; RL/ML skill-lift routing telemetry |

## Design principles

- **3NF declarative catalogs.** Skills, models, routers, gates, and schemas are Draft 2020-12 JSON with explicit keys. Runtime state lives in the ledger. Catalogs remain the source of truth.
- **Deterministic gates before LLM calls.** Schema, boundary, secret, and claim checks run before a model is invoked. A failed gate stops the step.
- **Local RTX 5090 and multi-cloud routing.** Local inference on an NVIDIA RTX 5090 workstation runs beside cataloged cloud slots, including Cohere, NVIDIA NIM, OpenRouter, Z.ai GLM, Gemini Flash-Lite, and Groq.
- **Empirical RL/ML telemetry.** Trajectories record routing outcomes, defect catch rate, false-positive rate, rubber-stamp rate, and skill lift. Skill bindings follow measured lift from paired canaries.

## Public artifacts

- [`artifacts/eval-sweep-scorecard.md`](artifacts/eval-sweep-scorecard.md) — Local RTX 5090 vs. cloud slot benchmark across 110 zero-cost live evaluation runs.
- [`artifacts/three-skill-starter-pack.md`](artifacts/three-skill-starter-pack.md) — Three sanitized Draft 2020-12 skill contracts with typed inputs, exit conditions, and failure modes prevented.
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml) — Submit a model slot, local quantization, or prompt contract for deterministic gate evaluation.

## Current focus

- Public evaluation scorecards for local and cloud slots on the Golden Benchmark.
- Curated skill catalogs with explicit inputs, exit conditions, and failure modes.
- Startup cloud infrastructure for multi-model evaluation and routing.
