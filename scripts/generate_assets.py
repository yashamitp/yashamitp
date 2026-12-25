#!/usr/bin/env python3
"""Generate dark and light editorial SVGs (hero & stack) for yashamitp's GitHub profile."""

from pathlib import Path
from xml.sax.saxutils import escape

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

THEMES = {
    "dark": {
        "bg": "#09090b",
        "surface": "#111114",
        "surface_subtle": "#16161a",
        "pill_bg": "#18181b",
        "border": "#27272a",
        "border_subtle": "#1f1f23",
        "text": "#f4f4f5",
        "text_secondary": "#a1a1aa",
        "text_muted": "#71717a",
        "signal": "#10b981",
        "signal_bg": "rgba(16, 185, 129, 0.10)",
        "signal_border": "rgba(16, 185, 129, 0.30)",
        "amber": "#f59e0b",
        "amber_bg": "rgba(245, 158, 11, 0.10)",
        "amber_border": "rgba(245, 158, 11, 0.30)",
        "dot": "rgba(255, 255, 255, 0.055)",
        "glow": "#10b981",
        "glow_opacity": "0.14",
    },
    "light": {
        "bg": "#fafafa",
        "surface": "#ffffff",
        "surface_subtle": "#f4f4f5",
        "pill_bg": "#f4f4f5",
        "border": "#e4e4e7",
        "border_subtle": "#ededf0",
        "text": "#09090b",
        "text_secondary": "#52525b",
        "text_muted": "#71717a",
        "signal": "#059669",
        "signal_bg": "rgba(5, 150, 105, 0.09)",
        "signal_border": "rgba(5, 150, 105, 0.28)",
        "amber": "#d97706",
        "amber_bg": "rgba(217, 119, 6, 0.09)",
        "amber_border": "rgba(217, 119, 6, 0.28)",
        "dot": "rgba(9, 9, 11, 0.06)",
        "glow": "#10b981",
        "glow_opacity": "0.09",
    },
}

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"


