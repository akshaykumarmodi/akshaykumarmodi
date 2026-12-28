#!/usr/bin/env python3
"""Generate warm movie-streaming-style GitHub Profile README SVGs (CSS-in-SVG animations, no JS)."""

from __future__ import annotations

import base64
import html
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

OUT = Path(__file__).resolve().parent.parent
ASSETS = OUT / "assets"
PORTRAIT_SRC = Path("/Users/akshaykumarmodi/.gemini/antigravity/brain/44762a5e-42aa-4ab1-a170-9f7b5e81d802/scratch/akshay-portrait.webp")

BG = "#0c0a09"
AMBER = "#ffb03a"
TEAL = "#0f7c6c"
ORANGE = "#d9642c"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def build_portrait_b64() -> tuple[str, int]:
    """Composite Akshay's high-res real portrait cutout onto a warm dark studio backdrop (no blue ring!)."""
    w, h = 640, 480
    # Warm black -> subtle warm amber/teal cinematic rim backdrop
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(0, 1, w)[None, :]
    r = np.full((h, w), 14.0)
    g = np.full((h, w), 11.0)
    b = np.full((h, w), 10.0)
    # Soft warm amber rim glow upper-right
    glow_a = np.exp(-((x - 0.72) ** 2 / 0.14 + (y - 0.34) ** 2 / 0.22))
    r += glow_a * 68
    g += glow_a * 36
    b += glow_a * 12
    # Subtle deep teal fill lower-left
    glow_t = np.exp(-((x - 0.24) ** 2 / 0.16 + (y - 0.76) ** 2 / 0.24))
    r += glow_t * 8
    g += glow_t * 36
    b += glow_t * 32
    bg_arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    canvas = Image.fromarray(bg_arr, "RGB").convert("RGBA")

    portrait = Image.open(PORTRAIT_SRC).convert("RGBA")
    # Scale comfortably so head, glasses & shoulders frame cleanly on right
    target_h = int(h * 0.96)
    target_w = int(portrait.width * (target_h / portrait.height))
    portrait = portrait.resize((target_w, target_h), Image.Resampling.LANCZOS)
    # Gentle warm cinematic grade matching #0c0a09 + #ffb03a
    rgb = portrait.convert("RGB")
    rgb = ImageEnhance.Contrast(rgb).enhance(1.06)
    rgb = ImageEnhance.Color(rgb).enhance(1.03)
    rgb_arr = np.array(rgb, dtype=np.float32)
    rgb_arr[:, :, 0] = np.clip(rgb_arr[:, :, 0] * 1.03, 0, 255)
    rgb_arr[:, :, 2] = np.clip(rgb_arr[:, :, 2] * 0.94, 0, 255)
    graded = Image.fromarray(rgb_arr.astype(np.uint8), "RGB").convert("RGBA")
    graded.putalpha(portrait.split()[3])

    px = int((w - target_w) * 0.56)
    py = h - target_h + 14
    canvas.alpha_composite(graded, (px, py))

    out_rgb = canvas.convert("RGB")
    buf = io.BytesIO()
    out_rgb.save(buf, format="JPEG", quality=86, optimize=True, progressive=True)
    raw = buf.getvalue()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii"), len(raw)


