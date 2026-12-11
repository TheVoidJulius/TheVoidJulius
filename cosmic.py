"""Cosmic README look: black space, flowing colour ribbons, a ringed planet,
a Holopin-style trophy board and monochrome stat cards.

Static art:  cosmic-banner.svg, cosmic-planet.svg, cosmic-divider.svg
Live data:   cosmic-trophies.svg, cosmic-stats.svg, cosmic-streak.svg, cosmic-graph.svg
"""
import datetime as dt
import math
import random
from html import escape

from theme import FONT, MONO

INK = "#e6edf3"
MUTED = "#8b949e"
LINE = "#30363d"
PANEL = "#0d1117"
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
    return _svg(W, H, f"{name}: cosmic banner", body)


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
    return _svg(W, H, "Ringed planet", body)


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
    return _svg(W, H, "Divider", body)


# ------------------------------------------------------- trophy board ---

def _notched(w, h, s=8):
    return (f"M{s} 0H{w - s}V{s}H{w}V{h - s}H{w - s}V{h}H{s}V{h - s}H0V{s}H{s}Z")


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
    out = ""
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch in colors:
                out += f'<rect x="{c * px}" y="{r * px}" width="{px}" height="{px}" fill="{colors[ch]}"/>'
    return out


def trophy_board_svg(achievements, merged_prs):
    W, H = 860, 300
    rnd = random.Random(5)
    tier_frame = {"x2": "#c9d1dc", "x3": "#ffd166", "x4": "#ff8ac0"}
    # Doodle wallpaper, like a sticker board.
    doodles = ""
    glyphs = ["{ }", "&lt;/&gt;", "★", "◇", "✦", "()", "#", "λ", "∞", "⌘", "☾", ";"]
    for _ in range(70):
        doodles += (f'<text x="{rnd.uniform(0, W):.0f}" y="{rnd.uniform(0, H):.0f}" font-size="{rnd.uniform(12, 26):.0f}" '
                    f'fill="#2a2f3a" transform="rotate({rnd.uniform(-30, 30):.0f})" class="mono">{rnd.choice(glyphs)}</text>')

    cards = [{"name": "Open Source", "tier": "", "img": None,
              "caption": f"{merged_prs:,} PRs merged", "frame": "#ffd166"}]
    for a in achievements[:6]:
        cards.append({"name": a["name"], "tier": a.get("tier") or "", "img": a["img"],
                      "caption": a.get("tier") or "unlocked", "frame": tier_frame.get(a.get("tier"), "#b9a6ff")})

    CW, CH = 128, 158
    n = len(cards)
    span = W - 210
    step = min(CW + 12, span / max(1, n)) if n > 1 else 0
    x0 = 190 + (span - step * (n - 1) - CW) / 2
    stack = ""
    for k in range(4):  # the fanned stack on the left
        stack += (f'<g transform="translate({28 + k * 22} {58 + k * 10}) rotate({-8 + k * 3} 60 80)">'
                  f'<path d="{_notched(118, 150)}" fill="#1c1a33" stroke="#9d8cff" stroke-width="3"/>'
                  f'<path d="{_notched(96, 96, 6)}" transform="translate(11 12)" fill="#2a2550"/>'
                  f'<rect x="20" y="120" width="78" height="10" fill="#9d8cff" opacity=".5"/></g>')
    body_cards = ""
    for i, c in enumerate(cards):
        x = x0 + i * step
        y = 70 + (14 if i % 2 else 0)
        rot = rnd.uniform(-5, 5)
        fr = c["frame"]
        if c["img"]:
            art = (f'<image x="20" y="18" width="88" height="88" href="data:image/png;base64,{c["img"]}"/>')
        else:
            art = (f'<g transform="translate(28 24)">' +
                   _pixel_art(PIXEL_TROPHY, 6, {"Y": "#ffd166", "w": "#fff7d6", "o": "#d08b4a"}) + "</g>")
        tier = (f'<g transform="translate({CW - 34} -8)"><rect width="38" height="20" fill="{fr}"/>'
                f'<text x="19" y="14.5" class="mono" font-size="11" font-weight="800" fill="#0d0d12" text-anchor="middle">'
                f'{escape(c["tier"])}</text></g>') if c["tier"] else ""
        body_cards += f"""
  <g transform="translate({x:.1f} {y}) rotate({rot:.1f} {CW / 2} {CH / 2})">
    <animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 -4;0 0" dur="{3 + i * .3:.1f}s" repeatCount="indefinite"/>
    <path d="{_notched(CW, CH)}" transform="translate(5 6)" fill="#000" opacity=".55"/>
    <path d="{_notched(CW, CH)}" fill="#14121f" stroke="{fr}" stroke-width="4"/>
    <path d="{_notched(CW - 24, 100, 6)}" transform="translate(12 12)" fill="#0b0a12" stroke="{fr}" stroke-opacity=".35" stroke-width="2"/>
    {art}
    <rect x="10" y="{CH - 44}" width="{CW - 20}" height="34" fill="{fr}" opacity=".14"/>
    <text x="{CW / 2}" y="{CH - 29}" class="mono" font-size="{min(10.5, (104 / max(1, len(c["name"])) - .3) / .62):.1f}" font-weight="800" letter-spacing=".3" fill="#fff" text-anchor="middle">{escape(c["name"].upper())}</text>
    <text x="{CW / 2}" y="{CH - 15}" class="mono" font-size="9.5" fill="{fr}" text-anchor="middle">{escape(c["caption"])}</text>
  </g>"""
    body = f"""  <defs><clipPath id="tb"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <linearGradient id="tbbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111019"/><stop offset="1" stop-color="#07070b"/></linearGradient></defs>
  <g clip-path="url(#tb)">
    <rect width="{W}" height="{H}" fill="url(#tbbg)"/>
    {doodles}
    {stack}
    {body_cards}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{LINE}"/>"""
    return _svg(W, H, "GitHub trophies", body)


