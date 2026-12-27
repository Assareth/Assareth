"""Arrakis design system: palettes, geometry helpers, and custom vector lettering."""

from __future__ import annotations

from dataclasses import dataclass
from xml.sax.saxutils import escape


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    bg_deep: str
    surface: str
    surface_alt: str
    border: str
    border_strong: str
    text: str
    text_muted: str
    text_dim: str
    sun_core: str
    sun_mid: str
    sun_halo: str
    dune_1: str  # farthest ridge
    dune_2: str
    dune_3: str
    dune_4: str  # foreground silhouette
    spice: str
    spice_bright: str
    spice_deep: str
    fremen: str
    fremen_glow: str
    fremen_dim: str
    grid_empty: str
    grid_lvl1: str
    grid_lvl2: str
    grid_lvl3: str
    grid_lvl4: str
    worm_body: str
    worm_ridge: str
    worm_maw: str
    worm_furnace: str
    scanline: str
    vignette_opacity: str


DARK = Theme(
    name="dark",
    bg="#0F0B08",
    bg_deep="#0C0907",
    surface="#14100C",
    surface_alt="#1D1510",
    border="#3A281C",
    border_strong="#68452C",
    text="#F7EFE2",
    text_muted="#DFCCB2",
    text_dim="#B99F80",
    sun_core="#FFF0D2",
    sun_mid="#DF9D52",
    sun_halo="#7B431E",
    dune_1="#2E1C11",
    dune_2="#24150C",
    dune_3="#1A0F08",
    dune_4="#100906",
    spice="#C99457",
    spice_bright="#F0BE78",
    spice_deep="#68452C",
    fremen="#539EEB",
    fremen_glow="#90C8FF",
    fremen_dim="#1F4F86",
    grid_empty="#1B140F",
    grid_lvl1="#4A2E1A",
    grid_lvl2="#8A562B",
    grid_lvl3="#C99457",
    grid_lvl4="#539EEB",
    worm_body="#3B2416",
    worm_ridge="#C99457",
    worm_maw="#1A0E08",
    worm_furnace="#FF9E42",
    scanline="#E8D0B1",
    vignette_opacity="0.52",
)

LIGHT = Theme(
    name="light",
    bg="#F6EFE4",
    bg_deep="#EDE1CF",
    surface="#FBF6EE",
    surface_alt="#F0E4D2",
    border="#CBB393",
    border_strong="#8C6239",
    text="#1A120C",
    text_muted="#3F2D1E",
    text_dim="#5E4632",
    sun_core="#FFF8E8",
    sun_mid="#DF9A4E",
    sun_halo="#D9B080",
    dune_1="#DFC6A5",
    dune_2="#C89F72",
    dune_3="#9C6F45",
    dune_4="#5A3921",
    spice="#A36B2E",
    spice_bright="#D48E40",
    spice_deep="#6E441F",
    fremen="#1F6BB8",
    fremen_glow="#4D9BE6",
    fremen_dim="#9AC3EB",
    grid_empty="#EAE0D1",
    grid_lvl1="#DFC39F",
    grid_lvl2="#C9975E",
    grid_lvl3="#9E652B",
    grid_lvl4="#1F6BB8",
    worm_body="#6B4426",
    worm_ridge="#E8C28C",
    worm_maw="#2B180D",
    worm_furnace="#F59131",
    scanline="#5A3921",
    vignette_opacity="0.16",
)

THEMES = (DARK, LIGHT)

MONO_FONT = "'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
SANS_FONT = "'Space Grotesk', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"


def xml_esc(text: str) -> str:
    return escape(text, {'"': "&quot;", "'": "&apos;"})


