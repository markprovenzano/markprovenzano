# Three-skill starter pack

**Artifact:** `art-002-skills`

`mprovenAI` stores selectable behavior in a third-normal-form (3NF) declarative skill catalog. Each card below is a Draft 2020-12 JSON contract with explicit `is_core` scoping, typed inputs, deterministic exit conditions, and affirmative-only rule framing. Runtime code selects these contracts and keeps vendor and model rules in the catalogs.

The three cards are sanitized public starter contracts. They document the verification path used on the PR #139 snapshot: deterministic preflight, atomic auto-revert, and paired canary review.

## `skill.deterministic_gate_preflight`

Core preflight skill. Schema, module-boundary, secret-redaction, and claim checks run before any LLM invocation. The skill stops wasted tokens, secret leakage, and unverified state writes.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "skill_id": "skill.deterministic_gate_preflight",
  "version": "1.0.0",
  "is_core": true,
  "inputs": [
    {
      "name": "candidate_payload",
      "type": "object",
      "required": true,
      "description": "Structured candidate record presented to the step"
    },
    {
      "name": "catalog_snapshot",
      "type": "object",
      "required": true,
      "description": "Active Draft 2020-12 catalog snapshot for the step"
    },
    {
      "name": "claim_set",
      "type": "array",
      "required": true,
      "description": "Claims the candidate asserts about state, files, or results"
    },
    {
      "name": "module_boundary",
      "type": "string",
      "required": true,
      "description": "Declared module boundary the candidate must respect"
    }
  ],
  "exit_conditions": [
    "Schema validation against the active Draft 2020-12 catalog snapshot reports pass",
    "Module-boundary check confirms the candidate stays inside the declared boundary",
    "Secret-redaction check confirms prompts, deltas, and telemetry contain redacted secret material only",
    "Claim verification confirms every asserted claim matches recorded state",
    "All four preflight gates report pass before any LLM invocation is scheduled"
  ],
  "failure_modes_prevented": [
    "wasted_tokens_from_unchecked_llm_calls",
    "secret_leakage_in_prompts_or_telemetry",
    "unverified_state_writes"
  ],
  "affirmative_rules": [
    "Run schema, module-boundary, secret-redaction, and claim checks before any LLM invocation",
    "Stop the step when a deterministic gate reports fail",
    "Schedule a model call only after every preflight gate reports pass",
    "Record the gate verdict with the step result"
  ]
}
```

## `skill.atomic_diff_auto_revert`

Core self-improvement skill. Each step applies one atomic diff, verifies it with deterministic gates and unit tests, and rolls back automatically on any regression while leaving catalogs unchanged. The skill stops cascading multi-file drift.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "skill_id": "skill.atomic_diff_auto_revert",
  "version": "1.0.0",
  "is_core": true,
  "inputs": [
    {
      "name": "atomic_diff",
      "type": "object",
      "required": true,
      "description": "Single self-improvement change proposed for this step"
    },
    {
      "name": "baseline_revision",
      "type": "string",
      "required": true,
      "description": "Revision identifier of the tree before the atomic diff"
    },
    {
      "name": "gate_suite",
      "type": "array",
      "required": true,
      "description": "Deterministic gate identifiers that must pass after the diff"
    },
    {
      "name": "unit_test_scope",
      "type": "string",
      "required": true,
      "description": "Unit-test scope that verifies the atomic diff"
    }
  ],
  "exit_conditions": [
    "The step applies exactly one atomic diff",
    "Deterministic gates report pass on the post-diff tree",
    "Unit tests report pass on the post-diff tree",
    "On any regression, the tree returns to the baseline revision and catalogs remain unchanged"
  ],
  "failure_modes_prevented": [
    "cascading_multi_file_drift",
    "unverified_self_improvement_commits",
    "catalog_mutation_during_rollback"
  ],
  "affirmative_rules": [
    "Constrain each self-improvement step to one atomic diff",
    "Verify the diff with deterministic gates and unit tests",
    "Trigger automatic rollback when a gate or unit test reports a regression",
    "Leave catalogs unchanged after a rollback"
  ]
}
```

## `skill.paired_canary_review`

Optional review skill (`is_core`: false). Candidate outputs route through a 3-specialist micro-reviewer panel calibrated against paired poisoned and clean canaries. Telemetry logs defect catch, false-positive, and rubber-stamp rates. The skill stops silent reviewer rubber-stamping.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "skill_id": "skill.paired_canary_review",
  "version": "1.0.0",
  "is_core": false,
  "inputs": [
    {
      "name": "candidate_output",
      "type": "object",
      "required": true,
      "description": "Candidate output submitted for specialist review"
    },
    {
      "name": "poisoned_canary",
      "type": "object",
      "required": true,
      "description": "Paired canary that contains a known defect"
    },
    {
      "name": "clean_canary",
      "type": "object",
      "required": true,
      "description": "Paired canary that is free of the known defect"
    },
    {
      "name": "reviewer_panel",
      "type": "array",
      "required": true,
      "description": "Three specialist reviewer identifiers for the micro-reviewer panel"
    }
  ],
  "exit_conditions": [
    "Each of the three specialist reviewers returns a scoped verdict",
    "The poisoned canary is scored for defect catch",
    "The clean canary is scored for false-positive response",
    "Telemetry records defect catch rate, false-positive rate, and rubber-stamp rate for the pair"
  ],
  "failure_modes_prevented": [
    "silent_reviewer_rubber_stamping",
    "uncalibrated_reviewer_false_positives",
    "missed_known_defects_in_candidate_output"
  ],
  "affirmative_rules": [
    "Route candidate outputs through a 3-specialist micro-reviewer panel",
    "Calibrate the panel against paired poisoned and clean canaries",
    "Log defect catch rate, false-positive rate, and rubber-stamp rate for each pair",
    "Treat a matching accept on both sides of a canary pair as a rubber-stamp event"
  ]
}
```

To run a live `--compare-skill` A/B test against a local Ollama or OpenAI-compatible model, use the bundled `structured_diff_review` affirmative review contract in [`markprovenzano/paired-canary-bench`](https://github.com/markprovenzano/paired-canary-bench) ([v0.2.0](https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0)). That release also ships a second built-in skill, `claim_and_boundary_verification`, and a head-to-head `--skill structured_diff_review,claim_and_boundary_verification` matrix. The default remains `structured_diff_review`.
The three starter contracts above stay in this repo; the runnable skill-lift harness lives in that companion package.
