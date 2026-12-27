"""Generate calm, high-legibility static procedural Arrakis SVGs (dark + light).

Designed for near-1:1 rendering inside GitHub's ~846px README column:
minimal text, large crisp typography, high contrast, zero clutter.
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
# 1. Cinematic Banner — Monolith of Arrakis (960 x 250)
# ---------------------------------------------------------------------------
def build_banner(t: Theme) -> str:
    w, h = 960, 250
    cx = w / 2.0
    rng = random.Random(42)

    def dune_path(base_y: float, amp1: float, freq1: float, ph1: float, amp2: float, freq2: float, ph2: float, span: int = 1120) -> str:
        pts = []
        steps = 26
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

    d1 = dune_path(164, 18, 0.34, 0.4, 7, 0.78, 1.2)
    d2 = dune_path(188, 16, 0.42, 2.0, 7, 0.90, 0.1)
    d3 = dune_path(212, 14, 0.36, 4.1, 6, 0.72, 2.4)
    d4 = dune_path(234, 10, 0.46, 1.4, 4, 0.95, 3.0)

    particles = []
    for i in range(26):
        y = rng.uniform(28, 232)
        x0 = rng.uniform(-40, w - 20)
        r = rng.uniform(1.0, 2.3)
        dur = rng.uniform(11.0, 22.0)
        delay = -rng.uniform(0, dur)
        is_blue = i in (5, 14, 23)
        color = t.fremen_glow if is_blue else (t.spice_bright if i % 3 == 0 else t.sun_core)
        op = rng.uniform(0.35, 0.8) if is_blue else rng.uniform(0.2, 0.55)
        dy = rng.uniform(-10, 8)
        particles.append(
            f'<circle cx="{x0:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'from="-70 0" to="130 {dy:.1f}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;{op:.2f};{op:.2f};0" '
            f'keyTimes="0;0.18;0.82;1" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    word_paths, total_w, left_x = assareth_wordmark_paths(cx=cx, cy=106.0, letter_h=62.0, letter_w=46.0, gap=22.0)
    wordmark_els = []
    for i, d in enumerate(word_paths):
        delay = 0.08 + i * 0.032
        wordmark_els.append(
            f'<path d="{d}" fill="none" stroke="url(#wordGrad)" stroke-width="4.8" '
            f'stroke-linecap="square" stroke-linejoin="miter" pathLength="100" '
            f'stroke-dasharray="100" stroke-dashoffset="100">'
            f'<animate attributeName="stroke-dashoffset" from="100" to="0" '
            f'dur="0.68s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>'
            f"</path>"
        )

    rule_half = total_w * 0.48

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
    <linearGradient id="wordGrad" gradientUnits="userSpaceOnUse" x1="0" y1="70" x2="0" y2="142">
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
    <mask id="wordMask">
      <g stroke="#fff" stroke-width="7" fill="none" stroke-linecap="square">
        {"".join(f'<path d="{d}"/>' for d in word_paths)}
      </g>
    </mask>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .dune-drift-1 {{ animation: drift1 18s ease-in-out infinite alternate; }}
    .dune-drift-2 {{ animation: drift2 23s ease-in-out infinite alternate; }}
    .ring-pulse {{ transform-origin: {cx:.0f}px 128px; animation: ringPulse 9s ease-in-out infinite; }}
    .ring-spin {{ transform-origin: {cx:.0f}px 128px; animation: ringSpin 72s linear infinite; }}
    .ornithopter {{ animation: fly 28s linear infinite; }}
    .worm-ripple {{ animation: ripple 14s ease-in-out infinite; }}
    @keyframes drift1 {{ from {{ transform: translateX(-12px); }} to {{ transform: translateX(12px); }} }}
    @keyframes drift2 {{ from {{ transform: translateX(16px); }} to {{ transform: translateX(-16px); }} }}
    @keyframes ringPulse {{ 0%, 100% {{ transform: scale(1); opacity: 0.42; }} 50% {{ transform: scale(1.035); opacity: 0.65; }} }}
    @keyframes ringSpin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes fly {{
      0% {{ transform: translate(300px, 96px) scale(0.8); opacity: 0; }}
      12% {{ opacity: 0.58; }}
      50% {{ transform: translate(480px, 82px) scale(1); opacity: 0.65; }}
      88% {{ opacity: 0.45; }}
      100% {{ transform: translate(670px, 76px) scale(0.75); opacity: 0; }}
    }}
    @keyframes ripple {{
      0%, 100% {{ transform: translateX(-45px); opacity: 0; }}
      20% {{ opacity: 0.5; }}
      50% {{ transform: translateX(95px); opacity: 0.72; }}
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
      <circle cx="{cx:.0f}" cy="128" r="225" fill="url(#sunHalo)" filter="url(#softGlow)"/>

      <g class="ring-pulse" fill="none" stroke="{t.spice}" stroke-width="0.9" stroke-opacity="0.48">
        <circle cx="{cx:.0f}" cy="128" r="110"/>
        <circle cx="{cx:.0f}" cy="128" r="136" stroke-dasharray="3 9"/>
      </g>
      <g class="ring-spin" fill="none" stroke="{t.fremen}" stroke-width="0.9" stroke-opacity="0.32">
        <circle cx="{cx:.0f}" cy="128" r="160" stroke-dasharray="40 130 12 140"/>
        <circle cx="{cx:.0f}" cy="-32" r="2.2" fill="{t.fremen_glow}" stroke="none"/>
      </g>

      <circle cx="{cx:.0f}" cy="128" r="82" fill="url(#sunDisc)" opacity="0.9">
        <animate attributeName="opacity" values="0.82;0.94;0.82" dur="8s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{cx:.0f}" cy="117" r="76" fill="{t.bg}" opacity="{0.18 if t.name == 'dark' else 0.08}"/>

      {ornithopter}

      <g class="dune-drift-1"><path d="{d1}" fill="{t.dune_1}"/></g>
      <rect x="0" y="148" width="{w}" height="102" fill="url(#duneHaze)"/>
      <g class="dune-drift-2">
        <path d="{d2}" fill="{t.dune_2}"/>
        <path class="worm-ripple" d="M 290 194 Q 330 186 370 194 Q 330 191 290 194 Z" fill="{t.spice_bright}" opacity="0.34"/>
      </g>
      <path d="{d3}" fill="{t.dune_3}"/>
      <path d="{d3}" fill="none" stroke="{t.spice}" stroke-width="0.9" stroke-opacity="0.32"/>
      <path d="{d4}" fill="{t.dune_4}"/>

      <g>{"".join(particles)}</g>

      <rect x="{left_x - 30:.1f}" y="66" width="{total_w + 60:.1f}" height="82" rx="8" fill="{t.bg}" opacity="{0.40 if t.name == 'dark' else 0.14}" filter="url(#softGlow)"/>

      <g>{"".join(wordmark_els)}</g>
      <g mask="url(#wordMask)">
        <rect x="-240" y="60" width="210" height="94" fill="url(#sheenGrad)">
          <animateTransform attributeName="transform" type="translate" from="-240 0" to="1220 0" dur="9.5s" begin="1.4s" repeatCount="indefinite"/>
        </rect>
      </g>

      <line x1="{cx:.1f}" y1="158" x2="{cx:.1f}" y2="158" stroke="{t.spice}" stroke-width="1.4" opacity="0.92">
        <animate attributeName="x1" from="{cx:.1f}" to="{cx - rule_half:.1f}" dur="0.75s" begin="0.7s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
        <animate attributeName="x2" from="{cx:.1f}" to="{cx + rule_half:.1f}" dur="0.75s" begin="0.7s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
      </line>
      <polygon points="{cx:.1f},153.5 {cx+5:.1f},158 {cx:.1f},162.5 {cx-5:.1f},158" fill="{t.fremen}" opacity="0">
        <animate attributeName="opacity" from="0" to="1" dur="0.45s" begin="1.15s" fill="freeze"/>
      </polygon>

      <text x="{cx:.0f}" y="192" text-anchor="middle" class="mono" font-size="18" font-weight="600" letter-spacing="7" fill="{t.text}" opacity="0">
        ENGINEERING THE UNKNOWN
        <animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="0.95s" fill="freeze"/>
      </text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="15.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "ASSARETH — Engineering the Unknown",
        defs, style, body,
        "Animated Arrakis desert horizon with setting sun, orbital rings, parallax dunes, spice particles, and the geometric ASSARETH wordmark.",
    )


# ---------------------------------------------------------------------------
# 2. Fremen Portrait & Minimal Mentat Identity Card (900 x 264)
# ---------------------------------------------------------------------------
def _generate_fremen_ascii_grid() -> list[tuple[int, int, str, str]]:
    cols, rows = 34, 21
    cells: list[tuple[int, int, str, str]] = []
    cx = (cols - 1) / 2.0
    for r in range(rows):
        ny = (r - 9.8) / 9.4
        for c in range(cols):
            nx = (c - cx) / 12.2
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
    w, h = 900, 264
    cells = _generate_fremen_ascii_grid()

    art_x0 = 32
    art_y0 = 35
    dx = 6.9
    dy = 9.9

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
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.80">{xml_esc(ch)}</text>')
        elif role == "hood":
            col = t.spice_bright if ch == "#" else (t.spice if ch in ("*", "+") else t.text_dim)
            op = 0.90 if ch == "#" else (0.64 if ch in ("*", "+") else 0.46)
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" opacity="{op:.2f}">{xml_esc(ch)}</text>')
        elif role == "face":
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.text_dim}" opacity="0.38">{xml_esc(ch)}</text>')
        else:
            glyphs.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{t.spice}" opacity="0.24">{xml_esc(ch)}</text>')

    tx = 306
    spice_accent = t.spice_bright if t.name == "dark" else t.spice_deep
    quote_color = t.fremen_glow if t.name == "dark" else t.fremen

    defs = f"""
    <clipPath id="fmClip"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    <clipPath id="artClip"><rect x="16" y="16" width="260" height="232" rx="10"/></clipPath>
    <linearGradient id="fmBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t.surface}"/>
      <stop offset="100%" stop-color="{t.bg_deep}"/>
    </linearGradient>
    <radialGradient id="eyeGlow" cx="50%" cy="40%" r="45%">
      <stop offset="0%" stop-color="{t.fremen}" stop-opacity="{0.40 if t.name == 'dark' else 0.18}"/>
      <stop offset="100%" stop-color="{t.fremen}" stop-opacity="0"/>
    </radialGradient>
    <filter id="fremenBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    """

    style = f"""
    .mono {{ font-family: {MONO_FONT}; }}
    .sans {{ font-family: {SANS_FONT}; }}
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
      0% {{ transform: translateY(-16px); opacity: 0; }}
      10% {{ opacity: 0.2; }}
      90% {{ opacity: 0.2; }}
      100% {{ transform: translateY(248px); opacity: 0; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    """

    body = f"""
    <g clip-path="url(#fmClip)">
      <rect width="{w}" height="{h}" fill="url(#fmBg)"/>

      <g clip-path="url(#artClip)">
        <rect x="16" y="16" width="260" height="232" rx="10" fill="{t.bg_deep}"/>
        <ellipse cx="146" cy="112" rx="92" ry="56" fill="url(#eyeGlow)"/>
        <rect class="scanline" x="16" y="16" width="260" height="2" fill="{t.fremen}"/>
        <g class="mono" font-size="9.6" text-anchor="middle">
          {"".join(glyphs)}
        </g>
        <g class="mono eyes" font-size="9.6" text-anchor="middle" filter="url(#fremenBlur)">
          {"".join(eye_glyphs)}
        </g>
        <rect x="16.5" y="16.5" width="259" height="231" rx="9.5" fill="none" stroke="{t.border}" stroke-width="1"/>
      </g>

      <line x1="290" y1="24" x2="290" y2="240" stroke="{t.border}" stroke-width="1" stroke-dasharray="3 5"/>

      <g>
        <text x="{tx}" y="52" class="mono" font-size="14" font-weight="600" fill="{spice_accent}" opacity="0">
          $ whoami
          <animate attributeName="opacity" from="0" to="1" dur="0.32s" begin="0.15s" fill="freeze"/>
        </text>
        <text x="{tx}" y="94" class="sans" font-size="28" font-weight="700" fill="{t.text}" opacity="0">
          Ersi Zyka<tspan dx="14" class="mono" font-size="16" font-weight="500" fill="{t.fremen}">@Assareth</tspan>
          <animate attributeName="opacity" from="0" to="1" dur="0.36s" begin="0.42s" fill="freeze"/>
        </text>
        <text x="{tx}" y="128" class="sans" font-size="16" fill="{t.text_muted}" opacity="0">
          Computer Engineering · University of Pisa
          <animate attributeName="opacity" from="0" to="1" dur="0.36s" begin="0.68s" fill="freeze"/>
        </text>
        <text x="{tx}" y="158" class="sans" font-size="16" font-weight="500" fill="{t.text}" opacity="0">
          AI · Systems · Automation · Self-Hosting
          <animate attributeName="opacity" from="0" to="1" dur="0.36s" begin="0.92s" fill="freeze"/>
        </text>
        <text x="{tx}" y="190" class="mono" font-size="14.5" fill="{spice_accent}" opacity="0">
          Python · Kotlin · C/C++ · TypeScript · Linux
          <animate attributeName="opacity" from="0" to="1" dur="0.36s" begin="1.16s" fill="freeze"/>
        </text>
        <text x="{tx}" y="228" class="mono" font-size="15" font-weight="600" fill="{quote_color}" opacity="0">
          &gt; &quot;The spice must flow.&quot;
          <animate attributeName="opacity" from="0" to="1" dur="0.36s" begin="1.45s" fill="freeze"/>
        </text>
        <rect class="cursor" x="{tx + 228}" y="214" width="8.5" height="16" fill="{t.fremen}"/>
      </g>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.25" fill="none" stroke="{t.border_strong}" stroke-width="1.2" stroke-opacity="0.76"/>
    </g>
    """
    return svg_wrap(
        w, h,
        "Fremen Portrait & Mentat Profile — Ersi Zyka (@Assareth)",
        defs, style, body,
        "Minimal Fremen ASCII portrait with glowing blue Eyes of Ibad paired with Ersi Zyka's core identity card.",
    )


