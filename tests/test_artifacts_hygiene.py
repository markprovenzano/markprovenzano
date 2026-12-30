#!/usr/bin/env python3
"""Offline hygiene and link-integrity tests for public portfolio artifacts."""

from __future__ import annotations

import importlib.util
import re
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

ARTIFACT_LINK_RE = re.compile(r"artifacts/[A-Za-z0-9._-]+\.md")
RAW_TOKEN_PATTERNS = (
    re.compile(r"\b" + "gh" + "p_[A-Za-z0-9]{10,}"),
    re.compile(r"\b" + "github_" + "pat_[A-Za-z0-9_]{10,}"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}"),
)


def _marked_block(text: str, start: str, end: str) -> str:
    start_at = text.find(start)
    end_at = text.find(end)
    if start_at < 0 or end_at < 0 or end_at < start_at:
        raise AssertionError(f"Missing auto-sync markers: {start} / {end}")
    return text[start_at : end_at + len(end)]


def extra_forbidden_substrings() -> tuple[str, ...]:
    """Construct additional forbidden substrings without storing literals."""
    return (
        "C:" + "\\" + "Users",
        "C:" + "\\" + "dev",
        "docs.google" + ".com",
        "drive.google" + ".com",
        "PR #None",
    )


def synthetic_bundle() -> dict:
    return {
        "snapshot": {
            "schema_version": "1.0.0",
            "generated_at_utc": "2026-12-26T20:02:33Z",
            "commit_sha": "2163583",
            "pr_number": None,
            "release_tag": "v0.1.0",
            "ci_surface": {
                "deterministic_gate_count": 43,
                "unit_test_count": 625,
                "coverage_pct": 88.0,
                "golden_trajectories_passed": 7,
                "golden_trajectories_total": 7,
                "gate_ratchet_promotable": 2,
                "gate_ratchet_total": 2,
            },
            "catalog_counts": {
                "gates": 54,
                "skills": 23,
                "tools": 34,
                "models": 24,
                "roles": 10,
                "input_formats": 5,
                "output_formats": 7,
            },
            "verified_eval_summary": {
                "verified_runs_total": 1366,
                "api_spend_usd": 0.0,
                "http_429_count": 46,
                "catalogs_mutated": False,
                "cloud_pass_rate": 0.7625,
                "local_pass_rate": 0.7784,
                "median_latency_ms": 10146,
                "audit_verdict_compliance_rate": 0.8583,
                "top_skill_lift_highlights": [],
                "verifier_bias_status": "calibrated",
                "verifier_bias_findings": [],
            },
        },
        "repo": {
            "license": {"spdx_id": "Apache-2.0"},
            "pushed_at": "2026-12-26T20:05:00Z",
            "default_branch": "main",
        },
        "head": {
            "sha": "6e5eda8000000000000000000000000000000000",
            "commit": {
                "message": "Synthetic sync verification commit",
                "committer": {"date": "2026-12-26T20:05:00Z"},
            },
        },
        "release": {"tag_name": "v0.1.0"},
    }


