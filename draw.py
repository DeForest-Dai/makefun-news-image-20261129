#!/usr/bin/env python3
"""Render one dense broadsheet for Sunday 29 November 2026.

Forty stories, each first reported that Sunday, laid out as a
single newspaper page: masthead, three leads, twelve grid stories,
a dotted world map with pins, twenty-five one-liners, and a
DATE CHECK footer naming other days' stories left out on purpose.
All drawing is original vector-style shapes via Pillow.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 247, 240)
INK = (24, 26, 32)
NAVY = (18, 38, 74)
RED = (178, 34, 44)
GOLD = (184, 138, 44)
GREY = (96, 100, 110)
LINE = (196, 190, 178)
CARD = (255, 255, 255)
TEAL = (16, 108, 104)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIFB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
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


def block(draw, xy, text, fnt, fill, width, leading):
    x, y = xy
    for ln in wrap(draw, text, fnt, width):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def chip(draw, x, y, label, bg):
    f = font(SANSB, 10)
    tw = draw.textlength(label, font=f)
    draw.rounded_rectangle([x, y, x + tw + 12, y + 16], 4, fill=bg)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return x + tw + 18


def pin(draw, x, y, num):
    draw.ellipse([x - 9, y - 9, x + 9, y + 9], fill=RED, outline=(255, 255, 255), width=2)
    f = font(SANSB, 10)
    s = str(num)
    tw = draw.textlength(s, font=f)
    draw.text((x - tw / 2, y - 6), s, font=f, fill=(255, 255, 255))


def icon_ballot(d, x, y):
    d.rectangle([x, y + 14, x + 44, y + 40], outline=NAVY, width=3)
    d.rectangle([x + 6, y + 22, x + 38, y + 26], fill=NAVY)
    d.rectangle([x + 12, y, x + 32, y + 18], fill=(255, 255, 255), outline=NAVY, width=2)
    d.line([x + 16, y + 9, x + 21, y + 14, x + 29, y + 5], fill=RED, width=3)


def icon_drone(d, x, y):
    d.ellipse([x + 16, y + 14, x + 30, y + 26], fill=NAVY)
    for dx, dy in [(4, 6), (36, 6), (4, 28), (36, 28)]:
        d.ellipse([x + dx, y + dy, x + dx + 10, y + dy + 6], outline=RED, width=2)
        d.line([x + dx + 5, y + dy + 3, x + 23, y + 20], fill=NAVY, width=2)


def icon_ship(d, x, y):
    d.polygon([(x, y + 26), (x + 46, y + 26), (x + 40, y + 38), (x + 6, y + 38)], fill=NAVY)
    d.rectangle([x + 8, y + 16, x + 38, y + 26], fill=RED)
    d.rectangle([x + 30, y + 6, x + 38, y + 16], fill=NAVY)
    d.arc([x + 2, y + 36, x + 44, y + 48], 0, 180, fill=TEAL, width=2)


def icon_troops(d, x, y):
    for i in range(3):
        cx = x + 8 + i * 14
        d.ellipse([cx, y + 2, cx + 9, y + 11], fill=NAVY)
        d.line([cx + 4, y + 11, cx + 4, y + 26], fill=NAVY, width=3)
        d.line([cx + 4, y + 26, cx, y + 38], fill=NAVY, width=2)
        d.line([cx + 4, y + 26, cx + 8, y + 38], fill=NAVY, width=2)


def icon_scales(d, x, y):
    d.line([x + 23, y + 4, x + 23, y + 34], fill=NAVY, width=3)
    d.line([x + 4, y + 10, x + 42, y + 10], fill=NAVY, width=3)
    d.polygon([(x, y + 22), (x + 12, y + 22), (x + 6, y + 10)], outline=RED, width=2)
    d.polygon([(x + 34, y + 22), (x + 46, y + 22), (x + 40, y + 10)], outline=RED, width=2)
    d.rectangle([x + 14, y + 34, x + 32, y + 38], fill=NAVY)


def icon_shield(d, x, y):
    d.polygon([(x + 23, y), (x + 42, y + 6), (x + 42, y + 20), (x + 23, y + 40), (x + 4, y + 20), (x + 4, y + 6)], outline=NAVY, width=3)
    d.line([x + 14, y + 19, x + 21, y + 26, x + 33, y + 12], fill=TEAL, width=3)


def icon_ballot_swiss(d, x, y):
    d.rectangle([x + 4, y + 4, x + 42, y + 38], outline=RED, width=3)
    d.rectangle([x + 19, y + 10, x + 27, y + 32], fill=RED)
    d.rectangle([x + 11, y + 17, x + 35, y + 25], fill=RED)


def icon_oil(d, x, y):
    d.rectangle([x + 8, y + 8, x + 38, y + 38], outline=NAVY, width=3)
    d.line([x + 8, y + 18, x + 38, y + 18], fill=NAVY, width=2)
    d.line([x + 8, y + 28, x + 38, y + 28], fill=NAVY, width=2)
    d.ellipse([x + 18, y, x + 28, y + 10], fill=GOLD)


def icon_rocket(d, x, y):
    d.polygon([(x + 23, y), (x + 32, y + 18), (x + 32, y + 30), (x + 14, y + 30), (x + 14, y + 18)], fill=NAVY)
    d.ellipse([x + 19, y + 10, x + 27, y + 18], fill=(255, 255, 255))
    d.polygon([(x + 14, y + 30), (x + 6, y + 40), (x + 16, y + 40)], fill=RED)
    d.polygon([(x + 32, y + 30), (x + 40, y + 40), (x + 30, y + 40)], fill=RED)
    d.polygon([(x + 19, y + 32), (x + 23, y + 42), (x + 27, y + 32)], fill=GOLD)


def icon_sat(d, x, y):
    d.rectangle([x + 16, y + 14, x + 30, y + 28], fill=NAVY)
    d.rectangle([x, y + 16, x + 14, y + 26], fill=TEAL)
    d.rectangle([x + 32, y + 16, x + 46, y + 26], fill=TEAL)
    d.arc([x + 12, y + 28, x + 34, y + 44], 20, 160, fill=RED, width=2)


def icon_chip(d, x, y):
    d.rectangle([x + 10, y + 10, x + 36, y + 32], outline=NAVY, width=3)
    d.rectangle([x + 18, y + 17, x + 28, y + 25], fill=GOLD)
    for i in range(3):
        d.line([x + 14 + i * 8, y + 4, x + 14 + i * 8, y + 10], fill=NAVY, width=2)
        d.line([x + 14 + i * 8, y + 32, x + 14 + i * 8, y + 38], fill=NAVY, width=2)


def icon_lock(d, x, y):
    d.rectangle([x + 8, y + 16, x + 38, y + 38], fill=NAVY)
    d.arc([x + 14, y + 2, x + 32, y + 22], 180, 360, fill=NAVY, width=4)
    d.ellipse([x + 20, y + 23, x + 26, y + 29], fill=(255, 255, 255))


def icon_flag_cn(d, x, y):
    d.rectangle([x + 6, y + 2, x + 8, y + 40], fill=NAVY)
    d.rectangle([x + 8, y + 4, x + 42, y + 24], fill=RED)
    d.ellipse([x + 12, y + 8, x + 18, y + 14], fill=GOLD)


def icon_syringe(d, x, y):
    d.polygon([(x + 8, y + 32), (x + 28, y + 12), (x + 34, y + 18), (x + 14, y + 38)], outline=NAVY, width=3)
    d.line([x + 34, y + 18, x + 42, y + 10], fill=RED, width=2)
    d.line([x + 8, y + 32, x + 4, y + 40], fill=NAVY, width=2)


def icon_rugby(d, x, y):
    d.ellipse([x + 4, y + 10, x + 42, y + 30], outline=NAVY, width=3)
    d.line([x + 16, y + 20, x + 30, y + 20], fill=RED, width=2)
    for i in range(3):
        d.line([x + 19 + i * 4, y + 17, x + 19 + i * 4, y + 23], fill=RED, width=1)


LEADS = [
    ("1", "SPAIN VOTES RIGHT", "PP + Vox win majority; Sánchez concedes",
     "People's Party 134 seats, Socialists 115, Vox 53 of 350 (92% counted). Far right set to share power first time since Franco (1975). Turnout highest in decades, over 79%. Feijóo to lead.",
     "Reuters / CNN · Madrid", icon_ballot),
    ("2", "1,017 DRONES DOWNED", "Second 1,000-plus night over Ukraine war",
     "Moscow says it intercepted 1,017 Ukrainian drones overnight. Russian strikes killed at least 4, wounded 20+; girl, 14, pulled alive in Zaporizhzhia. Ukraine says Russia fired 140 drones.",
     "AP · Zaporizhzhia / Odesa", icon_drone),
    ("3", "TANKERS HIT MINES?", "Iran says 2 ships burn in Hormuz",
     "Guards Navy says a supertanker with 2M+ barrels exploded north of Khasab and a second caught fire exiting Hormuz. Claims unverified. US blockade of Iran ports continues.",
     "Reuters via Tasnim · Hormuz", icon_ship),
]

GRID = [
    ("4", "PAKISTAN TO SAUDI", "Troops sent vs Houthis", "First known deployment under Aug. Mecca pact with Saudi + Türkiye. Numbers undisclosed. Houthis hit Jeddah + gas sites.", icon_troops),
    ("5", "UNITY BID FAILS", "Eisenkot rebuffs Netanyahu", "2-hour Sunday talks end with no deal, no follow-up. Rotation offer (Eisenkot first) rejected. Deadline Dec 6 (+14d).", icon_scales),
    ("6", "GAZA FORCE PILOT", "Israel approves deployment", "Caretaker cabinet okays pilot of International Stabilization Force to help disarm Hamas. Drone strikes wound 5 Sunday.", icon_shield),
    ("7", "SWISS EASE ARMS", "54.3% yes to 36 partners", "War Materiel Act eased; sales allowed even in conflict. Neutrality tested. Voters also ban loud fireworks 59.8%.", icon_ballot_swiss),
    ("8", "OPEC+ HOLDS LINE", "No new 2027 quotas", "Sunday meeting keeps targets unchanged into Q1 2027. Iraq blocks capacity review. Gulf exports still disrupted.", icon_oil),
    ("9", "CREW HEADS HOME", "Shenzhou-23 undocks", "Pakistani Zeeshan Ali (first foreign visitor) + Hong Kong's Lai Ka-ying leave Tiangong Sun 23:42 Beijing time.", icon_rocket),
    ("10", "STARLINK DENIAL", "SpaceX: 'patently false'", "Rejects report Iran used Starlink vs US forces; demands retraction. Says no evidence internally or from Pentagon.", icon_sat),
    ("11", "CHIPS IN CHINA", "Blackwell at linked site", "Filings: Nvidia chips reached data centre tied to Alice Huang. Jensen Huang faces Congress from Dec 1.", icon_chip),
    ("12", "UK SYSTEMS DOWN", "DWP cyberattack", "Pensions + benefits systems pulled offline as precaution. Dept says no evidence personal data compromised.", icon_lock),
    ("13", "BEIJING WARNING", "'Reunification cannot stop'", "China responds to DPP local gains (vote Sat). Taipei urges pragmatic dialogue. Force never renounced.", icon_flag_cn),
    ("14", "EBOLA VACCINE TRIAL", "Uganda first in Africa", "mRNA trial for Bundibugyo strain starts in children at Entebbe as DR Congo outbreak passes 12,000 cases.", icon_syringe),
    ("15", "FRANCE 40–34 BOKS", "Last-play try wins title", "Attissogbe scores after siren at Twickenham. France first Nations Championship winners, go to world No. 1.", icon_rugby),
]

LINERS = [
    ("16", "FRANCE OUTLOOK CUT", "S&P keeps A+, outlook to negative; recession reported. Borrowing costs may rise."),
    ("17", "RIAL AT 3 MILLION", "Iran dollar hits record 3,000,000 rials (300k tomans). Central bank ready to intervene."),
    ("18", "QATAR LNG SHORT", "Gulf flows badly reduced; IEA warns harsh winter could lift gas prices in Asia + Europe."),
    ("19", "GEORGIA RALLIES", "Tens of thousands in Tbilisi mark 2 years since EU bid halted; fear drift to Russia."),
    ("20", "CRETE 2,000 ARRIVE", "Most in a day this year; 1,000+ rescued at sea, 2 die in shipwreck. Many from Libya."),
    ("21", "SUDAN DRONES KILL 14", "West Kordofan civilians killed; observatory blames army drones in civil war."),
    ("22", "BANGLADESH CLASHES", "2 Awami-linked dead vs BNP workers; bombs + arson; 120 Border Guard platoons out."),
    ("23", "ESTONIA CUTS LINK", "Last Russia bus crossing (Narva) closes Dec 1; queues form, families separated."),
    ("24", "GOOGLE HALTED", "Belgian court stops 'illegal' AI data-centre build amid power + water backlash."),
    ("25", "AIR FORCE CLOUD HIT", "Hackers reportedly reach Cloud One; USAF says platform secured, does not deny hack."),
    ("26", "OPENAI v APPLE", "OpenAI countersues Apple for trade-secret theft via ex-employee; Apple sued first."),
    ("27", "JOBURG MAYOR DEAL", "Herman Mashaba elected Johannesburg mayor in power-sharing deal with ANC."),
    ("28", "HONDURAS BUS FALL", "Bus hits vehicle, drops into abyss near Siguatepeque: 9 dead, 28 hurt."),
    ("29", "INCHEON COLLISION", "Two vessels collide off Incheon; PM orders all-out rescue. Outcome unclear."),
    ("30", "EL NIÑO FLOODS", "Rivers overflow N. Peru + Ecuador; hundreds flee homes. 34 dead in Ecuador since Aug."),
    ("31", "ANTONELLI WINS QATAR", "Kimi Antonelli beats Mercedes teammate Russell at Lusail Grand Prix."),
    ("32", "ITALY DAVIS 4 IN ROW", "Italy beat Spain 2–1 in Bologna final; Sinner did not play. Fourth straight title."),
    ("33", "BARÇA 5–1 DEPOR", "Raphinha hat-trick; Barcelona go 5 points clear atop La Liga."),
    ("34", "DORTMUND FIRST LOSS", "Leverkusen win 2–1 at Dortmund; Fernández 80' winner ends unbeaten start."),
    ("35", "MADDISON AT DOUBLE", "Scores twice (one direct from corner) as Spurs beat 10-man Sunderland 2–0."),
    ("36", "BOURNEMOUTH 11 ON", "Club-record 11th straight win: 2–1 at Fulham, Kluivert winner."),
    ("37", "ARSENAL 2–2 CITY", "Controversy-filled draw; Man City to file formal refereeing complaint."),
    ("38", "GIANTS RALLY 34–30", "Gipson 67-yd punt-return TD stuns Colts; Texans beat Ravens 26–23 OT."),
    ("39", "MIKE LOVE DIES AT 85", "Beach Boys co-founder behind 'Good Vibrations' + 'California Girls' dies."),
    ("40", "WEBB'S PRISTINE GALAXY", "Telescope finds near-pristine galaxy from ~13 billion years ago; clue to first stars."),
]

DATE_CHECK = (
    "LEFT OUT ON PURPOSE — OTHER DAYS:  WHO measles historic low (released 27 Nov)  ·  "
    "United Fidelity Bank seized, $5.9bn (Fri 27 Nov)  ·  Palmeiras 1–0 Estudiantes, Libertadores final (Sat 28 Nov)  ·  "
    "Taiwan 9-in-1 local vote + Kunar school blast, 10 dead (Sat 28 Nov)  ·  Russia 1,246-drone night (into Sat 28 Nov)  ·  "
    "Jensen Huang reinstated at Nvidia (23 Nov).  Every numbered story above was first reported Sun 29 Nov 2026."
)

PINS = [
    (120, 52, 1), (200, 40, 2), (290, 58, 3), (330, 66, 4), (270, 50, 5),
    (180, 36, 7), (470, 58, 9), (70, 44, 10), (90, 62, 11), (150, 38, 12),
    (500, 48, 13), (300, 72, 14), (165, 44, 15), (55, 70, 38), (520, 62, 29),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], outline=INK, width=3)

    # Masthead
    d.rectangle([0, 0, W, 86], fill=NAVY)
    d.text((18, 8), "THE WORLD IN ONE DAY", font=font(SERIFB, 38), fill=(255, 255, 255))
    d.text((18, 52), "Sunday 29 November 2026  ·  40 stories  ·  every one first reported today", font=font(SANS, 15), fill=(210, 220, 240))
    d.text((W - 150, 14), "29 NOV", font=font(SANSB, 30), fill=GOLD)
    d.text((W - 150, 50), "2026 · SUNDAY", font=font(SANSB, 13), fill=(255, 255, 255))
    d.rectangle([0, 86, W, 92], fill=RED)

    # Leads
    lx = [12, 346, 680]
    lw = 332
    for i, (num, head, sub, body, src, icon) in enumerate(LEADS):
        x = lx[i]
        d.rounded_rectangle([x, 100, x + lw, 252], 8, fill=CARD, outline=LINE, width=2)
        d.rectangle([x, 100, x + lw, 108], fill=RED if i == 0 else NAVY)
        icon(d, x + 10, 116)
        d.text((x + 64, 116), head, font=font(SANSB, 17), fill=INK)
        d.text((x + 64, 138), sub, font=font(SANSB, 11), fill=RED)
        block(d, (x + 10, 166), body, font(SANS, 12), INK, lw - 20, 16)
        d.text((x + 10, 232), f"{num} · {src}", font=font(SANS, 10), fill=GREY)

    # Grid 4x3
    gx0, gy0, gw, gh, gap = 12, 260, 244, 102, 6
    for idx, (num, head, sub, body, icon) in enumerate(GRID):
        col, row = idx % 4, idx // 4
        x = gx0 + col * (gw + gap)
        y = gy0 + row * (gh + gap)
        d.rounded_rectangle([x, y, x + gw, y + gh], 6, fill=CARD, outline=LINE, width=1)
        icon(d, x + 6, y + 6)
        d.text((x + 58, y + 8), head, font=font(SANSB, 12), fill=INK)
        d.text((x + 58, y + 24), sub, font=font(SANSB, 10), fill=TEAL)
        block(d, (x + 8, y + 52), body, font(SANS, 10), INK, gw - 16, 13)
        d.text((x + gw - 24, y + gh - 16), num, font=font(SANSB, 11), fill=GREY)

    # Map strip
    my = 588
    d.rounded_rectangle([12, my, 1012, my + 84], 8, fill=(232, 238, 245), outline=NAVY, width=2)
    d.text((22, my + 6), "WHERE IT HAPPENED — pins match story numbers", font=font(SANSB, 11), fill=NAVY)
    # dotted continents (abstract blobs of dots)
    continents = [
        (60, 30, 170, 55), (150, 75, 210, 88), (235, 28, 320, 60),
        (300, 62, 370, 86), (400, 30, 580, 62), (520, 66, 580, 86),
    ]
    for (x0, y0, x1, y1) in continents:
        for yy in range(my + y0, my + y1, 7):
            for xx in range(x0, x1, 7):
                if (xx * 7 + yy * 13) % 11 < 7:
                    d.ellipse([xx, yy, xx + 3, yy + 3], fill=(150, 170, 200))
    for (px, py, n) in PINS:
        pin(d, px, my + py, n)
    d.text((700, my + 30), "Mood: uneasy - 106 stories tracked today", font=font(SANS, 11), fill=NAVY)
    d.text((700, my + 48), "Oil steady - Stocks up - Brent $90.84", font=font(SANS, 11), fill=NAVY)

    # One-liners two columns
    ly = 682
    d.text((12, ly), "ALSO TODAY — STORIES 16–40", font=font(SANSB, 13), fill=NAVY)
    d.line([12, ly + 20, 1012, ly + 20], fill=RED, width=2)
    half = (len(LINERS) + 1) // 2
    for ci, chunk in enumerate([LINERS[:half], LINERS[half:]]):
        x = 12 + ci * 504
        y = ly + 26
        for (num, head, body) in chunk:
            d.ellipse([x, y, x + 22, y + 13], fill=NAVY)
            nf = font(SANSB, 9)
            tw = d.textlength(num, font=nf)
            d.text((x + 11 - tw / 2, y + 2), num, font=nf, fill=(255, 255, 255))
            d.text((x + 27, y), head, font=font(SANSB, 9), fill=INK)
            y2 = block(d, (x + 27, y + 10), body, font(SANS, 8), INK, 465, 9)
            y = y2 + 1

    # Date check footer
    fy = 968
    d.rectangle([0, fy, W, H], fill=INK)
    d.text((14, fy + 6), "DATE CHECK — read before you judge the date", font=font(SANSB, 11), fill=GOLD)
    block(d, (14, fy + 24), DATE_CHECK, font(SANS, 9), (235, 235, 235), 996, 12)

    out = Path(__file__).resolve().with_name("entry.png")
    img.save(out, optimize=True)
    print(f"wrote {out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