# ---------------------------------------------------------------------------
# 3. Featured Project Cards (460 x 184) — ONLY OpsDeck & KestrelTV
# ---------------------------------------------------------------------------
def _archive_card_base(
    t: Theme,
    code: str,
    title: str,
    desc_lines: list[str],
    tags: list[str],
    accent: str,
    motif_svg: str,
) -> str:
    w, h = 460, 184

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
      <text x="22" y="64" class="sans" font-size="28" font-weight="700" letter-spacing="0.4" fill="{t.text}">{xml_esc(title)}</text>

      {"".join(desc_els)}
      {"".join(tag_els)}

      <text x="{w - 22}" y="157.5" text-anchor="end" class="mono" font-size="12.5" font-weight="600" fill="{accent}">OPEN ↗</text>

      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="11.25" fill="none" stroke="{t.border_strong}" stroke-width="1.1"/>
    </g>
    """
    return svg_wrap(w, h, f"Featured Project — {title}", defs, style, body, " ".join(desc_lines))


def build_archive_cards(t: Theme) -> dict[str, str]:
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
        ),
    }


# ---------------------------------------------------------------------------
# 4. Minimal Footer (900 x 54)
# ---------------------------------------------------------------------------
def build_footer(t: Theme) -> str:
    w, h = 900, 54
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
      <path d="M 0 46 Q 225 28 450 40 T 900 38 L 900 {h} L 0 {h} Z" fill="{t.dune_2}" opacity="0.52"/>
      <text x="450" y="30" text-anchor="middle" class="mono" font-size="14.5" font-weight="600" letter-spacing="4.5" fill="{t.spice_bright if t.name == 'dark' else t.spice_deep}">
        &quot;THE SPICE MUST FLOW.&quot;
      </text>
      <circle class="beat" cx="450" cy="44" r="2.2" fill="{t.fremen}"/>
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
        (ASSETS / f"footer_{t.name}.svg").write_text(build_footer(t), encoding="utf-8")
    print(f"Generated calm static Arrakis SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
