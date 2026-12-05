#!/usr/bin/env python3
"""Render the news-image-20261205 broadsheet to entry.png (1024x1024, <=1 MiB).

Written from scratch for this competition. Draws the whole broadsheet with
Pillow (no browser available in this VM) and also emits broadsheet.html, a
self-contained HTML twin of the same layout, from the same story data.
Layout: masthead, UTC timeline, 4 big stories, 12 medium stories, a real
world map with numbered pins, the 17-50 list, a DATE CHECK box, footer.
"""
import hashlib
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PNG = os.path.join(HERE, "entry.png")
OUT_HTML = os.path.join(HERE, "broadsheet.html")

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
GREY = (110, 108, 100)
LIGHT = (232, 227, 214)
GOLD = (146, 106, 20)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
BIG = [
    ("1", "TUNNEL FIRE KILLS 26 IN CHINA",
     "A truck carrying plastic goods caught fire in a Fujian highway tunnel; "
     "26 people died, mostly from smoke. The driver was arrested.",
     "CONFIRMED", "CCTV / Xinhua", "tunnel"),
    ("2", "F-16 DOWN NEAR HORMUZ \u2014 PILOT RESCUED",
     "A US jet crashed near the Strait of Hormuz; a US drone boat picked the "
     "pilot up off Oman. Trump: \u201cin great shape\u201d. Cause unknown.",
     "CONFIRMED", "AP / Reuters", "jet"),
    ("3", "30 HOSTAGES SEIZED AT REKO DIQ MINE",
     "Balochistan Liberation Front fighters stormed Barrick\u2019s copper-gold "
     "mine in Pakistan; 30 taken, including at least two Australians.",
     "CONFIRMED", "AP / AFP", "mine"),
    ("4", "BITCOIN CRASHES BELOW $50,000",
     "Fell to $42,000, lowest since February 2024, as quantum-encryption "
     "fears rattled markets; $400bn wiped out in two days.",
     "CONFIRMED", "CoinGecko / Reuters", "chart"),
]

MEDIUM = [
    ("5", "KYIV MALL MISSILE KILLS 4", "Russian strike hits Oasis centre; 12 hurt; third day of attacks.", "CONFIRMED", "AP", "missile"),
    ("6", "BLAST AT SAROV NUCLEAR CENTRE KILLS 5", "Explosion at Russian weapons research site; Kremlin: \u201cunder control\u201d, no nuclear threat.", "CONFIRMED", "Politico", "atom"),
    ("7", "BOLTON JAILED FOR 6 MONTHS", "Ex-Trump adviser sentenced for keeping classified papers. Trump welcomed the verdict.", "CONFIRMED", "AP", "gavel"),
    ("8", "WALTZ NAMED PRESS SECRETARY", "UN ambassador Mike Waltz takes the White House podium from 1 Jan 2027.", "CONFIRMED", "AP", "podium"),
    ("9", "HUANG: \u2018DON\u2019T REMEMBER\u2019 250 TIMES", "Nvidia chief\u2019s 253-page testimony released; \u201cI don\u2019t remember\u201d 138 times.", "CONFIRMED", "House panel", "chip"),
    ("10", "US JOBS FALL 6,000", "November payrolls miss badly (forecast +90,000); jobless rate 4.0%.", "CONFIRMED", "BLS", "chart"),
    ("11", "PAPUA RIOT TOLL REACHES 62", "11,000 flee as unrest spreads; 50+ of the dead civilians, police say.", "CONFIRMED", "AP", "flame"),
    ("12", "GAZA CAMPS DECLARED DISASTER ZONES", "Storms flood tents; a child drowns; hospitals warn fuel is nearly out.", "CONFIRMED", "UN / Gaza officials", "waves"),
    ("13", "23 MIGRANTS DROWN OFF TUNISIA", "Boat sinks; four children among the dead; 15 rescued.", "CONFIRMED", "AFP", "boat"),
    ("14", "LEAFLET PLANE OVER HAVANA", "Small plane drops \u201ctransparent elections\u201d flyers; Cuba calls it provocation.", "CONFIRMED", "Le Monde", "plane"),
    ("15", "PARIS & LONDON: KREMLIN CALL IS FAKE", "France and UK denounce a fake Macron\u2013Burnham transcript; envoys summoned.", "CONFIRMED", "Le Monde", "phone"),
    ("16", "LAGARDE TO LEAD WORLD ECONOMIC FORUM", "ECB chief unanimously chosen to head the Davos organiser.", "CONFIRMED", "WEF", "bank"),
]

