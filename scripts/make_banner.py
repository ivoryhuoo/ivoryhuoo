#!/usr/bin/env python3
"""Draws the README's brick-city artwork in the palette of Ivory's City.

    python3 scripts/make_banner.py

writes assets/banner.svg, assets/banner-night.svg, the visit, linkedin and email buttons,
and the Ivory Line map (assets/line/) in assets/.
Colours come from ivoryhuoo.github.io/src/world/palette.ts, so the README matches
the site. Animation is CSS inside the SVG (GitHub strips CSS from the README
itself, but not from an SVG shown as an image), and it stops for visitors who
ask for reduced motion.
"""
from __future__ import annotations

import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
W, H = 1200, 300
GROUND = 232  # where buildings stand
ROAD_TOP, ROAD_BOT = 250, 274

# palette.ts, plus the minifig in Character.tsx and the night sky in daylight.ts
P = dict(
    sky="#A9DBF5", night="#0E1A33", navy="#1F2A44",
    grass="#58AB3E", leaf="#2F8A3B", leaf2="#47A83F",
    stone="#C9CCD1", path="#A7ABB1", white="#F3F1EA", tan="#DCC48E",
    red="#C8372D", teal="#5DB3A0", gold="#E8B828", brown="#7A4B2A",
    dark="#3B3F45", interior="#2A2F3A", glass="#8FD0F5",
    concrete="#8E949C", concreteDark="#4A4F57", roofGrey="#6F757D", steel="#B8BEC6",
    rack="#1C1F24", ledBlue="#3FA9F5", ledGreen="#46E08A", beacon="#FF4B3E",
    terracotta="#C96B43", roofTeal="#3E8E7E", cork="#C9A26B",
    noteBlue="#8CC8F2", noteGreen="#A6E08A", noteYellow="#FFE07A",
    signPink="#E2609C", pink="#E86FA5", balloonPink="#FF8CC0", blush="#F6C1D1",
    yellow="#F6C42B", duck="#FFD84A",
    arcadePurple="#2B1E4A", neonPink="#FF4FA3", neonCyan="#3FE8F5",
    postRed="#B8452F", dirt="#9C7A54", cone="#F28C28", runway="#4A4F57",
    uiPink="#FFC2DD", ink="#1B1020",
    skin="#EFC7A2", hair="#141418", shirt="#F29AB8", shirtTrim="#E07FA2",
    pants="#1C1C21", belt="#0E0E10",
    skyEdge="#7DBFE6", yellowEdge="#D9A514",  # bottom edges of the LinkedIn / Email buttons
)


def mix(a: str, b: str, t: float) -> str:
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


# --------------------------------------------------------------- pixel font
# 5x7 glyphs, so titles read like the site's Press Start 2P without loading a
# font (an SVG shown as an <img> can't fetch one).
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "01010", "01010", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ",": ["00000", "00000", "00000", "00000", "00100", "00100", "01000"],
    "·": ["00000", "00000", "00000", "00100", "00000", "00000", "00000"],
    # LinkedIn "in" badge: the letters are holes, so the button colour shows through
    "▣": ["1111111", "1011111", "1111111", "1010011", "1010101", "1010101", "1111111"],
    # envelope with its flap
    "✉": ["0000000", "1111111", "1100011", "1010101", "1001001", "1000001", "1111111"],
    "▶": ["01000", "01100", "01110", "01111", "01110", "01100", "01000"],
    " ": ["00000"] * 7,
    # digits and the rest, for the contribution stats (assets/contributions.svg)
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "%": ["11000", "11001", "00010", "00100", "01000", "10011", "00011"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
}


def text_width(s: str, px: float) -> float:
    return len(s) * 6 * px - px


def pixel_text(s: str, x: float, y: float, px: float, fill: str) -> str:
    """One <path> of squares: crisp at any zoom, and no font needed."""
    d = []
    for i, ch in enumerate(s):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    d.append(f"M{x + (i * 6 + c) * px:g} {y + r * px:g}h{px:g}v{px:g}h-{px:g}z")
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def pixel_disc(cx: float, cy: float, r: int, fill: str, step: int = 4) -> str:
    """A circle built from 4 px brick rows."""
    rows = []
    for y in range(-r, r, step):
        mid = y + step / 2
        half = round(((r * r - mid * mid) ** .5) / step) * step
        if half > 0:
            rows.append(f'<rect x="{cx - half:g}" y="{cy + y:g}" width="{2 * half:g}" height="{step}"/>')
    return f'<g fill="{fill}">{"".join(rows)}</g>'


