# Eval sweep scorecard

**Artifact:** `art-001-sweep`

## Header and verified snapshot

This scorecard is pinned to [`markprovenzano/mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` at `fe961e3`, merged as [PR #139](https://github.com/markprovenzano/mprovenAI/pull/139) on 2026-12-24.

On that commit:

| Check | Verified result |
| --- | --- |
| Deterministic gate checks | 99 passed in CI |
| Unit tests | 480 |
| Test coverage | 88% |
| GitHub Actions `gates-and-tests` | Green |

Every figure below is taken from that verified snapshot or from the live evaluation aggregate recorded with it. Per-slot figures that are absent from the snapshot are marked `Evaluated in suite (aggregate reported)`.

## Executive summary (110 live runs)

| Metric | Result |
| --- | --- |
| Total live multi-model evaluation runs | 110 |
| Total API spend | $0.00 |
| Rate-limit failures (HTTP 429) | 0 |
| Unintended catalog mutations | 0 |

## Local vs. cloud Golden Benchmark

| Surface | Pass rate | Median latency | Verdict compliance |
| --- | --- | --- | --- |
| Cloud Golden Benchmark (aggregate) | 93% | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| Cohere | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| NVIDIA NIM | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| OpenRouter | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| Z.ai GLM | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| Gemini Flash-Lite | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| Groq | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) | Evaluated in suite (aggregate reported) |
| Tier 1 cloud highlight: Cohere `command-a-03-2025` | 100% | 0.90s | Evaluated in suite (aggregate reported) |
| Local workstation: NVIDIA RTX 5090 (`muse-glimmer-1.5:latest`) | 86% | Evaluated in suite (aggregate reported) | 91% |

Cataloged cloud slots in the aggregate row: Cohere, NVIDIA NIM, OpenRouter, Z.ai GLM, Gemini Flash-Lite, and Groq. The 93% figure is the suite aggregate across those slots. Slot rows other than Cohere `command-a-03-2025` carry the aggregate marker because the snapshot reports the suite result and does not publish a separate per-slot pass rate or latency.

## Verification architecture (how scores are guarded)

Scores stay attributable because verification runs as a closed loop:

1. **Drafter-Checker-Gate loop.** A drafter produces a candidate. A checker inspects that candidate. A gate decides whether the step may commit. The loop records the verdict with the run.
2. **Deterministic gates before LLM calls.** Schema, module-boundary, secret-redaction, and claim checks execute before a model is invoked. A failed gate stops the step, so evaluation spend is reserved for candidates that already pass machine checks.
3. **3-specialist micro-reviewer pipeline.** Candidate outputs pass through a three-reviewer panel. Each specialist returns a scoped verdict. The gate consumes those verdicts together.
4. **Paired poisoned and clean canaries.** Reviewer calibration uses matched poisoned and clean cases. Telemetry records defect catch rate, false-positive rate, and rubber-stamp rate so a reviewer that accepts both sides of a pair is visible.
5. **Atomic one-change auto-revert.** A self-improvement step applies one atomic diff. Deterministic gates and unit tests verify that diff. Any regression triggers automatic revert and leaves catalogs unchanged.
6. **RL/ML skill-lift routing telemetry.** Trajectories record routing outcomes and skill lift from paired canaries. Skill bindings follow measured lift.

## Scope and reproducibility boundaries

This scorecard measures:

- Deterministic gate pass rates on the verified CI snapshot.
- Golden Benchmark pass rates and verdict compliance where the snapshot publishes them.
- Zero-cost routing reliability: live run count, API spend, HTTP 429 count, and unintended catalog mutations.

This scorecard intentionally excludes:

- Raw tokens-per-second vanity metrics.
- Unverified per-slot latency extrapolations. The only published median latency on this snapshot is 0.90s for Cohere `command-a-03-2025`.
- Per-slot pass rates that the snapshot does not list. Those cells stay marked `Evaluated in suite (aggregate reported)`.
- Ledger contents, credential material, and workstation paths.

Reproduce the CI snapshot by checking out `fe961e3` on `markprovenzano/mprovenAI` and confirming that GitHub Actions `gates-and-tests` succeeded on 2026-12-24 with 99 gate checks, 480 unit tests, and 88% coverage. Live-run totals on this card are the recorded 110-run aggregate: $0.00 spend, 0 HTTP 429s, and 0 catalog mutations.
