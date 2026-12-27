"""Builds assets/stats.svg from your real GitHub data. Run by GitHub Actions."""
import datetime as dt, json, os, urllib.request
from collections import defaultdict
from glass import ACCENT, INK, MUTE, SOFT, pane, save, svg, text

QUERY = """query($login:String!){user(login:$login){
 followers{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{languages(first:10){edges{size node{name}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""

def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]

def summarise(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    longest = run = 0
    months, weekdays = defaultdict(int), defaultdict(int)
    for d in days:
        n, date = d["contributionCount"], dt.date.fromisoformat(d["date"])
        run = run + 1 if n else 0
        longest = max(longest, run)
        months[(date.year, date.month)] += n
        weekdays[date.weekday()] += n
    total = cal["totalContributions"]
    month = dt.date(*max(months, key=months.get), 1).strftime("%B") if total else "-"
    day = "Mon Tue Wed Thu Fri Sat Sun".split()[max(weekdays, key=weekdays.get)] if total else "-"
    return [("Contributions", total), ("Longest streak", f"{longest} days"), ("Best month", month),
            ("Best day", day), ("Public repos", user["repositories"]["totalCount"]),
            ("Followers", user["followers"]["totalCount"])]

def render_graph(user):
    """Contribution calendar as a glass card."""
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
    greens = ["#0e4429", "#006d32", "#26a641", "#39d353"]
    content = text(32, 42, f"{cal['totalContributions']} contributions in the last year", 20, weight=700)
    last_month, last_x = None, -100
    for col, week in enumerate(weeks):
        x = 48 + col * 15.3
        first = dt.date.fromisoformat(week["contributionDays"][0]["date"])
        if first.month != last_month and x - last_x > 32 and col < len(weeks) - 2:
            if last_month is not None or first.day <= 14:
                content += text(f"{x:.1f}", 76, first.strftime("%b"), 12, "#c7d2fe")
                last_x = x
        last_month = first.month
        for day in week["contributionDays"]:
            n = day["contributionCount"]
            row = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            colour = f'fill="{greens[min(3, (n * 4 - 1) // peak)]}"' if n else 'fill="#8b949e" fill-opacity=".18"'
            content += f'<rect x="{x:.1f}" y="{86 + row * 15.3:.1f}" width="12" height="12" rx="3" {colour}/>'
    return canvas(900, 212, [(8, 8, 884, 196, 24)], content, f"{cal['totalContributions']} contributions in the last year")

def languages(user):
    """Share of code per language across public, non-fork repos."""
    sizes = defaultdict(int)
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] += edge["size"]
    total = sum(sizes.values()) or 1
    return [(n, v / total) for n, v in sorted(sizes.items(), key=lambda kv: -kv[1])[:4]]

def calendar(user):
    return user["contributionsCollection"]["contributionCalendar"]

def render_year(user):
    """Year in review: headline numbers over a month-by-month bar chart."""
    s = dict(summarise(user))
    months = defaultdict(int)
    for week in calendar(user)["weeks"]:
        for day in week["contributionDays"]:
            months[day["date"][:7]] += day["contributionCount"]
    recent = sorted(months.items())[-12:]
    peak = max((n for _, n in recent), default=0) or 1
    body = pane(6, 6, 888, 348, 32) + text(36, 48, "MY YEAR IN CODE", 14, ACCENT, 700, 'letter-spacing="4"')
    heads = [("Contributions", s["Contributions"]), ("Longest streak", s["Longest streak"]),
             ("Best day", s["Best day"]), ("Public repos", s["Public repos"])]
    for i, (name, value) in enumerate(heads):
        x = 36 + i * 214
        body += text(x, 108, value, 46, weight=800) + text(x, 134, name, 14, MUTE)
    for i, (month, n) in enumerate(recent):
        x, h = 40 + i * 69, max(6, 140 * n / peak)
        best = n == peak and n > 0
        body += (f'<rect class="bar" style="animation-delay:{i * .08:.2f}s" x="{x}" y="{310 - h:.1f}" width="50" height="{h:.1f}" rx="6" '
                 f'fill="{ACCENT if best else MUTE}" fill-opacity="{1 if best else .35}"/>')
        label = dt.date.fromisoformat(month + "-01").strftime("%b")
        body += text(x + 25, 334, label, 12, INK if best else MUTE, 700 if best else 400, 'text-anchor="middle"')
    css = (".bar{transform-box:fill-box;transform-origin:bottom;animation:grow 1s cubic-bezier(.2,.8,.2,1) both}"
           "@keyframes grow{from{transform:scaleY(0)}}")
    return svg(900, 360, body, f"Contributions: {s['Contributions']}, longest streak: {s['Longest streak']}, best month: {s['Best month']}", css)

def render_languages(user):
    top = languages(user)
    body = pane(6, 6, 888, 128, 28) + text(36, 46, "Languages in my public repos", 18, weight=700)
    x = 36.0
    for i, (name, share) in enumerate(top):
        width = 828 * share / (sum(v for _, v in top) or 1)
        fade = [1, .7, .45, .25][i]
        body += f'<rect x="{x:.1f}" y="64" width="{max(0, width - 4):.1f}" height="14" rx="7" fill="{ACCENT}" fill-opacity="{fade}"/>'
        x += width
        lx = 36 + i * 214
        body += f'<circle cx="{lx + 5}" cy="106" r="5" fill="{ACCENT}" fill-opacity="{fade}"/>'
        body += text(lx + 18, 111, f"{name} {share:.0%}", 14, SOFT)
    return svg(900, 140, body, ", ".join(f"{n} {v:.0%}" for n, v in top))

def render_graph(user):
    """Contribution calendar with round cells."""
    cal = calendar(user)
    weeks = cal["weeks"]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
    body = pane(6, 6, 888, 188, 28) + text(36, 46, "Every day, one dot", 18, weight=700)
    body += text(864, 46, f"{cal['totalContributions']} in the last year", 14, MUTE, extra='text-anchor="end"')
    for col, week in enumerate(weeks):
        for day in week["contributionDays"]:
            n = day["contributionCount"]
            row = (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7
            fill = f'fill="{ACCENT}" fill-opacity="{.35 + .65 * min(1, n * 2 / peak):.2f}"' if n else f'fill="{MUTE}" fill-opacity=".2"'
            body += f'<circle cx="{48 + col * 15.4:.1f}" cy="{72 + row * 16}" r="5.5" {fill}/>'
    return svg(900, 200, body, f"{cal['totalContributions']} contributions in the last year")

if __name__ == "__main__":
    user = fetch(os.environ["GH_LOGIN"], os.environ["GH_TOKEN"])
    for name, render in (("year", render_year), ("languages", render_languages), ("graph", render_graph)):
        save(name, render(user))
