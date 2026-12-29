"""Draws the README banner and project cards as SVG.

Run:   pip install pillow fonttools && python assets/build.py
Fonts: Segoe UI, read from C:/Windows/Fonts. Text is written as outlines, so
       the images look the same for viewers without the font.
Look:  the dotted wordmark from mlsctiet.com, white fading to blue on near-black.
"""
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
FONTS = Path("C:/Windows/Fonts")
BLACK, LINE, WHITE, GREY, BLUE = "#080E12", "#1D3247", "#FFFFFF", "#A9B8C6", "#4DA3FF"
DOT_TOP, DOT_BOTTOM = (255, 255, 255), (0, 120, 215)

# file, title, description lines, footer
CARDS = [
    ("timetable", "Timetable Generator", ["Turns the university's timetable", "spreadsheet into your own schedule."], "Go, HTML"),
    ("linky", "Linky", ["A URL shortener with custom link", "names on a domain you already own."], "JavaScript, Go"),
    ("tech-resources", "Tech Resources", ["Free roadmaps for web, app, ML, DevOps,", "security, game dev and DSA."], "Markdown"),
    ("leaderboard", "30 Days of Code", ["The leaderboard behind our daily", "commit challenge."], "TypeScript"),
    ("makeathon", "Makeathon 6", ["The website for the sixth edition", "of our hackathon."], "JavaScript"),
    ("irc-server", "IRC Server", ["Decentralised chat over a tree of", "servers. No longer maintained."], "C++"),
]

_fonts = {}


def text(s, x, y, size, fill, face="segoeui.ttf"):
    """One line of text as an SVG path, with its baseline at y."""
    if face not in _fonts:
        f = TTFont(FONTS / face)
        _fonts[face] = f, f.getGlyphSet(), f.getBestCmap()
    font, glyphs, cmap = _fonts[face]
    k = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def svg(w, h, label, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{label}">{style}'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{BLACK}" stroke="{LINE}"/>{body}</svg>\n')


def banner():
    w, h, step, left, top = 1280, 448, 8, 64, 64
    font = ImageFont.truetype(str(FONTS / "seguibl.ttf"), 300)
    # Stretch the word to the full content width, then sample it on a dot grid.
    word = Image.new("L", (1400, 500))
    ImageDraw.Draw(word).text((50, 50), "MLSC", font=font, fill=255)
    word = word.crop(word.getbbox())
    cols, rows = (w - 2 * left) // step, 27
    word = word.resize((cols, rows), Image.LANCZOS)
    groups = {}
    for r in range(rows):
        t = r / (rows - 1)
        colour = "#%02X%02X%02X" % tuple(round(a + (b - a) * t) for a, b in zip(DOT_TOP, DOT_BOTTOM))
        for c in range(cols):
            v = word.getpixel((c, r)) / 255
            if v > 0.25:
                groups.setdefault((c // 6, colour), []).append(
                    f'M{left + c*step + step//2} {top + r*step + step//2}h0')
    waves = {}
    for (g, colour), dots in groups.items():
        waves.setdefault(g, []).append(f'<path stroke="{colour}" d="{"".join(dots)}"/>')
    body = '<g stroke-width="5.6" stroke-linecap="round" fill="none">' + "".join(
        f'<g class="w" style="animation-delay:{g*0.12:.2f}s">{"".join(p)}</g>' for g, p in sorted(waves.items())) + "</g>"
    body += text("Microsoft Learn Student Chapter", left, 344, 40, WHITE, "seguisb.ttf")
    body += text("Thapar Institute of Engineering and Technology, Patiala", left, 388, 26, GREY)
    style = ("<style>@media (prefers-reduced-motion:no-preference){.w{animation:w 7s ease-in-out infinite}}"
             "@keyframes w{0%,30%,100%{opacity:1}12%{opacity:.5}}</style>")
    (OUT / "banner.svg").write_text(
        svg(w, h, "MLSC, Microsoft Learn Student Chapter, Thapar Institute of Engineering and Technology", body, style),
        encoding="utf-8")


def card(name, title, lines, foot):
    body = text(title, 24, 44, 22, WHITE, "seguisb.ttf")
    for i, line in enumerate(lines):
        body += text(line, 24, 76 + i * 24, 16, GREY)
    body += text(foot, 24, 136, 14, BLUE, "seguisb.ttf")
    (OUT / f"{name}.svg").write_text(svg(400, 160, title, body), encoding="utf-8")


banner()
for c in CARDS:
    card(*c)
