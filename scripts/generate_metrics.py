#!/usr/bin/env python3
"""Fetch live GitHub metrics via GraphQL and generate dark/light telemetry SVGs."""

import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GITHUB_USERNAME", "yashamitp")
ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
  }
}
"""

THEMES = {
    "dark": {
        "surface": "#111114",
        "surface_subtle": "#16161a",
        "border": "#27272a",
        "border_subtle": "#1f1f23",
        "text": "#f4f4f5",
        "text_secondary": "#a1a1aa",
        "text_muted": "#71717a",
        "signal": "#10b981",
        "signal_dim": "rgba(16, 185, 129, 0.22)",
        "bar_empty": "#27272a",
    },
    "light": {
        "surface": "#ffffff",
        "surface_subtle": "#f4f4f5",
        "border": "#e4e4e7",
        "border_subtle": "#ededf0",
        "text": "#09090b",
        "text_secondary": "#52525b",
        "text_muted": "#71717a",
        "signal": "#059669",
        "signal_dim": "rgba(5, 150, 105, 0.20)",
        "bar_empty": "#e4e4e7",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def get_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token.strip()
    out = subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    return out


def fetch_github_data(token: str) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-metrics",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def render_metrics(user: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    repos = user["repositories"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]

    public_repos = repos["totalCount"]
    total_stars = sum(n["stargazerCount"] for n in repos["nodes"])
    total_contributions = cal["totalContributions"]
    total_commits = contrib["totalCommitContributions"]

    # Last 20 weeks of activity
    weeks = cal["weeks"][-20:]
    weekly_counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    max_week = max(weekly_counts) if weekly_counts else 1
    max_week = max(max_week, 1)

    # Language aggregation across public non-fork repos
    lang_sizes: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#71717a"
            lang_sizes[name] = lang_sizes.get(name, 0) + edge["size"]
            lang_colors[name] = color

    total_bytes = sum(lang_sizes.values()) or 1
    sorted_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:6]

    # KPI tiles (left card)
    kpis = [
        ("CONTRIBUTIONS", str(total_contributions)),
        ("COMMITS (1Y)", str(total_commits)),
        ("PUBLIC REPOS", str(public_repos)),
    ]
    kpi_svgs = []
    for idx, (label, val) in enumerate(kpis):
        kx = 22 + idx * 132
        kpi_svgs.append(
            f'<rect x="{kx}" y="48" width="124" height="58" rx="8" fill="{t["surface_subtle"]}" stroke="{t["border_subtle"]}" stroke-width="1"/>'
            f'<text x="{kx + 12}" y="66" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="8.5" letter-spacing="0.5">{label}</text>'
            f'<text x="{kx + 12}" y="94" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="22" font-weight="700">{val}</text>'
        )

    # Activity bars (20 weeks) inside x=22..410 (width=388)
    bars_svg = []
    bar_w = 13
    gap = 6.7
    chart_base_y = 176
    chart_max_h = 38
    for i, cnt in enumerate(weekly_counts):
        bx = 22 + i * (bar_w + gap)
        if cnt == 0:
            bh = 4
            fill = t["bar_empty"]
        else:
            bh = max(7, int(round((cnt / max_week) * chart_max_h)))
            fill = t["signal"] if cnt >= max_week * 0.45 else t["signal_dim"]
        by = chart_base_y - bh
        bars_svg.append(
            f'<rect x="{bx:.1f}" y="{by}" width="{bar_w}" height="{bh}" rx="3" fill="{fill}"/>'
        )

    # Segmented language bar (right card: x=470..858, width=388)
    bar_x = 470.0
    bar_total_w = 388.0
    segments = []
    cur_x = bar_x
    for idx, (name, size) in enumerate(top_langs):
        pct = size / total_bytes
        seg_w = max(3.0, bar_total_w * pct)
        if idx == len(top_langs) - 1:
            seg_w = max(0.0, (bar_x + bar_total_w) - cur_x)
        segments.append(
            f'<rect x="{cur_x:.1f}" y="52" width="{seg_w:.1f}" height="10" fill="{lang_colors[name]}"/>'
        )
        cur_x += seg_w

    # Language legend (2 columns x 3 rows)
    legend_items = []
    for idx, (name, size) in enumerate(top_langs):
        pct = (size / total_bytes) * 100.0
        col = idx % 2
        row = idx // 2
        lx = 470 + col * 200
        ly = 88 + row * 30
        legend_items.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4.5" fill="{lang_colors[name]}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="12" font-weight="500">{escape(name)}</text>'
            f'<text x="{lx + 184}" y="{ly}" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11">{pct:.1f}%</text>'
        )

    synced = datetime.now(timezone.utc).strftime("%b %Y")
    stars_note = f"{total_stars} ★" if total_stars else "Public Source"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="214" viewBox="0 0 880 214" fill="none" role="img" aria-label="GitHub Activity and Language Breakdown for {USERNAME}">
  <defs>
    <clipPath id="lang-bar-{theme_name}">
      <rect x="470" y="52" width="388" height="10" rx="5"/>
    </clipPath>
  </defs>

  <!-- Left Card: GitHub Telemetry -->
  <g>
    <rect x="0.5" y="0.5" width="431" height="213" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="22" y="30" fill="{t["signal"]}" font-family="{FONT_MONO}" font-size="11" font-weight="600">05</text>
    <text x="42" y="30" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11">/</text>
    <text x="55" y="30" fill="{t["text"]}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.9">GITHUB TELEMETRY</text>
    <text x="410" y="30" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="10">{stars_note}</text>

    {"".join(kpi_svgs)}

    <text x="22" y="128" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="0.6">WEEKLY ACTIVITY · LAST 20 WEEKS</text>
    <line x1="22" y1="176" x2="410" y2="176" stroke="{t["border_subtle"]}" stroke-width="1"/>
    {"".join(bars_svg)}
    <text x="22" y="196" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5">20 WEEKS AGO</text>
    <text x="410" y="196" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5">THIS WEEK</text>
  </g>

  <!-- Right Card: Language Distribution -->
  <g>
    <rect x="448.5" y="0.5" width="431" height="213" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="470" y="30" fill="{t["signal"]}" font-family="{FONT_MONO}" font-size="11" font-weight="600">06</text>
    <text x="490" y="30" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11">/</text>
    <text x="503" y="30" fill="{t["text"]}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.9">LANGUAGE MIX</text>
    <text x="858" y="30" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="10">PUBLIC REPOS</text>

    <rect x="470" y="52" width="388" height="10" rx="5" fill="{t["bar_empty"]}"/>
    <g clip-path="url(#lang-bar-{theme_name})">
      {"".join(segments)}
    </g>

    {"".join(legend_items)}

    <line x1="470" y1="176" x2="858" y2="176" stroke="{t["border_subtle"]}" stroke-width="1"/>
    <text x="470" y="196" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5">AUTO-SYNCED VIA GITHUB ACTIONS</text>
    <text x="858" y="196" text-anchor="end" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5">{synced}</text>
  </g>
</svg>
"""


def main() -> None:
    token = get_token()
    user = fetch_github_data(token)
    for theme in ("dark", "light"):
        svg = render_metrics(user, theme)
        (ASSETS_DIR / f"metrics-{theme}.svg").write_text(svg, encoding="utf-8")
    print("Generated live metrics SVGs (dark & light).")


if __name__ == "__main__":
    main()
