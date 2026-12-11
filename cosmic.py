"""README art in the profile-picture theme: ink black, paper white, ash grey,
skin and umber tones, with a red and ember accent.

  cosmic-banner.svg    the fresco sun banner (assets/art/banner.jpg), gently breathing
  cosmic-planet.svg    the Saturn photo (assets/art/saturn.jpg), floating with a soft glow
  cosmic-divider.svg   a painted strip in the theme colours
  cosmic-trophies.svg  a poster of trophy cards from GitHub achievements
"""
import base64
import random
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

def banner_svg(name, login):
    W, H = 750, 250
    sx, sy = 362, 128  # the sun in the fresco
    body = f"""  <defs>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <radialGradient id="glow"><stop offset="0" stop-color="#fff6d8" stop-opacity=".9"/>
      <stop offset=".35" stop-color="#ffe6a3" stop-opacity=".45"/><stop offset="1" stop-color="#ffe6a3" stop-opacity="0"/></radialGradient>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset=".65" stop-color="{INK}" stop-opacity="0"/>
      <stop offset="1" stop-color="{INK}" stop-opacity=".55"/></linearGradient>
  </defs>
  <g clip-path="url(#frame)">
    <g>
      <animateTransform attributeName="transform" type="scale" values="1;1.045;1" dur="18s"
        additive="sum" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <animateTransform attributeName="transform" type="translate" values="0 0;-16 -5;0 0" dur="18s"
        additive="sum" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <image width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" href="{_jpeg('banner.jpg')}"/>
      <circle cx="{sx}" cy="{sy}" r="70" fill="url(#glow)" opacity=".5">
        <animate attributeName="opacity" values=".25;.65;.25" dur="6s" repeatCount="indefinite"/>
        <animate attributeName="r" values="62;82;62" dur="6s" repeatCount="indefinite"/>
      </circle>
    </g>
    <rect width="{W}" height="{H}" fill="url(#shade)"/>
    <text x="24" y="{H - 20}" class="mono" font-size="11" letter-spacing="4" fill="{PAPER}" opacity=".9">{escape(name.upper())}</text>
    <text x="{W - 24}" y="{H - 20}" class="mono" font-size="10" letter-spacing="2" fill="{PAPER}" opacity=".7" text-anchor="end">@{escape(login)}</text>
  </g>"""
    return _svg(W, H, f"{name}: banner", body)


# ---------------------------------------------------------------- saturn ---

def planet_svg():
    W = H = 240
    rnd = random.Random(11)
    stars = ""
    for i in range(10):
        x, y = rnd.uniform(10, W - 10), rnd.uniform(10, H - 10)
        if 70 < x < 190 and 80 < y < 170:
            continue
        stars += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([.7, 1, 1.3])}" fill="{PAPER}">'
                  f'<animate attributeName="opacity" values=".15;.9;.15" dur="{rnd.uniform(3, 6):.1f}s" '
                  f'begin="{rnd.uniform(0, 3):.1f}s" repeatCount="indefinite"/></circle>')
    body = f"""  <defs>
    <clipPath id="round"><rect width="{W}" height="{H}" rx="16"/></clipPath>
    <radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".35"/>
      <stop offset="1" stop-color="#ffd9a0" stop-opacity="0"/></radialGradient>
  </defs>
  <g clip-path="url(#round)">
    <rect width="{W}" height="{H}" fill="#06070a"/>
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="7s"
        repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" values="-1.5 120 120;1.5 120 120;-1.5 120 120"
          dur="14s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
        <image width="{W}" height="{H}" href="{_jpeg('saturn.jpg')}"/>
      </g>
      <ellipse cx="120" cy="120" rx="80" ry="40" fill="url(#halo)" transform="rotate(-20 120 120)">
        <animate attributeName="opacity" values=".4;1;.4" dur="5s" repeatCount="indefinite"/>
      </ellipse>
    </g>
    {stars}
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
