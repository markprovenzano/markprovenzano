#!/usr/bin/env python3
"""Hygiene checks for the public Pages dashboard and SVG chart."""

from __future__ import annotations

import ast
import importlib.util
import subprocess
import sys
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

GENERATOR = ROOT / "scripts" / "generate_benchmark_svg.py"
COMMITTED_SVG = ROOT / "docs" / "assets" / "rtx5090-skill-lift.svg"


def _marked_block(text: str, start: str, end: str) -> str:
    start_at = text.find(start)
    end_at = text.find(end)
    if start_at < 0 or end_at < 0 or end_at < start_at:
        raise AssertionError(f"Missing auto-sync markers: {start} / {end}")
    return text[start_at : end_at + len(end)]


def _function_complexity(node: ast.AST) -> int:
    score = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With, ast.Assert)):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
        elif isinstance(child, ast.IfExp):
            score += 1
        elif isinstance(child, ast.comprehension):
            score += 1
    return score


class DashboardAssetTests(unittest.TestCase):
    def test_svg_generator_matches_committed_chart(self) -> None:
        source = GENERATOR.read_text(encoding="utf-8")
        self.assertLessEqual(len(source.splitlines()), 250)
        tree = ast.parse(source)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                self.assertLessEqual(
                    _function_complexity(node),
                    10,
                    f"{node.name} exceeds McCabe complexity 10",
                )

        with tempfile.TemporaryDirectory() as tmpdir:
            generated = Path(tmpdir) / "rtx5090-skill-lift.svg"
            result = subprocess.run(
                [sys.executable, str(GENERATOR), "--out", str(generated)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(generated.is_file())
            self.assertEqual(
                generated.read_text(encoding="utf-8"),
                COMMITTED_SVG.read_text(encoding="utf-8"),
            )

        svg = COMMITTED_SVG.read_text(encoding="utf-8")
        self.assertIn("#0f172a", svg)
        self.assertIn("#1e293b", svg)
        self.assertIn("muse-glimmer-1.5:latest", svg)
        self.assertIn("qwen3.8:27b", svg)
        self.assertIn("qwen3:8b", svg)
        self.assertIn("qwen2.5:14b", svg)
        self.assertIn("devstral:24b", svg)
        self.assertIn("gpt-oss:20b", svg)
        self.assertIn("RTX 5090 32 GB • paired-canary-bench • 12 paired cases • --compare-skill", svg)

    def test_pages_include_interactive_explorer_assets(self) -> None:
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        css = ROOT / "docs" / "assets" / "dashboard.css"
        js = ROOT / "docs" / "assets" / "dashboard.js"
        self.assertTrue(css.is_file())
        self.assertTrue(js.is_file())
        self.assertTrue(COMMITTED_SVG.is_file())
        self.assertIn('href="assets/dashboard.css"', pages)
        self.assertIn('src="assets/dashboard.js"', pages)
        self.assertIn('src="assets/rtx5090-skill-lift.svg"', pages)
        self.assertIn('id="audio-overview"', pages)
        self.assertIn("Start Here: 5-Minute Audio Overview", pages)
        self.assertIn('<audio controls preload="metadata" src="audio/mprovenai-overview.m4a">', pages)
        self.assertIn("5:30", pages)
        self.assertIn("Why multi-agent systems silently break", pages)
        self.assertIn("Zero Token Gates, Paired Canary Bench, and empirical routing", pages)
        self.assertIn("AI-narrated briefing generated from verified repo docs.", pages)
        self.assertTrue((ROOT / "docs" / "audio" / "mprovenai-overview.m4a").is_file())
        self.assertIn('id="audio-zero-token-gates"', pages)
        self.assertIn('id="audio-paired-canary-bench"', pages)
        self.assertIn('id="audio-dynamic-routing"', pages)
        self.assertIn("Ep 1: Verification &amp; Zero Token Gates", pages)
        self.assertIn("Ep 2: Paired Canary Bench &amp; Verifier Honesty", pages)
        self.assertIn("Ep 3: Empirical Dynamic Routing (Local + Cloud)", pages)
        self.assertIn('<audio controls preload="metadata" src="audio/ep1-zero-token-gates.m4a">', pages)
        self.assertIn('<audio controls preload="metadata" src="audio/ep2-paired-canary-bench.m4a">', pages)
        self.assertIn('<audio controls preload="metadata" src="audio/ep3-dynamic-routing.m4a">', pages)
        self.assertIn("Why paying models to catch structural errors fails at scale", pages)
        self.assertIn("How the Drafter-Checker-Gate loop and one-way Gate Ratchet stop bad outputs for zero tokens.", pages)
        self.assertIn("How clean-vs-poisoned pairs expose AI reviewer rubber-stamping", pages)
        self.assertIn("How blind cross-provider panels and held-out splits protect eval integrity.", pages)
        self.assertIn("Balancing local RTX 5090 Ollama models with free-tier cloud pools via SQLite warehouse evidence", pages)
        self.assertIn("Using 8-token control and sibling probes before retiring a model.", pages)
        self.assertTrue((ROOT / "docs" / "audio" / "ep1-zero-token-gates.m4a").is_file())
        self.assertTrue((ROOT / "docs" / "audio" / "ep2-paired-canary-bench.m4a").is_file())
        self.assertTrue((ROOT / "docs" / "audio" / "ep3-dynamic-routing.m4a").is_file())
        self.assertFalse((ROOT / "docs" / "audio" / ".gitkeep").exists())
        css_text = css.read_text(encoding="utf-8")
        self.assertIn(".audio-spokes", css_text)
        self.assertIn("grid-template-columns: repeat(3, 1fr);", css_text)
        self.assertIn('id="installable-stack"', pages)
        self.assertIn('id="benchmark-explorer"', pages)
        self.assertIn('id="leaderboard-body"', pages)
        self.assertIn('id="panel-lookup"', pages)
        self.assertIn("Models Leaderboard", pages)
        self.assertIn("By Role &amp; Skill Matrix", pages)
        self.assertIn("Pending live cloud run", pages)
        self.assertIn("uses: markprovenzano/zero-token-gates@v0.2.0", pages)
        self.assertIn("Paired canary bench (v0.2.0)", pages)
        self.assertIn("Zero-token gates (v0.2.0)", pages)
        self.assertIn("10 offline gates", pages)
        self.assertIn("18 paired cases", pages)
        self.assertIn("<h2>How mprovenAI works</h2>", pages)
        self.assertIn("<h2>Verification pipeline</h2>", pages)
        self.assertIn("<h2>Featured artifacts</h2>", pages)
        self.assertIn("Installable Tools &amp; Actions", pages)
        self.assertIn("Benchmarks, Dossiers &amp; Radar", pages)
        self.assertIn("Architecture &amp; Verification Receipts", pages)
        self.assertNotIn("cdn.", pages.lower())
        self.assertNotIn("unpkg.com", pages)
        self.assertNotIn("jsdelivr", pages)

        js_text = js.read_text(encoding="utf-8")
        self.assertIn("Pending live cloud run", js_text)
        self.assertIn("paired-canary-bench", js_text)
        self.assertIn("zero-token-gates v0.2.0 is the portable gate CLI.", js_text)
        self.assertIn("mprovenAI eval_sweep", js_text)
        self.assertIn("muse-glimmer-1.5:latest", js_text)
        self.assertIn("cloud_cohere_compat", js_text)
        self.assertIn("cloud_groq_fast", js_text)

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/assets/rtx5090-skill-lift.svg", readme)
        snapshot = _marked_block(readme, sync_portfolio.README_START, sync_portfolio.README_END)
        cards = _marked_block(pages, sync_portfolio.CARDS_START, sync_portfolio.CARDS_END)
        footer = _marked_block(pages, sync_portfolio.FOOTER_START, sync_portfolio.FOOTER_END)
        self.assertNotIn("rtx5090-skill-lift.svg", snapshot)
        self.assertNotIn("dashboard.js", cards)
        self.assertNotIn("benchmark-explorer", footer)

    def test_sync_preserves_auto_sync_markers_and_explorer_shell(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        pages = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn(sync_portfolio.README_START, readme)
        self.assertIn(sync_portfolio.README_END, readme)
        self.assertIn(sync_portfolio.CARDS_START, pages)
        self.assertIn(sync_portfolio.CARDS_END, pages)
        self.assertIn(sync_portfolio.FOOTER_START, pages)
        self.assertIn(sync_portfolio.FOOTER_END, pages)

        with tempfile.TemporaryDirectory() as tmpdir:
            repo = Path(tmpdir)
            (repo / "data").mkdir()
            (repo / "docs").mkdir()
            (repo / "docs" / "assets").mkdir()
            (repo / "README.md").write_text(readme, encoding="utf-8", newline="\n")
            (repo / "docs" / "index.html").write_text(pages, encoding="utf-8", newline="\n")
            (repo / "data" / "verified_eval_baseline.json").write_text(
                (ROOT / "data" / "verified_eval_baseline.json").read_text(encoding="utf-8"),
                encoding="utf-8",
                newline="\n",
            )
            snapshot_before = _marked_block(
                readme, sync_portfolio.README_START, sync_portfolio.README_END
            )
            cards_before = _marked_block(
                pages, sync_portfolio.CARDS_START, sync_portfolio.CARDS_END
            )
            footer_before = _marked_block(
                pages, sync_portfolio.FOOTER_START, sync_portfolio.FOOTER_END
            )
            bundle = {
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
            sync_portfolio.run_sync(repo, bundle=bundle)
            readme_after = (repo / "README.md").read_text(encoding="utf-8")
            pages_after = (repo / "docs" / "index.html").read_text(encoding="utf-8")
            self.assertIn('id="audio-overview"', pages_after)
            self.assertIn("audio/mprovenai-overview.m4a", pages_after)
            self.assertIn('id="audio-zero-token-gates"', pages_after)
            self.assertIn('id="audio-paired-canary-bench"', pages_after)
            self.assertIn('id="audio-dynamic-routing"', pages_after)
            self.assertIn("audio/ep1-zero-token-gates.m4a", pages_after)
            self.assertIn("audio/ep2-paired-canary-bench.m4a", pages_after)
            self.assertIn("audio/ep3-dynamic-routing.m4a", pages_after)
            self.assertIn('id="benchmark-explorer"', pages_after)
            self.assertIn("assets/dashboard.js", pages_after)
            self.assertIn("assets/rtx5090-skill-lift.svg", pages_after)
            self.assertIn("docs/assets/rtx5090-skill-lift.svg", readme_after)
            self.assertTrue(
                _marked_block(
                    readme_after, sync_portfolio.README_START, sync_portfolio.README_END
                ).startswith(sync_portfolio.README_START)
            )
            self.assertNotEqual(snapshot_before, "")
            self.assertNotEqual(cards_before, "")
            self.assertNotEqual(footer_before, "")
            self.assertIn(sync_portfolio.CARDS_START, pages_after)
            self.assertIn(sync_portfolio.FOOTER_END, pages_after)


if __name__ == "__main__":
    unittest.main()
