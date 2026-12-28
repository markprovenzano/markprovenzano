#!/usr/bin/env python3
"""Generate the deterministic RTX 5090 skill-lift SVG chart."""

from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape


WIDTH = 980
HEIGHT = 548
BAR_MAX = 268
ROW_H = 62
ROW_TOP = 118
MODELS = (
    {"name": "muse-glimmer-1.5:latest", "baseline": 83, "skill": 100, "fp": 0, "lift": 16.67, "note": "+16.67% lift, -701ms"},
    {"name": "qwen3.8:27b", "baseline": 100, "skill": 100, "fp": 0, "lift": 0.0, "note": "0% FP, -301ms"},
    {"name": "qwen3:8b", "baseline": 100, "skill": 100, "fp": 0, "lift": 0.0, "note": "0% FP, helped_avoid_fp=1"},
    {"name": "qwen2.5:14b", "baseline": 100, "skill": 100, "fp": 17, "lift": 0.0, "note": "17% FP, 2,857ms fastest"},
    {"name": "devstral:24b", "baseline": 67, "skill": 83, "fp": None, "lift": 16.66, "note": "+16.66% lift"},
    {"name": "gpt-oss:20b", "baseline": 67, "skill": 83, "fp": 0, "lift": 33.33, "note": "0% FP, +33.33% lift"},
)


def repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def default_output() -> Path:
    return repo_root() / "docs" / "assets" / "rtx5090-skill-lift.svg"


def bar_width(pct: int) -> int:
    return max(2, int(round(BAR_MAX * (pct / 100.0))))


def lift_label(model: dict) -> str:
    lift = float(model["lift"])
    if lift > 0:
        return f"+{lift:.2f}% lift"
    return "0.00% lift"


def fp_label(model: dict) -> str:
    fp = model["fp"]
    if fp is None:
        return "FP n/a"
    return f"{int(fp)}% FP"


def pill_fill(kind: str, model: dict) -> str:
    if kind == "lift" and float(model["lift"]) > 0:
        return "#065f46"
    if kind == "fp" and model["fp"]:
        return "#78350f"
    return "#1e293b"


def pill_ink(kind: str, model: dict) -> str:
    if kind == "lift" and float(model["lift"]) > 0:
        return "#6ee7b7"
    if kind == "fp" and model["fp"]:
        return "#fbbf24"
    return "#cbd5e1"


def svg_header() -> list[str]:
    return [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
            f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
            'aria-labelledby="title desc">'
        ),
        '<title id="title">RTX 5090 paired-canary-bench skill lift</title>',
        (
            '<desc id="desc">Baseline versus skill-assisted defect catch for six '
            "local RTX 5090 models on paired-canary-bench v0.1.1.</desc>"
        ),
        f'<rect width="{WIDTH}" height="{HEIGHT}" rx="18" fill="#0f172a"/>',
        (
            f'<rect x="1" y="1" width="{WIDTH - 2}" height="{HEIGHT - 2}" rx="17" '
            'fill="none" stroke="#1e293b" stroke-width="2"/>'
        ),
        (
            '<text x="28" y="40" fill="#f8fafc" font-family="Segoe UI, Helvetica, Arial, '
            'sans-serif" font-size="22" font-weight="700">RTX 5090 skill-lift chart</text>'
        ),
        (
            '<text x="28" y="64" fill="#94a3b8" font-family="Segoe UI, Helvetica, Arial, '
            'sans-serif" font-size="13">Baseline vs skill-assisted defect catch % · '
            "paired-canary-bench v0.1.1 matrix</text>"
        ),
        '<rect x="28" y="80" width="14" height="10" rx="2" fill="#64748b"/>',
        (
            '<text x="48" y="89" fill="#cbd5e1" font-family="Segoe UI, Helvetica, Arial, '
            'sans-serif" font-size="12">Baseline</text>'
        ),
        '<rect x="118" y="80" width="14" height="10" rx="2" fill="#34d399"/>',
        (
            '<text x="138" y="89" fill="#cbd5e1" font-family="Segoe UI, Helvetica, Arial, '
            'sans-serif" font-size="12">Skill-assisted</text>'
        ),
    ]


