# Mark Provenzano

AI agents fail silently when models grade their own homework. [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) enforces deterministic zero-token gates, paired poisoned/clean canaries, and a derived SQLite eval warehouse so reliability is measured, not assumed.

Built by Mark Provenzano, systems architect; previously scaled and exited a $1.8M e-commerce business.

[GitHub](https://github.com/markprovenzano) · [Pages](https://markprovenzano.github.io/markprovenzano/) · [X @markprovenzano8](https://x.com/markprovenzano8) · [LinkedIn](https://www.linkedin.com/in/markprovenzano8) · [Linktree](https://linktr.ee/mproven)

## What mprovenAI does

![RTX 5090 paired-canary-bench chart comparing baseline and skill-assisted defect catch for six local models, with lift and false-positive callouts.](docs/assets/rtx5090-skill-lift.svg)

New to the project? Read the [2-minute overview](artifacts/plain-english-overview.md). To run the three public repos, open the [60-second stack quickstart](artifacts/stack-quickstart.md). The interactive [GitHub Pages dashboard](https://markprovenzano.github.io/markprovenzano/) has the same chart plus a filterable model, role, and skill explorer.

- **Start from a basic plan:** Describe what you want to build and mprovenAI breaks the work into small, verifiable task slices with clear boundaries.
- **Route every slice dynamically:** Using live empirical telemetry and RL/ML routing, the system selects the best model, role, skills, and tools for each slice from local GPU hardware and cloud pools spanning hundreds of candidate models.
- **Verify before anything sticks:** Each slice goes through independent cross-provider review and automated safety guardrails. If anything regresses, the change rolls back automatically, and nothing is saved without human sign-off.

## Headline proof

- **1,366 verified runs** at **$0.00 API spend** on mprovenAI v0.1.0 (46 HTTP 429s handled, 0 catalog mutations).
- **43 active deterministic gates**, 596 unit tests, 88.0% coverage, 5/5 golden trajectories, and 2/2 gate-ratchet canaries promotable.
- **Verifier bias calibrated** (`rubber_stamp=0%`) with paired clean+poisoned canary sweeps and skill-lift calibration in progress.

## mprovenAI

Declarative multi-agent OS. Behavior is selected from Draft 2020-12 JSON catalogs in third normal form. Vendor and model rules live in those catalogs. The runtime carries zero hardcoded vendor or model rules.

Each step runs a Drafter-Checker-Gate loop. Self-improvement applies one atomic diff. A regression triggers auto-revert and leaves catalogs unchanged.

<!-- AUTO-SYNC:SNAPSHOT:START -->
Live CI and catalog metrics from [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` at `400b52e` (public, Apache-2.0, 2027-01-02, release `v0.1.0`). Snapshot schema `1.0.0` generated at `2027-01-02T11:54:08Z` from commit `c57ecf7` / PR #262.

| Surface | Verified result |
| --- | --- |
| Deterministic gate checks | 52 active deterministic gates in CI; 63 cataloged gates |
| Unit tests | 853 |
| Test coverage | 88% |
| Golden trajectories & ratchet canaries | 11/11 golden trajectories pass; 2/2 shadow-mode gate-ratchet canaries promotable |
| CI | Live `main` HEAD `400b52e` on 2027-01-02 |
| Catalog footprint | 63 gates, 23 skills, 35 tools, 44 models, 10 roles, 5 input formats, 7 output formats |
| Continuous discovery & analytics warehouse | 1,366 verified runs projected in the derived eval warehouse |
| Latest live desk sweep (`c57ecf7`) | 1,366 verified runs at $0.00; 46 HTTP 429s; 0 catalog mutations |
| Cloud Golden Benchmark | 76.2% pass rate; 10,146ms median latency; 85.8% AuditVerdict compliance across 7 slots |
| Empirical Skill-Lift & Verifier-Bias catches | Verifier bias status: calibrated (0 open findings); paired clean+poisoned canary sweeps active (skill-lift calibration in progress). |
| Local RTX 5090 baseline | `muse-glimmer-1.5:latest` — 77.8% local pass rate; 85.8% overall AuditVerdict compliance |

Eval provenance is promoted from the live upstream snapshot `c57ecf7` / PR #262 with 1,366 verified runs. CI, catalog, license, and `main` HEAD metrics reflect live `mprovenAI` `main` at `400b52e` (snapshot `c57ecf7` / PR #262).
<!-- AUTO-SYNC:SNAPSHOT:END -->

## Verification architecture

Closed-loop path from catalog selection through deterministic gates, warehouse logging, auto-revert, and paired canary review:

```mermaid
flowchart LR
  catalogs["Draft 2020-12 JSON Catalogs"]
  loop["Drafter-Checker-Gate Loop"]
  gates["43 Active Deterministic Zero-Token Gates"]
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

- [`artifacts/plain-english-overview.md`](artifacts/plain-english-overview.md) — 2-minute overview of what mprovenAI does, how it routes and verifies work across local GPU and cloud model pools, and everyday translations for the technical terms used in this repo.
- [`artifacts/stack-quickstart.md`](artifacts/stack-quickstart.md) — 60-second Try the Stack guide plus a Model, Role & Skill Lookup Index covering the local RTX 5090 paired-canary-bench v0.1.1 matrix and cataloged cloud pool slots.
- [`artifacts/compute-cloud-routing.md`](artifacts/compute-cloud-routing.md) — Dynamic compute cloud & headroom-aware routing across local GPU hardware and multi-provider cloud pools, with cross-host canonical lineage and a synthetic route decision.
- [`artifacts/eval-sweep-scorecard.md`](artifacts/eval-sweep-scorecard.md) — mprovenAI v0.1.0 (`587ff50` / `c4eac59`) executive summary for 1,366 verified runs, plus the historical PR #143 (`17450ec`) per-slot Cloud Golden Benchmark receipt.
- [`artifacts/three-skill-starter-pack.md`](artifacts/three-skill-starter-pack.md) — Three sanitized Draft 2020-12 skill contracts with typed inputs, exit conditions, and failure modes prevented.
- [`artifacts/verification-walkthrough.md`](artifacts/verification-walkthrough.md) — 60-second reproducible verification guide & SQL/canary proof receipts.
- [`artifacts/poisoned-canary-kit.md`](artifacts/poisoned-canary-kit.md) — Paired clean+poisoned canary kit, shadow-mode gate-ratchet promotion criteria, and verifier-bias metrics.
- [`artifacts/tested-model-dossiers.md`](artifacts/tested-model-dossiers.md) — Verified RTX 5090 six-model paired-canary-bench v0.1.1 dossiers with baseline vs skill-assisted catch, false-positive, compliance, lift, latency, and local-pool routing notes.
- [`artifacts/open-weight-model-radar.md`](artifacts/open-weight-model-radar.md) — RTX 5090 and open-weight model radar: read-only `discover-trending` scout, 3-step graduation path, verified 32 GB leaderboard baseline, and next-candidate intake.
- [paired-canary-bench](https://github.com/markprovenzano/paired-canary-bench) (release [v0.2.0](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0)) — Zero-dependency CLI for running 18 paired poisoned/clean code-review canaries (9 pairs; 10 `dev`, 8 `held_out`) and measuring `--compare-skill` lift against local Ollama or any OpenAI-compatible API. v0.2.0 ships 100 offline tests, 92% coverage, 6-class skill-lift flip diagnostics, `--check-order-bias`, `--export-dossier` / `--dossier-json`, and a second built-in skill `claim_and_boundary_verification`. The published six-model RTX 5090 matrix remains the [v0.1.1](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.1.1) run.
- [zero-token-gates](https://github.com/markprovenzano/zero-token-gates) (release [v0.2.0](https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0), [GitHub Marketplace](https://github.com/marketplace/actions/zero-token-gates)) — Standalone zero-dependency Python 3.11+ deterministic static verification gate CLI. v0.2.0 ships 10 offline gates, including `distinct_model_family`, `package_sprawl_and_doc_budget`, and `cap_ratchet_integrity`, plus `--demo`, `--init-ratchet`, `--strict`, the `check` subcommand, `--only`, a composite `action.yml` (`uses: markprovenzano/zero-token-gates@v0.2.0`), 95 offline tests, and 92% branch coverage.
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml) — Submit a model slot, local quantization, or prompt contract for deterministic gate evaluation.
- [GitHub Pages](https://markprovenzano.github.io/markprovenzano/) — Portfolio landing page with the live v0.1.0 snapshot, architecture flow, and artifact links.

## Current focus

- Public evaluation scorecards for local and cloud slots on the Golden Benchmark.
- Curated skill catalogs with explicit inputs, exit conditions, and failure modes.
- Startup cloud infrastructure for multi-model evaluation and routing.