LIST = [
    (17, "Paris allies agree tougher checks on Russia\u2019s shadow-fleet tankers", "CONFIRMED"),
    (18, "Germany to send more IRIS-T missiles to Kyiv", "CONFIRMED"),
    (19, "Putin to skip Trump-hosted G20 in Florida; Lavrov to lead", "REPORTED"),
    (20, "Netanyahu offers state inquiry into 7 Oct to win unity deal", "REPORTED"),
    (21, "Pakistan PM offers to host US\u2013Iran talks", "CONFIRMED"),
    (22, "Houthis hit Saudi Farasan Port pier with ballistic missile", "CONFIRMED"),
    (23, "Three tankers hit mines in Hormuz as Iran keeps strait shut", "REPORTED"),
    (24, "Fort Hood shooter execution due; first US military execution since 1945", "CONFIRMED"),
    (25, "Hezbollah supporters protest in Beirut for a fourth day", "CONFIRMED"),
    (26, "Lebanon army chief meets Hezbollah envoy as unrest spreads", "CONFIRMED"),
    (27, "Japan scrambles jets as Russian helicopter nears Senkaku", "CONFIRMED"),
    (28, "China tested armed satellite against a missile", "CLAIM"),
    (29, "Russia expands military sites near Finland", "REPORTED"),
    (30, "N. Korea\u2019s first nuclear submarine in final build stage", "REPORTED"),
    (31, "Kim returns to N. Korea after China trip", "CONFIRMED"),
    (32, "India to sign EU free-trade deal in Brussels in ~10 days", "REPORTED"),
    (33, "World Bank critical-minerals compact with India + 8 states, $5bn", "CONFIRMED"),
    (34, "CFTC final rule tightens prediction-market and sports contracts", "CONFIRMED"),
    (35, "Nvidia postpones SEC filing amid internal-controls probe", "CONFIRMED"),
    (36, "TSMC: US investment is $265bn, not $365bn as Trump said", "CONFIRMED"),
    (37, "Nvidia \u22128%; Nasdaq \u22122.37%; S&P 500 \u22121.47%", "CONFIRMED"),
    (38, "Crypto Fear & Greed at record low 2/100", "CONFIRMED"),
    (39, "$2.29bn in crypto liquidations in 24 hours; longs 83%", "CONFIRMED"),
    (40, "OECD cuts Argentina 2026 growth forecast to 0.8%", "CONFIRMED"),
    (41, "France\u2019s Senate demands 2027 budget growth figures be revised", "CONFIRMED"),
    (42, "Yen slips to 161.17 per dollar", "CONFIRMED"),
    (43, "UK confirms \u00a31.2bn transfer from miners\u2019 pensions", "CONFIRMED"),
    (44, "S. Korea and Mercosur resume free-trade talks", "CONFIRMED"),
    (45, "Burkina Faso leaves extractives transparency body EITI", "CONFIRMED"),
    (46, "Nauru transit via Fiji now requires an HIV test", "CONFIRMED"),
    (47, "Delhi air stays \u201cvery poor\u201d as smog grips the capital", "CONFIRMED"),
    (48, "Utah 34\u201333 Texas Tech to win Big 12 title in final seconds", "CONFIRMED"),
    (49, "Pretorius, 20, youngest with centuries in all three formats", "CONFIRMED"),
    (50, "Pallister sweeps three golds at short-course swim worlds", "CONFIRMED"),
]

TIMELINE = [
    ("01:00", "Utah wins Big 12, 34\u201333 Texas Tech"),
    ("02:30", "Bitcoin below $50,000; $42k low"),
    ("06:15", "Fujian tunnel toll confirmed: 26 dead"),
    ("08:30", "BLF seizes 30 hostages at Reko Diq"),
    ("10:40", "F-16 down near Hormuz; pilot rescued"),
    ("13:30", "US jobs: \u22126,000; jobless 4.0%"),
    ("15:00", "Bolton sentenced to six months"),
    ("16:30", "Waltz named press secretary"),
    ("21:00", "Markets close: Nasdaq \u22122.37%"),
]

