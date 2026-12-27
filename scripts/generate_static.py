"""Generate all static procedural Arrakis SVGs (dark + light themes).

Uses Python 3 standard library only. All animations are pure CSS/SMIL (no JS)
and fully compatible with GitHub's README image renderer.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from theme import MONO_FONT, SANS_FONT, THEMES, Theme, assareth_wordmark_paths, svg_wrap, xml_esc

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


# ---------------------------------------------------------------------------
# 1. Cinematic Banner — Monolith of Arrakis (1200 x 360)
# ---------------------------------------------------------------------------
def build_banner(t: Theme) -> str:
    w, h = 1200, 360
    rng = random.Random(42)

    # Sculpted 4-layer parallax dune curves
    def dune_path(base_y: float, amp1: float, freq1: float, ph1: float, amp2: float, freq2: float, ph2: float, span: int = 1360) -> str:
        pts = []
        steps = 28
        for i in range(steps + 1):
            x = -80 + (span * i) / steps
            y = (
                base_y
                + math.sin(i * freq1 + ph1) * amp1
                + math.cos(i * freq2 + ph2) * amp2
            )
            pts.append((x, y))
        d = f"M {pts[0][0]:.1f} {h + 20} L {pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(1, len(pts)):
            px, py = pts[i - 1]
            cx, cy = pts[i]
            mx = (px + cx) / 2.0
            my = (py + cy) / 2.0
            d += f" Q {px:.1f} {py:.1f} {mx:.1f} {my:.1f}"
        d += f" L {pts[-1][0]:.1f} {pts[-1][1]:.1f} L {pts[-1][0]:.1f} {h + 20} Z"
        return d

    d1 = dune_path(224, 24, 0.34, 0.4, 9, 0.78, 1.2)
    d2 = dune_path(258, 22, 0.42, 2.0, 10, 0.90, 0.1)
    d3 = dune_path(292, 20, 0.36, 4.1, 8, 0.72, 2.4)
    d4 = dune_path(326, 15, 0.46, 1.4, 6, 0.95, 3.0)

    # Subtle wind-swept spice particles
    particles = []
    for i in range(34):
        y = rng.uniform(46, 336)
        x0 = rng.uniform(-60, 1180)
        r = rng.uniform(0.9, 2.3)
        dur = rng.uniform(11.0, 24.0)
        delay = -rng.uniform(0, dur)
        is_blue = i in (5, 17, 29)
        color = t.fremen_glow if is_blue else (t.spice_bright if i % 3 == 0 else t.sun_core)
        op = rng.uniform(0.32, 0.78) if is_blue else rng.uniform(0.18, 0.52)
        dy = rng.uniform(-14, 10)
        particles.append(
            f'<circle cx="{x0:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="-90 0" to="160 {dy:.1f}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;{op:.2f};{op:.2f};0" '
            f'keyTimes="0;0.18;0.82;1" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Custom geometric wordmark ASSARETH
    word_paths, total_w, left_x = assareth_wordmark_paths(cx=w / 2.0, cy=156.0, letter_h=54.0, letter_w=38.0, gap=22.0)
    wordmark_els = []
    for i, d in enumerate(word_paths):
        delay = 0.25 + i * 0.055
        wordmark_els.append(
            f'<path d="{d}" fill="none" stroke="url(#wordGrad)" stroke-width="3.6" '
            f'stroke-linecap="square" stroke-linejoin="miter" pathLength="100" '
            f'stroke-dasharray="100" stroke-dashoffset="100">'
            f'<animate attributeName="stroke-dashoffset" from="100" to="0" '
            f'dur="1.05s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f"</path>"
        )

    # Subtle sand-crest glint line beneath wordmark
    rule_half = total_w * 0.52

    defs = f"""
    <clipPath id="cardClip"><rect width="{w}" height="{h}" rx="18"/></clipPath>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.bg_deep}"/>
      <stop offset="48%" stop-color="{t.bg}"/>
      <stop offset="100%" stop-color="{t.sun_halo}" stop-opacity="0.65"/>
    </linearGradient>
    <radialGradient id="sunHalo" cx="50%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{t.sun_mid}" stop-opacity="0.46"/>
      <stop offset="42%" stop-color="{t.sun_halo}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{t.bg}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunDisc" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.sun_core}"/>
      <stop offset="55%" stop-color="{t.sun_mid}"/>
      <stop offset="100%" stop-color="{t.sun_halo}"/>
    </linearGradient>
    <linearGradient id="wordGrad" gradientUnits="userSpaceOnUse" x1="0" y1="124" x2="0" y2="188">
      <stop offset="0%" stop-color="{t.text}"/>
      <stop offset="100%" stop-color="{t.spice_bright if t.name == 'dark' else t.spice_deep}"/>
    </linearGradient>
    <linearGradient id="duneHaze" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.sun_mid}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{t.bg}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.spice_bright}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t.sun_core}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t.spice_bright}" stop-opacity="0"/>
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="16"/>
    </filter>
    <filter id="tinyGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <mask id="wordMask">
      <g stroke="#fff" stroke-width="6" fill="none" stroke-linecap="square">
        {"".join(f'<path d="{d}"/>' for d in word_paths)}
      </g>
    </mask>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .dune-drift-1 {{ animation: drift1 18s ease-in-out infinite alternate; }}
    .dune-drift-2 {{ animation: drift2 23s ease-in-out infinite alternate; }}
    .ring-pulse {{ transform-origin: 600px 186px; animation: ringPulse 9s ease-in-out infinite; }}
    .ring-spin {{ transform-origin: 600px 186px; animation: ringSpin 72s linear infinite; }}
    .ornithopter {{ animation: fly 28s linear infinite; }}
    .worm-ripple {{ animation: ripple 14s ease-in-out infinite; }}
    @keyframes drift1 {{ from {{ transform: translateX(-14px); }} to {{ transform: translateX(14px); }} }}
    @keyframes drift2 {{ from {{ transform: translateX(18px); }} to {{ transform: translateX(-18px); }} }}
    @keyframes ringPulse {{ 0%, 100% {{ transform: scale(1); opacity: 0.42; }} 50% {{ transform: scale(1.035); opacity: 0.65; }} }}
    @keyframes ringSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes fly {{
      0% {{ transform: translate(400px, 146px) scale(0.8); opacity: 0; }}
      12% {{ opacity: 0.55; }}
      50% {{ transform: translate(620px, 128px) scale(1); opacity: 0.62; }}
      88% {{ opacity: 0.45; }}
      100% {{ transform: translate(840px, 118px) scale(0.75); opacity: 0; }}
    }}
    @keyframes ripple {{
      0%, 100% {{ transform: translateX(-60px); opacity: 0; }}
      20% {{ opacity: 0.5; }}
      50% {{ transform: translateX(120px); opacity: 0.72; }}
      80% {{ opacity: 0.25; }}
    }}
    """

    # Tiny distant ornithopter silhouette (easter egg)
    ornithopter = (
        f'<g class="ornithopter" fill="{t.bg_deep if t.name == "dark" else t.dune_4}">'
        f'<ellipse cx="0" cy="0" rx="5.5" ry="1.8"/>'
        f'<path d="M -5 0 L -13 -1.2 L -11 0.8 Z"/>'
        f'<path d="M -1 -1 L -8 -7 L 1 -1.5 Z">'
        f'<animateTransform attributeName="transform" type="rotate" values="-12;16;-12" dur="0.35s" repeatCount="indefinite"/>'
        f'</path>'
        f'<path d="M 1 -1 L 8 -7 L -1 -1.5 Z">'
        f'<animateTransform attributeName="transform" type="rotate" values="12;-16;12" dur="0.35s" repeatCount="indefinite"/>'
        f'</path>'
        f'</g>'
    )

    body = f"""
    <g clip-path="url(#cardClip)">
      <!-- Sky -->
      <rect width="{w}" height="{h}" fill="url(#sky)"/>
      <circle cx="600" cy="186" r="290" fill="url(#sunHalo)" filter="url(#softGlow)"/>

      <!-- Subtle celestial reticle & orbital rings -->
      <g class="ring-pulse" fill="none" stroke="{t.spice}" stroke-width="0.9" stroke-opacity="0.48">
        <circle cx="600" cy="186" r="144"/>
        <circle cx="600" cy="186" r="176" stroke-dasharray="3 9"/>
      </g>
      <g class="ring-spin" fill="none" stroke="{t.fremen}" stroke-width="0.8" stroke-opacity="0.28">
        <circle cx="600" cy="186" r="206" stroke-dasharray="48 160 12 180"/>
        <circle cx="600" cy="20" r="2.2" fill="{t.fremen_glow}" stroke="none"/>
      </g>

      <!-- Setting Arrakis Sun -->
      <circle cx="600" cy="186" r="110" fill="url(#sunDisc)" opacity="0.9">
        <animate attributeName="opacity" values="0.82;0.94;0.82" dur="8s" repeatCount="indefinite"/>
      </circle>
      <!-- Subtle eclipse crescent shadow -->
      <circle cx="600" cy="172" r="102" fill="{t.bg}" opacity="{0.18 if t.name == 'dark' else 0.08}"/>

      <!-- Distant ornithopter easter egg crossing sun -->
      {ornithopter}

      <!-- Monumental crosshair hairlines -->
      <g stroke="{t.border_strong}" stroke-width="0.7" opacity="0.38">
        <line x1="48" y1="36" x2="1152" y2="36"/>
        <line x1="48" y1="186" x2="210" y2="186"/>
        <line x1="990" y1="186" x2="1152" y2="186"/>
      </g>

      <!-- Top telemetry strip -->
      <g class="mono" font-size="10.5" letter-spacing="2.6" fill="{t.text_muted}" opacity="0.88">
        <text x="54" y="28">ARR-43.7228 // 10.4017</text>
        <text x="1146" y="28" text-anchor="end">IMPERIAL ARCHIVE · ASSARETH</text>
      </g>
      <circle cx="42" cy="24.5" r="2.8" fill="{t.fremen}" filter="url(#tinyGlow)">
        <animate attributeName="opacity" values="0.5;1;0.5" dur="3.4s" repeatCount="indefinite"/>
      </circle>

      <!-- Dune Layer 1 (far) -->
      <g class="dune-drift-1">
        <path d="{d1}" fill="{t.dune_1}"/>
      </g>
      <rect x="0" y="210" width="{w}" height="150" fill="url(#duneHaze)"/>

      <!-- Dune Layer 2 (mid) -->
      <g class="dune-drift-2">
        <path d="{d2}" fill="{t.dune_2}"/>
        <!-- Faint sandworm ridge sign moving along mid dune -->
        <path class="worm-ripple" d="M 380 264 Q 420 255 462 264 Q 420 261 380 264 Z" fill="{t.spice_bright}" opacity="0.3"/>
      </g>

      <!-- Dune Layer 3 -->
      <path d="{d3}" fill="{t.dune_3}"/>
      <path d="{d3}" fill="none" stroke="{t.spice}" stroke-width="0.8" stroke-opacity="0.28"/>

      <!-- Dune Layer 4 (foreground) -->
      <path d="{d4}" fill="{t.dune_4}"/>

      <!-- Floating Spice particles -->
      <g>{"".join(particles)}</g>

      <!-- Wordmark subtle backplate glow -->
      <rect x="{left_x - 36:.1f}" y="116" width="{total_w + 72:.1f}" height="82" rx="8" fill="{t.bg}" opacity="{0.36 if t.name == 'dark' else 0.14}" filter="url(#softGlow)"/>

      <!-- Monumental ASSARETH Wordmark -->
      <g>
        {"".join(wordmark_els)}
      </g>
      <!-- Sweeping sheen across wordmark strokes -->
      <g mask="url(#wordMask)">
        <rect x="-260" y="110" width="220" height="92" fill="url(#sheenGrad)">
          <animateTransform attributeName="transform" type="translate" from="-260 0" to="1460 0" dur="9.5s" begin="1.4s" repeatCount="indefinite"/>
        </rect>
      </g>

      <!-- Animated hairline divider under wordmark -->
      <line x1="{w/2:.1f}" y1="204" x2="{w/2:.1f}" y2="204" stroke="{t.spice}" stroke-width="1.2" opacity="0.88">
        <animate attributeName="x1" from="{w/2:.1f}" to="{w/2 - rule_half:.1f}" dur="0.9s" begin="0.9s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
        <animate attributeName="x2" from="{w/2:.1f}" to="{w/2 + rule_half:.1f}" dur="0.9s" begin="0.9s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
      </line>
      <polygon points="{w/2:.1f},200 {w/2+4.5:.1f},204 {w/2:.1f},208 {w/2-4.5:.1f},204" fill="{t.fremen}" opacity="0">
        <animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="1.5s" fill="freeze"/>
      </polygon>

      <!-- Subtitle & Coordinates -->
      <g class="mono" text-anchor="middle">
        <text x="600" y="232" font-size="13.5" letter-spacing="8.5" fill="{t.text}" opacity="0">
          ENGINEERING THE UNKNOWN
          <animate attributeName="opacity" from="0" to="0.94" dur="0.9s" begin="1.25s" fill="freeze"/>
        </text>
        <text x="600" y="256" font-size="10.2" letter-spacing="3.2" fill="{t.spice_bright if t.name == 'dark' else t.spice_deep}" opacity="0">
          ERSI ZYKA  ·  COMPUTER ENGINEERING @ UNIPI  ·  AI · ROBOTICS · SYSTEMS
          <animate attributeName="opacity" from="0" to="0.88" dur="0.9s" begin="1.65s" fill="freeze"/>
        </text>
      </g>

      <!-- Bottom status bar -->
      <g class="mono" font-size="9.5" letter-spacing="2.2" fill="{t.spice_bright if t.name == 'dark' else t.text}" opacity="0.72">
        <text x="54" y="340">SIETCH TABR // NODE-PISA</text>
        <text x="1146" y="340" text-anchor="end">THE SPICE MUST FLOW</text>
      </g>

      <!-- Subtle vignette / edge border -->
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="17.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.72"/>
    </g>
    """
    return svg_wrap(
        w,
        h,
        "ASSARETH — Engineering the Unknown | Arrakis Horizon",
        defs,
        style,
        body,
        "Animated Arrakis desert landscape with setting sun, orbital rings, parallax dunes, spice particles, and the geometric ASSARETH wordmark.",
    )


# ---------------------------------------------------------------------------
# 2. Fremen Portrait & Mentat Terminal (1200 x 350)
# ---------------------------------------------------------------------------
def _generate_fremen_ascii_grid() -> list[tuple[int, int, str, str]]:
    """
    Procedurally generate a hooded Fremen stillsuit silhouette with
    piercing glowing Eyes of Ibad using mathematical signed distance fields.
    Returns list of (col, row, char, role) where role in {'hood','face','mask','eye','pupil','dust'}.
    """
    cols, rows = 44, 24
    cells: list[tuple[int, int, str, str]] = []
    cx = (cols - 1) / 2.0

    for r in range(rows):
        ny = (r - 11.2) / 10.5  # -1.07 .. +1.22
        for c in range(cols):
            nx = (c - cx) / 15.5  # roughly -1.4 .. +1.4

            # Hood outer silhouette (slightly pointed at top, draping shoulders below)
            shoulder_flare = max(0.0, ny - 0.15) * 0.72
            hood_rx = 0.76 + shoulder_flare - max(0.0, -ny - 0.35) * 0.42
            hood_dist = (nx / max(hood_rx, 0.15)) ** 2 + ((ny + 0.02) / 0.96) ** 2

            # Inner face shadow cavity
            face_rx = 0.44 - max(0.0, ny - 0.1) * 0.14 - max(0.0, -ny - 0.25) * 0.18
            face_dist = (nx / max(face_rx, 0.12)) ** 2 + ((ny + 0.06) / 0.56) ** 2

            # Check eyes (almond-shaped glowing Fremen Blue)
            eye_y = -0.14
            lx = (nx + 0.195) / 0.115
            rx = (nx - 0.195) / 0.115
            ey = (ny - eye_y) / 0.068
            # Subtle fierce slant
            left_eye = lx * lx + (ey + lx * 0.18) ** 2
            right_eye = rx * rx + (ey - rx * 0.18) ** 2

            if left_eye < 0.32 or right_eye < 0.32:
                cells.append((c, r, "@", "pupil"))
                continue
            if left_eye < 1.05 or right_eye < 1.05:
                cells.append((c, r, "#", "eye"))
                continue

            # Stillsuit nose/mouth breathing mask (below eyes)
            if face_dist < 1.0 and ny > 0.04:
                # Triangular ridge & respirator lines
                ridge = abs(nx) < 0.075 and ny < 0.38
                vent = (r % 2 == 0) and abs(nx) < 0.24 and ny > 0.12
                if ridge:
                    cells.append((c, r, "|", "mask"))
                elif vent:
                    cells.append((c, r, "=", "mask"))
                else:
                    cells.append((c, r, ":", "face"))
                continue

            # Inside hood face cavity (dark negative space for contrast!)
            if face_dist < 1.0:
                if ny < -0.28 and abs(nx) < 0.32:
                    cells.append((c, r, ".", "face"))
                continue

            # Hood fabric shading with subtle directional desert rim light on the right
            if hood_dist < 1.0:
                edge = hood_dist
                light = 0.5 + 0.5 * nx - 0.15 * ny
                if edge > 0.80:
                    ch = "+" if light > 0.55 else "."
                elif light > 0.68:
                    ch = "#"
                elif light > 0.45:
                    ch = "*"
                elif light > 0.25:
                    ch = ":"
                else:
                    ch = "."
                cells.append((c, r, ch, "hood"))
            elif hood_dist < 1.24 and ((c * 7 + r * 13) % 11 == 0):
                cells.append((c, r, ".", "dust"))
    return cells


def build_fremen_mentat(t: Theme) -> str:
    w, h = 1200, 350
    cells = _generate_fremen_ascii_grid()

    # Left panel ASCII portrait rendering
    art_x0 = 42
    art_y0 = 58
    dx = 8.4
    dy = 11.4

    glyphs = []
    eye_glyphs = []
    for c, r, ch, role in cells:
        x = art_x0 + c * dx
        y = art_y0 + r * dy
        if role == "eye":
            eye_glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.fremen}" font-weight="700">{xml_esc(ch)}</text>')
        elif role == "pupil":
            eye_glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.fremen_glow}" font-weight="700">{xml_esc(ch)}</text>')
        elif role == "mask":
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.72">{xml_esc(ch)}</text>')
        elif role == "hood":
            col = t.spice_bright if ch == "#" else (t.spice if ch in ("*", "+") else t.text_dim)
            op = 0.86 if ch == "#" else (0.58 if ch in ("*", "+") else 0.42)
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" opacity="{op:.2f}">{xml_esc(ch)}</text>')
        elif role == "face":
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.text_dim}" opacity="0.34">{xml_esc(ch)}</text>')
        else:
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.22">{xml_esc(ch)}</text>')

    # Terminal lines on the right panel
    tx = 466
    lines = [
        ("boot", "$ mentat --init --subject assareth", t.spice_bright if t.name == "dark" else t.spice_deep, 0.2),
        ("ok",   "[ OK ] Spice calibration active · Eyes of Ibad verified", t.fremen, 0.65),
        ("sep",  "─────────────────────────────────────────────────────────", t.border_strong, 0.95),
        ("kv",   "IDENTITY     ::  Ersi Zyka  //  @Assareth", t.text, 1.15),
        ("kv",   "INSTITUTION  ::  Computer Engineering, University of Pisa", t.text, 1.38),
        ("kv",   "LOCATION     ::  Italy  [43.7228° N, 10.4017° E]", t.text_muted, 1.60),
        ("kv",   "DOMAINS      ::  AI · Embodied AI · Robotics · Systems", t.text, 1.82),
        ("kv",   "ENGINEERING  ::  Software Dev · Linux · Automation · Self-Hosting", t.text_muted, 2.04),
        ("kv",   "PRIMARY      ::  Python · Kotlin · C/C++ · TypeScript · Shell", t.spice_bright if t.name == "dark" else t.spice_deep, 2.26),
        ("kv",   "FLAGSHIPS    ::  OpsDeck  ·  KestrelTV  ·  KestrelMobile", t.text, 2.48),
        ("sep",  "─────────────────────────────────────────────────────────", t.border_strong, 2.72),
        ("lit",  "> \"Fear is the mind-killer. Ship clean systems.\"", t.fremen_glow if t.name == "dark" else t.fremen, 3.0),
    ]

    term_els = []
    ty0 = 75
    step_y = 18.6
    for i, (kind, text, color, delay) in enumerate(lines):
        y = ty0 + i * step_y
        weight = "600" if kind in ("boot", "lit") else "400"
        size = "11.5" if kind != "sep" else "10.0"
        term_els.append(
            f'<text x="{tx}" y="{y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" opacity="0">'
            f'{xml_esc(text)}'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.38s" begin="{delay:.2f}s" fill="freeze"/>'
            f'</text>'
        )

    # Diagnostic bars under terminal
    diag_y = 324
    bars = [
        ("SYSTEMS", 0.90, t.spice),
        ("AI / ML", 0.84, t.fremen),
        ("ROBOTICS", 0.72, t.spice_bright if t.name == "dark" else t.spice_deep),
        ("LINUX", 0.92, t.fremen),
    ]
    diag_els = []
    bw = 110
    for i, (label, pct, col) in enumerate(bars):
        bx = tx + i * 168
        fill_w = bw * pct
        diag_els.append(
            f'<g>'
            f'<text x="{bx}" y="{diag_y - 6}" font-size="9" letter-spacing="1.8" fill="{t.text_dim}">{label}</text>'
            f'<rect x="{bx}" y="{diag_y}" width="{bw}" height="4" rx="2" fill="{t.border}"/>'
            f'<rect x="{bx}" y="{diag_y}" width="0" height="4" rx="2" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{fill_w:.1f}" dur="1.1s" begin="{2.2 + i * 0.14:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f'</rect></g>'
        )

    defs = f"""
    <clipPath id="fmClip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
    <clipPath id="artClip"><rect x="20" y="42" width="408" height="288" rx="10"/></clipPath>
    <linearGradient id="fmBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <radialGradient id="eyeGlow" cx="50%" cy="40%" r="42%">
      <stop offset="0%" stop-color="{t.fremen}" stop-opacity="{0.36 if t.name == 'dark' else 0.18}"/>
      <stop offset="100%" stop-color="{t.fremen}" stop-opacity="0"/>
    </radialGradient>
    <filter id="fremenBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .eyes {{ animation: eyePulse 4.6s ease-in-out infinite; }}
    .scanline {{ animation: scan 7.5s linear infinite; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes eyePulse {{
      0%, 100% {{ opacity: 0.92; }}
      46% {{ opacity: 1; }}
      50% {{ opacity: 0.18; }}
      54% {{ opacity: 1; }}
      82% {{ opacity: 0.85; }}
    }}
    @keyframes scan {{
      0% {{ transform: translateY(-20px); opacity: 0; }}
      10% {{ opacity: 0.18; }}
      90% {{ opacity: 0.18; }}
      100% {{ transform: translateY(300px); opacity: 0; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    """

    body = f"""
    <g clip-path="url(#fmClip)">
      <rect width="{w}" height="{h}" fill="url(#fmBg)"/>

      <!-- Header Bar -->
      <rect width="{w}" height="34" fill="{t.surface_alt}"/>
      <line x1="0" y1="34" x2="{w}" y2="34" stroke="{t.border}" stroke-width="1"/>
      <g class="mono" font-size="10" letter-spacing="2.2">
        <circle cx="22" cy="17" r="3.4" fill="{t.fremen}"/>
        <circle cx="36" cy="17" r="3.4" fill="{t.spice}"/>
        <circle cx="50" cy="17" r="3.4" fill="{t.border_strong}"/>
        <text x="68" y="20.5" fill="{t.text_muted}">SIETCH_TERMINAL // MENTAT-09</text>
        <text x="{w - 22}" y="20.5" text-anchor="end" fill="{t.text_dim}">STATUS: NOMINAL</text>
      </g>

      <!-- Left Panel: Procedural Fremen ASCII Portrait -->
      <g clip-path="url(#artClip)">
        <rect x="20" y="42" width="408" height="288" rx="10" fill="{t.bg_deep}"/>
        <ellipse cx="224" cy="154" rx="126" ry="70" fill="url(#eyeGlow)"/>
        <!-- Sweeping subtle scanline -->
        <rect class="scanline" x="20" y="42" width="408" height="2" fill="{t.fremen}"/>
        <g class="mono" font-size="10.4" text-anchor="middle">
          {"".join(glyphs)}
        </g>
        <g class="mono eyes" font-size="10.4" text-anchor="middle" filter="url(#fremenBlur)">
          {"".join(eye_glyphs)}
        </g>
        <rect x="20.5" y="42.5" width="407" height="287" rx="9.5" fill="none" stroke="{t.border}" stroke-width="1"/>
        <text x="32" y="320" class="mono" font-size="9" letter-spacing="1.6" fill="{t.text_dim}">FREMEN_ID // IBAD_INDEX: HIGH</text>
      </g>

      <!-- Vertical Divider -->
      <line x1="446" y1="50" x2="446" y2="332" stroke="{t.border}" stroke-width="1" stroke-dasharray="3 5"/>

      <!-- Right Panel: Mentat Terminal -->
      <g class="mono">
        {"".join(term_els)}
        <!-- Blinking terminal cursor -->
        <rect class="cursor" x="{tx + 340}" y="{ty0 + 11 * step_y - 9.5:.1f}" width="7.5" height="12" fill="{t.fremen}"/>
        {"".join(diag_els)}
      </g>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="15.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.72"/>
    </g>
    """
    return svg_wrap(
        w,
        h,
        "Fremen Portrait & Mentat Terminal — Ersi Zyka (@Assareth)",
        defs,
        style,
        body,
        "Dual-panel Sietch terminal showing a procedural ASCII Fremen portrait with glowing blue Eyes of Ibad and a Mentat identity readout.",
    )


# ---------------------------------------------------------------------------
# 3. Imperial Archives Project Cards (580 x 210)
# ---------------------------------------------------------------------------
def _archive_card_base(
    t: Theme,
    code: str,
    title: str,
    subtitle: str,
    desc_lines: list[str],
    tags: list[str],
    accent: str,
    motif_svg: str,
    badge: str = "",
) -> str:
    w, h = 580, 210

    tag_els = []
    tx = 28
    for tag in tags:
        tw = max(46, len(tag) * 6.9 + 18)
        tag_els.append(
            f'<rect x="{tx:.1f}" y="166" width="{tw:.1f}" height="21" rx="4" '
            f'fill="{t.surface_alt}" stroke="{t.border}" stroke-width="0.9"/>'
            f'<text x="{tx + tw / 2:.1f}" y="180" text-anchor="middle" class="mono" '
            f'font-size="9.5" fill="{t.text_muted}">{xml_esc(tag)}</text>'
        )
        tx += tw + 8

    desc_els = []
    for i, line in enumerate(desc_lines):
        desc_els.append(
            f'<text x="28" y="{104 + i * 18}" class="sans" font-size="12.5" fill="{t.text_muted}">{xml_esc(line)}</text>'
        )

    badge_el = ""
    if badge:
        bw = len(badge) * 6.8 + 18
        badge_el = (
            f'<rect x="{w - 24 - bw:.1f}" y="18" width="{bw:.1f}" height="20" rx="4" '
            f'fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="0.9" stroke-opacity="0.65"/>'
            f'<text x="{w - 24 - bw / 2:.1f}" y="31.5" text-anchor="middle" class="mono" '
            f'font-size="9" letter-spacing="1.2" fill="{accent}">{xml_esc(badge)}</text>'
        )

    defs = f"""
    <clipPath id="acClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <linearGradient id="acBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <linearGradient id="acTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.9"/>
      <stop offset="55%" stop-color="{accent}" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .spin-slow {{ transform-origin: 488px 104px; animation: spin 26s linear infinite; }}
    .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
    .wave {{ animation: dash 7s linear infinite; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @keyframes dash {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -120; }} }}
    """

    body = f"""
    <g clip-path="url(#acClip)">
      <rect width="{w}" height="{h}" fill="url(#acBg)"/>
      <rect x="0" y="0" width="{w}" height="2.4" fill="url(#acTop)"/>

      <!-- Procedural motif on right side -->
      <g opacity="0.92">{motif_svg}</g>

      <!-- Archive Header -->
      <text x="28" y="31" class="mono" font-size="9.5" letter-spacing="2.2" fill="{accent}">{xml_esc(code)}</text>
      {badge_el}

      <!-- Title -->
      <text x="28" y="64" class="sans" font-size="25" font-weight="700" letter-spacing="0.8" fill="{t.text}">{xml_esc(title)}</text>
      <text x="28" y="82" class="mono" font-size="10.2" letter-spacing="1.4" fill="{t.text_dim}">{xml_esc(subtitle)}</text>

      <!-- Description -->
      {"".join(desc_els)}

      <!-- Tech Tags -->
      {"".join(tag_els)}

      <!-- Arrow indicator -->
      <g class="mono" font-size="11" fill="{accent}">
        <text x="{w - 28}" y="180" text-anchor="end">OPEN ↗</text>
      </g>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border}" stroke-width="1.2"/>
    </g>
    """
    return svg_wrap(w, h, f"Imperial Archive — {title}", defs, style, body, subtitle)


def build_archive_cards(t: Theme) -> dict[str, str]:
    cards: dict[str, str] = {}

    # 1. OpsDeck — telemetry pulse & node ring
    ops_motif = f"""
      <g transform="translate(0,0)">
        <circle class="spin-slow" cx="488" cy="104" r="56" fill="none" stroke="{t.fremen}" stroke-width="0.9" stroke-dasharray="6 8" opacity="0.45"/>
        <circle cx="488" cy="104" r="38" fill="none" stroke="{t.border_strong}" stroke-width="0.9" opacity="0.6"/>
        <circle class="pulse" cx="488" cy="104" r="7" fill="{t.fremen}"/>
        <path class="wave" d="M 420 104 L 448 104 L 458 84 L 470 124 L 484 74 L 498 118 L 510 92 L 520 104 L 552 104"
              fill="none" stroke="{t.fremen_glow if t.name == 'dark' else t.fremen}" stroke-width="1.6" stroke-dasharray="8 4" stroke-linecap="round"/>
      </g>
    """
    cards["opsdeck"] = _archive_card_base(
        t,
        "ARCHIVE 01 // COMMAND DECK",
        "OpsDeck",
        "SELF-HOSTED CONTROL PANEL & AI AGENT HUB",
        [
            "Unified Linux server control panel with live telemetry,",
            "Docker, systemd, multi-tab SSH, backups, and MCP/CLI",
            "deployments built for autonomous coding agents.",
        ],
        ["Python", "TypeScript", "Docker", "MCP", "SSH"],
        t.fremen,
        ops_motif,
        "FLAGSHIP",
    )

    # 2. KestrelTV — anamorphic cinema frame & playback line
    ktv_motif = f"""
      <g>
        <rect x="424" y="64" width="126" height="72" rx="6" fill="none" stroke="{t.spice}" stroke-width="1.2" opacity="0.7"/>
        <rect x="434" y="74" width="106" height="52" rx="3" fill="{t.spice}" fill-opacity="0.06"/>
        <polygon points="480,90 480,110 498,100" fill="{t.spice_bright if t.name == 'dark' else t.spice}" class="pulse"/>
        <line x1="434" y1="146" x2="540" y2="146" stroke="{t.border_strong}" stroke-width="2" stroke-linecap="round"/>
        <line x1="434" y1="146" x2="460" y2="146" stroke="{t.spice_bright if t.name == 'dark' else t.spice}" stroke-width="2.4" stroke-linecap="round">
          <animate attributeName="x2" values="438;538;438" dur="7.5s" repeatCount="indefinite"/>
        </line>
      </g>
    """
    cards["kestreltv"] = _archive_card_base(
        t,
        "ARCHIVE 02 // MEDIA ENGINE",
        "KestrelTV",
        "ANDROID TV MEDIA PLAYER FORK (GPLv3)",
        [
            "Performance-focused Android TV fork of Nuvio TV.",
            "Hardened Media3 playback, stripped startup stalls,",
            "integrated updater, tuned for low-RAM Smart TVs.",
        ],
        ["Kotlin", "Compose", "Media3", "Android TV"],
        t.spice_bright if t.name == "dark" else t.spice,
        ktv_motif,
        "FORK",
    )

    # 3. KestrelMobile — handheld viewport & efficiency bars
    km_motif = f"""
      <g>
        <rect x="462" y="54" width="56" height="98" rx="9" fill="none" stroke="{t.spice}" stroke-width="1.3" opacity="0.72"/>
        <rect x="480" y="60" width="20" height="3" rx="1.5" fill="{t.border_strong}"/>
        <rect x="472" y="76" width="36" height="6" rx="2" fill="{t.fremen}" opacity="0.8"/>
        <rect x="472" y="88" width="26" height="5" rx="2" fill="{t.spice}" opacity="0.65">
          <animate attributeName="width" values="18;36;24;18" dur="4.2s" repeatCount="indefinite"/>
        </rect>
        <rect x="472" y="99" width="32" height="5" rx="2" fill="{t.spice}" opacity="0.45">
          <animate attributeName="width" values="32;20;36;32" dur="5.0s" repeatCount="indefinite"/>
        </rect>
        <rect x="472" y="110" width="22" height="5" rx="2" fill="{t.fremen}" opacity="0.55"/>
        <circle cx="490" cy="138" r="3" fill="{t.fremen}" class="pulse"/>
      </g>
    """
    cards["kestrelmobile"] = _archive_card_base(
        t,
        "ARCHIVE 03 // FIELD TERMINAL",
        "KestrelMobile",
        "ANDROID-ONLY FORK OF NUVIO MOBILE (GPLv3)",
        [
            "Streamlined Android media client with local-first",
            "defaults, memory and catalog optimizations, and",
            "reproducible emulator benchmark audits.",
        ],
        ["Kotlin", "Android", "Compose", "Perf"],
        t.spice,
        km_motif,
        "FORK",
    )

    # 4. KestrelAddon — relay arcs & signal pulses
    ka_motif = f"""
      <g>
        <circle cx="488" cy="104" r="5" fill="{t.fremen_glow if t.name == 'dark' else t.fremen}"/>
        <circle cx="488" cy="104" r="18" fill="none" stroke="{t.fremen}" stroke-width="1.1" opacity="0.7">
          <animate attributeName="r" values="12;56" dur="3.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.85;0" dur="3.6s" repeatCount="indefinite"/>
        </circle>
        <circle cx="488" cy="104" r="18" fill="none" stroke="{t.spice}" stroke-width="1.1" opacity="0.7">
          <animate attributeName="r" values="12;56" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.85;0" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
        </circle>
        <circle cx="446" cy="84" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <circle cx="530" cy="82" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <circle cx="488" cy="150" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <line x1="446" y1="84" x2="488" y2="104" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
        <line x1="530" y1="82" x2="488" y2="104" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
        <line x1="488" y1="150" x2="488" y2="104" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
      </g>
    """
    cards["kestreladdon"] = _archive_card_base(
        t,
        "ARCHIVE 04 // SIGNAL RELAY",
        "KestrelAddon",
        "SELF-HOSTED STREMIO & KESTRELTV ADDON",
        [
            "Multi-Debrid Torznab bridge for Il Corsaro Blu with",
            "Bring-Your-Own-Keys public configuration, SSRF",
            "protection, and owner-gated server mode.",
        ],
        ["JavaScript", "Stremio", "Multi-Debrid", "Self-Hosted"],
        t.fremen,
        ka_motif,
        "SELF-HOSTED",
    )
    return cards


def build_mini_archive_card(t: Theme, code: str, title: str, desc: str, tags: list[str], accent: str) -> str:
    w, h = 580, 108
    tag_els = []
    tx = 24
    for tag in tags:
        tw = max(44, len(tag) * 6.5 + 16)
        tag_els.append(
            f'<rect x="{tx:.1f}" y="72" width="{tw:.1f}" height="19" rx="4" '
            f'fill="{t.surface_alt}" stroke="{t.border}" stroke-width="0.8"/>'
            f'<text x="{tx + tw / 2:.1f}" y="84.5" text-anchor="middle" class="mono" '
            f'font-size="9" fill="{t.text_muted}">{xml_esc(tag)}</text>'
        )
        tx += tw + 7
    defs = f"""
    <clipPath id="mcClip"><rect width="{w}" height="{h}" rx="12"/></clipPath>
    <linearGradient id="mcBg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    """
    style = f".mono {{ font-family: {MONO_FONT}; }} .sans {{ font-family: {SANS_FONT}; }}"
    body = f"""
    <g clip-path="url(#mcClip)">
      <rect width="{w}" height="{h}" fill="url(#mcBg)"/>
      <rect x="0" y="0" width="3.5" height="{h}" fill="{accent}" opacity="0.88"/>
      <text x="24" y="25" class="mono" font-size="9" letter-spacing="1.8" fill="{accent}">{xml_esc(code)}</text>
      <text x="24" y="45" class="sans" font-size="15.5" font-weight="700" fill="{t.text}">{xml_esc(title)}</text>
      <text x="24" y="62" class="sans" font-size="11.5" fill="{t.text_muted}">{xml_esc(desc)}</text>
      {"".join(tag_els)}
      <text x="{w - 22}" y="84.5" text-anchor="end" class="mono" font-size="10" fill="{accent}">ARCHIVE ↗</text>
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border}" stroke-width="1"/>
    </g>
    """
    return svg_wrap(w, h, title, defs, style, body, desc)


# ---------------------------------------------------------------------------
# 4. Minimalist Horizon Divider (1200 x 28) & Footer (1200 x 76)
# ---------------------------------------------------------------------------
def build_divider(t: Theme) -> str:
    w, h = 1200, 28
    defs = f"""
    <linearGradient id="divLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.border}" stop-opacity="0"/>
      <stop offset="20%" stop-color="{t.border_strong}" stop-opacity="0.75"/>
      <stop offset="50%" stop-color="{t.spice}" stop-opacity="1"/>
      <stop offset="80%" stop-color="{t.border_strong}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t.border}" stop-opacity="0"/>
    </linearGradient>
    """
    style = ".glint { animation: glint 6s ease-in-out infinite; } @keyframes glint { 0%,100% { opacity: 0.45; } 50% { opacity: 1; } }"
    body = f"""
    <line x1="20" y1="14" x2="{w - 20}" y2="14" stroke="url(#divLine)" stroke-width="1"/>
    <polygon class="glint" points="600,8 607,14 600,20 593,14" fill="{t.bg}" stroke="{t.fremen}" stroke-width="1.2"/>
    <circle cx="578" cy="14" r="1.6" fill="{t.spice}"/>
    <circle cx="622" cy="14" r="1.6" fill="{t.spice}"/>
    """
    return svg_wrap(w, h, "Arrakis section divider", defs, style, body)


def build_footer(t: Theme) -> str:
    w, h = 1200, 82
    defs = f"""
    <clipPath id="ftClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <linearGradient id="ftBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    """
    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .beat {{ animation: beat 3.2s ease-in-out infinite; }}
    @keyframes beat {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    """
    body = f"""
    <g clip-path="url(#ftClip)">
      <rect width="{w}" height="{h}" fill="url(#ftBg)"/>
      <path d="M 0 68 Q 300 44 600 62 T 1200 58 L 1200 {h} L 0 {h} Z" fill="{t.dune_2}" opacity="0.55"/>
      <text x="600" y="32" text-anchor="middle" class="mono" font-size="11.5" letter-spacing="4.6" fill="{t.spice_bright if t.name == 'dark' else t.spice_deep}">
        "THE SPICE MUST FLOW."
      </text>
      <text x="600" y="54" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="2.4" fill="{t.text_dim}">
        ASSARETH // ERSI ZYKA  ·  UNIVERSITY OF PISA  ·  PURE PROCEDURAL SVG &amp; GITHUB ACTIONS
      </text>
      <circle class="beat" cx="600" cy="69" r="2.4" fill="{t.fremen}"/>
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border}" stroke-width="1"/>
    </g>
    """
    return svg_wrap(w, h, "Arrakis Footer — The Spice Must Flow", defs, style, body)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    for t in THEMES:
        (ASSETS / f"banner_{t.name}.svg").write_text(build_banner(t), encoding="utf-8")
        (ASSETS / f"fremen_portrait_{t.name}.svg").write_text(build_fremen_mentat(t), encoding="utf-8")
        for key, svg in build_archive_cards(t).items():
            (ASSETS / f"archive_{key}_{t.name}.svg").write_text(svg, encoding="utf-8")
        (ASSETS / f"archive_cleaner_{t.name}.svg").write_text(
            build_mini_archive_card(
                t,
                "UTILITY 05 // PRIVACY SANITIZER",
                "clean-metadata-ai-watermarks",
                "Dockerized Telegram bot that re-encodes media & verifies metadata removal.",
                ["Python", "Docker", "FFprobe", "ExifTool"],
                t.spice,
            ),
            encoding="utf-8",
        )
        (ASSETS / f"archive_userbot_{t.name}.svg").write_text(
            build_mini_archive_card(
                t,
                "UTILITY 06 // AUTOMATION DAEMON",
                "telegram-video-downloader-userbot",
                "Self-hosted FIFO-queued Telethon userbot powered by yt-dlp & Playwright.",
                ["Python", "Telethon", "yt-dlp", "Playwright"],
                t.fremen,
            ),
            encoding="utf-8",
        )
        (ASSETS / f"divider_{t.name}.svg").write_text(build_divider(t), encoding="utf-8")
        (ASSETS / f"footer_{t.name}.svg").write_text(build_footer(t), encoding="utf-8")
    print(f"Generated static Arrakis SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
