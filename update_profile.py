"""Regenerate dark_mode.svg / light_mode.svg: voxel hyperspectral cube + neofetch-style card with live stats.

Runs daily via GitHub Actions. Stdlib only. Locally: GITHUB_TOKEN=$(gh auth token) python3 update_profile.py
"""
import html
import json
import os
import urllib.request

import art

USER = "TheRospetit"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
W = 50  # info column width in characters

# Voxel hyperspectral cube: the front face is the image (signed "JR" in the profile orange), the top and
# right faces show the spectral bands going back in depth. The band of that orange is highlighted.
ORANGE = "c97b4a"   # background of the profile picture
N, BANDS = 28, 16   # spatial size and number of spectral bands
CELL, STEP = 9, 6   # voxel size; px each band shifts up-right
ORIGIN = (30, 40 + BANDS * STEP)  # top-left of the front face
# visible to near infrared, muted to match the portrait palette
NM = [400, 430, 460, 485, 505, 525, 545, 565, 580, 595, 610, 630, 655, 690, 750, 850]
SPECTRUM = ["5b4a8a", "4a5294", "3f5a8a", "3f6f8a", "3f7a86", "467a62", "4f7a45", "6f8a45",
            "9a9a45", "c9a948", ORANGE, "b05e40", "9c4a3a", "7e3e36", "6e3030", "4a2a2a"]
HIGHLIGHT = SPECTRUM.index(ORANGE)
FONT = {  # 5x7
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
}


def shade(hex_, f):
    return "#" + "".join(f"{min(255, int(int(hex_[i:i + 2], 16) * f)):02x}" for i in (0, 2, 4))


def noise(*k):
    """Deterministic 0..1 texture, so the SVG only changes when the stats do."""
    h = 2166136261
    for v in k:
        h = ((h ^ (v & 0xFFFFFFFF)) * 16777619) & 0xFFFFFFFF
    return (h % 1000) / 1000


def front_image():
    """N x N hex colours: dark data background with a small "JR" signature in orange, bottom right."""
    img = [["2c3236" if noise(x, y) < 0.7 else "323a40" for x in range(N)] for y in range(N)]
    x0, y0 = N - 2 - 11, N - 2 - 7  # two letters of 5x7 plus a 1-px gap, 2 cells from the corner
    for i, ch in enumerate("JR"):
        for r, row in enumerate(FONT[ch]):
            for c, on in enumerate(row):
                if on == "#":
                    img[y0 + r][x0 + i * 6 + c] = ORANGE
    return img


def poly(points, fill, extra=""):
    d = "M" + "L".join(f"{x:g} {y:g}" for x, y in points) + "Z"
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def cube(label_colour):
    ox, oy = ORIGIN
    out = []
    for b in range(BANDS):  # top and right faces: one stripe per band, back to front
        z = BANDS - 1 - b
        col = SPECTRUM[z]
        boost = 1.25 if z == HIGHLIGHT else 1.0
        sx, sy = z * STEP, -z * STEP
        for x in range(N):  # top face cell (x, band z)
            f = (0.85 + 0.25 * noise(x, z, 1)) * boost
            px, py = ox + x * CELL + sx, oy + sy
            out.append(poly([(px, py), (px + CELL, py), (px + CELL + STEP, py - STEP), (px + STEP, py - STEP)], shade(col, f)))
        for y in range(N):  # right face cell (row y, band z)
            f = (0.6 + 0.2 * noise(y, z, 2)) * boost
            px, py = ox + N * CELL + sx, oy + y * CELL + sy
            out.append(poly([(px, py), (px + STEP, py - STEP), (px + STEP, py - STEP + CELL), (px, py + CELL)], shade(col, f)))
    for y, row in enumerate(front_image()):
        for x, col in enumerate(row):
            out.append(f'<rect x="{ox + x * CELL}" y="{oy + y * CELL}" width="{CELL}" height="{CELL}" fill="#{col}"/>')
    # outline the highlighted band on the top and right faces, and name its wavelength
    z = HIGHLIGHT
    x0, y0 = ox + z * STEP, oy - z * STEP
    top = [(x0, y0), (x0 + N * CELL, y0), (x0 + N * CELL + STEP, y0 - STEP), (x0 + STEP, y0 - STEP)]
    right = [(x0 + N * CELL, y0), (x0 + N * CELL + STEP, y0 - STEP),
             (x0 + N * CELL + STEP, y0 - STEP + N * CELL), (x0 + N * CELL, y0 + N * CELL)]
    stroke = f' class="hl" fill-opacity="0" stroke="{shade(ORANGE, 1.35)}" stroke-width="1.5"'
    out.append(poly(top, "none", stroke))
    out.append(poly(right, "none", stroke))
    lx, ly = x0 + N * CELL + STEP + 8, y0 - STEP + N * CELL + 16
    out.append(f'<text x="{lx}" y="{ly}" fill="{label_colour}" font-size="11px">λ ≈ {NM[HIGHLIGHT]} nm</text>')
    return out


