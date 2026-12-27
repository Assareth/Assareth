"""Generate all static procedural Arrakis SVGs (dark + light themes).

Tuned for crisp legibility on GitHub's ~846px README column and mobile screens:
compact viewBoxes, generous font sizes, tight breathing margins.
Uses Python 3 standard library only. All animations are pure CSS/SMIL (no JS).
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from theme import MONO_FONT, SANS_FONT, THEMES, Theme, assareth_wordmark_paths, svg_wrap, xml_esc

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


# ---------------------------------------------------------------------------
# 1. Cinematic Banner — Monolith of Arrakis (1040 x 288)
# ---------------------------------------------------------------------------
def build_banner(t: Theme) -> str:
    w, h = 1040, 288
    cx = w / 2.0
    rng = random.Random(42)

    def dune_path(base_y: float, amp1: float, freq1: float, ph1: float, amp2: float, freq2: float, ph2: float, span: int = 1200) -> str:
        pts = []
        steps = 28
        for i in range(steps + 1):
            x = -80 + (span * i) / steps
            y = base_y + math.sin(i * freq1 + ph1) * amp1 + math.cos(i * freq2 + ph2) * amp2
            pts.append((x, y))
        d = f"M {pts[0][0]:.1f} {h + 20} L {pts[0][0]:.1f} {pts[0][1]:.1f}"
        for i in range(1, len(pts)):
            px, py = pts[i - 1]
            cx_p, cy_p = pts[i]
            d += f" Q {px:.1f} {py:.1f} {(px + cx_p) / 2.0:.1f} {(py + cy_p) / 2.0:.1f}"
        d += f" L {pts[-1][0]:.1f} {pts[-1][1]:.1f} L {pts[-1][0]:.1f} {h + 20} Z"
        return d

    d1 = dune_path(184, 20, 0.34, 0.4, 8, 0.78, 1.2)
    d2 = dune_path(212, 18, 0.42, 2.0, 8, 0.90, 0.1)
    d3 = dune_path(238, 16, 0.36, 4.1, 7, 0.72, 2.4)
    d4 = dune_path(264, 12, 0.46, 1.4, 5, 0.95, 3.0)

    particles = []
    for i in range(30):
        y = rng.uniform(36, 268)
        x0 = rng.uniform(-50, w - 20)
        r = rng.uniform(1.0, 2.4)
        dur = rng.uniform(11.0, 22.0)
        delay = -rng.uniform(0, dur)
        is_blue = i in (5, 16, 26)
        color = t.fremen_glow if is_blue else (t.spice_bright if i % 3 == 0 else t.sun_core)
        op = rng.uniform(0.35, 0.8) if is_blue else rng.uniform(0.2, 0.55)
        dy = rng.uniform(-12, 9)
        particles.append(
            f'<circle cx="{x0:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="-80 0" to="140 {dy:.1f}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;{op:.2f};{op:.2f};0" '
            f'keyTimes="0;0.18;0.82;1" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Larger, bolder monumental ASSARETH wordmark
    word_paths, total_w, left_x = assareth_wordmark_paths(cx=cx, cy=124.0, letter_h=60.0, letter_w=44.0, gap=22.0)
    wordmark_els = []
    for i, d in enumerate(word_paths):
        delay = 0.12 + i * 0.035
        wordmark_els.append(
            f'<path d="{d}" fill="none" stroke="url(#wordGrad)" stroke-width="4.4" '
            f'stroke-linecap="square" stroke-linejoin="miter" pathLength="100" '
            f'stroke-dasharray="100" stroke-dashoffset="100">'
            f'<animate attributeName="stroke-dashoffset" from="100" to="0" '
            f'dur="0.72s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f"</path>"
        )

    rule_half = total_w * 0.52

    defs = f"""
    <clipPath id="cardClip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.bg_deep}"/>
      <stop offset="50%" stop-color="{t.bg}"/>
      <stop offset="100%" stop-color="{t.sun_halo}" stop-opacity="0.65"/>
    </linearGradient>
    <radialGradient id="sunHalo" cx="50%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{t.sun_mid}" stop-opacity="0.46"/>
      <stop offset="44%" stop-color="{t.sun_halo}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{t.bg}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sunDisc" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.sun_core}"/>
      <stop offset="55%" stop-color="{t.sun_mid}"/>
      <stop offset="100%" stop-color="{t.sun_halo}"/>
    </linearGradient>
    <linearGradient id="wordGrad" gradientUnits="userSpaceOnUse" x1="0" y1="90" x2="0" y2="158">
      <stop offset="0%" stop-color="{t.text}"/>
      <stop offset="100%" stop-color="{t.spice_bright if t.name == 'dark' else t.spice_deep}"/>
    </linearGradient>
    <linearGradient id="duneHaze" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t.sun_mid}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t.bg}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t.spice_bright}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t.sun_core}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{t.spice_bright}" stop-opacity="0"/>
    </linearGradient>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="14"/>
    </filter>
    <filter id="tinyGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <mask id="wordMask">
      <g stroke="#fff" stroke-width="7" fill="none" stroke-linecap="square">
        {"".join(f'<path d="{d}"/>' for d in word_paths)}
      </g>
    </mask>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .dune-drift-1 {{ animation: drift1 18s ease-in-out infinite alternate; }}
    .dune-drift-2 {{ animation: drift2 23s ease-in-out infinite alternate; }}
    .ring-pulse {{ transform-origin: {cx:.0f}px 146px; animation: ringPulse 9s ease-in-out infinite; }}
    .ring-spin {{ transform-origin: {cx:.0f}px 146px; animation: ringSpin 72s linear infinite; }}
    .ornithopter {{ animation: fly 28s linear infinite; }}
    .worm-ripple {{ animation: ripple 14s ease-in-out infinite; }}
    @keyframes drift1 {{ from {{ transform: translateX(-12px); }} to {{ transform: translateX(12px); }} }}
    @keyframes drift2 {{ from {{ transform: translateX(16px); }} to {{ transform: translateX(-16px); }} }}
    @keyframes ringPulse {{ 0%, 100% {{ transform: scale(1); opacity: 0.42; }} 50% {{ transform: scale(1.035); opacity: 0.65; }} }}
    @keyframes ringSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes fly {{
      0% {{ transform: translate(330px, 114px) scale(0.8); opacity: 0; }}
      12% {{ opacity: 0.58; }}
      50% {{ transform: translate(520px, 98px) scale(1); opacity: 0.65; }}
      88% {{ opacity: 0.45; }}
      100% {{ transform: translate(730px, 92px) scale(0.75); opacity: 0; }}
    }}
    @keyframes ripple {{
      0%, 100% {{ transform: translateX(-50px); opacity: 0; }}
      20% {{ opacity: 0.5; }}
      50% {{ transform: translateX(110px); opacity: 0.72; }}
      80% {{ opacity: 0.25; }}
    }}
    """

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
      <rect width="{w}" height="{h}" fill="url(#sky)"/>
      <circle cx="{cx:.0f}" cy="146" r="245" fill="url(#sunHalo)" filter="url(#softGlow)"/>

      <g class="ring-pulse" fill="none" stroke="{t.spice}" stroke-width="0.9" stroke-opacity="0.48">
        <circle cx="{cx:.0f}" cy="146" r="122"/>
        <circle cx="{cx:.0f}" cy="146" r="150" stroke-dasharray="3 9"/>
      </g>
      <g class="ring-spin" fill="none" stroke="{t.fremen}" stroke-width="0.9" stroke-opacity="0.32">
        <circle cx="{cx:.0f}" cy="146" r="176" stroke-dasharray="44 140 12 150"/>
        <circle cx="{cx:.0f}" cy="-30" r="2.2" fill="{t.fremen_glow}" stroke="none"/>
      </g>

      <circle cx="{cx:.0f}" cy="146" r="92" fill="url(#sunDisc)" opacity="0.9">
        <animate attributeName="opacity" values="0.82;0.94;0.82" dur="8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{cx:.0f}" cy="134" r="85" fill="{t.bg}" opacity="{0.18 if t.name == 'dark' else 0.08}"/>

      {ornithopter}

      <g stroke="{t.border_strong}" stroke-width="0.8" opacity="0.45">
        <line x1="36" y1="36" x2="{w - 36}" y2="36"/>
      </g>

      <!-- Top telemetry strip (larger & sharper) -->
      <g class="mono" font-size="12" letter-spacing="2.2" fill="{t.text_muted}">
        <text x="48" y="27">ARR-43.7228 // 10.4017</text>
        <text x="{w - 36}" y="27" text-anchor="end">IMPERIAL ARCHIVE · ASSARETH</text>
      </g>
      <circle cx="34" cy="23" r="3.4" fill="{t.fremen}" filter="url(#tinyGlow)">
        <animate attributeName="opacity" values="0.5;1;0.5" dur="3.4s" repeatCount="indefinite"/>
      </circle>

      <g class="dune-drift-1"><path d="{d1}" fill="{t.dune_1}"/></g>
      <rect x="0" y="168" width="{w}" height="120" fill="url(#duneHaze)"/>
      <g class="dune-drift-2">
        <path d="{d2}" fill="{t.dune_2}"/>
        <path class="worm-ripple" d="M 320 218 Q 360 210 400 218 Q 360 215 320 218 Z" fill="{t.spice_bright}" opacity="0.34"/>
      </g>
      <path d="{d3}" fill="{t.dune_3}"/>
      <path d="{d3}" fill="none" stroke="{t.spice}" stroke-width="0.9" stroke-opacity="0.32"/>
      <path d="{d4}" fill="{t.dune_4}"/>

      <g>{"".join(particles)}</g>

      <rect x="{left_x - 30:.1f}" y="86" width="{total_w + 60:.1f}" height="80" rx="8" fill="{t.bg}" opacity="{0.38 if t.name == 'dark' else 0.14}" filter="url(#softGlow)"/>

      <g>{"".join(wordmark_els)}</g>
      <g mask="url(#wordMask)">
        <rect x="-240" y="80" width="210" height="90" fill="url(#sheenGrad)">
          <animateTransform attributeName="transform" type="translate" from="-240 0" to="1320 0" dur="9.5s" begin="1.3s" repeatCount="indefinite"/>
        </rect>
      </g>

      <line x1="{cx:.1f}" y1="172" x2="{cx:.1f}" y2="172" stroke="{t.spice}" stroke-width="1.4" opacity="0.92">
        <animate attributeName="x1" from="{cx:.1f}" to="{cx - rule_half:.1f}" dur="0.85s" begin="0.8s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
        <animate attributeName="x2" from="{cx:.1f}" to="{cx + rule_half:.1f}" dur="0.85s" begin="0.8s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
      </line>
      <polygon points="{cx:.1f},167.5 {cx+5:.1f},172 {cx:.1f},176.5 {cx-5:.1f},172" fill="{t.fremen}" opacity="0">
        <animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="1.3s" fill="freeze"/>
      </polygon>

      <!-- Subtitle & Coordinates (larger & high-contrast) -->
      <g class="mono" text-anchor="middle">
        <text x="{cx:.0f}" y="201" font-size="16" font-weight="600" letter-spacing="7.2" fill="{t.text}" opacity="0">
          ENGINEERING THE UNKNOWN
          <animate attributeName="opacity" from="0" to="0.96" dur="0.8s" begin="1.1s" fill="freeze"/>
        </text>
        <text x="{cx:.0f}" y="226" font-size="12.2" font-weight="600" letter-spacing="2.4" fill="{t.text_muted if t.name == 'dark' else t.text}" opacity="0">
          ERSI ZYKA · COMPUTER ENGINEERING @ UNIPI · AI · ROBOTICS · SYSTEMS
          <animate attributeName="opacity" from="0" to="0.96" dur="0.7s" begin="1.15s" fill="freeze"/>
        </text>
      </g>

      <g class="mono" font-size="11.5" letter-spacing="2.0" fill="{t.spice_bright if t.name == 'dark' else t.text}" opacity="0.84">
        <text x="36" y="272">SIETCH TABR // NODE-PISA</text>
        <text x="{w - 36}" y="272" text-anchor="end">THE SPICE MUST FLOW</text>
      </g>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="15.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "ASSARETH — Engineering the Unknown | Arrakis Horizon",
        defs, style, body,
        "Animated Arrakis desert landscape with setting sun, orbital rings, parallax dunes, spice particles, and the geometric ASSARETH wordmark.",
    )


# ---------------------------------------------------------------------------
# 2. Fremen Portrait & Mentat Terminal (980 x 308 — bigger, tighter text!)
# ---------------------------------------------------------------------------
def _generate_fremen_ascii_grid() -> list[tuple[int, int, str, str]]:
    cols, rows = 38, 22
    cells: list[tuple[int, int, str, str]] = []
    cx = (cols - 1) / 2.0
    for r in range(rows):
        ny = (r - 10.2) / 9.8
        for c in range(cols):
            nx = (c - cx) / 13.4
            shoulder_flare = max(0.0, ny - 0.15) * 0.72
            hood_rx = 0.76 + shoulder_flare - max(0.0, -ny - 0.35) * 0.42
            hood_dist = (nx / max(hood_rx, 0.15)) ** 2 + ((ny + 0.02) / 0.96) ** 2

            face_rx = 0.44 - max(0.0, ny - 0.1) * 0.14 - max(0.0, -ny - 0.25) * 0.18
            face_dist = (nx / max(face_rx, 0.12)) ** 2 + ((ny + 0.06) / 0.56) ** 2

            eye_y = -0.14
            lx = (nx + 0.20) / 0.12
            rx = (nx - 0.20) / 0.12
            ey = (ny - eye_y) / 0.072
            left_eye = lx * lx + (ey + lx * 0.18) ** 2
            right_eye = rx * rx + (ey - rx * 0.18) ** 2

            if left_eye < 0.32 or right_eye < 0.32:
                cells.append((c, r, "@", "pupil"))
                continue
            if left_eye < 1.05 or right_eye < 1.05:
                cells.append((c, r, "#", "eye"))
                continue
            if face_dist < 1.0 and ny > 0.04:
                ridge = abs(nx) < 0.08 and ny < 0.38
                vent = (r % 2 == 0) and abs(nx) < 0.24 and ny > 0.12
                if ridge:
                    cells.append((c, r, "|", "mask"))
                elif vent:
                    cells.append((c, r, "=", "mask"))
                else:
                    cells.append((c, r, ":", "face"))
                continue
            if face_dist < 1.0:
                if ny < -0.28 and abs(nx) < 0.32:
                    cells.append((c, r, ".", "face"))
                continue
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
    w, h = 980, 308
    cells = _generate_fremen_ascii_grid()

    art_x0 = 28
    art_y0 = 59
    dx = 7.6
    dy = 10.6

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
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.78">{xml_esc(ch)}</text>')
        elif role == "hood":
            col = t.spice_bright if ch == "#" else (t.spice if ch in ("*", "+") else t.text_dim)
            op = 0.90 if ch == "#" else (0.64 if ch in ("*", "+") else 0.46)
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" opacity="{op:.2f}">{xml_esc(ch)}</text>')
        elif role == "face":
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.text_dim}" opacity="0.38">{xml_esc(ch)}</text>')
        else:
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.24">{xml_esc(ch)}</text>')

    tx = 356
    lines = [
        ("boot", "$ mentat --init --subject assareth", t.spice_bright if t.name == "dark" else t.spice_deep, 0.15),
        ("ok",   "[ OK ] Spice calibration · Eyes of Ibad active", t.fremen, 0.48),
        ("kv",   "IDENTITY    :: Ersi Zyka // @Assareth", t.text, 0.72),
        ("kv",   "EDUCATION   :: Computer Engineering @ UniPi", t.text, 0.92),
        ("kv",   "LOCATION    :: Italy  [43.72° N, 10.40° E]", t.text_muted, 1.12),
        ("kv",   "DOMAINS     :: AI · Embodied AI · Robotics · Systems", t.text, 1.32),
        ("kv",   "FOCUS       :: Linux · Automation · Self-Hosting", t.text_muted, 1.52),
        ("kv",   "STACK       :: Python · Kotlin · C/C++ · TypeScript", t.spice_bright if t.name == "dark" else t.spice_deep, 1.72),
        ("kv",   "FLAGSHIPS   :: OpsDeck · KestrelTV · KestrelMobile", t.text, 1.92),
        ("lit",  "> \"Fear is the mind-killer. Ship clean systems.\"", t.fremen_glow if t.name == "dark" else t.fremen, 2.25),
    ]

    term_els = []
    ty0 = 66
    step_y = 20.4
    for i, (kind, text, color, delay) in enumerate(lines):
        y = ty0 + i * step_y
        weight = "600" if kind in ("boot", "lit") else "400"
        size = "13.8" if kind != "lit" else "13.6"
        extra_y = 6 if kind == "lit" else (2 if i >= 2 else 0)
        term_els.append(
            f'<text x="{tx}" y="{y + extra_y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" opacity="0">'
            f'{xml_esc(text)}'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.34s" begin="{delay:.2f}s" fill="freeze"/>'
            f'</text>'
        )

    # Diagnostic bars with generous spacing above & below
    diag_y = 286
    bars = [
        ("SYSTEMS", 0.90, t.spice),
        ("AI / ML", 0.84, t.fremen),
        ("ROBOTICS", 0.72, t.spice_bright if t.name == "dark" else t.spice_deep),
        ("LINUX", 0.92, t.fremen),
    ]
    diag_els = []
    bw = 132
    for i, (label, pct, col) in enumerate(bars):
        bx = tx + i * 151
        fill_w = bw * pct
        diag_els.append(
            f'<g>'
            f'<text x="{bx}" y="{diag_y - 7}" font-size="11" font-weight="600" letter-spacing="1.4" fill="{t.text_muted}">{label}</text>'
            f'<rect x="{bx}" y="{diag_y}" width="{bw}" height="5" rx="2.5" fill="{t.border}"/>'
            f'<rect x="{bx}" y="{diag_y}" width="0" height="5" rx="2.5" fill="{col}">'
            f'<animate attributeName="width" from="0" to="{fill_w:.1f}" dur="1.0s" begin="{1.8 + i * 0.12:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f'</rect></g>'
        )

    defs = f"""
    <clipPath id="fmClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="artClip"><rect x="14" y="42" width="312" height="252" rx="10"/></clipPath>
    <linearGradient id="fmBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <radialGradient id="eyeGlow" cx="50%" cy="40%" r="44%">
      <stop offset="0%" stop-color="{t.fremen}" stop-opacity="{0.38 if t.name == 'dark' else 0.18}"/>
      <stop offset="100%" stop-color="{t.fremen}" stop-opacity="0"/>
    </radialGradient>
    <filter id="fremenBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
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
      10% {{ opacity: 0.2; }}
      90% {{ opacity: 0.2; }}
      100% {{ transform: translateY(270px); opacity: 0; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    """

    body = f"""
    <g clip-path="url(#fmClip)">
      <rect width="{w}" height="{h}" fill="url(#fmBg)"/>

      <rect width="{w}" height="32" fill="{t.surface_alt}"/>
      <line x1="0" y1="32" x2="{w}" y2="32" stroke="{t.border}" stroke-width="1"/>
      <g class="mono" font-size="11.5" letter-spacing="1.8">
        <circle cx="20" cy="16" r="3.4" fill="{t.fremen}"/>
        <circle cx="34" cy="16" r="3.4" fill="{t.spice}"/>
        <circle cx="48" cy="16" r="3.4" fill="{t.border_strong}"/>
        <text x="64" y="20" fill="{t.text_muted}">SIETCH_TERMINAL // MENTAT-09</text>
        <text x="{w - 18}" y="20" text-anchor="end" fill="{t.text_dim}">STATUS: NOMINAL</text>
      </g>

      <g clip-path="url(#artClip)">
        <rect x="14" y="42" width="312" height="252" rx="10" fill="{t.bg_deep}"/>
        <ellipse cx="170" cy="140" rx="105" ry="62" fill="url(#eyeGlow)"/>
        <rect class="scanline" x="14" y="42" width="312" height="2" fill="{t.fremen}"/>
        <g class="mono" font-size="10.2" text-anchor="middle">
          {"".join(glyphs)}
        </g>
        <g class="mono eyes" font-size="10.2" text-anchor="middle" filter="url(#fremenBlur)">
          {"".join(eye_glyphs)}
        </g>
        <rect x="14.5" y="42.5" width="311" height="251" rx="9.5" fill="none" stroke="{t.border}" stroke-width="1"/>
        <text x="24" y="284" class="mono" font-size="10" letter-spacing="1.2" fill="{t.text_muted}">FREMEN_ID // IBAD: HIGH</text>
      </g>

      <line x1="340" y1="44" x2="340" y2="294" stroke="{t.border}" stroke-width="1" stroke-dasharray="3 5"/>

      <g class="mono">
        {"".join(term_els)}
        <rect class="cursor" x="{tx + 402}" y="{ty0 + 9 * step_y - 6:.1f}" width="8" height="14" fill="{t.fremen}"/>
        <line x1="{tx}" y1="264" x2="{w - 22}" y2="264" stroke="{t.border}" stroke-width="0.9"/>
        {"".join(diag_els)}
      </g>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Fremen Portrait & Mentat Terminal — Ersi Zyka (@Assareth)",
        defs, style, body,
        "Dual-panel Sietch terminal showing a procedural ASCII Fremen portrait with glowing blue Eyes of Ibad and a Mentat identity readout.",
    )


# ---------------------------------------------------------------------------
# 3. Imperial Archives Project Cards (510 x 198 — bigger text, less whitespace!)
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
    w, h = 510, 198

    tag_els = []
    tx = 20
    for tag in tags:
        tw = max(48, len(tag) * 7.8 + 18)
        tag_els.append(
            f'<rect x="{tx:.1f}" y="156" width="{tw:.1f}" height="24" rx="4" '
            f'fill="{t.surface_alt}" stroke="{t.border_strong}" stroke-width="0.8"/>'
            f'<text x="{tx + tw / 2:.1f}" y="172" text-anchor="middle" class="mono" '
            f'font-size="11" fill="{t.text_muted}">{xml_esc(tag)}</text>'
        )
        tx += tw + 7

    desc_els = []
    for i, line in enumerate(desc_lines):
        desc_els.append(
            f'<text x="20" y="{99 + i * 19}" class="sans" font-size="14" fill="{t.text_muted}">{xml_esc(line)}</text>'
        )

    badge_el = ""
    if badge:
        bw = len(badge) * 7.8 + 18
        badge_el = (
            f'<rect x="{w - 18 - bw:.1f}" y="14" width="{bw:.1f}" height="22" rx="4" '
            f'fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-width="0.9" stroke-opacity="0.72"/>'
            f'<text x="{w - 18 - bw / 2:.1f}" y="29" text-anchor="middle" class="mono" '
            f'font-size="10.2" font-weight="600" letter-spacing="1.0" fill="{accent}">{xml_esc(badge)}</text>'
        )

    defs = f"""
    <clipPath id="acClip"><rect width="{w}" height="{h}" rx="12"/></clipPath>
    <linearGradient id="acBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <linearGradient id="acTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.95"/>
      <stop offset="60%" stop-color="{accent}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </linearGradient>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
    .spin-slow {{ transform-origin: 438px 98px; animation: spin 26s linear infinite; }}
    .pulse {{ animation: pulse 3.2s ease-in-out infinite; }}
    .wave {{ animation: dash 7s linear infinite; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @keyframes dash {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -120; }} }}
    """

    body = f"""
    <g clip-path="url(#acClip)">
      <rect width="{w}" height="{h}" fill="url(#acBg)"/>
      <rect x="0" y="0" width="{w}" height="2.6" fill="url(#acTop)"/>

      <g opacity="0.92">{motif_svg}</g>

      <text x="20" y="28" class="mono" font-size="11" font-weight="600" letter-spacing="1.6" fill="{accent}">{xml_esc(code)}</text>
      {badge_el}

      <text x="20" y="58" class="sans" font-size="27" font-weight="700" letter-spacing="0.4" fill="{t.text}">{xml_esc(title)}</text>
      <text x="20" y="76" class="mono" font-size="11" letter-spacing="1.0" fill="{t.text_dim}">{xml_esc(subtitle)}</text>

      {"".join(desc_els)}
      {"".join(tag_els)}

      <text x="{w - 20}" y="172" text-anchor="end" class="mono" font-size="12" font-weight="600" fill="{accent}">OPEN ↗</text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border_strong}" stroke-width="1.1"/>
    </g>
    """
    return svg_wrap(w, h, f"Imperial Archive — {title}", defs, style, body, subtitle)


def build_archive_cards(t: Theme) -> dict[str, str]:
    cards: dict[str, str] = {}

    ops_motif = f"""
      <g>
        <circle class="spin-slow" cx="438" cy="98" r="46" fill="none" stroke="{t.fremen}" stroke-width="0.9" stroke-dasharray="6 8" opacity="0.45"/>
        <circle cx="438" cy="98" r="30" fill="none" stroke="{t.border_strong}" stroke-width="0.9" opacity="0.6"/>
        <circle class="pulse" cx="438" cy="98" r="6" fill="{t.fremen}"/>
        <path class="wave" d="M 382 98 L 404 98 L 414 80 L 424 116 L 436 72 L 448 112 L 458 88 L 466 98 L 492 98"
              fill="none" stroke="{t.fremen_glow if t.name == 'dark' else t.fremen}" stroke-width="1.8" stroke-dasharray="8 4" stroke-linecap="round"/>
      </g>
    """
    cards["opsdeck"] = _archive_card_base(
        t,
        "ARCHIVE 01 // COMMAND DECK",
        "OpsDeck",
        "LINUX CONTROL PANEL & AI AGENT HUB",
        [
            "Unified self-hosted panel with live telemetry,",
            "Docker, systemd, multi-tab SSH, backups,",
            "and MCP/CLI deploys for AI coding agents.",
        ],
        ["Python", "TypeScript", "Docker", "MCP"],
        t.fremen,
        ops_motif,
        "FLAGSHIP",
    )

    ktv_motif = f"""
      <g>
        <rect x="382" y="64" width="108" height="62" rx="6" fill="none" stroke="{t.spice}" stroke-width="1.3" opacity="0.75"/>
        <rect x="390" y="72" width="92" height="46" rx="3" fill="{t.spice}" fill-opacity="0.06"/>
        <polygon points="430,85 430,105 446,95" fill="{t.spice_bright if t.name == 'dark' else t.spice}" class="pulse"/>
        <line x1="390" y1="136" x2="482" y2="136" stroke="{t.border_strong}" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="390" y1="136" x2="420" y2="136" stroke="{t.spice_bright if t.name == 'dark' else t.spice}" stroke-width="2.6" stroke-linecap="round">
          <animate attributeName="x2" values="394;480;394" dur="7.5s" repeatCount="indefinite"/>
        </line>
      </g>
    """
    cards["kestreltv"] = _archive_card_base(
        t,
        "ARCHIVE 02 // MEDIA ENGINE",
        "KestrelTV",
        "ANDROID TV MEDIA PLAYER FORK (GPLv3)",
        [
            "Performance-focused Android TV fork of",
            "Nuvio TV. Hardened Media3 playback, fast",
            "startup, built-in updater, low-RAM ready.",
        ],
        ["Kotlin", "Compose", "Media3", "TV"],
        t.spice_bright if t.name == "dark" else t.spice,
        ktv_motif,
        "FORK",
    )

    km_motif = f"""
      <g>
        <rect x="414" y="54" width="52" height="88" rx="8" fill="none" stroke="{t.spice}" stroke-width="1.3" opacity="0.75"/>
        <rect x="430" y="60" width="20" height="3" rx="1.5" fill="{t.border_strong}"/>
        <rect x="424" y="73" width="32" height="5" rx="2" fill="{t.fremen}" opacity="0.85"/>
        <rect x="424" y="84" width="24" height="5" rx="2" fill="{t.spice}" opacity="0.7">
          <animate attributeName="width" values="16;32;22;16" dur="4.2s" repeatCount="indefinite"/>
        </rect>
        <rect x="424" y="95" width="28" height="5" rx="2" fill="{t.spice}" opacity="0.48">
          <animate attributeName="width" values="28;18;32;28" dur="5.0s" repeatCount="indefinite"/>
        </rect>
        <rect x="424" y="106" width="20" height="5" rx="2" fill="{t.fremen}" opacity="0.58"/>
        <circle cx="440" cy="129" r="3" fill="{t.fremen}" class="pulse"/>
      </g>
    """
    cards["kestrelmobile"] = _archive_card_base(
        t,
        "ARCHIVE 03 // FIELD TERMINAL",
        "KestrelMobile",
        "ANDROID-ONLY FORK OF NUVIO MOBILE",
        [
            "Streamlined Android media client with",
            "local-first defaults, memory tuning, and",
            "reproducible emulator benchmark audits.",
        ],
        ["Kotlin", "Android", "Compose", "Perf"],
        t.spice,
        km_motif,
        "FORK",
    )

    ka_motif = f"""
      <g>
        <circle cx="438" cy="98" r="5" fill="{t.fremen_glow if t.name == 'dark' else t.fremen}"/>
        <circle cx="438" cy="98" r="18" fill="none" stroke="{t.fremen}" stroke-width="1.2" opacity="0.75">
          <animate attributeName="r" values="12;48" dur="3.6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.85;0" dur="3.6s" repeatCount="indefinite"/>
        </circle>
        <circle cx="438" cy="98" r="18" fill="none" stroke="{t.spice}" stroke-width="1.2" opacity="0.75">
          <animate attributeName="r" values="12;48" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="0.85;0" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
        </circle>
        <circle cx="402" cy="80" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <circle cx="474" cy="78" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <circle cx="438" cy="138" r="3" fill="{t.spice_bright if t.name == 'dark' else t.spice}"/>
        <line x1="402" y1="80" x2="438" y2="98" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
        <line x1="474" y1="78" x2="438" y2="98" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
        <line x1="438" y1="138" x2="438" y2="98" stroke="{t.border_strong}" stroke-width="0.9" stroke-dasharray="3 3"/>
      </g>
    """
    cards["kestreladdon"] = _archive_card_base(
        t,
        "ARCHIVE 04 // SIGNAL RELAY",
        "KestrelAddon",
        "SELF-HOSTED STREMIO & KESTRELTV ADDON",
        [
            "Multi-Debrid Torznab bridge with BYO-keys",
            "public config, SSRF protection, and an",
            "owner-gated self-hosted server mode.",
        ],
        ["JavaScript", "Stremio", "Multi-Debrid"],
        t.fremen,
        ka_motif,
        "SELF-HOSTED",
    )
    return cards


def build_mini_archive_card(t: Theme, code: str, title: str, desc: str, tags: list[str], accent: str) -> str:
    w, h = 510, 114
    tag_els = []
    tx = 20
    for tag in tags:
        tw = max(48, len(tag) * 7.6 + 18)
        tag_els.append(
            f'<rect x="{tx:.1f}" y="76" width="{tw:.1f}" height="23" rx="4" '
            f'fill="{t.surface_alt}" stroke="{t.border_strong}" stroke-width="0.8"/>'
            f'<text x="{tx + tw / 2:.1f}" y="91.5" text-anchor="middle" class="mono" '
            f'font-size="10.8" fill="{t.text_muted}">{xml_esc(tag)}</text>'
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
      <rect x="0" y="0" width="4" height="{h}" fill="{accent}" opacity="0.92"/>
      <text x="20" y="25" class="mono" font-size="10.8" font-weight="600" letter-spacing="1.4" fill="{accent}">{xml_esc(code)}</text>
      <text x="20" y="47" class="sans" font-size="17" font-weight="700" fill="{t.text}">{xml_esc(title)}</text>
      <text x="20" y="66" class="sans" font-size="13" fill="{t.text_muted}">{xml_esc(desc)}</text>
      {"".join(tag_els)}
      <text x="{w - 18}" y="91.5" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{accent}">OPEN ↗</text>
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border_strong}" stroke-width="1"/>
    </g>
    """
    return svg_wrap(w, h, title, defs, style, body, desc)


# ---------------------------------------------------------------------------
# 4. Compact Divider (1040 x 18) & Footer (1040 x 66)
# ---------------------------------------------------------------------------
def build_divider(t: Theme) -> str:
    w, h = 1040, 18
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
    <line x1="16" y1="9" x2="{w - 16}" y2="9" stroke="url(#divLine)" stroke-width="1"/>
    <polygon class="glint" points="520,3 526,9 520,15 514,9" fill="{t.bg}" stroke="{t.fremen}" stroke-width="1.2"/>
    <circle cx="498" cy="9" r="1.8" fill="{t.spice}"/>
    <circle cx="542" cy="9" r="1.8" fill="{t.spice}"/>
    """
    return svg_wrap(w, h, "Arrakis section divider", defs, style, body)


def build_footer(t: Theme) -> str:
    w, h = 1040, 68
    defs = f"""
    <clipPath id="ftClip"><rect width="{w}" height="{h}" rx="12"/></clipPath>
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
      <path d="M 0 56 Q 260 36 520 50 T 1040 48 L 1040 {h} L 0 {h} Z" fill="{t.dune_2}" opacity="0.55"/>
      <text x="520" y="29" text-anchor="middle" class="mono" font-size="14" font-weight="600" letter-spacing="4.2" fill="{t.spice_bright if t.name == 'dark' else t.spice_deep}">
        "THE SPICE MUST FLOW."
      </text>
      <text x="520" y="49" text-anchor="middle" class="mono" font-size="11.2" letter-spacing="1.8" fill="{t.text_muted}">
        ASSARETH // ERSI ZYKA · UNIVERSITY OF PISA · PROCEDURAL SVG &amp; GITHUB ACTIONS
      </text>
      <circle class="beat" cx="520" cy="60" r="2.2" fill="{t.fremen}"/>
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border_strong}" stroke-width="1"/>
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
                "Dockerized Telegram bot that sanitizes & verifies media.",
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
                "FIFO-queued Telethon userbot powered by yt-dlp & Playwright.",
                ["Python", "Telethon", "yt-dlp"],
                t.fremen,
            ),
            encoding="utf-8",
        )
        (ASSETS / f"divider_{t.name}.svg").write_text(build_divider(t), encoding="utf-8")
        (ASSETS / f"footer_{t.name}.svg").write_text(build_footer(t), encoding="utf-8")
    print(f"Generated static Arrakis SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
