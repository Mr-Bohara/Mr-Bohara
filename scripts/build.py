"""Builds the hand-written cards. Edit the words here, then run: python scripts/build.py"""
import base64
from pathlib import Path

from glass import ACCENT, INK, MONO, MUTE, SOFT, pane, save, svg, text

mono = f'font-family="{MONO}"'
mid = 'text-anchor="middle"'

def hero():
    body = pane(6, 6, 888, 268, 36) + pane(40, 56, 168, 168, 84)
    photo = base64.b64encode(Path("photo/avatar.jpg").read_bytes()).decode()
    body += ('<clipPath id="face"><circle cx="124" cy="140" r="84"/></clipPath>'
             f'<image x="40" y="56" width="168" height="168" clip-path="url(#face)" href="data:image/jpeg;base64,{photo}"/>')
    body += f'<circle class="ring" cx="124" cy="140" r="96" fill="none" stroke="{ACCENT}" stroke-width="2" stroke-dasharray="60 543" stroke-linecap="round"/>'
    body += pane(246, 44, 190, 32, 16) + f'<circle class="dot" cx="266" cy="60" r="5" fill="#3fb950"/>'
    body += text(280, 65, "Available for work", 14, SOFT, 600)
    body += text(246, 136, "Dhanush Bohara", 58, weight=800, extra='letter-spacing="-1.5"')
    for i, role in enumerate(["IT student from Nepal", "Aspiring software engineer", "Web, AI and software"]):
        body += text(248, 182, role, 24, ACCENT, 600, f'class="role" style="animation-delay:{i * 3}s"')
    body += text(248, 234, "No stress. No drama. Just vibes and goals.", 17, MUTE)
    css = (".ring{transform-origin:124px 140px;animation:spin 8s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
           ".dot{animation:pulse 2s ease-in-out infinite}@keyframes pulse{50%{opacity:.3}}"
           ".role{opacity:0;animation:role 9s infinite both}@keyframes role{0%{opacity:0}4%,30%{opacity:1}34%,100%{opacity:0}}")
    css += "@media (prefers-reduced-motion:reduce){.role:first-of-type{opacity:1}}"
    save("hero", svg(900, 280, body, "Dhanush Bohara, IT student and aspiring software engineer from Nepal. Available for work.", css))

def buttons():
    for name in ["Portfolio", "LinkedIn", "GitHub", "Facebook", "Email"]:
        body = pane(3, 3, 154, 42, 21) + text(70, 30, name, 15, weight=700, extra=mid) + text(132, 30, "↗", 15, ACCENT, 700, mid)
        save("btn-" + name.lower(), svg(160, 48, body, name))

def about():
    body = pane(6, 6, 888, 268, 28)
    body += "".join(f'<circle cx="{38 + i * 20}" cy="36" r="6" fill="{c}"/>' for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
    body += text(450, 41, "about_me.py", 14, MUTE, extra=f"{mono} {mid}")
    rows = [("class ", "DhanushBohara:"), ("    education = ", '"+2 in IT (Computer Engineering)"'),
            ("    interests = ", '["Web Development", "AI", "Software Engineering"]'),
            ("    learning  = ", '"by building real projects"'),
            ("    goal      = ", '"to build my own software company"')]
    for i, (key, value) in enumerate(rows):
        y = 90 + i * 36
        body += text(34, y, i + 1, 14, MUTE, extra=mono)
        body += (f'<text x="68" y="{y}" font-size="17" {mono} xml:space="preserve" style="white-space:pre">'
                 f'<tspan fill="{ACCENT}">{key}</tspan><tspan fill="{SOFT}">{value.replace(chr(34), "&quot;")}</tspan></text>')
    save("about", svg(900, 280, body, "About me: +2 in IT, interested in web development, AI and software engineering"))

def skills():
    rows = [["C", "C++", "Java", "Python"], ["HTML", "CSS", "JavaScript", "Tailwind CSS"]]
    body = ""
    for r, names in enumerate(rows):
        run = "".join(pane(i * 225, 8 + r * 66, 211, 52, 26) + text(i * 225 + 105, 41 + r * 66, n, 18, weight=700, extra=mid)
                      for i, n in enumerate(names * 2))
        body += f'<g class="m{r}">{run}</g>'
    css = (".m0{animation:left 22s linear infinite}.m1{animation:right 22s linear infinite}"
           "@keyframes left{from{transform:translateX(0)}to{transform:translateX(-900px)}}"
           "@keyframes right{from{transform:translateX(-900px)}to{transform:translateX(0)}}")
    save("skills", svg(900, 134, body, "Skills: C, C++, Java, Python, HTML, CSS, JavaScript, Tailwind CSS", css))

def projects():
    items = [("WriteNatural", "App, frontend, tests and documentation"), ("KaleProBot", "AI-based chatbot that automates responses"),
             ("Portfolio", "Built with HTML, Tailwind CSS and JavaScript")]
    body = ""
    for i, (name, about_it) in enumerate(items):
        y = 6 + i * 92
        body += pane(6, y, 888, 80, 24) + text(36, y + 50, f"0{i + 1}", 22, ACCENT, 800, mono)
        body += text(100, y + 48, name, 24, weight=800) + text(330, y + 47, about_it, 16, SOFT) + text(850, y + 49, "→", 24, MUTE)
    save("projects", svg(900, 282, body, "Projects: WriteNatural, KaleProBot, Portfolio"))

def thanks():
    body = pane(6, 6, 888, 148, 74)
    body += text(450, 54, "THANK YOU", 14, ACCENT, 700, f'{mid} letter-spacing="5"')
    body += text(450, 98, "Thanks for visiting", 34, weight=800, extra=mid)
    body += text(450, 129, "Dhanush Bohara  •  github.com/Mr-Bohara", 16, SOFT, extra=mid)
    save("thanks", svg(900, 160, body, "Thanks for visiting. Dhanush Bohara, github.com/Mr-Bohara"))

if __name__ == "__main__":
    for card in (hero, buttons, about, skills, projects, thanks):
        card()
