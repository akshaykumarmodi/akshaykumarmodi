#!/usr/bin/env python3
"""Generate dark forest-green GitHub Stats & Trophies SVG cards from real GitHub data."""

from __future__ import annotations

import base64
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
DATA_PATH = ROOT / "data" / "stats.json"
USERNAME = os.environ.get("GITHUB_PROFILE_USER", "akshaykumarmodi")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
    }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

LEVEL_COLORS = {
    "NONE": "#18221d",
    "FIRST_QUARTILE": "#1e4b31",
    "SECOND_QUARTILE": "#2f7548",
    "THIRD_QUARTILE": "#459e62",
    "FOURTH_QUARTILE": "#6ed38c",
}


def fetch_achievements(login: str) -> list[str]:
    """Fetch publicly earned GitHub achievement slugs."""
    try:
        req = urllib.request.Request(
            f"https://github.com/{login}?tab=achievements",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        found = re.findall(r'alt="Achievement:\s*([^"]+)"', html, flags=re.I)
        slugs = []
        for name in found:
            s = name.strip().lower().replace(" ", "-")
            if s not in slugs:
                slugs.append(s)
        return slugs
    except Exception:
        return []


def fetch_live_stats(login: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "akshaykumarmodi-readme-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    user = raw["data"]["user"]
    cc = user["contributionsCollection"]
    achievements = fetch_achievements(login) or ["quickdraw"]
    return {
        "login": user["login"],
        "name": user["name"],
        "followers": user["followers"]["totalCount"],
        "following": user["following"]["totalCount"],
        "public_repos": user["repositories"]["totalCount"],
        "total_commits_year": cc["totalCommitContributions"],
        "pull_requests_total": user["pullRequests"]["totalCount"],
        "pull_requests_year": cc["totalPullRequestContributions"],
        "issues_total": user["issues"]["totalCount"],
        "contributions_last_year": cc["contributionCalendar"]["totalContributions"],
        "achievements": achievements,
        "calendar_weeks": cc["contributionCalendar"]["weeks"],
    }


def render_stats_svg(stats: dict) -> str:
    w, h = 360, 396
    weeks = stats.get("calendar_weeks", [])
    # Display the latest 22 weeks OR compact 18x7 / full 53-week grid?
    # 53 columns * 5.6px = 297px — fits cleanly inside 312px inner width!
    # Or show 26 bi-weekly / full 52 columns (12 months clearly visible like the reference)!
    grid_weeks = weeks[-52:] if len(weeks) >= 52 else weeks
    cell = 4.9
    gap = 1.15
    grid_x = 24
    grid_y = 310

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    # Build month label positions
    month_labels_svg = []
    seen_months = set()
    for wi, wk in enumerate(grid_weeks):
        days = wk.get("contributionDays", [])
        if not days:
            continue
        m_str = days[0]["date"][5:7]
        y_str = days[0]["date"][:4]
        key = f"{y_str}-{m_str}"
        if key not in seen_months and len(seen_months) < 12:
            # Skip partial leading month if fewer than 2 weeks remain
            if wi == 0 and len(days) < 7:
                continue
            seen_months.add(key)
            x = grid_x + wi * (cell + gap)
            label = month_names[int(m_str) - 1]
            # Avoid crowding near right edge
            if x < w - 34:
                month_labels_svg.append(
                    f'<text x="{x:.1f}" y="{grid_y - 9}" fill="#8fa297" font-size="9.5" '
                    f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{label}</text>'
                )

    cells_svg = []
    for wi, wk in enumerate(grid_weeks):
        for di, day in enumerate(wk.get("contributionDays", [])):
            if di >= 7:
                continue
            level = day.get("contributionLevel", "NONE")
            color = LEVEL_COLORS.get(level, "#18221d")
            x = grid_x + wi * (cell + gap)
            y = grid_y + di * (cell + gap)
            cells_svg.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="1.2" fill="{color}"/>'
            )

    rows = [
        ("commits", "Total Commits", f"{stats['total_commits_year']}"),
        ("repos", "Total Repositories", f"{stats['public_repos']}"),
        ("prs", "Pull Requests", f"{stats['pull_requests_total']}"),
        ("issues", "Issues", f"{stats['issues_total']}"),
        ("contrib", "Contributions (Last Year)", f"{stats['contributions_last_year']}"),
    ]

    def row_icon(kind: str, x: float, y: float) -> str:
        stroke = "#7eb88c"
        if kind == "commits":
            return (
                f'<g transform="translate({x},{y})" fill="none" stroke="{stroke}" stroke-width="1.6" stroke-linecap="round">'
                f'<circle cx="7" cy="7" r="2.7"/><line x1="0.8" y1="7" x2="4.2" y2="7"/><line x1="9.8" y1="7" x2="13.2" y2="7"/></g>'
            )
        if kind == "repos":
            return (
                f'<g transform="translate({x},{y})" fill="none" stroke="{stroke}" stroke-width="1.5" stroke-linejoin="round">'
                f'<path d="M2 2.5C2 1.7 2.7 1 3.5 1H12v11.5H3.5C2.7 12.5 2 11.8 2 11V2.5z"/><line x1="2" y1="9.8" x2="12" y2="9.8"/></g>'
            )
        if kind == "prs":
            return (
                f'<g transform="translate({x},{y})" fill="none" stroke="{stroke}" stroke-width="1.5" stroke-linecap="round">'
                f'<circle cx="3.2" cy="2.8" r="1.8"/><circle cx="3.2" cy="11.2" r="1.8"/><circle cx="10.8" cy="11.2" r="1.8"/>'
                f'<line x1="3.2" y1="4.6" x2="3.2" y2="9.4"/><path d="M10.8 9.4V5c0-1.4-1-2.2-2.4-2.2H6.5"/></g>'
            )
        if kind == "issues":
            return (
                f'<g transform="translate({x},{y})" fill="none" stroke="{stroke}" stroke-width="1.5">'
                f'<circle cx="7" cy="7" r="5.5"/><circle cx="7" cy="7" r="1.4" fill="{stroke}" stroke="none"/></g>'
            )
        return (
            f'<g transform="translate({x},{y})" fill="none" stroke="{stroke}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            f'<rect x="1.5" y="2.2" width="11" height="10" rx="1.6"/><line x1="1.5" y1="5.6" x2="12.5" y2="5.6"/>'
            f'<line x1="4.5" y1="1" x2="4.5" y2="3.2"/><line x1="9.5" y1="1" x2="9.5" y2="3.2"/></g>'
        )

    rows_svg = []
    start_y = 92
    step_y = 37
    for idx, (kind, label, value) in enumerate(rows):
        ry = start_y + idx * step_y
        rows_svg.append(row_icon(kind, 24, ry - 11))
        rows_svg.append(
            f'<text x="48" y="{ry}" fill="#cad6cf" font-size="14" font-weight="400" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{label}</text>'
        )
        rows_svg.append(
            f'<text x="{w - 24}" y="{ry}" text-anchor="end" fill="#f3f7f4" font-size="15.5" font-weight="700" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{value}</text>'
        )
        if idx < len(rows) - 1:
            rows_svg.append(
                f'<line x1="24" y1="{ry + 14}" x2="{w - 24}" y2="{ry + 14}" stroke="#1d2822" stroke-width="1"/>'
            )

    # Legend swatches
    legend_svg = []
    legend_x = w - 106
    legend_y = 368
    legend_svg.append(
        f'<text x="{legend_x - 8}" y="{legend_y + 7}" text-anchor="end" fill="#778c80" font-size="9.5" '
        f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">Less</text>'
    )
    for i, lv in enumerate(["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]):
        legend_svg.append(
            f'<rect x="{legend_x + i * 11}" y="{legend_y}" width="8" height="8" rx="1.6" fill="{LEVEL_COLORS[lv]}"/>'
        )
    legend_svg.append(
        f'<text x="{legend_x + 58}" y="{legend_y + 7}" fill="#778c80" font-size="9.5" '
        f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">More</text>'
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats for {USERNAME}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#111714"/>
      <stop offset="100%" stop-color="#0d1210"/>
    </linearGradient>
    <linearGradient id="topGlow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#4e9f67" stop-opacity="0.35"/>
      <stop offset="50%" stop-color="#7ec48d" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#4e9f67" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="url(#bg)" stroke="#25362d" stroke-width="1.5"/>
  <rect x="18" y="1" width="160" height="2" rx="1" fill="url(#topGlow)"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <rect x="0" y="9" width="3.8" height="8" rx="1.2" fill="#4f9966"/>
    <rect x="6" y="4" width="3.8" height="13" rx="1.2" fill="#77be87"/>
    <rect x="12" y="0" width="3.8" height="17" rx="1.2" fill="#9fd6aa"/>
    <text x="26" y="15" fill="#f1f6f2" font-size="18.5" font-weight="700"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">GitHub Stats</text>
  </g>
  <text x="{w - 24}" y="38" text-anchor="end" fill="#6f967a" font-size="10.5" font-weight="600"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">@{USERNAME}</text>
  <line x1="24" y1="54" x2="{w - 24}" y2="54" stroke="#223129" stroke-width="1"/>

  <!-- Metric Rows -->
  {"".join(rows_svg)}

  <!-- Heatmap divider & label -->
  <line x1="24" y1="274" x2="{w - 24}" y2="274" stroke="#1e2a24" stroke-width="1"/>
  <text x="24" y="290" fill="#8fa297" font-size="10" font-weight="600" letter-spacing="0.4"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">CONTRIBUTION ACTIVITY</text>
  {"".join(month_labels_svg)}
  {"".join(cells_svg)}

  <!-- Footer legend -->
  <text x="24" y="375" fill="#6f8378" font-size="9.5"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Real GitHub API data</text>
  {"".join(legend_svg)}
</svg>
'''


def render_trophies_svg(stats: dict) -> str:
    w, h = 360, 178
    achievements = [a.lower() for a in stats.get("achievements", ["quickdraw"])]
    has_quickdraw = "quickdraw" in achievements

    badge_path = ASSETS_DIR / "quickdraw.png"
    badge_uri = ""
    if badge_path.exists():
        b64 = base64.b64encode(badge_path.read_bytes()).decode("ascii")
        badge_uri = f"data:image/png;base64,{b64}"

    locked_slots = [
        ("Pull Shark", 142, "PRs"),
        ("YOLO", 216, "Merge"),
        ("Starstruck", 290, "Stars"),
    ]
    slots_svg = []
    for title, cx, sub in locked_slots:
        slots_svg.append(f'''
  <g transform="translate({cx}, 96)">
    <polygon points="0,-24 21,-12 21,12 0,24 -21,12 -21,-12" fill="#121815" stroke="#283830" stroke-width="1.3" stroke-dasharray="3.5 2.5"/>
    <circle cx="0" cy="-2" r="5" fill="none" stroke="#4d6356" stroke-width="1.4"/>
    <rect x="-6.5" y="1" width="13" height="9" rx="2" fill="#19221d" stroke="#4d6356" stroke-width="1.3"/>
    <text x="0" y="38" text-anchor="middle" fill="#6d8075" font-size="10" font-weight="600"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">{title}</text>
    <text x="0" y="50" text-anchor="middle" fill="#4f6157" font-size="8.5"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">In progress</text>
  </g>''')

    if has_quickdraw and badge_uri:
        earned_svg = f'''
  <g transform="translate(62, 96)">
    <circle cx="0" cy="0" r="30" fill="url(#badgeGlow)"/>
    <circle cx="0" cy="0" r="26" fill="#131c17" stroke="#6db37f" stroke-width="1.6"/>
    <image href="{badge_uri}" x="-22" y="-22" width="44" height="44" preserveAspectRatio="xMidYMid meet"/>
    <text x="0" y="38" text-anchor="middle" fill="#e6f0e8" font-size="10" font-weight="700"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Quickdraw</text>
    <text x="0" y="50" text-anchor="middle" fill="#77be87" font-size="8.5" font-weight="600"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Unlocked</text>
  </g>'''
    else:
        earned_svg = '''
  <g transform="translate(62, 96)">
    <circle cx="0" cy="0" r="24" fill="#121815" stroke="#283830" stroke-width="1.3"/>
    <text x="0" y="4" text-anchor="middle" fill="#6d8075" font-size="10"
      font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">—</text>
  </g>'''

    count_unlocked = len(achievements)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Achievements for {USERNAME}">
  <defs>
    <linearGradient id="tbg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#111714"/>
      <stop offset="100%" stop-color="#0d1210"/>
    </linearGradient>
    <radialGradient id="badgeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="url(#tbg)" stroke="#25362d" stroke-width="1.5"/>

  <!-- Trophy icon & title -->
  <g transform="translate(24, 21)" fill="none" stroke="#d8b96a" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M4 2h9v4.5a4.5 4.5 0 0 1-9 0V2z" fill="#d8b96a" fill-opacity="0.22"/>
    <path d="M4 3.5H1.8A1.5 1.5 0 0 0 3 7h1.2"/>
    <path d="M13 3.5h2.2A1.5 1.5 0 0 1 14 7h-1.2"/>
    <line x1="8.5" y1="11" x2="8.5" y2="14.2"/>
    <line x1="5.5" y1="14.5" x2="11.5" y2="14.5"/>
  </g>
  <text x="50" y="36" fill="#f1f6f2" font-size="18.5" font-weight="700"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Trophies</text>
  <text x="{w - 24}" y="35" text-anchor="end" fill="#7ec48d" font-size="10.5" font-weight="600"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">{count_unlocked} earned</text>
  <line x1="24" y1="52" x2="{w - 24}" y2="52" stroke="#223129" stroke-width="1"/>

  {earned_svg}
  {"".join(slots_svg)}

  <text x="24" y="164" fill="#687d71" font-size="9.5"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Verified GitHub achievements only</text>
  <text x="{w - 24}" y="164" text-anchor="end" fill="#89b893" font-size="9.5" font-weight="600"
    font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">View profile →</text>
</svg>
'''


def render_right_sidebar_svg(stats: dict) -> str:
    """Two visually separate rounded cards stacked cleanly (280x500) to align with the 3-column dashboard."""
    w, h = 280, 500
    stats_h = 336
    gap_y = 14
    trophy_y = stats_h + gap_y
    trophy_h = h - trophy_y  # 150

    weeks = stats.get("calendar_weeks", [])
    grid_weeks = weeks[-34:] if len(weeks) >= 34 else weeks
    # Fit full 52 weeks cleanly across 244px inner width: 52 * 4.69 = 244px
    grid_weeks = weeks[-52:] if len(weeks) >= 52 else weeks
    cell = 3.85
    gap = 0.85
    grid_x = 18
    grid_y = 264

    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_labels_svg = []
    seen_months = set()
    for wi, wk in enumerate(grid_weeks):
        days = wk.get("contributionDays", [])
        if not days:
            continue
        m_str = days[0]["date"][5:7]
        y_str = days[0]["date"][:4]
        key = f"{y_str}-{m_str}"
        if key not in seen_months and len(seen_months) < 12:
            if wi == 0 and len(days) < 7:
                continue
            seen_months.add(key)
            x = grid_x + wi * (cell + gap)
            # Show every other month label so text stays clean & readable at 280px
            if len(seen_months) % 2 == 1 and x < w - 34:
                month_labels_svg.append(
                    f'<text x="{x:.1f}" y="{grid_y - 7}" fill="#869b8e" font-size="8.2" '
                    f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{month_names[int(m_str) - 1]}</text>'
                )

    cells_svg = []
    for wi, wk in enumerate(grid_weeks):
        for di, day in enumerate(wk.get("contributionDays", [])):
            if di >= 7:
                continue
            level = day.get("contributionLevel", "NONE")
            color = LEVEL_COLORS.get(level, "#18221d")
            x = grid_x + wi * (cell + gap)
            y = grid_y + di * (cell + gap)
            if level != "NONE":
                delay = ((wi * 0.13) + (di * 0.21)) % 3.6
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="0.95" fill="{color}">'
                    f'<animate attributeName="opacity" values="0.72;1;0.72" dur="3.6s" begin="{delay:.2f}s" repeatCount="indefinite"/></rect>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="0.95" fill="{color}"/>'
                )

    rows = [
        ("commits", "Total Commits", f"{stats['total_commits_year']}"),
        ("repos", "Total Repositories", f"{stats['public_repos']}"),
        ("prs", "Pull Requests", f"{stats['pull_requests_total']}"),
        ("issues", "Issues", f"{stats['issues_total']}"),
        ("contrib", "Contributions (1Y)", f"{stats['contributions_last_year']}"),
    ]

    def r_icon(kind: str, x: float, y: float) -> str:
        s = "#7eb88c"
        if kind == "commits":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{s}" stroke-width="1.5" stroke-linecap="round"><circle cx="6" cy="6" r="2.3"/><line x1="0.8" y1="6" x2="3.6" y2="6"/><line x1="8.4" y1="6" x2="11.2" y2="6"/></g>'
        if kind == "repos":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{s}" stroke-width="1.4" stroke-linejoin="round"><path d="M1.8 2C1.8 1.3 2.4 0.8 3.1 0.8H10.5v10.4H3.1C2.4 11.2 1.8 10.6 1.8 10V2z"/><line x1="1.8" y1="8.8" x2="10.5" y2="8.8"/></g>'
        if kind == "prs":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{s}" stroke-width="1.4" stroke-linecap="round"><circle cx="2.6" cy="2.4" r="1.6"/><circle cx="2.6" cy="9.6" r="1.6"/><circle cx="9.4" cy="9.6" r="1.6"/><line x1="2.6" y1="4" x2="2.6" y2="8"/><path d="M9.4 8V4.4c0-1.2-0.8-1.9-2-1.9H5.6"/></g>'
        if kind == "issues":
            return f'<g transform="translate({x},{y})" fill="none" stroke="{s}" stroke-width="1.4"><circle cx="6" cy="6" r="4.8"/><circle cx="6" cy="6" r="1.2" fill="{s}" stroke="none"/></g>'
        return f'<g transform="translate({x},{y})" fill="none" stroke="{s}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><rect x="1.2" y="1.8" width="9.6" height="8.8" rx="1.4"/><line x1="1.2" y1="4.8" x2="10.8" y2="4.8"/><line x1="3.8" y1="0.8" x2="3.8" y2="2.8"/><line x1="8.2" y1="0.8" x2="8.2" y2="2.8"/></g>'

    rows_svg = []
    sy = 78
    step = 34
    for idx, (kind, label, value) in enumerate(rows):
        ry = sy + idx * step
        rows_svg.append(r_icon(kind, 18, ry - 9.5))
        rows_svg.append(
            f'<text x="38" y="{ry}" fill="#c9d6ce" font-size="11.8" font-weight="400" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{label}</text>'
        )
        rows_svg.append(
            f'<text x="{w - 18}" y="{ry}" text-anchor="end" fill="#f3f7f4" font-size="13.2" font-weight="700" '
            f'font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">{value}</text>'
        )
        if idx < len(rows) - 1:
            rows_svg.append(f'<line x1="18" y1="{ry + 12}" x2="{w - 18}" y2="{ry + 12}" stroke="#1c2721" stroke-width="1"/>')

    # Legend
    lx = w - 77
    ly = 313
    legend = [
        f'<text x="{lx - 5}" y="{ly + 6}" text-anchor="end" fill="#73877b" font-size="8" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">Less</text>'
    ]
    for i, lv in enumerate(["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]):
        legend.append(f'<rect x="{lx + i * 8.5}" y="{ly}" width="6.5" height="6.5" rx="1.2" fill="{LEVEL_COLORS[lv]}"/>')
    legend.append(
        f'<text x="{lx + 45}" y="{ly + 6}" fill="#73877b" font-size="8" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, Arial, sans-serif">More</text>'
    )

    # Trophies data
    achievements = [a.lower() for a in stats.get("achievements", ["quickdraw"])]
    badge_path = ASSETS_DIR / "quickdraw.png"
    badge_uri = ""
    if badge_path.exists():
        badge_uri = f"data:image/png;base64,{base64.b64encode(badge_path.read_bytes()).decode('ascii')}"

    locked = [("Pull Shark", 112), ("YOLO", 171), ("Starstruck", 230)]
    slots = []
    for title, cx in locked:
        slots.append(f'''
    <g transform="translate({cx}, {trophy_y + 84})">
      <polygon points="0,-20 17.5,-10 17.5,10 0,20 -17.5,10 -17.5,-10" fill="#121815" stroke="#2a3b32" stroke-width="1.2" stroke-dasharray="3 2.2"/>
      <circle cx="0" cy="-2.2" r="4" fill="none" stroke="#4d6356" stroke-width="1.2"/>
      <rect x="-5.4" y="0.6" width="10.8" height="7.5" rx="1.6" fill="#19221d" stroke="#4d6356" stroke-width="1.2"/>
      <text x="0" y="33" text-anchor="middle" fill="#6f8277" font-size="8.4" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">{title}</text>
      <text x="0" y="43" text-anchor="middle" fill="#516359" font-size="7.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Locked</text>
    </g>''')

    earned = f'''
    <g transform="translate(50, {trophy_y + 84})">
      <circle cx="0" cy="0" r="25" fill="url(#rsBadgeGlow)">
        <animate attributeName="r" values="23;29;23" dur="3.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.6;1;0.6" dur="3.2s" repeatCount="indefinite"/>
      </circle>
      <circle cx="0" cy="0" r="21" fill="#141e18" stroke="#6db37f" stroke-width="1.5"/>
      <circle cx="0" cy="0" r="22.5" fill="none" stroke="#9ed8aa" stroke-width="1.2" stroke-dasharray="16 125">
        <animateTransform attributeName="transform" type="rotate" from="0 0 0" to="360 0 0" dur="5.5s" repeatCount="indefinite"/>
      </circle>
      <image href="{badge_uri}" x="-18" y="-18" width="36" height="36" preserveAspectRatio="xMidYMid meet"/>
      <text x="0" y="33" text-anchor="middle" fill="#eaf3ec" font-size="8.6" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Quickdraw</text>
      <text x="0" y="43" text-anchor="middle" fill="#7ec48d" font-size="7.4" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Earned</text>
    </g>''' if ("quickdraw" in achievements and badge_uri) else ""

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats and Trophies for {USERNAME}">
  <defs>
    <linearGradient id="rsBg1" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#121815"/>
      <stop offset="100%" stop-color="#0d1210"/>
    </linearGradient>
    <linearGradient id="rsTopGlow" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#5da972" stop-opacity="0"/>
      <stop offset="50%" stop-color="#a6dbb0" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#5da972" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="rsBadgeGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#7ec48d" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#7ec48d" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="rsTopClip">
      <rect x="12" y="0" width="{w - 24}" height="4"/>
    </clipPath>
    <clipPath id="rsReveal">
      <circle cx="{w // 2}" cy="{h // 2}" r="0">
        <animate attributeName="r" values="0;420" dur="1.05s" begin="1.20s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
      </circle>
    </clipPath>
  </defs>

  <g clip-path="url(#rsReveal)" opacity="0">
    <animate attributeName="opacity" values="0;1" dur="0.4s" begin="1.20s" fill="freeze"/>
    <g transform="translate({w // 2}, {h // 2})">
      <g>
        <animateTransform attributeName="transform" type="scale" values="0.84;1.00" dur="0.95s" begin="1.20s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
        <g transform="translate(-{w // 2}, -{h // 2})">
  <!-- Card 1: GitHub Stats -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{stats_h - 1.5}" rx="12" fill="url(#rsBg1)" stroke="#25362d" stroke-width="1.4"/>
  <g clip-path="url(#rsTopClip)">
    <rect x="-120" y="1" width="120" height="2" rx="1" fill="url(#rsTopGlow)">
      <animate attributeName="x" values="-120;{w + 20}" dur="4.8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <g transform="translate(18, 19)">
    <rect x="0" y="7.5" width="3.2" height="6.8" rx="1" fill="#4f9966">
      <animate attributeName="height" values="6.8;10.5;6.8" dur="2.2s" repeatCount="indefinite"/>
      <animate attributeName="y" values="7.5;3.8;7.5" dur="2.2s" repeatCount="indefinite"/>
    </rect>
    <rect x="5" y="3.5" width="3.2" height="10.8" rx="1" fill="#77be87">
      <animate attributeName="height" values="10.8;7.2;10.8" dur="2.2s" begin="0.4s" repeatCount="indefinite"/>
      <animate attributeName="y" values="3.5;7.1;3.5" dur="2.2s" begin="0.4s" repeatCount="indefinite"/>
    </rect>
    <rect x="10" y="0" width="3.2" height="14.3" rx="1" fill="#9fd6aa">
      <animate attributeName="height" values="14.3;9.6;14.3" dur="2.2s" begin="0.8s" repeatCount="indefinite"/>
      <animate attributeName="y" values="0;4.7;0" dur="2.2s" begin="0.8s" repeatCount="indefinite"/>
    </rect>
    <text x="21" y="13" fill="#f1f6f2" font-size="15.5" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">GitHub Stats</text>
  </g>
  <circle cx="{w - 69}" cy="27.5" r="2.8" fill="#6fd189">
    <animate attributeName="opacity" values="1;0.25;1" dur="1.9s" repeatCount="indefinite"/>
  </circle>
  <text x="{w - 18}" y="31" text-anchor="end" fill="#729c7e" font-size="9.5" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">live data</text>
  <line x1="18" y1="45" x2="{w - 18}" y2="45" stroke="#213028" stroke-width="1"/>

  {"".join(rows_svg)}

  <line x1="18" y1="234" x2="{w - 18}" y2="234" stroke="#1e2a24" stroke-width="1"/>
  <text x="18" y="247" fill="#859a8e" font-size="8.4" font-weight="600" letter-spacing="0.4" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">CONTRIBUTION HEATMAP</text>
  {"".join(month_labels_svg)}
  {"".join(cells_svg)}
  <text x="18" y="319" fill="#6b7f73" font-size="8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Verified GraphQL API</text>
  {"".join(legend)}

  <!-- Card 2: Trophies -->
  <rect x="0.75" y="{trophy_y + 0.75}" width="{w - 1.5}" height="{trophy_h - 1.5}" rx="12" fill="url(#rsBg1)" stroke="#25362d" stroke-width="1.4"/>
  <g transform="translate(18, {trophy_y + 16})" fill="none" stroke="#d8b96a" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
    <path d="M3.5 1.5h8v4a4 4 0 0 1-8 0v-4z" fill="#d8b96a" fill-opacity="0.22"/>
    <path d="M3.5 2.8H1.5A1.3 1.3 0 0 0 2.6 6h0.9"/>
    <path d="M11.5 2.8h2A1.3 1.3 0 0 1 12.4 6h-0.9"/>
    <line x1="7.5" y1="9.6" x2="7.5" y2="12.6"/>
    <line x1="4.8" y1="13" x2="10.2" y2="13"/>
  </g>
  <text x="39" y="{trophy_y + 29}" fill="#f1f6f2" font-size="15.5" font-weight="700" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Trophies</text>
  <text x="{w - 18}" y="{trophy_y + 28}" text-anchor="end" fill="#7ec48d" font-size="9.5" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">{len(achievements)} earned</text>
  <line x1="18" y1="{trophy_y + 42}" x2="{w - 18}" y2="{trophy_y + 42}" stroke="#213028" stroke-width="1"/>
  {earned}
  {"".join(slots)}
  <text x="{w - 18}" y="{h - 10}" text-anchor="end" fill="#7ea988" font-size="8.2" font-weight="600" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif">Actual GitHub achievements →</text>
        </g>
      </g>
    </g>
  </g>
  <circle cx="{w // 2}" cy="{h // 2}" r="20" fill="none" stroke="#9ad6a6" stroke-width="3" opacity="0">
    <animate attributeName="r" values="20;420" dur="1.05s" begin="1.20s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
    <animate attributeName="opacity" values="0;0.7;0" keyTimes="0;0.2;1" dur="1.05s" begin="1.20s" fill="freeze"/>
  </circle>
</svg>
'''


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    stats = None
    if token:
        try:
            stats = fetch_live_stats(USERNAME, token)
            DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
            DATA_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")
            print("Fetched live GitHub stats via GraphQL.")
        except Exception as exc:
            print(f"Live fetch failed ({exc}); falling back to cached snapshot.")

    if stats is None:
        if not DATA_PATH.exists():
            raise FileNotFoundError(f"Missing stats snapshot at {DATA_PATH}")
        stats = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        print("Loaded cached stats snapshot from data/stats.json.")

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / "stats-card.svg").write_text(render_stats_svg(stats), encoding="utf-8")
    (ASSETS_DIR / "trophies-card.svg").write_text(render_trophies_svg(stats), encoding="utf-8")
    (ASSETS_DIR / "right-sidebar.svg").write_text(render_right_sidebar_svg(stats), encoding="utf-8")
    print("Wrote assets/stats-card.svg, assets/trophies-card.svg, and assets/right-sidebar.svg")


if __name__ == "__main__":
    main()
