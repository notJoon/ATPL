# Render text lines to an SVG of glyph outlines, so UCSUR glyphs show without the font.
# usage: uv run svg.py FONT OUT.svg LINE...
# /// script
# dependencies = ["fonttools"]
# ///
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

font_path, out, *lines = sys.argv[1:]
font = TTFont(font_path)
cmap, glyphs, hmtx = font.getBestCmap(), font.getGlyphSet(), font["hmtx"]
asc, desc = font["hhea"].ascent, font["hhea"].descent
line_h = asc - desc

paths, width = [], 0
for row, line in enumerate(lines):
    x = 0
    for ch in line:
        name = cmap.get(ord(ch), ".notdef")
        pen = SVGPathPen(glyphs)
        glyphs[name].draw(pen)
        if d := pen.getCommands():
            paths.append(f'<path transform="translate({x} {asc + row * line_h}) scale(1 -1)" d="{d}"/>')
        x += hmtx[name][0]
    width = max(width, x)

with open(out, "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {line_h * len(lines)}" height="{1.6 * len(lines)}em">'
            f'<style>path{{fill:#24292f}}@media(prefers-color-scheme:dark){{path{{fill:#e6edf3}}}}</style>'
            + "".join(paths) + "</svg>\n")
