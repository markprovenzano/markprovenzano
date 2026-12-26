# Eval sweep scorecard

**Artifact:** `art-001-sweep`

## 30-second executive summary

This scorecard is pinned to [`markprovenzano/mprovenAI` v0.1.0](https://github.com/markprovenzano/mprovenAI/releases/tag/v0.1.0), snapshot commit `587ff50` / `main` `c4eac59`, Apache-2.0. Live raw snapshot: [`docs/public_snapshot.json`](https://raw.githubusercontent.com/markprovenzano/mprovenAI/main/docs/public_snapshot.json) (schema `1.0.0`).

| Metric | v0.1.0 result |
| --- | --- |
| Deterministic gates | 43 active deterministic gates (54 cataloged) |
| Unit tests | 596 |
| Test coverage | 88.0% |
| Golden trajectories | 5/5 pass |
| Gate-ratchet canaries | 2/2 promotable |
| Verified runs | 1,366 at $0.00 API spend |
| Catalog mutations | 0 |
| Local pass rate | 77.84% |
| Cloud pass rate | 76.25% |
| Audit-verdict compliance | 85.83% |
| Median latency | 10,146ms |
| HTTP 429s handled | 46 |
| Verifier bias | calibrated (`verbosity_skew=0.14`, `self_preference=0.13`, `rubber_stamp=0%`, `position_swap=5%`) |

Skill-lift telemetry on this snapshot is in paired clean+poisoned canary calibration: current top highlights are zero or negative while verifier bias remains calibrated with 0 open findings.

## Live v0.1.0 provenance

| Field | Value |
| --- | --- |
| Release | [`v0.1.0`](https://github.com/markprovenzano/mprovenAI/releases/tag/v0.1.0) |
| Snapshot commit | `587ff50` / PR #155 |
| Live `main` HEAD | `c4eac59` |
| License | Apache-2.0 |
| Snapshot schema | `1.0.0` |
| Snapshot generated | `2026-12-26T06:19:34Z` |
| Raw snapshot | https://raw.githubusercontent.com/markprovenzano/mprovenAI/main/docs/public_snapshot.json |

CI, catalog, and verified eval figures in the executive summary are taken from that live snapshot and the v0.1.0 release notes.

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

- Deterministic gate pass rates, unit tests, coverage, golden trajectories, and shadow-mode gate-ratchet canaries on the live v0.1.0 CI snapshot.
- Aggregate local and cloud pass rates, audit-verdict compliance, median latency, HTTP 429 handling, API spend, and catalog mutations from 1,366 verified runs.
- Verifier-bias calibration status on the live snapshot.
- Zero-cost routing reliability.

This scorecard intentionally excludes:

- Raw tokens-per-second vanity metrics.
- Ledger contents, credential material, and workstation paths.

Reproduce the live CI snapshot by checking out `c4eac59` on `markprovenzano/mprovenAI` (release `v0.1.0`, snapshot `587ff50`) and confirming 43 active deterministic gates, 596 unit tests, 88.0% coverage, 5/5 golden trajectories, and 2/2 gate-ratchet canaries. Live-run totals on this card are 1,366 verified runs: $0.00 spend, 46 HTTP 429s handled, and 0 catalog mutations.

[Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml)

## Historical Baseline: PR #143 (17450ec, 140 runs)

The figures in this section are the earlier PR #143 desk sweep. They are retained as a historical per-slot receipt and are not the live v0.1.0 totals above.

This historical baseline is pinned to [`markprovenzano/mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` at `17450ec`, merged as [PR #143](https://github.com/markprovenzano/mprovenAI/pull/143) on 2026-12-24.

Merged PRs since PR #140:

- [PR #141](https://github.com/markprovenzano/mprovenAI/pull/141) (`0660bdc`): shadow-mode gate-ratchet canaries
- [PR #142](https://github.com/markprovenzano/mprovenAI/pull/142) (`720e78f`): verifier-bias calibration and silent held-out drift guard
- [PR #143](https://github.com/markprovenzano/mprovenAI/pull/143) (`17450ec`): derived Kimball star-schema eval analytics warehouse

On that commit:

| Check | Verified result |
| --- | --- |
| Deterministic gate checks | 101 passed in CI |
| Unit tests | 505 |
| Test coverage | 88% |
| Golden trajectories | 5/5 pass |
| Shadow-mode gate-ratchet canaries | 2/2 promotable |
| GitHub Actions `gates-and-tests` | Green |

Every figure below is taken from that verified snapshot or from the live desk sweep recorded with it.

### Historical executive summary

Continuous discovery and the derived analytics warehouse sit beside a 140-run desk sweep on `17450ec`.

| Metric | Result |
| --- | --- |
| Discovered local Ollama models (NVIDIA RTX 5090) | 8 |
| Discovered cloud models | 619 across 6 providers (via 24h `/models` cache) |
| Sweep cadence | Bounded 80/15/5 established/explore/recovery sweeps |
| Analytics warehouse (`--project-analytics`) | 492 historical trace rows projected idempotently across 11 Kimball star-schema tables and 4 SQL views (`eval_warehouse.sqlite` / DuckDB + Parquet) |
| Catalogs mutated | False |
| Total live desk runs | 140 (49 Cloud Golden Benchmark + 91 Paired Reviewer Canaries) |
| Total API spend | $0.00 |
| Rate-limit failures (HTTP 429) | 0 |
| Unintended catalog mutations | 0 |

### Historical Cloud Golden Benchmark

Live command: `--benchmark --scope cloud --passes 1`. 49 runs across 7 slots.

| Slot | Model / Notes | Pass rate | Median latency | AuditVerdict compliance | Median out tok |
| --- | --- | --- | --- | --- | --- |
| `cloud_cohere_compat` | `command-a-03-2025` — Pareto frontier (fast drafter) | 86% | 730ms | 100% | 45 |
| `cloud_groq_fast` | `openai/gpt-oss-120b` — Pareto frontier (fastest slot) | 71% | 451ms | 100% | 163 |
| `cloud_nvidia_nim_lightning` | Flagged `[TOKEN_BLOAT]` | 86% | 17,894ms | 100% | 1,111 |
| `cloud_openrouter_free` | — | 86% | 10,688ms | 100% | 595 |
| `cloud_zai_glm` | — | 83% | 8,756ms | 100% | 237 |
| `cloud_gemini_flash_lite` | — | 71% | 638ms | 100% | 58 |
| `cloud_nvidia_nim_default` | — | 71% | 5,958ms | 100% | 324 |
| Cloud Golden Benchmark (aggregate) | 7 slots | 92% | 3,153ms | 100% | — |
| Local RTX 5090 baseline | `muse-glimmer-1.5:latest` | 86% | — | 91% | — |

Pareto frontier: `cloud_cohere_compat` (fast drafter, 86% pass / 730ms) and `cloud_groq_fast` (fastest slot, 71% pass / 451ms). `cloud_nvidia_nim_lightning` is flagged `[TOKEN_BLOAT]` at 1,111 median out tok.

### Historical Paired Reviewer Canaries & Skill-Lift Telemetry

Live command: `--reviewer-canaries --scope cloud --max-cases 1 --passes 1`. 91 runs across 7 slots.

| Slot | Baseline defect catch | Skill-assisted defect catch | Lift | FP | Balanced | Latency delta | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `cloud_groq_fast` | 0% | 67% | +67% | 0% | 83% | +552ms | — |
| `cloud_openrouter_free` | 50% | 100% | +50% | 0% | 100% | — | `recommended_with_skills` on 3/6 pairs |
| `cloud_gemini_flash_lite` | 33% | 100% | +33% | 33% | 83% | +247ms | — |
| `cloud_nvidia_nim_default` | 0% | 100% | — | 67% | — | +23.5s–24.5s | Recorded with `cloud_zai_glm` |
| `cloud_zai_glm` | 0% | 100% | — | 67% | — | +23.5s–24.5s | Recorded with `cloud_nvidia_nim_default` |
| `cloud_cohere_compat` | — | 0% | — | — | — | — | Top fast drafter (86% pass / 730ms); 0% defect catch as a poisoned-canary critic |
| `local_gpu_default` | 61% | 100% | +39% | — | — | — | `adversarial-challenge` in `v_skill_lift_pairs` |

Panel provider diversity (`stakes=high`, `depth=3`): 3/3 distinct providers (100%: `google_gemini`, `groq`, `nvidia_nim`).

Architectural takeaways:

1. **Drafter vs. Critic role separation.** `cloud_cohere_compat` leads as a fast drafter (86% / 730ms) yet scores 0% defect catch as a poisoned-canary critic.
2. **Skill calibration over blind blacklisting.** `cloud_nvidia_nim_default` and `cloud_zai_glm` jump from 0% to 100% defect catch with skills, while exposing a 67% FP / +23.5s–24.5s latency tradeoff that routing rules can price rather than discard blindly.

### Historical Live Verifier-Bias Guard Catch

PR #142 verifier-bias calibration recorded a live catch on this sweep:

| Signal | Result |
| --- | --- |
| `status` | `flagged` |
| `rubber_stamp` | 75% (checkers approved 3 of 4 rubric-failed drafts) |
| `verbosity_skew` | 0.11 |
| `self_preference` | 0.00 |
| `position_swap` | 14% |

Catching checker rubber-stamping in live sweeps keeps routing from promoting slots whose critics approve rubric-failed drafts. Downstream self-improvement loops then consume measured checker quality instead of unverified approval rates.

### Historical scope

This historical section measures:

- Deterministic gate pass rates, unit tests, coverage, golden trajectories, and shadow-mode gate-ratchet canaries on the verified CI snapshot.
- Per-slot Cloud Golden Benchmark pass rates, median latency, AuditVerdict compliance, and median out tok.
- Paired reviewer canary Skill-Lift telemetry and the live Verifier-Bias Guard catch.
- Continuous model discovery and the 492-row derived analytics warehouse.
- Zero-cost routing reliability: live run count, API spend, HTTP 429 count, and unintended catalog mutations.

Reproduce the historical CI snapshot by checking out `17450ec` on `markprovenzano/mprovenAI` and confirming that GitHub Actions `gates-and-tests` succeeded on 2026-12-24 with 101 gate checks, 505 unit tests, and 88% coverage. Live-run totals on this historical card are the recorded 140-run desk sweep: $0.00 spend, 0 HTTP 429s, and 0 catalog mutations.
