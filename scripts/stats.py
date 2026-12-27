"""Builds assets/stats.svg from your real GitHub data. Run by GitHub Actions."""
import datetime as dt, json, os, urllib.request
from collections import defaultdict
from glass import canvas, light, text

QUERY = """query($login:String!){user(login:$login){
 followers{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount}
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

def render(items):
    panels, content = [], text(32, 44, "My last 12 months on GitHub", 20, weight=700)
    for i, (name, value) in enumerate(items):
        x, y = 32 + (i % 3) * 284, 64 + (i // 3) * 122
        panels.append((x, y, 268, 108, 22))
        content += text(x + 22, y + 36, name, 15, "#c7d2fe") + text(x + 22, y + 82, value, 36, weight=800)
    return canvas(900, 322, panels, content, ", ".join(f"{n}: {v}" for n, v in items))

if __name__ == "__main__":
    user = fetch(os.environ["GH_LOGIN"], os.environ["GH_TOKEN"])
    for name, svg in (("stats", render(summarise(user))), ("graph", render_graph(user))):
        for suffix, data in (("", svg), ("-light", light(svg))):
            open(f"assets/{name}{suffix}.svg", "w", encoding="utf-8").write(data)
