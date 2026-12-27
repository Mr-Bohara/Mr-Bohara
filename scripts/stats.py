"""Builds assets/stats.svg from your real GitHub data. Run by GitHub Actions."""
import datetime as dt, json, os, urllib.request
from collections import defaultdict
from glass import canvas, light, text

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
    return [(n, v / total) for n, v in sorted(sizes.items(), key=lambda kv: -kv[1])[:5]]

def render_wrapped(user):
    """Story-style card: five slides, four seconds each."""
    s = dict(summarise(user))
    top = languages(user)
    total = s["Contributions"]
    slides = [
        ("Namaste, I'm", "Dhanush Bohara", "IT student and aspiring software engineer from Nepal"),
        ("In the last year", f"{total}", "contributions on GitHub"),
        ("Best month", s["Best month"], f"Best day: {s['Best day']}"),
        ("Longest streak", s["Longest streak"], "in a row"),
        ("Top language", top[0][0] if top else "-", "No stress. No drama. Just vibes and goals."),
    ]
    style = [".sl{opacity:0;animation:show 20s infinite both}",
             "@keyframes show{0%{opacity:0;transform:translateY(14px)}2%,18%{opacity:1;transform:none}20%,100%{opacity:0;transform:translateY(-10px)}}",
             ".pg{transform-box:fill-box;transform-origin:left;animation-duration:20s;animation-timing-function:linear;animation-iteration-count:infinite}"]
    body = text(48, 74, "GitHub Wrapped  /  @Mr-Bohara", 18, "#39d353", 700)
    for i, (small, big, note) in enumerate(slides):
        x = 48 + i * 162.4
        style.append(f".p{i}{{animation-name:f{i}}}@keyframes f{i}{{0%,{i * 20}%{{transform:scaleX(0)}}{(i + 1) * 20}%,100%{{transform:scaleX(1)}}}}")
        body += f'<rect x="{x:.1f}" y="34" width="154" height="5" rx="2.5" fill="#8b949e" fill-opacity=".3"/>'
        body += f'<rect class="pg p{i}" x="{x:.1f}" y="34" width="154" height="5" rx="2.5" fill="#fff"/>'
        body += (f'<g class="sl s{i}" style="animation-delay:{i * 4}s">' + text(48, 152, small, 38, "#c7d2fe", 800)
                 + text(48, 240, big, 76, weight=800) + text(48, 298, note, 20, "#e0e7ff") + "</g>")
    style.append("@media (prefers-reduced-motion:reduce){.sl,.pg{animation:none}.s0{opacity:1}}")
    label = " ".join(f"{a}: {b}." for a, b, _ in slides)
    return canvas(900, 340, [(8, 8, 884, 324, 32)], f"<style>{''.join(style)}</style>{body}", label)

def render_bento(user):
    s = dict(summarise(user))
    panels = [(8, 8, 576, 196, 28), (600, 8, 292, 196, 28), (8, 220, 284, 196, 28), (308, 220, 584, 196, 28)]
    c = text(36, 50, "Contributions", 20, weight=700) + text(32, 160, s["Contributions"], 112, "#39d353", 800)
    c += text(628, 50, "Longest streak", 20, weight=700) + text(624, 160, s["Longest streak"].split()[0], 112, weight=800)
    c += text(628, 186, "days", 16, "#c7d2fe")
    c += text(36, 262, "Public repos", 20, weight=700) + text(32, 372, s["Public repos"], 96, weight=800)
    c += text(336, 262, "Top languages", 20, weight=700)
    for i, (name, share) in enumerate(languages(user)):
        y = 292 + i * 24
        c += text(336, y + 5, name, 14, "#e0e7ff")
        c += f'<rect x="470" y="{y - 4}" width="340" height="9" rx="4.5" fill="#8b949e" fill-opacity=".22"/>'
        c += f'<rect x="470" y="{y - 4}" width="{max(9, 340 * share):.0f}" height="9" rx="4.5" fill="#39d353"/>'
        c += text(824, y + 5, f"{share:.0%}", 13, "#c7d2fe")
    label = f"Contributions: {s['Contributions']}, longest streak: {s['Longest streak']}, public repos: {s['Public repos']}"
    return canvas(900, 424, panels, c, label)

if __name__ == "__main__":
    user = fetch(os.environ["GH_LOGIN"], os.environ["GH_TOKEN"])
    for name, svg in (("wrapped", render_wrapped(user)), ("bento", render_bento(user)), ("graph", render_graph(user))):
        for suffix, data in (("", svg), ("-light", light(svg))):
            open(f"assets/{name}{suffix}.svg", "w", encoding="utf-8").write(data)
