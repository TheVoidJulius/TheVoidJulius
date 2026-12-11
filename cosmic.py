"""README art in the profile-picture theme: ink black, paper white, ash grey,
skin and umber tones, with a red and ember accent.

  cosmic-banner.svg    the fresco sun banner (assets/art/banner.jpg): slow zoom, turning sun, rays, pollen
  cosmic-planet.svg    the Saturn photo (assets/art/saturn.jpg): float, tilt, ring glint, shooting star
  cosmic-divider.svg   a painted strip in the theme colours
  cosmic-trophies.svg  a poster of trophy cards from GitHub achievements
"""
import base64
import math
import random
import re
from html import escape
from pathlib import Path

from theme import FONT, MONO

ART = Path(__file__).resolve().parent / "assets" / "art"

# Sampled from the profile picture.
INK = "#191919"
CHARCOAL = "#342e2d"
UMBER = "#7a5c55"
SKIN = "#a18379"
ASH = "#b2a7a6"
PAPER = "#e4e0da"
RED = "#b5473f"
EMBER = "#d79a3b"
THEME = {"ink": INK, "charcoal": CHARCOAL, "umber": UMBER, "skin": SKIN,
         "ash": ASH, "paper": PAPER, "red": RED, "ember": EMBER}


def _svg(w, h, label, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
{body}
</svg>
"""


def _jpeg(name):
    return "data:image/jpeg;base64," + base64.b64encode((ART / name).read_bytes()).decode()


# ---------------------------------------------------------------- banner ---

EASE = 'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"'


def banner_svg(name, login):
    W, H = 750, 250
    sx, sy = 362, 128  # the sun in the fresco
    rnd = random.Random(21)
    rays = "".join(
        f'<path d="M{sx} {sy}L{sx + 230 * math.cos(math.radians(a - 2.2)):.1f} {sy + 230 * math.sin(math.radians(a - 2.2)):.1f}'
        f'L{sx + 230 * math.cos(math.radians(a + 2.2)):.1f} {sy + 230 * math.sin(math.radians(a + 2.2)):.1f}Z" fill="url(#ray)"/>'
        for a in range(0, 360, 30))
    pollen = ""
    for i in range(18):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(60, H + 10)
        dx, dy = rnd.uniform(-40, 40), -rnd.uniform(60, 140)
        dur, delay = rnd.uniform(7, 13), rnd.uniform(0, 8)
        col = rnd.choice(["#fff6d8", "#ffe6a3", PAPER])
        pollen += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.8, 2):.1f}" fill="{col}" opacity="0">'
                   f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx:.0f} {dy:.0f}" '
                   f'dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;.9;0" dur="{dur:.1f}s" begin="{delay:.1f}s" '
                   f'repeatCount="indefinite"/></circle>')
    body = f"""  <defs>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <image id="art" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{_jpeg('banner.jpg')}"/>
    <radialGradient id="feather" cx="{sx}" cy="{sy}" r="86" gradientUnits="userSpaceOnUse">
      <stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
    <mask id="sunmask"><rect width="{W}" height="{H}" fill="url(#feather)"/></mask>
    <radialGradient id="glow"><stop offset="0" stop-color="#fff6d8" stop-opacity=".95"/>
      <stop offset=".35" stop-color="#ffe6a3" stop-opacity=".5"/><stop offset="1" stop-color="#ffe6a3" stop-opacity="0"/></radialGradient>
    <radialGradient id="ray" cx="{sx}" cy="{sy}" r="230" gradientUnits="userSpaceOnUse">
      <stop offset=".1" stop-color="#fff3cf" stop-opacity=".55"/><stop offset="1" stop-color="#fff3cf" stop-opacity="0"/></radialGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="1" stop-color="{INK}" stop-opacity=".6"/></linearGradient>
  </defs>
  <g clip-path="url(#frame)">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;-30 -10;0 0" dur="20s"
        additive="sum" repeatCount="indefinite" {EASE}/>
      <animateTransform attributeName="transform" type="scale" values="1;1.08;1" dur="20s"
        additive="sum" repeatCount="indefinite" {EASE}/>
      <use href="#art"/>
      <g opacity=".55">
        <animate attributeName="opacity" values=".3;.7;.3" dur="7s" repeatCount="indefinite"/>
        {rays}
        <animateTransform attributeName="transform" type="rotate" values="0 {sx} {sy};360 {sx} {sy}" dur="80s" repeatCount="indefinite"/>
      </g>
      <g mask="url(#sunmask)">
        <use href="#art">
          <animateTransform attributeName="transform" type="rotate" values="0 {sx} {sy};360 {sx} {sy}" dur="60s" repeatCount="indefinite"/>
        </use>
      </g>
      <circle cx="{sx}" cy="{sy}" r="72" fill="url(#glow)">
        <animate attributeName="opacity" values=".25;.85;.25" dur="5s" repeatCount="indefinite"/>
        <animate attributeName="r" values="58;92;58" dur="5s" repeatCount="indefinite"/>
      </circle>
    </g>
    {pollen}
    <rect x="-300" y="0" width="260" height="{H}" fill="url(#sweep)" transform="skewX(-20)">
      <animate attributeName="x" values="-300;-300;{W + 200}" keyTimes="0;.55;1" dur="11s" repeatCount="indefinite"/>
    </rect>
    <rect width="{W}" height="{H}" fill="url(#shade)"/>
    <text x="24" y="{H - 20}" class="mono" font-size="11" letter-spacing="4" fill="{PAPER}" opacity=".9">{escape(name.upper())}</text>
    <text x="{W - 24}" y="{H - 20}" class="mono" font-size="10" letter-spacing="2" fill="{PAPER}" opacity=".7" text-anchor="end">@{escape(login)}</text>
  </g>"""
    return _svg(W, H, f"{name}: banner", body)


# ---------------------------------------------------------------- saturn ---

def planet_svg():
    W = H = 240
    cx, cy, rx, ry, tilt = 121, 122, 79, 23, -22  # the ring in the photo
    rnd = random.Random(11)
    stars = ""
    for i in range(24):
        x, y = rnd.uniform(6, W - 6), rnd.uniform(6, H - 6)
        if 35 < x < 205 and 80 < y < 165:
            continue
        stars += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.6, .9, 1.2, 1.5])}" fill="{PAPER}" opacity=".2">'
                  f'<animate attributeName="opacity" values=".1;1;.1" dur="{rnd.uniform(2, 5):.1f}s" '
                  f'begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>')
    front = f"M{cx + rx} {cy}A{rx} {ry} 0 0 1 {cx - rx} {cy}A{rx} {ry} 0 0 1 {cx + rx} {cy}"
    body = f"""  <defs>
    <clipPath id="round"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".45"/>
      <stop offset="1" stop-color="#ffd9a0" stop-opacity="0"/></radialGradient>
    <radialGradient id="glint"><stop offset="0" stop-color="#fffaf0"/><stop offset=".4" stop-color="#ffe2b0" stop-opacity=".7"/>
      <stop offset="1" stop-color="#ffe2b0" stop-opacity="0"/></radialGradient>
    <linearGradient id="trail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PAPER}" stop-opacity="0"/>
      <stop offset="1" stop-color="{PAPER}"/></linearGradient>
  </defs>
  <g clip-path="url(#round)">
    <rect width="{W}" height="{H}" fill="#06070a"/>
    {stars}
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.78;.82;.9;1" dur="9s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 0;150 70;150 70" keyTimes="0;.78;.9;1" dur="9s" repeatCount="indefinite"/>
      <rect x="-10" y="20" width="46" height="1.6" rx=".8" fill="url(#trail)" transform="rotate(25 36 20)"/>
    </g>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="6s"
        additive="sum" repeatCount="indefinite" {EASE}/>
      <animateTransform attributeName="transform" type="rotate" values="-3 {cx} {cy};3 {cx} {cy};-3 {cx} {cy}"
        dur="12s" additive="sum" repeatCount="indefinite" {EASE}/>
      <ellipse cx="{cx}" cy="{cy}" rx="{rx + 10}" ry="{ry + 22}" fill="url(#halo)" transform="rotate({tilt} {cx} {cy})">
        <animate attributeName="opacity" values=".35;1;.35" dur="4s" repeatCount="indefinite"/>
      </ellipse>
      <image width="{W}" height="{H}" href="{_jpeg('saturn.jpg')}" style="mix-blend-mode:screen"/>
      <g transform="rotate({tilt} {cx} {cy})">
        <circle r="9" fill="url(#glint)">
          <animateMotion path="{front}" dur="6s" repeatCount="indefinite"/>
          <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.48;.5;.98;1" dur="6s" repeatCount="indefinite"/>
        </circle>
      </g>
    </g>
  </g>"""
    return _svg(W, H, "Saturn", body)


def divider_svg():
    W, H = 860, 10
    rnd = random.Random(3)
    colors = [RED, EMBER, PAPER, ASH, SKIN, UMBER]
    out, x = "", 0
    while x < W:
        w = rnd.uniform(8, 46)
        out += (f'<rect x="{x:.1f}" y="0" width="{w:.1f}" height="{H}" fill="{rnd.choice(colors)}" '
                f'opacity="{rnd.uniform(.45, 1):.2f}"/>')
        x += w + rnd.choice([0, 0, 2, 4, 10])
    return _svg(W, H, "Divider", f'  <g transform="skewX(-30)">{out}</g>')


# --------------------------------------------------------- trophy poster ---

def _notched(w, h, s=8):
    return f"M{s} 0H{w - s}V{s}H{w}V{h - s}H{w - s}V{h}H{s}V{h - s}H0V{s}H{s}Z"


PIXEL_TROPHY = [
    "..YYYYYYYY..",
    "YYYwYYYYYYYY",
    "Y.YwYYYYYY.Y",
    "Y.YYYYYYYY.Y",
    ".YYYYYYYYYY.",
    "..YYYYYYYY..",
    "...YYYYYY...",
    ".....YY.....",
    ".....YY.....",
    "...oooooo...",
    "..oooooooo..",
]


def _pixel_art(rows, px, colors):
    return "".join(f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}" fill="{colors[ch]}"/>'
                   for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in colors)


def trophy_board_svg(achievements, merged_prs):
    """A sticker-board poster of trophy cards, like a Holopin board."""
    W, H = 860, 300
    rnd = random.Random(5)
    tier_frame = {"x2": ASH, "x3": EMBER, "x4": RED}
    doodles = ""
    glyphs = ["{ }", "&lt;/&gt;", "★", "◇", "✦", "()", "#", "λ", "∞", "☾", ";", "~"]
    for _ in range(70):
        doodles += (f'<text x="{rnd.uniform(0, W):.0f}" y="{rnd.uniform(0, H):.0f}" '
                    f'font-size="{rnd.uniform(12, 26):.0f}" fill="{CHARCOAL}" '
                    f'transform="rotate({rnd.uniform(-30, 30):.0f})" class="mono">{rnd.choice(glyphs)}</text>')

    cards = [{"name": "Open Source", "img": None, "caption": f"{merged_prs:,} PRs merged", "frame": EMBER}]
    for a in achievements[:6]:
        cards.append({"name": a["name"], "img": a["img"], "caption": a.get("tier") or "unlocked",
                      "frame": tier_frame.get(a.get("tier"), PAPER)})

    CW, CH = 128, 158
    n = len(cards)
    span = W - 210
    step = min(CW + 12, span / max(1, n)) if n > 1 else 0
    x0 = 190 + (span - step * (n - 1) - CW) / 2
    stack = ""
    for k in range(4):  # the fanned stack on the left
        stack += (f'<g transform="translate({28 + k * 22} {58 + k * 10}) rotate({-8 + k * 3} 60 80)">'
                  f'<path d="{_notched(118, 150)}" fill="#24201f" stroke="{SKIN}" stroke-width="3"/>'
                  f'<path d="{_notched(96, 96, 6)}" transform="translate(11 12)" fill="{CHARCOAL}"/>'
                  f'<rect x="20" y="120" width="78" height="10" fill="{SKIN}" opacity=".5"/></g>')
    body_cards = ""
    for i, c in enumerate(cards):
        x = x0 + i * step
        y = 70 + (14 if i % 2 else 0)
        rot = rnd.uniform(-5, 5)
        fr = c["frame"]
        if c["img"]:
            art = f'<image x="20" y="18" width="88" height="88" href="data:image/png;base64,{c["img"]}"/>'
        else:
            art = ('<g transform="translate(28 24)">'
                   + _pixel_art(PIXEL_TROPHY, 6, {"Y": EMBER, "w": PAPER, "o": UMBER}) + "</g>")
        size = min(10.5, (104 / max(1, len(c["name"])) - .3) / .62)
        body_cards += f"""
  <g transform="translate({x:.1f} {y}) rotate({rot:.1f} {CW / 2} {CH / 2})">
    <path d="{_notched(CW, CH)}" transform="translate(5 6)" fill="#000" opacity=".5"/>
    <path d="{_notched(CW, CH)}" fill="#211d1c" stroke="{fr}" stroke-width="4"/>
    <path d="{_notched(CW - 24, 100, 6)}" transform="translate(12 12)" fill="{INK}" stroke="{fr}" stroke-opacity=".35" stroke-width="2"/>
    {art}
    <rect x="10" y="{CH - 44}" width="{CW - 20}" height="34" fill="{fr}" opacity=".14"/>
    <text x="{CW / 2}" y="{CH - 29}" class="mono" font-size="{size:.1f}" font-weight="800" letter-spacing=".3" fill="{PAPER}" text-anchor="middle">{escape(c["name"].upper())}</text>
    <text x="{CW / 2}" y="{CH - 15}" class="mono" font-size="9.5" fill="{fr}" text-anchor="middle">{escape(c["caption"])}</text>
  </g>"""
    body = f"""  <defs><clipPath id="tb"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <linearGradient id="tbbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f1b1a"/><stop offset="1" stop-color="{INK}"/></linearGradient></defs>
  <g clip-path="url(#tb)">
    <rect width="{W}" height="{H}" fill="url(#tbbg)"/>
    {doodles}
    {stack}
    {body_cards}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{CHARCOAL}"/>"""
    return _svg(W, H, "Trophy poster", body)


# --------------------------------------------------------------- recolor ---

def _hex(c):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def _mix(ramp, t):
    """Colour at t (0-1) along a list of hex stops."""
    t = max(0.0, min(1.0, t))
    pos = t * (len(ramp) - 1)
    i = min(int(pos), len(ramp) - 2)
    f = pos - i
    a, b = _hex(ramp[i]), _hex(ramp[i + 1])
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * f) for x, y in zip(a, b))


