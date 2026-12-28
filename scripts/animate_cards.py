#!/usr/bin/env python3
"""Wrap the composed photographic PNG cards in lightweight animated SVGs (GitHub-safe SMIL)."""

from __future__ import annotations

import base64
import io
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def png_to_jpeg_data_uri(path: Path, quality: int = 90) -> str:
    """Convert RGBA card PNG to RGB JPEG over GitHub dark bg (#0d1117 / #0b0f0e) for crisp small SVGs."""
    im = Image.open(path).convert("RGBA")
    # Flatten against near-transparent dark charcoal matching rounded corner border edge
    bg = Image.new("RGBA", im.size, (13, 18, 16, 255))
    comp = Image.alpha_composite(bg, im).convert("RGB")
    buf = io.BytesIO()
    comp.save(buf, format="JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_hero_animated() -> None:
    w, h = 1600, 448
    uri = png_to_jpeg_data_uri(ASSETS / "hero-banner.png", quality=90)

    # Gentle drifting ambient dust/firefly motes around the dark forest workspace
    motes = [
        (82, 340, 2.8, 9.0, 0.0, "#8cc697"),
        (190, 390, 2.2, 11.5, 1.8, "#a6d9ae"),
        (520, 360, 2.5, 10.2, 3.2, "#7ec48d"),
        (1060, 210, 2.4, 8.6, 0.9, "#d8c37e"),
        (1140, 170, 3.0, 10.5, 2.6, "#8cc697"),
        (1230, 260, 2.0, 9.4, 4.1, "#c9dbca"),
        (1295, 195, 2.3, 12.0, 1.4, "#9ed4a6"),
        (690, 120, 2.0, 11.0, 3.7, "#a6d9ae"),
    ]
    mote_svg = []
    for cx, cy, r, dur, delay, col in motes:
        mote_svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" opacity="0">'
            f'<animate attributeName="cy" values="{cy};{cy - 68};{cy - 120}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.55;0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Subtle sequential pulse indicator on the 5 right-rail tech icons
    rail_pulses = []
    for i in range(5):
        iy = 103 + i * 62
        rail_pulses.append(
            f'<circle cx="1399" cy="{iy}" r="22" fill="none" stroke="#84c992" stroke-width="1.5" opacity="0">'
            f'<animate attributeName="opacity" values="0;0.42;0;0" keyTimes="0;0.14;0.34;1" dur="6s" begin="{i * 1.2:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="r" values="17;26;29;29" keyTimes="0;0.2;0.34;1" dur="6s" begin="{i * 1.2:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Akshay Kumar Modi — Code. Create. Keep Growing.">
  <defs>
    <clipPath id="heroClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="18"/>
    </clipPath>
    <linearGradient id="topBeam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#b4e2bc" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="glintSweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#b8e5be" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="lampBreath" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#f2d58a" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f2d58a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="octoGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#d8f0dc" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#8cc697" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="underlineClip">
      <rect x="116" y="198" width="424" height="5"/>
    </clipPath>
  </defs>

  <g clip-path="url(#heroClip)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Subtle warm ambient desk light breathing -->
    <ellipse cx="980" cy="180" rx="420" ry="260" fill="url(#lampBreath)">
      <animate attributeName="opacity" values="0.35;0.9;0.35" dur="5.8s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Soft breathing halo behind GitHub Octocat laptop logo -->
    <circle cx="956" cy="262" r="68" fill="url(#octoGlow)">
      <animate attributeName="r" values="58;76;58" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.3;0.85;0.3" dur="4.2s" repeatCount="indefinite"/>
    </circle>

    <!-- Sweeping sage light glint along script underline -->
    <g clip-path="url(#underlineClip)">
      <rect x="0" y="199" width="140" height="3" fill="url(#glintSweep)">
        <animate attributeName="x" values="20;560" dur="3.8s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Softly blinking terminal cursor next to subtitle </> -->
    <rect x="572" y="281" width="2.6" height="20" rx="1" fill="#8fd09c">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.48;0.52;1" dur="1.15s" repeatCount="indefinite"/>
    </rect>

    <!-- Subtle drifting bokeh / dust motes -->
    {"".join(mote_svg)}

    <!-- Sequential tech rail icon pulse -->
    {"".join(rail_pulses)}

    <!-- Smooth traveling border glint across top edge -->
    <rect x="-260" y="0" width="260" height="2.6" fill="url(#topBeam)">
      <animate attributeName="x" values="-260;{w + 40}" dur="5.4s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Crisp rounded border -->
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="none" stroke="#283930" stroke-width="2"/>
</svg>
'''
    (ASSETS / "hero-banner.svg").write_text(svg, encoding="utf-8")
    print("Wrote", ASSETS / "hero-banner.svg", f"({len(svg) // 1024} KB)")


def build_profile_animated() -> None:
    w, h = 560, 1000
    uri = png_to_jpeg_data_uri(ASSETS / "profile-card.png", quality=92)
    cx, cy, r = 280, 196, 163

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Akshay Kumar Modi Profile Card">
  <defs>
    <clipPath id="profClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="24"/>
    </clipPath>
    <linearGradient id="ringSpin" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#a6dbb0" stop-opacity="0.95"/>
      <stop offset="30%" stop-color="#5da972" stop-opacity="0.15"/>
      <stop offset="70%" stop-color="#5da972" stop-opacity="0"/>
      <stop offset="100%" stop-color="#8cc697" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="pTopBeam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a9dcb2" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#profClip)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Subtle rotating sage light ring around portrait -->
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ringSpin)" stroke-width="4.2">
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="9s" repeatCount="indefinite"/>
    </circle>

    <!-- Gentle pulse around </> avatar badge -->
    <circle cx="388" cy="304" r="32" fill="none" stroke="#8ad198" stroke-width="2" opacity="0">
      <animate attributeName="r" values="30;41;41" dur="3.4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0;0" dur="3.4s" repeatCount="indefinite"/>
    </circle>

    <!-- Traveling top border glint -->
    <rect x="-180" y="0" width="180" height="3" fill="url(#pTopBeam)">
      <animate attributeName="x" values="-180;{w + 40}" dur="6.2s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24" fill="none" stroke="#283930" stroke-width="2"/>
</svg>
'''
    (ASSETS / "profile-card.svg").write_text(svg, encoding="utf-8")
    print("Wrote", ASSETS / "profile-card.svg", f"({len(svg) // 1024} KB)")


def build_intro_animated() -> None:
    w, h = 1240, 1000
    uri = png_to_jpeg_data_uri(ASSETS / "intro-about-card.png", quality=90)

    # Gentle misty dust particles rising above the Himalayan mountain range
    motes = [
        (160, 880, 2.5, 10.0, 0.0),
        (360, 910, 2.2, 11.4, 2.1),
        (560, 870, 2.8, 9.6, 4.0),
        (740, 920, 2.1, 12.2, 1.3),
        (960, 860, 2.4, 10.8, 3.2),
        (1120, 900, 2.0, 11.8, 5.0),
    ]
    mote_svg = []
    for cx, cy, r, dur, delay in motes:
        mote_svg.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#a8d8b0" opacity="0">'
            f'<animate attributeName="cy" values="{cy};{cy - 90};{cy - 150}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.45;0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Soft horizontal mist drift layers over the mountains
    mist_svg = '''
    <ellipse cx="320" cy="870" rx="340" ry="70" fill="#7eb88c" opacity="0.06">
      <animate attributeName="cx" values="280;420;280" dur="14s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.03;0.08;0.03" dur="14s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse cx="900" cy="840" rx="320" ry="62" fill="#8cc697" opacity="0.05">
      <animate attributeName="cx" values="940;780;940" dur="16s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.02;0.07;0.02" dur="16s" repeatCount="indefinite"/>
    </ellipse>'''

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Hi, I'm Akshay Kumar Modi — About Me">
  <defs>
    <clipPath id="introClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="24"/>
    </clipPath>
    <radialGradient id="deskLampGlow" cx="50%" cy="22%" r="60%">
      <stop offset="0%" stop-color="#f7da92" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#e8be6c" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="iTopBeam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#b4e2bc" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="qBeam" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a5d9ae" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="qTopClip">
      <rect x="816" y="681" width="360" height="4"/>
    </clipPath>
  </defs>

  <g clip-path="url(#introClip)">
    <image href="{uri}" x="0" y="0" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>

    <!-- Warm breathing desk lamp glow cone -->
    <ellipse cx="1060" cy="145" rx="280" ry="220" fill="url(#deskLampGlow)">
      <animate attributeName="opacity" values="0.35;0.9;0.35" dur="4.8s" repeatCount="indefinite"/>
    </ellipse>

    <!-- Subtle blinking sage dot next to README.md (live status feel) -->
    <circle cx="{w - 56}" cy="49" r="6" fill="#6fd189">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{w - 56}" cy="49" r="6" fill="none" stroke="#85de9d" stroke-width="1.8" opacity="0">
      <animate attributeName="r" values="6;15;15" dur="2.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0;0" dur="2.2s" repeatCount="indefinite"/>
    </circle>

    <!-- Subtle pulse on </> monitor screen icon -->
    <circle cx="915" cy="246" r="36" fill="none" stroke="#a6dbb0" stroke-width="1.6" opacity="0">
      <animate attributeName="r" values="24;48;48" dur="3.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.38;0;0" dur="3.8s" repeatCount="indefinite"/>
    </circle>

    <!-- Gentle drifting mountain mist & particles -->
    {mist_svg}
    {"".join(mote_svg)}

    <!-- Quote card top border glint -->
    <g clip-path="url(#qTopClip)">
      <rect x="700" y="682" width="120" height="2.4" fill="url(#qBeam)">
        <animate attributeName="x" values="680;1200" dur="4.6s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Smooth traveling border glint across top edge -->
    <rect x="-260" y="0" width="260" height="3" fill="url(#iTopBeam)">
      <animate attributeName="x" values="-260;{w + 40}" dur="5.8s" begin="0.8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="24" fill="none" stroke="#283930" stroke-width="2"/>
</svg>
'''
    (ASSETS / "intro-about-card.svg").write_text(svg, encoding="utf-8")
    print("Wrote", ASSETS / "intro-about-card.svg", f"({len(svg) // 1024} KB)")


def main() -> None:
    build_hero_animated()
    build_profile_animated()
    build_intro_animated()


if __name__ == "__main__":
    main()