def render_hero(theme_name: str) -> str:
    t = THEMES[theme_name]
    layers = [
        ("01", "Interface Layer", "React · TypeScript · Tailwind", "HANDS-ON", False),
        ("02", "API & Data Layer", "Node · Express · MongoDB", "HANDS-ON", False),
        ("03", "Systems & IT Ops", "Linux · Windows · WHMCS", "CURRENT", False),
        ("04", "Cloud & DevOps", "Docker · Shell · CI/CD", "LEARNING", True),
    ]

    layer_rows = []
    start_y = 66
    row_h = 41
    for i, (idx, title, subtitle, badge, is_amber) in enumerate(layers):
        y = start_y + i * row_h
        accent = t["amber"] if is_amber else t["signal"]
        badge_bg = t["amber_bg"] if is_amber else t["signal_bg"]
        badge_border = t["amber_border"] if is_amber else t["signal_border"]
        divider = (
            f'<line x1="546" y1="{y}" x2="846" y2="{y}" stroke="{t["border_subtle"]}" stroke-width="1"/>'
            if i > 0
            else ""
        )
        layer_rows.append(
            f"""
    {divider}
    <rect x="546" y="{y + 7}" width="2.5" height="27" rx="1.25" fill="{accent}" opacity="0.85"/>
    <text x="560" y="{y + 18}" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="10">{idx}</text>
    <text x="580" y="{y + 18}" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="12" font-weight="600">{escape(title)}</text>
    <text x="580" y="{y + 32}" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5">{escape(subtitle)}</text>
    <rect x="774" y="{y + 11}" width="60" height="19" rx="4" fill="{badge_bg}" stroke="{badge_border}" stroke-width="1"/>
    <text x="804" y="{y + 23.5}" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="8.5" font-weight="600" letter-spacing="0.4">{badge}</text>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="264" viewBox="0 0 880 264" fill="none" role="img" aria-label="Yash Prajapati — Full-Stack Developer &amp; Systems Engineer">
  <defs>
    <pattern id="dots-{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{t["dot"]}"/>
    </pattern>
    <radialGradient id="glow-{theme_name}" cx="78%" cy="18%" r="55%">
      <stop offset="0%" stop-color="{t["glow"]}" stop-opacity="{t["glow_opacity"]}"/>
      <stop offset="100%" stop-color="{t["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clip-hero-{theme_name}">
      <rect x="0.5" y="0.5" width="879" height="263" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip-hero-{theme_name})">
    <rect x="0.5" y="0.5" width="879" height="263" rx="14" fill="{t["bg"]}"/>
    <rect x="0.5" y="0.5" width="879" height="263" fill="url(#dots-{theme_name})"/>
    <rect x="0.5" y="0.5" width="879" height="263" fill="url(#glow-{theme_name})"/>

    <!-- Top status pill -->
    <rect x="34" y="32" width="246" height="25" rx="12.5" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <circle cx="49" cy="44.5" r="3.5" fill="{t["signal"]}">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.6s" repeatCount="indefinite"/>
    </circle>
    <text x="60" y="48" fill="{t["text_secondary"]}" font-family="{FONT_MONO}" font-size="10" letter-spacing="0.8">MUMBAI, INDIA · SYSTEMS &amp; WEB</text>

    <!-- Main Identity -->
    <text x="34" y="110" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="38" font-weight="700" letter-spacing="-1">Yash Prajapati</text>
    <text x="34" y="146" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="17" font-weight="600" letter-spacing="-0.2">Building Web Experiences.</text>
    <text x="34" y="170" fill="{t["text_secondary"]}" font-family="{FONT_SANS}" font-size="17" font-weight="400" letter-spacing="-0.2">Understanding the Systems Behind Them.</text>

    <!-- Bottom divider & metadata -->
    <line x1="34" y1="198" x2="520" y2="198" stroke="{t["border"]}" stroke-width="1"/>
    <text x="34" y="222" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11">
      <tspan fill="{t["signal"]}">&#9670;</tspan>
      <tspan dx="6" fill="{t["text_secondary"]}">System Admin @ IdeaStack Solutions</tspan>
      <tspan dx="8" fill="{t["text_muted"]}">·</tspan>
      <tspan dx="8" fill="{t["text_muted"]}">Full-Stack &amp; Cloud</tspan>
    </text>

    <!-- Right Topology Panel -->
    <rect x="546" y="32" width="300" height="200" rx="10" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <path d="M 546 42 Q 546 32 556 32 L 836 32 Q 846 32 846 42 L 846 66 L 546 66 Z" fill="{t["surface_subtle"]}"/>
    <line x1="546" y1="66" x2="846" y2="66" stroke="{t["border"]}" stroke-width="1"/>
    <text x="560" y="53" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="9.5" font-weight="600" letter-spacing="1.1">SYSTEM TOPOLOGY</text>
    <text x="834" y="53" text-anchor="end" fill="{t["text_secondary"]}" font-family="{FONT_MONO}" font-size="9.5">4 layers</text>
    {"".join(layer_rows)}
  </g>

  <rect x="0.5" y="0.5" width="879" height="263" rx="14" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def render_pills(items: list[str], x_start: int, y_start: int, max_width: int, t: dict, amber: bool = False) -> str:
    """Lay out monospace pills with automatic wrapping inside a card."""
    elements = []
    x = x_start
    y = y_start
    pill_h = 25
    gap_x = 8
    gap_y = 8

    stroke = t["amber_border"] if amber else t["border"]
    bg = t["amber_bg"] if amber else t["pill_bg"]
    fg = t["text"] if not amber else t["text"]

    for item in items:
        # Monospace 11px is ~6.7px per char + 20px horizontal padding
        w = int(round(len(item) * 6.8 + 20))
        if x != x_start and (x - x_start + w) > max_width:
            x = x_start
            y += pill_h + gap_y
        elements.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{pill_h}" rx="6" fill="{bg}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + 16.5}" text-anchor="middle" fill="{fg}" font-family="{FONT_MONO}" font-size="11">{escape(item)}</text>'
        )
        x += w + gap_x
    return "\n    ".join(elements)


def render_stack(theme_name: str) -> str:
    t = THEMES[theme_name]
    cards = [
        (
            0,
            0,
            "01",
            "FRONTEND & UI",
            "Interfaces & interactive apps",
            ["React.js", "TypeScript", "JavaScript", "Tailwind CSS", "Vite", "Three.js", "GSAP", "HTML5 / CSS3"],
            False,
        ),
        (
            448,
            0,
            "02",
            "BACKEND, DATA & NATIVE",
            "APIs, persistence & desktop",
            ["Node.js", "Express.js", "MongoDB", "Upstash Redis", "REST APIs", "MySQL", "C++20 / Qt 6", "Clerk"],
            False,
        ),
        (
            0,
            138,
            "03",
            "SYSTEMS & INFRASTRUCTURE",
            "Daily IT ops & deployment",
            ["Linux Admin", "Windows Server", "DNS / DHCP", "TCP/IP", "SSH / RDP", "WHMCS", "Git", "Vercel / Render"],
            False,
        ),
        (
            448,
            138,
            "04",
            "ACTIVE FOCUS",
            "Current cloud & DevOps path",
            ["Docker", "Shell Scripting", "Linux Automation", "Cloud Infra", "CI/CD Pipelines", "Networking"],
            True,
        ),
    ]

    card_svgs = []
    for cx, cy, idx, title, note, items, is_amber in cards:
        accent = t["amber"] if is_amber else t["signal"]
        status_badge = ""
        if is_amber:
            status_badge = (
                f'<rect x="{cx + 332}" y="{cy + 18}" width="78" height="20" rx="5" fill="{t["amber_bg"]}" stroke="{t["amber_border"]}" stroke-width="1"/>'
                f'<text x="{cx + 371}" y="{cy + 31}" text-anchor="middle" fill="{t["amber"]}" font-family="{FONT_MONO}" font-size="9" font-weight="600" letter-spacing="0.5">IN PROGRESS</text>'
            )
        pills = render_pills(items, cx + 22, cy + 56, 388, t, amber=is_amber)
        card_svgs.append(
            f"""
  <g>
    <rect x="{cx + 0.5}" y="{cy + 0.5}" width="431" height="123" rx="12" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>
    <text x="{cx + 22}" y="{cy + 30}" fill="{accent}" font-family="{FONT_MONO}" font-size="11" font-weight="600">{idx}</text>
    <text x="{cx + 42}" y="{cy + 30}" fill="{t["text_muted"]}" font-family="{FONT_MONO}" font-size="11">/</text>
    <text x="{cx + 55}" y="{cy + 30}" fill="{t["text"]}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="0.9">{escape(title)}</text>
    <text x="{cx + 22}" y="{cy + 45}" fill="{t["text_muted"]}" font-family="{FONT_SANS}" font-size="11">{escape(note)}</text>
    {status_badge}
    {pills}
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="262" viewBox="0 0 880 262" fill="none" role="img" aria-label="Technical Stack Matrix">
  {"".join(card_svgs)}
</svg>
"""


def main() -> None:
    for theme in ("dark", "light"):
        (ASSETS_DIR / f"hero-{theme}.svg").write_text(render_hero(theme), encoding="utf-8")
        (ASSETS_DIR / f"stack-{theme}.svg").write_text(render_stack(theme), encoding="utf-8")
    print("Generated hero and stack SVGs (dark & light).")


if __name__ == "__main__":
    main()
