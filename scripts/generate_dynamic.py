"""Generate calm, high-legibility dynamic Arrakis SVGs from public GitHub API data.

Produces:
  - data/stats.json
  - assets/archive_opsdeck_{dark,light}.svg      (with live star counter)
  - assets/archive_kestreltv_{dark,light}.svg    (with live star counter)
  - assets/spice_harvest_{dark,light}.svg
  - assets/shai_hulud_{dark,light}.svg           (head-first with sand wake)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from theme import MONO_FONT, SANS_FONT, THEMES, Theme, svg_wrap, xml_esc

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
DATA = ROOT / "data"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    location
    createdAt
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        description
        url
        isFork
        stargazerCount
        forkCount
        updatedAt
        primaryLanguage { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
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
            weekday
          }
        }
      }
    }
  }
}
"""


def fetch_github_data(username: str, token: str | None) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Assareth-Arrakis-Generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    if "errors" in raw:
        raise RuntimeError(f"GitHub GraphQL error: {raw['errors']}")
    return raw


def summarize(raw: dict) -> dict:
    user = raw["data"]["user"]
    repos = user["repositories"]["nodes"]
    own_repos = [r for r in repos if not r["isFork"]]
    fork_repos = [r for r in repos if r["isFork"]]

    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks_received = sum(r["forkCount"] for r in repos)
    repo_stars = {r["name"].lower(): r["stargazerCount"] for r in repos}

    lang_bytes: dict[str, int] = {}
    for r in own_repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(
        [{"name": k, "bytes": v, "pct": round(100.0 * v / total_bytes, 1)} for k, v in lang_bytes.items()],
        key=lambda x: x["bytes"],
        reverse=True,
    )[:5]

    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    peak_day = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "", "contributionCount": 0}

    longest_streak = 0
    cur_streak = 0
    for d in days:
        if d["contributionCount"] > 0:
            cur_streak += 1
            longest_streak = max(longest_streak, cur_streak)
        else:
            cur_streak = 0

    return {
        "login": user["login"],
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "public_repos_total": len(repos),
        "public_repos_original": len(own_repos),
        "public_repos_forks": len(fork_repos),
        "public_stars": total_stars,
        "public_forks_received": total_forks_received,
        "repo_stars": repo_stars,
        "followers": user["followers"]["totalCount"],
        "total_contributions": cal["totalContributions"],
        "public_commits": cc["totalCommitContributions"],
        "public_prs": cc["totalPullRequestContributions"],
        "public_issues": cc["totalIssueContributions"],
        "active_days": active_days,
        "longest_streak": longest_streak,
        "peak_day_count": peak_day["contributionCount"],
        "peak_day_date": peak_day["date"],
        "top_langs_original": top_langs,
        "weeks": weeks,
    }


