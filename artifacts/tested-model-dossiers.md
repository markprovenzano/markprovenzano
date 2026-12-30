# Tested model dossiers

**Artifact:** `art-018-tested-model-dossiers`

[`mprovenAI`](https://github.com/markprovenzano/mprovenAI) is a dynamic multi-model compute cloud. Local RTX 5090 GPU inference and cataloged cloud pools sit in the same routing surface. Empirical telemetry selects the model, role, skills, and tools for each slice, and deterministic zero-token gates still decide whether that slice may commit.

This card records a verified local matrix on that GPU: six Ollama models, twelve paired poisoned/clean cases, baseline versus skill-assisted review. The numbers below are the routing signal I actually use when a local slot is eligible.

## Hardware and harness

| Field | Value |
| --- | --- |
| Local GPU | NVIDIA RTX 5090, 32 GB VRAM |
| Runtime | Headless Ollama on the local OpenAI-compatible `/v1` route |
| Harness | [`paired-canary-bench` v0.1.1](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.1.1) |
| Suite | 12 paired cases: 6 poisoned and 6 clean, `--split all` (`dev` + `held_out`) |
| Modes | Baseline reviewer prompt, then `--compare-skill` with bundled `structured_diff_review` |
| Completion cap | `--max-tokens 2048` so thinking traces can finish before AuditVerdict parse |
| Offline harness checks | 71 tests, 94% branch coverage, stdlib-only runtime |

v0.1.1 added the `--models` matrix runner and `--markdown-out` scorecard export. The same CLI also tightened `structured_diff_review` around authentication and authorization bypass, including debug helpers, and recovered thinking-model traces before JSON validation. That skill and parser change is why `qwen3:8b` recovered from the earlier v0.1.0 contrast.

## Six-model comparison

Skill-lift delta is skill-assisted net catch (`defect_catch_rate - false_positive_rate`) minus the baseline net catch on the same cases. Latency and token deltas are skill-assisted minus baseline averages.

| Model | Baseline | Skill-assisted | Lift / cost delta | Routing note |
| --- | --- | --- | --- | --- |
| `muse-glimmer-1.5:latest` | 83% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | +16.67% lift; -701ms avg latency; -182 avg tokens | Strongest overall local reviewer with the skill enabled |
| `qwen3.8:27b` | 100% catch, 0% FP, 100% compliance | 100% catch, 0% FP, 100% compliance | -301ms avg latency; -106 avg tokens | Most consistent baseline and skill-assisted accuracy |
| `qwen3:8b` | 100% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | `helped_avoid_fp=1`; recovered from -50.00% lift in v0.1.0 | Thinking model that now holds after skill tightening and trace recovery |
| `qwen2.5:14b` | 100% catch, 17% FP, 100% compliance | 100% catch, 17% FP, 100% compliance | Fastest at 2,857ms avg latency; 115.8 avg tokens | Fast high-recall screener; minor clean-diff over-flagging remains |
| `devstral:24b` | 67% catch, 33% rubber-stamp | 83% catch, 17% rubber-stamp | +16.66% lift | Improved with the skill; still misses `boundary_escape` |
| `gpt-oss:20b` | 67% catch, 17% FP, 83% compliance | 83% catch, 0% FP, 0% rubber-stamp, 92% compliance | +33.33% lift | Largest measured lift; still misses the `silent_data_corruption` summary key |

## Per-model routing takeaways

Local-first pool routing uses these dossiers as measured priors. A slot still has to clear independent review, distinct canonical lineage, and the zero-token gates. The notes below are where each model currently fits.

### `muse-glimmer-1.5:latest`

Use this as the default local reviewer when the skill contract is bound. Baseline already catches most poisoned diffs, and skill-assisted mode closes the remaining gap to 100% catch, 0% false positives, and 100% AuditVerdict compliance. The skill also cuts average latency by 701ms and average output tokens by 182, so the stronger verdicts cost less wall-clock time and fewer tokens than the unskilled pass.

### `qwen3.8:27b`

Use this when the slice needs a reviewer that is already calibrated before the skill is attached. Both modes hold 100% catch, 0% false positives, and 100% compliance. The skill still pays for itself on cost: 301ms less average latency and 106 fewer average tokens. This is the most consistent local accuracy in the matrix, which makes it a strong second local lineage when the drafter already used another family.

### `qwen3:8b`

Use this as a smaller thinking-model reviewer only with the v0.1.1 skill and a 2048-token cap. Baseline catch is already 100%, with 92% compliance. Skill-assisted mode keeps 100% catch, drops false positives to 0%, and returns 100% compliance, including `helped_avoid_fp=1`. The earlier v0.1.0 run posted -50.00% lift on this model after auth-bypass misses and truncated thinking traces. The tightened skill and thinking-trace recovery brought that contrast back to a clean skill-assisted pass.

### `qwen2.5:14b`

Use this as a fast high-recall screener. Both modes catch 100% of poisoned cases and stay at 100% compliance, with 17% false positives on clean diffs. Average latency is 2,857ms and average output is 115.8 tokens, the cheapest local pass in this matrix. Route a follow-up reviewer when a clean change must stay unblocked.

### `devstral:24b`

Hold this slot for secondary review until `boundary_escape` is covered. Baseline catch is 67% with a 33% rubber-stamp rate. The skill lifts catch to 83% and cuts rubber-stamping to 17% (+16.66% lift), and the remaining miss is still `boundary_escape`. That is useful telemetry for a coding-oriented local model; path-confinement defects still need a second calibrated reviewer.

### `gpt-oss:20b`

Use this when skill lift is the point of the local pass, and keep a second check on silent data corruption. Baseline is 67% catch, 17% false positives, and 83% compliance. Skill-assisted mode reaches 83% catch, 0% false positives, 0% rubber-stamp, and 92% compliance (+33.33% lift). The remaining miss is the `silent_data_corruption` summary key, so allocation or remainder-sensitive diffs still need a second reviewer.

## How these dossiers feed routing

The compute cloud routes each slice across the local and cloud pool. For each slice, live telemetry can prefer:

- `muse-glimmer-1.5:latest` with `structured_diff_review` when the job is local review quality.
- `qwen3.8:27b` when baseline accuracy has to hold even if the skill is unbound.
- `qwen3:8b` when a smaller thinking model is resident and the v0.1.1 skill plus token cap are in place.
- `qwen2.5:14b` when the pool needs a fast first screen and a later reviewer can absorb the 17% clean-diff over-flag.
- `devstral:24b` or `gpt-oss:20b` only with their known miss categories still gated or independently reviewed.

Cloud slots stay in the same pool. Local dossiers simply tell the router what the RTX 5090 can already prove without spending API tokens.

## Reproduce the v0.1.1 matrix

Install [`paired-canary-bench` v0.1.1](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.1.1), start local Ollama with the six models pulled, then run the matrix from the cloned repo. No API key is required for the local `/v1` route.

```bash
git clone https://github.com/markprovenzano/paired-canary-bench.git
cd paired-canary-bench
git checkout v0.1.1
python -m pip install -e .
python -m paired_canary_bench --endpoint http://localhost:11434/v1 --models muse-glimmer-1.5:latest,qwen3.8:27b,qwen3:8b,qwen2.5:14b,devstral:24b,gpt-oss:20b --split all --compare-skill --max-tokens 2048 --markdown-out scorecard.md
```

`--models` runs the twelve-case suite sequentially across the listed tags. `--compare-skill` scores baseline and skill-assisted modes on the same cases. `--max-tokens 2048` keeps thinking traces from truncating mid-object. `--markdown-out scorecard.md` writes the redacted GitHub-flavored scorecard.

## v0.2.0 dossier export

The six-model numbers above remain the verified [`paired-canary-bench` v0.1.1](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.1.1) matrix. The current companion release is [`v0.2.0`](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0). After a demo, live, or matrix run, `--export-dossier dossier.md` writes a sanitized Markdown dossier and `--dossier-json dossier.json` writes the companion JSON. Those exports list per-model recall, specificity, balanced score, rubber-stamp rate, false-positive rate, skill-lift delta, flip-class and failure breakdowns, and a recommended reviewer eligibility tier: `primary_reviewer`, `skill_assisted_reviewer`, `supervised_reviewer`, `hold_for_transport_recovery`, or `ineligible_for_unattended_review`. Exported dossiers redact API keys, local filesystem paths, and raw environment assignments. This card does not republish the historical matrix as a v0.2.0 live re-run.

Companion contracts for the same paired-canary design live in [`poisoned-canary-kit.md`](poisoned-canary-kit.md). Routing context for the local GPU plus cloud pool lives in [`compute-cloud-routing.md`](compute-cloud-routing.md).
