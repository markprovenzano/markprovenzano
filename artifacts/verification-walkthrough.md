# Verification walkthrough

**Artifact:** `art-003-verify`

This walkthrough is pinned to [`markprovenzano/mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` at `17450ec`, merged as [PR #143](https://github.com/markprovenzano/mprovenAI/pull/143) on 2026-12-24. Every figure below is already published on [`eval-sweep-scorecard.md`](eval-sweep-scorecard.md). Live re-runs after that snapshot can differ; treat this card as the inspectable receipt for PR #143.

## Run the standalone gates offline

You can test the portable gates without cloning mprovenAI. Install [`markprovenzano/zero-token-gates`](https://github.com/markprovenzano/zero-token-gates) ([release v0.2.0](https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0), [GitHub Marketplace](https://github.com/marketplace/actions/zero-token-gates)) and run the 5-second offline demo:

```bash
python -m zero_token_gates --demo
```

That command stays offline. v0.2.0 ships 10 deterministic gates. The three gates added in this release are `distinct_model_family` (fails closed when Drafter and Checker share a canonical provider or model family unless `allow_same_family` / `--allow-same-family` is set), `package_sprawl_and_doc_budget` (caps Python modules per package at 15 and Markdown paragraph length at 1800 characters, ignoring code fences and tables), and `cap_ratchet_integrity` (blocks loosening `max_file_lines`, `max_complexity`, `max_modules_per_package`, `max_doc_paragraph_chars`, and grandfathered cap maps). `--init-ratchet` now snapshots verification caps as well as existing static knob names. `--strict` still fails a scan on any error-severity finding. The CLI accepts `check` as a scan alias and `--only` as an alias for `--gates`. The composite `action.yml` pin is `uses: markprovenzano/zero-token-gates@v0.2.0`, with optional `allow-same-family`. Offline verification on that release: 95 tests, 92% branch coverage.

The 60-second path through gates, paired canaries, and the compute-cloud catalog lives in [`stack-quickstart.md`](stack-quickstart.md).

## 1. Reproduce the CI snapshot (30 seconds)

Check out the verified commit and confirm the same CI surfaces recorded on the scorecard: 101 deterministic gates, 505 unit tests, 88% coverage, 5/5 golden trajectories, and 2/2 shadow-mode gate-ratchet canaries.

```bash
git clone https://github.com/markprovenzano/mprovenAI.git
cd mprovenAI
git checkout 17450ec
python -m pip install --upgrade pip
pip install coverage
pip install --no-deps -e .
```

Confirm GitHub Actions `gates-and-tests` succeeded on `17450ec` on 2026-12-24. Then run the same local checks that snapshot documents:

```bash
export PYTHONUTF8=1
export PYTHONPATH=src

python -m mprovenAI.harness.run_gates
coverage run -m unittest discover -s tests -v
coverage report -m --fail-under=80
python -m adapters.eval_sweep --golden-trajectories --split all
python -m adapters.eval_sweep --gate-ratchet-canaries --split all
```

Expected verified results on that commit:

| Check | Verified result |
| --- | --- |
| Deterministic gate checks | 101 passed in CI |
| Unit tests | 505 |
| Test coverage | 88% |
| Golden trajectories | 5/5 pass |
| Shadow-mode gate-ratchet canaries | 2/2 promotable |
| GitHub Actions `gates-and-tests` | Green |

## 2. Live sweep commands

These commands are the live desk sweep recorded with `17450ec`. They need configured local or cloud slots. The published totals remain the receipt even if a later re-run produces a new sweep.

Cloud Golden Benchmark — 49 runs across 7 slots; 92% pass, 3,153ms median latency, 100% AuditVerdict compliance:

```bash
python -m adapters.eval_sweep --benchmark --scope cloud --passes 1
```

Paired reviewer canaries — 91 runs across 7 slots; paired skill-lift telemetry:

```bash
python -m adapters.eval_sweep --reviewer-canaries --scope cloud --max-cases 1 --passes 1
```

Derived warehouse projection — 492 historical rows projected idempotently across 11 Kimball star-schema tables and 4 SQL views in `eval_warehouse.sqlite`:

```bash
python -m adapters.eval_sweep --project-analytics
```

Recorded desk sweep totals on this snapshot: 140 live runs, $0.00 API spend, 0 HTTP 429s, 0 catalog mutations.

## 3. Inspectable receipt: live Verifier-Bias Guard catch

PR #142 verifier-bias calibration recorded a live catch on the PR #143 sweep:

| Signal | Result |
| --- | --- |
| `status` | `flagged` |
| `rubber_stamp` | 75% (checkers approved 3 of 4 rubric-failed drafts) |
| `verbosity_skew` | 0.11 |
| `self_preference` | 0.00 |
| `position_swap` | 14% |

Catching rubber-stamping stops a self-improvement loop from treating checker approval as proof of quality. Routing then consumes measured checker defect-catch rates, so a critic that signs off on rubric-failed drafts cannot silently promote the next catalog change.

## 4. Example read-only warehouse views

The PR #143 warehouse publishes four SQL views. The two grant-reviewer surfaces below are read-only `SELECT` examples against the default SQLite file `ledger/analytics/eval_warehouse.sqlite`. Column names come from the published view definitions. This card does not invent warehouse rows or timestamps.

```sql
SELECT slot_id, provider, upstream_model, trial_count, pass_rate, avg_latency_ms, total_cost_usd
FROM v_model_behavior_dossier
ORDER BY slot_id;
```

```sql
SELECT slot_id, skill_id, skill_pass_rate, baseline_pass_rate, skill_lift_delta
FROM v_skill_lift_pairs
ORDER BY slot_id, skill_id;
```

Verified `17450ec` skill-lift results from the paired canary sweep:

| Slot | Skill lift |
| --- | --- |
| `cloud_groq_fast` | +67% |
| `cloud_openrouter_free` | +50% |
| `local_gpu_default` | +39% |
| `cloud_gemini_flash_lite` | +33% |

`local_gpu_default` is recorded with `adversarial-challenge` in `v_skill_lift_pairs`. Full per-slot canary telemetry, including false-positive rates, remains on the [eval sweep scorecard](eval-sweep-scorecard.md).

[Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml)
