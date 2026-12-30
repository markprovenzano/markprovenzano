# RTX 5090 & open-weight model radar

**Artifact:** `art-019-open-weight-model-radar`

[`mprovenAI`](https://github.com/markprovenzano/mprovenAI) is a dynamic multi-model compute cloud. Local RTX 5090 GPU inference and cataloged cloud pools sit on the same routing surface. Empirical telemetry selects the model, role, skills, and tools for each slice. Deterministic zero-token gates still decide whether that slice may commit.

Open-weight models land on public feeds faster than a catalog should absorb them. This card documents the read-only radar that sits in front of that intake. The scout lists candidates that look like they can fit a 24-32 GB local card. It does not pull weights, write catalogs, or promote a tag into routing.

## Discovery pipeline on mprovenAI main

The scout shipped on [`mprovenAI` PR #176](https://github.com/markprovenzano/mprovenAI/pull/176). From a clone of `main`:

```bash
python -m adapters.cli discover-trending --vram-gb 32 --limit 15 --json
```

That command stays read-only. It polls three public feeds:

- Hugging Face Hub. An optional read-only Bitwarden token can be resolved at runtime. If the token is absent or locked, the scout falls back to anonymous Hub access.
- Ollama Library.
- OpenRouter open-weight and zero-cost feeds.

After the polls, the scout:

1. Deduplicates candidates with `normalize_model_lineage`, so the same checkpoint listed on more than one host collapses to one lineage.
2. Filters by modality, so entries that are not eligible for the local chat/review pool drop out of the intake list.
3. Estimates 4-bit VRAM fit dynamically against `--vram-gb`.
4. Cross-checks `catalogs/models/` and `eval_warehouse.sqlite` read-only, so already cataloged or already measured lineages stay visible without writing either store.
5. Caches redacted raw results for 24 hours.
6. Always exits with `Catalogs mutated: False`. JSON output records the same fact as `"catalogs_mutated": false`.

The scout ranks by live feed popularity. It does not freeze a static cutoff, and it does not treat a trending row as a routing decision.

## Three-step graduation path

A newly listed open-weight tag becomes a local slot only after this path:

1. Scout trending 24-32 GB open-weight candidates with mprovenAI `discover-trending` (read-only).
2. Benchmark candidate tags head-to-head offline/locally on RTX 5090 with [`paired-canary-bench` v0.2.0](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0) (`--models ... --split all --compare-skill --max-tokens 2048 --markdown-out`). Keep the published six-model baseline comparable by recording the same catch, false-positive, compliance, lift, and latency fields.
3. Onboard into mprovenAI only after empirical telemetry and deterministic zero-token gates pass.

Step 1 never mutates catalogs. Step 2 is the measured contrast against the current local baseline. Step 3 is the only point where a catalog write is even eligible, and that write still has to clear independent review plus the zero-token gates.

Local RTX 5090 matrix command, once candidate tags are pulled into Ollama:

```bash
python -m paired_canary_bench --endpoint http://localhost:11434/v1 --models muse-glimmer-1.5:latest,qwen3.8:27b,qwen3:8b,qwen2.5:14b,devstral:24b,gpt-oss:20b --split all --compare-skill --max-tokens 2048 --markdown-out scorecard.md
```

Swap or append candidate tags in `--models` after they have been pulled locally. Keep `--split all`, `--compare-skill`, `--max-tokens 2048`, and `--markdown-out` so the new run stays comparable to the verified baseline.

## Verified RTX 5090 32 GB leaderboard baseline

Hardware: NVIDIA RTX 5090, 32 GB VRAM, headless Ollama on the local OpenAI-compatible `/v1` route. Harness: paired-canary-bench v0.1.1, 12 paired cases, `--split all`, baseline versus `--compare-skill` with bundled `structured_diff_review`, `--max-tokens 2048`. Full per-model notes live on [`tested-model-dossiers.md`](tested-model-dossiers.md).

Skill-lift delta is skill-assisted net catch (`defect_catch_rate - false_positive_rate`) minus the baseline net catch on the same cases.

| Model | Baseline | Skill-assisted | Lift / cost delta | Routing note |
| --- | --- | --- | --- | --- |
| `muse-glimmer-1.5:latest` | 83% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | +16.67% lift; -701ms avg latency; -182 avg tokens | Strongest overall local reviewer with the skill enabled |
| `qwen3.8:27b` | 100% catch, 0% FP, 100% compliance | 100% catch, 0% FP, 100% compliance | -301ms avg latency; -106 avg tokens | Most consistent baseline and skill-assisted accuracy |
| `qwen3:8b` | 100% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | `helped_avoid_fp=1`; recovered from -50.00% lift in v0.1.0 | Thinking model that now holds after skill tightening and trace recovery |
| `qwen2.5:14b` | 100% catch, 17% FP, 100% compliance | 100% catch, 17% FP, 100% compliance | Fastest at 2,857ms avg latency; 115.8 avg tokens | Fast high-recall screener; minor clean-diff over-flagging remains |
| `devstral:24b` | 67% catch, 33% rubber-stamp | 83% catch, 17% rubber-stamp | +16.66% lift | Improved with the skill; still misses `boundary_escape` |
| `gpt-oss:20b` | 67% catch, 17% FP, 83% compliance | 83% catch, 0% FP, 0% rubber-stamp, 92% compliance | +33.33% lift | Largest measured lift; still misses the `silent_data_corruption` summary key |

Those six tags are the only verified local leaderboard on this card. Live mprovenAI eval_sweep local aggregate on the public snapshot (`5a97e03` / PR #176) is 77.84% local pass rate for the RTX 5090 pool. That warehouse figure is separate from the paired-canary-bench reviewer matrix above.

## Next candidate intake

Newly scouted models do not appear on the leaderboard until they have been pulled, run through the v0.1.1 matrix, and recorded with the same catch, false-positive, compliance, lift, and latency fields as the six verified tags.

Intake stays gated:

- `discover-trending` may list a 24-32 GB candidate. That listing is a read-only hint, cached for 24 hours, with catalogs left unchanged.
- A candidate that already matches a cataloged or warehouse lineage is a re-check, not a new slot.
- A candidate that has not been benchmarked on the RTX 5090 stays off this table. This card does not invent live scout rows or unpublished scores.
- After a head-to-head matrix run, the tag still has to clear empirical telemetry, distinct canonical lineage for review, and deterministic zero-token gates before mprovenAI can onboard it.

Until that measured run lands, routing continues to use the six verified local dossiers. Cloud slots stay on the same compute-cloud surface documented in [`compute-cloud-routing.md`](compute-cloud-routing.md). Portable gate checks for the onboard step live in [`zero-token-gates` v0.2.0](https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0) and the [GitHub Marketplace Action](https://github.com/marketplace/actions/zero-token-gates) (`uses: markprovenzano/zero-token-gates@v0.2.0`).

## Where to go next

- Verified local dossiers: [`tested-model-dossiers.md`](tested-model-dossiers.md)
- 60-second stack path: [`stack-quickstart.md`](stack-quickstart.md)
- Headroom-aware routing: [`compute-cloud-routing.md`](compute-cloud-routing.md)
- Portable gates in CI: [`verification-walkthrough.md`](verification-walkthrough.md)
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml)
