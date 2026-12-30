# Stack quickstart

**Artifact:** `art-017-portfolio-examples-quickstart`

[`mprovenAI`](https://github.com/markprovenzano/mprovenAI) is a dynamic multi-model compute cloud. Local RTX 5090 GPU inference and cataloged cloud pools sit in the same routing surface. Empirical telemetry selects the model, role, skills, and tools for each slice. Deterministic zero-token gates still decide whether that slice may commit.

This card is the 60-second path through the three public repos, plus a Model, Role & Skill Lookup Index grounded in measured local and cloud receipts.

## Try the stack in 60 seconds

Three standalone commands cover the portable gates, the paired canaries, and the compute-cloud catalog. Each one stays offline or read-only.

**1. Deterministic gates** — [`zero-token-gates` v0.2.0](https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0) ([GitHub Marketplace](https://github.com/marketplace/actions/zero-token-gates))

```bash
python -m zero_token_gates --demo
python -m zero_token_gates check --path . --strict
python -m zero_token_gates --path . --only distinct_model_family --strict
```

The demo writes a poisoned fixture and a clean fixture, runs every bundled gate, and reports whether the poisoned tree was caught and the clean tree stayed quiet. v0.2.0 ships 10 offline gates, the `check` subcommand alias, `--only` as an alias for `--gates`, `--init-ratchet`, `--strict`, `--allow-same-family`, and a composite `action.yml` (`uses: markprovenzano/zero-token-gates@v0.2.0`). Offline verification on that release: 95 tests, 92% branch coverage.

**2. Paired canaries** — [`paired-canary-bench` v0.2.0](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0)

```bash
python -m paired_canary_bench --demo --compare-skill
python -m paired_canary_bench --demo --compare-skill --check-order-bias --export-dossier dossier.md --dossier-json dossier.json
python -m paired_canary_bench --demo --compare-skill --skill structured_diff_review,claim_and_boundary_verification
```

The demo scores synthetic reviewer profiles, prints baseline and skill-assisted scoreboards, and reports skill lift. v0.2.0 ships 18 bundled cases (9 pairs; 10 `dev`, 8 `held_out`), `--check-order-bias`, `--export-dossier` / `--dossier-json`, and a head-to-head `--skill` matrix. The default skill remains `structured_diff_review`. Offline verification on that release: 100 tests, 92% coverage.

**3. Compute-cloud catalog** — [`mprovenAI`](https://github.com/markprovenzano/mprovenAI)

```bash
python -m adapters.cli doctor --compute-cloud
```

The command inspects the active compute-cloud catalog, host mappings, and headroom readiness on `main`. It runs read-only and exits with `Catalogs mutated: False`.

## End-to-end 3-repo composition

The three repos form one verification path. Gates run first. Canaries measure reviewer quality. mprovenAI consumes that telemetry inside the Drafter-Checker-Gate loop.

| Repo | Release | What you run | What it proves |
| --- | --- | --- | --- |
| [`zero-token-gates`](https://github.com/markprovenzano/zero-token-gates) | [v0.2.0](https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0) | `--demo`, `check`, `--only`, `--init-ratchet`, `--strict`, composite `action.yml` | Schema, complexity, secrets, boundary, distinct-family, package-sprawl, and cap-ratchet checks run before a model is invoked |
| [`paired-canary-bench`](https://github.com/markprovenzano/paired-canary-bench) | [v0.2.0](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0) | `--models`, `--compare-skill`, `--check-order-bias`, `--export-dossier` | Paired poisoned/clean review, skill-lift measurement, order-bias reporting, and a sanitized dossier |
| [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) | [v0.1.0](https://github.com/markprovenzano/mprovenAI/releases/tag/v0.1.0) | `python -m adapters.cli doctor --compute-cloud` | Catalog-selected routing across local GPU and cloud pools, with auto-revert on regression |

A practical sequence:

1. Clone `zero-token-gates` at `v0.2.0`, run `--demo`, then freeze existing static knobs and verification caps with `--init-ratchet` and scan a tree with `check --path . --strict`. Drop `action.yml` into CI with `uses: markprovenzano/zero-token-gates@v0.2.0`, or install the Action from the [GitHub Marketplace listing](https://github.com/marketplace/actions/zero-token-gates). Optional Action input: `allow-same-family`.
2. Clone `paired-canary-bench` at `v0.2.0`, run `--demo --compare-skill`, then point `--models` at the local RTX 5090 tags or `--endpoint` plus `--api-key-env` at a cloud OpenAI-compatible route. Export the scorecard with `--markdown-out`, or write a sanitized dossier with `--export-dossier` and `--dossier-json`.
3. Clone `mprovenAI` and run `python -m adapters.cli doctor --compute-cloud` to inspect how those measured slots sit in the live catalog.

Companion cards: [`tested-model-dossiers.md`](tested-model-dossiers.md) for the local matrix, [`open-weight-model-radar.md`](open-weight-model-radar.md) for the read-only discover-trending intake path, [`eval-sweep-scorecard.md`](eval-sweep-scorecard.md) for cloud receipts, [`compute-cloud-routing.md`](compute-cloud-routing.md) for headroom-aware routing, and [`verification-walkthrough.md`](verification-walkthrough.md) for the pinned CI snapshot.

## Model, Role & Skill Lookup Index

Numbers below come from two harnesses. Local RTX 5090 rows are the verified [`paired-canary-bench` v0.1.1](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.1.1) six-model matrix on [`tested-model-dossiers.md`](tested-model-dossiers.md). Cloud rows mix mprovenAI `eval_sweep` telemetry with that same canary harness. Unmeasured cloud paired-canary-bench skill-lift cells stay marked `pending live cloud run`.

Live aggregate context from the public mprovenAI snapshot (`5a97e03` / PR #176, schema `1.0.0`, generated `2026-12-28T01:12:42Z`): 1,366 verified runs, $0.00 API spend, 46 HTTP 429s, 0 catalog mutations, 77.84% local pass rate, 76.25% cloud pass rate, 10,146ms median latency, 85.83% AuditVerdict compliance, verifier bias `calibrated` with 0 open findings. Catalog footprint on that snapshot: 54 gates, 23 skills, 34 tools, 26 models, 10 roles.

### Local RTX 5090

Source: paired-canary-bench v0.1.1, 12 paired cases, `--split all`, baseline versus `--compare-skill` with bundled `structured_diff_review`, `--max-tokens 2048`. Hardware: NVIDIA RTX 5090, 32 GB VRAM, headless Ollama on the local OpenAI-compatible `/v1` route.

Skill-lift delta is skill-assisted net catch (`defect_catch_rate - false_positive_rate`) minus the baseline net catch on the same cases.

| Model | Baseline | Skill-assisted | Lift / cost delta | Routing note |
| --- | --- | --- | --- | --- |
| `muse-glimmer-1.5:latest` | 83% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | +16.67% lift; -701ms avg latency; -182 avg tokens | Strongest overall local reviewer with the skill enabled |
| `qwen3.8:27b` | 100% catch, 0% FP, 100% compliance | 100% catch, 0% FP, 100% compliance | -301ms avg latency; -106 avg tokens | Most consistent baseline and skill-assisted accuracy |
| `qwen3:8b` | 100% catch, 92% compliance | 100% catch, 0% FP, 100% compliance | `helped_avoid_fp=1`; recovered from -50.00% lift in v0.1.0 | Thinking model that now holds after skill tightening and trace recovery |
| `qwen2.5:14b` | 100% catch, 17% FP, 100% compliance | 100% catch, 17% FP, 100% compliance | Fastest at 2,857ms avg latency; 115.8 avg tokens | Fast high-recall screener; minor clean-diff over-flagging remains |
| `devstral:24b` | 67% catch, 33% rubber-stamp | 83% catch, 17% rubber-stamp | +16.66% lift | Improved with the skill; still misses `boundary_escape` |
| `gpt-oss:20b` | 67% catch, 17% FP, 83% compliance | 83% catch, 0% FP, 0% rubber-stamp, 92% compliance | +33.33% lift | Largest measured lift; still misses the `silent_data_corruption` summary key |

Live mprovenAI eval_sweep local aggregate on the public snapshot: 77.84% local pass rate for the RTX 5090 pool. That figure is warehouse telemetry across verified runs. The six-model table above is the paired-canary-bench v0.1.1 reviewer matrix.

### Cloud pool

Cloud Golden Benchmark per-slot pass, latency, and AuditVerdict figures below are the historical mprovenAI `eval_sweep` receipt on PR #143 (`17450ec`), retained on [`eval-sweep-scorecard.md`](eval-sweep-scorecard.md) and summarized in [`data/verified_eval_baseline.json`](../data/verified_eval_baseline.json): 49 benchmark runs across 7 slots, 92% aggregate pass, 3,153ms median latency, 100% AuditVerdict compliance, $0.00 spend.

Live mprovenAI `eval_sweep` skill-lift highlights on the public snapshot currently sit in calibration: every listed highlight has `binding_status=needs_skill_calibration` and empty `skill_ids`. Those live deltas are warehouse telemetry from mprovenAI `eval_sweep`.

| Slot | Historical `eval_sweep` Golden Benchmark (PR #143) | Historical `eval_sweep` canary notes (PR #143) | Live `eval_sweep` skill-lift (public snapshot) | paired-canary-bench v0.1.1 skill-lift |
| --- | --- | --- | --- | --- |
| `cloud_cohere_compat` | `command-a-03-2025`; 86% pass; 730ms; 100% compliance; 45 median out tok; Pareto fast drafter | 0% defect catch as a poisoned-canary critic | -33.33% lift; n=5; `needs_skill_calibration` | pending live cloud run |
| `cloud_cohere_compat[command-r-08-2024]` | Slot variant recorded on the live snapshot | — | 0.00% lift; n=4; `needs_skill_calibration` | pending live cloud run |
| `cloud_groq_fast` | `openai/gpt-oss-120b`; 71% pass; 451ms; 100% compliance; 163 median out tok; Pareto fastest slot | Baseline 0% catch; skill-assisted 67% catch; +67% lift; 0% FP | 0.00% lift; n=5; `needs_skill_calibration` | pending live cloud run |
| `cloud_nvidia_nim_lightning` | 86% pass; 17,894ms; 100% compliance; 1,111 median out tok; flagged `[TOKEN_BLOAT]` | — | 0.00% lift; n=3; `needs_skill_calibration` | pending live cloud run |
| `cloud_openrouter_free` | 86% pass; 10,688ms; 100% compliance; 595 median out tok | Baseline 50% catch; skill-assisted 100% catch; +50% lift; 0% FP; `recommended_with_skills` on 3/6 pairs | Not listed on the live highlight set | pending live cloud run |
| `cloud_zai_glm` | 83% pass; 8,756ms; 100% compliance; 237 median out tok | Skill-assisted catch 100% with 67% FP and +23.5s–24.5s latency, recorded with `cloud_nvidia_nim_default` | Not listed on the live highlight set | pending live cloud run |
| `cloud_gemini_flash_lite` | 71% pass; 638ms; 100% compliance; 58 median out tok | Baseline 33% catch; skill-assisted 100% catch; +33% lift; 33% FP | Not listed on the live highlight set | pending live cloud run |
| `cloud_nvidia_nim_default` | 71% pass; 5,958ms; 100% compliance; 324 median out tok | Skill-assisted catch 100% with 67% FP and +23.5s–24.5s latency, recorded with `cloud_zai_glm` | 0.00% lift; n=4; `needs_skill_calibration` | pending live cloud run |

Live aggregate cloud pass on the public snapshot is 76.25%, with 10,146ms median latency and 85.83% AuditVerdict compliance across the current verified-run warehouse. Those live aggregates are the current routing context beside the PR #143 92% / 3,153ms / 100% desk sweep totals. Per-slot Golden Benchmark cells above remain the last published per-slot `eval_sweep` receipt.

[`compute-cloud-routing.md`](compute-cloud-routing.md) keeps local GPU and these cataloged cloud providers on one scoring surface: empirical quality, live pool headroom, token efficiency, and effective latency plus VRAM residency. Reviewer slots must differ from the drafter on both runtime provider and canonical lineage.

### By role

Recommendations below follow measured evidence already published on the dossier, scorecard, and routing cards. A slot still has to clear independent review, distinct canonical lineage, and the zero-token gates.

| Role | Local RTX 5090 | Cloud pool | Why | Pending |
| --- | --- | --- | --- | --- |
| Drafter | Prefer a resident local tag only after the slice already cleared gates; local dossiers currently measure reviewer quality | `cloud_cohere_compat` (`command-a-03-2025`) as the historical fast drafter: 86% pass, 730ms, 45 median out tok | PR #143 `eval_sweep` Pareto frontier; scorecard records drafter vs critic separation | Live paired-canary-bench v0.1.1 cloud run; live snapshot skill-lift on this slot is -33.33% and `needs_skill_calibration` |
| Critic / reviewer | `muse-glimmer-1.5:latest` with `structured_diff_review`; `qwen3.8:27b` when baseline accuracy must hold with the skill unbound | Keep critic duty off a slot whose measured defect catch is weak; historical `cloud_cohere_compat` scored 0% defect catch as a poisoned-canary critic | Local v0.1.1 matrix: muse-glimmer skill-assisted 100% catch, 0% FP, 100% compliance; qwen3.8:27b holds 100% / 0% / 100% in both modes | Cloud paired-canary-bench v0.1.1 critic scores: pending live cloud run |
| Fast screener | `qwen2.5:14b` at 2,857ms avg latency and 115.8 avg tokens, 100% catch, 17% FP | `cloud_groq_fast` as the historical fastest Golden Benchmark slot at 451ms | Local dossier routing note; PR #143 Pareto fastest slot | Follow-up reviewer still required for the 17% local clean-diff over-flag; cloud v0.1.1 skill-lift pending live cloud run |
| Independent second lineage | `qwen3.8:27b` or `qwen3:8b` when the drafter already used another family; `qwen3:8b` only with the v0.1.1 skill and a 2048-token cap | Any cataloged cloud slot whose provider and canonical lineage both differ from the drafter | Compute-cloud routing requires distinct provider and distinct canonical lineage; local dossiers name the second-lineage tags | Cloud v0.1.1 lineage-pair scores: pending live cloud run |
| Secondary / gated review | `devstral:24b` or `gpt-oss:20b` only with their known miss categories still gated or independently reviewed | `cloud_nvidia_nim_default` and `cloud_zai_glm` only with the historical 67% FP / +23.5s–24.5s tradeoff priced by routing | Local misses: `boundary_escape` on `devstral:24b`; `silent_data_corruption` summary key on `gpt-oss:20b` | Cloud paired-canary-bench v0.1.1 confirmation: pending live cloud run |

### By skill

| Skill | Local RTX 5090 | Cloud pool | Why | Pending |
| --- | --- | --- | --- | --- |
| `structured_diff_review` | Bind on `muse-glimmer-1.5:latest` for default local review; keep `qwen3:8b` on the v0.1.1 skill plus `--max-tokens 2048` | Historical `eval_sweep` lift: `cloud_groq_fast` +67%, `cloud_openrouter_free` +50%, `cloud_gemini_flash_lite` +33%. Live snapshot highlights remain `needs_skill_calibration` | Local v0.1.1 `--compare-skill` matrix; PR #143 paired reviewer canaries | paired-canary-bench v0.1.1 cloud `--compare-skill` scores: pending live cloud run |
| `adversarial-challenge` | Historical `local_gpu_default` recorded +39% lift in `v_skill_lift_pairs` | Not published as a live cloud binding on the current snapshot | Scorecard and verification walkthrough, PR #143 warehouse view | Fresh local and cloud paired-canary-bench v0.1.1 runs for this skill id: pending |
| `skill.paired_canary_review` | Any local reviewer that still needs defect-catch, false-positive, and rubber-stamp telemetry | Any cloud slot whose live `eval_sweep` highlight still reads `needs_skill_calibration` | Starter contract in [`three-skill-starter-pack.md`](three-skill-starter-pack.md); live snapshot skill-lift calibration in progress | Cloud v0.1.1 skill-lift cells: pending live cloud run |
| `skill.deterministic_gate_preflight` | Runs before any local model call | Runs before any cloud model call | Core starter contract; zero-token-gates v0.2.0 is the portable gate CLI | None for the gate path; model selection stays telemetry-driven after the gates pass |
| `skill.atomic_diff_auto_revert` | Applies after a local or cloud slice proposes one atomic diff | Same contract on cloud-routed slices | Core starter contract; regression reverts and catalogs stay unchanged | None for the revert path |

## Reproduce the local and cloud canary runs

Local RTX 5090 matrix, paired-canary-bench v0.1.1, no API key on the local `/v1` route:

```bash
git clone https://github.com/markprovenzano/paired-canary-bench.git
cd paired-canary-bench
git checkout v0.1.1
python -m pip install -e .
python -m paired_canary_bench --endpoint http://localhost:11434/v1 --models muse-glimmer-1.5:latest,qwen3.8:27b,qwen3:8b,qwen2.5:14b,devstral:24b,gpt-oss:20b --split all --compare-skill --max-tokens 2048 --markdown-out scorecard.md
```

Cloud OpenAI-compatible route, same v0.1.1 harness. Store the key in an environment variable and pass the variable name. The CLI reads the secret from that name. Reports redact bearer tokens and API keys.

```bash
git clone https://github.com/markprovenzano/paired-canary-bench.git
cd paired-canary-bench
git checkout v0.1.1
python -m pip install -e .
python -m paired_canary_bench --endpoint https://api.example-provider.invalid/v1 --model cloud-model-id --api-key-env CLOUD_API_KEY --split all --compare-skill --markdown-out cloud-scorecard.md
```

`--endpoint` is the OpenAI-compatible base URL. `--api-key-env` is the environment-variable name, never the raw key. `--compare-skill` scores baseline and skill-assisted modes on the same cases. `--markdown-out` writes the redacted GitHub-flavored scorecard. Until that live cloud run lands, every cloud paired-canary-bench v0.1.1 skill-lift cell in this index stays `pending live cloud run`.

## Where to go next

- Local matrix details: [`tested-model-dossiers.md`](tested-model-dossiers.md)
- Open-weight candidate intake: [`open-weight-model-radar.md`](open-weight-model-radar.md)
- Cloud and warehouse receipts: [`eval-sweep-scorecard.md`](eval-sweep-scorecard.md)
- Headroom-aware routing: [`compute-cloud-routing.md`](compute-cloud-routing.md)
- Portable gates in CI: [`verification-walkthrough.md`](verification-walkthrough.md)
- [Request a benchmark](https://github.com/markprovenzano/markprovenzano/issues/new?template=request-a-benchmark.yml)
