"""Animated SVGs for the profile README: the pixel header and the voxel contribution scan.

Same visual language as the card in update_profile.py: muted voxels, a spectrum from violet to the
orange of the profile picture, and a push-broom scanner (how a hyperspectral camera reads a scene).
GitHub keeps CSS animations inside SVGs served as images, so everything here is plain SVG + CSS.
"""
import html

ORANGE = "c97b4a"
SPECTRUM = ["5b4a8a", "4a5294", "3f5a8a", "3f6f8a", "3f7a86", "467a62", "4f7a45", "6f8a45",
            "9a9a45", "c9a948", ORANGE]  # 400 nm -> 610 nm, the band highlighted on the card

THEMES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "text": "#c9d1d9", "dim": "#484f58",
             "accent": "#58a6ff", "pixel": "#21262d", "empty": "#161b22", "scan": "#f0a070"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "text": "#24292f", "dim": "#8c959f",
              "accent": "#0969da", "pixel": "#d8dee4", "empty": "#eaeef2", "scan": "#c97b4a"},
}

GLYPHS = {  # 5x7 pixel font, only what the header needs
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    ",": ["...", "...", "...", "...", "...", ".#.", "#.."],
    "'": [".#.", ".#.", "#..", "...", "...", "...", "..."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}

TAGLINES = [
    "master's student in visual informatics @ NTNU",
    "ex-robotics engineer: KUKA & ABB arms",
    "making games in my spare time",
    "orchestrating AI agents that write code",
]


def lerp_hex(colors, t):
    """Colour at t in [0, 1] along a list of hex colours."""
    t = min(max(t, 0.0), 1.0) * (len(colors) - 1)
    i = min(int(t), len(colors) - 2)
    f = t - i
    a, b = colors[i], colors[i + 1]
    return "#" + "".join(f"{round(int(a[k:k + 2], 16) * (1 - f) + int(b[k:k + 2], 16) * f):02x}" for k in (0, 2, 4))


def shade(hex_, f):
    hex_ = hex_.lstrip("#")
    return "#" + "".join(f"{min(255, int(int(hex_[i:i + 2], 16) * f)):02x}" for i in (0, 2, 4))


def text_pixels(text):
    """(col, row) of every lit pixel of text in the 5x7 font, with 1-px letter spacing."""
    out, x = [], 0
    for ch in text:
        glyph = GLYPHS[ch]
        for r, row in enumerate(glyph):
            out += [(x + c, r) for c, on in enumerate(row) if on == "#"]
        x += len(glyph[0]) + 1
    return out, x - 1


# ---------------------------------------------------------------- header

def header(mode):
    """Pixel title that a scanner paints in spectral colours, then a typed tagline that rotates."""
    t = THEMES[mode]
    w, h, px = 860, 168, 8
    pixels, cols = text_pixels("HI, I'M JAN")
    x0, y0 = (w - cols * px) // 2, 34
    sweep, cycle = 2.4, 8.0  # seconds the scanner takes to cross / full loop
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="Consolas, Menlo, monospace" shape-rendering="crispEdges">',
        "<style>",
        # painted pixels: invisible until the scanner reaches their column, fade before the next pass
        f".p{{opacity:0;animation:paint {cycle}s linear infinite both}}"
        "@keyframes paint{0%{opacity:0}3%{opacity:1}78%{opacity:1}88%{opacity:0}100%{opacity:0}}",
        f".bar{{animation:sweep {cycle}s linear infinite}}"
        f"@keyframes sweep{{0%{{transform:translateX(0);opacity:1}}{sweep / cycle * 100:.1f}%"
        f"{{transform:translateX({cols * px + 24}px);opacity:1}}{sweep / cycle * 100 + 0.1:.1f}%{{opacity:0}}100%{{opacity:0}}}}",
        ".cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.p{opacity:1}.bar{opacity:0}.l0{opacity:1}.c0{transform:translateX(900px)}}",
        "</style>",
    ]
    for cx, cy in pixels:  # grey base layer
        out.append(f'<rect x="{x0 + cx * px}" y="{y0 + cy * px}" width="{px - 1}" height="{px - 1}" fill="{t["pixel"]}"/>')
    for cx, cy in pixels:  # spectral layer, painted column by column
        col = lerp_hex(SPECTRUM, cx / cols)
        delay = sweep * cx / cols
        out.append(f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{x0 + cx * px}" y="{y0 + cy * px}" '
                   f'width="{px - 1}" height="{px - 1}" fill="{col}"/>')
    # the scanner: a thin orange line with a soft glow, crossing the title
    out.append(f'<g class="bar"><rect x="{x0 - 16}" y="{y0 - 12}" width="10" height="{7 * px + 24}" '
               f'fill="{t["scan"]}" opacity="0.18"/><rect x="{x0 - 12}" y="{y0 - 12}" width="2" '
               f'height="{7 * px + 24}" fill="{t["scan"]}"/></g>')
    # spectrum ruler under the title
    ry = y0 + 7 * px + 18
    for i in range(cols):
        out.append(f'<rect x="{x0 + i * px}" y="{ry}" width="{px}" height="3" fill="{lerp_hex(SPECTRUM, i / cols)}"/>')
    out.append(f'<text x="{x0}" y="{ry + 18}" fill="{t["dim"]}" font-size="11px">400 nm</text>')
    out.append(f'<text x="{x0 + cols * px}" y="{ry + 18}" fill="{t["dim"]}" font-size="11px" text-anchor="end">610 nm</text>')
    out += typed_taglines(t, w, ry + 42)  # baseline must stay inside h
    out.append("</svg>")
    return "\n".join(out)