def assareth_wordmark_paths(
    cx: float,
    cy: float,
    letter_h: float = 54.0,
    letter_w: float = 38.0,
    gap: float = 20.0,
    stroke_w: float = 3.2,
) -> tuple[list[str], float, float]:
    """
    Build original monumental Dune-inspired geometric vector paths for 'ASSARETH'.
    Minimalist open geometry: crossbar-free chevron A (with a suspended diamond spice node),
    sculpted open S, sharp architectural R, open E, towering T, crossbar-less monumental H.
    Returns (list of path 'd' strings, total_width, left_x).
    """
    word = "ASSARETH"
    total_w = len(word) * letter_w + (len(word) - 1) * gap
    x0 = cx - total_w / 2.0
    top = cy - letter_h / 2.0
    bot = cy + letter_h / 2.0
    mid = cy
    paths: list[str] = []

    def add_a(x: float) -> None:
        # Dune-style monumental A: sharp chevron apex, subtle crescent bar replaced by tiny peak
        w = letter_w
        paths.append(
            f"M {x:.1f} {bot:.1f} L {x + w * 0.5:.1f} {top:.1f} L {x + w:.1f} {bot:.1f}"
        )
        # Tiny inner floating arc/caret (echoing desert horizon)
        paths.append(
            f"M {x + w * 0.30:.1f} {mid + letter_h * 0.20:.1f} "
            f"Q {x + w * 0.5:.1f} {mid + letter_h * 0.08:.1f} "
            f"{x + w * 0.70:.1f} {mid + letter_h * 0.20:.1f}"
        )

    def add_s(x: float) -> None:
        w = letter_w
        r = letter_h * 0.23
        paths.append(
            f"M {x + w * 0.94:.1f} {top + r * 0.42:.1f} "
            f"C {x + w * 0.80:.1f} {top - 2:.1f} {x + w * 0.14:.1f} {top - 2:.1f} {x + w * 0.10:.1f} {top + r:.1f} "
            f"C {x + w * 0.06:.1f} {mid - 3:.1f} {x + w * 0.94:.1f} {mid + 3:.1f} {x + w * 0.90:.1f} {bot - r:.1f} "
            f"C {x + w * 0.86:.1f} {bot + 2:.1f} {x + w * 0.18:.1f} {bot + 2:.1f} {x + w * 0.06:.1f} {bot - r * 0.42:.1f}"
        )

    def add_r(x: float) -> None:
        w = letter_w
        # Open monumental stem + clean bowl + angled diagonal leg
        paths.append(f"M {x + w * 0.08:.1f} {bot:.1f} L {x + w * 0.08:.1f} {top:.1f}")
        paths.append(
            f"M {x + w * 0.08:.1f} {top:.1f} L {x + w * 0.62:.1f} {top:.1f} "
            f"C {x + w * 0.98:.1f} {top:.1f} {x + w * 0.98:.1f} {mid:.1f} {x + w * 0.62:.1f} {mid:.1f} "
            f"L {x + w * 0.14:.1f} {mid:.1f}"
        )
        paths.append(
            f"M {x + w * 0.50:.1f} {mid:.1f} L {x + w * 0.94:.1f} {bot:.1f}"
        )

    def add_e(x: float) -> None:
        w = letter_w
        # Minimalist Dune-inspired triple horizontal bars (no vertical spine!)
        paths.append(f"M {x + w * 0.08:.1f} {top:.1f} L {x + w * 0.92:.1f} {top:.1f}")
        paths.append(f"M {x + w * 0.08:.1f} {mid:.1f} L {x + w * 0.78:.1f} {mid:.1f}")
        paths.append(f"M {x + w * 0.08:.1f} {bot:.1f} L {x + w * 0.92:.1f} {bot:.1f}")

    def add_t(x: float) -> None:
        w = letter_w
        paths.append(f"M {x + w * 0.02:.1f} {top:.1f} L {x + w * 0.98:.1f} {top:.1f}")
        paths.append(f"M {x + w * 0.50:.1f} {top:.1f} L {x + w * 0.50:.1f} {bot:.1f}")

    def add_h(x: float) -> None:
        w = letter_w
        paths.append(f"M {x + w * 0.10:.1f} {top:.1f} L {x + w * 0.10:.1f} {bot:.1f}")
        paths.append(f"M {x + w * 0.90:.1f} {top:.1f} L {x + w * 0.90:.1f} {bot:.1f}")
        # Subtle suspended central horizontal tick (monumental breathing space)
        paths.append(f"M {x + w * 0.30:.1f} {mid:.1f} L {x + w * 0.70:.1f} {mid:.1f}")

    builders = {
        "A": add_a,
        "S": add_s,
        "R": add_r,
        "E": add_e,
        "T": add_t,
        "H": add_h,
    }
    for i, ch in enumerate(word):
        builders[ch](x0 + i * (letter_w + gap))

    return paths, total_w, x0


def svg_wrap(
    width: int,
    height: int,
    title: str,
    defs: str,
    style: str,
    body: str,
    desc: str = "",
) -> str:
    desc_tag = f"<desc>{xml_esc(desc)}</desc>" if desc else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{xml_esc(title)}">\n'
        f"<title>{xml_esc(title)}</title>{desc_tag}\n"
        f"<defs>\n{defs}\n</defs>\n"
        f"<style>\n{style}\n"
        f"@media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation: none !important; transition: none !important; }} }}\n"
        f"</style>\n"
        f"{body}\n"
        f"</svg>\n"
    )
