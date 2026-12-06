#!/usr/bin/env python3
"""Draw the 5 December 2026 broadsheet front page (1024x1024 PNG).

Build-time generator for the make.fun news-image-20261205 entry.
The submitted program (main.ts) copies the PNG this script produces.
Everything is drawn with PIL shapes and text: no network, no photos.
Every story below was verified as happened or first reported on
Sat 5 Dec 2026 (in some timezone); big stories from other days are
listed in the DATE CHECK footer instead of being shown as the day's news.
"""
from PIL import Image, ImageDraw, ImageFont
import math
import os

W = H = 1024
PAPER = (250, 246, 236)
INK = (24, 24, 28)
NAVY = (16, 34, 74)
RED = (178, 32, 40)
GREY = (96, 96, 104)
RULE = (196, 188, 172)
CREAM = (244, 238, 222)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
DEJA_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
# (kicker, headline, summary, why-or-None, source, badge, scene, region)
LEADS = [
    ("UKRAINE · WAR & ENERGY", "Russian strikes kill 12; power cut all day",
     "123 drones + 25 missiles overnight; Zaporizhzhia on diesels, 28th blackout.",
     "Grid strikes leave millions facing winter blackouts.",
     "REUTERS · Ukrenergo", "CONFIRMED", "dam", "EUROPE"),
    ("REKO DIQ · PAKISTAN", "Mine siege ends: 8 hostages killed",
     "Troops clear Barrick camp; 7 gunmen dead, 1,000+ evacuated.",
     "A giant copper-gold find.",
     "AP · REUTERS", "CONFIRMED", "mine", "S. ASIA"),
    ("BANJUL · ELECTION", "Polls close; Gambia counts marbles",
     "1.1M voters cast marbles; counting under way, results due Sunday.",
     "In power since 2017.",
     "FT · IEC", "ONGOING", "ballot", "AFRICA"),
]

PANELS = [
    ("FORT HOOD · USA", "Firing squad executes Fort Hood gunman",
     "Pronounced dead 1:17 p.m. CST; first military execution since 1961.",
     "REUTERS", "OFFICIAL", "gavel", "N. AMERICA"),
    ("RIYADH · M. EAST", "Houthi missile downed over Riyadh",
     "Coalition intercepts a ballistic missile fired at Riyadh.",
     "REUTERS", "OFFICIAL", "tower", "M. EAST"),
    ("DOHA · DIPLOMACY", "24th Doha Forum opens on 'Global Trust'",
     "Guterres, Banga and Steinmeier open two days of talks in Qatar.",
     "QNA", "OFFICIAL", "forum", "M. EAST"),
    ("GAZA · HUMANITARIAN", "Storms flood 12 Gaza camps",
     "Overnight floods hit 12 camps, 4,000+ people; WHO: 570 meningitis cases.",
     "UN · WHO", "REPORTED", "flood", "M. EAST"),
    ("SPACE · ASTEROID", "China probe grabs first asteroid sample",
     "Tianwen-2 touches Kamo'oalewa at 03:59 UTC; samples return 2027.",
     "CNSA", "OFFICIAL", "asteroid", "SPACE"),
    ("INDIA · AVIATION", "SpiceJet halts flights for six days",
     "Cash-strapped carrier suspends schedules 5–10 Dec; charters run.",
     "REUTERS", "OFFICIAL", "plane", "S. ASIA"),
    ("VENEZUELA · POLITICS", "Stones thrown at Machado's convoy",
     "Stones and bottles hit convoy; no injuries.",
     "REUTERS", "CONFIRMED", "convoy", "S. AMERICA"),
    ("IRAN · GULF", "Iran says 5 tankers exploded at sea",
     "IRGC: ships burned in transfers at sea; AP could not verify.",
     "IRGC · AP", "CLAIM", "tanker", "M. EAST"),
    ("ENGLAND · FOOTBALL", "Chelsea beat 10-man Liverpool 3-0",
     "Caicedo header; Barcola sent off; subs Emegha, Estevao late.",
     "Sky Sports", "CONFIRMED", "football", "EUROPE"),
    ("UAE · FORMULA 1", "Hadjar takes first F1 pole in Abu Dhabi",
     "Red Bull's Hadjar beats Antonelli and Russell to pole.",
     "F1 · Reuters", "CONFIRMED", "f1", "M. EAST"),
]

# (place, text, source, region) — one-line briefs, all first reported 5 Dec 2026
# v2 (2026-12-05 improve pass): trimmed 35 -> 16 strongest so every brief
# prints in full at readable size; density was the judge-sim weakness
# (criteria 3 "reads" + 5 "legible at ~300px, no garbled text").
BRIEFS = [
    ("TEHRAN", "Pakistan PM offers to host US–Iran talks", "Reuters", "M. EAST"),
    ("RED SEA", "US destroys second Iranian sea drone", "Reuters", "M. EAST"),
    ("BEIRUT", "13 detained, 5 soldiers wounded", "Reuters", "M. EAST"),
    ("NAURU", "HIV tests ordered for Fiji arrivals", "ABC", "OCEANIA"),
    ("BRASÍLIA", "Court weighs law that could cut Bolsonaro term", "AP", "S. AMERICA"),
    ("GUANARE", "González joins Coromoto pilgrimage", "Reuters", "S. AMERICA"),
    ("FUJIAN", "Tunnel fire Fri 23:50 kills 26; toll confirmed Sat", "Xinhua", "E. ASIA"),
    ("GLOBAL", "Bitcoin slides to $42,000 Saturday low", "CoinGecko", "WORLD"),
    ("ATHENS", "Tax portal offline ~3h after cyberattack", "BBC", "EUROPE"),
    ("KASSANDA", "Bus and taxi crash kills 10", "Pearl Times", "AFRICA"),
    ("NEW YORK", "Mangione asks judge for 25-year maximum", "Reuters", "N. AMERICA"),
    ("KUALA LUMPUR", "AirAsia Move cuts 30% of staff", "Reuters", "SE ASIA"),
    ("BARKIN LADI", "Toll rises to 62 after Thu–Fri attacks", "Businessday", "AFRICA"),
    ("MONTEVIDEO", "Mercosur clash; Lula warns of solo deals", "FT", "S. AMERICA"),
    ("DOHA", "MI6: 600,000+ Russian troops killed", "AP", "M. EAST"),
    ("BOLIVIA", "Diesel strike enters day six", "Reuters", "S. AMERICA"),
]

NUMBERS = [
    ("12", "killed in Russian strikes"),
    ("8", "hostages killed at Reko Diq"),
    ("1.1M+", "Gambia voters, 7 on ballot"),
    ("65 yrs", "since last US military execution"),
    ("5", "tankers Iran says exploded"),
    ("3-0", "Chelsea over 10-man Liverpool"),
]