PALETTES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "h": "#58a6ff", "k": "#ffa657", "d": "#484f58",
             "v": "#c9d1d9"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "h": "#0969da", "k": "#953800", "d": "#8c959f",
              "v": "#24292f"},
}


def gh(url, payload=None):
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None)
    req.add_header("Accept", "application/vnd.github+json")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch_stats():
    user = gh(f"https://api.github.com/users/{USER}")
    repos = gh(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    stats = {"repos": user["public_repos"], "followers": user["followers"],
             "stars": sum(r["stargazers_count"] for r in repos), "commits": "-"}
    if TOKEN:  # GraphQL needs a token; without one the commit count stays "-"
        q = ("query($u:String!){user(login:$u){contributionsCollection{totalCommitContributions "
             "restrictedContributionsCount contributionCalendar{totalContributions weeks{contributionDays"
             "{date contributionCount contributionLevel}}}}}}")
        cc = gh("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["contributionsCollection"]
        stats["commits"] = f'{cc["totalCommitContributions"] + cc["restrictedContributionsCount"]:,}'
        cal = cc["contributionCalendar"]
        stats["weeks"] = [w["contributionDays"] for w in cal["weeks"]]
        stats["total"] = cal["totalContributions"]
    return stats


def kv(key, val, width=W):
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def kv2(k1, v1, k2, v2):
    return kv(k1, v1, 24) + [(" | ", "d")] + kv(k2, v2, 23)


def rule(title):
    label = f"─ {title} "
    return [(label, "h"), ("─" * (W - len(label)), "d")]


def info_lines(s):
    return [
        [(f"{USER.lower()}@github ", "h"), ("─" * (W - len(USER) - 8), "d")],
        [],
        kv("OS", "macOS"),
        kv("Host", "NTNU, Norway"),
        kv("Kernel", "Master's student, research assistant"),
        kv("Focus", "Visual informatics, hyperspectral"),
        kv("Previous", "Software engineer @ INSERMA ANOIA"),
        kv("Hardware", "KUKA, ABB robots"),
        kv("IDE", "Claude Code, VS Code, Godot, Xcode"),
        [],
        kv("Languages.Programming", "Python, C++, C#, GDScript"),
        kv("Languages.Robotics", "KRL (KUKA), RAPID (ABB)"),
        kv("Languages.Real", "Spanish, English"),
        kv("Hobbies", "Game dev, AI agents, pixel art"),
        [],
        rule("Contact"),
        kv("LinkedIn", "in/janrubiorico"),
        [],
        rule("GitHub Stats"),
        kv2("Repos", s["repos"], "Stars", s["stars"]),
        kv2("Commits (1y)", s["commits"], "Followers", s["followers"]),
    ]


def render(mode, stats):
    p = PALETTES[mode]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="860" height="460" viewBox="0 0 860 460" '
        'font-family="Consolas, Menlo, monospace" font-size="13px" shape-rendering="crispEdges">',
        f'<rect x="0.5" y="0.5" width="859" height="459" rx="10" fill="{p["bg"]}" stroke="{p["border"]}"/>',
        "<style>.hl{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}</style>",
        *cube(shade(ORANGE, 1.1) if mode == "dark" else "#" + ORANGE),
    ]
    for i, segs in enumerate(info_lines(stats)):
        if segs:
            spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
            out.append(f'<text x="445" y="{55 + i * 19}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert len(SPECTRUM) == len(NM) == BANDS and 590 <= NM[HIGHLIGHT] <= 620 and SPECTRUM[HIGHLIGHT] == ORANGE
    assert all(len(r) == N for r in front_image()) and sum(r.count(ORANGE) for r in front_image()) > 0
    assert ORIGIN[0] + N * CELL + BANDS * STEP < 440, "cube overlaps the info column"
    for line in info_lines({"repos": 0, "stars": 0, "commits": "0", "followers": 0}):
        assert len("".join(t for t, _ in line)) <= W, line


if __name__ == "__main__":
    selfcheck()
    art.selfcheck()
    stats = fetch_stats()
    print("stats:", {k: v for k, v in stats.items() if k != "weeks"})
    for mode in PALETTES:
        files = {f"{mode}_mode.svg": render(mode, stats), f"header_{mode}.svg": art.header(mode)}
        if "weeks" in stats:  # needs a token; without one the old contribution SVGs stay
            files[f"contrib_{mode}.svg"] = art.contributions(mode, stats["weeks"], stats["total"])
        for name, svg in files.items():
            with open(name, "w", encoding="utf-8") as f:
                f.write(svg)
            print("wrote", name)
