"""news-image-20261204 — "Sum up 4 December's world news in one image".

Deterministic PIL front page: 1024x1024 PNG, <= 1 MiB, written to
/output/entry.png. No network, no clock, no randomness: the same run
always produces byte-identical output.

Layout: masthead, 3 lead stories, a world-map strip with numbered
markers for the leads, and a 3 x 9 grid of briefs — 30 verified
Friday 4 December 2026 stories in total (see SOURCES.md).

Python 3.12+ (written for 3.13), Pillow only. Fonts: system DejaVu.
"""

import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.png")

W, H = 1024, 1024
MARGIN = 22
CONTENT_W = W - 2 * MARGIN  # 980

PAPER = (253, 252, 248)
INK = (17, 17, 17)
MUTED = (90, 90, 90)
RULE = (17, 17, 17)
LIGHT_RULE = (190, 185, 175)
MAP_FILL = (122, 147, 166)
MAP_LINE = (210, 214, 218)
RED = (163, 22, 33)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_width, max_lines, ellipsis="..."):
    """Wrap text to at most max_lines; truncate the last line if needed."""
    lines = wrap(draw, text, fnt, max_width)[:max_lines]
    if len(lines) == max_lines and len(wrap(draw, text, fnt, max_width)) > max_lines:
        while lines and draw.textlength(lines[-1] + ellipsis, font=fnt) > max_width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1] + ellipsis
    return lines


# ---------------------------------------------------------------- stories
# (kicker, headline, summary) — all verified 4 Dec 2026, see SOURCES.md.
LEADS = [
    ("MIDDLE EAST",
     "F-16 DOWN OVER STRAIT OF HORMUZ",
     "A US fighter jet goes down near the strait; a drone boat rescues "
     "the pilot, in \u201cgreat shape\u201d. Cause unclear: shot down or fault."),
    ("RUSSIA",
     "BLAST KILLS 5 AT RUSSIAN NUCLEAR CENTRE",
     "Five staff die in a fire at the Federal Nuclear Centre in Sarov. "
     "Officials say radiation is normal; no public threat."),
    ("IRAN WAR",
     "HOUTHIS HIT SAUDI BASE, KILL SYRIA NAVY CHIEF",
     "Yemen\u2019s Iran-aligned Houthis hit a base in Saudi Arabia, killing "
     "Syria\u2019s navy commander and three Syrian officers."),
]