# ------------------------------------------------------------ stats card ---

def _exp_cdf(x):
    return 1 - 2 ** -x


def _log_cdf(x):
    return x / (1 + x)


def grade(commits, prs, issues, reviews, stars, followers):
    """Same scoring idea as github-readme-stats: weighted CDFs against medians."""
    parts = [(2, _exp_cdf(commits / 250)), (3, _exp_cdf(prs / 50)), (1, _exp_cdf(issues / 25)),
             (1, _exp_cdf(reviews / 2)), (4, _log_cdf(stars / 50)), (1, _log_cdf(followers / 10))]
    pct = (1 - sum(w * v for w, v in parts) / sum(w for w, _ in parts)) * 100
    for t, lvl in zip([1, 12.5, 25, 37.5, 50, 62.5, 75, 87.5, 100], ["S", "A+", "A", "A-", "B+", "B", "B-", "C+", "C"]):
        if pct <= t:
            return lvl, pct
    return "C", pct


ICONS = {  # 16px octicon-ish outlines
    "star": "M8 .8l2.2 4.6 5 .7-3.6 3.5.9 5L8 12.2 3.5 14.6l.9-5L.8 6.1l5-.7z",
    "commit": "M8 5a3 3 0 100 6 3 3 0 000-6zM0 8h5M11 8h5",
    "pr": "M4 3v10M12 6v7M4 3a1.6 1.6 0 110 .1M12 13a1.6 1.6 0 110 .1M4 13a1.6 1.6 0 110 .1M12 6c0-2-1-3-3-3H7",
    "issue": "M8 1a7 7 0 110 14A7 7 0 018 1zM8 7.4v.1",
    "repo": "M3 1h10v12H5a2 2 0 00-2 2zM3 13a2 2 0 012-2h8",
}


