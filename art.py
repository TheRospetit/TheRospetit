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
    w, h, px = 860, 190, 8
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
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>',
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
    out += typed_taglines(t, w, ry + 52)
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
LEVEL_HEIGHT = [2, 16, 32, 52, 80]


def contributions(mode, weeks, total):
    """Last year of contributions as a voxel skyline that rises week by week, then gets scanned."""
    t = THEMES[mode]
    w, h = 860, 300
    s, d = 13, 8  # column pitch, depth step per weekday
    n = len(weeks)
    ox = (w - (n * s + 6 * d)) // 2
    oy = h - 46
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        'font-family="Consolas, Menlo, monospace" font-size="12px">',
        "<style>",
        ".v{transform-box:fill-box;transform-origin:50% 100%;animation:rise .6s cubic-bezier(.2,.8,.3,1.2) both}"
        "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}",
        f".scan{{animation:scan 7s linear 2.2s infinite both}}"
        f"@keyframes scan{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}55%{{opacity:1}}"
        f"60%{{transform:translateX({n * s + 6 * d + 20}px);opacity:0}}100%{{opacity:0}}}}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.scan{opacity:0}}",
        "</style>",
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>',
        f'<text x="24" y="32" fill="{t["accent"]}" font-size="13px">─ Contributions </text>'
        f'<text x="{w - 24}" y="32" fill="{t["dim"]}" text-anchor="end">{total:,} in the last year · '
        "one voxel column per day</text>",
    ]
    for day in range(6, -1, -1):  # back row first; weekday 0 (Sunday) at the front
        for wi, week in enumerate(weeks):
            if day >= len(week):
                continue
            lvl = LEVELS.get(week[day]["contributionLevel"], 0)
            hgt = LEVEL_HEIGHT[lvl]
            col = LEVEL_COLOUR[lvl]
            front = col and "#" + col or t["empty"]
            top = col and shade(col, 1.3) or shade(t["empty"], 1.25 if mode == "dark" else 0.95)
            side = col and shade(col, 0.6) or shade(t["empty"], 0.8 if mode == "dark" else 0.9)
            bx, by = ox + wi * s + (6 - day) * d, oy - (6 - day) * d
            fw = s - 2
            tip = html.escape(f'{week[day]["date"]}: {week[day]["contributionCount"]} contributions')
            out.append(
                f'<g class="v" style="animation-delay:{wi * 0.03 + (6 - day) * 0.02:.2f}s"><title>{tip}</title>'
                f'<path d="M{bx + fw} {by - hgt}L{bx + fw + d} {by - hgt - d}L{bx + fw + d} {by - d}L{bx + fw} {by}Z" fill="{side}"/>'
                f'<path d="M{bx} {by - hgt}L{bx + fw} {by - hgt}L{bx + fw + d} {by - hgt - d}L{bx + d} {by - hgt - d}Z" fill="{top}"/>'
                f'<rect x="{bx}" y="{by - hgt}" width="{fw}" height="{hgt}" fill="{front}"/></g>')
    # scanner sweeping the skyline
    out.append(f'<g class="scan"><rect x="{ox - 14}" y="60" width="12" height="{oy - 50}" fill="{t["scan"]}" opacity="0.12"/>'
               f'<rect x="{ox - 9}" y="60" width="2" height="{oy - 50}" fill="{t["scan"]}" opacity="0.8"/></g>')
    # legend: levels as wavelengths
    lx, ly = 24, h - 18
    out.append(f'<text x="{lx}" y="{ly}" fill="{t["dim"]}">less</text>')
    for i, col in enumerate(LEVEL_COLOUR):
        out.append(f'<rect x="{lx + 38 + i * 16}" y="{ly - 10}" width="12" height="12" fill="{"#" + col if col else t["empty"]}"/>')
    out.append(f'<text x="{lx + 38 + 5 * 16 + 4}" y="{ly}" fill="{t["dim"]}">more · '
               "busier days sit at longer wavelengths</text>")
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert lerp_hex(["000000", "ffffff"], 0.5) == "#808080"
    pixels, cols = text_pixels("HI, I'M JAN")
    assert cols * 8 < 800 and len(pixels) > 50
    fake = [[{"contributionLevel": "NONE", "contributionCount": 0, "date": "2026-01-01"}] * 7] * 53
    assert "<svg" in contributions("dark", fake, 0) and "<svg" in header("light")