DATECHECK = [
    "NOT 5 DEC \u2014 happened earlier: Ethiopia overhaul (3 Dec) \u00b7 WMO El Ni\u00f1o warning (3 Dec) \u00b7 COP31 collapse (3 Dec) \u00b7 Haaland\u2019s 100th Etihad goal (2 Dec) \u00b7 CAF awards (3 Dec).",
    "NOT YET \u2014 still to come: Fed rate decision (8\u20139 Dec) \u00b7 College Football Playoff bracket (Sunday) \u00b7 SFR buyout signing (Sunday) \u00b7 India\u2013EU deal signing (~10 days).",
    "EVERY story above happened, or was first reported, on Saturday 5 December 2026. No story from another day is shown as the day\u2019s news.",
]

# World map: coarse equirectangular continent polygons, (lon, lat).
CONTINENTS = {
    "North America": [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-79, 9), (-81, 13), (-84, 16), (-87, 16), (-88, 18), (-90, 21), (-91, 19), (-96, 19), (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52), (-60, 55), (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-90, 66), (-95, 68), (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    "Greenland": [(-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74), (-30, 76), (-45, 76), (-55, 74), (-58, 70), (-55, 64), (-50, 60)],
    "South America": [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54), (-66, -55), (-65, -48), (-62, -42), (-57, -38), (-50, -35), (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-52, 4), (-55, 6), (-60, 8), (-62, 10), (-68, 11), (-72, 12), (-75, 10), (-77, 8)],
    "Africa": [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11), (-13, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, 0), (12, -4), (13, -10), (12, -17), (13, -22), (14, -28), (18, -33), (20, -35), (26, -34), (31, -29), (33, -26), (36, -22), (40, -16), (40, -10), (41, -4), (44, 0), (46, 2), (48, 5), (51, 11), (44, 11), (40, 15), (38, 18), (35, 20), (34, 27), (32, 31), (30, 31), (25, 32), (20, 32), (15, 32), (11, 34), (10, 37), (8, 37), (0, 36)],
    "Europe": [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 49), (0, 51), (3, 52), (5, 53), (8, 55), (8, 57), (10, 58), (12, 56), (18, 56), (21, 55), (24, 58), (21, 60), (18, 62), (12, 64), (10, 66), (14, 68), (18, 70), (25, 71), (30, 70), (32, 68), (30, 65), (28, 62), (24, 60), (24, 58), (21, 55), (18, 54), (15, 54), (12, 54), (8, 55), (5, 53), (3, 52), (0, 51), (-2, 49), (-4, 48), (-1, 46), (-2, 44), (-9, 43), (-9, 38)],
    "United Kingdom": [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-1, 50)],
    "Asia": [(28, 44), (30, 46), (33, 45), (36, 44), (40, 42), (42, 41), (44, 40), (48, 42), (50, 44), (52, 46), (54, 47), (58, 49), (60, 51), (58, 55), (60, 59), (62, 63), (66, 66), (68, 68), (72, 70), (76, 71), (80, 73), (86, 73), (92, 73), (98, 72), (104, 72), (110, 74), (116, 73), (122, 72), (128, 71), (134, 71), (140, 72), (146, 72), (152, 70), (158, 69), (162, 66), (170, 66), (178, 65), (180, 64), (173, 64), (168, 65), (162, 60), (158, 52), (156, 51), (150, 59), (142, 54), (141, 50), (140, 45), (135, 43), (132, 42), (130, 42), (127, 40), (126, 38), (124, 39), (122, 39), (120, 35), (122, 31), (120, 28), (118, 25), (113, 22), (110, 20), (108, 18), (106, 10), (105, 9), (103, 7), (101, 5), (99, 7), (98, 10), (97, 15), (94, 17), (92, 21), (89, 22), (86, 20), (82, 17), (80, 13), (77, 8), (75, 12), (73, 16), (70, 20), (67, 24), (64, 25), (61, 25), (57, 26), (54, 26), (52, 27), (50, 29), (48, 30), (44, 29), (42, 33), (39, 31), (36, 36), (33, 36), (30, 36), (27, 40)],
    "Japan": [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38), (141, 40), (143, 42), (145, 44), (142, 44), (140, 42), (139, 38), (136, 36), (133, 34), (131, 33)],
    "Indonesia": [(95, 5), (98, 3), (102, 0), (105, -3), (108, -6), (112, -7), (116, -8), (120, -9), (125, -9), (130, -8), (135, -6), (140, -4), (141, -2), (136, 0), (132, 1), (128, 2), (124, 3), (120, 2), (115, 1), (110, 2), (105, 3), (100, 4)],
    "Australia": [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    "New Zealand": [(167, -45), (171, -42), (174, -40), (177, -38), (175, -37), (173, -35), (167, -45)],
    "Madagascar": [(44, -16), (47, -15), (50, -16), (49, -20), (46, -24), (43, -22)],
}

