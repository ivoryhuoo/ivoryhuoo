#!/usr/bin/env python3
"""Draws the README's Contribution City: a year of commits as a brick skyline, plus stats.

    GH_STATS_TOKEN=... python3 scripts/make_contributions.py

pulls the contribution calendar, repos and languages from the GitHub GraphQL API and
writes assets/contributions.svg. Options:

    --login NAME          whose contributions to draw (default: $GH_LOGIN, else ivoryhuoo)
    --dump-json FILE      also save the fetched data
    --from-json FILE      draw from saved data instead of calling the API (no token needed)
    --out FILE            where to write the SVG

One building per week for the last 52 weeks, its height the week's contribution count.
The style and pixel font come from make_banner.py, so it matches the banner above it.
Text is drawn as pixels (an SVG shown as an <img> can't load a web font); the small
captions use the system font, like the Ivory Line.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from make_banner import P, pixel_text, text_width

OUT = Path(__file__).resolve().parent.parent / "assets" / "contributions.svg"
API = "https://api.github.com/graphql"

# ---------------------------------------------------------------- layout
W, H = 1200, 544
WEEKS = 52
SLOT, BW = 22, 18                    # one week = 22 px: an 18 px building and a 4 px gap
X0 = (W - WEEKS * SLOT) // 2 + (SLOT - BW) // 2
GROUND, ROAD_TOP, ROAD_BOT, GROUND_END = 236, 248, 266, 280
MAX_H, STUB = 168, 4                 # tallest building; zero weeks still get a 4 px slab
LIT_FROM = 40                        # buildings at least this tall get lit windows
MONTH_Y = 290
STATS_Y, BOX_H, BOX_EDGE = 322, 100, 6
LANG_Y = 454
FONT_STACK = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

SKY, LIT = "#BFE0F5", "#FFE08A"
PALE, EDGE, LABEL, NUMBER = "#FFF0F6", "#E2609C", "#8A3A63", "#C9507F"
LANG_SHADES = ["#A3325F", "#E2609C", "#FFB3D4"]
OTHER = "#F3D9E5"
# the banner's building colours, cycled along the row: cream, grey, purple, brick, pink, teal, white, red
BUILDINGS = [P["white"], P["concrete"], P["arcadePurple"], P["terracotta"], P["blush"], P["roofTeal"], "#FFFFFF", P["red"]]
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


# ---------------------------------------------------------------- data
QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, after: $cursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { languages(first: 20, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
  }
}
"""


def graphql(token: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "contribution-city"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]


def fetch(login: str, token: str) -> dict:
    """Contribution days for the past year, public non-fork repo count, language sizes."""
    user = graphql(token, {"login": login, "cursor": None})
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [{"date": d["date"], "count": d["contributionCount"]}
            for w in cal["weeks"] for d in w["contributionDays"]]
    repos = user["repositories"]
    languages: dict[str, int] = {}
    while True:
        for node in repos["nodes"]:
            for e in node["languages"]["edges"]:
                languages[e["node"]["name"]] = languages.get(e["node"]["name"], 0) + e["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        repos = graphql(token, {"login": login, "cursor": repos["pageInfo"]["endCursor"]})["repositories"]
    return {"total": cal["totalContributions"], "days": days,
            "repos": user["repositories"]["totalCount"], "languages": languages}


# ---------------------------------------------------------------- stats
def weeks_of(days: list[dict]) -> list[tuple[date, int]]:
    """(Sunday the week starts on, contributions that week) for the last 52 weeks."""
    weeks: dict[date, int] = {}
    for d in days:
        day = date.fromisoformat(d["date"])
        start = day - timedelta(days=(day.weekday() + 1) % 7)
        weeks[start] = weeks.get(start, 0) + d["count"]
    return sorted(weeks.items())[-WEEKS:]


def longest_streak(days: list[dict]) -> int:
    best = run = 0
    prev = None
    for d in sorted(days, key=lambda d: d["date"]):
        day = date.fromisoformat(d["date"])
        if d["count"] > 0:
            run = run + 1 if prev is not None and day - prev == timedelta(days=1) and run else 1
            best = max(best, run)
        else:
            run = 0
        prev = day
    return best


def top_languages(sizes: dict[str, int], n: int = 3) -> list[tuple[str, float]]:
    """Top n languages by bytes of code, as percentages, plus Other for the rest."""
    total = sum(sizes.values())
    if not total:
        return []
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    out = [(name, 100 * size / total) for name, size in ranked[:n]]
    rest = sum(size for _, size in ranked[n:])
    if rest:
        out.append(("Other", 100 * rest / total))
    return out


# ---------------------------------------------------------------- drawing
def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cloud(x: int, y: int, scale: float) -> str:
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="#fff" opacity=".9">'
            '<rect x="0" y="12" width="96" height="16"/><rect x="16" y="0" width="40" height="14"/>'
            '<rect x="48" y="4" width="32" height="10"/></g>')