# (kicker, headline, one-line summary) — summaries kept under ~60 chars
# so each fits on one line at 10px in a 316px column.
GRID = [
    ("UKRAINE", "KYIV HIT AGAIN AS RUSSIA WARNS NATO",
     "Fresh attacks kill 8; Moscow warns Poland on missiles."),
    ("UKRAINE", "RUBIO: RUSSIA \u2018NOT SERIOUS\u2019 ON PEACE",
     "Rubio tells NATO diplomats Moscow isn\u2019t serious on peace."),
    ("EUROPE", "KREMLIN READS OUT \u2018BOGUS\u2019 MACRON CALL",
     "Purported Burnham transcript denounced as fake."),
    ("EUROPE", "EU VOWS SHADOW-FLEET CLAMPDOWN",
     "Diplomats target Russia\u2019s sanctions-evading oil tankers."),
    ("IRAN", "BESSSENT HAILS IRAN SANCTIONS DRIVE",
     "Treasury chief hails sanctions; Tehran hosts summit."),
    ("IRAN", "IRAN-LINKED HACKERS HIT US JAILS",
     "Handala Team stole inmate data, sent bomb threats."),
    ("MIDDLE EAST", "GAZA FORCE \u2018IN A MONTH\u2019",
     "Board of Peace: 500 foreign troops within 60 days."),
    ("MIDDLE EAST", "FLOODS RAISE RISKS FOR GAZANS IN TENTS",
     "Winter flooding worsens health risks for the displaced."),
    ("MIDDLE EAST", "HEZBOLLAH BACKERS BLOCK BEIRUT ROADS",
     "Tension rises in Lebanon over a weapons case."),
    ("ASIA", "INDONESIA UNREST TOLL RISES TO 64",
     "Violence in Papua and Kendari after anniversary."),
    ("ASIA", "PHILIPPINE VP TESTIFIES AT TRIAL",
     "Sara Duterte faces impeachment over unexplained wealth."),
    ("ASIA", "NEPAL DECLARES FLOOD MISSING DEAD",
     "Thousands from August floods declared dead."),
    ("ASIA", "HASINA KEEPS RETURN DATE SECRET",
     "Ousted Bangladesh PM still plans December return."),
    ("ASIA", "CHINA SHOWS STEALTH JETS, ROBOT TROOPS",
     "Biggest air show to display new jets, robot soldiers."),
    ("AMERICAS", "LEAFLETS \u2014 AND MASHED POTATO \u2014 OVER CUBA",
     "Canadian pilot drops independence leaflets on Havana."),
    ("AMERICAS", "GONZ\u00c1LEZ RETURNS FROM EXILE",
     "Venezuela\u2019s recognised election winner comes home."),
    ("AMERICAS", "STORM KILLS 3 IN CALIFORNIA, TIJUANA",
     "Mud, water rescues and a closed border crossing."),
    ("AMERICAS", "MEXICO\u2019S TECH EXPORTS SURGE",
     "Central bank data shows an unexpected boom sector."),
    ("UNITED STATES", "US SHEDS 6,000 JOBS IN NOVEMBER",
     "Economy misses expectations; dollar extends weekly gain."),
    ("UNITED STATES", "BOLTON GETS 6 MONTHS IN PRISON",
     "Ex-Trump adviser sentenced in classified documents case."),
    ("UNITED STATES", "COURT WON\u2019T HALT FORT HOOD EXECUTION",
     "Supreme Court refuses to stop Nidal Hasan\u2019s execution."),
    ("UNITED STATES", "TRUMP PARDONS BILLIE HOLIDAY",
     "Jazz great pardoned posthumously, 67 years after death."),
    ("MARKETS", "OIL FALLS AS BRENT SETTLES AT $92.94",
     "Brent down 2.5%, WTI $84.36, on an inventory build."),
    ("MARKETS", "CRYPTO SINKS ON QUANTUM ALARM",
     "US tech firms\u2019 quantum warning rattles digital assets."),
    ("WORLD", "UN: KEEP HUMANS IN CHARGE OF NUKES",
     "Conference urges human control of weapons, warns on AI."),
    ("WORLD", "EL NI\u00d1O STRONGEST SINCE 1950, SAYS WMO",
     "Heat, flood and drought risks to persist into 2027."),
    ("SPORT", "HAKIMI IS AFRICAN PLAYER OF THE YEAR",
     "Morocco star wins the award for a second straight year."),
]

KICKER_COLOURS = {
    "MIDDLE EAST": (163, 22, 33), "RUSSIA": (120, 30, 30),
    "IRAN WAR": (163, 22, 33), "IRAN": (163, 22, 33),
    "UKRAINE": (31, 78, 121), "EUROPE": (31, 78, 121),
    "ASIA": (122, 92, 0), "AMERICAS": (46, 107, 52),
    "UNITED STATES": (51, 51, 51), "MARKETS": (107, 63, 160),
    "WORLD": (85, 85, 85), "SPORT": (179, 84, 30),
}

