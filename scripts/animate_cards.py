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

    # Concentric portal rings radiating out of the GitHub Octocat laptop screen (956, 262)
    portal_rings = []
    for i in range(4):
        begin = i * 1.1
        portal_rings.append(
            f'<circle cx="956" cy="262" r="28" fill="none" stroke="url(#portalStroke)" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="30;210" dur="4.4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.58;0.18;0" keyTimes="0;0.15;0.65;1" dur="4.4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-width" values="3.2;0.8" dur="4.4s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Subtle warp streak lines expanding outward from the portal center (956, 262)
    warp_rays = []
    for angle in range(0, 360, 30):
        warp_rays.append(
            f'<g transform="translate(956,262) rotate({angle})">'
            f'<line x1="44" y1="0" x2="72" y2="0" stroke="#9ad6a6" stroke-width="1.3" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="x1" values="42;175" dur="3.6s" begin="{(angle % 120) / 40.0:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="58;235" dur="3.6s" begin="{(angle % 120) / 40.0:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.42;0" keyTimes="0;0.3;1" dur="3.6s" begin="{(angle % 120) / 40.0:.2f}s" repeatCount="indefinite"/>'
            f'</line></g>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Akshay Kumar Modi — Code. Create. Keep Growing.">
  <defs>
    <clipPath id="heroClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="18"/>
    </clipPath>
    <clipPath id="portalRevealClip">
      <circle cx="956" cy="262" r="1450">
        <animate attributeName="r" values="55;1450" keyTimes="0;1" dur="1.7s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      </circle>
    </clipPath>
    <clipPath id="laptopPortalMask">
      <rect x="745" y="138" width="420" height="240" rx="14"/>
    </clipPath>
    <linearGradient id="portalStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#b8e8c0"/>
      <stop offset="50%" stop-color="#6fc485"/>
      <stop offset="100%" stop-color="#d8c37e"/>
    </linearGradient>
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
      <stop offset="0%" stop-color="#d8f0dc" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="#6fc485" stop-opacity="0.1"/>
      <stop offset="100%" stop-color="#8cc697" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="underlineClip">
      <rect x="116" y="198" width="424" height="5"/>
    </clipPath>
  </defs>

  <g clip-path="url(#heroClip)">
    <!-- Dark backdrop visible during the opening portal zoom reveal -->
    <rect x="0" y="0" width="{w}" height="{h}" fill="#0c110f"/>

    <!-- Portal zoom entrance + subtle continuous depth breathing -->
    <g clip-path="url(#portalRevealClip)">
      <g transform="translate(800, 224)">
        <g>
          <animateTransform attributeName="transform" type="scale"
            values="1.18;1.00;1.00;1.032;1.00"
            keyTimes="0;0.14;0.22;0.62;1"
            dur="12s" repeatCount="indefinite"
            calcMode="spline" keySplines="0.16 1 0.3 1;0 0 1 1;0.42 0 0.58 1;0.42 0 0.58 1"/>
          <image href="{uri}" x="-800" y="-224" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
        </g>
      </g>

      <!-- Subtle warm ambient desk light breathing -->
      <ellipse cx="980" cy="180" rx="420" ry="260" fill="url(#lampBreath)">
        <animate attributeName="opacity" values="0.35;0.9;0.35" dur="5.8s" repeatCount="indefinite"/>
      </ellipse>

      <!-- Soft breathing portal halo + concentric tunnel rings on Octocat laptop -->
      <circle cx="956" cy="262" r="78" fill="url(#octoGlow)">
        <animate attributeName="r" values="62;92;62" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.35;0.95;0.35" dur="4.2s" repeatCount="indefinite"/>
      </circle>
      <g clip-path="url(#laptopPortalMask)">
        {"".join(portal_rings)}
        {"".join(warp_rays)}
      </g>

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
    </g>

    <!-- Expanding glowing portal iris edge during opening reveal -->
    <circle cx="956" cy="262" r="55" fill="none" stroke="#9ad6a6" stroke-width="5" opacity="0.85">
      <animate attributeName="r" values="55;1450" dur="1.7s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      <animate attributeName="opacity" values="0.85;0.45;0" keyTimes="0;0.55;1" dur="1.7s" fill="freeze"/>
      <animate attributeName="stroke-width" values="7;2;0" dur="1.7s" fill="freeze"/>
    </circle>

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
    delay = 0.70

    # Expanding concentric portal aperture rings behind avatar ring
    avatar_portal = []
    for i in range(3):
        avatar_portal.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#85cc94" stroke-width="2.2" opacity="0">'
            f'<animate attributeName="r" values="{r};{r + 62}" dur="4.2s" begin="{i * 1.4:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.42;0" keyTimes="0;0.2;1" dur="4.2s" begin="{i * 1.4:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Akshay Kumar Modi Profile Card">
  <defs>
    <clipPath id="profClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="24"/>
    </clipPath>
    <clipPath id="profPortalReveal">
      <circle cx="{cx}" cy="{cy}" r="0">
        <animate attributeName="r" values="0;960" dur="1.15s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      </circle>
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

  <g clip-path="url(#profClip)" opacity="0">
    <animate attributeName="opacity" values="0;1" dur="0.45s" begin="{delay}s" fill="freeze"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="#0d1210"/>
    <g clip-path="url(#profPortalReveal)">
      <g transform="translate({cx}, {cy})">
        <g>
          <animateTransform attributeName="transform" type="scale" values="1.16;1.00" dur="1.15s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
          <image href="{uri}" x="-{cx}" y="-{cy}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
        </g>
      </g>

      <!-- Expanding concentric portal zoom rings around portrait -->
      {"".join(avatar_portal)}

      <!-- Subtle rotating sage light ring around portrait -->
      <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ringSpin)" stroke-width="4.2">
        <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="9s" repeatCount="indefinite"/>
      </circle>

      <!-- Gentle pulse around </> avatar badge -->
      <circle cx="388" cy="304" r="32" fill="none" stroke="#8ad198" stroke-width="2" opacity="0">
        <animate attributeName="r" values="30;41;41" dur="3.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.7;0;0" dur="3.4s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- Portal reveal opening edge -->
    <circle cx="{cx}" cy="{cy}" r="60" fill="none" stroke="#9ad6a6" stroke-width="4.5" opacity="0">
      <animate attributeName="r" values="60;960" dur="1.15s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      <animate attributeName="opacity" values="0;0.85;0" keyTimes="0;0.15;1" dur="1.15s" begin="{delay}s" fill="freeze"/>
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
    delay = 0.95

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

    # Layered portal zoom rings radiating from the </> desktop monitor center (915, 246)
    mon_rings = []
    for i in range(4):
        mon_rings.append(
            f'<g transform="translate(915, 246)">'
            f'<rect x="-78" y="-44" width="156" height="88" rx="14" fill="none" stroke="#8ed19b" stroke-width="2" opacity="0">'
            f'<animateTransform attributeName="transform" type="scale" values="0.45;2.25" dur="4.2s" begin="{i * 1.05:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.42;0.14;0" keyTimes="0;0.18;0.68;1" dur="4.2s" begin="{i * 1.05:.2f}s" repeatCount="indefinite"/>'
            f'</rect></g>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Hi, I'm Akshay Kumar Modi — About Me">
  <defs>
    <clipPath id="introClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="24"/>
    </clipPath>
    <clipPath id="introPortalReveal">
      <circle cx="915" cy="246" r="0">
        <animate attributeName="r" values="0;1320" dur="1.25s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      </circle>
    </clipPath>
    <clipPath id="monitorPortalMask">
      <rect x="752" y="128" width="330" height="236" rx="10"/>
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

  <g clip-path="url(#introClip)" opacity="0">
    <animate attributeName="opacity" values="0;1" dur="0.45s" begin="{delay}s" fill="freeze"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="#0d1210"/>
    <g clip-path="url(#introPortalReveal)">
      <g transform="translate(620, 500)">
        <g>
          <animateTransform attributeName="transform" type="scale" values="1.12;1.00" dur="1.25s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
          <image href="{uri}" x="-620" y="-500" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>
        </g>
      </g>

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

      <!-- Continuous portal zoom tunnel inside the </> desktop monitor -->
      <g clip-path="url(#monitorPortalMask)">
        {"".join(mon_rings)}
      </g>

      <!-- Gentle drifting mountain mist & particles -->
      {mist_svg}
      {"".join(mote_svg)}

      <!-- Quote card top border glint -->
      <g clip-path="url(#qTopClip)">
        <rect x="700" y="682" width="120" height="2.4" fill="url(#qBeam)">
          <animate attributeName="x" values="680;1200" dur="4.6s" repeatCount="indefinite"/>
        </rect>
      </g>
    </g>

    <!-- Portal reveal opening edge -->
    <circle cx="915" cy="246" r="65" fill="none" stroke="#9ad6a6" stroke-width="5" opacity="0">
      <animate attributeName="r" values="65;1320" dur="1.25s" begin="{delay}s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      <animate attributeName="opacity" values="0;0.82;0.3;0" keyTimes="0;0.14;0.55;1" dur="1.25s" begin="{delay}s" fill="freeze"/>
    </circle>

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