def build_hero_banner() -> None:
    uri, raw_bytes = build_portrait_b64()
    w, h = 1200, 440
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="An Akshay Original — Akshay Modi">
<style>
  .z {{ transform-box: fill-box; transform-origin: center; }}
  .ken {{ animation: ken 12s ease-in-out infinite alternate; }}
  @keyframes ken {{
    from {{ transform: scale(1.0); }}
    to   {{ transform: scale(1.13); }}
  }}
  .up {{ animation: up 0.95s cubic-bezier(.16,1,.3,1) both; }}
  .up2 {{ animation: up 0.95s 0.14s cubic-bezier(.16,1,.3,1) both; }}
  .up3 {{ animation: up 0.95s 0.28s cubic-bezier(.16,1,.3,1) both; }}
  .up4 {{ animation: up 0.95s 0.42s cubic-bezier(.16,1,.3,1) both; }}
  @keyframes up {{
    from {{ opacity: 0; transform: translateY(22px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
  }}
  .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
  @keyframes pulse {{
    0%, 100% {{ opacity: 0.72; }}
    50%      {{ opacity: 1; }}
  }}
  .sheen {{ animation: sheen 6.5s ease-in-out infinite; }}
  @keyframes sheen {{
    0%   {{ transform: translateX(-320px); opacity: 0; }}
    18%  {{ opacity: 0.9; }}
    82%  {{ opacity: 0.9; }}
    100% {{ transform: translateX(1260px); opacity: 0; }}
  }}
</style>
<defs>
  <linearGradient id="fadeLeft" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BG}"/>
    <stop offset="32%" stop-color="{BG}" stop-opacity="0.96"/>
    <stop offset="68%" stop-color="{BG}" stop-opacity="0.22"/>
    <stop offset="100%" stop-color="{BG}" stop-opacity="0.06"/>
  </linearGradient>
  <linearGradient id="fadeBot" x1="0" y1="0" x2="0" y2="1">
    <stop offset="62%" stop-color="{BG}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{BG}"/>
  </linearGradient>
  <linearGradient id="topBar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{AMBER}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{AMBER}" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="{ORANGE}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="heroFrame">
    <rect width="{w}" height="{h}" rx="16"/>
  </clipPath>
  <clipPath id="photoClip">
    <rect x="540" y="0" width="660" height="{h}"/>
  </clipPath>
</defs>

<g clip-path="url(#heroFrame)">
  <rect width="{w}" height="{h}" fill="{BG}"/>

  <!-- Right-side portrait with slow Ken Burns zoom -->
  <g clip-path="url(#photoClip)">
    <image class="z ken" href="{uri}" x="560" y="0" width="640" height="{h}" preserveAspectRatio="xMidYMin slice"/>
  </g>

  <!-- Dark cinematic fade overlays -->
  <rect x="520" y="0" width="680" height="{h}" fill="url(#fadeLeft)"/>
  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#fadeBot)"/>

  <!-- Subtle top amber shimmer line -->
  <rect class="sheen" x="0" y="0" width="280" height="3" fill="url(#topBar)"/>

  <!-- Left cinematic typography -->
  <g class="up">
    <circle class="pulse" cx="56" cy="96" r="4.5" fill="{AMBER}"/>
    <text x="72" y="102" font-size="16" font-weight="700" fill="{AMBER}" letter-spacing="4.8">AN AKSHAY ORIGINAL</text>
  </g>

  <g class="up2">
    <text x="48" y="196" font-size="82" font-weight="900" fill="#ffffff" letter-spacing="-1.5">Akshay Modi</text>
  </g>

  <g class="up3">
    <text x="52" y="248" font-size="23" font-weight="500" fill="#efe7df">First-year student at NST-RU. Coder, learner, dreamer.</text>
    <text x="52" y="286" font-size="18.5" font-weight="400" fill="#b9aea4">Now streaming: Season 1, learning DSA, AI/ML and System Design</text>
  </g>

  <g class="up4">
    <rect x="52" y="324" width="222" height="52" rx="8" fill="#ffffff"/>
    <text x="82" y="357" font-size="19" font-weight="700" fill="{BG}">&#9654;&#160;&#160;Watch projects</text>

    <rect x="290" y="324" width="142" height="52" rx="8" fill="#2c2622" stroke="#4a4039" stroke-width="1.2"/>
    <text x="328" y="357" font-size="19" font-weight="700" fill="#ffffff">&#9432;&#160;&#160;About</text>

    <rect x="448" y="335" width="88" height="30" rx="5" fill="#181412" stroke="{TEAL}" stroke-width="1.2"/>
    <text x="492" y="355" text-anchor="middle" font-size="13" font-weight="700" fill="#63c7b6" letter-spacing="1.2">SEASON 1</text>
  </g>
</g>
<rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="none" stroke="#2c2520" stroke-width="1.5"/>
</svg>
'''
    path = ASSETS / "hero-banner.svg"
    path.write_text(svg, encoding="utf-8")
    print(f"Wrote {path.name:28s} {len(svg)/1024:6.1f} KB (photo={raw_bytes/1024:.1f} KB)")


def build_section_header(filename: str, title: str, badge: str) -> None:
    w, h = 1200, 56
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="{esc(title)}">
<style>
  .dot {{ animation: dot 2.8s ease-in-out infinite; }}
  @keyframes dot {{ 0%, 100% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
</style>
<rect width="{w}" height="{h}" fill="{BG}"/>
<rect x="2" y="14" width="5" height="28" rx="2.5" fill="{AMBER}"/>
<text x="20" y="38" font-size="28" font-weight="800" fill="#ffffff">{esc(title)}</text>
<circle class="dot" cx="{w - 148}" cy="29" r="3.5" fill="{AMBER}"/>
<text x="{w - 134}" y="34" font-size="13" font-weight="700" fill="#b9aea4" letter-spacing="1.4">{esc(badge)}</text>
</svg>
'''
    path = ASSETS / filename
    path.write_text(svg, encoding="utf-8")
    print(f"Wrote {path.name:28s} {len(svg)/1024:6.1f} KB")


def build_poster(
    filename: str,
    title: str,
    line1: str,
    line2: str,
    tag: str,
    c1: str,
    c2: str,
    accent: str,
    delay: float,
    cycle: float,
    episode_label: str,
) -> None:
    """Separate clickable repository poster SVG that zooms in turn via CSS keyframes."""
    w, h = 400, 226
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="{esc(title)} — {esc(line1)}">
<style>
  .poster {{
    transform-box: fill-box;
    transform-origin: center;
    animation: zoomTurn {cycle:.1f}s {delay:.1f}s ease-in-out infinite;
  }}
  @keyframes zoomTurn {{
    0%, 18%, 100% {{ transform: scale(1); }}
    6%, 12%      {{ transform: scale(1.06); }}
  }}
  .ring {{
    animation: ringGlow {cycle:.1f}s {delay:.1f}s ease-in-out infinite;
  }}
  @keyframes ringGlow {{
    0%, 18%, 100% {{ opacity: 0.25; }}
    6%, 12%      {{ opacity: 0.95; }}
  }}
</style>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{c1}"/>
    <stop offset="100%" stop-color="{c2}"/>
  </linearGradient>
  <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{BG}" stop-opacity="0.06"/>
    <stop offset="55%" stop-color="{BG}" stop-opacity="0.28"/>
    <stop offset="100%" stop-color="{BG}" stop-opacity="0.88"/>
  </linearGradient>
  <clipPath id="pc"><rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="12"/></clipPath>
</defs>

<rect width="{w}" height="{h}" fill="{BG}"/>
<g class="poster">
  <g clip-path="url(#pc)">
    <rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="url(#bg)"/>
    <!-- Subtle diagonal film grain lines -->
    <circle cx="340" cy="40" r="110" fill="{accent}" fill-opacity="0.16"/>
    <circle cx="70" cy="180" r="90" fill="#000000" fill-opacity="0.24"/>
    <rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="url(#shade)"/>

    <!-- Top genre pill & play badge -->
    <rect x="26" y="28" width="{max(64, len(tag) * 7.6 + 22):.0f}" height="24" rx="5" fill="#0c0a09" fill-opacity="0.65" stroke="{accent}" stroke-opacity="0.65" stroke-width="1"/>
    <text x="37" y="44" font-size="10.5" font-weight="700" fill="{accent}" letter-spacing="1.1">{esc(tag.upper())}</text>

    <circle cx="{w - 44}" cy="40" r="14" fill="#0c0a09" fill-opacity="0.58" stroke="#ffffff" stroke-opacity="0.45" stroke-width="1.2"/>
    <polygon points="{w - 48},34 {w - 48},46 {w - 37},40" fill="{AMBER}"/>

    <!-- Episode, Title & Two-Line Description -->
    <text x="26" y="122" font-size="10.5" font-weight="700" fill="{AMBER}" letter-spacing="1.6">{esc(episode_label)}</text>
    <text x="26" y="152" font-size="26" font-weight="800" fill="#ffffff">{esc(title)}</text>
    <text x="26" y="177" font-size="13.5" font-weight="500" fill="#f3ebe2">{esc(line1)}</text>
    <text x="26" y="197" font-size="12" font-weight="600" fill="{accent}">{esc(line2)}</text>
  </g>
  <rect class="ring" x="10.75" y="10.75" width="{w - 21.5}" height="{h - 21.5}" rx="12" fill="none" stroke="{accent}" stroke-width="2"/>
</g>
</svg>
'''
    path = ASSETS / filename
    path.write_text(svg, encoding="utf-8")
    print(f"Wrote {path.name:28s} {len(svg)/1024:6.1f} KB")


def build_continue_learning() -> None:
    w, h = 1200, 148
    # Strictly warm palette: teal, amber, ochre, deep teal, burnt orange (NO purple, NO blue!)
    cards = [
        ("C++", "Systems & DSA", "#0e5950", 0.34),
        ("Python", "AI/ML & APIs", "#8a6118", 0.56),
        ("JavaScript", "Web Logic", "#8f6f12", 0.66),
        ("React", "Frontend UI", "#126e63", 0.62),
        ("Git", "Version Control", "#a9432a", 0.78),
    ]
    cw, gap = 276, 18
    stride = cw + gap  # 294
    cycle_dist = stride * len(cards)  # 1470

    items = []
    # Repeat 3x for seamless infinite horizontal loop
    for rep in range(3):
        for i, (name, sub, color, prog) in enumerate(cards):
            x = rep * cycle_dist + i * stride
            pw = int(cw * prog)
            items.append(f'''
  <g transform="translate({x}, 10)">
    <rect x="0" y="0" width="{cw}" height="106" rx="10" fill="{color}"/>
    <rect x="0" y="0" width="{cw}" height="106" rx="10" fill="url(#cardShade)"/>
    <text x="20" y="48" font-size="29" font-weight="800" fill="#ffffff">{esc(name)}</text>
    <text x="20" y="72" font-size="13.5" font-weight="500" fill="#f3ebe2" fill-opacity="0.88">{esc(sub)}</text>
    <text x="{cw - 20}" y="94" text-anchor="end" font-size="11" font-weight="700" fill="{AMBER}">{int(prog * 100)}%</text>
    <rect x="0" y="114" width="{cw}" height="5" rx="2.5" fill="#3a332e"/>
    <rect x="0" y="114" width="{pw}" height="5" rx="2.5" fill="{AMBER}"/>
  </g>''')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="Continue learning: C++, Python, JavaScript, React, Git">
<style>
  .marquee {{
    animation: scrollRow 22s linear infinite;
  }}
  @keyframes scrollRow {{
    from {{ transform: translateX(0); }}
    to   {{ transform: translateX(-{cycle_dist}px); }}
  }}
</style>
<defs>
  <linearGradient id="cardShade" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffffff" stop-opacity="0.10"/>
    <stop offset="100%" stop-color="#0c0a09" stop-opacity="0.48"/>
  </linearGradient>
  <linearGradient id="edgeL" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BG}"/>
    <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="edgeR" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{BG}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{BG}"/>
  </linearGradient>
</defs>
<rect width="{w}" height="{h}" fill="{BG}"/>
<g class="marquee">
  {"".join(items)}
</g>
<rect x="0" y="0" width="44" height="{h}" fill="url(#edgeL)"/>
<rect x="{w - 44}" y="0" width="44" height="{h}" fill="url(#edgeR)"/>
</svg>
'''
    path = ASSETS / "continue-learning.svg"
    path.write_text(svg, encoding="utf-8")
    print(f"Wrote {path.name:28s} {len(svg)/1024:6.1f} KB")


def build_contact_bar() -> None:
    """Warm-themed clickable pill button SVGs for Contact links (separate per link)."""
    buttons = [
        ("btn-github.svg", "GitHub", "akshaykumarmodi", "#0f7c6c", "github"),
        ("btn-linkedin.svg", "LinkedIn", "Verified profile", "#d9642c", "linkedin"),
        ("btn-instagram.svg", "Instagram", "Coming soon", "#8a6118", "instagram"),
        ("btn-youtube.svg", "YouTube", "Coming soon", "#a9432a", "youtube"),
    ]
    w, h = 282, 68
    for fname, label, sub, accent, kind in buttons:
        if kind == "github":
            glyph = f'<circle cx="34" cy="34" r="14" fill="none" stroke="{accent}" stroke-width="2"/><path d="M27 38c0-4 2-7 7-7s7 3 7 7" fill="none" stroke="#fff" stroke-width="2"/><circle cx="31" cy="30" r="1.4" fill="#fff"/><circle cx="37" cy="30" r="1.4" fill="#fff"/>'
        elif kind == "linkedin":
            glyph = f'<rect x="20" y="20" width="28" height="28" rx="6" fill="none" stroke="{accent}" stroke-width="2"/><text x="34" y="40" text-anchor="middle" font-size="14" font-weight="800" fill="#fff">in</text>'
        elif kind == "instagram":
            glyph = f'<rect x="20" y="20" width="28" height="28" rx="8" fill="none" stroke="{accent}" stroke-width="2"/><circle cx="34" cy="34" r="6" fill="none" stroke="#fff" stroke-width="2"/><circle cx="42" cy="26" r="1.6" fill="{AMBER}"/>'
        else:
            glyph = f'<rect x="19" y="23" width="30" height="22" rx="6" fill="none" stroke="{accent}" stroke-width="2"/><polygon points="31,29 31,39 40,34" fill="#fff"/>'

        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img" aria-label="{esc(label)}">
<style>
  .b {{ animation: bglow 5s ease-in-out infinite; }}
  @keyframes bglow {{ 0%, 100% {{ stroke-opacity: 0.45; }} 50% {{ stroke-opacity: 1; }} }}
</style>
<rect width="{w}" height="{h}" fill="{BG}"/>
<rect class="b" x="2" y="2" width="{w - 4}" height="{h - 4}" rx="12" fill="#161210" stroke="{accent}" stroke-width="1.5"/>
{glyph}
<text x="64" y="33" font-size="16.5" font-weight="700" fill="#ffffff">{esc(label)}</text>
<text x="64" y="51" font-size="12" font-weight="500" fill="#b9aea4">{esc(sub)}</text>
<text x="{w - 20}" y="40" text-anchor="end" font-size="16" font-weight="700" fill="{AMBER}">&#8594;</text>
</svg>
'''
        (ASSETS / fname).write_text(svg, encoding="utf-8")
        print(f"Wrote {fname:28s} {len(svg)/1024:6.1f} KB")


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_hero_banner()
    build_section_header("section-repos.svg", "My repositories", "6 TITLES")
    build_section_header("section-learning.svg", "Continue learning", "SEASON 1")
    build_section_header("section-contact.svg", "Credits & contact", "CONNECT")

    posters = [
        ("poster-trustmesh.svg", "TrustMesh", "A trust network against AI slop", "React · FastAPI · SQLite", "Open Source", TEAL, "#072b28", "#4fd1bc", 0.0, "EPISODE 01"),
        ("poster-portfolio.svg", "Portfolio", "Personal developer website", "TypeScript · React · Three.js", "Web App", ORANGE, "#3f1406", AMBER, 2.0, "EPISODE 02"),
        ("poster-ai-tutor.svg", "Student AI Tutor", "AI academic learning assistant", "JavaScript · Express · LLMs", "AI / ML", "#8a6118", "#261a05", AMBER, 4.0, "EPISODE 03"),
        ("poster-nagaraksha.svg", "NAGARAKSHA", "Civic complaint triage prototype", "React · Vite · NLP rules", "Civic Tech", "#9c3228", "#2c0c09", "#f08a66", 6.0, "EPISODE 04"),
        ("poster-spotify.svg", "Spotify Clone", "My first web project", "HTML · CSS", "Origin Story", "#0d5e48", "#07241d", "#5fd1b3", 8.0, "EPISODE 05"),
        ("poster-more.svg", "All Repositories", "Explore public repos on GitHub", "github.com/akshaykumarmodi", "Catalog", "#4a3824", "#15110d", AMBER, 10.0, "FULL SERIES"),
    ]
    for fname, title, l1, l2, tag, c1, c2, acc, delay, ep in posters:
        build_poster(fname, title, l1, l2, tag, c1, c2, acc, delay, 12.0, ep)

    build_continue_learning()
    build_contact_bar()


if __name__ == "__main__":
    main()
