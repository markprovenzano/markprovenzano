#!/usr/bin/env python3
"""Offline unit tests for scripts/sync_portfolio.py."""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "sync_portfolio",
    ROOT / "scripts" / "sync_portfolio.py",
)
sync_portfolio = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(sync_portfolio)


README_TEMPLATE = """# Mark Provenzano

Hand-written intro stays put.

## mprovenAI

<!-- AUTO-SYNC:SNAPSHOT:START -->
placeholder snapshot
<!-- AUTO-SYNC:SNAPSHOT:END -->

## Design principles

Hand-written principles stay put.
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<body>
  <main>
    <section>
      <div class="wrap">
        <h2>Verified snapshot</h2>
<!-- AUTO-SYNC:CARDS:START -->
        <p class="note">placeholder cards</p>
<!-- AUTO-SYNC:CARDS:END -->
      </div>
    </section>
  </main>
  <footer>
    <div class="wrap">
<!-- AUTO-SYNC:FOOTER:START -->
      <p>placeholder footer</p>
<!-- AUTO-SYNC:FOOTER:END -->
    </div>
  </footer>
</body>
</html>
"""


def windows_path_payload() -> str:
    return "C:" + "\\" + "Users" + "\\" + "example"


def docs_payload() -> str:
    return "https://" + "docs.google" + ".com" + "/document/d/example"


def secret_payload() -> str:
    return "secret:" + "//vault/item"


def api_key_payload() -> str:
    return "s" + "k-" + "testpayload"


def zero_eval_snapshot() -> dict:
    return {
        "schema_version": "1.0.0",
        "generated_at_utc": "2026-12-26T03:57:44Z",
        "commit_sha": "8d73914",
        "pr_number": 153,
        "release_tag": None,
        "ci_surface": {
            "deterministic_gate_count": 43,
            "unit_test_count": 590,
            "coverage_pct": 88.0,
            "golden_trajectories_passed": 5,
            "golden_trajectories_total": 5,
            "gate_ratchet_promotable": 2,
            "gate_ratchet_total": 2,
        },
        "catalog_counts": {
            "gates": 54,
            "skills": 23,
            "tools": 34,
            "models": 23,
            "roles": 10,
            "input_formats": 5,
            "output_formats": 7,
        },
        "verified_eval_summary": {
            "verified_runs_total": 0,
            "api_spend_usd": 0.0,
            "http_429_count": 0,
            "catalogs_mutated": False,
            "cloud_pass_rate": None,
            "local_pass_rate": None,
            "median_latency_ms": None,
            "audit_verdict_compliance_rate": None,
            "top_skill_lift_highlights": [],
            "verifier_bias_status": "absent",
            "verifier_bias_findings": [],
        },
    }


def promoted_eval_snapshot() -> dict:
    snapshot = zero_eval_snapshot()
    snapshot["commit_sha"] = "abc1234"
    snapshot["pr_number"] = 160
    snapshot["verified_eval_summary"] = {
        "verified_runs_total": 200,
        "api_spend_usd": 0.0,
        "http_429_count": 0,
        "catalogs_mutated": False,
        "cloud_pass_rate": 0.95,
        "local_pass_rate": 0.88,
        "median_latency_ms": 2800,
        "audit_verdict_compliance_rate": 1.0,
        "top_skill_lift_highlights": [
            {
                "slot_id": "cloud_groq_fast",
                "skill_ids": ["structured-diff-review"],
                "skill_lift_delta": 0.67,
                "binding_status": "recommended_with_skills",
                "matched_pair_count": 6,
            }
        ],
        "verifier_bias_status": "calibrated",
        "verifier_bias_findings": ["fixture guard held"],
    }
    return snapshot


def calibration_eval_snapshot() -> dict:
    snapshot = zero_eval_snapshot()
    snapshot["commit_sha"] = "587ff50"
    snapshot["pr_number"] = 155
    snapshot["release_tag"] = "v0.1.0"
    snapshot["verified_eval_summary"] = {
        "verified_runs_total": 1366,
        "api_spend_usd": 0.0,
        "http_429_count": 46,
        "catalogs_mutated": False,
        "cloud_pass_rate": 0.7625,
        "local_pass_rate": 0.7784,
        "median_latency_ms": 10146,
        "audit_verdict_compliance_rate": 0.8583,
        "top_skill_lift_highlights": [
            {
                "slot_id": "cloud_cohere_compat",
                "skill_ids": [],
                "skill_lift_delta": -0.3333,
                "binding_status": "needs_skill_calibration",
                "matched_pair_count": 5,
            },
            {
                "slot_id": "cloud_groq_fast",
                "skill_ids": [],
                "skill_lift_delta": 0.0,
                "binding_status": "needs_skill_calibration",
                "matched_pair_count": 5,
            },
        ],
        "verifier_bias_status": "calibrated",
        "verifier_bias_findings": [],
    }
    return snapshot