def render_bars(model: dict, y: int) -> list[str]:
    base_w = bar_width(int(model["baseline"]))
    skill_w = bar_width(int(model["skill"]))
    return [
        f'<rect x="248" y="{y}" width="{BAR_MAX}" height="12" rx="3" fill="#1e293b"/>',
        f'<rect x="248" y="{y}" width="{base_w}" height="12" rx="3" fill="#64748b"/>',
        (
            f'<text x="{248 + BAR_MAX + 8}" y="{y + 11}" fill="#94a3b8" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="11">'
            f'{int(model["baseline"])}%</text>'
        ),
        f'<rect x="248" y="{y + 18}" width="{BAR_MAX}" height="12" rx="3" fill="#1e293b"/>',
        f'<rect x="248" y="{y + 18}" width="{skill_w}" height="12" rx="3" fill="#34d399"/>',
        (
            f'<text x="{248 + BAR_MAX + 8}" y="{y + 29}" fill="#6ee7b7" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="11">'
            f'{int(model["skill"])}%</text>'
        ),
    ]


def render_pills(model: dict, y: int) -> list[str]:
    lift = lift_label(model)
    fp = fp_label(model)
    note = str(model["note"])
    return [
        (
            f'<rect x="590" y="{y}" width="112" height="22" rx="11" '
            f'fill="{pill_fill("lift", model)}"/>'
        ),
        (
            f'<text x="646" y="{y + 15}" text-anchor="middle" fill="{pill_ink("lift", model)}" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="11" '
            f'font-weight="700">{escape(lift)}</text>'
        ),
        (
            f'<rect x="710" y="{y}" width="78" height="22" rx="11" '
            f'fill="{pill_fill("fp", model)}"/>'
        ),
        (
            f'<text x="749" y="{y + 15}" text-anchor="middle" fill="{pill_ink("fp", model)}" '
            'font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="11" '
            f'font-weight="700">{escape(fp)}</text>'
        ),
        (
            f'<text x="590" y="{y + 40}" fill="#94a3b8" font-family="Segoe UI, Helvetica, '
            f'Arial, sans-serif" font-size="11">{escape(note)}</text>'
        ),
    ]


def render_row(model: dict, index: int) -> list[str]:
    y = ROW_TOP + (index * ROW_H)
    name = escape(str(model["name"]))
    parts = [
        (
            f'<text x="28" y="{y + 20}" fill="#e2e8f0" font-family="Segoe UI, Helvetica, '
            f'Arial, sans-serif" font-size="13" font-weight="700">{name}</text>'
        )
    ]
    parts.extend(render_bars(model, y + 4))
    parts.extend(render_pills(model, y + 6))
    return parts


def svg_footer() -> list[str]:
    footer_y = HEIGHT - 28
    return [
        (
            f'<text x="28" y="{footer_y}" fill="#64748b" font-family="Segoe UI, Helvetica, '
            'Arial, sans-serif" font-size="12">RTX 5090 32 GB • paired-canary-bench • '
            "12 paired cases • --compare-skill</text>"
        ),
        "</svg>",
        "",
    ]


def build_svg() -> str:
    lines = svg_header()
    for index, model in enumerate(MODELS):
        lines.extend(render_row(model, index))
    lines.extend(svg_footer())
    return "\n".join(lines)


def write_svg(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_svg(), encoding="utf-8", newline="\n")
    return path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate the RTX 5090 skill-lift SVG.")
    parser.add_argument("--out", type=Path, default=None, help="Optional output SVG path.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    target = args.out if args.out is not None else default_output()
    write_svg(target)
    print(f"wrote {target.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