# ----------------------------------------------------------------- helpers
class Scene:
    def __init__(self, night: bool):
        self.night = night
        self.parts: list[str] = []

    def c(self, name: str) -> str:
        """A palette colour, dimmed towards the night sky after dark."""
        col = P.get(name, name)
        return mix(col, P["night"], 0.42) if self.night else col

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill, extra="") -> None:
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{self.c(fill)}"{extra}/>')

    def bricks(self, x, y, w, h, fill) -> None:
        """A wall: solid colour with running-bond mortar lines over it."""
        self.rect(x, y, w, h, fill)
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="url(#bond)"/>')

    def studs(self, x, y, w, fill, pitch=10) -> None:
        """A row of studs sitting on top of a brick at height y."""
        n = max(1, int(w // pitch))
        off = x + (w - n * pitch) / 2 + (pitch - 6) / 2
        for i in range(n):
            sx = off + i * pitch
            self.rect(sx, y - 3, 6, 3, fill)
            self.add(f'<rect x="{sx:g}" y="{y - 3:g}" width="2" height="3" fill="#fff" opacity=".35"/>')

    def window(self, x, y, w, h, lit=True) -> None:
        if self.night:
            self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{P["noteYellow"] if lit else P["interior"]}"/>')
        else:
            self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{P["glass"]}"/>')
            self.add(f'<rect x="{x + 2:g}" y="{y + 2:g}" width="3" height="{h - 4:g}" fill="#fff" opacity=".55"/>')


# --------------------------------------------------------------- buildings
def sky(s: Scene, rnd: random.Random) -> None:
    if s.night:
        s.add('<rect width="1200" height="300" fill="url(#sky)"/>')
        for i in range(70):
            x, y = rnd.uniform(8, W - 8), rnd.uniform(6, 170)
            size = rnd.choice([2, 2, 2, 3])
            cls = ' class="twinkle"' if i % 4 == 0 else ""
            delay = f' style="animation-delay:{rnd.uniform(0, 3):.1f}s"' if cls else ""
            s.add(f'<rect{cls}{delay} x="{x:.0f}" y="{y:.0f}" width="{size}" height="{size}" fill="#FFF6D8" opacity="{rnd.uniform(.5, 1):.2f}"/>')
        # a brick moon
        s.add(pixel_disc(1080, 46, 20, P["noteYellow"]))
        s.add(pixel_disc(1092, 38, 18, mix(P["night"], P["navy"], .12)))
    else:
        s.add('<rect width="1200" height="300" fill="url(#sky)"/>')
        for cx, cy, sc in [(250, 120, 1), (760, 40, 0.8), (1030, 150, 1.1)]:
            s.add(f'<g class="drift"><g transform="translate({cx} {cy}) scale({sc})" fill="#fff" opacity=".9">'
                  '<rect x="0" y="12" width="96" height="16"/><rect x="16" y="0" width="40" height="14"/>'
                  '<rect x="48" y="4" width="32" height="10"/></g></g>')


def airport(s: Scene) -> None:
    # terminal
    s.bricks(18, 192, 120, 40, "white")
    s.rect(14, 186, 128, 6, "steel")
    s.studs(14, 186, 128, "steel")
    for i in range(5):
        s.window(26 + i * 22, 200, 16, 14, lit=i != 3)
    s.rect(62, 216, 20, 16, "dark")
    # control tower
    s.bricks(108, 140, 22, 52, "stone")
    s.rect(100, 124, 38, 16, "dark")
    s.window(103, 127, 32, 10)
    s.rect(98, 118, 42, 6, "white")
    s.studs(98, 118, 42, "white")
    s.rect(117, 106, 4, 10, "dark")
    s.add(f'<rect class="blink" x="115" y="101" width="8" height="6" fill="{P["beacon"]}"/>')


def data_centre(s: Scene) -> None:
    s.bricks(160, 168, 138, 64, "concrete")
    s.rect(156, 160, 146, 8, "roofGrey")
    s.studs(156, 160, 146, "roofGrey")
    # server racks seen through the glass, each with blinking LEDs
    for i in range(4):
        x = 170 + i * 31
        s.rect(x, 178, 24, 40, "rack")
        for j in range(5):
            col = P["ledGreen"] if (i + j) % 3 else P["ledBlue"]
            delay = ((i * 5 + j) * 0.37) % 2
            s.add(f'<rect class="led" style="animation-delay:{delay:.2f}s" x="{x + 4}" y="{182 + j * 7}" width="4" height="3" fill="{col}"/>')
            s.add(f'<rect x="{x + 11}" y="{182 + j * 7}" width="9" height="3" fill="{P["concreteDark"]}"/>')
    s.rect(160, 222, 138, 10, "concreteDark")
    # rooftop antenna with beacon
    s.rect(280, 134, 3, 26, "steel")
    s.add(f'<rect class="blink" style="animation-delay:.6s" x="277" y="129" width="9" height="6" fill="{P["beacon"]}"/>')


def arcade(s: Scene) -> None:
    s.bricks(318, 170, 112, 62, "arcadePurple")
    s.rect(312, 150, 124, 22, "arcadePurple")
    s.studs(312, 150, 124, "arcadePurple")
    # marquee: neon border, pixel lettering
    s.add(f'<rect class="neon" x="316" y="153" width="116" height="16" fill="none" stroke="{P["neonPink"]}" stroke-width="2"/>')
    s.add(pixel_text("ARCADE", 374 - text_width("ARCADE", 2) / 2, 154, 2, P["neonCyan"]))
    # cabinets in the window, door
    for i, col in enumerate(["neonPink", "neonCyan"]):
        s.rect(328 + i * 66, 182, 20, 30, "rack")
        s.add(f'<rect class="led" style="animation-delay:{i * .5}s" x="{331 + i * 66}" y="186" width="14" height="10" fill="{P[col]}"/>')
    s.rect(362, 196, 24, 36, "rack")
    s.add(f'<rect x="362" y="196" width="24" height="36" fill="none" stroke="{P["neonPink"]}" stroke-width="2"/>')


def city_hall(s: Scene) -> None:
    cx = 600
    # dome (drawn first, the pediment overlaps its drum)
    s.rect(cx - 1.5, 30, 3, 30, "dark")
    s.add(f'<g class="flag"><path d="M{cx + 1.5} 31 h26 l-6 7 l6 7 h-26z" fill="{s.c("signPink")}"/></g>')
    s.rect(cx - 5, 56, 10, 6, "gold")
    for i, (w, y) in enumerate([(28, 62), (46, 70), (62, 78), (74, 86)]):
        s.rect(cx - w / 2, y, w, 8, "teal")
        s.add(f'<rect x="{cx - w / 2:g}" y="{y}" width="{w}" height="2" fill="#fff" opacity=".18"/>')
    s.rect(cx - 41, 94, 82, 6, "tan")
    s.bricks(cx - 38, 100, 76, 20, "white")
    for i in range(3):
        s.window(cx - 26 + i * 20, 104, 12, 12)
    # stepped pediment, alternating white and tan like the site
    for i, w in enumerate([210, 160, 110, 60]):
        y = 144 - i * 8
        s.rect(cx - w / 2, y, w, 8, "tan" if i % 2 else "white")
    s.studs(cx - 30, 120, 60, "white")
    # red studded roof plate
    s.rect(cx - 110, 152, 220, 8, "red")
    s.add(f'<rect x="{cx - 110}" y="152" width="220" height="2" fill="#fff" opacity=".2"/>')
    # body
    s.bricks(cx - 96, 160, 192, 58, "white")
    s.rect(cx - 96, 160, 192, 6, "tan")
    s.rect(cx - 96, 210, 192, 8, "tan")
    s.window(cx - 84, 176, 18, 22)
    s.window(cx + 66, 176, 18, 22)
    # double doors
    s.rect(cx - 14, 186, 28, 32, "brown")
    s.rect(cx - 1, 186, 2, 32, "dark")
    s.rect(cx - 5, 202, 3, 3, "gold")
    s.rect(cx + 2, 202, 3, 3, "gold")
    # portico columns
    for x in (-62, -44, -26, 26, 44, 62):
        s.rect(cx + x - 6, 166, 12, 5, "tan")
        s.rect(cx + x - 4, 171, 8, 40, "white")
        s.add(f'<rect x="{cx + x - 4}" y="171" width="2" height="40" fill="#000" opacity=".08"/>')
        s.rect(cx + x - 6, 206, 12, 5, "tan")
    # platform and steps
    s.rect(cx - 112, 218, 224, 6, "stone")
    s.rect(cx - 60, 224, 120, 4, "stone")
    s.rect(cx - 66, 228, 132, 4, "stone")
    s.add(f'<rect x="{cx - 112}" y="218" width="224" height="2" fill="#fff" opacity=".3"/>')
    # hedges
    for x in (cx - 108, cx + 86):
        s.rect(x, 206, 22, 12, "leaf")
        s.studs(x, 206, 22, "leaf")


def community_centre(s: Scene) -> None:
    s.bricks(752, 180, 124, 52, "terracotta")
    for i, w in enumerate([136, 112, 88]):
        s.rect(814 - w / 2, 172 - i * 8, w, 8, "roofTeal")
    s.studs(814 - 44, 156, 88, "roofTeal")
    s.window(762, 190, 18, 16)
    s.window(848, 190, 18, 16)
    s.rect(800, 200, 28, 32, "brown")
    # cork board with sticky notes by the door
    s.rect(764, 212, 26, 16, "cork")
    for i, col in enumerate(["noteBlue", "noteYellow", "noteGreen"]):
        s.rect(767 + i * 8, 215 + (i % 2) * 4, 6, 6, col)
    s.window(838, 212, 28, 12)


def wedding_garden(s: Scene) -> None:
    # hedges
    s.rect(890, 214, 112, 18, "leaf")
    s.studs(890, 214, 112, "leaf")
    # stepped white arch with flowers
    s.rect(912, 160, 10, 54, "white")
    s.rect(970, 160, 10, 54, "white")
    for i, w in enumerate([84, 64, 40]):
        s.rect(946 - w / 2, 160 - i * 8, w, 8, "white")
    for x, y in [(908, 162), (918, 150), (934, 142), (952, 142), (968, 150), (978, 162), (910, 186), (978, 186)]:
        s.rect(x, y, 6, 6, "balloonPink")
        s.rect(x + 2, y + 2, 2, 2, "blush")
    # balloons, bobbing
    for x, col, d in [(1000, "balloonPink", 0), (1012, "duck", .8), (992, "blush", 1.6)]:
        s.add(f'<g class="bob" style="animation-delay:{d}s">'
              f'<rect x="{x}" y="132" width="12" height="14" fill="{s.c(col)}"/>'
              f'<rect x="{x + 2}" y="128" width="8" height="4" fill="{s.c(col)}"/>'
              f'<rect x="{x + 5}" y="146" width="1" height="68" fill="{s.c("dark")}"/></g>')


def post_office(s: Scene) -> None:
    s.bricks(1024, 186, 66, 46, "postRed")
    s.rect(1020, 178, 74, 8, "white")
    s.studs(1020, 178, 74, "white")
    s.rect(1041, 194, 32, 20, "white")
    s.add(f'<path d="M1041 194 l16 11 l16 -11" fill="none" stroke="{s.c("postRed")}" stroke-width="2"/>')
    s.rect(1048, 218, 18, 14, "brown")


def construction(s: Scene) -> None:
    # half-built wall
    s.bricks(1110, 204, 60, 28, "blush")
    s.bricks(1110, 196, 36, 8, "blush")
    s.studs(1146, 204, 24, "blush")
    s.studs(1110, 196, 36, "blush")
    # crane
    s.rect(1176, 70, 6, 162, "yellow")
    for y in range(78, 230, 12):
        s.add(f'<path d="M1176 {y} l6 6" stroke="{s.c("dark")}" stroke-width="1"/>')
    s.rect(1100, 66, 96, 6, "yellow")
    s.rect(1182, 72, 12, 10, "dark")
    # Cable and load rise together. The cable is drawn 30 px (the hoist travel) longer at the top,
    # and a fixed clip at the jib's underside (y=72) cuts off whatever would show above it. A plain
    # translate plus a static clip renders the same everywhere, unlike scaleY with transform-box.
    s.add('<clipPath id="below-jib"><rect x="1100" y="72" width="40" height="80"/></clipPath>')
    s.add(f'<g clip-path="url(#below-jib)"><g class="hoist">'
          f'<rect x="1121" y="42" width="1" height="94" fill="{s.c("dark")}"/>'
          f'<rect x="1112" y="136" width="20" height="8" fill="{s.c("signPink")}"/></g></g>')
    # cones
    for x in (1094, 1196):
        s.add(f'<path d="M{x - 4} 232 l4 -12 l4 12z" fill="{s.c("cone")}"/>')


def tree(s: Scene, x: float, h: int = 3) -> None:
    s.rect(x - 3, GROUND - 16, 6, 16, "brown")
    for i in range(h):
        w = 26 - i * 6
        s.rect(x - w / 2, GROUND - 16 - (i + 1) * 9, w, 9, "leaf2" if i % 2 else "leaf")


def street(s: Scene, rnd: random.Random) -> None:
    s.rect(0, GROUND, W, ROAD_TOP - GROUND, "grass")
    s.studs(0, GROUND, W, "grass", pitch=12)
    s.rect(0, ROAD_TOP, W, ROAD_BOT - ROAD_TOP, "runway" if s.night else "path")
    for x in range(10, W, 48):
        s.add(f'<rect x="{x}" y="{(ROAD_TOP + ROAD_BOT) // 2 - 1}" width="24" height="3" fill="#fff" opacity=".7"/>')
    s.rect(0, ROAD_BOT, W, H - ROAD_BOT, "grass")
    s.add(f'<rect x="0" y="{ROAD_BOT}" width="{W}" height="{H - ROAD_BOT}" fill="url(#studs)"/>')
    # street lamps: glow after dark
    for x in (470, 720):
        if s.night:
            s.add(f'<circle cx="{x + 3.5}" cy="{GROUND - 30}" r="34" fill="url(#glow)"/>')
        s.rect(x + 2, GROUND - 34, 3, 34, "dark")
        s.add(f'<rect x="{x - 2}" y="{GROUND - 40}" width="11" height="6" fill="{P["noteYellow"] if s.night else s.c("steel")}"/>')


def minifig() -> str:
    """Ivory's minifig (Character.tsx colours), walking right along the road."""
    p = P
    return f'''<g class="walk"><g transform="translate(0 {ROAD_TOP + 12})"><g class="stride">
  <g class="leg back"><rect x="-1" y="-12" width="5" height="12" fill="{p["pants"]}"/><rect x="-1" y="-2" width="7" height="2" fill="{p["belt"]}"/></g>
  <g class="arm back"><rect x="-2" y="-26" width="4" height="11" fill="{p["shirtTrim"]}"/><rect x="-2" y="-16" width="4" height="3" fill="{p["skin"]}"/></g>
  <rect x="-6" y="-14" width="12" height="3" fill="{p["belt"]}"/>
  <path d="M-6 -14 L6 -14 L5 -27 L-5 -27 Z" fill="{p["shirt"]}"/>
  <rect x="-5" y="-25" width="10" height="2" fill="{p["shirtTrim"]}"/>
  <rect x="2" y="-22" width="2" height="2" fill="#fff"/><rect x="2" y="-18" width="2" height="2" fill="#fff"/>
  <rect x="-2" y="-29" width="4" height="2" fill="{p["skin"]}"/>
  <rect x="-5" y="-38" width="10" height="9" fill="{p["skin"]}"/>
  <rect x="2" y="-35" width="2" height="2" fill="#1E1E24"/>
  <rect x="3" y="-32" width="2" height="1" fill="#1E1E24"/>
  <rect x="0" y="-33" width="2" height="1" fill="{p["pink"]}" opacity=".6"/>
  <path d="M-6 -40 h10 v4 h-5 v8 h-5 z" fill="{p["hair"]}"/>
  <g class="leg front"><rect x="-4" y="-12" width="5" height="12" fill="{p["pants"]}"/><rect x="-4" y="-2" width="7" height="2" fill="{p["belt"]}"/></g>
  <g class="arm front"><rect x="-2" y="-26" width="4" height="11" fill="{p["shirt"]}"/><rect x="-2" y="-16" width="4" height="3" fill="{p["skin"]}"/></g>
</g></g></g>'''


def plane(s: Scene) -> str:
    beacon = f'<rect class="blink" x="-2" y="-2" width="4" height="4" fill="{P["beacon"]}"/>' if s.night else ""
    return f'''<g class="fly"><g>
  <rect x="0" y="0" width="58" height="10" fill="{s.c("white")}"/>
  <rect x="58" y="2" width="6" height="7" fill="{s.c("white")}"/>
  <rect x="2" y="-12" width="10" height="12" fill="{s.c("red")}"/>
  <rect x="20" y="8" width="22" height="5" fill="{s.c("steel")}"/>
  <rect x="14" y="3" width="36" height="3" fill="{P["noteYellow"] if s.night else P["glass"]}"/>
  {beacon}
</g></g>'''


CSS = """
.walk{animation:walk 26s linear infinite}
@keyframes walk{from{transform:translateX(-40px)}to{transform:translateX(1240px)}}
.stride{animation:bob .5s steps(2) infinite}
@keyframes bob{50%{transform:translateY(-1px)}}
.leg,.arm{transform-box:fill-box;transform-origin:50% 0}
.leg.front,.arm.back{animation:swing .5s ease-in-out infinite alternate}
.leg.back,.arm.front{animation:swing .5s ease-in-out infinite alternate-reverse}
@keyframes swing{from{transform:rotate(28deg)}to{transform:rotate(-28deg)}}
.fly{animation:fly 18s linear infinite}
@keyframes fly{0%{transform:translate(-90px,150px) rotate(-6deg)}100%{transform:translate(1300px,-10px) rotate(-6deg)}}
.blink{animation:blink 1.4s steps(1) infinite}
@keyframes blink{50%{opacity:.15}}
.led{animation:led 1.1s steps(1) infinite}
@keyframes led{30%{opacity:.25}60%{opacity:1}}
.neon{animation:led 2.4s steps(1) infinite}
.twinkle{animation:twinkle 3s ease-in-out infinite}
@keyframes twinkle{50%{opacity:.15}}
.drift{animation:drift 30s ease-in-out infinite alternate}
@keyframes drift{to{transform:translateX(40px)}}
.bob{animation:balloon 2.6s ease-in-out infinite alternate}
@keyframes balloon{to{transform:translateY(-5px)}}
.hoist{animation:hoist 4s ease-in-out infinite alternate}
@keyframes hoist{to{transform:translateY(-30px)}}
.flag{transform-box:fill-box;transform-origin:0 50%;animation:flag 1.2s ease-in-out infinite alternate}
@keyframes flag{to{transform:scaleX(.82)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.walk{transform:translateX(456px)}.fly{transform:translate(860px,60px) rotate(-6deg)}}
"""


def banner(night: bool) -> str:
    rnd = random.Random(7)
    s = Scene(night)
    sky(s, rnd)
    title_fill, shadow, sub = (P["white"], P["pink"], P["uiPink"]) if night else (P["ink"], P["balloonPink"], P["dark"])
    title = "IVORY'S CITY"
    s.add(pixel_text(title, 36 + 4, 20 + 4, 6, shadow))
    s.add(pixel_text(title, 36, 20, 6, title_fill))
    s.add(pixel_text("EVERYTHING I'VE BUILT, IN ONE CITY", 38, 76, 2, sub))
    s.add(plane(s))
    airport(s)
    tree(s, 150)
    data_centre(s)
    tree(s, 310, 2)
    arcade(s)
    tree(s, 452)
    city_hall(s)
    tree(s, 745)
    community_centre(s)
    wedding_garden(s)
    post_office(s)
    construction(s)
    street(s, rnd)
    s.add(minifig())
    top, bottom = (P["night"], P["navy"]) if night else (P["sky"], "#D9F0FB")
    mortar = "#000" if not night else "#000"
    label = "Ivory's City at night" if night else "Ivory's City"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t" shape-rendering="crispEdges">
<title id="t">{label}: a brick-built city skyline with an airport, Data Centre, Arcade, City Hall, Community Centre, Wedding Garden, Post Office and construction site, and a minifig walking down the street</title>
<style>{CSS}</style>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{P["noteYellow"]}" stop-opacity=".45"/><stop offset="1" stop-color="{P["noteYellow"]}" stop-opacity="0"/></radialGradient>
<pattern id="bond" width="24" height="12" patternUnits="userSpaceOnUse">
<path d="M0 .5H24M0 6.5H24M6.5 0V6M18.5 6V12" stroke="{mortar}" stroke-opacity=".13" stroke-width="1" fill="none"/>
</pattern>
<pattern id="studs" width="12" height="9" patternUnits="userSpaceOnUse">
<rect x="3" y="3" width="6" height="3" fill="#000" opacity=".12"/><rect x="3" y="3" width="2" height="2" fill="#fff" opacity=".25"/>
</pattern>
</defs>
{chr(10).join(s.parts)}
</svg>
'''


def lego_button(label: str, aria: str, face: str, edge: str, *, px: float, h: int, pad: int,
                edge_h: int, rx: int, stud: tuple[int, int, int, int], total_h: int | None = None) -> str:
    """A brick with studs on top and a thick darker bottom edge. total_h adds transparent space
    above it, so smaller buttons share the Visit button's height and line up along the bottom."""
    sw, sh, pitch, margin = stud
    w = round(text_width(label, px) + 2 * pad)
    full = total_h or h + sh
    top = full - h - sh  # transparent space above the studs
    studs = "".join(
        f'<rect x="{x}" y="{top}" width="{sw}" height="{sh}" fill="{face}"/><rect x="{x}" y="{top}" width="{sw // 3}" height="{sh}" fill="#fff" opacity=".4"/>'
        for x in range(margin, w - margin, pitch)
    )
    y = top + sh
    hi = 3 if edge_h >= 6 else 2  # highlight strip along the top face
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {full}" width="{w}" height="{full}" role="img" aria-label="{aria}" shape-rendering="crispEdges">
<title>{aria}</title>
{studs}
<rect x="0" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{edge}"/>
<rect x="0" y="{y}" width="{w}" height="{h - edge_h}" rx="{rx}" fill="{face}"/>
<rect x="{rx}" y="{y + 3}" width="{w - 2 * rx}" height="{hi}" fill="#fff" opacity=".35"/>
{pixel_text(label, pad, y + (h - edge_h - 7 * px) / 2, px, P["ink"])}
</svg>
'''


VISIT_H = 46 + 6  # face + studs; the small buttons are padded up to this height


def visit_button() -> str:
    return lego_button("▶ VISIT THE CITY", "Visit the city", P["balloonPink"], P["signPink"],
                       px=2.5, h=46, pad=28, edge_h=6, rx=4, stud=(12, 6, 24, 16))


def small_button(label: str, aria: str, face: str, edge: str) -> str:
    """Smaller than Visit so it stays the main button, but the same total height."""
    return lego_button(label, aria, face, edge, px=2, h=36, pad=18, edge_h=5, rx=3,
                       stud=(10, 5, 20, 12), total_h=VISIT_H)


def linkedin_button() -> str:
    return small_button("▣ LINKEDIN", "LinkedIn", P["sky"], P["skyEdge"])


def email_button() -> str:
    return small_button("✉ EMAIL", "Email", P["yellow"], P["yellowEdge"])

# ---- the Ivory Line: a subway-style map of the city, one SVG per station --------------------
# GitHub can't make parts of one image clickable, so each station is its own image. They share
# one size and the line runs edge to edge, so placed side by side they join up into one line.
# Labels alternate above and below the line, so a label is free to spread over its neighbours'
# slots (their own labels are on the other side). Each SVG draws the parts of its neighbours'
# labels that fall inside it; side by side, the pieces join up. That keeps every station to two
# lines of text (name, caption) at a readable size while all ten fit across a README.
STATIONS = [  # (name, caption)
    ("City Hall", "About & Contact"),
    ("Data Centre", "Internships"),
    ("Product Studio", "Case Studies"),
    ("Arcade", "Side Projects"),
    ("Campus", "Schools & Thesis"),
    ("Community Centre", "Clubs & Leadership"),
    ("Events Garden", "Events Planned"),
    ("Airport", "Travels"),
    ("Post Office", "Email & Resume"),
    ("Construction Site", "What's New"),
]
STATION_W, STATION_H, LINE_Y = 80, 84, 42
NAME_PX, CAP_PX = 11.5, 9.5
FONT_STACK = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace("'", "&#39;")


def _label(j: int, offset: float) -> str:
    """Station j's name and caption, drawn in the SVG whose left edge is `offset` px after
    station j's. Odd stations (1st, 3rd, ...) sit above the line, even ones below. The two
    ends of the line hang their labels inwards so nothing runs off the edge of the map."""
    name, cap = STATIONS[j]
    if j == 0:
        x, anchor = 2 - offset, "start"
    elif j == len(STATIONS) - 1:
        x, anchor = STATION_W - 2 - offset, "end"
    else:
        x, anchor = STATION_W / 2 - offset, "middle"
    if j % 2 == 0:  # above: caption nearest the line
        yn, yc = LINE_Y - 29.5, LINE_Y - 17
    else:  # below: name nearest the line
        yn, yc = LINE_Y + 26, LINE_Y + 37.5
    return (f'<text class="n" x="{x:g}" y="{yn:g}" text-anchor="{anchor}">{_esc(name)}</text>'
            f'<text class="c" x="{x:g}" y="{yc:g}" text-anchor="{anchor}">{_esc(cap)}</text>')


def station(i: int) -> str:
    """Station i (0-based), plus the pieces of its neighbours' labels that reach into it."""
    name, cap = STATIONS[i]
    first, last = i == 0, i == len(STATIONS) - 1
    cx, cy = STATION_W / 2, LINE_Y
    text = "".join(_label(j, (i - j) * STATION_W) for j in (i - 1, i, i + 1) if 0 <= j < len(STATIONS))
    # the line: edge to edge, except the two ends of the whole line, which stop short with a round cap
    x0 = cx - 24 if first else -1
    x1 = cx + 24 if last else STATION_W + 1
    label = f"{name} · {cap}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {STATION_W} {STATION_H}" width="{STATION_W}" height="{STATION_H}" role="img" aria-label="{_esc(label)}">
<title>{_esc(label)}</title>
<style>
text{{font-family:{FONT_STACK}}}
.n{{font-size:{NAME_PX}px;font-weight:700;fill:#1F2328}}
.c{{font-size:{CAP_PX}px;fill:#59636E}}
@media (prefers-color-scheme:dark){{.n{{fill:#F0F6FC}}.c{{fill:#9198A1}}}}
</style>
<line x1="{x0:g}" y1="{cy}" x2="{x1:g}" y2="{cy}" stroke="{P["pink"]}" stroke-width="8" stroke-linecap="{"round" if first or last else "butt"}"/>
<circle cx="{cx:g}" cy="{cy}" r="6.5" fill="#fff" stroke="{P["ink"]}" stroke-width="2.5"/>
{text}
</svg>
'''


def line_label() -> str:
    """The Ivory Line's name sign: white pixel letters on a box in the line's pink. A strip of
    transparent space on the left lines its edge up with the round start of the line below
    (the cap sits at x=12 of the first 80 px station). A strip on top (drop) lowers the box's
    centre to meet the small <sub> text beside it, which GitHub nudges below the baseline."""
    label, px, pad_x, pad_y, indent, drop = "IVORY LINE", 2, 8, 5, 12, 5
    tw, th = text_width(label, px), 7 * px
    bw, bh = round(tw + 2 * pad_x), th + 2 * pad_y
    w, h = indent + bw, drop + bh
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Ivory Line">
<title>Ivory Line</title>
<rect x="{indent}" y="{drop}" width="{bw}" height="{bh}" rx="3" fill="{P["pink"]}"/>
<g shape-rendering="crispEdges">{pixel_text(label, indent + pad_x, drop + pad_y, px, "#fff")}</g>
</svg>
'''

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "banner.svg").write_text(banner(False), encoding="utf-8")
    (OUT / "banner-night.svg").write_text(banner(True), encoding="utf-8")
    (OUT / "visit-button.svg").write_text(visit_button(), encoding="utf-8")
    (OUT / "linkedin-button.svg").write_text(linkedin_button(), encoding="utf-8")
    (OUT / "email-button.svg").write_text(email_button(), encoding="utf-8")
    line = OUT / "line"
    line.mkdir(exist_ok=True)
    (line / "ivory-line-label.svg").write_text(line_label(), encoding="utf-8")
    for i in range(len(STATIONS)):
        (line / f"station-{i + 1:02d}.svg").write_text(station(i), encoding="utf-8")
    print("wrote", ", ".join(p.name for p in sorted(OUT.glob("*.svg"))), "and", len(list(line.glob("*.svg"))), "line SVGs")
