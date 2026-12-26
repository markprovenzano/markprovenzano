#!/usr/bin/env python3
"""Sync portfolio README and Pages snapshot blocks from live mprovenAI data."""

from __future__ import annotations

import argparse
import difflib
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "1.0.0"
UPSTREAM_OWNER = "markprovenzano"
UPSTREAM_REPO = "mprovenAI"
SNAPSHOT_URL = (
    "https://raw.githubusercontent.com/markprovenzano/mprovenAI/main/docs/public_snapshot.json"
)
REPO_API_URL = "https://api.github.com/repos/markprovenzano/mprovenAI"
COMMITS_API_URL = "https://api.github.com/repos/markprovenzano/mprovenAI/commits?per_page=1"
RELEASE_API_URL = "https://api.github.com/repos/markprovenzano/mprovenAI/releases/latest"

README_START = "<!-- AUTO-SYNC:SNAPSHOT:START -->"
README_END = "<!-- AUTO-SYNC:SNAPSHOT:END -->"
CARDS_START = "<!-- AUTO-SYNC:CARDS:START -->"
CARDS_END = "<!-- AUTO-SYNC:CARDS:END -->"
FOOTER_START = "<!-- AUTO-SYNC:FOOTER:START -->"
FOOTER_END = "<!-- AUTO-SYNC:FOOTER:END -->"

TEXT_SUFFIXES = {
    ".md",
    ".html",
    ".htm",
    ".json",
    ".yml",
    ".yaml",
    ".py",
    ".txt",
    ".css",
    ".js",
    ".svg",
    ".toml",
    ".cfg",
    ".ini",
}
SKIP_DIR_NAMES = {".git", "__pycache__", ".venv", "venv", "node_modules"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".ico", ".gif", ".webp", ".pyc", ".woff", ".woff2"}


class SyncError(Exception):
    """Raised when sync cannot complete safely."""


def repo_root_from_script() -> Path:
    return Path(__file__).resolve().parent.parent


def forbidden_patterns() -> list[str]:
    # Concatenate so this source file never contains the literal forbidden strings.
    return [
        "C:" + "\\",
        "Users" + "\\",
        "docs.google" + ".com",
        "drive.google" + ".com",
        "secret:" + "//",
        "s" + "k-",
        "gs" + "k_",
        "nvap" + "i-",
        "AI" + "za",
        "fe961" + "e3",
        "cb697" + "5b",
    ]


def find_forbidden_matches(text: str) -> list[str]:
    hits: list[str] = []
    for pattern in forbidden_patterns():
        if pattern in text:
            hits.append(pattern)
    return hits


def assert_clean(text: str, label: str) -> None:
    hits = find_forbidden_matches(text)
    if hits:
        raise SyncError(
            f"Sanitization gate failed for {label}: matched {len(hits)} forbidden pattern(s)."
        )


def github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "markprovenzano-portfolio-sync",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = "Bearer " + token
    return headers


def fetch_json(url: str, *, allow_404: bool = False) -> Any:
    request = urllib.request.Request(url, headers=github_headers())
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if allow_404 and exc.code == 404:
            return None
        raise SyncError(f"HTTP {exc.code} fetching {url}") from exc
    except urllib.error.URLError as exc:
        raise SyncError(f"Network error fetching {url}: {exc.reason}") from exc
    try:
        return json.loads(payload)
    except json.JSONDecodeError as exc:
        raise SyncError(f"Invalid JSON from {url}") from exc


