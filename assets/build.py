"""Draws the profile README artwork as SVG.

Run:   uv run --no-project --with pillow --with fonttools python assets/build.py
Fonts: Segoe UI, read from C:/Windows/Fonts. Text is written as outlines, so
       the images look the same for viewers without the font.
Look:  the dotted wordmark from mlsctiet.com, white fading to blue on near-black.
       Cards, tiles and buttons come in a dark and a light version.

Logos: assets/icons. Brand marks are from Simple Icons (CC0), the globe, people
       and envelope from Lucide (ISC). Each is drawn in one palette colour.

The HELLO sign is not drawn here: scripts/hello.py in the .github repo draws it.
"""
import base64
import io
import re
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
FONTS = Path("C:/Windows/Fonts")
SEMI, REG = "seguisb.ttf", "segoeui.ttf"
DARK = dict(bg="#080E12", line="#1D3247", text="#FFFFFF", soft="#A9B8C6", blue="#4DA3FF", dot="#1B3A57")
LIGHT = dict(bg="#FFFFFF", line="#C9D8E6", text="#080E12", soft="#465564", blue="#0067C0", dot="#BBD6EE")
DOT_TOP, DOT_BOTTOM = (255, 255, 255), (0, 120, 215)

# file, title, description lines, languages (icon, name), 9x9 dot icon ("#" blue, "o" blinking)
CARDS = [
    ("timetable", "Timetable Generator", ["Turns the university's timetable", "spreadsheet into your own schedule."], [("go", "Go"), ("html5", "HTML")],
     ".#.....#. ######### #.......# #.o.#.#.# #.......# #.#.o.#.# #.......# #.#.#.o.# #########"),
    ("linky", "Linky", ["A URL shortener with custom link", "names on a domain you already own."], [("javascript", "JavaScript"), ("go", "Go")],
     ".....###. ....#...# ...#....# ..#..o.#. .#..o..#. .#.o..#.. #....#... #...#.... .###....."),
    ("tech-resources", "Tech Resources", ["Free roadmaps for web, app, ML,", "DevOps, security, games and DSA."], [("markdown", "Markdown")],
     "......... ###...### #..#.#..# #o..#.o.# #...#...# #oo.#.oo# #...#...# ###.#.### ...###..."),
    ("leaderboard", "30 Days of Code", ["The leaderboard behind our daily", "commit challenge."], [("typescript", "TypeScript")],
     "....o.... ...ooo... ....o.... ...###... ...#.#... ####.#... #..#.#### #..#.#..# #########"),
    ("makeathon", "Makeathon 6", ["The website for the sixth edition", "of our hackathon."], [("javascript", "JavaScript")],
     ".....##.. ....##... ...##.... ..##..... .#ooooo#. .....##.. ....##... ...##.... ..##....."),
    ("irc-server", "IRC Server", ["Decentralised chat over a tree of", "servers. No longer maintained."], [("cplusplus", "C++")],
     "...###... ...#o#... ...###... ....#.... .#######. .#.....#. ###...### #o#...#o# ###...###"),
]
DIGITS = {
    "0": ".###. #...# #...# #...# #...# #...# .###.", "3": "####. ....# ....# .###. ....# ....# ####.",
    "4": "#..#. #..#. #..#. ##### ...#. ...#. ...#.", "5": "##### #.... ####. ....# ....# #...# .###.",
    "6": ".###. #.... #.... ####. #...# #...# .###.", "7": "##### ....# ...#. ...#. ..#.. ..#.. ..#..",
    "8": ".###. #...# #...# .###. #...# #...# .###.",
    "9": ".###. #...# #...# .#### ....# ....# .###.",
}
EDITIONS = ["3077", "4", "5", "6", "7", "8"]
# file and icon, label, filled blue
BUTTONS = [("discord", "Join our Discord", True), ("globe", "Website", False),
           ("users", "Meet the team", False), ("mail", "Email us", False),
           ("instagram", "Instagram", False), ("linkedin", "LinkedIn", False),
           ("youtube", "YouTube", False), ("linktree", "Linktree", False)]
# small icons that sit beside text links
LINKS = ["globe", "smartphone", "gamepad-2", "binary", "brain", "layers", "bot", "server", "shield",
         "calendar", "book-open", "discord", "mail", "github", "markdown"]