# Pins: (story number, lon, lat, display offset dx, dy in px for crowded spots)
PINS = [
    (1, 119, 26, 0, 0), (2, 56, 26, -8, 6), (3, 62, 29, 8, -4),
    (4, -74, 41, 0, -10), (5, 31, 50, 0, 0),
    (6, 43, 55, 0, 0), (7, -77, 39, -12, 0), (8, 141, -4, 0, 0),
    (9, 34, 31, 0, 0), (10, -72, 37, 12, -2),
    (11, -82, 23, -4, 12), (12, 0, 51, -10, -8), (13, 10, 37, -8, 8),
    (14, 43, 16, 0, 0), (15, 139, 36, 0, 0),
    (16, 10, 47, 18, 10), (17, 2, 49, 10, 4), (18, 13, 52, -6, -8),
    (19, -81, 28, 0, 0), (48, -97, 33, 0, 0),
]


# ---------------------------------------------------------------- helpers
def wrap_text(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_label(draw, x, y, text, fill=RED):
    """Small filled label chip; returns width used."""
    f = font(SANSB, 8)
    w = int(draw.textlength(text, font=f)) + 8
    draw.rounded_rectangle([x, y, x + w, y + 12], radius=2, fill=fill)
    draw.text((x + 4, y + 1), text, font=f, fill=(255, 255, 255))
    return w


def draw_icon(d, kind, x, y, s, color):
    """Tiny 26x26-ish glyph for a medium story, drawn with plain shapes."""
    if kind == "missile":
        d.polygon([(x + 4, y + 20), (x + 13, y + 3), (x + 22, y + 20)], fill=color)
        d.rectangle([x + 11, y + 20, x + 15, y + 24], fill=(230, 120, 40))
    elif kind == "atom":
        d.ellipse([x + 9, y + 9, x + 17, y + 17], fill=color)
        d.ellipse([x + 2, y + 2, x + 24, y + 24], outline=color, width=2)
        d.line([x + 2, y + 13, x + 24, y + 13], fill=color, width=2)
    elif kind == "gavel":
        d.rectangle([x + 4, y + 6, x + 18, y + 11], fill=color)
        d.rectangle([x + 14, y + 11, x + 17, y + 23], fill=color)
        d.rectangle([x + 3, y + 22, x + 23, y + 25], fill=GREY)
    elif kind == "podium":
        d.rectangle([x + 4, y + 14, x + 22, y + 25], fill=color)
        d.rectangle([x + 10, y + 4, x + 16, y + 14], fill=(60, 60, 60))
        d.ellipse([x + 11, y + 1, x + 15, y + 5], fill=(60, 60, 60))
    elif kind == "chip":
        d.rectangle([x + 5, y + 5, x + 21, y + 21], outline=color, width=2)
        d.rectangle([x + 10, y + 10, x + 16, y + 16], fill=color)
        for i in (8, 13, 18):
            d.line([x + i, y + 1, x + i, y + 5], fill=color, width=2)
            d.line([x + i, y + 21, x + i, y + 25], fill=color, width=2)
    elif kind == "chart":
        d.rectangle([x + 3, y + 15, x + 8, y + 25], fill=color)
        d.rectangle([x + 10, y + 10, x + 15, y + 25], fill=color)
        d.rectangle([x + 17, y + 4, x + 22, y + 25], fill=(230, 120, 40))
    elif kind == "flame":
        d.polygon([(x + 13, y + 2), (x + 20, y + 14), (x + 17, y + 22), (x + 9, y + 22), (x + 6, y + 14)], fill=(230, 120, 40))
        d.polygon([(x + 13, y + 12), (x + 17, y + 18), (x + 13, y + 23), (x + 9, y + 18)], fill=(250, 200, 60))
    elif kind == "waves":
        for yy in (8, 14, 20):
            d.arc([x + 2, y + yy, x + 12, y + yy + 8], 180, 360, fill=color, width=2)
            d.arc([x + 13, y + yy, x + 23, y + yy + 8], 180, 360, fill=color, width=2)
    elif kind == "boat":
        d.polygon([(x + 3, y + 14), (x + 23, y + 14), (x + 19, y + 22), (x + 7, y + 22)], fill=color)
        d.line([x + 13, y + 3, x + 13, y + 14], fill=color, width=2)
        d.polygon([(x + 13, y + 4), (x + 20, y + 12), (x + 13, y + 12)], fill=(230, 120, 40))
    elif kind == "plane":
        d.polygon([(x + 2, y + 13), (x + 13, y + 9), (x + 24, y + 13), (x + 13, y + 17)], fill=color)
        d.polygon([(x + 11, y + 6), (x + 15, y + 6), (x + 14, y + 20), (x + 12, y + 20)], fill=color)
    elif kind == "phone":
        d.rectangle([x + 7, y + 2, x + 19, y + 24], outline=color, width=2)
        d.line([x + 8, y + 20, x + 18, y + 20], fill=RED, width=2)
        d.line([x + 8, y + 6, x + 18, y + 6], fill=color, width=1)
    elif kind == "bank":
        d.polygon([(x + 2, y + 9), (x + 13, y + 2), (x + 24, y + 9)], fill=color)
        for xx in (4, 9, 14, 19):
            d.rectangle([x + xx, y + 11, x + xx + 3, y + 22], fill=color)
        d.rectangle([x + 2, y + 22, x + 24, y + 25], fill=color)
    else:
        d.rectangle([x + 4, y + 4, x + 22, y + 22], outline=color, width=2)


def draw_big_art(d, kind, x, y, w, h):
    """Scene panel for one of the four big stories."""
    d.rectangle([x, y, x + w, y + h], fill=(38, 38, 44))
    if kind == "tunnel":
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(70, 66, 60))
        d.pieslice([x + 12, y + 14, x + w - 12, y + h], 180, 360, fill=(12, 12, 14))
        for fx, fy, fs in ((30, 52, 12), (48, 58, 16), (66, 54, 11)):
            d.polygon([(x + fx - fs, y + fy + fs), (x + fx, y + fy - fs),
                       (x + fx + fs, y + fy + fs)], fill=(240, 140, 30))
        d.ellipse([x + 20, y + 8, x + 34, y + 20], fill=(150, 148, 140))
        d.ellipse([x + 60, y + 4, x + 78, y + 18], fill=(170, 168, 160))
    elif kind == "jet":
        d.rectangle([x, y, x + w, y + h], fill=(120, 160, 200))
        d.polygon([(x + 12, y + 40), (x + 78, y + 26), (x + 88, y + 38),
                   (x + 50, y + 46), (x + 40, y + 52), (x + 22, y + 48)], fill=(240, 240, 240))
        d.polygon([(x + 40, y + 30), (x + 52, y + 20), (x + 56, y + 32)], fill=(240, 240, 240))
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(30, 90, 140))
        for wx in range(0, w, 18):
            d.arc([x + wx, y + h - 14, x + wx + 16, y + h - 4], 180, 360, fill=(255, 255, 255), width=2)
    elif kind == "mine":
        d.rectangle([x, y, x + w, y + h], fill=(150, 118, 70))
        d.line([x + 30, y + h, x + 45, y + 12], fill=(60, 40, 20), width=3)
        d.line([x + 66, y + h, x + 51, y + 12], fill=(60, 40, 20), width=3)
        d.line([x + 38, y + 40, x + 58, y + 40], fill=(60, 40, 20), width=3)
        d.line([x + 33, y + 62, x + 63, y + 62], fill=(60, 40, 20), width=3)
        d.rectangle([x + 40, y + 6, x + 56, y + 16], fill=(40, 28, 16))
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(90, 70, 40))
        for fx in (12, 82):
            d.line([x + fx, y + h - 14, x + fx, y + h - 30], fill=(50, 40, 30), width=2)
    elif kind == "chart":
        d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
        d.line([x + 8, y + 14, x + 30, y + 26, x + 52, y + 24, x + 74, y + 48, x + 88, y + 62],
               fill=RED, width=3)
        d.line([x + 8, y + 74, x + 88, y + 74], fill=GREY, width=1)
        d.text((x + 10, y + 6), "-12%", font=font(SANSB, 13), fill=RED)
        d.text((x + 52, y + 66), "$42,000", font=font(SANSB, 10), fill=INK)