def stats_card_svg(name, s):
    W, H = 470, 200
    lvl, pct = grade(s["commits"], s["prs"], s["issues"], s["reviews"], s["stars"], s["followers"])
    rows = [("star", "Total Stars Earned", s["stars"]), ("commit", f"Total Commits ({s['year']})", s["commits"]),
            ("pr", "Total PRs (merged)", s["merged"]), ("issue", "Total Issues", s["issues"]),
            ("repo", "Contributed to (last year)", s["contributed_to"])]
    lines = ""
    for i, (ic, label, val) in enumerate(rows):
        y = 70 + i * 25
        lines += (f'<g transform="translate(25 {y - 12})"><path d="{ICONS[ic]}" fill="none" stroke="{INK}" '
                  f'stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/></g>'
                  f'<text x="50" y="{y}" font-size="14" font-weight="600" fill="{INK}">{label}:</text>'
                  f'<text x="265" y="{y}" font-size="14" font-weight="700" fill="{INK}">{val:,}</text>')
    r = 40
    circ = 2 * math.pi * r
    prog = max(.05, 1 - pct / 100)
    body = f"""  <defs><linearGradient id="gr" x1="0" y1="0" x2="1" y2="1">{_stops(SPECTRUM[:6])}</linearGradient></defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#000" stroke="{LINE}"/>
  <text x="25" y="35" font-size="18" font-weight="700" fill="{INK}">{escape(name)}'s GitHub Stats</text>
  {lines}
  <g transform="translate(390 112)">
    <circle r="{r}" fill="none" stroke="#21262d" stroke-width="6"/>
    <circle r="{r}" fill="none" stroke="url(#gr)" stroke-width="6" stroke-linecap="round" transform="rotate(-90)"
      stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}">
      <animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{circ * (1 - prog):.1f}" dur="1.4s" fill="freeze"/>
    </circle>
    <text y="9" font-size="26" font-weight="800" fill="{INK}" text-anchor="middle">{lvl}</text>
  </g>"""
    return _svg(W, H, f"{name}'s GitHub stats", body)


# ----------------------------------------------------------- streak card ---

def streak_ranges(days):
    """(current, current_start, current_end, longest, longest_start, longest_end)."""
    today = dt.date.today().isoformat()
    if days and days[-1]["date"] >= today and days[-1]["contributionCount"] == 0:
        days = days[:-1]
    cur, cur_s, cur_e = 0, "", ""
    for d in reversed(days):
        if not d["contributionCount"]:
            break
        cur += 1
        cur_s = d["date"]
        cur_e = cur_e or d["date"]
    best, best_s, best_e, run, run_s = 0, "", "", 0, ""
    for d in days:
        if d["contributionCount"]:
            run_s = run_s if run else d["date"]
            run += 1
            if run > best:
                best, best_s, best_e = run, run_s, d["date"]
        else:
            run = 0
    return cur, cur_s, cur_e, best, best_s, best_e


def _short_date(iso, year=False):
    if not iso:
        return ""
    d = dt.date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}" if year else f"{d:%b} {d.day}"


def streak_card_svg(lifetime, since, days):
    W, H = 380, 200
    cur, cs, ce, best, bs, be = streak_ranges(days)
    col = W / 3

    def block(i, big, label, sub, color=INK):
        cx = col * i + col / 2
        return (f'<text x="{cx}" y="92" font-size="28" font-weight="800" fill="{color}" text-anchor="middle">{big}</text>'
                f'<text x="{cx}" y="128" font-size="12.5" font-weight="600" fill="{INK}" text-anchor="middle">{label}</text>'
                f'<text x="{cx}" y="150" font-size="10.5" fill="{MUTED}" text-anchor="middle">{sub}</text>')
    cur_range = f"{_short_date(cs)} - {_short_date(ce)}" if cur else "start one today"
    body = f"""  <defs><linearGradient id="fl" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff3d6e"/><stop offset=".6" stop-color="#ff8a00"/><stop offset="1" stop-color="#ffd60a"/></linearGradient>
    <linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">{_stops(SPECTRUM[:6])}</linearGradient></defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#000" stroke="{LINE}"/>
  <path d="M{col} 40V160M{col * 2} 40V160" stroke="{LINE}"/>
  {block(0, f"{lifetime:,}", "Total Contributions", f"{_short_date(since, True)} - Present")}
  <circle cx="{col * 1.5}" cy="82" r="34" fill="none" stroke="url(#rg)" stroke-width="5"/>
  <path transform="translate({col * 1.5 - 9} 34)" d="M9 0C11 6 18 8 18 15A9 9 0 010 15C0 10 4 8 5 4 7 8 9 8 9 0Z" fill="url(#fl)" stroke="#000" stroke-width="3" paint-order="stroke"/>
  <text x="{col * 1.5}" y="92" font-size="28" font-weight="800" fill="{INK}" text-anchor="middle">{cur}</text>
  <text x="{col * 1.5}" y="140" font-size="12.5" font-weight="700" fill="#ff8a00" text-anchor="middle">Current Streak</text>
  <text x="{col * 1.5}" y="160" font-size="10.5" fill="{MUTED}" text-anchor="middle">{cur_range}</text>
  {block(2, best, "Longest Streak", f"{_short_date(bs)} - {_short_date(be)}" if best else "")}"""
    return _svg(W, H, "Contribution streaks", body)


