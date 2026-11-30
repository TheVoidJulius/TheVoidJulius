"""Holo Commit City: this year's contributions as an isometric skyline.
One tower per day; every active day gets a big tower (log-scaled so one
huge day doesn't flatten the rest). Rises on load, beacons on the tallest."""
import datetime as dt
import math
from html import escape

from theme import FONT, MONO, foil_defs

W, H, UID = 860, 650, "C"
COLS = 20                               # days per street; the year is a 20 x 19 block
S, F = 18, .8                           # iso step, footprint fill
E1 = (S * math.cos(math.pi / 6), S / 2)     # along a street -> down-right
E2 = (S * math.cos(math.pi / 6), -S / 2)    # next street    -> up-right
O = (22, 424)                           # left corner of the block
MIN_H, MAX_H = 70, 240                  # every active day is a big tower

# (top, right face, left face) per intensity, foil palette
TONES = [
    ("#3ef0ff", "#1aa9bd", "#0f6a7a"),
    ("#4cc9f0", "#2d8db3", "#1b5675"),
    ("#c77dff", "#8f52c4", "#5a3284"),
    ("#ff4fd8", "#c2349f", "#7d1f67"),
]


def _pt(x, y):
    return f"{x:.1f},{y:.1f}"


def _tower(bx, by, h, tone, delay, total_dur):
    top, right, left = tone
    e1 = (E1[0] * F, E1[1] * F)
    e2 = (E2[0] * F, E2[1] * F)
    A = (0, 0)
    B = (e1[0], e1[1])
    C = (e1[0] + e2[0], e1[1] + e2[1])
    D = (e2[0], e2[1])

    def up(p):
        return (p[0], p[1] - h)

    faces = (
        f'<polygon points="{_pt(*A)} {_pt(*B)} {_pt(*up(B))} {_pt(*up(A))}" fill="{left}"/>'
        f'<polygon points="{_pt(*B)} {_pt(*C)} {_pt(*up(C))} {_pt(*up(B))}" fill="{right}"/>'
        f'<polygon points="{_pt(*up(A))} {_pt(*up(B))} {_pt(*up(C))} {_pt(*up(D))}" fill="{top}"/>'
    )
    if h > 20:  # window columns on both faces
        for (p, q), col in (((A, B), "#bff8ff"), ((B, C), "#ffffff")):
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            faces += (f'<line x1="{mx:.1f}" y1="{my - 4:.1f}" x2="{mx:.1f}" y2="{my - h + 5:.1f}" '
                      f'stroke="{col}" stroke-width="1.6" stroke-dasharray="2 3" opacity=".55"/>')
    t = delay / total_dur
    rise = (f'<animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1" '
            f'keyTimes="0;{t:.3f};1" dur="{total_dur}s" fill="freeze" calcMode="spline" '
            f'keySplines="0 0 1 1;.2 .8 .3 1"/>')
    return f'<g transform="translate({bx:.1f} {by:.1f})"><g>{rise}{faces}</g></g>'


