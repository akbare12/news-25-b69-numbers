#!/usr/bin/env python3
"""Render news-image-20261125, NUMBERS variant (b69). Draws 1024x1024 PNG.
All facts are for Wednesday 25 November 2026, verified from Reuters/AP/BBC/
Xinhua/Korea Exchange via the bounty kanon. No network at render time."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (245, 240, 230)
NAVY = (16, 32, 64)
RED = (192, 0, 32)
GREEN = (0, 110, 60)
TEAL = (0, 110, 110)
INK = (20, 20, 26)
GREY = (110, 110, 118)
LIGHT = (232, 226, 214)
GOLD = (176, 132, 0)
ORANGE = (200, 90, 0)

FD = "/usr/share/fonts/truetype/dejavu/"

def font(name, size):
    return ImageFont.truetype(FD + name, size)

SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def text(d, x, y, s, fnt, fill=INK, maxw=None, lh=None, anchor_left=True,
         max_lines=None):
    if maxw is None:
        d.text((x, y), s, font=fnt, fill=fill)
        return y + (lh or fnt.size + 4)
    lines = wrap(d, s, fnt, maxw)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + " \u2026", font=fnt) > maxw:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + " \u2026"
    yy = y
    for ln in lines:
        d.text((x, yy), ln, font=fnt, fill=fill)
        yy += lh or fnt.size + 3
    return yy

def chip(d, x, y, letter, color):
    """Certainty chip: single letter C / R / CL in a coloured box."""
    w = 30 if letter == "CL" else 20
    d.rounded_rectangle([x, y, x + w, y + 18], radius=3, fill=color)
    d.text((x + w / 2, y + 1), letter, font=BOLD(11), fill=(255, 255, 255),
           anchor="ma")
    return w

CHIPCOL = {"C": GREEN, "R": NAVY, "CL": RED}

def badge_num(d, x, y, n, r=14):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    d.text((x + r, y + r - 1), str(n), font=BOLD(15), fill=(255, 255, 255),
           anchor="mm")

def big_num_badge(d, x, y, s, w):
    """Large red number band inside a scene strip (NUMBERS angle)."""
    d.rectangle([x, y, x + w, y + 44], fill=NAVY)
    d.text((x + w / 2, y + 22), s, font=BOLD(24), fill=(255, 210, 60),
           anchor="mm")

# ---------------- DATA: 50 stories, 10 regions ----------------
# Regions: GLOBAL 2, EAST ASIA 13, MIDDLE EAST 7, LATIN AMERICA 5,
# OCEANIA 4, NORTH AMERICA 13, SOUTHEAST ASIA 1, AFRICA 3,
# SOUTH ASIA 1, EUROPE 1  (total 50)
REGIONS = [("GLOBAL", 2, NAVY), ("EAST ASIA", 13, RED),
           ("MID EAST", 7, ORANGE), ("LATIN AMER", 5, GREEN),
           ("OCEANIA", 4, TEAL), ("N AMERICA", 13, (90, 60, 140)),
           ("SE ASIA", 1, (0, 130, 90)), ("AFRICA", 3, (150, 100, 0)),
           ("S ASIA", 1, (160, 40, 90)), ("EUROPE", 1, (60, 90, 160))]

NUMBERS = [("-6.16%", "KOSPI FALLS\nWEDNESDAY"),
           ("20%", "NEW US TARIFF\nON CHINA"),
           ("31", "DEAD IN CAIRO\nTANKER FIRE"),
           ("76", "HOSTAGES FREED\nIN CARTAGENA"),
           ("9,500", "LBS OF LEAD AZIDE\nBLOWN UP, IOWA"),
           ("$740m", "AUSTRALIA AID\nTO SOLOMONS")]

UTC = [("00:18", "Shenzhou-24 lifts off"),
       ("03:56", "Shenzhou docks Tiangong"),
       ("06:30", "Cartagena hostages freed"),
       ("06:35", "Crew enters station"),
       ("15:00", "Iowa blast: 9,500 lbs"),
       ("17:00", "Cairo tanker fire")]

HEROES = [
    dict(n=1, cert="C", kick="WASHINGTON · TRADE", big="20%",
         head="Trump hits 14 partners with new tariffs",
         deck="China faces 20%, EU 15%, Vietnam 20%, India 17% after an "
              "8-month Section 301 probe. Duties could start in January.",
         why="WHY IT MATTERS: The widest US tariff salvo of the year, "
             "a day before Thanksgiving.",
         src="Reuters · USTR", scene="tariff"),
    dict(n=2, cert="C", kick="SEOUL · MARKETS", big="-6.16%",
         head="Kospi crashes 6.2% as AI-chip rout spreads",
         deck="Kospi closes 4,697.51, down 308.52. Samsung -9.87%, "
              "SK Hynix -11.05%; circuit breaker trips at 09:08.",
         why="WHY IT MATTERS: One day wipes out the 6% rally of the day "
             "before; Asia's chip boom meets a tariff shock.",
         src="Korea Exchange · Reuters", scene="chart"),
    dict(n=3, cert="C", kick="JIUQUAN · SPACE", big="1ST",
         head="First foreign astronaut boards Tiangong",
         deck="Shenzhou-24 launches 08:18 Beijing time. Pakistan's "
              "Muhammad Zeeshan Ali, 40, joins Tang Hongbo and Wu Yi.",
         why="WHY IT MATTERS: China's station opens to the world; "
             "Islamabad's first astronaut reaches orbit.",
         src="Xinhua · Reuters", scene="rocket"),
]

CARDS = [
    dict(n=4, cert="C", kick="GAZA CITY", big="4 DEAD",
         head="Israel kills Hamas security chief and family",
         deck="Col. Abuelouf, his wife and two daughters, 15 and 13, die "
              "in a strike on Shati camp.",
         src="Reuters", scene="city"),
    dict(n=5, cert="C", kick="CAIRO", big="31 DEAD",
         head="Fuel tanker explodes on Cairo ring road",
         deck="At least 31 killed, 21 hurt; fire spreads to 27 vehicles. "
              "39 ambulances sent.",
         src="AP · CNN", scene="fire"),
    dict(n=6, cert="C", kick="CARTAGENA", big="76 FREED",
         head="All 76 supermarket hostages freed unharmed",
         deck="Troops storm the Exito store after an 18-hour siege; "
              "1 captor killed, 4 arrested.",
         src="Reuters · BBC", scene="store"),
    dict(n=7, cert="C", kick="CANBERRA", big="$740m",
         head="Australia signs security treaty with Solomons",
         deck="$740m over 10 years; Australia becomes the islands' "
              "primary security partner.",
         src="pm.gov.au · Reuters", scene="treaty"),
    dict(n=8, cert="C", kick="IOWA, USA", big="9,500 LBS",
         head="Army blows up 5 tons of toxic explosive",
         deck="Entire US stockpile of lead azide detonated at Middletown. "
              "EPA reads 0.0 lead after.",
         src="AP", scene="blast"),
    dict(n=9, cert="R", kick="MADRID", big="90 DAYS",
         head="Abrego Garcia lands in Spain a free man",
         deck="Flown out of the US on 24 Nov, he arrives in Madrid: "
              "\"this time I am leaving with my freedom.\"",
         src="Reuters · CNN", scene="plane"),
    dict(n=10, cert="C", kick="NEW YORK", big="100TH",
         head="Macy's parade postponed for first time ever",
         deck="The 100th Thanksgiving parade moves to Saturday 28 Nov as "
              "a nor'easter brings 50-65 mph gusts.",
         src="Reuters · AP", scene="parade"),
    dict(n=11, cert="R", kick="WASHINGTON", big="+4.3%",
         head="US economy grows 4.3% in Q3",
         deck="GDP revised sharply up; core inflation 3.3%. Consumer "
              "confidence at a near 2-year high.",
         src="Reuters", scene="chart"),
    dict(n=12, cert="R", kick="BOGOR", big="9 DEAD",
         head="9 dead, 17 trapped in flooded gold mine",
         deck="26 miners caught in a 100-metre shaft at Pongkor since "
              "Monday night; 11 escaped.",
         src="AP · Reuters", scene="mine"),
    dict(n=13, cert="R", kick="BLUE NILE, SUDAN", big="19 DEAD",
         head="RSF drone strikes kill 19 civilians",
         deck="Reported Wednesday by Emergency Lawyers: 6 women among the "
              "dead, 20 wounded.",
         src="Reuters", scene="city"),
]

# ALSO items 14-50: (number, certainty, headline, source)
ALSO = [
    (14, "R", "S&P 500 closes down 0.25% on tariff day", "Reuters"),
    (15, "C", "US puts 10% tariff on Brazil's Embraer jets", "Reuters"),
    (16, "R", "Higher duties on out-of-quota Brazilian sugar", "Reuters"),
    (17, "CL", "China tariff could rise to 40% if truce fails", "USTR"),
    (18, "C", "US-China trade truce expires 10 January", "Reuters"),
    (19, "C", "USTR tariff hearing set for 25 January", "USTR"),
    (20, "C", "Taiwan Taiex falls 4.8% in chip rout", "Reuters"),
    (21, "C", "Japan Nikkei drops 2.8%", "Reuters"),
    (22, "C", "Kospi circuit breaker trips at 09:08", "Korea Exchange"),
    (23, "C", "Foreign investors sell \u20a91.95tn of Kospi shares", "Reuters"),
    (24, "C", "Kospi at lowest since 13 January", "Korea Exchange"),
    (25, "C", "Samsung closes at 170,700 won, -9.87%", "Korea Exchange"),
    (26, "C", "SK Hynix closes at 1,030,000 won, -11.05%", "Korea Exchange"),
    (27, "C", "Shenzhou-24 docks at 11:56 Beijing time", "Xinhua"),
    (28, "C", "Ali stays 5-10 days, returns on Shenzhou-23", "Xinhua"),
    (29, "C", "China's 18th crewed spaceflight", "Xinhua"),
    (30, "C", "Tang Hongbo makes his 3rd Tiangong visit", "Xinhua"),
    (31, "C", "Wu Yi flies to space for the first time", "Xinhua"),
    (32, "R", "Second Gaza strike hits Karama, 1 killed", "Reuters"),
    (33, "R", "IDF: Abuelouf planned attacks, broke ceasefire", "IDF"),
    (34, "C", "Cairo fire: 39 ambulances, 21 injured", "Egypt Health Min."),
    (35, "R", "Cairo cause disputed: cable fell, or driver lost control", "Al-Ahram"),
    (36, "C", "Cairo tanker owned by a private contractor", "AP"),
    (37, "C", "Cartagena: 1 captor killed, 4 suspects arrested", "Police"),
    (38, "C", "Cartagena airport flights briefly diverted", "Reuters"),
    (39, "C", "Solomons treaty bars any foreign military base", "pm.gov.au"),
    (40, "C", "Solomons aid: $670m grants + $70m loans", "DFAT"),
    (41, "R", "2022 China security pact will not be renewed", "Reuters"),
    (42, "C", "Iowa: residents within 20 miles told to shelter", "AP"),
    (43, "C", "Iowa blast date changed 3 times; court lifted hold", "AP"),
    (44, "R", "Abrego Garcia: stay in Spain is temporary", "Lawyer"),
    (45, "R", "Abrego Garcia may seek US return later", "Lawyer"),
    (46, "C", "Macy's winds: 30-40 mph, gusts 50-65 mph", "NWS"),
    (47, "C", "Mayor Mamdani to miss Saturday parade", "AP"),
    (48, "R", "US consumer confidence at near 2-year high", "Reuters"),
    (49, "R", "Fed's favoured core inflation 3.3%", "Reuters"),
    (50, "R", "Sudan: 6 women among 19 dead, 20 wounded", "Emergency Lawyers"),
]

LEFT_OUT = ("Tue 24 Nov: Huawei guilty verdict in Brooklyn \u00b7 PIF Tower "
            "drone strike, 11 hurt \u00b7 Hamas security chief Naeem Abu Nahel "
            "killed \u00b7 Shanghai chief Chen Jining probed \u00b7 Mon 23 Nov: "
            "Jensen Huang reinstated as Nvidia CEO")

# ---------------- SCENES (flat vector drawings) ----------------
def scene(d, kind, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 235))
    if kind == "tariff":
        d.rectangle([x, y + h - 26, x + w, y + h], fill=(120, 140, 160))
        for i, bh in enumerate([18, 30, 24, 38, 28]):
            bx = x + 14 + i * 34
            d.rectangle([bx, y + h - 26 - bh, bx + 24, y + h - 26],
                        fill=RED if i == 3 else NAVY)
        d.rectangle([x + 8, y + 8, x + 60, y + 26], fill=(255, 255, 255))
        d.text((x + 34, y + 17), "20%", font=BOLD(13), fill=RED, anchor="mm")
        d.text((x + w - 10, y + 12), "14 PARTNERS", font=BOLD(11),
               fill=NAVY, anchor="ra")
    elif kind == "chart":
        pts = [(x + 10, y + 14), (x + 50, y + 26), (x + 90, y + 18),
               (x + 130, y + 34), (x + 170, y + h - 12)]
        d.line(pts, fill=RED, width=4)
        for px, py in pts:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED)
        d.text((x + 10, y + h - 18), "-6.16%", font=BOLD(13), fill=RED)
    elif kind == "rocket":
        d.ellipse([x + w - 52, y + 8, x + w - 12, y + 48], fill=(250, 220, 120))
        d.ellipse([x + w - 46, y + 14, x + w - 18, y + 42], fill=(240, 180, 60))
        bx, by = x + 26, y + h - 34
        d.polygon([(bx, by - 26), (bx + 12, by - 8), (bx + 24, by - 26),
                   (bx + 24, by + 6), (bx, by + 6)], fill=NAVY)
        d.polygon([(bx + 8, by + 6), (bx + 16, by + 6), (bx + 12, by + 20)],
                  fill=(255, 140, 0))
        d.text((x + 10, y + 10), "TIANGONG", font=BOLD(11), fill=NAVY)
    elif kind == "city":
        for i, bh in enumerate([26, 40, 32, 46]):
            bx = x + 10 + i * 40
            d.rectangle([bx, y + h - bh, bx + 30, y + h], fill=NAVY)
            for wy in range(y + h - bh + 5, y + h - 4, 9):
                d.rectangle([bx + 5, wy, bx + 12, wy + 5], fill=(255, 220, 90))
        d.ellipse([x + w - 34, y + 6, x + w - 10, y + 30], fill=(250, 220, 120))
    elif kind == "fire":
        d.rectangle([x, y + h - 20, x + w, y + h], fill=(60, 60, 60))
        d.rectangle([x + 20, y + h - 34, x + 70, y + h - 20], fill=NAVY)
        d.polygon([(x + 30, y + h - 34), (x + 40, y + 8), (x + 48, y + h - 34)],
                  fill=(255, 140, 0))
        d.polygon([(x + 52, y + h - 34), (x + 62, y + 16), (x + 70, y + h - 34)],
                  fill=RED)
        d.text((x + w - 8, y + 10), "31", font=BOLD(18), fill=RED, anchor="ra")
    elif kind == "store":
        d.rectangle([x + 14, y + 10, x + w - 14, y + h - 10], fill=(255, 255, 255),
                    outline=GREEN, width=3)
        d.rectangle([x + 14, y + 10, x + w - 14, y + 26], fill=GREEN)
        d.text((x + w / 2, y + 18), "EXITO", font=BOLD(11), fill=(255, 255, 255),
               anchor="mm")
        for i in range(3):
            d.rectangle([x + 26 + i * 44, y + 30, x + 52 + i * 44, y + h - 6],
                        fill=(180, 210, 180))
    elif kind == "treaty":
        d.rectangle([x + 30, y + 12, x + w - 30, y + h - 12], fill=(255, 255, 255),
                    outline=NAVY, width=2)
        d.line([x + 40, y + 24, x + w - 40, y + 24], fill=GREY, width=2)
        d.line([x + 40, y + 32, x + w - 50, y + 32], fill=GREY, width=2)
        d.line([x + 40, y + 40, x + w - 44, y + 40], fill=GREY, width=2)
        d.ellipse([x + w / 2 - 8, y + h - 26, x + w / 2 + 8, y + h - 10],
                  fill=RED)
    elif kind == "blast":
        cx, cy = x + w / 2, y + h / 2 + 4
        for r, col in [(26, (255, 200, 60)), (18, (255, 140, 0)), (10, RED)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        d.rectangle([x, y + h - 8, x + w, y + h], fill=(90, 80, 70))
    elif kind == "plane":
        d.polygon([(x + 16, y + h / 2), (x + w - 20, y + h / 2 - 10),
                   (x + w - 8, y + h / 2), (x + w - 20, y + h / 2 + 10)],
                  fill=NAVY)
        d.polygon([(x + w / 2, y + h / 2 - 6), (x + w / 2 + 16, y + h / 2 - 22),
                   (x + w / 2 + 22, y + h / 2 - 6)], fill=NAVY)
        d.line([x + 8, y + h - 10, x + w - 8, y + h - 10], fill=GREY, width=2)
    elif kind == "parade":
        d.ellipse([x + 20, y + 8, x + 90, y + h - 8], fill=(250, 200, 60))
        d.ellipse([x + 70, y + 8, x + 140, y + h - 8], fill=RED)
        d.text((x + w - 10, y + 12), "100th", font=BOLD(12), fill=NAVY,
               anchor="ra")
    elif kind == "mine":
        d.rectangle([x, y + h - 22, x + w, y + h], fill=(120, 100, 70))
        d.rectangle([x + 40, y + 8, x + 90, y + h - 22], fill=(60, 60, 60))
        d.ellipse([x + 58, y + 16, x + 72, y + 30], fill=(255, 220, 90))
        d.line([x + 20, y + 14, x + 40, y + 22], fill=GREY, width=2)
        d.line([x + 90, y + 14, x + 110, y + 22], fill=GREY, width=2)

# ---------------- WORLD MAP (equirectangular, rough continents) ----------------
# (lon, lat) boxes approximating continents, drawn as blobs.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 48), (-120, 34), (-105, 22), (-95, 16),
     (-85, 12), (-80, 26), (-75, 40), (-70, 45), (-60, 47), (-55, 60),
     (-70, 62), (-95, 69), (-125, 71), (-160, 70)],  # N America
    [(-80, 10), (-60, 8), (-50, 0), (-45, -10), (-55, -25), (-65, -35),
     (-70, -50), (-75, -35), (-80, -5)],  # S America
    [(-10, 36), (0, 43), (10, 44), (20, 40), (30, 36), (35, 30), (28, 38),
     (20, 45), (5, 50), (-5, 48), (-10, 43)],  # Europe
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (48, 5), (40, -5), (35, -20), (30, -30), (20, -35), (15, -25),
     (12, -10), (9, 4), (-8, 5)],  # Africa
    [(35, 30), (45, 40), (55, 38), (60, 25), (70, 20), (78, 8), (85, 20),
     (92, 22), (100, 8), (105, 2), (110, -5), (115, -10), (120, -25),
     (130, -30), (140, -35), (150, -38), (140, -25), (135, -12), (130, 0),
     (125, 10), (120, 25), (115, 35), (105, 40), (95, 45), (85, 55),
     (75, 60), (65, 68), (55, 68), (45, 68), (35, 65), (30, 60), (40, 45)],
    # Asia (rough)
    [(113, -22), (120, -20), (130, -15), (140, -10), (147, -40), (135, -35),
     (125, -32), (115, -33), (113, -28)],  # Australia
]
PINS = [(1, -95, 38), (2, 126, 38), (3, 116, 40), (4, 35, 31), (5, 31, 30),
        (6, -75, 10), (7, 150, -25), (8, -93, 42), (9, -4, 40), (10, -74, 41),
        (11, -77, 39), (12, 107, -7), (13, 33, 12)]

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 234, 240),
                outline=NAVY, width=1)
    def proj(lon, lat):
        return (x + (lon + 180) / 360 * w, y + (90 - lat) / 180 * h)
    for cont in CONTINENTS:
        d.polygon([proj(lo, la) for lo, la in cont], fill=(170, 185, 200))
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=BOLD(9), fill=(255, 255, 255),
               anchor="mm")

# ---------------- PAGE ----------------
def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Kicker bar
    d.rectangle([0, 0, W, 23], fill=NAVY)
    d.text((8, 12), "THE WORLD IN ONE DAY", font=BOLD(11),
           fill=(255, 255, 255), anchor="lm")
    d.text((W - 8, 12), "50 STORIES \u00b7 10 REGIONS \u00b7 EVERY ONE DATED "
           "WEDNESDAY 25 NOVEMBER 2026", font=BOLD(11), fill=(255, 255, 255),
           anchor="rm")
    # Masthead
    d.text((8, 30), "Wednesday 25 November 2026", font=SERIF(46), fill=NAVY)
    d.line([8, 96, W - 8, 96], fill=NAVY, width=2)
    # Sub-kicker
    d.text((8, 106), "Trump tariffs hit 14 partners  \u00b7  Kospi crashes "
           "6.2%  \u00b7  First foreign astronaut boards Tiangong",
           font=BOLD(14), fill=RED)
    # NUMBERS strip (the NUMBERS angle: six biggest numbers, red, 34 px)
    d.text((8, 128), "THE NUMBERS", font=BOLD(12), fill=NAVY)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = 8 + i * 169
        d.text((cx, 150), num, font=BOLD(32), fill=RED)
        text(d, cx, 186, lab, BOLD(10), fill=INK, maxw=160, lh=12)
    d.line([8, 214, W - 8, 214], fill=GREY, width=1)
    # UTC strip
    d.rounded_rectangle([8, 220, 150, 240], radius=3, fill=NAVY)
    d.text((79, 230), "WEDNESDAY IN UTC", font=BOLD(10),
           fill=(255, 255, 255), anchor="mm")
    for i, (hh, ev) in enumerate(UTC):
        cx = 168 + i * 142
        d.text((cx, 224), hh, font=BOLD(12), fill=GOLD)
        d.text((cx, 238), ev, font=SANS(9), fill=INK)
    # Region bar
    x = 8
    total_w = W - 16
    for name, cnt, col in REGIONS:
        seg = total_w * cnt / 50
        d.rectangle([x, 248, x + seg - 1, 268], fill=col)
        if seg > 60:
            d.text((x + seg / 2, 258), f"{name} {cnt}", font=BOLD(9),
                   fill=(255, 255, 255), anchor="mm")
        x += seg
    # Region labels for small segments, below bar in one line
    d.text((8, 272), "GLOBAL 2 \u00b7 EAST ASIA 13 \u00b7 MID EAST 7 \u00b7 "
           "LATIN AMER 5 \u00b7 OCEANIA 4 \u00b7 N AMERICA 13 \u00b7 SE ASIA 1 "
           "\u00b7 AFRICA 3 \u00b7 S ASIA 1 \u00b7 EUROPE 1",
           font=BOLD(9), fill=GREY)
    # Heroes: 3 panels, y 282-478
    hw, gap = 328, 12
    for i, hv in enumerate(HEROES):
        hx = 8 + i * (hw + gap)
        d.rectangle([hx, 282, hx + hw, 478], outline=NAVY, width=1)
        scene(d, hv["scene"], hx + 1, 283, hw - 2, 42)
        big_num_badge(d, hx + 1, 283, hv["big"], hw - 2)
        badge_num(d, hx + 6, 330, hv["n"])
        chip(d, hx + hw - 36, 330, hv["cert"], CHIPCOL[hv["cert"]])
        d.text((hx + 8, 352), hv["kick"], font=BOLD(11), fill=RED)
        yy = text(d, hx + 8, 366, hv["head"], BOLD(19), fill=INK,
                  maxw=hw - 16, lh=21, max_lines=2)
        yy = text(d, hx + 8, yy + 2, hv["deck"], SANS(11), fill=INK,
                  maxw=hw - 16, lh=13, max_lines=2)
        text(d, hx + 8, yy + 2, hv["why"], BOLD(10), fill=NAVY,
             maxw=hw - 16, lh=12, max_lines=2)
        d.text((hx + 8, 466), hv["src"], font=SANS(9), fill=GREY)
    # Cards: 5 x 2, y 484-620 and 624-760
    cw, ch, cgap = 196, 136, 8
    for idx, cd in enumerate(CARDS):
        row, col = divmod(idx, 5)
        cx = 8 + col * (cw + cgap)
        cy = 484 + row * (ch + 4)
        d.rectangle([cx, cy, cx + cw, cy + ch], outline=NAVY, width=1)
        scene(d, cd["scene"], cx + 1, cy + 1, cw - 2, 40)
        big_num_badge(d, cx + 1, cy + 1, cd["big"], cw - 2)
        badge_num(d, cx + 5, cy + 44, cd["n"], r=12)
        chip(d, cx + cw - 34, cy + 46, cd["cert"], CHIPCOL[cd["cert"]])
        d.text((cx + 6, cy + 70), cd["kick"], font=BOLD(10), fill=RED)
        text(d, cx + 6, cy + 82, cd["head"], BOLD(13), fill=INK,
             maxw=cw - 12, lh=13, max_lines=2)
        text(d, cx + 6, cy + 108, cd["deck"], SANS(8), fill=INK,
             maxw=cw - 12, lh=9, max_lines=2)
        d.text((cx + 6, cy + ch - 9), cd["src"], font=SANS(8), fill=GREY)
    # Bottom: map left, ALSO right (3 columns x 13 rows)
    d.text((8, 766), "WHERE IT HAPPENED \u2014 pins carry story numbers 1\u201313",
           font=BOLD(11), fill=NAVY)
    d.text((352, 766), "ALSO ON WEDNESDAY 25 NOVEMBER \u2014 STORIES 14\u201350",
           font=BOLD(11), fill=NAVY)
    draw_map(d, 8, 782, 336, 150)
    # ALSO three columns, one line per item, C/R/CL letter up front
    for j, item in enumerate(ALSO):
        n, cert, head, src = item
        col = j // 13
        row = j % 13
        ax = 352 + col * 220
        ay = 782 + row * 11
        d.text((ax, ay), f"{n}.", font=BOLD(8), fill=RED)
        d.text((ax + 17, ay), cert, font=BOLD(8), fill=CHIPCOL[cert])
        hx = ax + 17 + (20 if cert == "CL" else 13)
        htxt = head
        while htxt and d.textlength(htxt, font=SANS(8)) > (216 - (hx - ax)):
            htxt = htxt[:-1]
        if htxt != head:
            htxt = htxt[:-1] + " \u2026"
        d.text((hx, ay), htxt, font=SANS(8), fill=INK)
    # Legend
    d.text((8, 938), "HOW SURE:  C = CONFIRMED (official record)  \u00b7  "
           "R = REPORTED (wires / outlets)  \u00b7  CL = CLAIM (one side, "
           "unverified)", font=BOLD(10), fill=NAVY)
    # DATE CHECK
    d.rectangle([8, 954, W - 8, 1012], outline=RED, width=2)
    d.rectangle([8, 954, 128, 1012], fill=RED)
    d.text((68, 983), "DATE CHECK", font=BOLD(13), fill=(255, 255, 255),
           anchor="mm")
    text(d, 136, 960, "LEFT OUT \u2014 happened on other days: " + LEFT_OUT,
         SANS(11), fill=INK, maxw=W - 150, lh=14)
    d.text((8, 1016), "Compiled after Wednesday ended in UTC \u00b7 Pictures "
           "drawn in code, not photos \u00b7 Sources: Reuters, AP, BBC, CNN, "
           "Xinhua, Korea Exchange", font=SANS(8), fill=GREY)
    img.save(out_path, "PNG", optimize=True)
    return out_path

if __name__ == "__main__":
    import sys
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
    print("rendered")
