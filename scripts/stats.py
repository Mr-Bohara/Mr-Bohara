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

def render(items):
    panels, content = [], text(32, 44, "My last 12 months on GitHub", 20, weight=700)
    for i, (name, value) in enumerate(items):
        x, y = 32 + (i % 3) * 284, 64 + (i // 3) * 122
        panels.append((x, y, 268, 108, 22))
        content += text(x + 22, y + 36, name, 15, "#c7d2fe") + text(x + 22, y + 82, value, 36, weight=800)
    return canvas(900, 322, panels, content, ", ".join(f"{n}: {v}" for n, v in items))

if __name__ == "__main__":
    user = fetch(os.environ["GH_LOGIN"], os.environ["GH_TOKEN"])
    svg = render(summarise(user))
    for name, data in (("stats", svg), ("stats-light", light(svg))):
        open(f"assets/{name}.svg", "w", encoding="utf-8").write(data)