def typed_taglines(t, w, y):
    """Each tagline is typed, holds, and gives way to the next (steps() reveal under a cover rect)."""
    per, n = 4.0, len(TAGLINES)
    char_w = 8.4  # width of a 14px monospace character
    out = ["<style>"]
    for i, line in enumerate(TAGLINES):
        k = len(line) + 2
        type_end = 1.6 / (per * n) * 100
        out.append(
            f".l{i}{{opacity:0;animation:show{i} {per * n}s linear infinite}}"
            f"@keyframes show{i}{{0%,{i * 100 / n:.2f}%{{opacity:0}}{i * 100 / n + 0.01:.2f}%,{(i + 1) * 100 / n:.2f}%{{opacity:1}}"
            f"{(i + 1) * 100 / n + 0.01:.2f}%,100%{{opacity:0}}}}"
            f".c{i}{{animation:type{i} {per * n}s steps({k}) infinite}}"
            f"@keyframes type{i}{{0%,{i * 100 / n:.2f}%{{transform:translateX(0)}}"
            f"{i * 100 / n + type_end:.2f}%,100%{{transform:translateX({k * char_w:.1f}px)}}}}")
    out.append("</style>")
    total = max(len(line) for line in TAGLINES) + 2
    x = (w - total * char_w) / 2
    for i, line in enumerate(TAGLINES):
        k = len(line) + 2
        out.append(f'<g class="l{i}"><text x="{x:.1f}" y="{y}" font-size="14px" xml:space="preserve">'
                   f'<tspan fill="{t["accent"]}">&gt; </tspan><tspan fill="{t["text"]}">{html.escape(line)}</tspan></text>'
                   f'<g class="c{i}"><rect x="{x:.1f}" y="{y - 14}" width="{k * char_w + 12:.1f}" height="20" fill="{t["bg"]}"/>'
                   f'<rect class="cur" x="{x:.1f}" y="{y - 12}" width="8" height="15" fill="{t["accent"]}"/></g></g>')
    return out


# ---------------------------------------------------------------- contributions

LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
LEVEL_COLOUR = [None, "3f6f8a", "4f7a45", "c9a948", ORANGE]  # more commits, longer wavelength
SCAN = 5.0  # seconds the push-broom takes to cross the calendar


def contributions(mode, weeks, total):
    """The year as a pixel image read by a push-broom scanner, with its weekly signature drawn below."""
    t = THEMES[mode]
    w, h = 860, 270
    cell, gap = 12, 3
    pitch = cell + gap
    n = len(weeks)
    ox, oy = (w - n * pitch + gap) // 2, 58
    cycle = SCAN + 4
    weekly = [sum(d["contributionCount"] for d in wk) for wk in weeks]
    peak = max(weekly) or 1
    sy, sh = oy + 7 * pitch + 22, 52  # signature baseline area
    pts = [(ox + i * pitch + cell / 2, sy + sh - sh * v / peak) for i, v in enumerate(weekly)]
    line = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    length = sum(((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** .5 for i in range(n - 1))
    pk = max(range(n), key=weekly.__getitem__)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="Consolas, Menlo, monospace" font-size="11px">',
        "<defs>",
        f'<linearGradient id="sp" x1="0" x2="1">' + "".join(
            f'<stop offset="{i / (len(SPECTRUM) - 1):.2f}" stop-color="#{c}"/>' for i, c in enumerate(SPECTRUM)) + "</linearGradient>",
        f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#{ORANGE}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="#{ORANGE}" stop-opacity="0"/></linearGradient>',
        "</defs>",
        "<style>",
        f".p{{opacity:0;animation:paint {cycle}s linear infinite both}}"
        "@keyframes paint{0%{opacity:0}2%{opacity:1}85%{opacity:1}95%{opacity:0}100%{opacity:0}}",
        f".bar{{animation:sweep {cycle}s linear infinite}}"
        f"@keyframes sweep{{0%{{transform:translateX(0);opacity:1}}{SCAN / cycle * 100:.1f}%"
        f"{{transform:translateX({n * pitch + 10}px);opacity:1}}{SCAN / cycle * 100 + 0.1:.1f}%,100%{{opacity:0}}}}",
        f".sig{{stroke-dasharray:{length:.0f};animation:draw {cycle}s linear infinite both}}"
        f"@keyframes draw{{0%{{stroke-dashoffset:{length:.0f}}}{SCAN / cycle * 100:.1f}%,85%{{stroke-dashoffset:0;opacity:1}}"
        "95%,100%{stroke-dashoffset:0;opacity:0}}",
        f".pk{{opacity:0;animation:pk {cycle}s linear infinite both}}"
        f"@keyframes pk{{0%,{SCAN / cycle * 100:.1f}%{{opacity:0}}{SCAN / cycle * 100 + 3:.1f}%,85%{{opacity:1}}95%,100%{{opacity:0}}}}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.p,.pk{opacity:1}.bar{opacity:0}}",
        "</style>",
        f'<text x="{ox}" y="32" fill="{t["accent"]}" font-size="13px">─ contributions.scan</text>'
        f'<text x="{w - ox}" y="32" fill="{t["dim"]}" text-anchor="end">{total:,} in the last year · '
        "busier days sit at longer wavelengths</text>",
    ]
    for wi, week in enumerate(weeks):  # base layer, then the spectral layer the scanner paints
        for di, day in enumerate(week):
            x, y = ox + wi * pitch, oy + di * pitch
            out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{t["empty"]}"/>')
            lvl = LEVELS.get(day["contributionLevel"], 0)
            if lvl:
                tip = html.escape(f'{day["date"]}: {day["contributionCount"]} contributions')
                out.append(f'<rect class="p" style="animation-delay:{SCAN * wi / n:.2f}s" x="{x}" y="{y}" '
                           f'width="{cell}" height="{cell}" rx="2" fill="#{LEVEL_COLOUR[lvl]}"><title>{tip}</title></rect>')
    # weekly signature: area + line, drawn as the scanner passes
    area = line + f"L{pts[-1][0]:.1f} {sy + sh}L{pts[0][0]:.1f} {sy + sh}Z"
    out.append(f'<path class="pk" d="{area}" fill="url(#fade)"/>')
    out.append(f'<path class="sig" d="{line}" fill="none" stroke="url(#sp)" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<line x1="{ox}" y1="{sy + sh + .5}" x2="{w - ox}" y2="{sy + sh + .5}" stroke="{t["border"]}"/>')
    px_, py_ = pts[pk]
    anchor = "end" if pk > n * 0.7 else "start"
    dx = -8 if anchor == "end" else 8
    out.append(f'<g class="pk"><circle cx="{px_:.1f}" cy="{py_:.1f}" r="3.5" fill="#{ORANGE}"/>'
               f'<text x="{px_ + dx:.1f}" y="{py_ - 6:.1f}" fill="{t["text"]}" text-anchor="{anchor}">peak · week of '
               f'{weeks[pk][0]["date"]} · {weekly[pk]}</text></g>')
    out.append(f'<text x="{ox}" y="{h - 14}" fill="{t["dim"]}">weekly signature</text>')
    # the push-broom
    out.append(f'<g class="bar"><rect x="{ox - 12}" y="{oy - 10}" width="9" height="{sy + sh - oy + 14}" '
               f'fill="{t["scan"]}" opacity=".15"/><rect x="{ox - 8}" y="{oy - 10}" width="2" '
               f'height="{sy + sh - oy + 14}" fill="{t["scan"]}"/></g>')
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------- prism

RAYS = [  # top to bottom, as a real prism spreads them: long wavelengths bend least
    (ORANGE, "Visual informatics", "my master's at NTNU: imaging, hyperspectral data"),
    ("c9a948", "Industrial robotics", "two years programming KUKA and ABB arms"),
    ("6f8a45", "AI agents", "orchestrating coding agents, output verified"),
    ("3f7a86", "Game dev", "simulation games with tiny autonomous people"),
    ("4a5294", "Pixel & voxel art from code", "palettes, low-res pipelines, this profile"),
    ("5b4a8a", "Tool hacks", "like wrapping a Chrome extension for Safari"),
]


def prism(mode):
    """What I'm made of: one beam of white light in, my interests out as a spectrum."""
    t = THEMES[mode]
    w, h = 860, 340
    beam_y = 168
    apex, bl, br = (300, 70), (210, 250), (390, 250)
    entry = (247, beam_y)            # where the beam meets the left face
    exitp = (355, beam_y - 6)        # where the rays leave the right face
    end_x, top, bottom = 520, 62, 282
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="Consolas, Menlo, monospace">',
        "<defs>"
        f'<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["text"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{t["text"]}" stop-opacity=".02"/></linearGradient>'
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5"/></filter>'
        "</defs>",
        "<style>",
        ".beam{stroke-dasharray:260;animation:draw 0.9s ease-out both}"
        "@keyframes draw{from{stroke-dashoffset:260}to{stroke-dashoffset:0}}",
        ".ray{stroke-dasharray:300;animation:draw2 0.7s ease-out both}"
        "@keyframes draw2{from{stroke-dashoffset:300}to{stroke-dashoffset:0}}",
        ".lab{opacity:0;animation:in .6s ease-out both}"
        "@keyframes in{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}",
        ".glass{animation:shine 4s ease-in-out 2.6s infinite}@keyframes shine{50%{opacity:.55}}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.lab{opacity:1}.photon{display:none}}",
        "</style>",
        f'<text x="24" y="32" fill="{t["accent"]}" font-size="13px">─ spectrum.of(jan)</text>',
        # incoming white beam with its glow
        f'<line class="beam" x1="24" y1="{beam_y}" x2="{entry[0]}" y2="{entry[1]}" stroke="{t["text"]}" '
        'stroke-width="6" opacity=".25" filter="url(#glow)"/>',
        f'<line class="beam" x1="24" y1="{beam_y}" x2="{entry[0]}" y2="{entry[1]}" stroke="{t["text"]}" stroke-width="2"/>',
        f'<line class="beam" x1="{entry[0]}" y1="{entry[1]}" x2="{exitp[0]}" y2="{exitp[1]}" stroke="{t["text"]}" '
        'stroke-width="1.5" opacity=".5" style="animation-delay:.6s"/>',
        f'<text x="24" y="{beam_y - 12}" fill="{t["dim"]}" font-size="11px">jan</text>',
    ]
    n = len(RAYS)
    for i, (col, title, sub) in enumerate(RAYS):
        y = top + i * (bottom - top) / (n - 1)
        delay = 1.0 + i * 0.22
        path = f"M{exitp[0]} {exitp[1]}L{end_x} {y:.1f}"
        out.append(f'<path class="ray" style="animation-delay:{delay:.2f}s" d="{path}" stroke="#{col}" '
                   'stroke-width="7" opacity=".25" filter="url(#glow)" fill="none"/>')
        out.append(f'<path class="ray" style="animation-delay:{delay:.2f}s" d="{path}" stroke="#{col}" '
                   'stroke-width="2.2" fill="none"/>')
        # a photon running along each ray, forever
        out.append(f'<circle class="photon" r="2.4" fill="{t["text"]}" opacity="0">'
                   f'<animateMotion path="{path}" dur="{2.2 + i * 0.17:.2f}s" begin="{delay + 0.8:.2f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;.9;.9;0" dur="{2.2 + i * 0.17:.2f}s" begin="{delay + 0.8:.2f}s" '
                   'repeatCount="indefinite"/></circle>')
        out.append(f'<g class="lab" style="animation-delay:{delay + 0.45:.2f}s">'
                   f'<rect x="{end_x + 4}" y="{y - 4:.1f}" width="8" height="8" fill="#{col}"/>'
                   f'<text x="{end_x + 20}" y="{y - 2:.1f}" fill="{t["text"]}" font-size="14px">{html.escape(title)}</text>'
                   f'<text x="{end_x + 20}" y="{y + 14:.1f}" fill="{t["dim"]}" font-size="11px">{html.escape(sub)}</text></g>')
    # the prism on top of the rays' start
    tri = f"M{apex[0]} {apex[1]}L{br[0]} {br[1]}L{bl[0]} {bl[1]}Z"
    out.append(f'<path class="glass" d="{tri}" fill="url(#glass)" stroke="{t["text"]}" stroke-opacity=".55" stroke-width="1.5"/>')
    out.append(f'<text x="{(bl[0] + br[0]) / 2}" y="{bl[1] + 26}" fill="{t["dim"]}" font-size="11px" text-anchor="middle">'
               "↻ this profile repaints itself every morning</text>")
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert lerp_hex(["000000", "ffffff"], 0.5) == "#808080"
    pixels, cols = text_pixels("HI, I'M JAN")
    assert cols * 8 < 800 and len(pixels) > 50
    import re
    svg = header("dark")
    h = int(re.search(r'height="(\d+)"', svg).group(1))
    assert max(float(y) for y in re.findall(r'y="([\d.]+)" font-size="14px"', svg)) + 6 <= h, "tagline clipped"
    fake = [[{"contributionLevel": "NONE", "contributionCount": 0, "date": "2026-01-01"}] * 7] * 53
    fake[0] = [dict(fake[0][0], contributionLevel="FOURTH_QUARTILE", contributionCount=9)] + fake[0][1:]
    assert "<svg" in contributions("dark", fake, 9) and "<svg" in header("light") and "<svg" in prism("dark")
    assert all(len(sub) <= 48 for _, _, sub in RAYS), "subtitle too wide for the card"
