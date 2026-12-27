# Dynamic compute cloud & headroom-aware routing

[`mprovenAI`](https://github.com/markprovenzano/mprovenAI) treats local GPU hardware and cataloged cloud providers as one dynamic compute cloud. Instead of pinning a workflow to a single endpoint or static model pair, the router scores candidate slots for each task slice using live empirical telemetry and provider headroom. Every identifier and URL below is synthetic (`synth-*` IDs and `.invalid` endpoints).

## 1. Why static provider routing breaks

Hardcoding one provider or one model slot looks simple until real workloads run:

- **Rate-limit walls:** Single-provider setups burn through per-minute or daily quotas mid-run and stall on HTTP 429 retries.
- **Silent degradation and outages:** Hosted endpoints throttle, swap quantizations, or return malformed outputs without warning.
- **Token and latency waste:** Sending straightforward validation or formatting slices to slow frontier endpoints wastes tokens and wall-clock time that local GPU inference or lighter cloud slots handle cleanly.

## 2. How mprovenAI scores each task slice dynamically

Routing behavior lives in Draft 2020-12 JSON catalogs rather than hardcoded vendor branches in the runtime. Before dispatching a slice, the composite routing policy scores eligible slots across four live signals:

| Signal | Source | What it prevents |
| --- | --- | --- |
| **Empirical quality** | Pass rate and audit compliance from the derived SQLite eval warehouse | Routing critical slices to slots with weak measured reliability |
| **Live pool headroom** | Provider rate-limit headers, rolling request/token windows, and active leases | Slamming a cooling pool into a 429 wall |
| **Token efficiency** | Output tokens spent per passing run | Overpaying for verbose slots when concise peers pass equally well |
| **Effective latency & VRAM residency** | Observed median latency plus local GPU residency state | Cold-loading local weights or waiting on congested queues unnecessarily |

Rather than sending every request to a single top-ranked endpoint until it trips a rate limit, the router spreads load across Pareto-band peers that meet the quality bar while headroom is still healthy.

## 3. Cross-host canonical lineage & independent review

`mprovenAI` separates a model's **canonical lineage** (the underlying model family and checkpoint identity) from its **runtime host** (local GPU server vs. specific cloud provider). That separation solves two problems at once:

- **Seamless failover across hosts:** When a local GPU is busy or a cloud pool enters cooldown, the router can shift traffic to another cataloged host serving the same canonical lineage without changing the contract for the slice.
- **Enforced review independence:** During the Drafter-Checker-Gate loop, the reviewer slot must differ from the drafter on *both* runtime provider and canonical lineage. Two providers hosting the same underlying model cannot grade each other's work.

### Synthetic headroom-aware route decision

```json
{
  "decision_id": "synth-route-20261227-01",
  "slice_id": "synth-slice-schema-check",
  "policy": "composite_pareto_headroom",
  "drafter": {
    "slot_id": "synth-slot-cloud-alpha",
    "provider": "synth-provider-alpha",
    "endpoint": "https://api.synth-alpha.invalid/v1/chat/completions",
    "canonical_lineage": "synth-lineage-aurora-70b",
    "headroom_remaining_pct": 84,
    "effective_latency_ms": 1420
  },
  "reviewer": {
    "slot_id": "synth-slot-local-gpu",
    "provider": "synth-local-vram",
    "endpoint": "https://local.synth-bench.invalid/v1/chat/completions",
    "canonical_lineage": "synth-lineage-glimmer-32b",
    "vram_resident": true,
    "effective_latency_ms": 890
  },
  "skipped_candidates": [
    {
      "slot_id": "synth-slot-cloud-beta",
      "canonical_lineage": "synth-lineage-aurora-70b",
      "reason": "headroom_below_threshold_cooling"
    }
  ],
  "constraints_verified": {
    "distinct_provider": true,
    "distinct_canonical_lineage": true
  }
}
```

## 4. Inspecting the live bench offline / read-only

You can inspect the active compute-cloud catalog, host mappings, and headroom readiness on [`markprovenzano/mprovenAI`](https://github.com/markprovenzano/mprovenAI) `main` without spending tokens or modifying any files:

```bash
python -m adapters.cli doctor --compute-cloud
```

The command runs strictly read-only against the declarative catalogs and exits with `Catalogs mutated: False`.
