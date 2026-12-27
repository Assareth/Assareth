"""Generate dynamic data-driven Arrakis SVGs from public GitHub API data.

Tuned for crisp legibility on GitHub's ~846px README column and mobile screens.
Produces:
  - data/stats.json
  - assets/spice_harvest_{dark,light}.svg
  - assets/shai_hulud_{dark,light}.svg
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
# 1. Spice Harvest Telemetry Card (1000 x 214 — compact & bold!)
# ---------------------------------------------------------------------------
def build_spice_harvest(t: Theme, stats: dict) -> str:
    w, h = 1000, 214

    metrics = [
        ("SPICE HARVESTED", f"{stats['total_contributions']}", "contributions / 12m", t.spice_bright if t.name == "dark" else t.spice_deep),
        ("COMMIT SIGNALS", f"{stats['public_commits']}", "public commits", t.fremen),
        ("ARCHIVE VAULTS", f"{stats['public_repos_total']}", f"{stats['public_repos_original']} orig · {stats['public_repos_forks']} fork", t.text),
        ("IMPERIAL STARS", f"{stats['public_stars']}", "public repos", t.spice),
        ("ACTIVE SOLS", f"{stats['active_days']}", f"peak {stats['peak_day_count']} / day", t.fremen),
    ]

    cells_svg = []
    col_w = (w - 40) / len(metrics)
    for i, (label, val, sub, accent) in enumerate(metrics):
        cx = 20 + i * col_w
        if i > 0:
            cells_svg.append(f'<line x1="{cx:.1f}" y1="48" x2="{cx:.1f}" y2="120" stroke="{t.border}" stroke-width="1" stroke-dasharray="3 4"/>')
        cells_svg.append(
            f'<g>'
            f'<text x="{cx + col_w / 2:.1f}" y="60" text-anchor="middle" class="mono" font-size="11" font-weight="600" letter-spacing="1.2" fill="{t.text_dim}">{xml_esc(label)}</text>'
            f'<text x="{cx + col_w / 2:.1f}" y="100" text-anchor="middle" class="sans" font-size="38" font-weight="700" fill="{accent}">{xml_esc(val)}</text>'
            f'<text x="{cx + col_w / 2:.1f}" y="118" text-anchor="middle" class="mono" font-size="11.2" fill="{t.text_muted}">{xml_esc(sub)}</text>'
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
    bar_x, bar_y, bar_w, bar_h = 28, 154, w - 56, 14
    segs = []
    legend = []
    cur_x = bar_x
    langs = stats["top_langs_original"]
    total_pct = sum(l["pct"] for l in langs) or 100.0
    for i, lang in enumerate(langs):
        sw = max(4.0, bar_w * (lang["pct"] / total_pct))
        if i == len(langs) - 1:
            sw = max(0.0, (bar_x + bar_w) - cur_x)
        col = lang_colors.get(lang["name"], t.spice)
        segs.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="0" height="{bar_h}" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{sw:.1f}" dur="1.0s" begin="{0.2 + i * 0.1:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f'</rect>'
        )
        lx = 28 + i * 184
        legend.append(
            f'<g>'
            f'<rect x="{lx}" y="182" width="10" height="10" rx="2" fill="{col}"/>'
            f'<text x="{lx + 16}" y="191.5" class="mono" font-size="12" fill="{t.text_muted}">{xml_esc(lang["name"])} · {lang["pct"]:.1f}%</text>'
            f'</g>'
        )
        cur_x += sw

    defs = f"""
    <clipPath id="shClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="barClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/></clipPath>
    <linearGradient id="shBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.fremen}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t.fremen}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t.fremen}" stop-opacity="0"/>
    </linearGradient>
    """
    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .sweep {{ animation: sweep 8s linear infinite; }}
    @keyframes sweep {{ from {{ transform: translateX(-260px); }} to {{ transform: translateX(1260px); }} }}
    """
    body = f"""
    <g clip-path="url(#shClip)">
      <rect width="{w}" height="{h}" fill="url(#shBg)"/>
      <rect class="sweep" x="0" y="0" width="220" height="{h}" fill="url(#sweep)"/>

      <rect width="{w}" height="32" fill="{t.surface_alt}"/>
      <line x1="0" y1="32" x2="{w}" y2="32" stroke="{t.border}" stroke-width="1"/>
      <g class="mono" font-size="11.5" letter-spacing="1.8">
        <circle cx="20" cy="16" r="3.4" fill="{t.spice}"/>
        <text x="34" y="20" fill="{t.text_muted}">SPICE_HARVEST // PUBLIC TELEMETRY</text>
        <text x="{w - 20}" y="20" text-anchor="end" fill="{t.text_dim}">SYNC: {xml_esc(stats["updated_at"])}</text>
      </g>

      {"".join(cells_svg)}

      <line x1="28" y1="130" x2="{w - 28}" y2="130" stroke="{t.border}" stroke-width="0.9"/>

      <text x="28" y="147" class="mono" font-size="10.8" font-weight="600" letter-spacing="1.3" fill="{t.text_dim}">ORIGINAL PUBLIC REPOS // LANGUAGES</text>
      <text x="{w - 28}" y="147" text-anchor="end" class="mono" font-size="10.8" letter-spacing="0.8" fill="{t.text_dim}">+ FORKS: KOTLIN · JAVA · C/C++</text>
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7" fill="{t.grid_empty}"/>
      <g clip-path="url(#barClip)">{"".join(segs)}</g>
      {"".join(legend)}

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Spice Harvest — Live GitHub Telemetry",
        defs, style, body,
        "Live public GitHub metrics styled as an Imperial Spice Harvest readout.",
    )


# ---------------------------------------------------------------------------
# 2. Custom Original Shai-Hulud Contribution Graph Engine (1000 x 228)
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
    w, h = 1000, 228
    weeks = stats["weeks"][-53:]
    n_cols = len(weeks)
    cell = 14.3
    gap = 3.6
    grid_w = n_cols * cell + (n_cols - 1) * gap
    gx = (w - grid_w) / 2.0
    gy = 56.0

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
            if m != last_month and (ci - last_month_col) >= 3 and ci < n_cols - 2:
                mx = gx + ci * (cell + gap)
                month_labels.append(
                    f'<text x="{mx:.1f}" y="{gy - 8:.1f}" class="mono" font-size="10.8" font-weight="600" letter-spacing="1.0" fill="{t.text_dim}">{m}</text>'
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
                extra = f' filter="url(#ibadGlow)"'
                spice_nodes.append((ci, ri, cnt))
            elif cnt > 0:
                spice_nodes.append((ci, ri, cnt))
            rects.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.8" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="0.6"{extra}/>'
            )

    anchors: list[tuple[float, float]] = [(gx - 34, gy + 3 * (cell + gap) + cell / 2)]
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
    anchors.append((gx + grid_w + 40, gy + 2.2 * (cell + gap)))
    anchors.append((gx + grid_w + 16, gy + 6.9 * (cell + gap)))
    anchors.append((gx + grid_w * 0.5, gy + 7.2 * (cell + gap)))
    anchors.append((gx - 20, gy + 6.6 * (cell + gap)))
    anchors.append(anchors[0])

    worm_path_d = _smooth_catmull_path(anchors)

    top_nodes = sorted(spice_nodes, key=lambda n: n[2], reverse=True)[:4]
    for i, (ci, ri, _) in enumerate(top_nodes):
        rx, ry = _cell_center(ci, ri, gx, gy, cell, gap)
        ripples.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="7" fill="none" stroke="{t.fremen if i < 2 else t.spice_bright}" stroke-width="1.2" opacity="0.72">'
            f'<animate attributeName="r" values="6;19" dur="3.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0.78;0" dur="3.4s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    dur = 19.0
    n_seg = 14
    seg_els = []
    for i in range(n_seg - 1, -1, -1):
        delay = -(i * 0.145)
        progress = i / (n_seg - 1)
        if i == 0:
            shape = (
                f'<ellipse cx="0" cy="0" rx="11.5" ry="9.4" fill="{t.worm_body}" stroke="{t.worm_ridge}" stroke-width="1.4"/>'
                f'<ellipse cx="2.8" cy="0" rx="6.0" ry="5.6" fill="{t.worm_maw}"/>'
                f'<ellipse cx="3.4" cy="0" rx="3.1" ry="3.1" fill="{t.worm_furnace}" opacity="0.88"/>'
                f'<path d="M 1 -5.5 L 5.5 -1.8 L 1 0 L 5.5 1.8 L 1 5.5" fill="none" stroke="{t.sun_core}" stroke-width="0.9" opacity="0.88"/>'
            )
        else:
            rx = 9.8 - progress * 5.8
            ry = 8.4 - progress * 5.4
            shape = (
                f'<ellipse cx="0" cy="0" rx="{rx:.2f}" ry="{ry:.2f}" '
                f'fill="{t.worm_body}" stroke="{t.worm_ridge}" stroke-width="{1.25 - progress * 0.55:.2f}" '
                f'stroke-opacity="{0.92 - progress * 0.35:.2f}"/>'
                f'<line x1="-1.4" y1="{-ry * 0.72:.2f}" x2="-1.4" y2="{ry * 0.72:.2f}" stroke="{t.spice_deep}" stroke-width="1"/>'
            )
        seg_els.append(
            f'<g>{shape}'
            f'<animateMotion dur="{dur:.1f}s" begin="{delay:.3f}s" repeatCount="indefinite" rotate="auto">'
            f'<mpath href="#wormTrack"/>'
            f'</animateMotion></g>'
        )

    defs = f"""
    <clipPath id="whClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="gridClip"><rect x="{gx - 12:.1f}" y="36" width="{grid_w + 24:.1f}" height="156" rx="8"/></clipPath>
    <linearGradient id="whBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <filter id="ibadGlow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <path id="wormTrack" d="{worm_path_d}" fill="none"/>
    """
    style = f".mono {{ font-family: {MONO_FONT}; }}"

    lg_x = w - 180
    lg_y = 205
    swatches = [t.grid_empty, t.grid_lvl1, t.grid_lvl2, t.grid_lvl3, t.grid_lvl4]
    swatch_els = [
        f'<rect x="{lg_x + i * 16}" y="{lg_y - 10}" width="12" height="12" rx="2.4" fill="{col}" stroke="{t.border}" stroke-width="0.6"/>'
        for i, col in enumerate(swatches)
    ]

    body = f"""
    <g clip-path="url(#whClip)">
      <rect width="{w}" height="{h}" fill="url(#whBg)"/>

      <rect width="{w}" height="32" fill="{t.surface_alt}"/>
      <line x1="0" y1="32" x2="{w}" y2="32" stroke="{t.border}" stroke-width="1"/>
      <g class="mono" font-size="11.5" letter-spacing="1.8">
        <circle cx="20" cy="16" r="3.4" fill="{t.worm_furnace}"/>
        <text x="34" y="20" fill="{t.text_muted}">SHAI-HULUD // CONTRIBUTION TERRAIN</text>
        <text x="{w - 20}" y="20" text-anchor="end" fill="{t.text_dim}">WORM SIGN: DETECTED</text>
      </g>

      <g clip-path="url(#gridClip)">
        {"".join(month_labels)}
        {"".join(rects)}
        <path d="{worm_path_d}" fill="none" stroke="{t.spice}" stroke-width="1.2" stroke-dasharray="4 10" stroke-opacity="0.2"/>
        {"".join(ripples)}
        {"".join(seg_els)}
      </g>

      <text x="{gx:.1f}" y="206" class="mono" font-size="11.4" letter-spacing="1.1" fill="{t.text_muted}">
        {stats["total_contributions"]} CONTRIBUTIONS · {stats["active_days"]} ACTIVE SOLS · STREAK: {stats["longest_streak"]}D
      </text>
      <text x="{lg_x - 10}" y="206" text-anchor="end" class="mono" font-size="10.8" letter-spacing="1.0" fill="{t.text_dim}">LOW</text>
      {"".join(swatch_els)}
      <text x="{lg_x + 5 * 16 + 4}" y="206" class="mono" font-size="10.8" letter-spacing="1.0" fill="{t.text_dim}">MELANGE</text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Shai-Hulud — Contribution Graph Sandworm",
        defs, style, body,
        "Custom procedural Shai-Hulud sandworm gliding across Assareth's live GitHub contribution graph.",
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
        (ASSETS / f"spice_harvest_{t.name}.svg").write_text(build_spice_harvest(t, stats), encoding="utf-8")
        (ASSETS / f"shai_hulud_{t.name}.svg").write_text(build_shai_hulud(t, stats), encoding="utf-8")

    print(
        f"Generated dynamic Arrakis SVGs for @{stats['login']}: "
        f"{stats['total_contributions']} contributions, {stats['public_repos_total']} public repos."
    )


if __name__ == "__main__":
    main()