# Rough continent outlines as (lon, lat) polygons — recognisable, not exact.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-65, 44), (-70, 42), (-75, 35), (-80, 25), (-86, 21),
     (-90, 20), (-97, 16), (-105, 20), (-112, 29), (-117, 32), (-125, 40),
     (-125, 49), (-135, 58), (-145, 60), (-158, 58), (-165, 60)],
    # South America
    [(-80, 10), (-72, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-38, -15), (-40, -22), (-48, -28), (-58, -35), (-65, -41),
     (-65, -47), (-70, -52), (-73, -44), (-73, -30), (-72, -20), (-77, -12),
     (-80, -4), (-81, 2)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 30), (-6, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (44, 11),
     (51, 11), (51, 2), (45, -2), (40, -10), (38, -15), (35, -20),
     (33, -26), (29, -29), (26, -34), (20, -35), (16, -29), (14, -22),
     (12, -17), (12, -8), (9, -1), (9, 4), (0, 5), (-8, 4), (-13, 8),
     (-17, 12)],
    # Eurasia (Europe + Asia, one landmass)
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 51),
     (5, 53), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66),
     (18, 69), (22, 70), (28, 71), (32, 70), (35, 67), (40, 68), (45, 68),
     (55, 69), (65, 69), (72, 72), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 70), (170, 67),
     (178, 65), (178, 69), (170, 66), (162, 60), (158, 53), (156, 51),
     (150, 59), (142, 54), (142, 50), (140, 45), (135, 43), (132, 43),
     (130, 42), (127, 40), (126, 38), (122, 39), (121, 36), (120, 31),
     (122, 28), (118, 25), (112, 22), (109, 20), (106, 10), (105, 9),
     (103, 2), (100, 7), (98, 12), (95, 16), (92, 21), (89, 22), (86, 20),
     (80, 13), (77, 8), (75, 12), (73, 20), (70, 21), (66, 25), (62, 25),
     (57, 26), (54, 27), (52, 28), (50, 29), (48, 30), (44, 29), (40, 32),
     (36, 36), (30, 36), (27, 40), (23, 40), (21, 40), (19, 42), (15, 44),
     (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37), (-6, 36)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33), (129, -32),
     (132, -32), (136, -35), (140, -38), (145, -38), (150, -37), (153, -27),
     (151, -24), (147, -19), (143, -15), (142, -11), (140, -17), (136, -15),
     (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20)],
]

# Lead-story map markers: (lon, lat, number)
MARKERS = [(57, 26, "1"), (43, 54, "2"), (46, 24, "3")]