def city_svg(days, today_iso):
    year = dt.date.fromisoformat(today_iso).year
    jan1 = dt.date(year, 1, 1)
    n_days = (dt.date(year + 1, 1, 1) - jan1).days
    rows = math.ceil(n_days / COLS)
    by_date = {d["date"]: d["contributionCount"] for d in days}
    cells, future = [], []
    for i in range(n_days):
        date = (jan1 + dt.timedelta(days=i)).isoformat()
        spot = (i % COLS, i // COLS)
        if date > today_iso:
            future.append(spot)
        else:
            cells.append((spot[0], spot[1], by_date.get(date, 0), date))
    peak = max(c[2] for c in cells) or 1
    total = sum(c[2] for c in cells)
    active = sum(1 for c in cells if c[2])
    best = max(cells, key=lambda c: c[2])
    ranked = sorted(c[2] for c in cells if c[2])
    quartiles = [ranked[int(len(ranked) * q)] for q in (.4, .7, .92)] if ranked else [1, 1, 1]

    def base(w, row):
        return (O[0] + w * E1[0] + row * E2[0], O[1] + w * E1[1] + row * E2[1])

    def height(c):
        return 3 if c == 0 else MIN_H + (MAX_H - MIN_H) * math.log1p(c) / math.log1p(peak)

    # ground slab under the whole year
    g0 = base(-0.6, -0.6)
    g1 = base(COLS + .4, -0.6)
    g2 = base(COLS + .4, rows + .4)
    g3 = base(-0.6, rows + .4)
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Commit City {year}">
  <title>Commit City · {year}</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <defs>{foil_defs(UID, W, H)}
    <radialGradient id="haze" cx=".35" cy=".45" r=".6">
      <stop offset="0" stop-color="#3ef0ff" stop-opacity=".10"/>
      <stop offset=".5" stop-color="#c77dff" stop-opacity=".06"/>
      <stop offset="1" stop-color="#000" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="{W}" height="{H}" rx="22" fill="url(#bg{UID})"/>
  <rect width="{W}" height="{H}" rx="22" fill="url(#haze)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="url(#foil{UID})" stroke-width="2"/>
  <polygon points="{_pt(*g0)} {_pt(*g1)} {_pt(g1[0], g1[1] + 8)} {_pt(g0[0], g0[1] + 8)}" fill="#0b101b"/>
  <polygon points="{_pt(*g1)} {_pt(*g2)} {_pt(g2[0], g2[1] + 8)} {_pt(g1[0], g1[1] + 8)}" fill="#0e1422"/>
  <polygon points="{_pt(*g0)} {_pt(*g1)} {_pt(*g2)} {_pt(*g3)}" fill="#121a29" stroke="url(#foil{UID})" stroke-width="1.2"/>
"""]
    # faint street grid
    for w in range(0, COLS + 1, 5):
        a, b = base(w - .1, -.6), base(w - .1, rows + .4)
        out.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#25304a" stroke-width=".8"/>\n')
    for r_ in range(0, rows + 1, 5):
        a, b = base(-.6, r_ - .1), base(COLS + .4, r_ - .1)
        out.append(f'  <line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#25304a" stroke-width=".8"/>\n')
    for w, row in future:  # empty lots for the rest of the year
        bx, by = base(w, row)
        out.append(f'  <polygon points="{_pt(bx, by)} {_pt(bx + E1[0] * F, by + E1[1] * F)} '
                   f'{_pt(bx + (E1[0] + E2[0]) * F, by + (E1[1] + E2[1]) * F)} '
                   f'{_pt(bx + E2[0] * F, by + E2[1] * F)}" fill="none" stroke="#2a3550" stroke-dasharray="2 2"/>\n')

    # painter's order: back (smaller screen y) first
    total_dur = 3.2
    tallest = sorted(cells, key=lambda c: -c[2])[:5]
    beacons = []
    for w, row, c, date in sorted(cells, key=lambda c: (c[0] - c[1], c[0])):
        bx, by = base(w, row)
        h = height(c)
        if c == 0:
            out.append(f'  <polygon points="{_pt(bx, by)} {_pt(bx + E1[0] * F, by + E1[1] * F)} '
                       f'{_pt(bx + (E1[0] + E2[0]) * F, by + (E1[1] + E2[1]) * F)} '
                       f'{_pt(bx + E2[0] * F, by + E2[1] * F)}" fill="#1a2438"/>\n')
            continue
        level = sum(c > t for t in quartiles)  # colour by rank among active days
        delay = 1.8 * (w + row) / (COLS + rows)
        out.append("  " + _tower(bx, by, h, TONES[level], delay, total_dur)
                   + f"<title>{c:,} on {date}</title>\n")
        if (w, row, c, date) in tallest:
            tx = bx + (E1[0] + E2[0]) * F / 2
            beacons.append((tx, by - h - 3))
        if date == today_iso:
            tx = bx + (E1[0] + E2[0]) * F / 2
            out.append(f'  <circle cx="{tx:.1f}" cy="{by - h:.1f}" r="5" fill="none" stroke="#ffd166" stroke-width="1.5">'
                       f'<animate attributeName="r" values="4;9;4" dur="2s" repeatCount="indefinite"/>'
                       f'<animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></circle>\n')
    for i, (x, y) in enumerate(beacons):
        out.append(f'  <line x1="{x:.1f}" y1="{y + 3:.1f}" x2="{x:.1f}" y2="{y - 8:.1f}" stroke="#d7dde8" stroke-width="1"/>'
                   f'<circle cx="{x:.1f}" cy="{y - 9:.1f}" r="2.2" fill="#ff3b6b">'
                   f'<animate attributeName="opacity" values="1;.15;1" dur="1.4s" begin="{i * .3:.1f}s" repeatCount="indefinite"/></circle>\n')

    # HUD
    best_label = dt.date.fromisoformat(best[3]).strftime("%b %d").replace(" 0", " ")
    hud = [("CONTRIBUTIONS", f"{total:,}"), ("ACTIVE DAYS", f"{active}"),
           ("TALLEST TOWER", f"{best[2]:,}")]
    out.append(f"""  <text x="{W - 28}" y="44" class="mono" font-size="12" letter-spacing="3" fill="url(#foil{UID})" text-anchor="end">COMMIT CITY · {year}</text>
  <text x="{W - 28}" y="76" font-size="24" font-weight="800" fill="#f4f7fb" text-anchor="end">The city I built this year</text>
  <text x="{W - 28}" y="96" class="mono" font-size="10" fill="#6b7689" text-anchor="end">one tower per day · dashed lots = days to come</text>
""")
    for i, (label, value) in enumerate(hud):
        y = 122 + i * 46
        out.append(f'  <g transform="translate({W - 228} {y})"><rect width="200" height="38" rx="10" fill="#121a29" stroke="#25304a"/>'
                   f'<text x="14" y="24" class="mono" font-size="9" letter-spacing="1.6" fill="#8b95a7">{label}</text>'
                   f'<text x="186" y="26" class="mono" font-size="17" font-weight="700" fill="url(#foil{UID})" text-anchor="end">{escape(value)}</text></g>\n')
    out.append(f'  <text x="{W - 28}" y="276" class="mono" font-size="9.5" fill="#6b7689" text-anchor="end">'
               f'tallest on {best_label} · gold ring = today</text>\n')
    out.append(f'  <rect width="{W}" height="{H}" rx="22" fill="url(#shine{UID})"/>\n</svg>\n')
    return "".join(out)