# ---------------------------------------------------------------------------
# 1. Featured Project Cards (460 x 184) — Live Auto-Updated Star Counters
# ---------------------------------------------------------------------------
def _archive_card_base(
    t: Theme,
    code: str,
    title: str,
    desc_lines: list[str],
    tags: list[str],
    accent: str,
    motif_svg: str,
    stars: int,
) -> str:
    w, h = 460, 184
    star_color = t.spice_bright if t.name == "dark" else t.spice_deep

    tag_els = []
    tx = 22
    for tag in tags:
        tw = max(56, len(tag) * 8.2 + 20)
        tag_els.append(
            f'<rect x="{tx:.1f}" y="140" width="{tw:.1f}" height="26" rx="5" '
            f'fill="{t.surface_alt}" stroke="{t.border_strong}" stroke-width="0.9"/>'
            f'<text x="{tx + tw / 2:.1f}" y="157.5" text-anchor="middle" class="mono" '
            f'font-size="12" fill="{t.text_muted}">{xml_esc(tag)}</text>'
        )
        tx += tw + 8

    desc_els = [
        f'<text x="22" y="{94 + i * 21}" class="sans" font-size="15" fill="{t.text_muted}">{xml_esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    ]

    defs = f"""
    <clipPath id="acClip"><rect width="{w}" height="{h}" rx="12"/></clipPath>
    <linearGradient id="acBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <linearGradient id="acTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.95"/>
      <stop offset="60%" stop-color="{accent}" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .spin-slow {{ transform-origin: 396px 88px; animation: spin 26s linear infinite; }}
    .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
    .wave {{ animation: dash 7s linear infinite; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @keyframes dash {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -120; }} }}
    """

    body = f"""
    <g clip-path="url(#acClip)">
      <rect width="{w}" height="{h}" fill="url(#acBg)"/>
      <rect x="0" y="0" width="{w}" height="2.8" fill="url(#acTop)"/>

      <g opacity="0.92">{motif_svg}</g>

      <text x="22" y="32" class="mono" font-size="12" font-weight="600" letter-spacing="1.8" fill="{accent}">{xml_esc(code)}</text>
      <text x="{w - 22}" y="32" text-anchor="end" class="mono" font-size="12.5" font-weight="600" fill="{star_color}">&#9733; {stars}</text>
      <text x="22" y="64" class="sans" font-size="28" font-weight="700" letter-spacing="0.4" fill="{t.text}">{xml_esc(title)}</text>

      {"".join(desc_els)}
      {"".join(tag_els)}

      <text x="{w - 22}" y="157.5" text-anchor="end" class="mono" font-size="12.5" font-weight="600" fill="{accent}">OPEN ↗</text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border_strong}" stroke-width="1.1"/>
    </g>
    """
    return svg_wrap(w, h, f"Featured Project — {title}", defs, style, body, " ".join(desc_lines))


def build_archive_cards(t: Theme, repo_stars: dict[str, int]) -> dict[str, str]:
    ops_motif = f"""
      <g>
        <circle class="spin-slow" cx="396" cy="88" r="38" fill="none" stroke="{t.fremen}" stroke-width="1" stroke-dasharray="6 8" opacity="0.48"/>
        <circle cx="396" cy="88" r="24" fill="none" stroke="{t.border_strong}" stroke-width="0.9" opacity="0.6"/>
        <circle class="pulse" cx="396" cy="88" r="5.5" fill="{t.fremen}"/>
        <path class="wave" d="M 350 88 L 368 88 L 376 72 L 385 104 L 395 66 L 405 100 L 414 80 L 420 88 L 442 88"
              fill="none" stroke="{t.fremen_glow if t.name == 'dark' else t.fremen}" stroke-width="1.8" stroke-dasharray="8 4" stroke-linecap="round"/>
      </g>
    """
    ktv_accent = t.spice_bright if t.name == "dark" else t.spice
    ktv_motif = f"""
      <g>
        <rect x="350" y="56" width="92" height="54" rx="6" fill="none" stroke="{t.spice}" stroke-width="1.3" opacity="0.78"/>
        <rect x="357" y="63" width="78" height="40" rx="3" fill="{t.spice}" fill-opacity="0.06"/>
        <polygon points="390,74 390,92 405,83" fill="{ktv_accent}" class="pulse"/>
        <line x1="357" y1="120" x2="435" y2="120" stroke="{t.border_strong}" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="357" y1="120" x2="386" y2="120" stroke="{ktv_accent}" stroke-width="2.6" stroke-linecap="round">
          <animate attributeName="x2" values="362;433;362" dur="7.5s" repeatCount="indefinite"/>
        </line>
      </g>
    """
    return {
        "opsdeck": _archive_card_base(
            t,
            "ARCHIVE 01",
            "OpsDeck",
            [
                "Self-hosted Linux control panel &",
                "AI agent deploy hub (Docker, SSH, MCP).",
            ],
            ["Python", "TypeScript", "Docker"],
            t.fremen,
            ops_motif,
            repo_stars.get("opsdeck", 0),
        ),
        "kestreltv": _archive_card_base(
            t,
            "ARCHIVE 02",
            "KestrelTV",
            [
                "Performance-focused Android TV fork",
                "of Nuvio TV hardened for Media3.",
            ],
            ["Kotlin", "Compose", "Media3"],
            ktv_accent,
            ktv_motif,
            repo_stars.get("kestreltv", 0),
        ),
    }


# ---------------------------------------------------------------------------
# 2. Spice Harvest KPI Card (900 x 176 — calm, bold, ultra-legible)
# ---------------------------------------------------------------------------
def build_spice_harvest(t: Theme, stats: dict) -> str:
    w, h = 900, 176

    metrics = [
        ("Contributions", f"{stats['total_contributions']}", t.spice_bright if t.name == "dark" else t.spice_deep),
        ("Commits", f"{stats['public_commits']}", t.fremen),
        ("Repositories", f"{stats['public_repos_total']}", t.text),
        ("Stars", f"{stats['public_stars']}", t.spice),
    ]

    cells_svg = []
    col_w = (w - 40) / len(metrics)
    for i, (label, val, accent) in enumerate(metrics):
        cx = 20 + i * col_w
        if i > 0:
            cells_svg.append(
                f'<line x1="{cx:.1f}" y1="26" x2="{cx:.1f}" y2="88" stroke="{t.border}" stroke-width="1" stroke-dasharray="3 4"/>'
            )
        cells_svg.append(
            f'<g>'
            f'<text x="{cx + col_w / 2:.1f}" y="60" text-anchor="middle" class="sans" font-size="40" font-weight="700" fill="{accent}">{xml_esc(val)}</text>'
            f'<text x="{cx + col_w / 2:.1f}" y="84" text-anchor="middle" class="mono" font-size="13" fill="{t.text_muted}">{xml_esc(label)}</text>'
            f'</g>'
        )

    lang_colors = {
        "Python": t.fremen,
        "TypeScript": t.spice_bright if t.name == "dark" else t.spice,
        "JavaScript": t.spice,
        "Shell": t.text_muted,
        "HTML": t.spice_deep,
        "CSS": t.fremen_dim if t.name == "dark" else t.fremen_glow,
        "Dockerfile": t.text_dim,
        "Kotlin": t.fremen,
    }
    bar_x, bar_y, bar_w, bar_h = 30, 118, w - 60, 12
    langs = stats["top_langs_original"][:4]
    total_pct = sum(l["pct"] for l in langs) or 100.0
    segs = []
    legend = []
    cur_x = bar_x
    for i, lang in enumerate(langs):
        sw = max(6.0, bar_w * (lang["pct"] / total_pct))
        if i == len(langs) - 1:
            sw = max(0.0, (bar_x + bar_w) - cur_x)
        col = lang_colors.get(lang["name"], t.spice)
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="0" height="{bar_h}" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{sw:.1f}" dur="0.9s" begin="{0.15 + i * 0.08:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f'</rect>'
        )
        lx = 30 + i * 215
        legend.append(
            f'<g>'
            f'<rect x="{lx}" y="146" width="11" height="11" rx="2.5" fill="{col}"/>'
            f'<text x="{lx + 18}" y="156" class="mono" font-size="13.5" fill="{t.text_muted}">{xml_esc(lang["name"])} {lang["pct"]:.1f}%</text>'
            f'</g>'
        )
        cur_x += sw

    defs = f"""
    <clipPath id="shClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="barClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>
    <linearGradient id="shBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.fremen}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t.fremen}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{t.fremen}" stop-opacity="0"/>
    </linearGradient>
    """
    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .sweep {{ animation: sweep 8.5s linear infinite; }}
    @keyframes sweep {{ from {{ transform: translateX(-240px); }} to {{ transform: translateX(1140px); }} }}
    """
    body = f"""
    <g clip-path="url(#shClip)">
      <rect width="{w}" height="{h}" fill="url(#shBg)"/>
      <rect class="sweep" x="0" y="0" width="210" height="{h}" fill="url(#sweep)"/>

      {"".join(cells_svg)}

      <line x1="30" y1="102" x2="{w - 30}" y2="102" stroke="{t.border}" stroke-width="0.9"/>

      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{t.grid_empty}"/>
      <g clip-path="url(#barClip)">{"".join(segs)}</g>
      {"".join(legend)}

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Spice Harvest — Public GitHub Activity",
        defs, style, body,
        "Clean public GitHub metrics and original repository language distribution.",
    )