def building(i: int, count: int, height: int, antenna: bool) -> str:
    x, top = X0 + i * SLOT, GROUND - height
    colour = BUILDINGS[i % len(BUILDINGS)]
    out = [f'<rect x="{x}" y="{top}" width="{BW}" height="{height}" fill="{colour}"/>',
           f'<rect x="{x}" y="{top}" width="{BW}" height="{height}" fill="url(#bond)"/>']
    if height >= 10:  # studs on the roof
        for sx in (x + 2, x + 10):
            out.append(f'<rect x="{sx}" y="{top - 3}" width="6" height="3" fill="{colour}"/>'
                       f'<rect x="{sx}" y="{top - 3}" width="2" height="3" fill="#fff" opacity=".35"/>')
    if height >= LIT_FROM:  # rows of lit windows, two per row
        for wy in range(top + 8, GROUND - 10, 10):
            for wx in (x + 3, x + 11):
                out.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="{LIT}"/>')
    if antenna:
        out.append(f'<rect x="{x + 8}" y="{top - 15}" width="2" height="12" fill="{P["dark"]}"/>'
                   f'<rect x="{x + 7}" y="{top - 18}" width="4" height="3" fill="{P["beacon"]}"/>')
    return "".join(out)


def skyline(weeks: list[tuple[date, int]]) -> str:
    counts = [c for _, c in weeks]
    peak = max(counts, default=0)
    heights = [STUB if c == 0 or peak == 0 else max(10, round(c / peak * MAX_H)) for c in counts]
    # antennas on the (up to) three tallest buildings that are tall enough to carry one
    tallest = sorted((i for i, c in enumerate(counts) if c > 0 and heights[i] >= 60), key=lambda i: -counts[i])[:3]
    parts = [f'<rect width="{W}" height="{GROUND}" fill="{SKY}"/>',
             cloud(300, 38, 0.9), cloud(690, 70, 0.7), cloud(980, 34, 1.0),
             pixel_text("EACH BUILDING = ONE WEEK OF COMMITS", 24, 16, 2, P["dark"])]
    parts += [building(i, c, heights[i], i in tallest) for i, c in enumerate(counts)]
    # the banner's street: grass, road with a dashed line, darker grass
    parts.append(f'<rect x="0" y="{GROUND}" width="{W}" height="{ROAD_TOP - GROUND}" fill="{P["grass"]}"/>')
    parts += [f'<rect x="{sx}" y="{GROUND - 3}" width="6" height="3" fill="{P["grass"]}"/>'
              for sx in range(3, W, 12) if not any(X0 + i * SLOT - 6 < sx < X0 + i * SLOT + BW for i in range(len(counts)))]
    parts.append(f'<rect x="0" y="{ROAD_TOP}" width="{W}" height="{ROAD_BOT - ROAD_TOP}" fill="{P["path"]}"/>')
    parts += [f'<rect x="{x}" y="{(ROAD_TOP + ROAD_BOT) // 2 - 1}" width="24" height="3" fill="#fff" opacity=".7"/>'
              for x in range(10, W, 48)]
    parts.append(f'<rect x="0" y="{ROAD_BOT}" width="{W}" height="{GROUND_END - ROAD_BOT}" fill="{P["leaf"]}"/>')
    parts.append(f'<rect x="0" y="{ROAD_BOT}" width="{W}" height="{GROUND_END - ROAD_BOT}" fill="url(#studs)"/>')
    return "".join(parts)


def month_labels(weeks: list[tuple[date, int]]) -> str:
    """A label at each week where a new month starts, skipping one that would crowd the next."""
    marks, prev = [], None
    for i, (start, _) in enumerate(weeks):
        last_day = start + timedelta(days=6)
        if last_day.month != prev:
            marks.append((X0 + i * SLOT, MONTHS[last_day.month - 1]))
            prev = last_day.month
    if len(marks) > 1 and marks[1][0] - marks[0][0] < 66:  # a stub of a month at the start
        marks.pop(0)
    return f'<g class="muted">{"".join(pixel_text(m, x, MONTH_Y, 2, "#59636E") for x, m in marks)}</g>'


def stat_boxes(stats: list[tuple[str, str, str]]) -> str:
    gap = 16
    bw = (WEEKS * SLOT - 4 - 3 * gap) // 4
    x0 = X0
    out = []
    for k, (label, number, caption) in enumerate(stats):
        x = x0 + k * (bw + gap)
        out.append(f'<rect x="{x}" y="{STATS_Y}" width="{bw}" height="{BOX_H + BOX_EDGE}" rx="4" fill="{EDGE}"/>'
                   f'<rect x="{x}" y="{STATS_Y}" width="{bw}" height="{BOX_H}" rx="4" fill="{PALE}"/>')
        out.append(pixel_text(label, x + 16, STATS_Y + 14, 2, LABEL))
        out.append(pixel_text(number, x + 16, STATS_Y + 36, 5, NUMBER))
        out.append(f'<text class="cap" x="{x + 16}" y="{STATS_Y + 90}">{esc(caption)}</text>')
    return "".join(out)