NEUTRAL_RAMP = [INK, "#24201f", CHARCOAL, "#55463f", UMBER, SKIN, ASH, PAPER]
COOL_RAMP = [INK, "#2a2321", UMBER, SKIN, EMBER, "#f0d29a"]
WARM_RAMP = [INK, "#3a1f1c", "#7d302b", RED, "#d77a66", "#f2c2b5"]
GOLD_RAMP = [INK, "#3b2a17", "#8a5d22", EMBER, "#ecc77d", "#fbecc9"]


def _theme_color(match):
    r, g, b = (v / 255 for v in _hex(match.group(0)))
    hi, lo = max(r, g, b), min(r, g, b)
    light = .2126 * r + .7152 * g + .0722 * b
    sat = 0 if hi == 0 else (hi - lo) / hi
    if sat < .35 or hi < .18:
        return _mix(NEUTRAL_RAMP, light ** .85)
    d = hi - lo
    if hi == r:
        hue = (60 * ((g - b) / d)) % 360
    elif hi == g:
        hue = 60 * ((b - r) / d) + 120
    else:
        hue = 60 * ((r - g) / d) + 240
    if hue < 18 or hue >= 290:          # reds, pinks, magentas -> the red accent
        return _mix(WARM_RAMP, .25 + light * .8)
    if hue < 70:                         # oranges, yellows -> ember / gold
        return _mix(GOLD_RAMP, .2 + light * .8)
    return _mix(COOL_RAMP, .1 + light * .95)   # greens, cyans, blues, purples -> skin to ember


def recolor(svg):
    """Repaint any SVG in the profile-picture palette, keeping its light and dark."""
    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", _theme_color, svg)