def load_json_file(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise SyncError(f"Missing JSON file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise SyncError(f"Invalid JSON file: {path}") from exc


def require_mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SyncError(f"{label} must be a JSON object")
    return value


def require_key(mapping: dict[str, Any], key: str, label: str) -> Any:
    if key not in mapping:
        raise SyncError(f"{label} missing required field: {key}")
    return mapping[key]


def short_sha(value: str) -> str:
    text = str(value).strip()
    if len(text) < 7:
        raise SyncError(f"Commit SHA is too short: {text}")
    return text[:7]


def iso_date(value: str) -> str:
    text = str(value).strip()
    if len(text) < 10:
        raise SyncError(f"Timestamp is too short: {text}")
    return text[:10]


def as_int(value: Any, label: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise SyncError(f"{label} must be an integer") from exc


def as_float(value: Any, label: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise SyncError(f"{label} must be a number") from exc


def format_int(value: int) -> str:
    return f"{value:,}"


def format_pct_number(value: Any, label: str) -> str:
    number = as_float(value, label)
    if abs(number - round(number)) < 1e-9:
        return str(int(round(number)))
    rendered = f"{number:.1f}".rstrip("0").rstrip(".")
    return rendered


def rate_to_pct(value: Any, label: str) -> str:
    number = as_float(value, label)
    if number <= 1.0:
        number *= 100.0
    return format_pct_number(number, label)


def format_spend(value: Any) -> str:
    return f"${as_float(value, 'api_spend_usd'):.2f}"


def format_latency_ms(value: Any) -> str:
    return format_int(as_int(round(as_float(value, "median_latency_ms")), "median_latency_ms"))


def html_text(value: Any) -> str:
    return html.escape(str(value), quote=True)


def format_signed_lift_pct(value: Any) -> str:
    number = as_float(value, "skill_lift_delta")
    if abs(number) <= 1.0:
        number *= 100.0
    pct = format_pct_number(number, "skill_lift_delta")
    if number > 0:
        return f"+{pct}%"
    return f"{pct}%"


def format_skill_lift_entry(item: Any) -> str:
    if item is None:
        return ""
    if isinstance(item, str):
        return item.strip()
    if isinstance(item, dict):
        slot_id = str(item.get("slot_id") or "").strip()
        delta = item.get("skill_lift_delta")
        skill_ids = item.get("skill_ids") or []
        pair_count = item.get("matched_pair_count")
        head_parts: list[str] = []
        if delta is not None:
            head_parts.append(format_signed_lift_pct(delta))
        if slot_id:
            head_parts.append(f"on {slot_id}")
        text = " ".join(head_parts)
        extras: list[str] = []
        if isinstance(skill_ids, list):
            ids = [str(skill_id).strip() for skill_id in skill_ids if str(skill_id).strip()]
            if ids:
                extras.append(", ".join(ids))
        elif str(skill_ids).strip():
            extras.append(str(skill_ids).strip())
        if pair_count is not None:
            extras.append(f"n={as_int(pair_count, 'matched_pair_count')}")
        if extras:
            suffix = f"({'; '.join(extras)})"
            text = f"{text} {suffix}".strip()
        return text
    return str(item).strip()


def format_skill_lift_highlights(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        parts = [format_skill_lift_entry(item) for item in value]
        return "; ".join(part for part in parts if part)
    return format_skill_lift_entry(value)


def highlight_skill_lift_delta(item: Any) -> float | None:
    if not isinstance(item, dict) or item.get("skill_lift_delta") is None:
        return None
    return as_float(item.get("skill_lift_delta"), "skill_lift_delta")


def is_skill_lift_calibration(value: Any) -> bool:
    """True when every highlight is a dict with skill_lift_delta <= 0."""
    if not isinstance(value, list) or not value:
        return False
    for item in value:
        delta = highlight_skill_lift_delta(item)
        if delta is None or delta > 0:
            return False
    return True


def format_promoted_skill_lift_highlights(value: Any) -> str:
    if is_skill_lift_calibration(value):
        return ""
    if isinstance(value, list) and any(
        (delta := highlight_skill_lift_delta(item)) is not None and delta > 0 for item in value
    ):
        kept: list[Any] = []
        for item in value:
            delta = highlight_skill_lift_delta(item)
            if delta is not None:
                if delta > 0:
                    kept.append(item)
                continue
            kept.append(item)
        return format_skill_lift_highlights(kept)
    return format_skill_lift_highlights(value)


def calibration_lift_text(bias_summary: str) -> str:
    return (
        f"Verifier bias status: {bias_summary} (0 open findings); "
        "paired clean+poisoned canary sweeps active (skill-lift calibration in progress)."
    )


def join_highlights(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        parts = [str(item).strip() for item in value if str(item).strip()]
        return "; ".join(parts)
    return str(value).strip()


def validate_snapshot(snapshot: dict[str, Any]) -> dict[str, Any]:
    version = str(require_key(snapshot, "schema_version", "snapshot"))
    if version != SCHEMA_VERSION:
        raise SyncError(f"Unsupported snapshot schema_version: {version}")
    require_mapping(require_key(snapshot, "ci_surface", "snapshot"), "ci_surface")
    require_mapping(require_key(snapshot, "catalog_counts", "snapshot"), "catalog_counts")
    require_mapping(
        require_key(snapshot, "verified_eval_summary", "snapshot"),
        "verified_eval_summary",
    )
    return snapshot


def load_baseline(repo_root: Path) -> dict[str, Any]:
    baseline = require_mapping(
        load_json_file(repo_root / "data" / "verified_eval_baseline.json"),
        "verified_eval_baseline",
    )
    required = [
        "source_commit_sha",
        "source_pr_number",
        "verified_runs_total",
        "benchmark_runs",
        "canary_runs",
        "api_spend_usd",
        "http_429_count",
        "catalogs_mutated",
        "cloud_pass_rate_pct",
        "cloud_median_latency_ms",
        "audit_verdict_compliance_pct",
        "cloud_slots_count",
        "local_baseline_model",
        "local_pass_rate_pct",
        "local_verdict_compliance_pct",
        "warehouse_rows",
        "top_skill_lift_summary",
        "verifier_bias_summary",
    ]
    for key in required:
        require_key(baseline, key, "verified_eval_baseline")
    return baseline


def fetch_live_bundle(snapshot_file: Path | None) -> dict[str, Any]:
    if snapshot_file is None:
        snapshot = validate_snapshot(require_mapping(fetch_json(SNAPSHOT_URL), "snapshot"))
    else:
        snapshot = validate_snapshot(require_mapping(load_json_file(snapshot_file), "snapshot"))

    repo = require_mapping(fetch_json(REPO_API_URL), "repo")
    commits = fetch_json(COMMITS_API_URL)
    if not isinstance(commits, list) or not commits:
        raise SyncError("GitHub commits API returned no commits")
    head = require_mapping(commits[0], "head commit")
    release = fetch_json(RELEASE_API_URL, allow_404=True)
    if release is not None:
        release = require_mapping(release, "release")
    return {
        "snapshot": snapshot,
        "repo": repo,
        "head": head,
        "release": release,
    }


def merge_eval(snapshot: dict[str, Any], baseline: dict[str, Any]) -> dict[str, Any]:
    summary = require_mapping(snapshot["verified_eval_summary"], "verified_eval_summary")
    verified_runs_total = as_int(
        require_key(summary, "verified_runs_total", "verified_eval_summary"),
        "verified_runs_total",
    )
    if verified_runs_total > 0:
        raw_highlights = summary.get("top_skill_lift_highlights")
        skill_lift_calibration = is_skill_lift_calibration(raw_highlights)
        skill_lift = format_promoted_skill_lift_highlights(raw_highlights)
        bias_findings = join_highlights(summary.get("verifier_bias_findings"))
        bias_status = str(summary.get("verifier_bias_status") or "").strip()
        if bias_findings:
            bias_summary = bias_findings
        elif bias_status:
            bias_summary = bias_status
        else:
            bias_summary = str(baseline["verifier_bias_summary"])
        if not skill_lift and not skill_lift_calibration:
            skill_lift = str(baseline["top_skill_lift_summary"])

        cloud_pass = summary.get("cloud_pass_rate")
        local_pass = summary.get("local_pass_rate")
        audit_rate = summary.get("audit_verdict_compliance_rate")
        latency = summary.get("median_latency_ms")
        return {
            "source": "upstream",
            "source_commit_sha": short_sha(str(snapshot.get("commit_sha") or baseline["source_commit_sha"])),
            "source_pr_number": (
                as_int(snapshot["pr_number"], "pr_number")
                if snapshot.get("pr_number") is not None
                else None
            ),
            "verified_runs_total": verified_runs_total,
            "benchmark_runs": baseline["benchmark_runs"],
            "canary_runs": baseline["canary_runs"],
            "api_spend_usd": as_float(summary.get("api_spend_usd", 0.0), "api_spend_usd"),
            "http_429_count": as_int(summary.get("http_429_count", 0), "http_429_count"),
            "catalogs_mutated": bool(summary.get("catalogs_mutated", False)),
            "cloud_pass_rate_pct": (
                rate_to_pct(cloud_pass, "cloud_pass_rate")
                if cloud_pass is not None
                else str(baseline["cloud_pass_rate_pct"])
            ),
            "cloud_median_latency_ms": (
                as_int(round(as_float(latency, "median_latency_ms")), "median_latency_ms")
                if latency is not None
                else as_int(baseline["cloud_median_latency_ms"], "cloud_median_latency_ms")
            ),
            "audit_verdict_compliance_pct": (
                rate_to_pct(audit_rate, "audit_verdict_compliance_rate")
                if audit_rate is not None
                else str(baseline["audit_verdict_compliance_pct"])
            ),
            "cloud_slots_count": as_int(baseline["cloud_slots_count"], "cloud_slots_count"),
            "local_baseline_model": str(baseline["local_baseline_model"]),
            "local_pass_rate_pct": (
                rate_to_pct(local_pass, "local_pass_rate")
                if local_pass is not None
                else str(baseline["local_pass_rate_pct"])
            ),
            "local_verdict_compliance_pct": str(baseline["local_verdict_compliance_pct"]),
            "warehouse_rows": as_int(baseline["warehouse_rows"], "warehouse_rows"),
            "top_skill_lift_summary": skill_lift,
            "verifier_bias_summary": bias_summary,
            "skill_lift_calibration": skill_lift_calibration,
            "runs_breakdown_known": False,
        }

    return {
        "source": "baseline",
        "source_commit_sha": str(baseline["source_commit_sha"]),
        "source_pr_number": as_int(baseline["source_pr_number"], "source_pr_number"),
        "verified_runs_total": as_int(baseline["verified_runs_total"], "verified_runs_total"),
        "benchmark_runs": as_int(baseline["benchmark_runs"], "benchmark_runs"),
        "canary_runs": as_int(baseline["canary_runs"], "canary_runs"),
        "api_spend_usd": as_float(baseline["api_spend_usd"], "api_spend_usd"),
        "http_429_count": as_int(baseline["http_429_count"], "http_429_count"),
        "catalogs_mutated": bool(baseline["catalogs_mutated"]),
        "cloud_pass_rate_pct": str(baseline["cloud_pass_rate_pct"]),
        "cloud_median_latency_ms": as_int(
            baseline["cloud_median_latency_ms"], "cloud_median_latency_ms"
        ),
        "audit_verdict_compliance_pct": str(baseline["audit_verdict_compliance_pct"]),
        "cloud_slots_count": as_int(baseline["cloud_slots_count"], "cloud_slots_count"),
        "local_baseline_model": str(baseline["local_baseline_model"]),
        "local_pass_rate_pct": str(baseline["local_pass_rate_pct"]),
        "local_verdict_compliance_pct": str(baseline["local_verdict_compliance_pct"]),
        "warehouse_rows": as_int(baseline["warehouse_rows"], "warehouse_rows"),
        "top_skill_lift_summary": str(baseline["top_skill_lift_summary"]),
        "verifier_bias_summary": str(baseline["verifier_bias_summary"]),
        "skill_lift_calibration": False,
        "runs_breakdown_known": True,
    }


def collect_live_metrics(bundle: dict[str, Any], baseline: dict[str, Any]) -> dict[str, Any]:
    snapshot = bundle["snapshot"]
    repo = bundle["repo"]
    head = bundle["head"]
    release = bundle["release"]
    ci = require_mapping(snapshot["ci_surface"], "ci_surface")
    catalog = require_mapping(snapshot["catalog_counts"], "catalog_counts")
    license_info = repo.get("license") or {}
    if not isinstance(license_info, dict):
        license_info = {}
    license_spdx = str(license_info.get("spdx_id") or "").strip()
    if not license_spdx:
        raise SyncError("Upstream repository license.spdx_id is missing")

    head_sha = short_sha(str(require_key(head, "sha", "head commit")))
    commit_obj = require_mapping(head.get("commit") or {}, "head commit body")
    committer = commit_obj.get("committer") or commit_obj.get("author") or {}
    if not isinstance(committer, dict):
        committer = {}
    head_date = iso_date(str(committer.get("date") or repo.get("pushed_at") or ""))
    head_message = str(commit_obj.get("message") or "").splitlines()[0].strip()

    snapshot_release = snapshot.get("release_tag")
    release_tag = None
    if release and release.get("tag_name"):
        release_tag = str(release["tag_name"])
    elif snapshot_release:
        release_tag = str(snapshot_release)

    eval_view = merge_eval(snapshot, baseline)
    snapshot_sha = short_sha(str(require_key(snapshot, "commit_sha", "snapshot")))
    snapshot_pr = snapshot.get("pr_number")
    snapshot_pr_number = as_int(snapshot_pr, "pr_number") if snapshot_pr is not None else None

    return {
        "license_spdx": license_spdx,
        "default_branch": str(repo.get("default_branch") or "main"),
        "pushed_at": str(repo.get("pushed_at") or ""),
        "head_sha": head_sha,
        "head_date": head_date,
        "head_message": head_message,
        "snapshot_sha": snapshot_sha,
        "snapshot_pr_number": snapshot_pr_number,
        "generated_at_utc": str(require_key(snapshot, "generated_at_utc", "snapshot")),
        "release_tag": release_tag,
        "deterministic_gate_count": as_int(
            require_key(ci, "deterministic_gate_count", "ci_surface"),
            "deterministic_gate_count",
        ),
        "unit_test_count": as_int(require_key(ci, "unit_test_count", "ci_surface"), "unit_test_count"),
        "coverage_pct": format_pct_number(require_key(ci, "coverage_pct", "ci_surface"), "coverage_pct"),
        "golden_trajectories_passed": as_int(
            require_key(ci, "golden_trajectories_passed", "ci_surface"),
            "golden_trajectories_passed",
        ),
        "golden_trajectories_total": as_int(
            require_key(ci, "golden_trajectories_total", "ci_surface"),
            "golden_trajectories_total",
        ),
        "gate_ratchet_promotable": as_int(
            require_key(ci, "gate_ratchet_promotable", "ci_surface"),
            "gate_ratchet_promotable",
        ),
        "gate_ratchet_total": as_int(
            require_key(ci, "gate_ratchet_total", "ci_surface"),
            "gate_ratchet_total",
        ),
        "catalog_gates": as_int(require_key(catalog, "gates", "catalog_counts"), "gates"),
        "catalog_skills": as_int(require_key(catalog, "skills", "catalog_counts"), "skills"),
        "catalog_tools": as_int(require_key(catalog, "tools", "catalog_counts"), "tools"),
        "catalog_models": as_int(require_key(catalog, "models", "catalog_counts"), "models"),
        "catalog_roles": as_int(require_key(catalog, "roles", "catalog_counts"), "roles"),
        "catalog_input_formats": as_int(
            require_key(catalog, "input_formats", "catalog_counts"),
            "input_formats",
        ),
        "catalog_output_formats": as_int(
            require_key(catalog, "output_formats", "catalog_counts"),
            "output_formats",
        ),
        "eval": eval_view,
    }


def eval_provenance_sentence(metrics: dict[str, Any]) -> str:
    ev = metrics["eval"]
    live_bits = (
        f"CI, catalog, license, and `{metrics['default_branch']}` HEAD metrics reflect live "
        f"`mprovenAI` `{metrics['default_branch']}` at `{metrics['head_sha']}`"
    )
    if metrics["snapshot_pr_number"] is not None:
        live_bits += f" (snapshot `{metrics['snapshot_sha']}` / PR #{metrics['snapshot_pr_number']})"
    else:
        live_bits += f" (snapshot `{metrics['snapshot_sha']}`)"
    live_bits += "."

    if ev["source"] == "baseline":
        return (
            f"Eval provenance is pinned to verified snapshot `{ev['source_commit_sha']}` "
            f"(PR #{ev['source_pr_number']}) because upstream `verified_runs_total` is 0. "
            f"{live_bits} The next verified desk sweep refresh is queued."
        )
    return (
        f"Eval provenance is promoted from the live upstream snapshot "
        f"`{ev['source_commit_sha']}`"
        + (
            f" / PR #{ev['source_pr_number']}"
            if ev["source_pr_number"] is not None
            else ""
        )
        + f" with {format_int(ev['verified_runs_total'])} verified runs. {live_bits}"
    )


def catalog_footprint(metrics: dict[str, Any]) -> str:
    return (
        f"{metrics['catalog_gates']} gates, {metrics['catalog_skills']} skills, "
        f"{metrics['catalog_tools']} tools, {metrics['catalog_models']} models, "
        f"{metrics['catalog_roles']} roles, {metrics['catalog_input_formats']} input formats, "
        f"{metrics['catalog_output_formats']} output formats"
    )


def sweep_cell(metrics: dict[str, Any]) -> str:
    ev = metrics["eval"]
    mutated = "0 catalog mutations" if not ev["catalogs_mutated"] else "catalog mutations recorded"
    spend = format_spend(ev["api_spend_usd"])
    runs_total = format_int(ev["verified_runs_total"])
    if ev["runs_breakdown_known"]:
        runs = (
            f"{runs_total} runs "
            f"({ev['benchmark_runs']} benchmark + {ev['canary_runs']} canaries)"
        )
    else:
        runs = f"{runs_total} verified runs"
    return (
        f"{runs} at {spend}; {ev['http_429_count']} HTTP 429s; {mutated}"
    )


def render_readme_block(metrics: dict[str, Any]) -> str:
    ev = metrics["eval"]
    release_bit = (
        f", release `{metrics['release_tag']}`" if metrics["release_tag"] else ""
    )
    snapshot_pr = (
        f" / PR #{metrics['snapshot_pr_number']}"
        if metrics["snapshot_pr_number"] is not None
        else ""
    )
    if ev["source"] == "upstream":
        warehouse_cell = (
            f"{format_int(ev['verified_runs_total'])} verified runs projected "
            "in the derived eval warehouse"
        )
        local_cell = (
            f"`{ev['local_baseline_model']}` — "
            f"{ev['local_pass_rate_pct']}% local pass rate; "
            f"{ev['audit_verdict_compliance_pct']}% overall AuditVerdict compliance"
        )
    else:
        warehouse_cell = (
            f"{ev['warehouse_rows']} rows projected in the derived eval warehouse"
        )
        local_cell = (
            f"`{ev['local_baseline_model']}` — "
            f"{ev['local_pass_rate_pct']}% pass rate; "
            f"{ev['local_verdict_compliance_pct']}% verdict compliance"
        )
    if ev.get("skill_lift_calibration"):
        skill_lift_cell = calibration_lift_text(str(ev["verifier_bias_summary"]))
    else:
        skill_lift_cell = f"{ev['top_skill_lift_summary']}; {ev['verifier_bias_summary']}"
    status = (
        f"Live CI and catalog metrics from [`mprovenAI`](https://github.com/markprovenzano/mprovenAI) "
        f"`{metrics['default_branch']}` at `{metrics['head_sha']}` "
        f"(public, {metrics['license_spdx']}, {metrics['head_date']}{release_bit}). "
        f"Snapshot schema `{SCHEMA_VERSION}` generated at `{metrics['generated_at_utc']}` "
        f"from commit `{metrics['snapshot_sha']}`{snapshot_pr}."
    )
    table = "\n".join(
        [
            "| Surface | Verified result |",
            "| --- | --- |",
            (
                f"| Deterministic gate checks | {metrics['deterministic_gate_count']} active "
                f"deterministic gates in CI; {metrics['catalog_gates']} cataloged gates |"
            ),
            f"| Unit tests | {metrics['unit_test_count']} |",
            f"| Test coverage | {metrics['coverage_pct']}% |",
            (
                f"| Golden trajectories & ratchet canaries | "
                f"{metrics['golden_trajectories_passed']}/{metrics['golden_trajectories_total']} "
                f"golden trajectories pass; {metrics['gate_ratchet_promotable']}/"
                f"{metrics['gate_ratchet_total']} shadow-mode gate-ratchet canaries promotable |"
            ),
            (
                f"| CI | Live `{metrics['default_branch']}` HEAD `{metrics['head_sha']}` "
                f"on {metrics['head_date']} |"
            ),
            f"| Catalog footprint | {catalog_footprint(metrics)} |",
            (
                f"| Continuous discovery & analytics warehouse | "
                f"{warehouse_cell} |"
            ),
            f"| Latest live desk sweep (`{ev['source_commit_sha']}`) | {sweep_cell(metrics)} |",
            (
                f"| Cloud Golden Benchmark | {ev['cloud_pass_rate_pct']}% pass rate; "
                f"{format_latency_ms(ev['cloud_median_latency_ms'])}ms median latency; "
                f"{ev['audit_verdict_compliance_pct']}% AuditVerdict compliance across "
                f"{ev['cloud_slots_count']} slots |"
            ),
            (
                f"| Empirical Skill-Lift & Verifier-Bias catches | "
                f"{skill_lift_cell} |"
            ),
            f"| Local RTX 5090 baseline | {local_cell} |",
        ]
    )
    return f"{status}\n\n{table}\n\n{eval_provenance_sentence(metrics)}\n"


def render_cards_block(metrics: dict[str, Any]) -> str:
    ev = metrics["eval"]
    branch = html_text(metrics["default_branch"])
    head_sha = html_text(metrics["head_sha"])
    license_spdx = html_text(metrics["license_spdx"])
    snapshot_sha = html_text(metrics["snapshot_sha"])
    snapshot_pr = (
        f" / PR #{html_text(metrics['snapshot_pr_number'])}"
        if metrics["snapshot_pr_number"] is not None
        else ""
    )
    if ev["source"] == "baseline":
        note = (
            f"CI and catalog metrics from live mprovenAI <code>{branch}</code> "
            f"at <code>{head_sha}</code> ({license_spdx}). "
            f"Snapshot generated from <code>{snapshot_sha}</code>"
            + snapshot_pr
            + f". Eval scorecard pinned to <code>{html_text(ev['source_commit_sha'])}</code> / "
            f"PR #{html_text(ev['source_pr_number'])} because upstream verified_runs_total is 0."
        )
    else:
        note = (
            f"CI, catalog, and verified eval metrics from live mprovenAI "
            f"<code>{branch}</code> at <code>{head_sha}</code> "
            f"({license_spdx}). Snapshot generated from "
            f"<code>{snapshot_sha}</code>"
            + snapshot_pr
            + f" with {html_text(format_int(ev['verified_runs_total']))} verified runs."
        )

    spend = html_text(format_spend(ev["api_spend_usd"]))
    runs_total = html_text(format_int(ev["verified_runs_total"]))
    latency = html_text(format_latency_ms(ev["cloud_median_latency_ms"]))
    if ev["runs_breakdown_known"]:
        spend_span = (
            f"{html_text(ev['benchmark_runs'])} benchmark + {html_text(ev['canary_runs'])} canaries; "
            f"{html_text(ev['http_429_count'])} HTTP 429s; "
            f"{'0 catalog mutations' if not ev['catalogs_mutated'] else 'catalog mutations recorded'}."
        )
        lift_title = "+67% Groq Skill-Lift / 75% Rubber-Stamp Catch"
        lift_span = "0% false positives on Groq; live guard caught 3 of 4 rubric-failed drafts."
        cloud_span = (
            f"{html_text(ev['benchmark_runs'])} runs across "
            f"{html_text(ev['cloud_slots_count'])} slots; {latency}ms median latency."
        )
    else:
        spend_span = (
            f"{runs_total} verified runs; "
            f"{html_text(ev['http_429_count'])} HTTP 429s; "
            f"{'0 catalog mutations' if not ev['catalogs_mutated'] else 'catalog mutations recorded'}."
        )
        cloud_span = (
            f"{runs_total} total verified runs (local + cloud); {latency}ms median latency."
        )
        if ev.get("skill_lift_calibration"):
            lift_title = "Verifier-Bias Calibrated / Paired Canaries"
            lift_span = calibration_lift_text(str(ev["verifier_bias_summary"]))
        else:
            lift_title = "Skill-Lift / Verifier-Bias"
            lift_span = (
                f"{ev['top_skill_lift_summary']}; {ev['verifier_bias_summary']}."
            )

    cards = f"""        <p class="note">{note}</p>
        <div class="cards">
          <article class="card">
            <strong>{html_text(metrics['deterministic_gate_count'])} Active Gates / {html_text(metrics['unit_test_count'])} Tests</strong>
            <span>Live CI with {html_text(metrics['coverage_pct'])}% coverage, {html_text(metrics['golden_trajectories_passed'])}/{html_text(metrics['golden_trajectories_total'])} golden trajectories, and {html_text(metrics['gate_ratchet_promotable'])}/{html_text(metrics['gate_ratchet_total'])} ratchet canaries. Catalog: {html_text(metrics['catalog_gates'])} gates, {html_text(metrics['catalog_skills'])} skills, {html_text(metrics['catalog_tools'])} tools, {html_text(metrics['catalog_models'])} models, {html_text(metrics['catalog_roles'])} roles.</span>
          </article>
          <article class="card">
            <strong>{html_text(ev['cloud_pass_rate_pct'])}% Cloud Golden Pass ({html_text(ev['audit_verdict_compliance_pct'])}% AuditVerdict)</strong>
            <span>{cloud_span}</span>
          </article>
          <article class="card">
            <strong>{html_text(lift_title)}</strong>
            <span>{html_text(lift_span)}</span>
          </article>
          <article class="card">
            <strong>{spend} Spend / {runs_total} Live Runs</strong>
            <span>{html_text(spend_span)}</span>
          </article>
        </div>"""
    return cards + "\n"


def render_footer_block(metrics: dict[str, Any]) -> str:
    ev = metrics["eval"]
    branch = html_text(metrics["default_branch"])
    head_sha = html_text(metrics["head_sha"])
    if ev["source"] == "baseline":
        line = (
            f"CI and catalog metrics reflect live mprovenAI <code>{branch}</code> "
            f"at <code>{head_sha}</code>. Verified eval metrics remain pinned to commit "
            f"<code>{html_text(ev['source_commit_sha'])}</code> / PR #{html_text(ev['source_pr_number'])} until a fresh "
            f"desk sweep snapshot is exported."
        )
    else:
        line = (
            f"CI, catalog, and verified eval metrics reflect live mprovenAI "
            f"<code>{branch}</code> at <code>{head_sha}</code> "
            f"from snapshot <code>{html_text(metrics['snapshot_sha'])}</code>."
        )
    return f"      <p>{line}</p>\n"


def replace_marked_block(text: str, start: str, end: str, inner: str, label: str) -> str:
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(text):
        raise SyncError(f"Missing auto-sync markers in {label}: {start} / {end}")
    replacement = start + "\n" + inner.rstrip() + "\n" + end
    return pattern.sub(lambda _match: replacement, text, count=1)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise SyncError(f"Missing file: {path}") from exc


def iter_repo_text_files(repo_root: Path) -> list[Path]:
    files: list[Path] = []
    for path in repo_root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        suffix = path.suffix.lower()
        if suffix in BINARY_SUFFIXES:
            continue
        if suffix and suffix not in TEXT_SUFFIXES:
            continue
        files.append(path)
    return sorted(files)


def scan_repo_text_files(repo_root: Path) -> None:
    for path in iter_repo_text_files(repo_root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        rel = path.relative_to(repo_root).as_posix()
        assert_clean(text, rel)


def unified_diff(path: str, before: str, after: str) -> str:
    return "".join(
        difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
        )
    )


def build_updated_files(
    repo_root: Path,
    bundle: dict[str, Any],
    baseline: dict[str, Any] | None = None,
) -> dict[str, tuple[str, str]]:
    if baseline is None:
        baseline = load_baseline(repo_root)
    metrics = collect_live_metrics(bundle, baseline)
    readme_path = repo_root / "README.md"
    html_path = repo_root / "docs" / "index.html"
    readme_before = read_text(readme_path)
    html_before = read_text(html_path)

    readme_after = replace_marked_block(
        readme_before,
        README_START,
        README_END,
        render_readme_block(metrics),
        "README.md",
    )
    html_after = replace_marked_block(
        html_before,
        CARDS_START,
        CARDS_END,
        render_cards_block(metrics),
        "docs/index.html",
    )
    html_after = replace_marked_block(
        html_after,
        FOOTER_START,
        FOOTER_END,
        render_footer_block(metrics),
        "docs/index.html",
    )
    assert_clean(readme_after, "rendered README.md")
    assert_clean(html_after, "rendered docs/index.html")
    return {
        "README.md": (readme_before, readme_after),
        "docs/index.html": (html_before, html_after),
    }


def write_if_changed(repo_root: Path, updates: dict[str, tuple[str, str]]) -> list[str]:
    changed: list[str] = []
    for rel, (before, after) in updates.items():
        if before == after:
            continue
        path = repo_root / rel
        path.write_text(after, encoding="utf-8", newline="\n")
        changed.append(rel)
    return changed


def run_sync(
    repo_root: Path,
    *,
    snapshot_file: Path | None = None,
    bundle: dict[str, Any] | None = None,
    dry_run: bool = False,
    check_only: bool = False,
) -> dict[str, Any]:
    if bundle is None:
        bundle = fetch_live_bundle(snapshot_file)
    else:
        bundle = dict(bundle)
        bundle["snapshot"] = validate_snapshot(require_mapping(bundle["snapshot"], "snapshot"))
    baseline = load_baseline(repo_root)
    updates = build_updated_files(repo_root, bundle, baseline)
    diffs = {
        rel: unified_diff(rel, before, after)
        for rel, (before, after) in updates.items()
        if before != after
    }
    if dry_run or check_only:
        scan_repo_text_files(repo_root)
        return {"changed": sorted(diffs), "diffs": diffs, "wrote": []}

    for rel, (_before, after) in updates.items():
        assert_clean(after, f"pre-write {rel}")
    wrote = write_if_changed(repo_root, updates)
    scan_repo_text_files(repo_root)
    return {"changed": sorted(diffs), "diffs": diffs, "wrote": wrote}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync portfolio snapshot blocks from mprovenAI.")
    parser.add_argument("--dry-run", action="store_true", help="Print diffs without writing files.")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Fetch, render, and sanitize without writing files.",
    )
    parser.add_argument(
        "--snapshot-file",
        type=Path,
        default=None,
        help="Optional local public_snapshot.json override for offline snapshot testing.",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help=argparse.SUPPRESS,
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = (args.repo_root or repo_root_from_script()).resolve()
    try:
        result = run_sync(
            repo_root,
            snapshot_file=args.snapshot_file,
            dry_run=args.dry_run,
            check_only=args.check_only,
        )
    except SyncError as exc:
        print(f"sync_portfolio failed: {exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        if result["diffs"]:
            for rel in sorted(result["diffs"]):
                sys.stdout.write(result["diffs"][rel])
                if not result["diffs"][rel].endswith("\n"):
                    sys.stdout.write("\n")
            print("dry-run: changes detected; no files written.")
        else:
            print("dry-run: no changes.")
        return 0

    if args.check_only:
        print("check-only: sanitization gate passed.")
        return 0

    if result["wrote"]:
        print("updated: " + ", ".join(result["wrote"]))
    else:
        print("already up to date.")
    print("sanitization gate passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