def draw_map(draw, x0, y0, w, h):
    """Equirectangular world map with numbered lead-story markers."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 240, 242),
                   outline=LIGHT_RULE)
    # graticule
    for i in range(1, 6):
        gx = x0 + w * i / 6
        draw.line([gx, y0, gx, y0 + h], fill=MAP_LINE)
    for i in range(1, 3):
        gy = y0 + h * i / 3
        draw.line([x0, gy, x0 + w, gy], fill=MAP_LINE)

    def px(lon, lat):
        return (x0 + (lon + 180.0) / 360.0 * w,
                y0 + (90.0 - lat) / 180.0 * h)

    for poly in CONTINENTS:
        draw.polygon([px(lon, lat) for lon, lat in poly], fill=MAP_FILL)
    # Japan, UK, Indonesia, New Zealand as small blobs
    for lon, lat, r in [(139, 38, 3), (-1, 54, 3), (113, -2, 4),
                        (172, -41, 3), (20, 62, 3)]:
        cx, cy = px(lon, lat)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=MAP_FILL)

    for lon, lat, num in MARKERS:
        cx, cy = px(lon, lat)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                     outline=(255, 255, 255))
        f = font(SANS_B, 11)
        tw = draw.textlength(num, font=f)
        draw.text((cx - tw / 2, cy - 6), num, font=f, fill=(255, 255, 255))

    lab = font(SANS_B, 9)
    for label, lon, lat in [("N. AMERICA", -100, 52), ("S. AMERICA", -60, -14),
                            ("EUROPE", 15, 56), ("AFRICA", 18, 6),
                            ("ASIA", 100, 52), ("OCEANIA", 138, -28)]:
        lx, ly = px(lon, lat)
        draw.text((lx, ly), label, font=lab, fill=(70, 70, 70))


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------------------------------------------------------- masthead
    y = MARGIN
    title_f = font(SERIF_B, 46)
    title = "THE WORLD IN ONE PAGE"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, y), title, font=title_f, fill=INK)
    y += 58
    date_f = font(SANS_B, 14)
    dateline = "FRIDAY 4 DECEMBER 2026  \u2022  30 STORIES  \u2022  ONE IMAGE"
    tw = d.textlength(dateline, font=date_f)
    d.text(((W - tw) / 2, y), dateline, font=date_f, fill=RED)
    y += 24
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=3)
    y += 5
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 12

    # ---------------------------------------------------------- lead block
    col_w = (CONTENT_W - 2 * 16) // 3
    lead_top = y
    for i, (kicker, headline, summary) in enumerate(LEADS):
        x = MARGIN + i * (col_w + 16)
        cy = lead_top
        num = str(i + 1)
        # numbered badge + kicker
        d.ellipse([x, cy + 1, x + 15, cy + 16], fill=RED)
        nf = font(SANS_B, 11)
        ntw = d.textlength(num, font=nf)
        d.text((x + (15 - ntw) / 2, cy + 2), num, font=nf, fill=(255, 255, 255))
        kf = font(SANS_B, 11)
        d.text((x + 21, cy + 2), kicker, font=kf, fill=RED)
        cy += 22
        hf = font(SERIF_B, 18)
        for line in fit_lines(d, headline, hf, col_w, 3):
            d.text((x, cy), line, font=hf, fill=INK)
            cy += 22
        sf = font(SANS, 12)
        for line in fit_lines(d, summary, sf, col_w, 4):
            d.text((x, cy), line, font=sf, fill=(40, 40, 40))
            cy += 15
    lead_bottom = lead_top + 148
    d.line([MARGIN, lead_bottom, W - MARGIN, lead_bottom], fill=LIGHT_RULE, width=1)

    # ---------------------------------------------------------- map strip
    y = lead_bottom + 10
    mf = font(SANS_B, 12)
    d.text((MARGIN, y), "THE WORLD AT A GLANCE \u2014 WHERE TODAY\u2019S NEWS HAPPENED",
           font=mf, fill=INK)
    y += 20
    map_h = 118
    draw_map(d, MARGIN, y, CONTENT_W, map_h)
    y += map_h + 4
    cap_f = font(SANS, 10)
    caption = ("1  Strait of Hormuz (F-16 down)      2  Sarov, Russia (nuclear-centre blast)      "
               "3  Saudi Arabia (Houthi strike)")
    d.text((MARGIN, y), caption, font=cap_f, fill=MUTED)
    y += 16
    d.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)
    y += 10

    # ---------------------------------------------------------- grid
    gf = font(SANS_B, 12)
    d.text((MARGIN, y), "THE DAY IN BRIEF", font=gf, fill=INK)
    y += 20
    grid_top = y
    rows = 9
    row_h = (H - MARGIN - 22 - grid_top) // rows  # footer reserves 22px
    for idx, (kicker, headline, summary) in enumerate(GRID):
        r, c = divmod(idx, 3)
        x = MARGIN + c * (col_w + 16)
        cy = grid_top + r * row_h
        if r > 0:
            d.line([MARGIN, cy - 5, W - MARGIN, cy - 5], fill=LIGHT_RULE, width=1)
        colour = KICKER_COLOURS.get(kicker, MUTED)
        kf = font(SANS_B, 10)
        d.text((x, cy), kicker, font=kf, fill=colour)
        cy += 13
        hf = font(SANS_B, 13)
        for line in fit_lines(d, headline, hf, col_w, 2):
            d.text((x, cy), line, font=hf, fill=INK)
            cy += 16
        sf = font(SANS, 10)
        for line in fit_lines(d, summary, sf, col_w, 1):
            d.text((x, cy), line, font=sf, fill=(60, 60, 60))
            cy += 12

    # ---------------------------------------------------------- footer
    fy = H - MARGIN - 12
    d.line([MARGIN, fy - 6, W - MARGIN, fy - 6], fill=LIGHT_RULE, width=1)
    ff = font(SANS, 10)
    foot = ("Sources: AP, Reuters, SCMP, WSJ, AFP, Dawn, WAM, NYT \u2014 all stories verified 4 Dec 2026  "
            "\u2022  Rendered deterministically with PIL")
    tw = d.textlength(foot, font=ff)
    d.text(((W - tw) / 2, fy), foot, font=ff, fill=MUTED)

    return img


def main() -> int:
    if len(LEADS) + len(GRID) != 30:
        print(f"story count is {len(LEADS) + len(GRID)}, expected 30",
              file=sys.stderr)
        return 1
    img = render()
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    img.save(OUTPUT_PATH, format="PNG")
    size = os.path.getsize(OUTPUT_PATH)
    if img.size != (1024, 1024):
        print("wrong image size", file=sys.stderr)
        return 1
    if size > 1024 * 1024:
        print(f"output too large: {size} bytes", file=sys.stderr)
        return 1
    with open(OUTPUT_PATH, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    print(f"Wrote {OUTPUT_PATH} ({size} bytes, sha256 {digest[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
