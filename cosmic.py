"""README art in the profile-picture theme: ink black, paper white, ash grey,
skin and umber tones, with a red and ember accent.

  cosmic-banner.svg    the fresco sun banner (assets/art/banner.jpg): slow zoom, turning sun, rays, pollen
  cosmic-planet.svg    the Saturn photo (assets/art/saturn.jpg): float, tilt, ring glint, shooting star
  cosmic-divider.svg   the marble strip (assets/art/marble-flow.jpg) flowing like liquid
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


def _wave(W, y, amp, wl, phase):
    """A smooth sine-like path: one Q then T segments every half wavelength."""
    x0 = -wl + phase % wl
    d = f"M{x0:.1f} {y}Q{x0 + wl / 4:.1f} {y - amp:.1f} {x0 + wl / 2:.1f} {y}"
    x = x0 + wl / 2
    while x < W + wl:
        x += wl / 2
        d += f"T{x:.1f} {y}"
    return d


def divider_svg():
    """A thin line of gold-and-cream marble (assets/art/marble-flow.jpg) streaming
    along like liquid: the strip loops forever (it alternates with its
    mirror image, so there is no seam), a turbulence warp keeps the swirls
    wobbling (the noise
    field slides and breathes, so the ripples travel instead of re-rolling), and the odd
    glint catches the light."""
    W, H = 860, 14
    TW, TH = 900, 20            # one tile of the strip, squashed into a thin streak
    SPLINE = 'calcMode="spline" keyTimes="0;.5;1" keySplines=".45 0 .55 1;.45 0 .55 1"'
    img = _jpeg("marble-flow.jpg")
    y0 = (H - TH) / 2
    tiles = "".join(  # the image is embedded once and reused; odd tiles are mirrored
        f'<use href="#tile" transform="translate({(k + 1) * TW} 0) scale(-1 1)"/>' if k % 2
        else f'<use href="#tile" x="{k * TW}"/>'
        for k in range(3))
    rnd = random.Random(8)
    glints = "".join(
        f'<circle cx="{rnd.uniform(120, W - 120):.0f}" cy="{H / 2 + rnd.uniform(-2, 2):.1f}" r="1.1" '
        f'fill="#fff6e0" filter="url(#glow)" opacity="0">'
        f'<animate attributeName="opacity" values="0;.9;0;0" keyTimes="0;.08;.16;1" dur="{rnd.uniform(7, 10):.1f}s" '
        f'begin="{rnd.uniform(0, 8):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(3))
    body = f"""  <defs>
    <image id="tile" href="{img}" x="0" y="{y0}" width="{TW}" height="{TH}" preserveAspectRatio="none"/>
    <filter id="liquid" filterUnits="userSpaceOnUse" x="-500" y="-12" width="1900" height="{H + 24}"
            color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.011 0.2" numOctaves="1" seed="4" result="field"/>
      <feOffset in="field" dx="0" result="noise">
        <animate attributeName="dx" values="0;-420;0" dur="14s" {SPLINE} repeatCount="indefinite"/>
      </feOffset>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="8" xChannelSelector="R" yChannelSelector="G">
        <animate attributeName="scale" values="6;11;6" dur="5s" {SPLINE} repeatCount="indefinite"/>
      </feDisplacementMap>
    </filter>
    <filter id="glow" x="-400%" y="-400%" width="900%" height="900%">
      <feGaussianBlur stdDeviation="1.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <linearGradient id="ends" x1="0" x2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/>
      <stop offset=".88" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sides" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff"/>
      <stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="fadeX"><rect width="{W}" height="{H}" fill="url(#ends)"/></mask>
    <mask id="fadeY"><rect width="{W}" height="{H}" fill="url(#sides)"/></mask>
  </defs>
  <g mask="url(#fadeX)">
    <g mask="url(#fadeY)">
      <g filter="url(#liquid)">
        <g>
          {tiles}
          <animateTransform attributeName="transform" type="translate" values="0 0;-{2 * TW} 0" dur="26s" repeatCount="indefinite"/>
        </g>
      </g>
    </g>
    {glints}
  </g>"""
    return _svg(W, H, "Divider", body)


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
