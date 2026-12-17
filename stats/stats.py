"""Counts release downloads across the owner's public repos and draws the README's stats card.

    GH_TOKEN=... py -I -X utf8 stats/stats.py

GitHub only reports running totals, so each run records the per-repo totals in stats/history.json when they differ
from the last snapshot; the "+N" trend line comes from that history. The curve under it counts each release's
downloads on the day the release was published, so it reaches back before the history and is labeled as such.
Writes assets/stats-dark.svg and assets/stats-light.svg. Standard library only, so the workflow needs no installs.
"""
import datetime, json, os, urllib.request
from xml.sax.saxutils import escape

OWNER = "iExpulsion"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "stats", "history.json")
TOP = 6
H = 304
TREND_DAYS = 30
CURVE_POINTS = 135
NAMES = {
    "SynastriaLauncher": "Synastria Launcher",
    "SynastriaCompanion": "Synastria Companion",
    "SynastriaBuildSuite": "Synastria Build Suite",
    "RotationAssist": "Rotation Assist",
    "RotationAssist-Synastria": "Rotation Assist + Synastria",
    "InstanceGPS-Synastria": "InstanceGPS + Synastria",
    "QuestGPS-Synastria": "QuestGPS + Synastria",
}
THEMES = {
    "dark": {"bg": ("#121212", "#1e1e1e"), "grid": "#ffffff", "ink": "#f1f1f1", "muted": "#a3a3a3",
             "faint": "#6b6b6b", "gold": "#ffc400", "gold_text": "#ffc400", "track": "#ffffff"},
    "light": {"bg": ("#fbfaf6", "#f3f0e6"), "grid": "#000000", "ink": "#202124", "muted": "#5f6368",
              "faint": "#9aa0a6", "gold": "#ffc400", "gold_text": "#9a7200", "track": "#000000"},
}
ERENSHOR = "Expulsion.Erenshor."
SANS = "Segoe UI, Helvetica, Arial, sans-serif"
MONO = "Consolas, Menlo, monospace"


def api(path):
    """Every page of a GitHub REST list endpoint."""
    items, url = [], f"https://api.github.com{path}{'&' if '?' in path else '?'}per_page=100"
    while url:
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if token:
            req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req) as resp:
            items += json.load(resp)
            links = resp.headers.get("Link", "")
        url = next((part.split(";")[0].strip("<> ") for part in links.split(",") if 'rel="next"' in part), None)
    return items


def collect():
    """Per-repo download totals and latest published release, for repos whose releases have files."""
    repos = {}
    for repo in api(f"/users/{OWNER}/repos?type=owner"):
        if not repo["fork"] and not repo["private"]:
            releases = [r for r in api(f"/repos/{OWNER}/{repo['name']}/releases") if not r["draft"]]
            total = sum(a["download_count"] for r in releases for a in r["assets"])
            stable = [r for r in releases if not r["prerelease"]] or releases
            latest = max(stable, key=lambda r: r["published_at"], default=None)
            if total:
                repos[repo["name"]] = {
                    "downloads": total,
                    "tag": latest["tag_name"] if latest else None,
                    "date": latest["published_at"][:10] if latest else None,
                    "by_release": [(r["published_at"][:10], sum(a["download_count"] for a in r["assets"])) for r in releases],
                }
    return repos


def record(history, today, totals):
    """Adds today's totals when they differ from the last snapshot; returns whether anything was added."""
    last = history[max(history)] if history else None
    changed = totals != last
    if changed:
        history[today] = totals
    return changed


def total_on(history, day):
    """The total downloads as of the end of day, from the newest snapshot on or before it."""
    days = [d for d in history if d <= day]
    return sum(history[max(days)].values()) if days else None