class ArtifactHygieneTests(unittest.TestCase):
    def test_all_artifacts_pass_sanitization_rules(self) -> None:
        artifact_files = sorted((ROOT / "artifacts").glob("*.md"))
        self.assertGreaterEqual(len(artifact_files), 9)
        self.assertIn(ROOT / "artifacts" / "poisoned-canary-kit.md", artifact_files)
        self.assertIn(ROOT / "artifacts" / "plain-english-overview.md", artifact_files)
        self.assertIn(ROOT / "artifacts" / "compute-cloud-routing.md", artifact_files)
        self.assertIn(ROOT / "artifacts" / "tested-model-dossiers.md", artifact_files)
        self.assertIn(ROOT / "artifacts" / "stack-quickstart.md", artifact_files)
        self.assertIn(ROOT / "artifacts" / "open-weight-model-radar.md", artifact_files)

        for path in artifact_files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            sync_portfolio.assert_clean(text, rel)
            for forbidden in extra_forbidden_substrings():
                self.assertNotIn(forbidden, text, f"Forbidden substring found in {rel}")
            for pattern in RAW_TOKEN_PATTERNS:
                self.assertIsNone(pattern.search(text), f"Raw token pattern found in {rel}")

    def test_readme_and_pages_artifact_links_resolve(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")

        readme_links = set(ARTIFACT_LINK_RE.findall(readme))
        pages_links = set(ARTIFACT_LINK_RE.findall(pages))

        self.assertIn("artifacts/poisoned-canary-kit.md", readme_links)
        self.assertIn("artifacts/poisoned-canary-kit.md", pages_links)
        self.assertIn("artifacts/plain-english-overview.md", readme_links)
        self.assertIn("artifacts/plain-english-overview.md", pages_links)
        self.assertIn("artifacts/compute-cloud-routing.md", readme_links)
        self.assertIn("artifacts/compute-cloud-routing.md", pages_links)
        self.assertIn("artifacts/tested-model-dossiers.md", readme_links)
        self.assertIn("artifacts/tested-model-dossiers.md", pages_links)
        self.assertIn("artifacts/stack-quickstart.md", readme_links)
        self.assertIn("artifacts/stack-quickstart.md", pages_links)
        self.assertIn("artifacts/open-weight-model-radar.md", readme_links)
        self.assertIn("artifacts/open-weight-model-radar.md", pages_links)

        for rel in sorted(readme_links | pages_links):
            target = ROOT / rel
            self.assertTrue(target.is_file(), f"Broken artifact link: {rel}")

    def test_paired_canary_bench_is_referenced_in_public_surfaces(self) -> None:
        bench_url = "https://github.com/markprovenzano/paired-canary-bench"
        for rel in (
            "README.md",
            "docs/index.html",
            "artifacts/poisoned-canary-kit.md",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(bench_url, text, f"Missing paired-canary-bench link in {rel}")
            self.assertIn("v0.1.1", text, f"Missing paired-canary-bench v0.1.1 reference in {rel}")
        for rel in ("README.md", "docs/index.html"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("v0.2.0", text, f"Missing paired-canary-bench v0.2.0 reference in {rel}")
            self.assertIn("100", text, f"Missing paired-canary-bench v0.2.0 test count in {rel}")
            self.assertIn("18", text, f"Missing paired-canary-bench v0.2.0 case count in {rel}")

    def test_zero_token_gates_v020_is_referenced_in_public_surfaces(self) -> None:
        gates_url = "https://github.com/markprovenzano/zero-token-gates"
        marketplace_url = "https://github.com/marketplace/actions/zero-token-gates"
        stale_gate_tags = (
            "zero-token-gates/releases/tag/v0.1.0",
            "zero-token-gates/releases/tag/v0.1.1",
            "zero-token-gates/releases/tag/v0.1.2",
            "zero-token-gates@v0.1.0",
            "zero-token-gates@v0.1.1",
            "zero-token-gates@v0.1.2",
            "Zero-token gates (v0.1.1)",
            "Zero-token gates (v0.1.2)",
            "zero-token-gates v0.1.1",
            "zero-token-gates v0.1.2",
        )
        for rel in (
            "README.md",
            "docs/index.html",
            "artifacts/verification-walkthrough.md",
            "artifacts/stack-quickstart.md",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn(gates_url, text, f"Missing zero-token-gates link in {rel}")
            self.assertIn("v0.2.0", text, f"Missing zero-token-gates v0.2.0 reference in {rel}")
            self.assertIn(
                marketplace_url,
                text,
                f"Missing zero-token-gates Marketplace link in {rel}",
            )
            for stale in stale_gate_tags:
                self.assertNotIn(
                    stale,
                    text,
                    f"Stale zero-token-gates release tag found in {rel}: {stale}",
                )

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        walkthrough = (ROOT / "artifacts" / "verification-walkthrough.md").read_text(
            encoding="utf-8"
        )
        snapshot = _marked_block(
            readme,
            sync_portfolio.README_START,
            sync_portfolio.README_END,
        )
        cards = _marked_block(
            pages,
            sync_portfolio.CARDS_START,
            sync_portfolio.CARDS_END,
        )
        footer = _marked_block(
            pages,
            sync_portfolio.FOOTER_START,
            sync_portfolio.FOOTER_END,
        )
        self.assertNotIn(gates_url, snapshot)
        self.assertNotIn(gates_url, cards)
        self.assertNotIn(gates_url, footer)
        self.assertNotIn(marketplace_url, snapshot)
        self.assertNotIn(marketplace_url, cards)
        self.assertNotIn(marketplace_url, footer)
        self.assertIn("--init-ratchet", readme)
        self.assertIn("action.yml", readme)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", readme)
        self.assertIn("10 offline gates", readme)
        self.assertIn("95 offline tests", readme)
        self.assertIn("92% branch coverage", readme)
        self.assertIn("distinct_model_family", readme)
        self.assertIn("--init-ratchet", pages)
        self.assertIn("action.yml", pages)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", pages)
        self.assertIn("10 offline gates", pages)
        self.assertIn("95 offline tests", pages)
        self.assertIn("92% branch coverage", pages)
        self.assertIn("python -m zero_token_gates --demo", walkthrough)
        self.assertIn("Run the standalone gates offline", walkthrough)
        self.assertIn("--init-ratchet", walkthrough)
        self.assertIn("--strict", walkthrough)
        self.assertIn("action.yml", walkthrough)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", walkthrough)
        self.assertIn("10 deterministic gates", walkthrough)
        self.assertIn("distinct_model_family", walkthrough)
        self.assertIn("package_sprawl_and_doc_budget", walkthrough)
        self.assertIn("cap_ratchet_integrity", walkthrough)
        self.assertIn("95 tests", walkthrough)
        self.assertIn("92% branch coverage", walkthrough)
        self.assertIn("Zero-token gates (v0.2.0)", pages)

    def test_sync_preserves_poisoned_canary_link_and_manual_sections(self) -> None:
        bench_url = "https://github.com/markprovenzano/paired-canary-bench"
        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            (repo / "artifacts").mkdir()
            (repo / "data").mkdir()
            (repo / "docs").mkdir()
            shutil.copy(
                ROOT / "artifacts" / "plain-english-overview.md",
                repo / "artifacts" / "plain-english-overview.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "compute-cloud-routing.md",
                repo / "artifacts" / "compute-cloud-routing.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "poisoned-canary-kit.md",
                repo / "artifacts" / "poisoned-canary-kit.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "tested-model-dossiers.md",
                repo / "artifacts" / "tested-model-dossiers.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "stack-quickstart.md",
                repo / "artifacts" / "stack-quickstart.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "open-weight-model-radar.md",
                repo / "artifacts" / "open-weight-model-radar.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "verification-walkthrough.md",
                repo / "artifacts" / "verification-walkthrough.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "three-skill-starter-pack.md",
                repo / "artifacts" / "three-skill-starter-pack.md",
            )
            shutil.copy(
                ROOT / "artifacts" / "verification-walkthrough.md",
                repo / "artifacts" / "verification-walkthrough.md",
            )
            shutil.copy(
                ROOT / "data" / "verified_eval_baseline.json",
                repo / "data" / "verified_eval_baseline.json",
            )
            shutil.copy(ROOT / "README.md", repo / "README.md")
            shutil.copy(ROOT / "docs" / "index.html", repo / "docs" / "index.html")

            overview_before = (
                repo / "artifacts" / "plain-english-overview.md"
            ).read_text(encoding="utf-8")
            compute_cloud_before = (
                repo / "artifacts" / "compute-cloud-routing.md"
            ).read_text(encoding="utf-8")
            canary_kit_before = (
                repo / "artifacts" / "poisoned-canary-kit.md"
            ).read_text(encoding="utf-8")
            dossiers_before = (
                repo / "artifacts" / "tested-model-dossiers.md"
            ).read_text(encoding="utf-8")
            quickstart_before = (
                repo / "artifacts" / "stack-quickstart.md"
            ).read_text(encoding="utf-8")
            radar_before = (
                repo / "artifacts" / "open-weight-model-radar.md"
            ).read_text(encoding="utf-8")
            walkthrough_before = (
                repo / "artifacts" / "verification-walkthrough.md"
            ).read_text(encoding="utf-8")
            starter_pack_before = (
                repo / "artifacts" / "three-skill-starter-pack.md"
            ).read_text(encoding="utf-8")
            walkthrough_before = (
                repo / "artifacts" / "verification-walkthrough.md"
            ).read_text(encoding="utf-8")
            readme_before = (repo / "README.md").read_text(encoding="utf-8")
            pages_before = (repo / "docs" / "index.html").read_text(encoding="utf-8")
            snapshot_before = _marked_block(
                readme_before,
                sync_portfolio.README_START,
                sync_portfolio.README_END,
            )
            cards_before = _marked_block(
                pages_before,
                sync_portfolio.CARDS_START,
                sync_portfolio.CARDS_END,
            )
            footer_before = _marked_block(
                pages_before,
                sync_portfolio.FOOTER_START,
                sync_portfolio.FOOTER_END,
            )

            sync_portfolio.run_sync(repo, bundle=synthetic_bundle())

            overview_after = (
                repo / "artifacts" / "plain-english-overview.md"
            ).read_text(encoding="utf-8")
            compute_cloud_after = (
                repo / "artifacts" / "compute-cloud-routing.md"
            ).read_text(encoding="utf-8")
            canary_kit_after = (
                repo / "artifacts" / "poisoned-canary-kit.md"
            ).read_text(encoding="utf-8")
            dossiers_after = (
                repo / "artifacts" / "tested-model-dossiers.md"
            ).read_text(encoding="utf-8")
            quickstart_after = (
                repo / "artifacts" / "stack-quickstart.md"
            ).read_text(encoding="utf-8")
            radar_after = (
                repo / "artifacts" / "open-weight-model-radar.md"
            ).read_text(encoding="utf-8")
            walkthrough_after = (
                repo / "artifacts" / "verification-walkthrough.md"
            ).read_text(encoding="utf-8")
            starter_pack_after = (
                repo / "artifacts" / "three-skill-starter-pack.md"
            ).read_text(encoding="utf-8")
            walkthrough_after = (
                repo / "artifacts" / "verification-walkthrough.md"
            ).read_text(encoding="utf-8")
            readme_after = (repo / "README.md").read_text(encoding="utf-8")
            pages_after = (repo / "docs" / "index.html").read_text(encoding="utf-8")
            snapshot_after = _marked_block(
                readme_after,
                sync_portfolio.README_START,
                sync_portfolio.README_END,
            )
            cards_after = _marked_block(
                pages_after,
                sync_portfolio.CARDS_START,
                sync_portfolio.CARDS_END,
            )
            footer_after = _marked_block(
                pages_after,
                sync_portfolio.FOOTER_START,
                sync_portfolio.FOOTER_END,
            )
            gates_url = "https://github.com/markprovenzano/zero-token-gates"

            self.assertEqual(overview_after, overview_before)
            self.assertEqual(compute_cloud_after, compute_cloud_before)
            self.assertEqual(canary_kit_after, canary_kit_before)
            self.assertEqual(dossiers_after, dossiers_before)
            self.assertEqual(quickstart_after, quickstart_before)
            self.assertEqual(radar_after, radar_before)
            self.assertEqual(walkthrough_after, walkthrough_before)
            self.assertEqual(starter_pack_after, starter_pack_before)
            self.assertEqual(walkthrough_after, walkthrough_before)
            self.assertTrue(snapshot_after.startswith(sync_portfolio.README_START))
            self.assertTrue(snapshot_after.endswith(sync_portfolio.README_END))
            self.assertTrue(cards_after.startswith(sync_portfolio.CARDS_START))
            self.assertTrue(cards_after.endswith(sync_portfolio.CARDS_END))
            self.assertTrue(footer_after.startswith(sync_portfolio.FOOTER_START))
            self.assertTrue(footer_after.endswith(sync_portfolio.FOOTER_END))
            self.assertNotIn(gates_url, snapshot_before)
            self.assertNotIn(gates_url, cards_before)
            self.assertNotIn(gates_url, footer_before)
            self.assertNotIn(gates_url, snapshot_after)
            self.assertNotIn(gates_url, cards_after)
            self.assertNotIn(gates_url, footer_after)

            gates_url = "https://github.com/markprovenzano/zero-token-gates"
            self.assertIn("artifacts/poisoned-canary-kit.md", readme_after)
            self.assertIn("artifacts/tested-model-dossiers.md", readme_after)
            self.assertIn("artifacts/stack-quickstart.md", readme_after)
            self.assertIn("artifacts/open-weight-model-radar.md", readme_after)
            self.assertIn("artifacts/plain-english-overview.md", readme_after)
            self.assertIn("artifacts/compute-cloud-routing.md", readme_after)
            self.assertIn(bench_url, readme_after)
            self.assertIn(gates_url, readme_after)
            self.assertIn("https://github.com/marketplace/actions/zero-token-gates", readme_after)
            self.assertIn("v0.2.0", readme_after)
            self.assertIn("v0.1.1", readme_after)
            self.assertIn("v0.2.0", readme_after)
            self.assertIn("docs/assets/rtx5090-skill-lift.svg", readme_after)
            self.assertIn("## What mprovenAI does", readme_after)
            self.assertIn("## Public artifacts", readme_after)
            self.assertIn("## Current focus", readme_after)
            self.assertIn(sync_portfolio.README_START, readme_after)
            self.assertIn(sync_portfolio.README_END, readme_after)
            self.assertIn("artifacts/poisoned-canary-kit.md", pages_after)
            self.assertIn("artifacts/tested-model-dossiers.md", pages_after)
            self.assertIn("artifacts/stack-quickstart.md", pages_after)
            self.assertIn("artifacts/open-weight-model-radar.md", pages_after)
            self.assertIn("artifacts/plain-english-overview.md", pages_after)
            self.assertIn("artifacts/compute-cloud-routing.md", pages_after)
            self.assertIn(bench_url, pages_after)
            self.assertIn(gates_url, pages_after)
            self.assertIn("https://github.com/marketplace/actions/zero-token-gates", pages_after)
            self.assertIn("Paired canary bench (v0.2.0)", pages_after)
            self.assertIn("v0.1.1", pages_after)
            self.assertIn("Zero-token gates (v0.2.0)", pages_after)
            self.assertIn("Stack quickstart and lookup index", pages_after)
            self.assertIn("<h2>How mprovenAI works</h2>", pages_after)
            self.assertIn("<h2>Verification pipeline</h2>", pages_after)
            self.assertIn("Project overview (2-minute guide)", pages_after)
            self.assertIn("Dynamic compute cloud", pages_after)
            self.assertIn("Poisoned canary kit", pages_after)
            self.assertIn("Tested model dossiers", pages_after)
            self.assertIn("<h2>Featured artifacts</h2>", pages_after)
            self.assertIn(sync_portfolio.CARDS_START, pages_after)
            self.assertIn(sync_portfolio.CARDS_END, pages_after)
            self.assertIn(sync_portfolio.FOOTER_START, pages_after)
            self.assertIn(sync_portfolio.FOOTER_END, pages_after)
            self.assertIn(bench_url, canary_kit_after)
            self.assertIn(bench_url, starter_pack_after)
            self.assertIn(gates_url, walkthrough_after)
            self.assertIn("v0.2.0", walkthrough_after)
            self.assertIn("https://github.com/marketplace/actions/zero-token-gates", walkthrough_after)
            self.assertNotIn("zero-token-gates/releases/tag/v0.1.1", walkthrough_after)
            self.assertNotIn("zero-token-gates@v0.1.1", walkthrough_after)
            self.assertNotIn("zero-token-gates/releases/tag/v0.1.2", walkthrough_after)
            self.assertNotIn("zero-token-gates@v0.1.2", walkthrough_after)
            self.assertNotIn("PR #None", readme_after)
            self.assertNotIn("PR #None", pages_after)

    def test_no_two_ai_hardcoding_in_public_intro_copy(self) -> None:
        two_ai_re = re.compile(r"\btwo[- ]ai\b", re.IGNORECASE)
        for rel in (
            "README.md",
            "docs/index.html",
            "artifacts/plain-english-overview.md",
            "artifacts/compute-cloud-routing.md",
            "artifacts/tested-model-dossiers.md",
            "artifacts/stack-quickstart.md",
            "artifacts/open-weight-model-radar.md",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIsNone(
                two_ai_re.search(text),
                f"Hardcoded Two-AI phrasing found in {rel}",
            )

    def test_tested_model_dossiers_exist_and_are_linked_outside_auto_sync(self) -> None:
        dossier = ROOT / "artifacts" / "tested-model-dossiers.md"
        self.assertTrue(dossier.is_file())
        dossier_text = dossier.read_text(encoding="utf-8")
        self.assertIn("art-018-tested-model-dossiers", dossier_text)
        self.assertIn("--models", dossier_text)
        self.assertIn("--compare-skill", dossier_text)
        self.assertIn("--max-tokens 2048", dossier_text)
        self.assertIn("--export-dossier", dossier_text)
        self.assertIn("--dossier-json", dossier_text)
        self.assertIn("primary_reviewer", dossier_text)
        self.assertIn("v0.2.0", dossier_text)
        self.assertIn("83% catch, 92% compliance", dossier_text)
        self.assertIn("+16.67% lift", dossier_text)
        self.assertIn("muse-glimmer-1.5:latest", dossier_text)
        self.assertIn("qwen3.8:27b", dossier_text)
        self.assertIn("qwen3:8b", dossier_text)
        self.assertIn("qwen2.5:14b", dossier_text)
        self.assertIn("devstral:24b", dossier_text)
        self.assertIn("gpt-oss:20b", dossier_text)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        canary_kit = (ROOT / "artifacts" / "poisoned-canary-kit.md").read_text(encoding="utf-8")

        self.assertIn("artifacts/tested-model-dossiers.md", readme)
        self.assertIn("artifacts/tested-model-dossiers.md", pages)
        self.assertIn("tested-model-dossiers.md", canary_kit)

        snapshot = _marked_block(
            readme,
            sync_portfolio.README_START,
            sync_portfolio.README_END,
        )
        cards = _marked_block(
            pages,
            sync_portfolio.CARDS_START,
            sync_portfolio.CARDS_END,
        )
        footer = _marked_block(
            pages,
            sync_portfolio.FOOTER_START,
            sync_portfolio.FOOTER_END,
        )
        self.assertNotIn("tested-model-dossiers.md", snapshot)
        self.assertNotIn("tested-model-dossiers.md", cards)
        self.assertNotIn("tested-model-dossiers.md", footer)
        self.assertIn(sync_portfolio.README_START, readme)
        self.assertIn(sync_portfolio.README_END, readme)
        self.assertIn(sync_portfolio.CARDS_START, pages)
        self.assertIn(sync_portfolio.CARDS_END, pages)
        self.assertIn(sync_portfolio.FOOTER_START, pages)
        self.assertIn(sync_portfolio.FOOTER_END, pages)

        two_ai_re = re.compile(r"\btwo[- ]ai\b", re.IGNORECASE)
        self.assertIsNone(two_ai_re.search(dossier_text))

    def test_stack_quickstart_exists_and_is_linked_outside_auto_sync(self) -> None:
        quickstart = ROOT / "artifacts" / "stack-quickstart.md"
        self.assertTrue(quickstart.is_file())
        quickstart_text = quickstart.read_text(encoding="utf-8")
        self.assertIn("art-017-portfolio-examples-quickstart", quickstart_text)
        self.assertIn("Model, Role & Skill Lookup Index", quickstart_text)
        self.assertIn("Local RTX 5090", quickstart_text)
        self.assertIn("Cloud pool", quickstart_text)
        self.assertIn("By role", quickstart_text)
        self.assertIn("By skill", quickstart_text)
        self.assertIn("pending live cloud run", quickstart_text)
        self.assertIn("--endpoint", quickstart_text)
        self.assertIn("--api-key-env", quickstart_text)
        self.assertIn("--models", quickstart_text)
        self.assertIn("--compare-skill", quickstart_text)
        self.assertIn("--markdown-out", quickstart_text)
        self.assertIn("--demo", quickstart_text)
        self.assertIn("--init-ratchet", quickstart_text)
        self.assertIn("--strict", quickstart_text)
        self.assertIn("action.yml", quickstart_text)
        self.assertIn("muse-glimmer-1.5:latest", quickstart_text)
        self.assertIn("qwen3.8:27b", quickstart_text)
        self.assertIn("qwen3:8b", quickstart_text)
        self.assertIn("qwen2.5:14b", quickstart_text)
        self.assertIn("devstral:24b", quickstart_text)
        self.assertIn("gpt-oss:20b", quickstart_text)
        self.assertIn("cloud_cohere_compat", quickstart_text)
        self.assertIn("cloud_groq_fast", quickstart_text)
        self.assertIn("paired-canary-bench v0.1.1", quickstart_text)
        self.assertIn("paired-canary-bench` v0.2.0", quickstart_text)
        self.assertIn("--check-order-bias", quickstart_text)
        self.assertIn("--export-dossier", quickstart_text)
        self.assertIn("claim_and_boundary_verification", quickstart_text)
        self.assertIn("eval_sweep", quickstart_text)
        self.assertIn("zero-token-gates", quickstart_text)
        self.assertIn("zero-token-gates` v0.2.0", quickstart_text)
        self.assertIn("https://github.com/marketplace/actions/zero-token-gates", quickstart_text)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", quickstart_text)
        self.assertIn("v0.1.1", quickstart_text)
        self.assertNotIn("zero-token-gates/releases/tag/v0.1.1", quickstart_text)
        self.assertNotIn("zero-token-gates@v0.1.1", quickstart_text)
        self.assertNotIn("zero-token-gates/releases/tag/v0.1.2", quickstart_text)
        self.assertNotIn("zero-token-gates@v0.1.2", quickstart_text)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("artifacts/stack-quickstart.md", readme)
        self.assertIn("artifacts/stack-quickstart.md", pages)

        snapshot = _marked_block(
            readme,
            sync_portfolio.README_START,
            sync_portfolio.README_END,
        )
        cards = _marked_block(
            pages,
            sync_portfolio.CARDS_START,
            sync_portfolio.CARDS_END,
        )
        footer = _marked_block(
            pages,
            sync_portfolio.FOOTER_START,
            sync_portfolio.FOOTER_END,
        )
        self.assertNotIn("stack-quickstart.md", snapshot)
        self.assertNotIn("stack-quickstart.md", cards)
        self.assertNotIn("stack-quickstart.md", footer)

        two_ai_re = re.compile(r"\btwo[- ]ai\b", re.IGNORECASE)
        self.assertIsNone(two_ai_re.search(quickstart_text))

    def test_open_weight_model_radar_exists_and_is_linked_outside_auto_sync(self) -> None:
        radar = ROOT / "artifacts" / "open-weight-model-radar.md"
        self.assertTrue(radar.is_file())
        radar_text = radar.read_text(encoding="utf-8")
        self.assertIn("art-019-open-weight-model-radar", radar_text)
        self.assertIn(
            "python -m adapters.cli discover-trending --vram-gb 32 --limit 15 --json",
            radar_text,
        )
        self.assertIn("normalize_model_lineage", radar_text)
        self.assertIn("Catalogs mutated: False", radar_text)
        self.assertIn("Hugging Face Hub", radar_text)
        self.assertIn("Ollama Library", radar_text)
        self.assertIn("OpenRouter", radar_text)
        self.assertIn("Bitwarden", radar_text)
        self.assertIn("--vram-gb", radar_text)
        self.assertIn("eval_warehouse.sqlite", radar_text)
        self.assertIn("catalogs/models/", radar_text)
        self.assertIn("24 hours", radar_text)
        self.assertIn("--models", radar_text)
        self.assertIn("--split all", radar_text)
        self.assertIn("--compare-skill", radar_text)
        self.assertIn("--max-tokens 2048", radar_text)
        self.assertIn("--markdown-out", radar_text)
        self.assertIn("paired-canary-bench", radar_text)
        self.assertIn("muse-glimmer-1.5:latest", radar_text)
        self.assertIn("qwen3.8:27b", radar_text)
        self.assertIn("qwen3:8b", radar_text)
        self.assertIn("qwen2.5:14b", radar_text)
        self.assertIn("devstral:24b", radar_text)
        self.assertIn("gpt-oss:20b", radar_text)
        self.assertIn("Next candidate intake", radar_text)
        self.assertIn("PR #176", radar_text)
        self.assertIn("zero-token-gates", radar_text)
        self.assertIn("v0.2.0", radar_text)
        self.assertIn("https://github.com/marketplace/actions/zero-token-gates", radar_text)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", radar_text)
        self.assertNotIn("zero-token-gates/releases/tag/v0.1.2", radar_text)
        self.assertNotIn("zero-token-gates@v0.1.2", radar_text)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("artifacts/open-weight-model-radar.md", readme)
        self.assertIn("artifacts/open-weight-model-radar.md", pages)

        snapshot = _marked_block(
            readme,
            sync_portfolio.README_START,
            sync_portfolio.README_END,
        )
        cards = _marked_block(
            pages,
            sync_portfolio.CARDS_START,
            sync_portfolio.CARDS_END,
        )
        footer = _marked_block(
            pages,
            sync_portfolio.FOOTER_START,
            sync_portfolio.FOOTER_END,
        )
        self.assertNotIn("open-weight-model-radar.md", snapshot)
        self.assertNotIn("open-weight-model-radar.md", cards)
        self.assertNotIn("open-weight-model-radar.md", footer)

        two_ai_re = re.compile(r"\btwo[- ]ai\b", re.IGNORECASE)
        self.assertIsNone(two_ai_re.search(radar_text))

    def test_auto_sync_markers_remain_intact_and_v020_release_links_are_valid(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        gates_release = "https://github.com/markprovenzano/zero-token-gates/releases/tag/v0.2.0"
        bench_release = "https://github.com/markprovenzano/paired-canary-bench/releases/tag/v0.2.0"
        release_re = re.compile(
            r"^https://github\.com/markprovenzano/"
            r"(?:zero-token-gates|paired-canary-bench)/releases/tag/v0\.2\.0$"
        )

        self.assertEqual(readme.count(sync_portfolio.README_START), 1)
        self.assertEqual(readme.count(sync_portfolio.README_END), 1)
        self.assertEqual(pages.count(sync_portfolio.CARDS_START), 1)
        self.assertEqual(pages.count(sync_portfolio.CARDS_END), 1)
        self.assertEqual(pages.count(sync_portfolio.FOOTER_START), 1)
        self.assertEqual(pages.count(sync_portfolio.FOOTER_END), 1)

        snapshot = _marked_block(
            readme,
            sync_portfolio.README_START,
            sync_portfolio.README_END,
        )
        cards = _marked_block(
            pages,
            sync_portfolio.CARDS_START,
            sync_portfolio.CARDS_END,
        )
        footer = _marked_block(
            pages,
            sync_portfolio.FOOTER_START,
            sync_portfolio.FOOTER_END,
        )
        self.assertTrue(snapshot.startswith(sync_portfolio.README_START))
        self.assertTrue(snapshot.endswith(sync_portfolio.README_END))
        self.assertTrue(cards.startswith(sync_portfolio.CARDS_START))
        self.assertTrue(cards.endswith(sync_portfolio.CARDS_END))
        self.assertTrue(footer.startswith(sync_portfolio.FOOTER_START))
        self.assertTrue(footer.endswith(sync_portfolio.FOOTER_END))
        self.assertGreater(len(snapshot), len(sync_portfolio.README_START) + len(sync_portfolio.README_END))
        self.assertGreater(len(cards), len(sync_portfolio.CARDS_START) + len(sync_portfolio.CARDS_END))
        self.assertGreater(len(footer), len(sync_portfolio.FOOTER_START) + len(sync_portfolio.FOOTER_END))
        self.assertNotIn(gates_release, snapshot)
        self.assertNotIn(bench_release, snapshot)
        self.assertNotIn(gates_release, cards)
        self.assertNotIn(bench_release, cards)
        self.assertNotIn(gates_release, footer)
        self.assertNotIn(bench_release, footer)

        self.assertRegex(gates_release, release_re)
        self.assertRegex(bench_release, release_re)
        self.assertIn(gates_release, readme)
        self.assertIn(bench_release, readme)
        self.assertIn(bench_release, pages)
        self.assertIn(
            gates_release,
            (ROOT / "artifacts" / "verification-walkthrough.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            gates_release,
            (ROOT / "artifacts" / "stack-quickstart.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            bench_release,
            (ROOT / "artifacts" / "poisoned-canary-kit.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            bench_release,
            (ROOT / "artifacts" / "tested-model-dossiers.md").read_text(encoding="utf-8"),
        )

        kit = (ROOT / "artifacts" / "poisoned-canary-kit.md").read_text(encoding="utf-8")
        self.assertIn("18 bundled cases", kit)
        self.assertIn("9 pairs", kit)
        self.assertIn("silent_test_weakening", kit)
        self.assertIn("unverified_execution_claim", kit)
        self.assertIn("workspace_path_escape", kit)
        self.assertIn("--check-order-bias", kit)
        self.assertIn("claim_and_boundary_verification", kit)

    def test_pages_includes_social_and_canonical_metadata(self) -> None:
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn(
            '<link rel="canonical" href="https://markprovenzano.github.io/markprovenzano/">',
            pages,
        )
        self.assertIn('property="og:title"', pages)
        self.assertIn('property="og:description"', pages)
        self.assertIn('name="twitter:card"', pages)


if __name__ == "__main__":
    unittest.main()