_fonts = {}


def load(face):
    if face not in _fonts:
        f = TTFont(FONTS / face)
        _fonts[face] = f, f.getGlyphSet(), f.getBestCmap()
    return _fonts[face]


def width(s, size, face=REG):
    font, glyphs, cmap = load(face)
    return sum(glyphs[cmap[ord(c)]].width for c in s) * size / font["head"].unitsPerEm


def text(s, x, y, size, fill, face=REG):
    """One line of text as an SVG path, with its baseline at y."""
    font, glyphs, cmap = load(face)
    k = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for ch in s:
        g = glyphs[cmap[ord(ch)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def dots(points, colour, size, attrs=""):
    d = "".join(f"M{x:g} {y:g}h0" for x, y in points)
    return f'<path fill="none" stroke="{colour}" stroke-width="{size}" stroke-linecap="round" d="{d}"{attrs}/>'


def icon(name, x, y, size, colour):
    """A 24x24 icon file, scaled to size and drawn in one colour."""
    raw = (OUT / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    shapes = "".join(re.findall(r"<(?:path|circle|rect|line)[^>]*/>", raw))
    paint = (f'fill="none" stroke="{colour}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
             if "currentColor" in raw else f'fill="{colour}"')
    return f'<g transform="translate({x:g} {y:g}) scale({size/24:g})" {paint}>{shapes}</g>'


def badge(x, y, height):
    """The chapter badge, embedded because SVGs on GitHub cannot load other files."""
    img = Image.open(OUT / "icons" / "mlsc-badge.png")
    w = round(img.width * height / img.height)
    buf = io.BytesIO()
    img.resize((w * 2, height * 2), Image.LANCZOS).save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{height}" href="data:image/png;base64,{data}"/>'


def pattern(rows, x, y, step, mark):
    return [(x + c * step, y + r * step) for r, row in enumerate(rows.split()) for c, ch in enumerate(row) if ch in mark]


def motion(css):
    """Animation only for viewers who have not asked for reduced motion."""
    return f"<style>@media (prefers-reduced-motion:no-preference){{{css}}}</style>"


def svg(name, w, h, label, body, t=DARK, radius=12, fill=None, line=None):
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{label}">'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{radius}" fill="{fill or t["bg"]}" '
        f'stroke="{line or t["line"]}"/>{body}</svg>\n', encoding="utf-8", newline="\n")


def field(w, h, step, colour="#13222F"):
    """A faint dot grid over the whole panel, which the bright dots sit on."""
    return (f'<defs><pattern id="f" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step/2}" cy="{step/2}" r="1.3" fill="{colour}"/></pattern></defs>'
            f'<rect x="{step}" y="{step}" width="{w-2*step}" height="{h-2*step}" fill="url(#f)"/>')


def banner():
    w, h, step, left, top, rows = 1280, 448, 8, 64, 64, 27
    font = ImageFont.truetype(str(FONTS / "seguibl.ttf"), 300)
    # Stretch the word to the full content width, then sample it on a dot grid.
    word = Image.new("L", (1400, 500))
    ImageDraw.Draw(word).text((50, 50), "MLSC", font=font, fill=255)
    cols = (w - 2 * left) // step
    word = word.crop(word.getbbox()).resize((cols, rows), Image.LANCZOS)
    bands = {}
    for r in range(rows):
        t = r / (rows - 1)
        colour = "#%02X%02X%02X" % tuple(round(a + (b - a) * t) for a, b in zip(DOT_TOP, DOT_BOTTOM))
        for c in range(cols):
            if word.getpixel((c, r)) > 64:
                bands.setdefault((c + rows - r) // 6, {}).setdefault(colour, []).append(
                    (left + c * step + step // 2, top + r * step + step // 2))
    body = field(w, h, step)
    # Each diagonal band fades in once, then a glint keeps crossing the word.
    for b, colours in sorted(bands.items()):
        body += f'<g class="b" style="animation-delay:{b*.05:.2f}s,{2.5+b*.07:.2f}s">'
        body += "".join(dots(p, c, 5.6) for c, p in colours.items()) + "</g>"
    body += badge(left, 304, 120)
    body += text("Microsoft Learn Student Chapter", left + 132, 360, 40, "#FFFFFF", SEMI)
    body += text("Thapar Institute of Engineering and Technology, Patiala", left + 132, 402, 26, DARK["soft"])
    body += motion(".b{animation:i .7s ease-out backwards,g 6s ease-in-out infinite}"
                   "@keyframes i{from{opacity:.25}}"
                   "@keyframes g{0%,16%,100%{opacity:1}8%{opacity:.35}}")
    svg("banner", w, h, "MLSC, Microsoft Learn Student Chapter, Thapar Institute of Engineering and Technology", body)


def card(name, title, lines, langs, art):
    for mode, t in (("dark", DARK), ("light", LIGHT)):
        body = text(title, 24, 44, 22, t["text"], SEMI)
        for i, line in enumerate(lines):
            assert width(line, 16) < 276, f"runs under the icon: {line}"
            body += text(line, 24, 76 + i * 24, 16, t["soft"])
        x = 24
        for logo, lang in langs:
            body += icon(logo, x, 122, 18, t["blue"]) + text(lang, x + 26, 136, 14, t["blue"], SEMI)
            x += 26 + width(lang, 14, SEMI) + 20
        body += dots(pattern(art, 316, 28, 7, "."), t["dot"], 2)
        body += dots(pattern(art, 316, 28, 7, "#"), t["blue"], 5)
        for i, p in enumerate(pattern(art, 316, 28, 7, "o")):
            body += dots([p], t["text"], 5, f' class="o" style="animation-delay:{i*.35:.2f}s"')
        body += motion(".o{animation:o 2.8s ease-in-out infinite}@keyframes o{0%,60%,100%{opacity:1}30%{opacity:.15}}")
        svg(f"{name}-{mode}", 400, 160, title, body, t)


def number(s, cx, y, step, size, colour, extra=""):
    x = cx - (len(s) * 6 - 2) * step / 2
    pts = [p for i, ch in enumerate(s) for p in pattern(DIGITS[ch], x + i * 6 * step, y, step, "#")]
    return dots(pts, colour, size, extra)


def editions():
    for s in EDITIONS:
        step = 4 if len(s) > 1 else 5
        for mode, t in (("dark", DARK), ("light", LIGHT)):
            svg(f"edition-{s}-{mode}", 122, 80, f"Makeathon {s}", number(s, 61, 40 - 3 * step, step, step * 0.8, t["blue"]), t)


def event():
    w, h = 1280, 300
    body = field(w, h, 10)
    body += '<g class="n">' + number("9", 148, 60, 30, 23, "#4DA3FF") + "</g>"
    body += text("Makeathon 9", 292, 112, 56, "#FFFFFF", SEMI)
    body += text("30 and 31 January 2027, in person at Thapar Institute", 292, 160, 28, DARK["soft"])
    label = "Apply on Devfolio"
    bw = width(label, 28, SEMI) + 64
    body += f'<rect x="292" y="192" width="{bw:.0f}" height="60" rx="10" fill="#0067C0"/>'
    body += text(label, 324, 232, 28, "#FFFFFF", SEMI)
    body += motion(".n{animation:n 3s ease-in-out infinite}@keyframes n{50%{opacity:.45}}")
    svg("makeathon-9", w, h, "Makeathon 9, 30 and 31 January 2027. Apply on Devfolio", body)


def buttons():
    for name, label, primary in BUTTONS:
        for mode, t in (("dark", DARK), ("light", LIGHT)):
            w = round(width(label, 16, SEMI)) + 60
            fill, colour = ("#0067C0", "#FFFFFF") if primary else (t["bg"], t["text"])
            svg(f"button-{name}-{mode}", w, 44, label, icon(name, 16, 13, 18, colour) + text(label, 42, 27.5, 16, colour, SEMI), t, 8, fill,
                "#0067C0" if primary else t["line"])


def link_icons():
    for name in LINKS:
        for mode, t in (("dark", DARK), ("light", LIGHT)):
            (OUT / f"link-{name}-{mode}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
                f'{icon(name, 0, 0, 16, t["blue"])}</svg>\n', encoding="utf-8", newline="\n")


banner()
event()
editions()
buttons()
link_icons()
for c in CARDS:
    card(*c)
