#!/usr/bin/env python3
# Makes images/logo.svg and images/logo-dark.svg, the README header's icon for GitHub's light and
# dark themes: "calibre + Lectrix", two tiles side by side with a plus between them. Both tiles are the Lectrix app icon's
# (lectrix/design/app-icon/lectrix-icon.svg), with its sheen and rim. The first holds Calibre
# Modern GNOME's calibre icon (images/calibre.png in that repo), smaller, on a pale tile. The
# second is the Lectrix icon itself: blue gradient and the mark with its shadow. The plus is
# Calibre Modern GNOME's plus icon (src/plus.svg, and src/plus-for-dark-theme.svg for the dark
# logo), the only part that differs between the two.
#
# The icons are fetched from the Calibre Modern GNOME repo. The calibre icon is a PNG, so it is
# embedded; the plus is an SVG, so it is placed as it is.
#
# Run: python tools/make_logo.py

import base64
import re
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
ICON_THEME = 'https://raw.githubusercontent.com/pan4ratte/calibre-modern-gnome/main/'
CALIBRE_ICON = 'images/calibre.png'
LOGOS = {'logo.svg': 'src/plus.svg', 'logo-dark.svg': 'src/plus-for-dark-theme.svg'}

CALIBRE_SIZE = 330  # the calibre icon's side, on its tile's 512 grid; its drawing fills 88% of it
PLUS_WIDTH = 160  # the space between the tiles, which holds the plus
PLUS_SIZE = 160  # the plus icon's side; its drawing fills 62.5% of it

TILE = ('M313.68,50.00 c51.92,0 77.88,0 97.70,10.10 a92.70,92.70 0 0 1 40.51,40.51 c10.10,19.83 10.10,45.79 10.10,97.70 '
        'L462.00,313.68 c0,51.92 0,77.88 -10.10,97.70 a92.70,92.70 0 0 1 -40.51,40.51 c-19.83,10.10 -45.79,10.10 -97.70,10.10 '
        'L198.32,462.00 c-51.92,0 -77.88,0 -97.70,-10.10 a92.70,92.70 0 0 1 -40.51,-40.51 c-10.10,-19.83 -10.10,-45.79 -10.10,-97.70 '
        'L50.00,198.32 c0,-51.92 0,-77.88 10.10,-97.70 a92.70,92.70 0 0 1 40.51,-40.51 c19.83,-10.10 45.79,-10.10 97.70,-10.10 Z')
MARK = ('M540,60 C400,30 300,80 270,200 C258,250 246,300 222,330 C206,362 160,384 148,356 '
        'C136,328 186,316 222,332 C300,370 400,414 540,424')
STROKE = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'


def fetch(path):
    with urlopen(ICON_THEME + path) as response:
        return response.read()


def nested_svg(svg, x, y, size):
    "An icon's SVG, placed in another at (x, y) and size by size."
    svg = re.sub(r'<\?xml.*?\?>|<!--.*?-->', '', svg, flags=re.S).strip()
    svg = re.sub(r'\swidth="[^"]*"\s+height="[^"]*"', f' x="{x:g}" y="{y:g}" width="{size}" height="{size}"', svg, count=1)
    return re.sub(r'id="([^"]+)"', r'id="plus-\1"', svg).replace('url(#', 'url(#plus-')


def logo_svg(png, plus):
    data = base64.b64encode(png).decode('ascii')
    at = (512 - CALIBRE_SIZE) / 2
    # The tiles fill 50 to 462 of their 512 grids; the second starts PLUS_WIDTH after the first.
    second = 412 + PLUS_WIDTH
    width = second + 512
    centre = 462 + PLUS_WIDTH / 2
    sheen_and_rim = (f'<path d="{TILE}" fill="url(#sheen)"/>'
                     f'<g clip-path="url(#tile)"><path d="{TILE}" fill="none" stroke="url(#rim)" stroke-width="7"/></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {width} 512" width="{width}" height="512">
<defs>
<clipPath id="tile"><path d="{TILE}"/></clipPath>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A3C8F9"/><stop offset="1" stop-color="#4A82E0"/></linearGradient>
<linearGradient id="pale" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EDF3FC"/><stop offset="1" stop-color="#CCDBF1"/></linearGradient>
<radialGradient id="sheen" cx="0.35" cy="0.05" r="0.75"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.35"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/><stop offset="0.28" stop-color="#FFFFFF" stop-opacity="0.08"/><stop offset="0.72" stop-color="#FFFFFF" stop-opacity="0.04"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.6"/></linearGradient>
<linearGradient id="body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.96"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.86"/></linearGradient>
<linearGradient id="core" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F4F8FF" stop-opacity="0.45"/><stop offset="1" stop-color="#D6E6FD" stop-opacity="0.35"/></linearGradient>
<filter id="drop" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
<filter id="books-shadow" x="-30%" y="-30%" width="160%" height="160%">
<feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dy="8"/>
<feColorMatrix values="0 0 0 0 0.06  0 0 0 0 0.18  0 0 0 0 0.42  0 0 0 0.22 0"/>
<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>
<g>
<path d="{TILE}" fill="url(#pale)"/>
<g clip-path="url(#tile)">
<image x="{at:g}" y="{at:g}" width="{CALIBRE_SIZE}" height="{CALIBRE_SIZE}" filter="url(#books-shadow)" xlink:href="data:image/png;base64,{data}"/>
</g>
{sheen_and_rim}
</g>
{nested_svg(plus, centre - PLUS_SIZE / 2, 256 - PLUS_SIZE / 2, PLUS_SIZE)}
<g transform="translate({second} 0)">
<path d="{TILE}" fill="url(#bg)"/>
<g clip-path="url(#tile)">
<path transform="translate(14 -4)" {STROKE} stroke="#0F2E6B" stroke-opacity="0.28" stroke-width="26" filter="url(#drop)" d="{MARK}"/>
<g transform="translate(14 -14)">
<path {STROKE} stroke="url(#body)" stroke-width="26" d="{MARK}"/>
<path {STROKE} stroke="url(#core)" stroke-width="14" d="{MARK}"/>
</g>
</g>
{sheen_and_rim}
</g>
</svg>
'''


def main():
    png = fetch(CALIBRE_ICON)
    for name, plus in LOGOS.items():
        out = ROOT / 'images' / name
        out.write_text(logo_svg(png, fetch(plus).decode('utf-8')), encoding='utf-8')
        print('Wrote', out.relative_to(ROOT))


if __name__ == '__main__':
    main()