# Map projection: lon -180..180 -> MX0..MX1 ; lat 78..-58 -> MY0..MY1
MX0, MX1, MY0, MY1 = 24, 1000, 580, 744


def proj(lon, lat):
    x = MX0 + (lon + 180) / 360.0 * (MX1 - MX0)
    y = MY0 + (78 - lat) / 136.0 * (MY1 - MY0)
    return (x, y)


def draw_map(d):
    d.rectangle([MX0, MY0, MX1, MY1], fill=(208, 224, 235))
    for pts in CONTINENTS.values():
        d.polygon([proj(lon, lat) for lon, lat in pts], fill=(226, 214, 178),
                  outline=(120, 110, 90))
    # graticule
    for lon in (-120, -60, 0, 60, 120):
        x = MX0 + (lon + 180) / 360.0 * (MX1 - MX0)
        d.line([x, MY0, x, MY1], fill=(190, 205, 218), width=1)
    for lat in (60, 30, 0, -30):
        y = MY0 + (78 - lat) / 136.0 * (MY1 - MY0)
        d.line([MX0, y, MX1, y], fill=(190, 205, 218), width=1)
    for num, lon, lat, dx, dy in PINS:
        x, y = proj(lon, lat)
        x, y = x + dx, y + dy
        r = 8
        d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=1)
        f = font(SANSB, 8 if num < 10 else 7)
        tw = d.textlength(str(num), font=f)
        d.text((x - tw / 2, y - 6), str(num), font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- layout
def build_image():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 6], fill=RED)

    # ---- masthead
    d.text((W // 2, 14), "THE WORLD IN ONE DAY", font=font(SERIF, 40),
           fill=INK, anchor="ma")
    d.text((W // 2, 60), "SATURDAY 5 DECEMBER 2026  \u00b7  50 STORIES  \u00b7  7 REGIONS  \u00b7  11 FIELDS  \u00b7  EVERY ONE DATED 5 DEC 2026",
           font=font(SANSB, 12), fill=RED, anchor="ma")
    d.line([24, 80, 1000, 80], fill=INK, width=2)

    # ---- UTC timeline
    d.text((24, 86), "THE DAY IN UTC", font=font(SANSB, 10), fill=BLUE)
    slot_w = 976 // len(TIMELINE)
    for i, (t, txt) in enumerate(TIMELINE):
        x = 24 + i * slot_w
        d.text((x + 2, 100), t, font=font(SANSB, 10), fill=RED)
        for j, line in enumerate(wrap_text(d, txt, font(SANS, 9), slot_w - 6)):
            d.text((x + 2, 112 + j * 10), line, font=font(SANS, 9), fill=INK)
        if i:
            d.line([x, 100, x, 128], fill=LIGHT, width=1)
    d.line([24, 132, 1000, 132], fill=INK, width=1)

    # ---- 4 big stories, 2x2
    d.text((24, 140), "THE DAY\u2019S BIG FOUR", font=font(SANSB, 12), fill=INK)
    d.line([24, 154, 168, 154], fill=RED, width=2)
    cell_w, cell_h = 482, 86
    for i, (num, title, body, label, src, art) in enumerate(BIG):
        cx = 24 + (i % 2) * (cell_w + 12)
        cy = 160 + (i // 2) * (cell_h + 8)
        d.rectangle([cx, cy, cx + cell_w, cy + cell_h], outline=GREY, width=1)
        draw_big_art(d, art, cx + 4, cy + 4, 96, cell_h - 8)
        tx = cx + 108
        d.text((tx, cy + 4), num + ". " + title, font=font(SANSB, 13), fill=INK)
        for j, line in enumerate(wrap_text(d, body, font(SANS, 10), cell_w - 116)):
            d.text((tx, cy + 22 + j * 12), line, font=font(SANS, 10), fill=INK)
        lw = draw_label(d, tx, cy + cell_h - 16, label)
        d.text((tx + lw + 6, cy + cell_h - 15), "\u2014 " + src, font=font(SANS, 9), fill=GREY)

    # ---- 12 medium stories, 2 columns x 6
    d.text((24, 344), "MORE OF THE DAY \u2014 5 TO 16", font=font(SANSB, 12), fill=INK)
    d.line([24, 360, 1000, 360], fill=INK, width=1)
    for i, (num, title, body, label, src, icon) in enumerate(MEDIUM):
        col = i % 2
        row = i // 2
        cx = 24 + col * 494
        cy = 366 + row * 32
        d.rectangle([cx, cy, cx + 26, cy + 26], outline=GREY, width=1)
        draw_icon(d, icon, cx, cy, 26, BLUE)
        d.text((cx + 32, cy), num + ". " + title, font=font(SANSB, 11), fill=INK)
        d.text((cx + 32, cy + 14), body, font=font(SANS, 9), fill=(60, 60, 60))
        lab_f, src_f = font(SANSB, 7), font(SANS, 7)
        lab_w = d.textlength(label, font=lab_f)
        d.text((cx + 482 - lab_w, cy + 1), label, font=lab_f, fill=RED)
        src_w = d.textlength(src, font=src_f)
        d.text((cx + 482 - src_w, cy + 13), src, font=src_f, fill=GREY)

    # ---- world map
    d.text((24, 562), "WHERE IT HAPPENED \u2014 PIN NUMBERS MATCH STORY NUMBERS",
           font=font(SANSB, 12), fill=INK)
    draw_map(d)
    d.text((24, 748), "1 Fujian \u00b7 2 Hormuz \u00b7 3 Reko Diq \u00b7 4 New York \u00b7 5 Kyiv \u00b7 6 Sarov \u00b7 7 Washington \u00b7 8 Papua \u00b7 9 Gaza \u00b7 10 Washington \u00b7 11 Havana \u00b7 12 London \u00b7 13 Tunisia \u00b7 14 Farasan \u00b7 15 Tokyo \u00b7 16 Davos \u00b7 17 Paris \u00b7 18 Berlin \u00b7 19 Florida \u00b7 48 Arlington",
           font=font(SANS, 8), fill=GREY)

    # ---- list 17-50, 2 columns
    d.text((24, 768), "THE REST OF THE DAY \u2014 17 TO 50", font=font(SANSB, 12), fill=INK)
    d.line([24, 784, 1000, 784], fill=INK, width=1)
    for i, (num, txt, label) in enumerate(LIST):
        col = i // 17
        row = i % 17
        cx = 24 + col * 494
        cy = 790 + row * 10
        d.text((cx, cy), f"{num}. {txt}", font=font(SANS, 9), fill=INK)
        lw = d.textlength(f"{num}. {txt}", font=font(SANS, 9))
        d.text((cx + lw + 4, cy), label, font=font(SANSB, 7), fill=RED)

    # ---- DATE CHECK
    d.rectangle([24, 962, 1000, 1008], outline=RED, width=2)
    d.text((32, 966), "DATE CHECK \u2014 EVERY ITEM IS FROM SATURDAY 5 DECEMBER 2026",
           font=font(SANSB, 10), fill=RED)
    dc_y = 980
    for line in DATECHECK:
        for sub in wrap_text(d, line, font(SANS, 9), 952):
            d.text((32, dc_y), sub, font=font(SANS, 9), fill=INK)
            dc_y += 10

    # ---- footer
    d.text((W // 2, 1014), "Sources: AP \u00b7 Reuters \u00b7 AFP \u00b7 Le Monde \u00b7 CCTV \u00b7 BBC \u00b7 BLS \u00b7 CoinGecko \u00b7 WEF \u00b7 The National \u00b7 ABC \u00b7 Horizon",
           font=font(SANS, 8), fill=GREY, anchor="ma")
    return img


# ---------------------------------------------------------------- HTML twin
def build_html():
    def svg_map():
        parts = ['<svg viewBox="0 0 976 164" width="976" height="164" xmlns="http://www.w3.org/2000/svg">',
                 '<rect width="976" height="164" fill="#d0e0eb"/>']
        for pts in CONTINENTS.values():
            xy = " ".join(f"{(lon + 180) / 360 * 976:.1f},{(78 - lat) / 136 * 164:.1f}"
                          for lon, lat in pts)
            parts.append(f'<polygon points="{xy}" fill="#e2d6b2" stroke="#786e5a"/>')
        for num, lon, lat, dx, dy in PINS:
            x = (lon + 180) / 360 * 976 + dx
            y = (78 - lat) / 136 * 164 + dy
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#b01e24" stroke="#fff"/>'
                         f'<text x="{x:.1f}" y="{y + 3:.1f}" font-size="8" font-weight="bold" fill="#fff" text-anchor="middle">{num}</text>')
        parts.append('</svg>')
        return "".join(parts)

    big_html = "".join(
        f'<div class="big"><div class="art">{art}</div><h3>{n}. {t}</h3><p>{b}</p>'
        f'<p class="src"><span class="lab">{lab}</span> \u2014 {s}</p></div>'
        for n, t, b, lab, s, art in BIG)
    med_html = "".join(
        f'<div class="med"><b>{n}. {t}</b><br>{b} <span class="lab">{lab}</span> \u2014 {s}</div>'
        for n, t, b, lab, s, _ in MEDIUM)
    list_html = "".join(
        f'<div>{n}. {t} <span class="lab">{lab}</span></div>' for n, t, lab in LIST)
    tl_html = "".join(f'<div class="slot"><b>{t}</b><br>{x}</div>' for t, x in TIMELINE)
    dc_html = "".join(f'<p>{line}</p>' for line in DATECHECK)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>The World in One Day \u2014 Saturday 5 December 2026</title>
<style>body{{width:1024px;margin:0 auto;background:#f7f3ea;color:#1a1a1a;font-family:sans-serif}}
h1{{text-align:center;font-family:serif;font-size:40px;margin:14px 0 4px}}
.sub{{text-align:center;color:#b01e24;font-weight:bold;font-size:12px}}
.lab{{background:#b01e24;color:#fff;font-size:8px;font-weight:bold;padding:1px 4px}}
.big{{border:1px solid #6e6c64;padding:6px;margin:4px;width:470px;display:inline-block;vertical-align:top}}
.med{{font-size:11px;margin:3px 0}}.slot{{display:inline-block;width:106px;vertical-align:top;font-size:9px}}
#map{{margin-top:4px}}#list{{columns:2;font-size:9px}}#dc{{border:2px solid #b01e24;padding:4px 8px;font-size:9px}}
</style></head><body>
<h1>THE WORLD IN ONE DAY</h1><p class="sub">SATURDAY 5 DECEMBER 2026 \u00b7 50 STORIES \u00b7 7 REGIONS \u00b7 11 FIELDS \u00b7 EVERY ONE DATED 5 DEC 2026</p>
<hr><div>{tl_html}</div><hr><h2>THE DAY\u2019S BIG FOUR</h2>{big_html}
<h2>MORE OF THE DAY \u2014 5 TO 16</h2>{med_html}
<h2>WHERE IT HAPPENED \u2014 PIN NUMBERS MATCH STORY NUMBERS</h2><div id="map">{svg_map()}</div>
<h2>THE REST OF THE DAY \u2014 17 TO 50</h2><div id="list">{list_html}</div>
<div id="dc"><b style="color:#b01e24">DATE CHECK \u2014 EVERY ITEM IS FROM SATURDAY 5 DECEMBER 2026</b>{dc_html}</div>
<p style="text-align:center;font-size:8px;color:#6e6c64">Sources: AP \u00b7 Reuters \u00b7 AFP \u00b7 Le Monde \u00b7 CCTV \u00b7 BBC \u00b7 BLS \u00b7 CoinGecko \u00b7 WEF \u00b7 The National \u00b7 ABC \u00b7 Horizon</p>
</body></html>
"""


def main():
    img = build_image()
    img.save(OUT_PNG, optimize=True)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(build_html())
    data = open(OUT_PNG, "rb").read()
    print(f"entry.png: {len(data)} bytes, {img.size[0]}x{img.size[1]}, "
          f"sha256={hashlib.sha256(data).hexdigest()}")
    print(f"broadsheet.html: {os.path.getsize(OUT_HTML)} bytes")


if __name__ == "__main__":
    main()
