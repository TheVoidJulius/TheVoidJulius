"""Holo Card README generator.

Builds a holographic "collector card" profile README from your public GitHub data:
  assets/holo-card.svg   the hero card (avatar, languages, stats)
  assets/card-NN.svg     one foil card per featured repo (pinned repos first)
  README.md              ties it together, every card links to its repo

Standard library only. Needs a token for the GraphQL API:
  GITHUB_TOKEN=... python generate.py <username>
"""
import base64
import datetime as dt
import json
import os
import sys
import urllib.request
from html import escape
from pathlib import Path

from extras import (all_languages, badges_svg, day_stats, fetch_achievements, heatmap_svg,
                    languages_svg, stats_deck_svg)
from city import city_svg
import cosmic

T = {k: v.lstrip('#') for k, v in cosmic.THEME.items()}
from pixel_room import pixel_room_svg
from theme import FONT, MONO, foil_defs

USER = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GH_USER", "TheVoidJulius")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OUT = Path(__file__).resolve().parent
CARD_COUNT = 6

QUERY = """
query($login: String!) {
  user(login: $login) {
    login name bio location avatarUrl createdAt twitterUsername
    followers { totalCount }
    pullRequests { totalCount }
    mergedPRs: pullRequests(states: MERGED) { totalCount }
    repositoriesContributedTo(includeUserRepositories: true, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]) { totalCount }
    issues { totalCount }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes { ... on Repository { name } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name description url stargazerCount forkCount
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(url, data=None):
    headers = {"User-Agent": "holo-card-readme"}
    if TOKEN:
        headers["Authorization"] = f"bearer {TOKEN}"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def graphql():
    if not TOKEN:
        sys.exit("Set GITHUB_TOKEN (in Actions, the built-in token works).")
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    res = json.loads(fetch("https://api.github.com/graphql", body))
    if res.get("errors"):
        sys.exit(f"GraphQL error: {res['errors']}")
    return res["data"]["user"]


OSS_QUERY = """
query($q: String!) {
  search(query: $q, type: ISSUE, first: 100) {
    nodes { ... on PullRequest { repository { nameWithOwner name stargazerCount owner { login } } } }
  }
}
"""
# Orgs to lead the open-source section with, and how to spell their names.
OSS_FIRST = ["microsoft", "NVIDIA", "Azure", "dotnet", "cloudflare", "dapr"]
OSS_NAMES = {"microsoft": "Microsoft", "NVIDIA": "NVIDIA", "Azure": "Azure", "dotnet": ".NET",
             "cloudflare": "Cloudflare", "dapr": "Dapr"}
OSS_MIN_STARS = 100   # skip small personal repos
OSS_MAX = 12


def open_source():
    """Repos outside my account where I have merged pull requests, big orgs first."""
    body = json.dumps({"query": OSS_QUERY, "variables": {
        "q": f"author:{USER} is:pr is:merged -user:{USER}"}}).encode()
    res = json.loads(fetch("https://api.github.com/graphql", body))
    repos = {}
    for n in (res.get("data") or {}).get("search", {}).get("nodes", []):
        r = n.get("repository")
        if r and r["stargazerCount"] >= OSS_MIN_STARS:
            repos[r["nameWithOwner"]] = r
    rank = {o.lower(): i for i, o in enumerate(OSS_FIRST)}
    return sorted(repos.values(), key=lambda r: (rank.get(r["owner"]["login"].lower(), len(rank)),
                                                 -r["stargazerCount"]))[:OSS_MAX]


def _oss_label(r):
    """Big orgs get their name over the repo; everyone else just the repo name."""
    owner = r["owner"]["login"]
    if owner in OSS_NAMES:
        return f"<b>{escape(OSS_NAMES[owner])}</b><br/>{escape(r['name'])}"
    return f"<b>{escape(r['name'])}</b>"


def oss_html(repos, login):
    cells = [
        f'<td align="center" width="16%"><a href="https://github.com/{r["nameWithOwner"]}/pulls?q=is%3Apr+is%3Amerged+author%3A{login}">'
        f'<img src="https://github.com/{r["owner"]["login"]}.png?size=96" width="46" alt="{escape(r["owner"]["login"])}"/>'
        f'<br/><sub>{_oss_label(r)}</sub></a></td>'
        for r in repos]
    rows = ["<tr>\n" + "\n".join(cells[i:i + 6]) + "\n</tr>" for i in range(0, len(cells), 6)]
    return "<table>\n" + "\n".join(rows) + "\n</table>"


HISTORY_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def all_days(weeks, created_at):
    """The default calendar only covers the last year, which caps streaks at
    ~365 days. Walk back a year at a time to the account's creation date."""
    days = [d for w in weeks for d in w["contributionDays"]]
    start = dt.date.fromisoformat(created_at[:10])
    first = dt.date.fromisoformat(days[0]["date"]) if days else dt.date.today()
    while first > start:
        frm = max(start, first - dt.timedelta(days=364))
        body = json.dumps({"query": HISTORY_QUERY, "variables": {
            "login": USER, "from": f"{frm}T00:00:00Z",
            "to": f"{first - dt.timedelta(days=1)}T23:59:59Z"}}).encode()
        res = json.loads(fetch("https://api.github.com/graphql", body))
        if res.get("errors"):
            break
        weeks_ = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        older = [d for w in weeks_ for d in w["contributionDays"] if d["date"] < str(first)]
        if not older:
            break
        days = older + days
        first = dt.date.fromisoformat(older[0]["date"])
    return days


