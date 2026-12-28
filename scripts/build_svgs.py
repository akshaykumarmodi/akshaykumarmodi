#!/usr/bin/env python3
"""Generate cohesive dark charcoal + forest-green SVG cards for bottom README sections."""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'SF Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def wrap_portal_entrance(inner: str, w: int, h: int, delay: float, dur: float = 0.85, scale_from: float = 0.88) -> str:
    """Wrap SVG body content with a smooth sequential portal zoom-in reveal."""
    cx, cy = w / 2, h / 2
    max_r = int(((w ** 2 + h ** 2) ** 0.5) / 2) + 20
    return f'''<g opacity="0">
    <animate attributeName="opacity" values="0;1" dur="0.35s" begin="{delay:.2f}s" fill="freeze"/>
    <g transform="translate({cx:.0f},{cy:.0f})">
      <g>
        <animateTransform attributeName="transform" type="scale" values="{scale_from:.2f};1.00" dur="{dur:.2f}s" begin="{delay:.2f}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
        <g transform="translate(-{cx:.0f},-{cy:.0f})">
          {inner}
        </g>
      </g>
    </g>
  </g>
  <circle cx="{cx:.0f}" cy="{cy:.0f}" r="18" fill="none" stroke="#9ad6a6" stroke-width="2.6" opacity="0">
    <animate attributeName="r" values="18;{max_r}" dur="{dur + 0.15:.2f}s" begin="{delay:.2f}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
    <animate attributeName="opacity" values="0;0.55;0" keyTimes="0;0.2;1" dur="{dur + 0.15:.2f}s" begin="{delay:.2f}s" fill="freeze"/>
  </circle>'''


def write_svg(name: str, content: str) -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")
    print("Wrote", ASSETS / name)