def release_curve(repos, today):
    """Cumulative downloads with each release's files counted on the day it was published, from the first release
    to today, sampled down to at most CURVE_POINTS points. Returns the points and the first release date."""
    per_day = {}
    for r in repos.values():
        for day, count in r["by_release"]:
            per_day[day] = per_day.get(day, 0) + count
    first = datetime.date.fromisoformat(min(per_day))
    days = [first + datetime.timedelta(days=i) for i in range((today - first).days + 1)]
    running, points = 0, []
    for day in days:
        running += per_day.get(day.isoformat(), 0)
        points.append(running)
    step = max(1, len(points) // CURVE_POINTS)
    return points[::step] + ([points[-1]] if (len(points) - 1) % step else []), first


def short_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"


def trend_line(history, today):
    """Downloads gained over the last TREND_DAYS days, or since the first snapshot when the history is shorter."""
    text = ""
    first = min(history, default=None)
    if first and first < today.isoformat():
        start = max(datetime.date.fromisoformat(first), today - datetime.timedelta(days=TREND_DAYS))
        days = (today - start).days
        gained = total_on(history, today.isoformat()) - total_on(history, start.isoformat())
        text = f"+{gained:,} in the last {days} day{'s' if days > 1 else ''}"
    return text


def sparkline(values, x, y, w, h, color):
    svg = ""
    if len(values) >= 2:
        lo, hi = min(values), max(values)
        rng = (hi - lo) or 1
        pts = [(x + w * i / (len(values) - 1), y + h - h * (v - lo) / rng) for i, v in enumerate(values)]
        line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        area = f"{x},{y + h} {line} {x + w},{y + h}"
        svg = (f'<polygon points="{area}" fill="{color}" fill-opacity="0.12"/>'
               f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
    return svg


def card(theme, repos, history, today):
    t = THEMES[theme]
    total = sum(r["downloads"] for r in repos.values())
    top = sorted(repos.items(), key=lambda kv: -kv[1]["downloads"])[:TOP]
    peak = top[0][1]["downloads"] if top else 1
    rows = []
    for i, (name, r) in enumerate(top):
        y = 56 + i * 38
        width = max(4, 210 * r["downloads"] / peak)
        game = ["Erenshor"] if name.startswith(ERENSHOR) else []
        release = "  ·  ".join(game + ([r["tag"], short_date(r["date"])] if r["tag"] else []))
        label = NAMES.get(name, name.removeprefix(ERENSHOR))
        rows.append(
            f'<text x="380" y="{y}" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["ink"]}">{escape(label)}</text>'
            f'<text x="380" y="{y + 16}" font-family="{MONO}" font-size="11" fill="{t["faint"]}">{escape(release)}</text>'
            f'<rect x="580" y="{y - 11}" width="210" height="10" rx="5" fill="{t["track"]}" fill-opacity="0.07"/>'
            f'<rect x="580" y="{y - 11}" width="{width:.1f}" height="10" rx="5" fill="{t["gold"]}"/>'
            f'<text x="852" y="{y}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{t["ink"]}">{r["downloads"]:,}</text>')
    curve, first = release_curve(repos, today)
    spark = sparkline(curve, 48, 178, 270, 56, t["gold"])
    curve_note = f"by release date, {first:%b} {first.year} to today"
    bg0, bg1 = t["bg"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{H}" viewBox="0 0 900 {H}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{bg0}"/>
      <stop offset="1" stop-color="{bg1}"/>
    </linearGradient>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0H0V24" fill="none" stroke="{t["grid"]}" stroke-opacity="0.04"/>
    </pattern>
    <clipPath id="frame">
      <rect width="900" height="{H}" rx="16"/>
    </clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="900" height="{H}" fill="url(#bg)"/>
    <rect width="900" height="{H}" fill="url(#grid)"/>
  </g>
  <rect x="48" y="44" width="6" height="96" rx="3" fill="{t["gold"]}"/>
  <text x="70" y="62" font-family="{MONO}" font-size="13" fill="{t["gold_text"]}">RELEASE DOWNLOADS</text>
  <text x="68" y="118" font-family="{SANS}" font-size="56" font-weight="700" fill="{t["ink"]}">{total:,}</text>
  <text x="70" y="140" font-family="{SANS}" font-size="15" fill="{t["muted"]}">across {len(repos)} projects</text>
  <text x="48" y="166" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["gold_text"]}">{escape(trend_line(history, today))}</text>
  {spark}
  <text x="48" y="254" font-family="{MONO}" font-size="11" fill="{t["faint"]}">{curve_note}</text>
  <line x1="340" y1="40" x2="340" y2="{H - 42}" stroke="{t["track"]}" stroke-opacity="0.08" stroke-width="2"/>
  {"".join(rows)}
  <text x="852" y="{H - 18}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["faint"]}">files downloaded from GitHub releases</text>
</svg>
"""


if __name__ == "__main__":
    today = datetime.datetime.now(datetime.timezone.utc).date()
    repos = collect()
    history = json.load(open(HISTORY, encoding="utf-8")) if os.path.exists(HISTORY) else {}
    totals = {name: r["downloads"] for name, r in sorted(repos.items())}
    if record(history, today.isoformat(), totals):
        with open(HISTORY, "w", encoding="utf-8", newline="\n") as f:
            json.dump(history, f, indent=1, sort_keys=True)
            f.write("\n")
    for theme in THEMES:
        with open(os.path.join(ROOT, "assets", f"stats-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(card(theme, repos, history, today))
    print(f"{sum(r['downloads'] for r in repos.values()):,} downloads across {len(repos)} repos")