# ---------------------------------------------------------------------------
# 3. Custom Original Shai-Hulud Contribution Graph (900 x 194)
#    Head leads along path + dissolving sand wake plume + breathing spice tiles
# ---------------------------------------------------------------------------
def _cell_center(col: int, row: int, gx: float, gy: float, cell: float, gap: float) -> tuple[float, float]:
    return (gx + col * (cell + gap) + cell / 2.0, gy + row * (cell + gap) + cell / 2.0)


def _smooth_catmull_path(pts: list[tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0 = pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        cp1x = p1[0] + (p2[0] - p0[0]) / 6.0
        cp1y = p1[1] + (p2[1] - p0[1]) / 6.0
        cp2x = p2[0] - (p3[0] - p1[0]) / 6.0
        cp2y = p2[1] - (p3[1] - p1[1]) / 6.0
        d += f" C {cp1x:.1f} {cp1y:.1f}, {cp2x:.1f} {cp2y:.1f}, {p2[0]:.1f} {p2[1]:.1f}"
    return d


def build_shai_hulud(t: Theme, stats: dict) -> str:
    w, h = 900, 194
    weeks = stats["weeks"][-53:]
    n_cols = len(weeks)
    cell = 13.2
    gap = 3.1
    grid_w = n_cols * cell + (n_cols - 1) * gap
    gx = (w - grid_w) / 2.0
    gy = 34.0

    rects = []
    ripples = []
    month_labels = []
    last_month = ""
    last_month_col = -99
    spice_nodes: list[tuple[int, int, int]] = []

    for ci, week in enumerate(weeks):
        days = week["contributionDays"]
        if days:
            m = datetime.strptime(days[0]["date"], "%Y-%m-%d").strftime("%b").upper()
            if m != last_month and (ci - last_month_col) >= 4 and ci < n_cols - 2:
                mx = gx + ci * (cell + gap)
                month_labels.append(
                    f'<text x="{mx:.1f}" y="{gy - 8:.1f}" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.8" fill="{t.text_dim}">{m}</text>'
                )
                last_month = m
                last_month_col = ci
        for day in days:
            ri = day["weekday"]
            cnt = day["contributionCount"]
            x = gx + ci * (cell + gap)
            y = gy + ri * (cell + gap)
            if cnt == 0:
                fill = t.grid_empty
                stroke = "none"
            elif cnt <= 1:
                fill = t.grid_lvl1
                stroke = t.border
            elif cnt <= 4:
                fill = t.grid_lvl2
                stroke = t.spice_deep
            elif cnt <= 14:
                fill = t.grid_lvl3
                stroke = t.spice_bright if t.name == "dark" else t.spice_deep
            else:
                fill = t.grid_lvl4
                stroke = t.fremen_glow if t.name == "dark" else t.fremen
            extra = ""
            if cnt >= 15:
                extra = ' filter="url(#ibadGlow)"'
                spice_nodes.append((ci, ri, cnt))
            elif cnt > 0:
                spice_nodes.append((ci, ri, cnt))

            if cnt >= 2:
                dur_b = 3.2 + (ci % 5) * 0.45
                begin_b = (ri * 0.35 + (ci % 4) * 0.25)
                rects.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.6" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"{extra}>'
                    f'<animate attributeName="opacity" values="0.82;1;0.82" dur="{dur_b:.2f}s" begin="{begin_b:.2f}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
            else:
                rects.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.6" '
                    f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"{extra}/>'
                )

    anchors: list[tuple[float, float]] = [(gx - 30, gy + 3 * (cell + gap) + cell / 2)]
    sampled_cols = [4, 10, 17, 24, 31, 38, 45, n_cols - 1]
    for idx, sc in enumerate(sampled_cols):
        nearby = [n for n in spice_nodes if abs(n[0] - sc) <= 3]
        if nearby:
            best = max(nearby, key=lambda n: n[2])
            px, py = _cell_center(best[0], best[1], gx, gy, cell, gap)
        else:
            row_wave = max(0, min(6, int(round(3 + 2.1 * math.sin(idx * 1.15 + 0.5)))))
            px, py = _cell_center(sc, row_wave, gx, gy, cell, gap)
        anchors.append((px, py))
    anchors.append((gx + grid_w + 36, gy + 2.2 * (cell + gap)))
    anchors.append((gx + grid_w + 14, gy + 6.9 * (cell + gap)))
    anchors.append((gx + grid_w * 0.5, gy + 7.2 * (cell + gap)))
    anchors.append((gx - 18, gy + 6.6 * (cell + gap)))
    anchors.append(anchors[0])

    worm_path_d = _smooth_catmull_path(anchors)

    top_nodes = sorted(spice_nodes, key=lambda n: n[2], reverse=True)[:4]
    for i, (ci, ri, _) in enumerate(top_nodes):
        rx, ry = _cell_center(ci, ri, gx, gy, cell, gap)
        ripples.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="6.5" fill="none" stroke="{t.fremen if i < 2 else t.spice_bright}" stroke-width="1.2" opacity="0.72">'
            f'<animate attributeName="r" values="5.5;18" dur="3.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.78;0" dur="3.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    # Shai-Hulud chain: k = 19..14 dissolving sand wake, k = 13..0 articulated body + maw
    # More negative begin = started earlier = further ahead along #wormTrack, so head (k=0) leads!
    dur = 19.0
    n_seg = 14
    n_wake = 6
    total_trail = n_seg + n_wake
    dust_color = t.spice_bright if t.name == "dark" else t.spice
    seg_els = []

    for k in range(total_trail - 1, -1, -1):
        delay = -((total_trail - 1 - k) * 0.145)
        if k >= n_seg:
            wake_idx = k - n_seg  # 0 (right behind tail) .. 5 (furthest back)
            wake_t = wake_idx / max(1, n_wake - 1)
            r_dust = 5.4 - wake_t * 3.2
            op_dust = 0.42 - wake_t * 0.32
            shape = (
                f'<circle cx="0" cy="0" r="{r_dust:.2f}" fill="{dust_color}" '
                f'opacity="{op_dust:.2f}" filter="url(#dustBlur)"/>'
            )
        elif k == 0:
            shape = (
                f'<ellipse cx="0" cy="0" rx="10.8" ry="8.8" fill="{t.worm_body}" stroke="{t.worm_ridge}" stroke-width="1.4"/>'
                f'<ellipse cx="2.6" cy="0" rx="5.6" ry="5.2" fill="{t.worm_maw}"/>'
                f'<ellipse cx="3.2" cy="0" rx="2.9" ry="2.9" fill="{t.worm_furnace}" opacity="0.88"/>'
                f'<path d="M 1 -5 L 5 -1.6 L 1 0 L 5 1.6 L 1 5" fill="none" stroke="{t.sun_core}" stroke-width="0.9" opacity="0.88"/>'
            )
        else:
            progress = k / (n_seg - 1)
            rx = 9.2 - progress * 5.4
            ry = 7.8 - progress * 5.0
            shape = (
                f'<ellipse cx="0" cy="0" rx="{rx:.2f}" ry="{ry:.2f}" '
                f'fill="{t.worm_body}" stroke="{t.worm_ridge}" stroke-width="{1.2 - progress * 0.5:.2f}" '
                f'stroke-opacity="{0.92 - progress * 0.35:.2f}"/>'
                f'<line x1="-1.2" y1="{-ry * 0.72:.2f}" x2="-1.2" y2="{ry * 0.72:.2f}" stroke="{t.spice_deep}" stroke-width="0.9"/>'
            )
        seg_els.append(
            f'<g>{shape}'
            f'<animateMotion dur="{dur:.1f}s" begin="{delay:.3f}s" repeatCount="indefinite" rotate="auto">'
            f'<mpath href="#wormTrack"/>'
            f'</animateMotion></g>'
        )

    defs = f"""
    <clipPath id="whClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="gridClip"><rect x="{gx - 10:.1f}" y="12" width="{grid_w + 20:.1f}" height="148" rx="8"/></clipPath>
    <linearGradient id="whBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <filter id="ibadGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="dustBlur" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.6"/>
    </filter>
    <path id="wormTrack" d="{worm_path_d}" fill="none"/>
    """
    style = f".mono {{ font-family: {MONO_FONT}; }}"

    swatches = [t.grid_empty, t.grid_lvl1, t.grid_lvl2, t.grid_lvl3, t.grid_lvl4]
    lg_right = gx + grid_w
    sw_start = lg_right - 46 - (5 * 16)
    swatch_els = [
        f'<rect x="{sw_start + i * 16:.1f}" y="162" width="12" height="12" rx="2.4" fill="{col}" stroke="{t.border}" stroke-width="0.6"/>'
        for i, col in enumerate(swatches)
    ]

    body = f"""
    <g clip-path="url(#whClip)">
      <rect width="{w}" height="{h}" fill="url(#whBg)"/>

      <g clip-path="url(#gridClip)">
        {"".join(month_labels)}
        {"".join(rects)}
        <path d="{worm_path_d}" fill="none" stroke="{t.spice}" stroke-width="1.5" stroke-dasharray="4 10" stroke-opacity="0.28"/>
        {"".join(ripples)}
        {"".join(seg_els)}
      </g>

      <text x="{gx:.1f}" y="172.5" class="mono" font-size="12.5" fill="{t.text_muted}">
        {stats["total_contributions"]} contributions · {stats["active_days"]} active days
      </text>
      <text x="{sw_start - 10:.1f}" y="172.5" text-anchor="end" class="mono" font-size="12" fill="{t.text_dim}">Less</text>
      {"".join(swatch_els)}
      <text x="{lg_right:.1f}" y="172.5" text-anchor="end" class="mono" font-size="12" fill="{t.text_dim}">More</text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Shai-Hulud — Contribution Graph Sandworm",
        defs, style, body,
        "Custom procedural Shai-Hulud sandworm gliding head-first with a dissolving sand wake across Assareth's live GitHub contribution graph.",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", default="Assareth")
    parser.add_argument("--offline", action="store_true", help="Read data/github_snapshot.json instead of calling GitHub API")
    args = parser.parse_args()

    DATA.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)

    snapshot_path = DATA / "github_snapshot.json"
    if args.offline and snapshot_path.exists():
        raw = json.loads(snapshot_path.read_text(encoding="utf-8-sig"))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        raw = fetch_github_data(args.user, token)

    stats = summarize(raw)
    summary_only = {k: v for k, v in stats.items() if k != "weeks"}
    (DATA / "stats.json").write_text(json.dumps(summary_only, indent=2) + "\n", encoding="utf-8")

    for t in THEMES:
        for key, svg in build_archive_cards(t, stats["repo_stars"]).items():
            (ASSETS / f"archive_{key}_{t.name}.svg").write_text(svg, encoding="utf-8")
        (ASSETS / f"spice_harvest_{t.name}.svg").write_text(build_spice_harvest(t, stats), encoding="utf-8")
        (ASSETS / f"shai_hulud_{t.name}.svg").write_text(build_shai_hulud(t, stats), encoding="utf-8")

    print(
        f"Generated dynamic Arrakis SVGs for @{stats['login']}: "
        f"{stats['total_contributions']} contributions, {stats['public_repos_total']} public repos."
    )


if __name__ == "__main__":
    main()