def build_nav_bar() -> str:
    w, h = 1200, 50
    tabs = [
        ("Overview", 44, True, "home"),
        ("Repositories", 174, False, "repo", "9"),
        ("Projects", 342, False, "grid"),
        ("Tech Stack", 468, False, "layers"),
        ("Currently Learning", 624, False, "spark"),
        ("GitHub Stats", 830, False, "bars"),
        ("Connect", 996, False, "mail"),
    ]

    def icon(kind: str, x: int, color: str) -> str:
        y = 17
        if kind == "home":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"><path d="M2 2.5C2 1.7 2.7 1 3.5 1H12v11.5H3.5C2.7 12.5 2 11.8 2 11V2.5z"/><line x1="2" y1="9.6" x2="12" y2="9.6"/></g>'
        if kind == "repo":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5"><rect x="2" y="1.5" width="11" height="11" rx="2"/><line x1="5" y1="5" x2="10" y2="5"/><line x1="5" y1="8.2" x2="8.5" y2="8.2"/></g>'
        if kind == "grid":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5"><rect x="1" y="1" width="5.2" height="5.2" rx="1"/><rect x="8.2" y="1" width="5.2" height="5.2" rx="1"/><rect x="1" y="8.2" width="5.2" height="5.2" rx="1"/><rect x="8.2" y="8.2" width="5.2" height="5.2" rx="1"/></g>'
        if kind == "layers":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"><polygon points="7,1.2 13,4.4 7,7.6 1,4.4"/><polyline points="1,7.6 7,10.8 13,7.6"/><polyline points="1,10.6 7,13.6 13,10.6"/></g>'
        if kind == "spark":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round"><polygon points="7.5,0.8 2.8,8.2 6.8,8.2 6,13.8 11.2,6.2 7.2,6.2"/></g>'
        if kind == "bars":
            return f'<g transform="translate({x},{y})" fill="{color}"><rect x="1" y="8" width="2.8" height="5.5" rx="0.8"/><rect x="5.5" y="4.5" width="2.8" height="9" rx="0.8"/><rect x="10" y="1.5" width="2.8" height="12" rx="0.8"/></g>'
        return f'<g transform="translate({x},{y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linejoin="round"><rect x="1" y="2.5" width="13" height="9.5" rx="1.6"/><polyline points="1.4,3.2 7.5,7.8 13.6,3.2"/></g>'

    items = []
    for t in tabs:
        label, x, active, kind = t[0], t[1], t[2], t[3]
        badge = t[4] if len(t) > 4 else None
        fg = "#f3f7f4" if active else "#96a89c"
        ic = "#7ec48d" if active else "#718579"
        fw = "600" if active else "500"
        items.append(icon(kind, x, ic))
        items.append(
            f'<text x="{x + 22}" y="29" fill="{fg}" font-size="14" font-weight="{fw}" font-family="{FONT}">{label}</text>'
        )
        if badge:
            bx = x + 22 + len(label) * 8.1
            items.append(
                f'<rect x="{bx:.1f}" y="15" width="22" height="19" rx="9.5" fill="#1b2620" stroke="#2c3e34" stroke-width="1"/>'
                f'<text x="{bx + 11:.1f}" y="28.5" text-anchor="middle" fill="#a8c9af" font-size="11" font-weight="600" font-family="{FONT}">{badge}</text>'
            )
        if active:
            items.append(
                f'<rect x="{x - 10}" y="{h - 3}" width="110" height="3" rx="1.5" fill="#63b579">'
                f'<animate attributeName="opacity" values="0.75;1;0.75" dur="2.8s" repeatCount="indefinite"/></rect>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Profile navigation overview">
  <defs>
    <linearGradient id="navSweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#63b579" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a8deb2" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#63b579" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="navClip">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10"/>
    </clipPath>
  </defs>
  <g clip-path="url(#navClip)">
    {wrap_portal_entrance(f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#101513"/>' + "".join(items) + f'<rect x="-240" y="0" width="240" height="1.8" fill="url(#navSweep)"><animate attributeName="x" values="-240;{w + 40}" dur="7.5s" repeatCount="indefinite"/></rect>', w, h, delay=0.40, dur=0.75, scale_from=0.92)}
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="#233229" stroke-width="1"/>
</svg>
'''


def build_tech_stack() -> str:
    w, h = 1200, 272
    groups = [
        ("LANGUAGES", 30, [
            ("C++", "DSA & Systems"),
            ("Python", "AI / ML & FastAPI"),
            ("JavaScript", "Web & Node.js"),
            ("TypeScript", "React 19 & Full-Stack"),
            ("HTML5 & CSS3", "Responsive UI"),
        ]),
        ("FRAMEWORKS & TOOLS", 422, [
            ("React & Vite", "Frontend Architecture"),
            ("Tailwind CSS", "Design Systems"),
            ("FastAPI & Express", "REST APIs"),
            ("Git & GitHub", "Version Control"),
            ("Docker & Vercel", "Deployment"),
        ]),
        ("CORE CS & AI", 814, [
            ("Data Structures", "Problem Solving"),
            ("Algorithms", "Logical Foundations"),
            ("AI / ML & LLMs", "Open-Weight Models"),
            ("SQLite & Postgres", "Data Persistence"),
            ("System Design", "Clean Architecture"),
        ]),
    ]

    cols_svg = []
    for title, gx, items in groups:
        cols_svg.append(
            f'<text x="{gx}" y="88" fill="#7ec48d" font-size="11.5" font-weight="700" letter-spacing="1.1" font-family="{FONT}">{esc(title)}</text>'
        )
        cols_svg.append(
            f'<line x1="{gx}" y1="97" x2="{gx + 356}" y2="97" stroke="#223129" stroke-width="1"/>'
        )
        # Render as crisp 2-col or stacked pills
        for i, (name, sub) in enumerate(items):
            if i < 4:
                px = gx + (i % 2) * 182
                py = 112 + (i // 2) * 62
                pw = 174
            else:
                px = gx
                py = 112 + 2 * 62
                pw = 356
            delay = (i * 0.65) + (gx / 1200.0 * 1.4)
            cols_svg.append(f'''
  <g transform="translate({px}, {py})">
    <rect x="0" y="0" width="{pw}" height="52" rx="9" fill="#131a16" stroke="#25362d" stroke-width="1.1"/>
    <rect x="0" y="13" width="3" height="26" rx="1.5" fill="#5da972">
      <animate attributeName="fill" values="#4d8f61;#9ad8a7;#4d8f61" dur="4.2s" begin="{delay:.2f}s" repeatCount="indefinite"/>
    </rect>
    <text x="15" y="23" fill="#edf4ef" font-size="13.5" font-weight="600" font-family="{FONT}">{esc(name)}</text>
    <text x="15" y="40" fill="#869b8e" font-size="11" font-family="{FONT}">{esc(sub)}</text>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="My Tech Stack">
  <defs>
    <linearGradient id="tsbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#111714"/>
      <stop offset="100%" stop-color="#0c110f"/>
    </linearGradient>
    <linearGradient id="tsbar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#5da972" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a8deb2" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#5da972" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="tsTopClip">
      <rect x="16" y="0" width="{w - 32}" height="4"/>
    </clipPath>
    <clipPath id="tsBodyClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="14"/>
    </clipPath>
  </defs>
  <g clip-path="url(#tsBodyClip)">
    {wrap_portal_entrance(f'''<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="url(#tsbg)" stroke="#25362d" stroke-width="1.5"/>
  <g clip-path="url(#tsTopClip)">
    <rect x="-260" y="1" width="260" height="2" rx="1" fill="url(#tsbar)">
      <animate attributeName="x" values="-260;{w + 40}" dur="6s" repeatCount="indefinite"/>
    </rect>
  </g>

  <g transform="translate(30, 26)" fill="none" stroke="#7ec48d" stroke-width="1.9" stroke-linejoin="round">
    <polygon points="10,1 19,6 10,11 1,6"/>
    <polyline points="1,10.5 10,15.5 19,10.5"/>
    <polyline points="1,15 10,20 19,15"/>
  </g>
  <text x="62" y="43" fill="#f1f6f2" font-size="22" font-weight="700" font-family="{FONT}">My Tech Stack</text>
  <text x="{w - 30}" y="42" text-anchor="end" fill="#8fa297" font-size="12.5" font-family="{FONT}">Core languages, frameworks &amp; CS foundations</text>
  <line x1="30" y1="58" x2="{w - 30}" y2="58" stroke="#1e2b24" stroke-width="1"/>

  {"".join(cols_svg)}''', w, h, delay=1.55, dur=0.90, scale_from=0.88)}
  </g>
</svg>
'''


def build_project_card(
    filename: str,
    title: str,
    category: str,
    desc_line1: str,
    desc_line2: str,
    tags: list[str],
    meta: str,
    accent: str,
    icon_kind: str,
    delay: float = 1.9,
) -> None:
    w, h = 588, 198

    def icon_svg(kind: str) -> str:
        if kind == "shield":
            return f'<path d="M12 2L4 5.5v5.8c0 5 3.4 9.6 8 10.7 4.6-1.1 8-5.7 8-10.7V5.5L12 2z" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-width="1.7"/><polyline points="8.5,12 11,14.5 15.8,9.4" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        if kind == "brain":
            return f'<circle cx="12" cy="12" r="8.5" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="1.7"/><path d="M8.5 10.2c0-1.5 1.2-2.6 2.8-2.6h1.4c1.6 0 2.8 1.1 2.8 2.6 0 1.4-1 2.2-2.2 2.4V14" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round"/><circle cx="12" cy="16.8" r="0.9" fill="{accent}"/>'
        if kind == "city":
            return f'<rect x="3.5" y="9" width="6.5" height="11.5" rx="1" fill="{accent}" fill-opacity="0.16" stroke="{accent}" stroke-width="1.6"/><rect x="11.5" y="4" width="9" height="16.5" rx="1" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="1.6"/><line x1="14.5" y1="8" x2="17.5" y2="8" stroke="{accent}" stroke-width="1.5"/><line x1="14.5" y1="11.5" x2="17.5" y2="11.5" stroke="{accent}" stroke-width="1.5"/><line x1="14.5" y1="15" x2="17.5" y2="15" stroke="{accent}" stroke-width="1.5"/>'
        return f'<polygon points="12,3 21,8 12,13 3,8" fill="{accent}" fill-opacity="0.18" stroke="{accent}" stroke-width="1.6" stroke-linejoin="round"/><polyline points="3,12.5 12,17.5 21,12.5" fill="none" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><polyline points="3,16.8 12,21.5 21,16.8" fill="none" stroke="{accent}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'

    chips_svg = []
    cx = 26
    for tag in tags:
        tw = max(48, len(tag) * 7.2 + 20)
        chips_svg.append(
            f'<rect x="{cx}" y="128" width="{tw:.0f}" height="24" rx="12" fill="#16201b" stroke="#2c3f35" stroke-width="1"/>'
            f'<text x="{cx + tw / 2:.1f}" y="144" text-anchor="middle" fill="#a8c9af" font-size="11" font-weight="600" font-family="{FONT}">{tag}</text>'
        )
        cx += tw + 8

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="pbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#121815"/>
      <stop offset="100%" stop-color="#0d1210"/>
    </linearGradient>
    <radialGradient id="pglow" cx="92%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="projBodyClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="12"/>
    </clipPath>
  </defs>
  <g clip-path="url(#projBodyClip)">
    {wrap_portal_entrance(f'''<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="url(#pbg)" stroke="#25362d" stroke-width="1.5"/>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="url(#pglow)">
    <animate attributeName="opacity" values="0.5;1;0.5" dur="4.4s" repeatCount="indefinite"/>
  </rect>

  <!-- Icon & Header -->
  <rect x="26" y="24" width="42" height="42" rx="10" fill="#151f1a" stroke="#2a3d33" stroke-width="1.2"/>
  <g transform="translate(35, 33)">{icon_svg(icon_kind)}</g>

  <text x="82" y="42" fill="#f3f7f4" font-size="19" font-weight="700" font-family="{FONT}">{esc(title)}</text>
  <text x="82" y="61" fill="{accent}" font-size="12" font-weight="600" font-family="{FONT}">{esc(category)}</text>

  <!-- Repo Arrow Badge -->
  <rect x="{w - 102}" y="26" width="76" height="28" rx="14" fill="#16211b" stroke="#2e4538" stroke-width="1"/>
  <text x="{w - 64}" y="44" text-anchor="middle" fill="#b7d4be" font-size="11.5" font-weight="600" font-family="{FONT}">View →
    <animateTransform attributeName="transform" type="translate" values="0 0;3 0;0 0" dur="2.6s" repeatCount="indefinite"/>
  </text>

  <!-- Description -->
  <text x="26" y="92" fill="#c7d4cc" font-size="13.5" font-family="{FONT}">{esc(desc_line1)}</text>
  <text x="26" y="112" fill="#9fb2a6" font-size="13.5" font-family="{FONT}">{esc(desc_line2)}</text>

  <!-- Tech Chips -->
  {"".join(chips_svg)}

  <!-- Footer -->
  <line x1="26" y1="164" x2="{w - 26}" y2="164" stroke="#1f2b25" stroke-width="1"/>
  <text x="26" y="182" fill="#7d9487" font-size="11.5" font-family="{MONO}">{esc(meta)}</text>
  <text x="{w - 26}" y="182" text-anchor="end" fill="#6f9e7a" font-size="11.5" font-weight="600" font-family="{FONT}">github.com/akshaykumarmodi</text>''', w, h, delay=delay, dur=0.80, scale_from=0.86)}
  </g>
</svg>
'''
    write_svg(filename, svg)


def build_currently_learning() -> str:
    w, h = 1200, 176
    tracks = [
        ("01", "Data Structures & Algorithms", "Problem solving in C++ & Python", "In progress"),
        ("02", "System Design", "Clean architecture & scalable APIs", "Exploring"),
        ("03", "AI / ML & LLM Engineering", "Open-weight models & agentic workflows", "Building"),
        ("04", "Full-Stack Web Dev", "TypeScript, React 19 & backend internals", "Sharpening"),
    ]
    cards = []
    for i, (num, title, sub, badge) in enumerate(tracks):
        x = 30 + i * 288
        cards.append(f'''
  <g transform="translate({x}, 76)">
    <rect x="0" y="0" width="272" height="76" rx="10" fill="#131a16" stroke="#25362d" stroke-width="1.2"/>
    <text x="16" y="27" fill="#6db57f" font-size="12" font-weight="700" font-family="{MONO}">{num}</text>
    <rect x="190" y="11" width="68" height="20" rx="10" fill="#192820" stroke="#2f4d3b" stroke-width="1">
      <animate attributeName="stroke" values="#2f4d3b;#6fbf82;#2f4d3b" dur="3.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>
    </rect>
    <text x="224" y="24.5" text-anchor="middle" fill="#94ce9f" font-size="10" font-weight="600" font-family="{FONT}">{badge}</text>
    <text x="16" y="48" fill="#f1f6f2" font-size="14" font-weight="600" font-family="{FONT}">{esc(title)}</text>
    <text x="16" y="65" fill="#8fa297" font-size="11.5" font-family="{FONT}">{esc(sub)}</text>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Currently Learning">
  <defs>
    <linearGradient id="clbg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#111714"/>
      <stop offset="100%" stop-color="#0d1210"/>
    </linearGradient>
    <linearGradient id="clBeam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a8deb2" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clClip">
      <rect x="16" y="0" width="{w - 32}" height="4"/>
    </clipPath>
    <clipPath id="clBodyClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="14"/>
    </clipPath>
  </defs>
  <g clip-path="url(#clBodyClip)">
    {wrap_portal_entrance(f'''<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" fill="url(#clbg)" stroke="#25362d" stroke-width="1.5"/>
  <g clip-path="url(#clClip)">
    <rect x="-220" y="1" width="220" height="2" rx="1" fill="url(#clBeam)">
      <animate attributeName="x" values="-220;{w + 40}" dur="5.6s" begin="1.2s" repeatCount="indefinite"/>
    </rect>
  </g>

  <g transform="translate(30, 26)" fill="none" stroke="#d8b96a" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
    <polygon points="10,1 3,11 9.2,11 8,19 16.5,8.5 10.2,8.5" fill="#d8b96a" fill-opacity="0.22">
      <animate attributeName="fill-opacity" values="0.16;0.65;0.16" dur="2.4s" repeatCount="indefinite"/>
    </polygon>
  </g>
  <text x="58" y="42" fill="#f1f6f2" font-size="22" font-weight="700" font-family="{FONT}">Currently Learning</text>
  <text x="{w - 30}" y="41" text-anchor="end" fill="#8fa297" font-size="12.5" font-family="{FONT}">Growing consistently — one concept at a time</text>
  <line x1="30" y1="58" x2="{w - 30}" y2="58" stroke="#1e2b24" stroke-width="1"/>

  {"".join(cards)}''', w, h, delay=2.95, dur=0.90, scale_from=0.88)}
  </g>
</svg>
'''


def main() -> None:
    write_svg("nav-bar.svg", build_nav_bar())
    write_svg("tech-stack.svg", build_tech_stack())
    write_svg("currently-learning.svg", build_currently_learning())
    build_project_card(
        "project-trustmesh.svg",
        "TrustMesh",
        "Open Source · AI Integrity",
        "Decentralized trust network against AI slop with explainable",
        "trust scores, evidence trails & GitHub PR verification.",
        ["Python", "FastAPI", "React 19", "SQLite"],
        "61 commits · Live on Vercel",
        "#7ec48d",
        "shield",
        delay=1.90,
    )
    build_project_card(
        "project-ai-tutor.svg",
        "Student AI Tutor",
        "AI / ML · EdTech",
        "Private academic AI tutor with structured explanations and",
        "Socratic dialogue using Groq, OpenRouter & Hugging Face.",
        ["JavaScript", "Express", "LLMs", "Vanilla JS"],
        "8 commits · Live on Vercel",
        "#8fd0a0",
        "brain",
        delay=2.15,
    )
    build_project_card(
        "project-nagaraksha.svg",
        "NAGARAKSHA",
        "Civic Tech · Hackathon Prototype",
        "Civic complaint triage with semantic deduplication, SLA",
        "escalation alerts & two-party evidence verification.",
        ["JavaScript", "React 18", "Vite", "NLP Rules"],
        "7 commits · Public Repo",
        "#75b886",
        "city",
        delay=2.40,
    )
    build_project_card(
        "project-portfolio.svg",
        "Developer Portfolio",
        "Full-Stack · Interactive Web",
        "Personal portfolio with cinematic scroll intro, WebGL 3D",
        "scenes, smooth Lenis scrolling & protected admin CMS.",
        ["TypeScript", "TanStack", "Three.js", "Tailwind"],
        "90 commits · Live Website",
        "#9fd4aa",
        "layers",
        delay=2.65,
    )


if __name__ == "__main__":
    main()
