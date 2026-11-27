"""Regenerate dark_mode.svg / light_mode.svg: voxel portrait + neofetch-style card with live stats.

Runs daily via GitHub Actions. Stdlib only. Locally: GITHUB_TOKEN=$(gh auth token) python3 update_profile.py
"""
import html
import json
import os
import urllib.request

USER = "TheRospetit"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
W = 50  # info column width in characters

# 48x48 pixel-art portrait (from avatar.png): one letter per palette colour, "." = empty.
PALETTE = {
    "a": "7c7d80", "b": "4a4f57", "c": "2c3236", "d": "1c1b1e", "e": "3b2a22", "f": "5e3a2e",
    "g": "5a3d2b", "h": "8a5a45", "i": "b9826a", "j": "dcae92", "k": "a9a397", "l": "f0cdb2",
    "m": "d3ccba", "n": "4f7a45", "o": "78a05c",
}
PORTRAIT = """
................................................
................................................
................................................
.......................a........................
...................abbccccbbbb..................
..................bcdcdddddcccdca...............
................bcddddddddddccddb...............
...............bcddddddddddddddddc..............
...............cdddddddddddddddddccb............
..............bcddddddddddddddddddccc...........
..............ccddddddddddddddddddddec..........
.............bccddedddedddddddddddddddb.........
............bccddeecdeeedddddddddddddde.........
............bccdeefeeefeddddddddddddddde........
............ccdeefffgfhfedddeeedddddddde........
............cdeefhhhhhhhfeeeeggeddddddde........
............ccchhhiiiiiiifeeefhgdddddddd........
............bdaaiiijiijjiihhhhhhfddddddd........
............bckahhhijjjjjiihhhiihgdddddd........
.............cagedegiijiifeddeghihedddd.........
.............baiihffhijihgeegffghhhdddd.........
.............bkhhhhfhjjihffhihhhfhhdddd.........
.............aifgddfhjjihffgdefhhhhddd..........
.............kjkihhhijjihhhhgfefhihddd..........
.............kljiiiijjjiiiihhhhiiihddd..........
.............mlljjjjmljiiijiijjiiihdde..........
.............mlllljjlljiiijjjjjjiihefhh.........
.............mllljjjljjiiijjjjjjiihehh..........
.............mljjjihiihhihjjjjjjihhhii..........
.............jjjjjihhfeefhijjjiiihhiii..........
..............jjjjjiihhhhiijjiiihhhii...........
..............jiijjiiiiiiiiiiiiihhiii...........
..............jihiiiiiiiiiiiiiiihhii............
..............jjiiiihhhhhffhiiiihh..............
..............kjjjiiiiiihiiiiiihh...............
...............ijjjiiiiiiiiiiihhh...............
...............jjjjjiiiiiiiihhhhf...............
................jjjjjjjiiiiihhhfh...............
................ajjjjjjjiiihhhgfh...............
.................iijjjjiiihffgfhfdd.............
.................ihiiiihhfgggfhieddd............
................dhjhfffggeeghiihddddd...........
................dhjihfggegfhiihddddddd..........
..............bddfjjihhfhhiiiiddddddddnn........
.............bcddgijjiiiiiiiiedddddddnnnnn......
............bcdddfijjjjjjiiifdddddddnnnnnnn.....
..........obccdddgijjjiijiihdddddddnnnnnnnnnn...
.......ooobccddddejjjjjjjjidddddddbnnnnnnnnnonn.
"""

CELL = 8    # voxel size in px
LIFT = 3    # px the top face shifts up-right per height unit
ORIGIN = (25, 40)

PALETTES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "h": "#58a6ff", "k": "#ffa657", "d": "#484f58",
             "v": "#c9d1d9"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "h": "#0969da", "k": "#953800", "d": "#8c959f",
              "v": "#24292f"},
}


def shade(hex_, f):
    return "#" + "".join(f"{min(255, int(int(hex_[i:i + 2], 16) * f)):02x}" for i in (0, 2, 4))


def height(hex_):
    lum = sum(int(hex_[i:i + 2], 16) for i in (0, 2, 4)) / 765
    return 1 + round(2 * lum)  # lighter = closer: the face stands out from hair and clothes


def voxels():
    """Polygons of the portrait as a relief, painted back (top-right) to front (bottom-left)."""
    rows = PORTRAIT.strip("\n").split("\n")
    out = []
    for r, row in enumerate(rows):
        for c in range(len(row) - 1, -1, -1):
            ch = row[c]
            if ch == ".":
                continue
            col = PALETTE[ch]
            h = height(col) * LIFT
            x, y = ORIGIN[0] + c * CELL, ORIGIN[1] + r * CELL + 2 * LIFT
            tx, ty = x + h, y - h
            s = CELL
            out.append(f'<path d="M{x} {y}L{tx} {ty}L{tx} {ty + s}L{x} {y + s}Z" fill="{shade(col, 0.7)}"/>')
            out.append(f'<path d="M{x} {y + s}L{tx} {ty + s}L{tx + s} {ty + s}L{x + s} {y + s}Z" fill="{shade(col, 0.5)}"/>')
            out.append(f'<rect x="{tx}" y="{ty}" width="{s}" height="{s}" fill="#{col}"/>')
    return out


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
        q = "query($u:String!){user(login:$u){contributionsCollection{totalCommitContributions restrictedContributionsCount}}}"
        cc = gh("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}})["data"]["user"]["contributionsCollection"]
        stats["commits"] = f'{cc["totalCommitContributions"] + cc["restrictedContributionsCount"]:,}'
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
        kv("Focus", "Hyperspectral imaging"),
        kv("Previous", "Software engineer @ INSERMA ANOIA"),
        kv("Hardware", "KUKA, ABB robots"),
        kv("IDE", "Claude Code, Godot, Xcode"),
        [],
        kv("Languages.Programming", "C#, GDScript, KRL, RAPID"),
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
        *voxels(),
    ]
    for i, segs in enumerate(info_lines(stats)):
        if segs:
            spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
            out.append(f'<text x="445" y="{55 + i * 19}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    rows = PORTRAIT.strip("\n").split("\n")
    assert len(rows) == 48 and all(len(r) == 48 for r in rows), "portrait must be 48x48"
    assert set("".join(rows)) <= set(PALETTE) | {"."}, "unknown palette letter"
    for line in info_lines({"repos": 0, "stars": 0, "commits": "0", "followers": 0}):
        assert len("".join(t for t, _ in line)) <= W, line


if __name__ == "__main__":
    selfcheck()
    stats = fetch_stats()
    print("stats:", stats)
    for mode in PALETTES:
        with open(f"{mode}_mode.svg", "w", encoding="utf-8") as f:
            f.write(render(mode, stats))
    print("wrote dark_mode.svg, light_mode.svg")
