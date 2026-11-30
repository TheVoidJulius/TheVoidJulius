"""Extra holo cards: stats deck, contribution heatmap, language donut and
the GitHub achievements shelf."""
import base64
import datetime as dt
import math
import re
import urllib.request
from html import escape, unescape

from theme import FONT, MONO, foil_defs

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _open(w, h, uid, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
  <title>{label}</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <defs>{foil_defs(uid, w, h)}</defs>
  <rect width="{w}" height="{h}" rx="22" fill="url(#bg{uid})"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="none" stroke="url(#foil{uid})" stroke-width="2"/>
"""


def _close(w, h, uid):
    return f'  <rect width="{w}" height="{h}" rx="22" fill="url(#shine{uid})"/>\n</svg>\n'


def _header(uid, title, right, w, pad=24):
    out = (f'  <text x="{pad}" y="38" class="mono" font-size="12" letter-spacing="3" '
           f'fill="url(#foil{uid})">{title}</text>\n')
    if right:
        out += (f'  <text x="{w - pad}" y="38" class="mono" font-size="10" letter-spacing="1" '
                f'fill="#6b7689" text-anchor="end">{escape(right)}</text>\n')
    return out


# ------------------------------------------------------------------ stats deck
def day_stats(all_days, year_days):
    best = max(all_days, key=lambda d: d["contributionCount"], default=None)
    sums, counts = [0] * 7, [0] * 7
    for d in year_days:
        wd = dt.date.fromisoformat(d["date"]).weekday()
        sums[wd] += d["contributionCount"]
        counts[wd] += 1
    avgs = [s / c if c else 0 for s, c in zip(sums, counts)]
    busiest = max(range(7), key=lambda i: avgs[i])
    year_total = sum(d["contributionCount"] for d in year_days)
    return {
        "best_count": best["contributionCount"] if best else 0,
        "best_date": best["date"] if best else "",
        "busiest_day": WEEKDAYS[busiest],
        "busiest_avg": avgs[busiest],
        "avg": year_total / max(1, len(year_days)),
        "lifetime": sum(d["contributionCount"] for d in all_days),
        "weekday_avgs": avgs,
    }


def _date_label(iso):
    return dt.date.fromisoformat(iso).strftime("%b %d, %Y").replace(" 0", " ") if iso else ""


def stats_deck_svg(s):
    W, H, uid = 860, 256, "S"
    tiles = [
        ("PRS MERGED", f"{s['merged']:,}", "all time"),
        ("CODE REVIEWS", f"{s['reviews']:,}", "in the last year"),
        ("ISSUES OPENED", f"{s['issues']:,}", "all time"),
        ("CONTRIBUTED TO", f"{s['contributed_to']:,}", "repositories"),
        ("BEST DAY", f"{s['best_count']:,}", _date_label(s["best_date"])),
        ("BUSIEST DAY", s["busiest_day"][:3].upper(), f"avg {s['busiest_avg']:.1f} a day"),
        ("DAILY AVERAGE", f"{s['avg']:.1f}", "contributions, last year"),
        ("LIFETIME", f"{s['lifetime']:,}", f"contributions since {s['since']}"),
    ]
    out = _open(W, H, uid, "Stats deck") + _header(uid, "STATS DECK", "live from GitHub", W)
    for i, (label, value, sub) in enumerate(tiles):
        x = 20 + (i % 4) * 208
        y = 56 + (i // 4) * 96
        out += f"""  <g transform="translate({x} {y})">
    <rect width="196" height="84" rx="12" fill="#121a29" stroke="#25304a"/>
    <text x="16" y="24" class="mono" font-size="9.5" letter-spacing="1.8" fill="#8b95a7">{label}</text>
    <text x="16" y="54" class="mono" font-size="25" font-weight="700" fill="url(#foil{uid})">{escape(value)}</text>
    <text x="16" y="72" font-size="10.5" fill="#6b7689">{escape(sub)}</text>
  </g>
"""
    return out + _close(W, H, uid)


# ------------------------------------------------------------------ heatmap
def heatmap_svg(weeks, total, current):
    W, uid, C, G, X0, Y0 = 860, "M", 12, 3, 48, 66
    H = Y0 + 7 * (C + G) + 40
    days = [d for w in weeks for d in w["contributionDays"]]
    nonzero = sorted(d["contributionCount"] for d in days if d["contributionCount"])

    def q(p):
        return nonzero[min(len(nonzero) - 1, int(p * len(nonzero)))] if nonzero else 1

    th = [q(.25), q(.5), q(.75)]
    colors = ["#172033", "#0f5060", "#14899a", "#22c3d6", "#3ef0ff"]

    def level(c):
        if c == 0:
            return 0
        return 1 if c <= th[0] else 2 if c <= th[1] else 3 if c <= th[2] else 4

    best = max(days, key=lambda d: d["contributionCount"], default=None)
    today = days[-1]["date"] if days else ""
    out = _open(W, H, uid, "Contribution heatmap")
    out += _header(uid, "HEATMAP", f"{total:,} contributions in the last year", W)
    for label, row in (("Mon", 1), ("Wed", 3), ("Fri", 5)):
        out += (f'  <text x="{X0 - 8}" y="{Y0 + row * (C + G) + 10}" class="mono" font-size="9" '
                f'fill="#6b7689" text-anchor="end">{label}</text>\n')
    labels, last_month = [], None
    for wi, w in enumerate(weeks):
        first = dt.date.fromisoformat(w["contributionDays"][0]["date"])
        if first.month != last_month:
            labels.append((wi, first.strftime("%b")))
            last_month = first.month
    for k, (wi, name) in enumerate(labels):
        nxt = labels[k + 1][0] if k + 1 < len(labels) else len(weeks)
        if nxt - wi >= 3:  # skip a month that would collide with the next label
            out += (f'  <text x="{X0 + wi * (C + G)}" y="{Y0 - 8}" class="mono" font-size="9" '
                    f'fill="#6b7689">{name}</text>\n')
    for wi, w in enumerate(weeks):
        x = X0 + wi * (C + G)
        # each column breathes a little later than the last: a slow wave
        out += (f'  <g><animate attributeName="opacity" values="1;.55;1" dur="5s" '
                f'begin="{wi * .08:.2f}s" repeatCount="indefinite"/>\n')
        for d in w["contributionDays"]:
            row = (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7  # Sunday first
            y = Y0 + row * (C + G)
            fill = colors[level(d["contributionCount"])]
            tip = f'<title>{d["contributionCount"]} on {d["date"]}</title>'
            out += f'    <rect x="{x}" y="{y}" width="{C}" height="{C}" rx="3" fill="{fill}">{tip}</rect>\n'
        out += "  </g>\n"
    # mark best day (pink, pulsing) and today (outline)
    if best:
        bx, by = _cell_xy(weeks, best["date"], X0, Y0, C, G)
        out += (f'  <rect x="{bx}" y="{by}" width="{C}" height="{C}" rx="3" fill="#ff4fd8">'
                f'<animate attributeName="opacity" values="1;.4;1" dur="1.6s" repeatCount="indefinite"/></rect>\n')
    if today:
        tx, ty = _cell_xy(weeks, today, X0, Y0, C, G)
        out += (f'  <rect x="{tx - 1.5}" y="{ty - 1.5}" width="{C + 3}" height="{C + 3}" rx="4" fill="none" '
                f'stroke="#ffd166" stroke-width="1.5"/>\n')
    fy = Y0 + 7 * (C + G) + 22
    best_txt = f"best day {best['contributionCount']:,} on {_date_label(best['date'])}" if best else ""
    out += (f'  <rect x="{X0}" y="{fy - 9}" width="10" height="10" rx="2" fill="#ff4fd8"/>'
            f'<text x="{X0 + 16}" y="{fy}" class="mono" font-size="10" fill="#aab4c5">{best_txt}</text>\n'
            f'  <rect x="{X0 + 300}" y="{fy - 9}" width="10" height="10" rx="2" fill="none" stroke="#ffd166" stroke-width="1.5"/>'
            f'<text x="{X0 + 316}" y="{fy}" class="mono" font-size="10" fill="#aab4c5">today · streak {current:,} days</text>\n')
    lx = W - 40 - 5 * 15
    out += f'  <text x="{lx - 8}" y="{fy}" class="mono" font-size="10" fill="#6b7689" text-anchor="end">less</text>\n'
    for i, c in enumerate(colors):
        out += f'  <rect x="{lx + i * 15}" y="{fy - 9}" width="11" height="11" rx="2" fill="{c}"/>\n'
    out += f'  <text x="{lx + 5 * 15 + 4}" y="{fy}" class="mono" font-size="10" fill="#6b7689">more</text>\n'
    return out + _close(W, H, uid)


def _cell_xy(weeks, date, X0, Y0, C, G):
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            if d["date"] == date:
                row = (dt.date.fromisoformat(date).weekday() + 1) % 7
                return X0 + wi * (C + G), Y0 + row * (C + G)
    return -100, -100


# ------------------------------------------------------------------ languages
def all_languages(repos, n=7):
    sizes, colors = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            sizes[name] = sizes.get(name, 0) + e["size"]
            colors[name] = e["node"]["color"] or "#8b949e"
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    out = [(name, colors[name], size / total * 100) for name, size in ranked[:n]]
    rest = sum(size for _, size in ranked[n:])
    if rest:
        out.append(("Other", "#4a5568", rest / total * 100))
    return out, len(sizes)


def languages_svg(langs, count):
    W, H, uid = 420, 260, "D"
    cx, cy, r, sw = 112, 146, 66, 24
    L = 2 * math.pi * r
    out = _open(W, H, uid, "Languages") + _header(uid, "LANGUAGES", "by code size", W)
    out += f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#172033" stroke-width="{sw}"/>\n'
    offset = 0.0
    for i, (name, color, pct) in enumerate(langs):
        seg = max(0.0, L * pct / 100 - 2)
        out += (f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" '
                f'stroke-dasharray="{seg:.1f} {L - seg:.1f}" stroke-dashoffset="{-offset:.1f}" '
                f'transform="rotate(-90 {cx} {cy})">'
                f'<animate attributeName="stroke-dasharray" values="0 {L:.1f};{seg:.1f} {L - seg:.1f}" '
                f'dur="1.4s" fill="freeze"/></circle>\n')
        offset += L * pct / 100
    out += (f'  <circle cx="{cx}" cy="{cy}" r="{r + sw / 2 + 4}" fill="none" stroke="url(#foil{uid})" '
            f'stroke-width="1" opacity=".6"/>\n'
            f'  <text x="{cx}" y="{cy + 4}" class="mono" font-size="30" font-weight="700" fill="url(#foil{uid})" '
            f'text-anchor="middle">{count}</text>\n'
            f'  <text x="{cx}" y="{cy + 22}" class="mono" font-size="9" letter-spacing="2" fill="#8b95a7" '
            f'text-anchor="middle">LANGUAGES</text>\n')
    for i, (name, color, pct) in enumerate(langs):
        y = 72 + i * 22
        out += (f'  <rect x="218" y="{y - 9}" width="10" height="10" rx="2" fill="{color}"/>'
                f'<text x="236" y="{y}" class="mono" font-size="11.5" fill="#d7dde8">{escape(name)}</text>'
                f'<text x="{W - 24}" y="{y}" class="mono" font-size="11" fill="#8b95a7" text-anchor="end">{pct:.1f}%</text>\n')
    return out + _close(W, H, uid)


# ------------------------------------------------------------------ achievements
def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (holo-card-readme)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


ACH_RE = re.compile(
    r'<a href="[^"]*achievement=([\w-]+)[^"]*"[^>]*>\s*<img src="([^"]+)"[^>]*?alt="Achievement: ([^"]+)"[^>]*>'
    r'(?:\s*<span[^>]*achievement-tier-label--(\w+)[^>]*>\s*(x\d+)\s*</span>)?')


def fetch_achievements(login):
    """GitHub has no API for achievements, so read the public achievements tab."""
    html = _get(f"https://github.com/{login}?tab=achievements").decode("utf-8", "replace")
    seen, out = set(), []
    for slug, img, name, tier_class, tier in ACH_RE.findall(html):
        if slug in seen:
            continue
        seen.add(slug)
        out.append({"name": unescape(name), "tier": tier, "tier_class": tier_class,
                    "img": base64.b64encode(_get(unescape(img))).decode()})
    return out


def badges_svg(achievements):
    W, H, uid = 420, 260, "B"
    tier_colors = {"bronze": "#d08b4a", "silver": "#c9d1dc", "gold": "#ffd166"}
    out = _open(W, H, uid, "GitHub achievements")
    out += _header(uid, "BADGES", f"{len(achievements)} achievements", W)
    rows = [achievements[i:i + 4] for i in range(0, min(len(achievements), 8), 4)]
    for ri, row in enumerate(rows):
        top = 54 + ri * 100
        span = 96 * len(row)
        x0 = (W - span) / 2
        out += (f'  <rect x="28" y="{top + 64}" width="{W - 56}" height="3" rx="1.5" fill="url(#foil{uid})" '
                f'opacity=".7"/>\n')
        for i, a in enumerate(row):
            cx = x0 + 48 + i * 96
            n = ri * 4 + i
            out += (f'  <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -3;0 0" '
                    f'dur="3s" begin="{n * .4:.1f}s" repeatCount="indefinite"/>\n'
                    f'    <circle cx="{cx}" cy="{top + 30}" r="30" fill="url(#foil{uid})" opacity=".14"/>\n'
                    f'    <image x="{cx - 28}" y="{top + 2}" width="56" height="56" '
                    f'href="data:image/png;base64,{a["img"]}"/>\n')
            if a["tier"]:
                c = tier_colors.get(a["tier_class"], "#c9d1dc")
                out += (f'    <rect x="{cx + 10}" y="{top + 42}" width="24" height="15" rx="7.5" fill="{c}"/>'
                        f'<text x="{cx + 22}" y="{top + 53}" class="mono" font-size="10" font-weight="700" '
                        f'fill="#10131c" text-anchor="middle">{a["tier"]}</text>\n')
            out += "  </g>\n"
            out += (f'  <text x="{cx}" y="{top + 84}" font-size="10.5" fill="#d7dde8" text-anchor="middle">'
                    f'{escape(a["name"])}</text>\n')
    if not achievements:
        out += '  <text x="210" y="140" font-size="12" fill="#6b7689" text-anchor="middle">no achievements yet</text>\n'
    return out + _close(W, H, uid)
