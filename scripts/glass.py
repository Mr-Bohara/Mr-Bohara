"""Clear-glass SVG helpers: transparent background, one file per GitHub theme."""
from pathlib import Path
from xml.sax.saxutils import escape

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
INK, SOFT, MUTE, ACCENT = "#f0f6fc", "#c9d1d9", "#8d96a0", "#58d5ff"

def text(x, y, s, size, fill=INK, weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" {extra}>{escape(str(s))}</text>'

def pane(x, y, w, h, r=24):
    """One glass pane: faint tint, lit edge, bright lip along the top."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#tint)" stroke="url(#rim)" stroke-width="1.2"/>'
            f'<path d="M{x + r} {y + 2.5}H{x + w - r}" stroke="url(#lip)" stroke-width="1.5" fill="none"/>')

def svg(w, h, body, label, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}" font-family="{SANS}">
<defs>
<linearGradient id="tint" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8d96a0" stop-opacity=".17"/><stop offset=".5" stop-color="#8d96a0" stop-opacity=".03"/><stop offset="1" stop-color="#8d96a0" stop-opacity=".11"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6edf3" stop-opacity=".65"/><stop offset=".45" stop-color="#8d96a0" stop-opacity=".18"/><stop offset="1" stop-color="#e6edf3" stop-opacity=".38"/></linearGradient>
<linearGradient id="lip" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>
<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
{body}
</svg>'''

LIGHT = {INK: "#1f2328", SOFT: "#424a53", MUTE: "#66707b", ACCENT: "#0969da",
         "#e6edf3": "#6e7781"}

def save(name, data):
    """Write the dark file and its light-theme twin."""
    out = Path("assets")
    (out / f"{name}.svg").write_text(data, encoding="utf-8")
    for old, new in LIGHT.items():
        data = data.replace(old, new)
    (out / f"{name}-light.svg").write_text(data, encoding="utf-8")