# ------------------------------------------------------------ line graph ---

def graph_svg(name, days, n=31):
    W, H = 860, 300
    pts = days[-n:]
    L, R, T, B = 60, 24, 56, 54
    mx = max([d["contributionCount"] for d in pts] + [1])
    raw = mx / 4
    mag = 10 ** math.floor(math.log10(max(raw, 1)))
    step = next(m * mag for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if m * mag >= raw)
    top = step * 4
    sx = (W - L - R) / max(1, len(pts) - 1)
    sy = (H - T - B) / top
    xy = [(L + i * sx, H - B - d["contributionCount"] * sy) for i, d in enumerate(pts)]
    grid = ""
    for k in range(5):
        v = top * k / 4
        y = H - B - v * sy
        grid += (f'<path d="M{L} {y:.1f}H{W - R}" stroke="#21262d"/>'
                 f'<text x="{L - 10}" y="{y + 4:.1f}" font-size="11" fill="{MUTED}" text-anchor="end">{v:g}</text>')
    labels = "".join(f'<text x="{x:.1f}" y="{H - B + 20}" font-size="10.5" fill="{MUTED}" text-anchor="middle">'
                     f'{dt.date.fromisoformat(d["date"]).day}</text>' for (x, _), d in zip(xy, pts))
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in xy)
    area = f"{line} L{xy[-1][0]:.1f} {H - B} L{L} {H - B} Z"
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#000" stroke="#fff" stroke-width="2"/>' for x, y in xy)
    total = sum(d["contributionCount"] for d in pts)
    body = f"""  <defs>
    <linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7b5cff" stop-opacity=".45"/><stop offset="1" stop-color="#7b5cff" stop-opacity="0"/></linearGradient>
    <linearGradient id="gl" x1="0" y1="0" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">{_stops(SPECTRUM[:6])}</linearGradient>
  </defs>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="#000" stroke="{LINE}"/>
  <text x="{W / 2}" y="32" font-size="16" font-weight="700" fill="{INK}" text-anchor="middle">{escape(name)}'s Contribution Graph</text>
  <text x="{W - R}" y="32" font-size="11" fill="{MUTED}" text-anchor="end" class="mono">{total:,} in {len(pts)} days</text>
  {grid}
  <path d="{area}" fill="url(#ga)"/>
  <path d="{line}" fill="none" stroke="url(#gl)" stroke-width="2.4" stroke-linejoin="round" stroke-dasharray="3000" stroke-dashoffset="3000">
    <animate attributeName="stroke-dashoffset" from="3000" to="0" dur="2.2s" fill="freeze"/>
  </path>
  {dots}
  {labels}
  <text x="{W / 2}" y="{H - 10}" font-size="11" fill="{MUTED}" text-anchor="middle">Days</text>
  <text x="18" y="{H / 2}" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 18 {H / 2})">Contributions</text>"""
    return _svg(W, H, f"{name}'s contribution graph", body)