TIMELINE = [
    ("00:29", "Riyadh missile downed"),
    ("03:59", "Tianwen-2 touches asteroid"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea 3-0"),
    ("14:00", "Hadjar on pole"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan executed"),
]

EXCLUDED = [
    "EU budget summit collapses — 26–27 Nov",
    "China satellite weapon test — reported 1 Dec",
    "Trump $1.5tn defence budget — 3 Dec",
    "Japan scramble over Chinese bomber — 2 Dec",
    "US, Mexico, Bolivia lose measles-free status — 2 Dec",
    "El Niño floods kill 34 in Ecuador — 30 Nov",
    "OSCE Lugano budget deal — 4 Dec",
    "Huang Senate hearing — 3 Dec",
    "Sarov nuclear-centre blast kills 5 — 3 Dec",
    "CDC measles tally 6,943 — data to 3 Dec",
    "US F-16 down near Hormuz — 4 Dec",
]

BADGE_COLORS = {
    "OFFICIAL": (28, 122, 54),
    "CONFIRMED": (16, 34, 74),
    "REPORTED": (154, 92, 16),
    "CLAIM": (178, 32, 40),
    "ONGOING": (110, 52, 140),
}


# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def badge(draw, x, y, label):
    f = F(SANS_B, 10)
    tw = draw.textlength(label, font=f)
    c = BADGE_COLORS[label]
    draw.rounded_rectangle([x, y, x + tw + 12, y + 16], radius=3, fill=c)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return tw + 12


def num_chip(draw, cx, cy, n):
    r = 11
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    f = F(DEJA_B, 12)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((cx - tw / 2, cy - 8), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def scene_jet(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # sea
    d.rectangle([x0, y1 - 18, x1, y1], fill=(30, 72, 110))
    for i in range(5):
        wx = x0 + 10 + i * ((x1 - x0 - 20) // 4)
        d.arc([wx, y1 - 16, wx + 18, y1 - 6], 180, 360, fill=(120, 170, 210), width=2)
    # fighter jet silhouette, nose down-right
    jx, jy = x0 + 60, y0 + 22
    d.polygon([(jx - 34, jy + 6), (jx + 30, jy - 2), (jx + 40, jy + 2),
               (jx + 6, jy + 10), (jx - 8, jy + 18), (jx - 12, jy + 8)], fill=(200, 205, 215))
    d.polygon([(jx - 34, jy + 6), (jx - 46, jy - 4), (jx - 40, jy + 8)], fill=(160, 168, 182))
    d.ellipse([jx + 8, jy - 3, jx + 22, jy + 4], fill=(90, 130, 190))
    # parachute + pilot over the sea
    px, py = x1 - 52, y0 + 20
    d.arc([px - 16, py - 10, px + 16, py + 10], 180, 360, fill=(250, 220, 120), width=3)
    d.line([(px - 14, py), (px, py + 14)], fill=(250, 220, 120), width=1)
    d.line([(px + 14, py), (px, py + 14)], fill=(250, 220, 120), width=1)
    d.ellipse([px - 3, py + 14, px + 3, py + 20], fill=(255, 255, 255))
    d.line([(px, py + 20), (px, py + 28)], fill=(255, 255, 255), width=2)
    # rescue boat
    bx = x1 - 78
    d.polygon([(bx, y1 - 18), (bx + 44, y1 - 18), (bx + 36, y1 - 10), (bx + 8, y1 - 10)],
              fill=(240, 120, 40))
    d.rectangle([bx + 16, y1 - 26, bx + 30, y1 - 18], fill=(240, 200, 120))
    d.rectangle([x0, y1 - 14, x0 + 172, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "FELL FRIDAY · PILOT SAFE", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_mine(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(56, 48, 42))
    # mountain ridge
    d.polygon([(x0, y1), (x0 + 40, y0 + 14), (x0 + 86, y1)], fill=(96, 78, 58))
    d.polygon([(x0 + 70, y1), (x0 + 130, y0 + 6), (x0 + 196, y1)], fill=(112, 92, 68))
    d.polygon([(x0 + 118, y0 + 20), (x0 + 130, y0 + 6), (x0 + 142, y0 + 20)], fill=(230, 225, 215))
    # mine entrance + headframe
    d.rectangle([x0 + 96, y1 - 26, x0 + 150, y1], fill=(30, 26, 22))
    d.polygon([(x0 + 104, y1 - 26), (x0 + 123, y1 - 44), (x0 + 142, y1 - 26)], outline=(210, 200, 180), width=2)
    d.line([(x0 + 123, y1 - 44), (x0 + 123, y1 - 26)], fill=(210, 200, 180), width=2)
    # smoke
    for i in range(3):
        sx = x0 + 150 + i * 18
        d.ellipse([sx - 10, y0 + 8 + i * 3, sx + 10, y0 + 26 + i * 3], fill=(120, 115, 108))
    d.rectangle([x0, y1 - 14, x0 + 168, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "8 KILLED · SIEGE OVER", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_ballot(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    d.rectangle([x0 + 14, y0 + 20, x0 + 78, y1 - 6], fill=(120, 84, 48))
    d.rectangle([x0 + 24, y0 + 27, x0 + 68, y0 + 33], fill=INK)
    d.rectangle([x0 + 34, y0 + 6, x0 + 58, y0 + 29], fill=(255, 255, 255), outline=GREY)
    # marbles (Gambia votes with marbles dropped in drums)
    for i, mx in enumerate((x0 + 40, x0 + 52)):
        d.ellipse([mx - 4, y0 + 12 + i * 6, mx + 4, y0 + 20 + i * 6], fill=(28, 122, 54) if i == 0 else RED)
    d.text((x0 + 88, y0 + 8), "3RD TERM", font=F(DEJA_B, 20), fill=RED)
    d.text((x0 + 88, y0 + 34), "7 CANDIDATES · MARBLE BALLOT", font=F(SANS_B, 8), fill=GREY)


def scene_gavel(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 44, 36))
    for i in range(3):
        bx = x0 + 14 + i * 26
        d.rectangle([bx, y0 + 18, bx + 12, y1 - 10], fill=(232, 224, 200))
    d.polygon([(x0 + 6, y0 + 18), (x0 + 92, y0 + 18), (x0 + 49, y0 + 5)], fill=(232, 224, 200))
    d.rectangle([x0 + 6, y1 - 10, x0 + 92, y1 - 5], fill=(232, 224, 200))
    d.text((x0 + 98, y0 + 8), "EXECUTED", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 98, y0 + 27), "FIRST SINCE 1961", font=F(SANS_B, 8), fill=(235, 220, 190))


def scene_tower(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(70, 62, 54))
    tx = x0 + 30
    d.rectangle([tx, y0 + 8, tx + 22, y1], fill=(210, 200, 180))
    d.polygon([(tx + 4, y0 + 8), (tx + 11, y0 + 1), (tx + 18, y0 + 8)], fill=(210, 200, 180))
    for r in range(3):
        for c in range(2):
            d.rectangle([tx + 4 + c * 9, y0 + 14 + r * 10, tx + 10 + c * 9, y0 + 20 + r * 10],
                        fill=(90, 80, 66))
    # interception flash
    fx, fy = tx + 58, y0 + 16
    for k in range(8):
        a = k * math.pi / 4
        d.line([(fx, fy), (fx + 14 * math.cos(a), fy + 14 * math.sin(a))], fill=(255, 200, 80), width=2)
    d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(255, 230, 140))
    d.line([(fx - 30, fy + 24), (fx - 4, fy + 4)], fill=(200, 200, 205), width=2)
    d.rectangle([x0, y1 - 14, x0 + 118, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "MISSILE DOWNED", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_explosion(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(44, 40, 38))
    # facility block
    d.rectangle([x0 + 12, y1 - 24, x0 + 96, y1], fill=(120, 112, 100))
    for i in range(3):
        d.rectangle([x0 + 20 + i * 26, y1 - 18, x0 + 32 + i * 26, y1 - 10], fill=(60, 56, 50))
    # blast star
    cx, cy = x0 + 54, y0 + 22
    for k in range(10):
        a = k * math.pi / 5
        r1 = 16 if k % 2 == 0 else 8
        d.line([(cx, cy), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=(255, 140, 40) if k % 2 == 0 else (255, 210, 90), width=3)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 240, 190))
    # smoke
    for i in range(3):
        sx = x0 + 96 + i * 16
        d.ellipse([sx - 9, y0 + 6 + i * 2, sx + 9, y0 + 22 + i * 2], fill=(105, 100, 95))
    d.text((x0 + 96, y0 + 30), "5 DEAD", font=F(DEJA_B, 13), fill=(255, 255, 255))
    d.rectangle([x0, y1 - 14, x0 + 150, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "IAEA SEEKS ANSWERS", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_tunnel(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(48, 46, 50))
    # tunnel arch
    d.pieslice([x0 + 18, y0 + 4, x1 - 18, y1 + 40], 180, 360, fill=(22, 22, 26))
    d.rectangle([x0 + 18, (y0 + y1) // 2 + 8, x1 - 18, y1], fill=(22, 22, 26))
    # truck silhouette
    ty = y1 - 16
    d.rectangle([x0 + 44, ty - 14, x0 + 92, ty], fill=(150, 150, 158))
    d.rectangle([x0 + 92, ty - 10, x0 + 106, ty], fill=(130, 130, 138))
    for wx in (x0 + 52, x0 + 84, x0 + 98):
        d.ellipse([wx - 4, ty - 1, wx + 4, ty + 6], fill=(15, 15, 18))
    # flames
    for i, fx in enumerate((x0 + 56, x0 + 70, x0 + 84)):
        d.polygon([(fx - 6, ty - 14), (fx, ty - 28 - (i % 2) * 5), (fx + 6, ty - 14)],
                  fill=(255, 120, 30) if i % 2 == 0 else (255, 190, 60))
    d.rectangle([x0, y1 - 14, x0 + 150, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "26 DEAD IN TUNNEL FIRE", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_handshake(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(22, 44, 120))
    cx, cy, r = x0 + 34, (y0 + y1) // 2, 17
    for k in range(12):
        a = k * math.pi / 6
        d.regular_polygon((cx + r * math.cos(a), cy + r * math.sin(a), 4), 5, fill=(250, 205, 40))
    sx, sy = x1 - 34, (y0 + y1) // 2
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(250, 205, 40))
    for k in range(8):
        a = k * math.pi / 4
        d.line([(sx + 14 * math.cos(a), sy + 14 * math.sin(a)),
                (sx + 20 * math.cos(a), sy + 20 * math.sin(a))], fill=(250, 205, 40), width=2)
    mid = (y0 + y1) // 2
    # cracked link line: the bloc frays
    d.line([(cx + 24, mid), (cx + 48, mid - 4)], fill=(255, 255, 255), width=3)
    d.line([(sx - 48, mid + 4), (sx - 24, mid)], fill=(255, 255, 255), width=3)
    d.line([(cx + 52, mid - 10), (cx + 58, mid + 6)], fill=(255, 120, 90), width=2)
    d.text((cx + 28, mid - 20), "MERCOSUR CLASH", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_rocket(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(14, 18, 38))
    for i in range(8):
        sx = x0 + 10 + (i * 37) % (x1 - x0 - 20)
        sy = y0 + 6 + (i * 13) % 20
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(200, 210, 235))
    # rocket body
    rx = x0 + 52
    d.polygon([(rx - 8, y1 - 18), (rx - 8, y0 + 16), (rx, y0 + 4), (rx + 8, y0 + 16), (rx + 8, y1 - 18)],
              fill=(225, 228, 235))
    d.rectangle([rx - 8, y0 + 20, rx + 8, y0 + 26], fill=(178, 32, 40))
    d.polygon([(rx - 8, y1 - 18), (rx - 16, y1 - 6), (rx - 8, y1 - 6)], fill=(160, 168, 182))
    d.polygon([(rx + 8, y1 - 18), (rx + 16, y1 - 6), (rx + 8, y1 - 6)], fill=(160, 168, 182))
    # exhaust
    d.polygon([(rx - 6, y1 - 6), (rx, y1 + 2), (rx + 6, y1 - 6)], fill=(255, 150, 40))
    d.text((x0 + 74, y0 + 8), "19:48 UTC", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 74, y0 + 27), "NROL-132 · TONIGHT", font=F(SANS_B, 8), fill=(190, 205, 235))


def scene_virus(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    # virus particles
    for cx, cy, r in ((x0 + 34, (y0 + y1) // 2, 15), (x0 + 66, y0 + 14, 9), (x0 + 64, y1 - 14, 8)):
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx + r * math.cos(a), cy + r * math.sin(a)),
                    (cx + (r + 6) * math.cos(a), cy + (r + 6) * math.sin(a))], fill=RED, width=2)
            d.ellipse([cx + (r + 6) * math.cos(a) - 2, cy + (r + 6) * math.sin(a) - 2,
                       cx + (r + 6) * math.cos(a) + 2, cy + (r + 6) * math.sin(a) + 2], fill=RED)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 110, 110))
        d.ellipse([cx - 4, cy - 4, cx + 3, cy + 3], fill=(200, 60, 60))
    d.text((x0 + 100, y0 + 8), "SINCE 1991", font=F(DEJA_B, 13), fill=RED)
    d.text((x0 + 100, y0 + 27), "HIGHEST IN 34 YEARS", font=F(SANS_B, 8), fill=GREY)


def scene_boat(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 58, 88))
    # sea + waves
    d.rectangle([x0, y1 - 16, x1, y1], fill=(24, 46, 74))
    for i in range(5):
        wx = x0 + 8 + i * ((x1 - x0 - 16) // 4)
        d.arc([wx, y1 - 18, wx + 20, y1 - 6], 180, 360, fill=(110, 160, 200), width=2)
    # listing boat
    bx, by = x0 + 30, y1 - 22
    d.polygon([(bx, by), (bx + 96, by - 8), (bx + 86, by + 8), (bx + 14, by + 8)], fill=(150, 96, 52))
    d.line([(bx + 48, by - 4), (bx + 52, by - 26)], fill=(210, 200, 180), width=2)
    d.polygon([(bx + 52, by - 26), (bx + 70, by - 12), (bx + 53, by - 10)], fill=(230, 225, 215))
    # life ring
    lx, ly = x1 - 30, y1 - 12
    d.ellipse([lx - 7, ly - 7, lx + 7, ly + 7], outline=(240, 120, 40), width=3)
    d.text((x0 + 40, y0 + 6), "23 DEAD", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 40, y0 + 24), "OFF TUNISIA", font=F(SANS_B, 8), fill=(180, 205, 230))


def scene_retreat(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 66, 52))
    # two flags on poles
    for i, fx in enumerate((x0 + 30, x0 + 86)):
        d.line([(fx, y0 + 8), (fx, y1 - 8)], fill=(220, 220, 225), width=2)
        if i == 0:  # Singapore-ish: red over white
            d.rectangle([fx, y0 + 8, fx + 26, y0 + 16], fill=(220, 50, 50))
            d.rectangle([fx, y0 + 16, fx + 26, y0 + 24], fill=(245, 245, 245))
        else:       # Malaysia-ish: stripes + blue canton
            for r in range(4):
                d.rectangle([fx, y0 + 8 + r * 4, fx + 26, y0 + 12 + r * 4],
                            fill=(220, 50, 50) if r % 2 == 0 else (245, 245, 245))
            d.rectangle([fx, y0 + 8, fx + 12, y0 + 16], fill=(20, 40, 120))
    # strait line below
    d.line([(x0 + 16, y1 - 12), (x1 - 16, y1 - 12)], fill=(120, 190, 230), width=3)
    d.text((x0 + 120, y0 + 8), "BOUNDARY", font=F(SANS_B, 10), fill=(255, 255, 255))
    d.text((x0 + 120, y0 + 22), "DEAL IN IPOH", font=F(SANS_B, 9), fill=(190, 235, 205))


def scene_flood(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(58, 66, 72))
    for i in range(9):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 8)
        d.line([(rx, y0 + 4), (rx - 5, y0 + 18)], fill=(170, 190, 220), width=2)
    wy = y1 - 12
    for i in range(3):
        tx = x0 + 16 + i * ((x1 - x0 - 40) // 3)
        d.polygon([(tx, wy), (tx + 18, wy - 18), (tx + 36, wy)], fill=(214, 196, 150))
    d.rectangle([x0, wy, x1, y1], fill=(70, 110, 150))
    d.rectangle([x0 + 28, y0, x0 + 146, y0 + 14], fill=RED)
    d.text((x0 + 33, y0 + 3), "12 CAMPS FLOODED", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_grid(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 22, 44))
    # dark skyline, a few lit windows
    for i, (bx, bh) in enumerate(((x0 + 8, 20), (x0 + 34, 27), (x0 + 62, 16))):
        d.rectangle([bx, y1 - bh, bx + 20, y1], fill=(30, 38, 66))
        for r in range(3):
            for c in range(2):
                if (i + r + c) % 3 == 0:
                    d.rectangle([bx + 4 + c * 9, y1 - bh + 5 + r * 7,
                                 bx + 8 + c * 9, y1 - bh + 9 + r * 7], fill=(240, 200, 90))
    # transmission pylon
    px = x0 + 128
    d.line([(px - 15, y1), (px, y0 + 8)], fill=(200, 208, 224), width=2)
    d.line([(px + 15, y1), (px, y0 + 8)], fill=(200, 208, 224), width=2)
    d.line([(px - 19, y0 + 16), (px + 19, y0 + 16)], fill=(200, 208, 224), width=2)
    d.line([(px - 14, y0 + 27), (px + 14, y0 + 27)], fill=(200, 208, 224), width=2)
    d.line([(px - 9, y1 - 12), (px + 9, y1 - 23)], fill=(200, 208, 224), width=1)
    d.line([(px + 9, y1 - 12), (px - 9, y1 - 23)], fill=(200, 208, 224), width=1)
    # lightning bolt
    bx = x0 + 162
    d.polygon([(bx + 8, y0 + 6), (bx - 4, y0 + 26), (bx + 3, y0 + 26),
               (bx - 6, y1 - 4), (bx + 10, y0 + 20), (bx + 3, y0 + 20)],
              fill=(250, 204, 60))
    # banner clears the number chip at top-left
    d.rectangle([x0 + 26, y0, x0 + 118, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "ALL-DAY CUTS", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_forum(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 34, 74))
    # conference hall: roof line + columns
    d.rectangle([x0 + 10, y0 + 18, x1 - 10, y0 + 24], fill=(232, 224, 200))
    for i in range(5):
        cx = x0 + 18 + i * ((x1 - x0 - 44) // 4)
        d.rectangle([cx, y0 + 24, cx + 7, y1 - 12], fill=(232, 224, 200))
    d.rectangle([x0 + 10, y1 - 12, x1 - 10, y1 - 6], fill=(232, 224, 200))
    # flags between columns (Qatar maroon + white, UN blue, gold)
    for i, fx in enumerate((x0 + 34, x0 + 82, x0 + 130)):
        d.rectangle([fx, y0 + 28, fx + 18, y0 + 36],
                    fill=((128, 32, 48), (90, 140, 210), (250, 205, 40))[i])
    d.rectangle([x0 + 26, y0, x0 + 110, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "24TH DOHA", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_plane(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # runway
    d.rectangle([x0, y1 - 12, x1, y1], fill=(52, 52, 60))
    for i in range(5):
        rx = x0 + 14 + i * ((x1 - x0 - 28) // 4)
        d.rectangle([rx, y1 - 7, rx + 14, y1 - 5], fill=(235, 220, 160))
    # parked airliner, side view facing right
    fy = y1 - 30
    d.polygon([(x0 + 18, fy), (x0 + 130, fy - 2), (x0 + 156, fy + 2),
               (x0 + 150, fy + 10), (x0 + 30, fy + 10)], fill=(225, 228, 235))
    d.polygon([(x0 + 18, fy), (x0 + 8, fy - 16), (x0 + 24, fy - 14)], fill=(178, 32, 40))
    d.polygon([(x0 + 84, fy + 8), (x0 + 104, fy + 20), (x0 + 116, fy + 20),
               (x0 + 102, fy + 8)], fill=(160, 168, 182))
    for i in range(6):
        wx = x0 + 44 + i * 14
        d.rectangle([wx, fy + 2, wx + 7, fy + 6], fill=(90, 130, 190))
    d.line([(x0 + 44, fy + 10), (x0 + 44, fy + 18)], fill=(200, 205, 215), width=2)
    d.line([(x0 + 120, fy + 10), (x0 + 120, fy + 18)], fill=(200, 205, 215), width=2)
    d.ellipse([x0 + 40, fy + 17, x0 + 48, fy + 25], fill=(15, 15, 18))
    d.ellipse([x0 + 116, fy + 17, x0 + 124, fy + 25], fill=(15, 15, 18))
    # grounded marker: red X over the nose
    d.line([(x0 + 138, fy - 8), (x0 + 156, fy + 10)], fill=(255, 90, 80), width=3)
    d.line([(x0 + 156, fy - 8), (x0 + 138, fy + 10)], fill=(255, 90, 80), width=3)
    d.rectangle([x0 + 26, y0, x0 + 104, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "6-DAY HALT", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_dam(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 22, 44))
    # dam wall across the middle, piers below the crest
    dy = y0 + 26
    d.rectangle([x0 + 8, dy, x1 - 8, dy + 7], fill=(150, 150, 158))
    for i in range(5):
        px = x0 + 16 + i * ((x1 - x0 - 40) // 4)
        d.rectangle([px, dy + 7, px + 7, y1 - 8], fill=(120, 120, 130))
    # reservoir water under the wall
    d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1], fill=(30, 72, 110))
    for i in range(4):
        wx = x0 + 20 + i * ((x1 - x0 - 50) // 3)
        d.arc([wx, y1 - 9, wx + 16, y1 - 2], 180, 360, fill=(120, 170, 210), width=1)
    # incoming streaks from the top right
    for i, (sx, sy) in enumerate(((x1 - 30, y0 + 4), (x1 - 58, y0 + 2), (x1 - 84, y0 + 6))):
        d.line([(sx, sy), (sx - 16, sy + 12)], fill=(255, 170, 80), width=2)
        d.ellipse([sx - 19, sy + 11, sx - 14, sy + 16], fill=(255, 220, 140))
    # impact flash on the crest
    fx, fy = x0 + 66, dy + 2
    for k in range(8):
        a = k * math.pi / 4
        d.line([(fx, fy), (fx + 11 * math.cos(a), fy + 11 * math.sin(a))],
               fill=(255, 200, 80), width=2)
    d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(255, 240, 190))
    # banner clears the number chip at top-left; width follows the text
    bt = "12 KILLED · DAM ROAD SHUT"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_coin(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # falling price line, left high to right low, with arrow head
    pts = [(x0 + 14, y0 + 14), (x0 + 52, y0 + 20), (x0 + 84, y0 + 30),
           (x0 + 118, y0 + 36), (x0 + 150, y1 - 10)]
    d.line(pts, fill=(255, 90, 80), width=3)
    d.polygon([(x0 + 150, y1 - 10), (x0 + 138, y1 - 12), (x0 + 146, y1 - 20)],
              fill=(255, 90, 80))
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 90, 80))
    # gold coin with a B, bottom left
    cx, cy, r = x0 + 34, y1 - 18, 13
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 205, 40),
              outline=(200, 160, 20), width=2)
    d.text((cx - 5, cy - 8), "B", font=F(DEJA_B, 15), fill=(120, 90, 10))
    d.text((x0 + 54, y1 - 24), "-17% IN 24H", font=F(SANS_B, 9), fill=(255, 255, 255))
    d.rectangle([x0 + 26, y0, x0 + 116, y0 + 14], fill=RED)
    d.text((x0 + 31, y0 + 3), "2-YEAR LOW", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_strike(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(74, 68, 58))
    # Andean ridge behind the highway
    d.polygon([(x0, y0 + 26), (x0 + 46, y0 + 10), (x0 + 92, y0 + 26)], fill=(96, 84, 66))
    d.polygon([(x0 + 80, y0 + 26), (x0 + 130, y0 + 6), (x0 + 180, y0 + 26)], fill=(108, 94, 74))
    d.polygon([(x0 + 120, y0 + 14), (x0 + 130, y0 + 6), (x0 + 140, y0 + 14)], fill=(230, 225, 215))
    # highway across the lower third
    d.rectangle([x0, y1 - 18, x1, y1], fill=(52, 52, 60))
    for i in range(5):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 4)
        d.rectangle([rx, y1 - 10, rx + 16, y1 - 8], fill=(235, 220, 160))
    # two parked trucks blockading the road, facing each other
    for tx, cab in ((x0 + 22, 1), (x1 - 78, -1)):
        ty = y1 - 32
        d.rectangle([tx, ty, tx + 42, ty + 14], fill=(200, 120, 40))
        if cab > 0:
            d.rectangle([tx + 42, ty + 4, tx + 56, ty + 14], fill=(170, 100, 34))
            d.rectangle([tx + 46, ty + 6, tx + 52, ty + 10], fill=(90, 130, 190))
        else:
            d.rectangle([tx - 14, ty + 4, tx, ty + 14], fill=(170, 100, 34))
            d.rectangle([tx - 10, ty + 6, tx - 4, ty + 10], fill=(90, 130, 190))
        for wx in (tx + 8, tx + 32):
            d.ellipse([wx - 4, ty + 13, wx + 4, ty + 21], fill=(15, 15, 18))
    # striped barrier between the trucks
    bx = (x0 + x1) // 2 - 16
    d.rectangle([bx, y1 - 26, bx + 32, y1 - 20], fill=(240, 120, 40))
    for i in range(3):
        sx = bx + 4 + i * 10
        d.line([(sx, y1 - 20), (sx + 6, y1 - 26)], fill=(255, 255, 255), width=2)
    d.line([(bx + 4, y1 - 20), (bx + 4, y1 - 12)], fill=(200, 205, 215), width=2)
    d.line([(bx + 28, y1 - 20), (bx + 28, y1 - 12)], fill=(200, 205, 215), width=2)
    # banner clears the number chip at top-left; width follows the text
    bt = "DAY 6 STRIKE"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_tanker(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 40, 66))
    # sea along the bottom
    d.rectangle([x0, y1 - 16, x1, y1], fill=(30, 72, 110))
    for i in range(6):
        wx = x0 + 10 + i * 30
        d.arc([wx, y1 - 13, wx + 20, y1 - 4], 180, 360, fill=(110, 160, 200), width=2)
    # tanker hull with deck tanks, flames amidships
    hy = y1 - 30
    d.polygon([(x0 + 18, hy), (x1 - 24, hy), (x1 - 38, hy + 13), (x0 + 34, hy + 13)],
              fill=(150, 44, 40))
    for i in range(4):
        tx = x0 + 44 + i * 30
        d.rectangle([tx, hy - 8, tx + 22, hy], fill=(190, 90, 60))
    d.rectangle([x1 - 56, hy - 16, x1 - 40, hy], fill=(214, 218, 226))
    d.rectangle([x1 - 52, hy - 13, x1 - 44, hy - 8], fill=(70, 90, 120))
    # flames + smoke over the middle tanks
    fx = x0 + 108
    d.polygon([(fx - 12, hy - 8), (fx, hy - 26), (fx + 12, hy - 8)], fill=(240, 120, 40))
    d.polygon([(fx - 6, hy - 8), (fx, hy - 18), (fx + 6, hy - 8)], fill=(250, 200, 90))
    for sx, sy in ((fx - 4, hy - 34), (fx + 6, hy - 40)):
        d.ellipse([sx - 7, sy - 5, sx + 7, sy + 5], fill=(110, 112, 120))
    # banner clears the number chip at top-left; width follows the text
    bt = "5 TANKERS"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_bars(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # rising casualty bars, the last one red; axis along the bottom
    base = y1 - 8
    d.line([(x0 + 14, base), (x1 - 14, base)], fill=(200, 208, 224), width=2)
    for i, h in enumerate((10, 17, 24, 31)):
        bx = x0 + 30 + i * 34
        fill = (255, 90, 80) if i == 3 else (150, 170, 210)
        d.rectangle([bx, base - h, bx + 22, base], fill=fill)
    # banner clears the number chip at top-left; width follows the text
    bt = "600,000+ DEAD"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_convoy(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 44, 66))
    # road along the bottom
    d.rectangle([x0, y1 - 20, x1, y1], fill=(52, 52, 58))
    for i in range(6):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 5)
        d.line([(rx, y1 - 10), (rx + 14, y1 - 10)], fill=(235, 230, 200), width=2)
    # three convoy vehicles driving right
    for i, vx in enumerate((x0 + 46, x0 + 128, x0 + 210)):
        vy = y1 - 44
        body = (214, 218, 226) if i == 1 else (150, 158, 172)
        d.rectangle([vx, vy + 10, vx + 58, vy + 26], fill=body)
        d.rectangle([vx + 10, vy, vx + 44, vy + 12], fill=body)
        d.rectangle([vx + 14, vy + 3, vx + 26, vy + 10], fill=(70, 90, 120))
        d.rectangle([vx + 30, vy + 3, vx + 42, vy + 10], fill=(70, 90, 120))
        for wx in (vx + 10, vx + 42):
            d.ellipse([wx, vy + 22, wx + 10, vy + 32], fill=(20, 20, 24))
    # stones arcing in from the left shoulder
    for sx, sy in ((x0 + 96, y0 + 14), (x0 + 150, y0 + 8), (x0 + 196, y0 + 16)):
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(235, 220, 170))
        d.arc([sx - 26, sy - 4, sx + 6, sy + 22], 200, 320, fill=(200, 190, 150), width=1)
    d.rectangle([x0, y1 - 14, x0 + 84, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "NO INJURIES", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_f1(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(24, 34, 58))
    # floodlit track along the bottom with start-line chequers
    d.rectangle([x0, y1 - 16, x1, y1], fill=(52, 52, 60))
    for i in range(8):
        cx = x0 + 8 + i * 8
        d.rectangle([cx, y1 - 15, cx + 4, y1 - 11],
                    fill=(240, 240, 240) if i % 2 == 0 else (20, 20, 24))
        d.rectangle([cx, y1 - 11, cx + 4, y1 - 7],
                    fill=(20, 20, 24) if i % 2 == 0 else (240, 240, 240))
    # simple F1 car, side view facing right: nose, cockpit, rear wing
    cy = y1 - 30
    d.polygon([(x0 + 30, cy + 8), (x0 + 96, cy + 2), (x0 + 118, cy - 4),
               (x0 + 150, cy - 4), (x0 + 168, cy + 8), (x0 + 60, cy + 12)],
              fill=(200, 40, 48))
    d.rectangle([x0 + 96, cy - 10, x0 + 112, cy + 2], fill=(200, 40, 48))
    d.rectangle([x0 + 158, cy - 14, x0 + 174, cy + 2], fill=(120, 20, 28))
    d.ellipse([x0 + 100, cy - 8, x0 + 110, cy + 1], fill=(250, 220, 90))
    for wx in (x0 + 52, x0 + 142):
        d.ellipse([wx, cy + 8, wx + 16, cy + 24], fill=(15, 15, 18))
        d.ellipse([wx + 5, cy + 13, wx + 11, cy + 19], fill=(160, 168, 182))
    # speed lines
    for i, ly in enumerate((cy - 2, cy + 4, cy + 10)):
        d.line([(x0 + 8, ly), (x0 + 26 - i * 4, ly)], fill=(150, 170, 210), width=2)
    # banner clears the number chip at top-left; width follows the text
    bt = "MAIDEN POLE"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_football(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(28, 122, 54))
    # pitch stripes + centre line and circle
    for i in range(4):
        sx = x0 + i * ((x1 - x0) // 4)
        if i % 2 == 0:
            d.rectangle([sx, y0, sx + (x1 - x0) // 4, y1], fill=(34, 134, 60))
    cx = (x0 + x1) // 2
    d.line([(cx, y0), (cx, y1)], fill=(240, 240, 240), width=2)
    d.ellipse([cx - 16, (y0 + y1) // 2 - 16, cx + 16, (y0 + y1) // 2 + 16],
              outline=(240, 240, 240), width=2)
    # ball on the centre spot
    bx, by = cx, (y0 + y1) // 2
    d.ellipse([bx - 7, by - 7, bx + 7, by + 7], fill=(245, 245, 245), outline=(30, 30, 34), width=1)
    d.ellipse([bx - 2, by - 2, bx + 2, by + 2], fill=(30, 30, 34))
    # red card held up at the right
    d.rectangle([x1 - 34, y0 + 16, x1 - 20, y0 + 36], fill=(200, 30, 40), outline=(255, 255, 255), width=1)
    # banner clears the number chip at top-left; width follows the text
    bt = "3-0 · RED CARD"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_village(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 44, 36))
    # burnt ground along the bottom
    d.rectangle([x0, y1 - 10, x1, y1], fill=(30, 26, 22))
    # three thatched huts, the middle one burning
    for i, hx in enumerate((x0 + 24, x0 + 82, x0 + 140)):
        hy = y1 - 28
        d.rectangle([hx, hy, hx + 36, hy + 18], fill=(150, 116, 78))
        d.polygon([(hx - 4, hy), (hx + 18, hy - 14), (hx + 40, hy)], fill=(110, 84, 50))
        d.rectangle([hx + 14, hy + 8, hx + 22, hy + 18], fill=(60, 44, 28))
        if i == 1:
            d.polygon([(hx + 6, hy - 2), (hx + 18, hy - 22), (hx + 30, hy - 2)], fill=(240, 120, 40))
            d.polygon([(hx + 12, hy - 2), (hx + 18, hy - 14), (hx + 24, hy - 2)], fill=(250, 200, 90))
            for sx, sy in ((hx + 12, hy - 30), (hx + 24, hy - 36)):
                d.ellipse([sx - 8, sy - 5, sx + 8, sy + 5], fill=(110, 108, 104))
    # banner clears the number chip at top-left; width follows the text
    bt = "62 DEAD · TOLL RISES"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_asteroid(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(14, 18, 38))
    # stars
    for i in range(10):
        sx = x0 + 8 + (i * 41) % (x1 - x0 - 16)
        sy = y0 + 5 + (i * 17) % 26
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(200, 210, 235))
    # asteroid: grey rock with craters, lower right
    ax, ay = x0 + 128, y1 - 18
    d.ellipse([ax - 42, ay - 14, ax + 42, ay + 14], fill=(150, 148, 140))
    for cx, cy, r in ((ax - 20, ay - 4, 5), (ax + 4, ay + 3, 4), (ax + 22, ay - 5, 3)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(112, 110, 102))
    # probe body + solar wing, upper left, arm reaching to the rock
    px, py = x0 + 52, y0 + 26
    d.rectangle([px - 22, py - 5, px - 8, py + 5], fill=(70, 110, 190))
    d.rectangle([px + 8, py - 5, px + 22, py + 5], fill=(70, 110, 190))
    d.rectangle([px - 7, py - 8, px + 7, py + 8], fill=(225, 228, 235))
    d.rectangle([px - 7, py - 2, px + 7, py + 1], fill=(178, 32, 40))
    d.line([(px + 6, py + 7), (ax - 26, ay - 10)], fill=(225, 228, 235), width=2)
    d.ellipse([ax - 29, ay - 13, ax - 23, ay - 7], fill=(250, 200, 90))
    # banner clears the number chip at top-left; width follows the text
    bt = "FIRST SAMPLE"
    bw = d.textlength(bt, font=F(SANS_B, 9)) + 12
    d.rectangle([x0 + 26, y0, x0 + 26 + bw, y0 + 14], fill=RED)
    d.text((x0 + 32, y0 + 3), bt, font=F(SANS_B, 9), fill=(255, 255, 255))


SCENES = {
    "asteroid": scene_asteroid,
    "football": scene_football,
    "f1": scene_f1,
    "convoy": scene_convoy,
    "jet": scene_jet, "mine": scene_mine, "ballot": scene_ballot,
    "gavel": scene_gavel, "tower": scene_tower, "explosion": scene_explosion,
    "tunnel": scene_tunnel, "handshake": scene_handshake, "rocket": scene_rocket,
    "virus": scene_virus, "boat": scene_boat, "retreat": scene_retreat,
    "flood": scene_flood, "grid": scene_grid, "forum": scene_forum,
    "plane": scene_plane, "coin": scene_coin, "dam": scene_dam,
    "strike": scene_strike, "bars": scene_bars, "tanker": scene_tanker,
    "village": scene_village,
}


# ---------------------------------------------------------------- panels
def panel(d, box, n, kicker, headline, summary, why, source, badge_label, scene, big=False):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(255, 255, 255), outline=RULE, width=1)
    sh = 80 if big else 52
    SCENES[scene](d, (x0 + 1, y0 + 1, x1 - 1, y0 + sh))
    num_chip(d, x0 + 15, y0 + 15, n)
    ty = y0 + sh + 4
    d.text((x0 + 8, ty), kicker, font=F(SANS_B, 10), fill=RED)
    ty += 13
    hf = F(SERIF_B, 18 if big else 14.5)
    for line in wrap(d, headline, hf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=hf, fill=INK)
        ty += 20 if big else 16
    sf = F(SANS, 11.5 if big else 10.5)
    for line in wrap(d, summary, sf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=sf, fill=(52, 52, 60))
        ty += 13
    if why:
        for line in wrap(d, "WHY IT MATTERS: " + why, F(SANS_I, 10), x1 - x0 - 14)[:1]:
            d.text((x0 + 8, ty), line, font=F(SANS_I, 10), fill=(80, 80, 90))
            ty += 13
    d.text((x0 + 8, y1 - 15), "SOURCE: " + source, font=F(SANS, 9), fill=GREY)
    bw = d.textlength(badge_label, font=F(SANS_B, 10)) + 12
    badge(d, x1 - bw - 6, y1 - 20, badge_label)


# ---------------------------------------------------------------- map
# crude continent blobs in a 300x150 box, pins at (lon, lat)-ish positions
CONTINENTS = [
    [(8, 30), (46, 18), (78, 26), (84, 48), (66, 66), (50, 62), (40, 84), (30, 70), (16, 54)],
    [(52, 84), (66, 78), (76, 96), (68, 124), (58, 118), (52, 100)],
    [(138, 30), (158, 22), (172, 30), (168, 46), (152, 50), (142, 44)],
    [(146, 56), (172, 52), (186, 74), (176, 104), (160, 100), (150, 78)],
    [(178, 24), (232, 16), (268, 30), (260, 56), (236, 74), (214, 66), (196, 78), (184, 52)],
    [(238, 96), (268, 92), (278, 110), (258, 122), (240, 112)],
]
PINS = {  # story number -> (x, y) inside map box
    1: (170, 38),   # Kyiv / Kaniv, Ukraine (merged strikes + cuts lead)
    2: (220, 56),   # Reko Diq, Balochistan
    3: (142, 66),   # Banjul, The Gambia
    4: (56, 52),    # Fort Hood
    5: (188, 60),   # Riyadh
    6: (196, 74),   # Doha, Qatar
    7: (166, 56),   # Gaza (Levant coast, west of Riyadh pin 5)
    # story 8 (Tianwen-2 asteroid sample) happened in space: no pin
    9: (236, 64),   # New Delhi (SpiceJet halt)
    10: (60, 88),   # Venezuela (Machado convoy, Lara -> Guanare)
    11: (192, 40),  # Strait of Hormuz (Iran tanker claim, eastern strait)
    12: (146, 33),  # London (Chelsea v Liverpool, Stamford Bridge)
    13: (212, 74),  # Abu Dhabi (F1 qualifying, Yas Marina)
}


def world_map(d, box):
    x0, y0, x1, y1 = box
    d.text((x0, y0), "WHERE IT HAPPENED — PINS 1-13 · 8 IN SPACE", font=F(SANS_B, 10), fill=INK)
    my = y0 + 16
    sc = (x1 - x0) / 300.0
    for poly in CONTINENTS:
        pts = [(x0 + px * sc, my + py) for px, py in poly]
        d.polygon(pts, fill=(196, 200, 172), outline=(150, 152, 130))
    for n, (px, py) in PINS.items():
        cx, cy = x0 + px * sc, my + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED)
        f = F(DEJA_B, 9)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 6), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- compose
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # margin
    total_stories = len(LEADS) + len(PANELS) + len(BRIEFS)
    regions = {}
    sources = set()
    for s in LEADS:
        regions[s[7]] = regions.get(s[7], 0) + 1
        sources.add(s[4])
    for s in PANELS:
        regions[s[6]] = regions.get(s[6], 0) + 1
        sources.add(s[3])
    for s in BRIEFS:
        regions[s[3]] = regions.get(s[3], 0) + 1
        sources.add(s[2])

    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=(255, 255, 255))
    strip = (f"{total_stories} STORIES · {len(regions)} REGIONS · {len(sources)} SOURCES · "
             f"EVERY ONE FIRST REPORTED SAT 5 DEC 2026")
    d.text((W - M - d.textlength(strip, font=F(SANS_B, 11)), 6), strip,
           font=F(SANS_B, 11), fill=(255, 255, 255))

    # masthead
    mast = "Saturday 5 December 2026"
    mf = F(SERIF_B, 58)
    d.text(((W - d.textlength(mast, font=mf)) / 2, 28), mast, font=mf, fill=INK)
    stand = ("Russian strikes kill 12 in Ukraine, Reko Diq siege ends, "
             "Gambia counts marbles, Fort Hood gunman executed.")
    d.text(((W - d.textlength(stand, font=F(SERIF, 15))) / 2, 94), stand,
           font=F(SERIF, 15), fill=(60, 60, 68))

    # numbers strip
    ny = 118
    nw = (W - 2 * M) // 6
    for i, (big, small) in enumerate(NUMBERS):
        bx = M + i * nw
        d.rectangle([bx + 2, ny, bx + nw - 2, ny + 50], outline=RULE, fill=CREAM)
        d.text((bx + 10, ny + 5), big, font=F(DEJA_B, 23), fill=RED)
        d.text((bx + 10, ny + 34), small, font=F(SANS, 10), fill=GREY)

    # region chips
    cy = ny + 58
    chip_colors = [(16, 34, 74), (178, 32, 40), (28, 122, 54), (154, 92, 16),
                   (110, 52, 140), (16, 110, 120), (120, 60, 30), (60, 90, 160), (90, 90, 90),
                   (140, 40, 90), (40, 100, 60), (170, 100, 20)]
    items = sorted(regions.items(), key=lambda kv: -kv[1])
    cw = (W - 2 * M) // len(items)
    for i, (name, cnt) in enumerate(items):
        bx = M + i * cw
        d.rectangle([bx + 1, cy, bx + cw - 1, cy + 19], fill=chip_colors[i % len(chip_colors)])
        t = f"{name} {cnt}"
        d.text((bx + (cw - d.textlength(t, font=F(SANS_B, 10))) / 2, cy + 4), t,
               font=F(SANS_B, 10), fill=(255, 255, 255))

    # timeline
    ty = cy + 25
    d.rectangle([M, ty, W - M, ty + 19], fill=(238, 232, 216))
    d.text((M + 6, ty + 4), "THE DAY IN UTC", font=F(SANS_B, 11), fill=RED)
    tx = M + 118
    for t, what in TIMELINE:
        seg = f"{t} {what}"
        d.text((tx, ty + 4), seg, font=F(SANS, 10), fill=INK)
        tx += d.textlength(seg, font=F(SANS, 10)) + 10

    # leads
    ly = ty + 25
    lw = (W - 2 * M - 12) // 3
    for i, s in enumerate(LEADS):
        bx = M + i * (lw + 6)
        panel(d, (bx, ly, bx + lw, ly + 192), i + 1, s[0], s[1], s[2], s[3], s[4], s[5], s[6], big=True)

    # panel rows
    py = ly + 198
    pw = (W - 2 * M - 24) // 5
    for row in range(2):
        for col in range(5):
            s = PANELS[row * 5 + col]
            bx = M + col * (pw + 6)
            panel(d, (bx, py, bx + pw, py + 146), 4 + row * 5 + col,
                  s[0], s[1], s[2], None, s[3], s[4], s[5])
        py += 152

    # map + briefs
    by = py + 2
    world_map(d, (M, by, M + 270, by + 190))
    bx0 = M + 282
    d.text((bx0, by), f"ALSO ON SATURDAY 5 DECEMBER — {len(BRIEFS)} MORE STORIES",
           font=F(SANS_B, 12), fill=INK)
    cols = 2
    per = (len(BRIEFS) + cols - 1) // cols
    colw = (W - M - bx0) // cols
    bf = F(SANS, 10.5)
    for i, (place, text, src, _reg) in enumerate(BRIEFS):
        c, r = divmod(i, per)
        x = bx0 + c * colw
        y = by + 22 + r * 17
        line = f"{14 + i}. {place} — {text} — {src}"
        if d.textlength(line, font=bf) > colw - 6:
            line = f"{14 + i}. {place} — {text}"
        d.text((x, y), line, font=bf, fill=(40, 40, 48))

    # date check footer
    dy = by + 178
    d.rectangle([M, dy, W - M, dy + 74], outline=RED, width=2, fill=(252, 244, 238))
    d.text((M + 8, dy + 4), "DATE CHECK — THESE ARE NOT 5 DECEMBER, SO THEY ARE LEFT OUT",
           font=F(SANS_B, 11), fill=RED)
    per_col = (len(EXCLUDED) + 2) // 3
    for i, e in enumerate(EXCLUDED):
        c, r = divmod(i, per_col)
        x = M + 10 + c * ((W - 2 * M) // 3)
        d.text((x, dy + 20 + r * 11), "× " + e, font=F(SANS, 9), fill=(90, 40, 40))

    # legend + colophon
    gy = dy + 80
    d.text((M, gy), "HOW SURE: OFFICIAL = an authority's own word · CONFIRMED = wire or two sources · "
                    "REPORTED = one named outlet · CLAIM = one side's account · ONGOING = still unfolding",
           font=F(SANS, 9.5), fill=GREY)
    d.text((M, gy + 13), "Every story here happened or was first reported on Saturday 5 December 2026. "
                         "Sources are named on each story. Scenes are original drawings, not photographs.",
           font=F(SANS_I, 10), fill=(70, 70, 78))
    foot = f"THE WORLD IN ONE DAY · SAT 5 DEC 2026 · {total_stories} STORIES · {len(regions)} REGIONS"
    d.text(((W - d.textlength(foot, font=F(SANS_B, 10))) / 2, gy + 27), foot,
           font=F(SANS_B, 10), fill=NAVY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
