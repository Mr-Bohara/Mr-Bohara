"""Liquid-glass SVG helpers (transparent background, one file per GitHub theme)."""
from xml.sax.saxutils import escape

FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

def text(x, y, s, size, fill="#fff", weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'

def canvas(w, h, panels, content, label):
    """Transparent canvas with clear glass panes. panels: (x, y, width, height, radius)."""
    clips = "".join(f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}"/>' for x, y, a, b, r in panels)
    glass = "".join(
        f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{r}" fill="url(#sheen)" stroke="url(#rim)" stroke-width="1.5"/>'
        for x, y, a, b, r in panels)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}" font-family="{FONT}">
<defs>
<clipPath id="panes">{clips}</clipPath>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8b949e" stop-opacity=".16"/><stop offset=".5" stop-color="#8b949e" stop-opacity=".04"/><stop offset="1" stop-color="#8b949e" stop-opacity=".10"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".70"/><stop offset=".5" stop-color="#8b949e" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/></linearGradient>
<linearGradient id="shine"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<style>
.s{{animation:sweep 7s ease-in-out infinite}}
@keyframes sweep{{0%{{transform:translateX(-260px)}}60%,100%{{transform:translateX({w + 260}px)}}}}
@media (prefers-reduced-motion:reduce){{.s{{display:none}}}}
</style>
{glass}
<g clip-path="url(#panes)"><g class="s" transform="translate(-260 0)"><path d="M60 0H200L140 {h}H0Z" fill="url(#shine)"/></g></g>
{content}
</svg>'''

def light(svg):
    """Recolour a dark-theme SVG for GitHub's light theme."""
    for old, new in [('fill="#fff"', 'fill="#1f2328"'), ('fill="#e0e7ff"', 'fill="#424a53"'),
                     ('fill="#c7d2fe"', 'fill="#59636e"'),
                     ('fill="#39d353"', 'fill="#216e39"'), ('fill="#26a641"', 'fill="#30a14e"'),
                     ('fill="#006d32"', 'fill="#40c463"'), ('fill="#0e4429"', 'fill="#9be9a8"'),
                     ('stop-color="#fff" stop-opacity=".70"', 'stop-color="#8b949e" stop-opacity=".65"'),
                     ('stop-color="#fff" stop-opacity=".35"', 'stop-color="#8b949e" stop-opacity=".50"')]:
        svg = svg.replace(old, new)
    return svg