def streaks(days):
    today = dt.date.today().isoformat()
    # Today's empty square doesn't break the streak yet.
    if days and days[-1]["date"] >= today and days[-1]["contributionCount"] == 0:
        days = days[:-1]
    current = 0
    for d in reversed(days):
        if d["contributionCount"] == 0:
            break
        current += 1
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    return current, longest


def top_languages(repos, n=3):
    sizes, colors = {}, {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            sizes[name] = sizes.get(name, 0) + e["size"]
            colors[name] = e["node"]["color"] or "#8b949e"
    total = sum(sizes.values()) or 1
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])[:n]
    return [(name, colors[name], size / total * 100) for name, size in ranked]


def short(n):
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def clip(text, n):
    text = " ".join((text or "").split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def wrap(text, width, lines):
    words, out, line = (text or "").split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
            if len(out) == lines:
                break
        else:
            line = f"{line} {w}".strip()
    if len(out) < lines and line:
        out.append(line)
    if len(out) == lines and len(" ".join(out)) < len(" ".join(words)):
        out[-1] = clip(out[-1] + " …", width)
    return out


def pretty(name):
    """'Foo-Bar---Minor-Project' -> 'Foo Bar · Minor Project' (display only)."""
    name = name.strip("-_")
    parts = [p.replace("-", " ").replace("_", " ").strip() for p in name.split("---")]
    return " · ".join(p for p in parts if p)


def rarity(stars):
    if stars >= 50:
        return "LEGENDARY", "#ffd166"
    if stars >= 15:
        return "EPIC", "#c77dff"
    if stars >= 3:
        return "RARE", "#4cc9f0"
    return "COMMON", "#9aa4b2"




def hero_svg(u, avatar_b64, langs, stats, stars, n_repos):
    W, H = 860, 440
    name = escape(clip(u["name"] or u["login"], 22))
    login = escape(u["login"].lower())
    bio = wrap(u["bio"] or "", 46, 2)
    since = u["createdAt"][:4]
    year = dt.date.today().year
    tag = rarity(stars)[0]

    lang_rows = ""
    for i, (lname, color, pct) in enumerate(langs):
        y = 340 + i * 22
        lang_rows += f"""
      <rect x="44" y="{y - 9}" width="10" height="10" rx="2" fill="{color}"/>
      <text x="62" y="{y}" class="mono" font-size="12" fill="#d7dde8">{escape(lname)}</text>
      <text x="290" y="{y}" class="mono" font-size="11" fill="#8b95a7" text-anchor="end">{pct:.0f}%</text>"""

    tiles = [("STARS", stars), ("FOLLOWERS", u["followers"]["totalCount"]),
             ("CONTRIBUTIONS", stats["total"]), ("DAY STREAK", stats["current"])]
    tile_svg = ""
    for i, (label, value) in enumerate(tiles):
        x = 380 + (i % 2) * 222
        y = 168 + 22 * len(bio) + 30 + (i // 2) * 92
        tile_svg += f"""
    <g transform="translate({x} {y})">
      <rect width="206" height="78" rx="12" fill="#151c2b" stroke="#25304a"/>
      <text x="18" y="42" class="mono" font-size="28" font-weight="700" fill="url(#foilH)">{short(value) if value >= 10000 else f"{value:,}"}</text>
      <text x="18" y="62" class="mono" font-size="10" letter-spacing="2" fill="#8b95a7">{label}</text>
    </g>"""

    bio_svg = "".join(
        f'<text x="380" y="{168 + i * 22}" font-size="15" fill="#aab4c5">{escape(line)}</text>'
        for i, line in enumerate(bio))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name} holo card">
  <title>{name} · Collector's Edition</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <defs>{foil_defs("H", W, H)}
    <clipPath id="avatarClip"><rect x="40" y="70" width="260" height="210" rx="10"/></clipPath>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
  </defs>

  <rect width="{W}" height="{H}" rx="22" fill="url(#bgH)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="#1f2940"/>

  <!-- the collector card -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="5s" repeatCount="indefinite"/>
    <rect x="26" y="24" width="288" height="392" rx="18" fill="url(#foilH)" opacity=".55" filter="url(#glow)"/>
    <rect x="26" y="24" width="288" height="392" rx="18" fill="#0e1422" stroke="url(#foilH)" stroke-width="4"/>
    <text x="44" y="56" font-size="17" font-weight="700" fill="#f4f7fb">{name}</text>
    <text x="296" y="56" class="mono" font-size="11" fill="#ffd166" text-anchor="end">★ {short(stars)}</text>
    <image x="40" y="70" width="260" height="210" preserveAspectRatio="xMidYMid slice"
      href="data:image/png;base64,{avatar_b64}" clip-path="url(#avatarClip)"/>
    <rect x="40" y="70" width="260" height="210" rx="10" fill="url(#foilH)" opacity=".12"/>
    <rect x="40" y="70" width="260" height="210" rx="10" fill="none" stroke="url(#foilH)" stroke-width="1.5"/>
    <text x="44" y="306" class="mono" font-size="10" letter-spacing="1.5" fill="#8b95a7">{tag} · {n_repos} REPOS · SINCE {since}</text>
    <line x1="44" y1="318" x2="296" y2="318" stroke="#25304a"/>{lang_rows}
    <rect x="26" y="24" width="288" height="392" rx="18" fill="url(#shineH)"/>
  </g>

  <!-- right side -->
  <text x="380" y="72" class="mono" font-size="11" letter-spacing="3" fill="url(#foilH)">COLLECTOR'S EDITION · {year}</text>
  <text x="378" y="124" font-size="42" font-weight="800" fill="#f4f7fb">@{login}</text>
  {bio_svg}
  {tile_svg}
  <text x="{W - 30}" y="{H - 16}" class="mono" font-size="9" fill="#4a5568" text-anchor="end">refreshed {dt.date.today().isoformat()}</text>
</svg>
"""


def repo_svg(i, r):
    W, H = 420, 170
    uid = f"R{i}"
    tier, tier_color = rarity(r["stargazerCount"])
    lang = r["primaryLanguage"] or {"name": "—", "color": "#8b949e"}
    desc = wrap(r["description"] or "A project in progress.", 54, 2)
    desc_svg = "".join(
        f'<text x="24" y="{86 + j * 19}" font-size="13" fill="#aab4c5">{escape(line)}</text>'
        for j, line in enumerate(desc))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(r['name'])}">
  <title>{escape(r['name'])}</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <defs>{foil_defs(uid, W, H)}</defs>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#bg{uid})" stroke="url(#foil{uid})" stroke-width="2.5"/>
  <text x="24" y="34" class="mono" font-size="10" letter-spacing="2.5" fill="url(#foil{uid})">CARD {i:02d}</text>
  <text x="{W - 24}" y="34" class="mono" font-size="10" letter-spacing="2" fill="{tier_color}" text-anchor="end">{tier}</text>
  <text x="24" y="60" font-size="18" font-weight="700" fill="#f4f7fb">{escape(clip(pretty(r['name']), 36))}</text>
  {desc_svg}
  <line x1="24" y1="132" x2="{W - 24}" y2="132" stroke="#25304a"/>
  <text x="24" y="152" class="mono" font-size="12" fill="#ffd166">★ {r['stargazerCount']}</text>
  <text x="76" y="152" class="mono" font-size="12" fill="#8b95a7">⑂ {r['forkCount']}</text>
  <circle cx="134" cy="148" r="5" fill="{lang['color'] or '#8b949e'}"/>
  <text x="145" y="152" class="mono" font-size="12" fill="#d7dde8">{escape(lang['name'])}</text>
  <rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="16" fill="url(#shine{uid})"/>
</svg>
"""


RANKS = ["C", "B", "A", "AA", "AAA", "S", "SS", "SSS"]
# Minimum value for each rank, C → SSS.
TROPHIES = [
    ("Stars", "stars earned", [1, 10, 30, 50, 100, 200, 500, 1000]),
    ("Commits", "commits this year", [1, 50, 100, 200, 500, 1000, 2000, 4000]),
    ("Contributions", "in the last year", [1, 100, 300, 600, 1000, 2000, 4000, 8000]),
    ("Streak", "longest day streak", [3, 7, 14, 30, 60, 100, 200, 365]),
    ("Repositories", "public repos", [1, 5, 10, 20, 30, 50, 80, 120]),
    ("Followers", "followers", [1, 5, 10, 25, 50, 100, 200, 500]),
    ("Pull Requests", "pull requests", [1, 5, 10, 25, 50, 100, 200, 500]),
    ("Experience", "days on GitHub", [30, 90, 180, 365, 730, 1095, 1825, 3650]),
]


def rank_of(value, mins):
    """Returns (rank or None, progress 0-1 toward the next rank)."""
    idx = -1
    for i, m in enumerate(mins):
        if value >= m:
            idx = i
    if idx == len(mins) - 1:
        return RANKS[idx], 1.0
    lo = mins[idx] if idx >= 0 else 0
    hi = mins[idx + 1]
    return (RANKS[idx] if idx >= 0 else None), max(0.0, min(1.0, (value - lo) / (hi - lo)))


def trophy_svg(values):
    W, H, PAD, GAP, TW, TH = 860, 394, 20, 12, 196, 150
    tiles = ""
    for i, (title, unit, mins) in enumerate(TROPHIES):
        value = values[title]
        rank, prog = rank_of(value, mins)
        x = PAD + (i % 4) * (TW + GAP)
        y = 64 + (i // 4) * (TH + GAP)
        if rank is None:
            fill, rank_txt = "#3a4357", "—"
        elif rank in ("S", "SS", "SSS"):
            fill, rank_txt = "url(#foilT)", rank
        elif rank.startswith("A"):
            fill, rank_txt = "#ffd166", rank
        elif rank == "B":
            fill, rank_txt = "#c9d1dc", rank
        else:
            fill, rank_txt = "#d08b4a", rank
        glow = f'<circle cx="98" cy="46" r="30" fill="{fill}" opacity=".18"/>' if rank else ""
        tiles += f"""
  <g transform="translate({x} {y})">
    <rect width="{TW}" height="{TH}" rx="14" fill="#121a29" stroke="#25304a"/>
    {glow}
    <g transform="translate(72 18) scale(1.08)" fill="{fill}">
      <path d="M8 0H40V14C40 26 32 32 24 32C16 32 8 26 8 14Z"/>
      <path d="M8 4H2V10C2 16 6 19 10 19" fill="none" stroke="{fill}" stroke-width="3"/>
      <path d="M40 4H46V10C46 16 42 19 38 19" fill="none" stroke="{fill}" stroke-width="3"/>
      <rect x="21" y="31" width="6" height="9"/>
      <rect x="13" y="40" width="22" height="6" rx="2"/>
    </g>
    <text x="{TW - 14}" y="26" class="mono" font-size="15" font-weight="800" fill="{fill}" text-anchor="end">{rank_txt}</text>
    <text x="{TW / 2}" y="96" font-size="14" font-weight="700" fill="#f4f7fb" text-anchor="middle">{title}</text>
    <text x="{TW / 2}" y="116" class="mono" font-size="11" fill="#8b95a7" text-anchor="middle">{value:,} {unit}</text>
    <rect x="18" y="130" width="{TW - 36}" height="4" rx="2" fill="#25304a"/>
    <rect x="18" y="130" width="{(TW - 36) * prog:.1f}" height="4" rx="2" fill="url(#foilT)"/>
  </g>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Trophy case">
  <title>Trophy Case</title>
  <style>
    text {{ font-family: {FONT}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <defs>{foil_defs("T", W, H)}</defs>
  <rect width="{W}" height="{H}" rx="22" fill="url(#bgT)"/>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="url(#foilT)" stroke-width="2"/>
  <text x="{PAD + 4}" y="40" class="mono" font-size="12" letter-spacing="3" fill="url(#foilT)">TROPHY CASE</text>
  <text x="{W - PAD - 4}" y="40" class="mono" font-size="10" letter-spacing="1.5" fill="#6b7689" text-anchor="end">C · B · A · AA · AAA · S · SS · SSS</text>
  {tiles}
  <rect width="{W}" height="{H}" rx="22" fill="url(#shineT)"/>
</svg>
"""


# The widget URLs never change, so GitHub's image proxy (camo) keeps serving an old copy
# for hours. A version that changes every run gives each refresh a new URL to fetch.
BUST = f"v={dt.datetime.now(dt.timezone.utc):%Y%m%d%H%M}"
CARD = (f"bg_color={T['ink']}&title_color={T['paper']}&text_color={T['ash']}&icon_color={T['red']}"
        f"&ring_color={T['ember']}&hide_border=true&{BUST}")
STREAK = (f"background={T['ink']}&ring={T['ember']}&fire={T['red']}&currStreakNum={T['paper']}"
          f"&sideNums={T['paper']}&currStreakLabel={T['ember']}&sideLabels={T['ash']}&dates={T['skin']}"
          f"&stroke={T['charcoal']}&hide_border=true&{BUST}")
GRAPH = (f"bg_color={T['ink']}&color={T['ash']}&title_color={T['paper']}&line={T['red']}&point={T['paper']}"
         f"&area=true&area_color={T['ember']}&hide_border=true&{BUST}")
TECH = [  # (label, shields logo slug)
    ("Rust", "rust"), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("Python", "python"),
    ("C++", "cplusplus"), ("HTML5", "html5"), ("CSS3", "css"), ("React", "react"), ("Next.js", "nextdotjs"),
    ("Node.js", "nodedotjs"), ("Tailwind CSS", "tailwindcss"), ("Three.js", "threedotjs"), ("Blender", "blender"),
    ("Supabase", "supabase"), ("MongoDB", "mongodb"), ("Vercel", "vercel"), ("Debian", "debian"),
    ("Git", "git"), ("GitHub Actions", "githubactions"),
]
SPOTIFY_UID = "313xzg26rhoevwmpoo7ni2zfeevq"
SPOTIFY = (f"https://spotify-github-profile.kittinanx.com/api/view?uid={SPOTIFY_UID}&cover_image=true&theme=default"
           f"&show_offline=true&background_color={T['ink']}&bar_color={T['ember']}&bar_color_cover=false"
           f"&interchange=false&profanity=false&hide_remaster=true&{BUST}")
LINKS = [  # (label, logo, url)
    ("Portfolio", "vercel", "https://pushkarpanwar.vercel.app/"),
    ("LinkedIn", "linkedin", "https://www.linkedin.com/in/pushkar-panwar-1b7690381"),
    ("X", "x", "https://x.com/Pushkar3lg"),
    ("LeetCode", "leetcode", "https://leetcode.com/u/pushkar02panwar/"),
    ("Instagram", "instagram", "https://www.instagram.com/fwpushkar"),
]


def _badge(label, logo, height=None):
    from urllib.parse import quote
    text = quote(label.upper().replace("-", "--").replace("_", "__"))
    h = f' height="{height}"' if height else ""
    return (f'<img src="https://img.shields.io/badge/{text}-{T["ink"]}?style=for-the-badge&logo={logo}'
            f'&logoColor={T["paper"]}&labelColor={T["ink"]}" alt="{escape(label)}"{h}/>')


def write_cosmic(u, assets):
    name = u["name"] or u["login"]
    (assets / "cosmic-banner.svg").write_text(cosmic.banner_svg(name, u["login"]), encoding="utf-8")
    (assets / "cosmic-planet.svg").write_text(cosmic.planet_svg(), encoding="utf-8")
    (assets / "cosmic-divider.svg").write_text(cosmic.divider_svg(), encoding="utf-8")


def readme(u, achievements, oss):
    login = u["login"]
    first = (u["name"] or login).split()[0]
    big = []
    for r in oss:
        o = r["owner"]["login"]
        if o in OSS_NAMES and OSS_NAMES[o] not in big:
            big.append(OSS_NAMES[o])
    orgs = (", ".join(f"**{b}**" for b in big[:-1]) + f" and **{big[-1]}**") if len(big) > 1 else "".join(f"**{b}**" for b in big)
    oss_line = (f"<br/>🔀 Merged contributions to {orgs}, plus more open-source projects" if big
                else "<br/>🔀 Contributing to open-source projects across GitHub")
    links = "\n".join(f'  <a href="{url}">{_badge(label, logo)}</a>' for label, logo, url in LINKS)
    tech = "\n".join(f"  {_badge(label, logo, 22)}" for label, logo in TECH)
    badge_names = ", ".join(f"<b>{escape(a['name'])}</b>{' ' + a['tier'] if a.get('tier') else ''}"
                            for a in (achievements or [])[:4])
    badge_line = f"<br/>🏅 {badge_names}" if badge_names else ""
    return f"""<div align="center">

<img src="assets/cosmic-banner.svg" width="100%" alt="{escape(u['name'] or login)}: banner"/>

<br/>

{links}

<br/><br/>

<table>
<tr>
<td colspan="2" align="center">

### Hey there! I'm {escape(first)} 👋

</td>
</tr>
<tr>
<td width="68%" valign="middle">

**CS Undergrad &amp; Open-Source Contributor** · New Delhi, India 🇮🇳

I build things end to end and ship them in the open: an OS you can boot from a USB stick,
a one-click video downloader, a friendlier Codeforces editor and a 3D stadium seat picker.
My bio says it all: **rust is future** 🦀, while TypeScript and Python carry today's work.

🚀 Building [**halo-os**](https://github.com/{login}/halo-os), [**yoinkit**](https://github.com/{login}/yoinkit) and [**crust**](https://github.com/{login}/crust)
{oss_line}{badge_line}
<br/>🧩 Solving problems on [LeetCode](https://leetcode.com/u/pushkar02panwar/)

</td>
<td width="32%" align="center" valign="middle">
<img src="assets/cosmic-planet.svg" width="220" alt="Saturn"/>
</td>
</tr>
</table>

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

### 🌍 Open Source

{oss_html(oss, login) if oss else ""}

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

### 🛰️ Technologies

{tech}

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

### 🏆 GitHub Trophies

<a href="https://holopin.io/@thevoidjulius"><img src="https://holopin.me/thevoidjulius?{BUST}" width="100%" alt="@thevoidjulius's Holopin board: a link to the full Holopin profile"/></a>

<a href="https://github.com/ryo-ma/github-profile-trophy"><img src="https://github-trophies.vercel.app/?username={login}&theme=alduin&no-frame=true&no-bg=true&margin-w=6&column=7&{BUST}" alt="GitHub trophies"/></a>

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

### 📊 Statistics

<img src="https://github-readme-stats.shion.dev/api?username={login}&{CARD}&include_all_commits=true&count_private=true&show_icons=true" height="180" alt="{escape(first)}'s GitHub stats"/>
<img src="https://github-readme-stats.shion.dev/api/top-langs/?username={login}&{CARD}&layout=compact" height="180" alt="Top languages"/>

<img src="https://streak-stats.demolab.com/?user={login}&{STREAK}" alt="GitHub streak"/>

<img src="https://activity-graph.vercel.app/graph?username={login}&{GRAPH}" width="100%" alt="{escape(first)}'s contribution graph"/>

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

### 🎧 Now Playing

<a href="https://open.spotify.com/user/{SPOTIFY_UID}"><img src="{SPOTIFY}" alt="What I'm listening to on Spotify right now"/></a>

<img src="https://komarev.com/ghpvc/?username={login}&style=for-the-badge&color={T['red']}&label=PROFILE+VIEWS" alt="Profile views"/>

<details>
<summary><b>🌌 More from the void</b></summary>
<br/>
<img src="assets/pixel-room.svg" width="100%" alt="Pixel art: coding with a cat, coffee and a cyber city outside; reacts to the time and today's activity"/>
<img src="assets/commit-city.svg" width="100%" alt="Commit City: one tower per day of contributions this year"/>
<img src="assets/heatmap.svg" width="100%" alt="Contribution heatmap"/>
</details>

<img src="assets/cosmic-divider.svg" width="100%" alt=""/>

<sub><a href="https://github.com/{login}">@{login}</a></sub>

</div>
"""


def main():
    u = graphql()
    repos = u["repositories"]["nodes"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = all_days(cal["weeks"], u["createdAt"])
    current, longest = streaks(days)
    year_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    stats = {"total": cal["totalContributions"], "current": current, "longest": longest}
    stars = sum(r["stargazerCount"] for r in repos)

    pinned = [p["name"] for p in u["pinnedItems"]["nodes"] if p]
    by_name = {r["name"]: r for r in repos}
    featured = [by_name[n] for n in pinned if n in by_name]
    rest = sorted((r for r in repos if r["name"] not in pinned and r["name"].lower() != USER.lower()),
                  key=lambda r: (-r["stargazerCount"], -r["forkCount"]))
    featured = (featured + rest)[:CARD_COUNT]

    avatar = base64.b64encode(fetch(u["avatarUrl"] + "&s=420")).decode()

    assets = OUT / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "holo-card.svg").write_text(
        hero_svg(u, avatar, top_languages(repos), stats, stars, u["repositories"]["totalCount"]),
        encoding="utf-8")
    age = (dt.date.today() - dt.date.fromisoformat(u["createdAt"][:10])).days
    trophy_values = {
        "Stars": stars,
        "Commits": u["contributionsCollection"]["totalCommitContributions"],
        "Contributions": stats["total"],
        "Streak": longest,
        "Repositories": u["repositories"]["totalCount"],
        "Followers": u["followers"]["totalCount"],
        "Pull Requests": u["pullRequests"]["totalCount"],
        "Experience": age,
    }
    ist = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)
    by_date = {d["date"]: d["contributionCount"] for d in days}
    today = by_date.get(ist.date().isoformat(), year_days[-1]["contributionCount"] if year_days else 0)
    (assets / "pixel-room.svg").write_text(cosmic.recolor(pixel_room_svg(ist.hour, today)), encoding="utf-8")
    (assets / "commit-city.svg").write_text(cosmic.recolor(city_svg(days, ist.date().isoformat())), encoding="utf-8")

    deck = day_stats(days, year_days)
    deck.update({
        "merged": u["mergedPRs"]["totalCount"],
        "reviews": u["contributionsCollection"]["totalPullRequestReviewContributions"],
        "issues": u["issues"]["totalCount"],
        "contributed_to": u["repositoriesContributedTo"]["totalCount"],
        "since": u["createdAt"][:4],
    })
    (assets / "stats-deck.svg").write_text(stats_deck_svg(deck), encoding="utf-8")
    (assets / "heatmap.svg").write_text(cosmic.recolor(heatmap_svg(cal["weeks"], stats["total"], current)), encoding="utf-8")
    langs, n_langs = all_languages(repos)
    (assets / "languages.svg").write_text(languages_svg(langs, n_langs), encoding="utf-8")
    achievements = None
    try:
        achievements = fetch_achievements(u["login"])
        (assets / "badges.svg").write_text(badges_svg(achievements), encoding="utf-8")
    except Exception as e:  # keep the last good shelf if GitHub's page changes
        print(f"badges skipped: {e}")
    write_cosmic(u, assets)
    (assets / "trophies.svg").write_text(trophy_svg(trophy_values), encoding="utf-8")
    cards = list(enumerate(featured, 1))
    for n, r in cards:
        (assets / f"card-{n:02d}.svg").write_text(repo_svg(n, r), encoding="utf-8")
    try:
        oss = open_source()
    except Exception as e:  # a search hiccup shouldn't blank the section: keep the last README
        print(f"open-source search skipped: {e}")
    else:
        (OUT / "README.md").write_text(readme(u, achievements, oss), encoding="utf-8")
    print(f"{u['login']}: {stars} stars, {stats['total']} contributions, "
          f"streak {current} (best {longest}), {len(cards)} repo cards")


if __name__ == "__main__":
    main()