def language_bar(langs: list[tuple[str, float]]) -> str:
    x, w, y, h, line = X0, WEEKS * SLOT - 4, LANG_Y + 24, 24, 3
    out = [f'<g class="title">{pixel_text("TOP LANGUAGES", x, LANG_Y, 2, LABEL)}</g>',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{P["ink"]}"/>']
    inner_x, inner_w = x + line, w - 2 * line
    if not langs:
        out.append(f'<rect x="{inner_x}" y="{y + line}" width="{inner_w}" height="{h - 2 * line}" fill="{OTHER}"/>')
        return "".join(out)
    colours = [OTHER if name == "Other" else LANG_SHADES[k] for k, (name, _) in enumerate(langs)]
    cx = inner_x
    for k, ((name, pct), colour) in enumerate(zip(langs, colours)):
        seg = inner_w - (cx - inner_x) if k == len(langs) - 1 else round(inner_w * pct / 100)
        out.append(f'<rect x="{cx}" y="{y + line}" width="{seg}" height="{h - 2 * line}" fill="{colour}"/>')
        cx += seg
        if k < len(langs) - 1:  # a thin dark seam between segments
            out.append(f'<rect x="{cx - 1}" y="{y + line}" width="2" height="{h - 2 * line}" fill="{P["ink"]}"/>')
    col = w // 4
    for k, ((name, pct), colour) in enumerate(zip(langs, colours)):
        lx, ly = x + k * col, y + h + 18
        out.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" rx="2" fill="{P["ink"]}"/>'
                   f'<rect x="{lx + 2}" y="{ly + 2}" width="10" height="10" fill="{colour}"/>'
                   f'<text class="legend" x="{lx + 22}" y="{ly + 12}">{esc(name)} <tspan class="pct">{pct:.1f}%</tspan></text>')
    return "".join(out)


def render(data: dict) -> str:
    weeks = weeks_of(data["days"])
    total, repos = data["total"], data["repos"]
    streak = longest_streak(data["days"])
    busiest = max((c for _, c in weeks), default=0)
    langs = top_languages(data["languages"])
    stats = [
        ("CONTRIBUTIONS", f"{total:,}", "past 12 months"),
        ("LONGEST STREAK", f"{streak:,}", "days in a row"),
        ("BUSIEST WEEK", f"{busiest:,}", "contributions"),
        ("REPOS BUILT", f"{repos:,}", "public, non-fork"),
    ]
    desc = (f"Contribution City: {total:,} contributions in the past 12 months, one building per week. "
            f"Longest streak {streak} days, busiest week {busiest} contributions, {repos} public repos. "
            + ("Top languages: " + ", ".join(f"{n} {p:.1f}%" for n, p in langs) + "." if langs else ""))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t">
<title id="t">{esc(desc)}</title>
<style>
text{{font-family:{FONT_STACK}}}
.cap{{font-size:14px;fill:#6E7781}}
.legend{{font-size:14px;font-weight:600;fill:#1F2328}}.pct{{font-weight:400;fill:#59636E}}
@media (prefers-color-scheme:dark){{.muted path{{fill:#9198A1}}.title path{{fill:#FFB3D4}}.legend{{fill:#F0F6FC}}.pct{{fill:#9198A1}}}}
</style>
<defs>
<pattern id="bond" width="24" height="12" patternUnits="userSpaceOnUse">
<path d="M0 .5H24M0 6.5H24M6.5 0V6M18.5 6V12" stroke="#000" stroke-opacity=".13" stroke-width="1" fill="none"/>
</pattern>
<pattern id="studs" width="12" height="9" patternUnits="userSpaceOnUse">
<rect x="3" y="3" width="6" height="3" fill="#000" opacity=".12"/><rect x="3" y="3" width="2" height="2" fill="#fff" opacity=".25"/>
</pattern>
</defs>
<g shape-rendering="crispEdges">{skyline(weeks)}{month_labels(weeks)}</g>
{stat_boxes(stats)}
{language_bar(langs)}
</svg>
'''


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--login", default=os.environ.get("GH_LOGIN", "ivoryhuoo"))
    ap.add_argument("--from-json")
    ap.add_argument("--dump-json")
    ap.add_argument("--out", default=str(OUT))
    args = ap.parse_args()
    if args.from_json:
        data = json.loads(Path(args.from_json).read_text(encoding="utf-8"))
    else:
        token = os.environ.get("GH_STATS_TOKEN")
        if not token:
            print("GH_STATS_TOKEN is not set (or use --from-json)", file=sys.stderr)
            return 1
        data = fetch(args.login, token)
    if args.dump_json:
        Path(args.dump_json).write_text(json.dumps(data, indent=1), encoding="utf-8")
    out = Path(args.out)
    new = render(data)
    if out.exists() and out.read_text(encoding="utf-8") == new:
        print(f"{out.name} already up to date")
    else:
        out.write_text(new, encoding="utf-8")
        print(f"wrote {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