def live_bundle(snapshot: dict) -> dict:
    return {
        "snapshot": snapshot,
        "repo": {
            "license": {"spdx_id": "Apache-2.0"},
            "pushed_at": "2026-12-26T05:41:40Z",
            "default_branch": "main",
        },
        "head": {
            "sha": "d3256cf5e1b9b48a866ba2661f7a8470588368b1",
            "commit": {
                "message": "Update LICENSE for clarity and consistency (#154)",
                "committer": {"date": "2026-12-26T05:35:48Z"},
            },
        },
        "release": None,
    }


class SyncPortfolioTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmpdir.name)
        (self.repo / "data").mkdir()
        (self.repo / "docs").mkdir()
        shutil.copy(
            ROOT / "data" / "verified_eval_baseline.json",
            self.repo / "data" / "verified_eval_baseline.json",
        )
        (self.repo / "README.md").write_text(README_TEMPLATE, encoding="utf-8", newline="\n")
        (self.repo / "docs" / "index.html").write_text(
            HTML_TEMPLATE, encoding="utf-8", newline="\n"
        )

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def _sync(self, snapshot: dict) -> dict:
        return sync_portfolio.run_sync(self.repo, bundle=live_bundle(snapshot))

    def test_fallback_when_verified_runs_total_is_zero(self) -> None:
        self._sync(zero_eval_snapshot())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        html = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")
        baseline = json.loads(
            (self.repo / "data" / "verified_eval_baseline.json").read_text(encoding="utf-8")
        )

        self.assertIn("590", readme)
        self.assertIn("43 active deterministic gates", readme)
        self.assertIn("54 cataloged gates", readme)
        self.assertIn("23 skills", readme)
        self.assertIn("Apache-2.0", readme)
        self.assertIn("d3256cf", readme)
        self.assertIn(str(baseline["verified_runs_total"]), readme)
        self.assertIn(baseline["source_commit_sha"], readme)
        self.assertIn("PR #143", readme)
        self.assertIn("verified_runs_total` is 0", readme)
        self.assertIn(baseline["top_skill_lift_summary"], readme)
        self.assertIn("Hand-written intro stays put.", readme)
        self.assertIn("Hand-written principles stay put.", readme)

        self.assertIn("590 Tests", html)
        self.assertIn("43 Active Gates", html)
        self.assertIn("140 Live Runs", html)
        self.assertIn("17450ec", html)
        self.assertIn("d3256cf", html)
        self.assertIn("492 rows projected in the derived eval warehouse", readme)
        self.assertIn("91% verdict compliance", readme)
        self.assertIn("49 runs across 7 slots", html)
        self.assertNotIn("placeholder snapshot", readme)
        self.assertNotIn("placeholder cards", html)
        self.assertNotIn("placeholder footer", html)

    def test_auto_promotion_when_verified_runs_total_is_positive(self) -> None:
        self._sync(promoted_eval_snapshot())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        html = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")

        self.assertIn("200 verified runs", readme)
        self.assertIn("95% pass rate", readme)
        self.assertIn("2,800ms median latency", readme)
        expected_lift = "+67% on cloud_groq_fast (structured-diff-review; n=6)"
        self.assertIn(expected_lift, readme)
        self.assertIn(expected_lift, html)
        self.assertIn("fixture guard held", readme)
        self.assertIn("promoted from the live upstream snapshot", readme)
        self.assertIn("abc1234", readme)
        self.assertNotIn("verified_runs_total` is 0", readme)
        self.assertNotIn("{", readme)
        self.assertNotIn("{", html)
        self.assertNotIn("'slot_id'", readme)
        self.assertNotIn("'slot_id'", html)
        self.assertIn("200 Live Runs", html)
        self.assertIn("95% Cloud Golden Pass", html)
        self.assertIn("590", readme)
        self.assertIn("200 verified runs projected in the derived eval warehouse", readme)
        self.assertIn("88% local pass rate", readme)
        self.assertIn("100% overall AuditVerdict compliance", readme)
        self.assertIn("200 total verified runs (local + cloud)", html)
        self.assertNotIn("492 rows", readme)
        self.assertNotIn("91% verdict compliance", readme)
        self.assertNotIn("200 runs across 7 slots", html)

    def test_auto_promotion_with_null_pr_number_renders_commit_sha_only(self) -> None:
        snapshot = promoted_eval_snapshot()
        snapshot["commit_sha"] = "2163583"
        snapshot["pr_number"] = None
        self._sync(snapshot)
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        html = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")

        self.assertIn("200 verified runs", readme)
        self.assertIn("95% pass rate", readme)
        self.assertIn("from commit `2163583`.", readme)
        self.assertIn(
            "Eval provenance is promoted from the live upstream snapshot `2163583` with 200 verified runs.",
            readme,
        )
        self.assertIn("(snapshot `2163583`).", readme)
        self.assertNotIn("PR #143", readme)
        self.assertNotIn("PR #None", readme)
        self.assertNotIn(" / PR #", readme)
        self.assertNotIn("  ", readme)

        self.assertIn("200 Live Runs", html)
        self.assertIn("95% Cloud Golden Pass", html)
        self.assertIn(
            "Snapshot generated from <code>2163583</code> with 200 verified runs.",
            html,
        )
        self.assertIn("from snapshot <code>2163583</code>.", html)
        self.assertNotIn("PR #143", html)
        self.assertNotIn("PR #None", html)
        self.assertNotIn(" / PR #", html)

    def test_upstream_calibration_and_thousands_separators(self) -> None:
        self._sync(calibration_eval_snapshot())
        readme = (self.repo / "README.md").read_text(encoding="utf-8")
        html = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")
        expected = (
            "Verifier bias status: calibrated (0 open findings); "
            "paired clean+poisoned canary sweeps active (skill-lift calibration in progress)."
        )

        self.assertIn("1,366 verified runs", readme)
        self.assertIn("1,366 verified runs projected in the derived eval warehouse", readme)
        self.assertIn("77.8% local pass rate", readme)
        self.assertIn("85.8% overall AuditVerdict compliance", readme)
        self.assertIn(expected, readme)
        self.assertIn("1,366 Live Runs", html)
        self.assertIn("1,366 total verified runs (local + cloud)", html)
        self.assertIn("Verifier-Bias Calibrated / Paired Canaries", html)
        self.assertIn(expected, html)
        self.assertNotIn("1366", readme)
        self.assertNotIn("1366", html)
        self.assertNotIn("-33.3%", readme)
        self.assertNotIn("-33.3%", html)
        self.assertNotIn("cloud_cohere_compat", readme)
        self.assertNotIn("492 rows", readme)
        self.assertNotIn("91% verdict compliance", readme)
        self.assertNotIn("{", readme)
        self.assertNotIn("{", html)

    def test_idempotency_second_run_is_noop(self) -> None:
        first = self._sync(zero_eval_snapshot())
        readme_once = (self.repo / "README.md").read_text(encoding="utf-8")
        html_once = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")
        second = self._sync(zero_eval_snapshot())
        readme_twice = (self.repo / "README.md").read_text(encoding="utf-8")
        html_twice = (self.repo / "docs" / "index.html").read_text(encoding="utf-8")

        self.assertEqual(sorted(first["wrote"]), ["README.md", "docs/index.html"])
        self.assertEqual(second["wrote"], [])
        self.assertEqual(second["changed"], [])
        self.assertEqual(readme_once, readme_twice)
        self.assertEqual(html_once, html_twice)

    def test_sanitization_rejects_windows_path(self) -> None:
        with self.assertRaises(sync_portfolio.SyncError):
            sync_portfolio.assert_clean(windows_path_payload(), "fixture")

    def test_sanitization_rejects_google_docs_url(self) -> None:
        with self.assertRaises(sync_portfolio.SyncError):
            sync_portfolio.assert_clean(docs_payload(), "fixture")

    def test_sanitization_rejects_secret_uri(self) -> None:
        with self.assertRaises(sync_portfolio.SyncError):
            sync_portfolio.assert_clean(secret_payload(), "fixture")

    def test_sanitization_rejects_api_key_prefix(self) -> None:
        with self.assertRaises(sync_portfolio.SyncError):
            sync_portfolio.assert_clean(api_key_payload(), "fixture")

    def test_sanitization_refuses_to_write_injected_payload(self) -> None:
        snapshot = zero_eval_snapshot()
        snapshot["verified_eval_summary"]["top_skill_lift_highlights"] = [windows_path_payload()]
        snapshot["verified_eval_summary"]["verified_runs_total"] = 12
        snapshot["verified_eval_summary"]["cloud_pass_rate"] = 0.9
        snapshot["verified_eval_summary"]["local_pass_rate"] = 0.8
        snapshot["verified_eval_summary"]["median_latency_ms"] = 1000
        snapshot["verified_eval_summary"]["audit_verdict_compliance_rate"] = 1.0
        before = (self.repo / "README.md").read_text(encoding="utf-8")
        with self.assertRaises(sync_portfolio.SyncError):
            self._sync(snapshot)
        after = (self.repo / "README.md").read_text(encoding="utf-8")
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
