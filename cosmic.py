"""Cosmic README art: a space banner with flowing colour ribbons, a ringed
planet and a rainbow divider. All three are still images (no animation).
Trophies and stats come from public widget services linked in the README."""
import random
import re
from html import escape

from theme import FONT, MONO

LINE = "#30363d"
SPECTRUM = ["#ff3d6e", "#ff8a00", "#ffd60a", "#3ddc97", "#00b4ff", "#7b5cff", "#ff3d6e"]


def _svg(w, h, label, body, extra_style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
    {extra_style}
  </style>
{body}
</svg>
"""


def _still(svg):
    """Drop every animation so the art is a still image."""
    svg = re.sub(r"<animate(?:Transform)?\b[^>]*/>", "", svg)
    return re.sub(r'\s*stroke-dash(?:array|offset)="[^"]*"', "", svg)


def _stops(colors, opacity=1.0):
    n = len(colors) - 1
    return "".join(f'<stop offset="{i / n:.3f}" stop-color="{c}" stop-opacity="{opacity}"/>'
                   for i, c in enumerate(colors))


def _stars(rnd, w, h, n, twinkle=8):
    out = ""
    for i in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice([.5, .6, .8, 1, 1.3]) if i % 17 else 1.8
        op = rnd.uniform(.35, .95)
        anim = ""
        if i < twinkle:
            anim = (f'<animate attributeName="opacity" values="{op:.2f};.1;{op:.2f}" '
                    f'dur="{rnd.uniform(2.5, 5):.1f}s" begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/>')
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{op:.2f}">{anim}</circle>'
    return out


# ---------------------------------------------------------------- banner ---

def banner_svg(name, login):
    W, H = 860, 270
    rnd = random.Random(7)
    core_x, core_y = 655, 112
    strands, glows = "", ""
    palette = [("#ff3d6e", "#ff8a00"), ("#ff8a00", "#ffd60a"), ("#ffd60a", "#fff4c2"),
               ("#7b5cff", "#00b4ff"), ("#00b4ff", "#9ff3ff"), ("#ff2d55", "#ff8a00"),
               ("#ffb000", "#fff"), ("#c13cff", "#ff3d6e")]
    defs = ""
    for i in range(22):
        y0 = rnd.uniform(-30, H + 40)
        amp = rnd.uniform(25, 80)
        c1x, c2x = rnd.uniform(140, 300), rnd.uniform(380, 560)
        c1y = y0 + rnd.choice([-1, 1]) * amp
        c2y = core_y + rnd.uniform(-70, 70)
        ex = core_x + rnd.uniform(-30, 150)
        ey = core_y + rnd.uniform(-6, 6)
        d = f"M-40 {y0:.1f} C{c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {ex:.1f} {ey:.1f}"
        a, b = palette[i % len(palette)]
        defs += (f'<linearGradient id="s{i}" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">'
                 f'<stop offset="0" stop-color="{a}" stop-opacity="0"/>'
                 f'<stop offset=".35" stop-color="{a}" stop-opacity=".9"/>'
                 f'<stop offset=".72" stop-color="{b}"/>'
                 f'<stop offset=".9" stop-color="#fff" stop-opacity=".9"/>'
                 f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        width = rnd.choice([1.2, 2, 3, 5, 8, 12]) if i % 5 else rnd.uniform(16, 26)
        dash = rnd.uniform(500, 900)
        flow = (f'stroke-dasharray="{dash:.0f} 260" stroke-dashoffset="0">'
                f'<animate attributeName="stroke-dashoffset" values="0;-{dash + 260:.0f}" '
                f'dur="{rnd.uniform(9, 16):.1f}s" repeatCount="indefinite"/></path>') if i % 3 == 0 else "/>"
        strands += (f'<path d="{d}" fill="none" stroke="url(#s{i})" stroke-width="{width:.1f}" '
                    f'stroke-linecap="round" opacity="{rnd.uniform(.55, .95):.2f}" {flow}')
        if width > 4:
            glows += f'<path d="{d}" fill="none" stroke="url(#s{i})" stroke-width="{width * 2.6:.1f}" stroke-linecap="round"/>'
    body = f"""  <defs>
    {defs}
    <filter id="blur" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
    <filter id="soft"><feGaussianBlur stdDeviation="1.2"/></filter>
    <radialGradient id="core"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#fff6d6" stop-opacity=".9"/>
      <stop offset="1" stop-color="#ffb000" stop-opacity="0"/></radialGradient>
    <radialGradient id="neb" cx=".75" cy=".4" r=".6"><stop offset="0" stop-color="#3b1d6e" stop-opacity=".55"/>
      <stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".7" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity=".75"/></linearGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="#05050a"/>
    <rect width="{W}" height="{H}" fill="url(#neb)"/>
    {_stars(rnd, W, H, 170, 14)}
    <g filter="url(#blur)" opacity=".55">{glows}</g>
    <g filter="url(#soft)">{strands}</g>
    <circle cx="{core_x}" cy="{core_y}" r="46" fill="url(#core)">
      <animate attributeName="r" values="40;54;40" dur="4s" repeatCount="indefinite"/>
    </circle>
    <path d="M{core_x - 70} {core_y}H{core_x + 70}M{core_x} {core_y - 22}V{core_y + 22}" stroke="#fff" stroke-width="1.4" opacity=".85"/>
    <rect width="{W}" height="{H}" fill="url(#fade)"/>
    <text x="28" y="{H - 26}" class="mono" font-size="12" letter-spacing="4" fill="#fff" opacity=".85">{escape(name.upper())}</text>
    <text x="{W - 28}" y="{H - 26}" class="mono" font-size="11" letter-spacing="2" fill="#fff" opacity=".55" text-anchor="end">&lt;/&gt; @{escape(login)}</text>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{LINE}"/>"""
    return _still(_svg(W, H, f"{name}: cosmic banner", body))


# ---------------------------------------------------------------- planet ---

def planet_svg():
    W = H = 240
    rnd = random.Random(11)
    ring = f"""<linearGradient id="ring" x1="0" y1="0" x2="1" y2="0">{_stops(SPECTRUM)}
      <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="10s" repeatCount="indefinite"/>
    </linearGradient>"""
    ell = 'cx="120" cy="120" rx="112" ry="30" fill="none" stroke="url(#ring)"'
    body = f"""  <defs>
    {ring}
    <radialGradient id="ball" cx=".38" cy=".32" r=".75">
      <stop offset="0" stop-color="#fff3e6"/><stop offset=".35" stop-color="#f7a8c4"/>
      <stop offset=".7" stop-color="#8c7bff"/><stop offset="1" stop-color="#2b2563"/>
    </radialGradient>
    <radialGradient id="halo"><stop offset=".55" stop-color="#ff8ac0" stop-opacity=".35"/><stop offset="1" stop-color="#ff8ac0" stop-opacity="0"/></radialGradient>
    <clipPath id="back"><rect x="0" y="0" width="240" height="120"/></clipPath>
    <clipPath id="front"><rect x="0" y="120" width="240" height="120"/></clipPath>
    <filter id="glow"><feGaussianBlur stdDeviation="2.2"/></filter>
  </defs>
  {_stars(rnd, W, H, 28, 6)}
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="6s" repeatCount="indefinite"/>
    <g transform="rotate(-28 120 120)">
      <g clip-path="url(#back)"><ellipse {ell} stroke-width="9" opacity=".75"/><ellipse {ell} stroke-width="16" opacity=".35" filter="url(#glow)"/></g>
      <circle cx="120" cy="120" r="78" fill="url(#halo)"/>
      <circle cx="120" cy="120" r="56" fill="url(#ball)"/>
      <path d="M70 108c30-10 70-10 100 0M66 128c36 10 72 10 108 0" stroke="#fff" stroke-opacity=".18" stroke-width="5" fill="none"/>
      <g clip-path="url(#front)"><ellipse {ell} stroke-width="16" opacity=".35" filter="url(#glow)"/><ellipse {ell} stroke-width="9"/></g>
    </g>
  </g>"""
    return _still(_svg(W, H, "Ringed planet", body))


def divider_svg():
    W, H = 860, 10
    rnd = random.Random(3)
    dashes = ""
    x = 0
    while x < W:
        w = rnd.uniform(6, 40)
        dashes += f'<rect x="{x:.1f}" y="0" width="{w:.1f}" height="{H}" fill="url(#rb)" opacity="{rnd.uniform(.35, 1):.2f}"/>'
        x += w + rnd.choice([0, 0, 2, 4, 10])
    body = f"""  <defs><linearGradient id="rb" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">{_stops(SPECTRUM * 2)}
    <animateTransform attributeName="gradientTransform" type="translate" values="0 0;-{W} 0" dur="12s" repeatCount="indefinite"/>
  </linearGradient></defs>
  <g transform="skewX(-30)">{dashes}</g>"""
    return _still(_svg(W, H, "Divider", body))
