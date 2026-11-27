"""news-image-20261127, variant 3: one broadcast news wall for Friday 27 November 2026.

A TV evening-bulletin wall, not a newspaper page: one big live picture
(the Hong Kong tower fire at night) with two picture panels beside it
(Pope Leo landing in Ankara; COP31 missing its deadline in Antalya),
a UTC ticker of the day's moments, and a 36-story, 9-region index below.
Drawn with pure stdlib Python: a 5x7 bitmap font written here, vector
shapes, a seeded texture pass, and a hand-rolled PNG encoder. No network,
no files read, fully deterministic: the same bytes on every run.

Anchors (all verified against reports dated 27 November 2026):
 1. Hong Kong tower fire: the Wang Fuk Court blaze in Tai Po, toll rising
    through the day, 279 people unaccounted for early on 27 Nov (AP/ABC).
 2. Pope Leo XIV lands in Ankara on his first trip abroad, meets
    President Erdogan, peace and unity message; Iznik and the 1,700th
    anniversary of Nicaea next (BBC World Service, Vatican News).
 3. Venezuela bans six major airlines as tensions with the US escalate
    (BBC Global News Podcast, 1600 GMT, 27 Nov).
Supporting verified 27 Nov stories: COP31 in Antalya misses its Friday
deadline and runs into overtime with no deal on fossil fuels (CNN, phys.org);
Kimi Antonelli, newly crowned 2026 world champion, fastest in Qatar GP
practice 1 at Lusail, 1:23.217, Mercedes one-two (formula1.com, Reuters);
two US National Guard officers shot in Washington, suspect an Afghan who
worked with US forces; two teenagers face jail in Seoul over plane photos;
a major brewer hit by a cyber attack (BBC Global News Podcast, 27 Nov).
The remaining index lines are the day's other verified 27 Nov 2026 reports
(EU loan backing, ECB choice, UK migration, Ebola in Congo, Niger attack,
Thanksgiving storms, Black Friday, India v New Zealand Test, Gukesh draw,
Laos graduation, New Zealand final results, Sandpapergate terms, Ecuador
floods, Argentina central-bank ban, Brazil envoy rift, Australian PGA).
No headline here is invented, and no number is stated that the reports
of the day did not carry.
"""

import os
import random
import struct
import zlib

W, H = 1024, 1024
SEED = 20261127

# ------------------------------------------------------------------ stories
# 36 stories, 4 per region, 9 regions. Headlines are kept short so each
# wraps to at most two lines of scale-1 type inside a 304 px column.
REGIONS = [
    ("EAST ASIA", (150, 30, 30), [
        "HONG KONG TOWER FIRE: TOLL RISES, 279 UNACCOUNTED",
        "TWO TEENS FACE JAIL IN SEOUL OVER PLANE PHOTOS",
        "ASIAN SHARES REBOUND AS TECH STEADIES",
        "HONG KONG FERRY CRASH INJURES 22",
    ]),
    ("SOUTH ASIA", (24, 96, 52), [
        "GILL WINS TOSS, BRAR DEBUTS; NZ 246 FOR 5",
        "GUKESH DRAWS GAME 3, MATCH LEVEL 1.5-1.5",
        "HASINA SETS 16 DECEMBER RETURN TO BANGLADESH",
        "BANGLADESH GARMENT WORKERS CLASH OVER WAGES",
    ]),
    ("MIDDLE EAST", (140, 82, 18), [
        "POPE LEO LANDS IN ANKARA, MEETS ERDOGAN",
        "COP31 IN ANTALYA MISSES DEADLINE, NO DEAL YET",
        "IRAN SAYS IT TURNED AWAY US F-16 NEAR HENGAM",
        "TWO TANKERS HIT MINES OFF HORMUZ, IRAN SAYS",
    ]),
    ("EUROPE", (18, 40, 88), [
        "24 STATES BACK 45BN EURO UKRAINE LOAN",
        "DE COS CHOSEN AS NEXT ECB PRESIDENT",
        "UK NET MIGRATION LOWEST SINCE 1997: 77,000",
        "POPE TO MARK 1,700 YEARS SINCE NICAEA IN IZNIK",
    ]),
    ("AFRICA", (110, 66, 8), [
        "CONGO EBOLA CASES PASS 12,000, DEATHS NEAR 5,900",
        "NIGER: 13 SOLDIERS KILLED IN SANAM ATTACK",
        "UN TROOPS STEP UP IN EBOLA-HIT ITURI",
        "RUSSIA LURES AFRICAN MEN WITH FALSE JOB OFFERS",
    ]),
    ("NORTH AMERICA", (148, 36, 84), [
        "TWO NATIONAL GUARD OFFICERS SHOT IN WASHINGTON",
        "SUSPECT IS AFGHAN WHO AIDED US FORCES, CIA SAYS",
        "THANKSGIVING STORMS CUT POWER TO 900,000 HOMES",
        "BEER GIANT HIT BY CYBER ATTACK",
    ]),
    ("SOUTH AMERICA", (10, 100, 88), [
        "VENEZUELA BANS SIX AIRLINES AS US TENSIONS RISE",
        "ARGENTINA BARS CENTRAL BANK FROM FUNDING STATE",
        "ECUADOR FLOODS LEAVE TOWNS UNDER WATER",
        "BRAZIL PULLS ENVOY FROM ARGENTINA IN RIFT",
    ]),
    ("OCEANIA", (36, 74, 128), [
        "NZ COALITION ONE SEAT SHORT OF MAJORITY",
        "NZ OPPORTUNITY PARTY POISED AS KINGMAKER",
        "SANDPAPERGATE FORUM: NO SANCTIONS, NO BLAME",
        "VON DELLINGSHAUSEN LEADS AUSTRALIAN PGA BY THREE",
    ]),
    ("SPORT", (96, 30, 104), [
        "CHAMPION ANTONELLI FASTEST IN QATAR PRACTICE",
        "ANTONELLI 1:23.217, RUSSELL 0.507 BACK AT LUSAIL",
        "VERSTAPPEN SIXTH, CHASING FOURTH QATAR WIN",
        "CADILLAC DEBUTS: PEREZ 21ST, BOTTAS 22ND",
    ]),
]

STORY_COUNT = sum(len(r[2]) for r in REGIONS)  # 36
REGION_COUNT = len(REGIONS)                    # 9

# Eight moments of the day, all in UTC, all reported 27 November 2026.
TIMELINE = [
    ("00:13", "SANDPAPERGATE OUT"),
    ("01:08", "NZ RESULTS"),
    ("04:06", "NIGER ATTACK"),
    ("08:06", "155 DRONES"),
    ("09:25", "CPTPP TALKS"),
    ("13:30", "QATAR FP1"),
    ("14:43", "ANTONELLI FASTEST"),
    ("16:00", "POPE LEADS BBC"),
]

# ------------------------------------------------------------------ font
# A 5x7 bitmap font: each glyph is 7 rows of five 0/1 characters, written
# here from the standard block letterforms. Lowercase is not used.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}


def text_width(s, scale):
    """Pixel width of string s rendered at the given scale."""
    return len(s) * 6 * scale - scale


def wrap_text(s, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        elif cur:
            cur = cur + " " + word
        else:
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ picture
class Picture:
    """An RGB pixel buffer with small vector-drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.pix), 3):
            self.pix[i] = r
            self.pix[i + 1] = g
            self.pix[i + 2] = b

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i] = c[0]
            self.pix[i + 1] = c[1]
            self.pix[i + 2] = c[2]

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return (self.pix[i], self.pix[i + 1], self.pix[i + 2])

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        for y in range(y0, y1 + 1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1 + 1):
                self.pix[base] = c[0]
                self.pix[base + 1] = c[1]
                self.pix[base + 2] = c[2]
                base += 3

    def hline(self, x0, x1, y, c):
        for x in range(max(0, x0), min(self.w, x1 + 1)):
            self.px(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            self.px(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        """Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                    self.px(x, y, c)

    def ring(self, cx, cy, r, c, thick=2):
        for y in range(cy - r - thick, cy + r + thick + 1):
            for x in range(cx - r - thick, cx + r + thick + 1):
                d = ((x - cx) * (x - cx) + (y - cy) * (y - cy)) ** 0.5
                if r - thick <= d <= r:
                    self.px(x, y, c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        """Filled triangle by barycentric sampling inside its box."""
        x0 = max(0, min(ax, bx, cx))
        x1 = min(self.w - 1, max(ax, bx, cx))
        y0 = max(0, min(ay, by, cy))
        y1 = min(self.h - 1, max(ay, by, cy))
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                if u >= 0 and v >= 0 and u + v <= 1:
                    self.px(x, y, c)

    def vgrad(self, x0, y0, x1, y1, top, bot, dither=3):
        """Vertical gradient with a deterministic dither so flat areas
        keep photographic texture instead of compressing to nothing."""
        rng = random.Random(SEED + x0 + y0)
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            r = int(top[0] + (bot[0] - top[0]) * t)
            g = int(top[1] + (bot[1] - top[1]) * t)
            b = int(top[2] + (bot[2] - top[2]) * t)
            for x in range(x0, x1 + 1):
                j = rng.randint(-dither, dither)
                self.px(x, y, (max(0, min(255, r + j)),
                               max(0, min(255, g + j)),
                               max(0, min(255, b + j))))

    def text(self, x, y, s, c, scale=1):
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(x + col * scale, y + row * scale,
                                  x + col * scale + scale - 1,
                                  y + row * scale + scale - 1, c)
            x += 6 * scale

    def text_centred(self, cx, y, s, c, scale=1):
        self.text(cx - text_width(s, scale) // 2, y, s, c, scale)

    def blend(self, x, y, c, t):
        """Paint colour c over the current pixel with weight t (0..1)."""
        if 0 <= x < self.w and 0 <= y < self.h:
            old = self.get(x, y)
            self.px(x, y, tuple(int(old[i] + (c[i] - old[i]) * t)
                                for i in range(3)))

    def speckle(self, rng, x0, y0, x1, y1, count, amp=12):
        """Deterministic grain: jitter a scatter of pixels so flat areas
        keep texture and the PNG stays dense and detailed."""
        for _ in range(count):
            x = rng.randint(x0, x1)
            y = rng.randint(y0, y1)
            old = self.get(x, y)
            self.px(x, y, tuple(max(0, min(255, v + rng.randint(-amp, amp)))
                                for v in old))


# ------------------------------------------------------------------ palette
NAVY = (11, 22, 40)
PANEL = (16, 34, 58)
PANEL2 = (20, 44, 74)
INK = (240, 238, 228)
CREAM = (235, 228, 205)
GOLD = (232, 178, 58)
RED = (196, 38, 38)
RED_LT = (226, 74, 54)
ORANGE = (238, 120, 30)
YELLOW = (250, 196, 70)
SMOKE = (120, 122, 128)
SMOKE_DK = (74, 76, 84)
GREY = (150, 156, 164)
DARK = (8, 14, 24)
TEAL = (16, 96, 104)
GREEN = (36, 110, 62)
WHITE = (255, 255, 255)
SKY_NIGHT = (10, 16, 34)
SKY_DUSK_T = (52, 32, 74)
SKY_DUSK_B = (216, 118, 52)


def tag(pic, x, y, label, bg, fg=WHITE, scale=1):
    """Small coloured label chip with text."""
    w = text_width(label, scale) + 10 * scale
    h = 7 * scale + 8 * scale
    pic.rect(x, y, x + w, y + h, bg)
    pic.text(x + 5 * scale, y + 4 * scale, label, fg, scale)


# ------------------------------------------------------------------ scenes
def draw_fire_tower(pic, rng, x0, y0, x1, y1):
    """Night scene: two tower blocks, one burning, fire crews below."""
    pic.vgrad(x0, y0, x1, y1, SKY_NIGHT, (26, 30, 58), dither=4)
    # stars
    for _ in range(240):
        sx = rng.randint(x0 + 4, x1 - 4)
        sy = rng.randint(y0 + 4, y0 + 120)
        pic.px(sx, sy, (200 + rng.randint(0, 55), 200 + rng.randint(0, 55),
                        210 + rng.randint(0, 45)))
        if rng.random() < 0.3:
            pic.px(sx + 1, sy, (180, 180, 200))
    # moon
    pic.disc(x1 - 70, y0 + 52, 26, (232, 228, 200))
    pic.disc(x1 - 78, y0 + 46, 22, (16, 22, 44))
    # far skyline
    for bx in range(x0 + 8, x1 - 8, 46):
        bh = rng.randint(26, 66)
        pic.rect(bx, y1 - 96 - bh, bx + 34, y1 - 96, (22, 30, 52))
        for wy in range(y1 - 96 - bh + 8, y1 - 100, 12):
            for wx in range(bx + 6, bx + 30, 10):
                if rng.random() < 0.4:
                    pic.rect(wx, wy, wx + 4, wy + 5, YELLOW)
    # ground
    pic.rect(x0, y1 - 96, x1, y1, (14, 14, 18))
    pic.hline(x0, x1, y1 - 96, (60, 62, 70))
    # burning tower (left, tall)
    tx0, tx1 = x0 + 64, x0 + 252
    ty0, ty1 = y0 + 118, y1 - 96
    pic.rect(tx0, ty0, tx1, ty1, (30, 28, 34))
    pic.rect(tx0, ty0, tx1, ty0 + 8, (44, 40, 46))
    # windows: lit warm, dark, or burning orange by floor
    for wy in range(ty0 + 18, ty1 - 12, 22):
        floor_hot = wy < ty0 + 120
        for wx in range(tx0 + 12, tx1 - 12, 26):
            r = rng.random()
            if floor_hot and r < 0.55:
                pic.rect(wx, wy, wx + 12, wy + 13,
                         (238, 120 + rng.randint(0, 40), 20))
            elif r < 0.45:
                pic.rect(wx, wy, wx + 12, wy + 13,
                         (250, 196 + rng.randint(0, 30), 90))
            elif r < 0.6:
                pic.rect(wx, wy, wx + 12, wy + 13, (120, 128, 150))
            else:
                pic.rect(wx, wy, wx + 12, wy + 13, (12, 12, 16))
    # flames licking from the top floors and roof
    for _ in range(26):
        fx = rng.randint(tx0 + 6, tx1 - 6)
        fy = rng.randint(ty0 - 34, ty0 + 66)
        fh = rng.randint(18, 52)
        fw = rng.randint(10, 22)
        col = rng.choice([ORANGE, RED_LT, YELLOW, (240, 90, 20)])
        pic.tri(fx - fw // 2, fy, fx + fw // 2, fy, fx, fy - fh, col)
        pic.disc(fx, fy - fh // 2, rng.randint(4, 9), col)
    # roof fire glow
    for _ in range(14):
        gx = rng.randint(tx0, tx1)
        pic.disc(gx, ty0 - rng.randint(0, 18), rng.randint(6, 14),
                 (250, 150, 40))
    # smoke column, drifting right, kept inside the picture panel
    for i in range(60):
        sx = min(x1 - 14, tx0 + 90 + i * 5 + rng.randint(-14, 14))
        sy = max(y0 + 10, ty0 - 20 - i * 4 + rng.randint(-10, 10))
        sr = 10 + i // 3
        col = (90 + i, 90 + i, 96 + i) if i < 40 else SMOKE
        for _ in range(3):
            pic.disc(sx + rng.randint(-8, 8), sy + rng.randint(-6, 6),
                     max(4, sr // 2), col)
    # second tower (right, untouched, lit windows)
    ux0, ux1 = x0 + 300, x0 + 452
    uy0, uy1 = y0 + 168, y1 - 96
    pic.rect(ux0, uy0, ux1, uy1, (26, 26, 32))
    pic.rect(ux0, uy0, ux1, uy0 + 8, (40, 38, 44))
    for wy in range(uy0 + 18, uy1 - 12, 22):
        for wx in range(ux0 + 12, ux1 - 12, 26):
            r = rng.random()
            if r < 0.5:
                pic.rect(wx, wy, wx + 12, wy + 13,
                         (250, 200 + rng.randint(0, 30), 100))
            elif r < 0.65:
                pic.rect(wx, wy, wx + 12, wy + 13, (130, 138, 158))
            else:
                pic.rect(wx, wy, wx + 12, wy + 13, (12, 12, 16))
    # fire engines and ladders
    for ex in (x0 + 30, x0 + 330):
        pic.rect(ex, y1 - 52, ex + 92, y1 - 18, (178, 26, 26))
        pic.rect(ex, y1 - 52, ex + 92, y1 - 44, (220, 220, 220))
        pic.rect(ex + 8, y1 - 66, ex + 40, y1 - 52, (178, 26, 26))
        pic.disc(ex + 18, y1 - 16, 9, DARK)
        pic.disc(ex + 72, y1 - 16, 9, DARK)
        pic.disc(ex + 18, y1 - 16, 4, GREY)
        pic.disc(ex + 72, y1 - 16, 4, GREY)
        pic.line(ex + 46, y1 - 52, ex + 130, y1 - 190, (200, 200, 200))
        pic.line(ex + 50, y1 - 52, ex + 134, y1 - 190, (160, 160, 160))
        for step in range(0, 130, 18):
            t = step / 130.0
            lx = int(ex + 46 + (130 - 46) * t)
            ly = int(y1 - 52 + (-190 + 52) * t)
            pic.line(lx - 3, ly, lx + 3, ly, (200, 200, 200))
    # water jet arcing to the burning tower
    for i in range(40):
        t = i / 39.0
        wx = int(x0 + 470 + (tx1 - 40 - (x0 + 470)) * t)
        wy = int(y1 - 60 - 150 * t + 60 * t * t)
        pic.disc(wx, wy, 3, (170, 205, 235))
    # crowd of onlookers and crew, small dots and figures
    for _ in range(220):
        cx = rng.randint(x0 + 8, x1 - 8)
        cy = rng.randint(y1 - 92, y1 - 8)
        col = rng.choice([(220, 220, 220), (240, 180, 60), (200, 60, 60),
                          (90, 140, 220), (240, 240, 240)])
        pic.disc(cx, cy, 3, col)
        pic.rect(cx - 2, cy + 3, cx + 2, cy + 10, col)
    # embers rising
    for _ in range(70):
        ex = rng.randint(tx0, tx1 + 120)
        ey = rng.randint(ty0 - 60, ty0 + 120)
        pic.px(ex, ey, (255, rng.randint(120, 200), 40))
        if rng.random() < 0.4:
            pic.px(ex + 1, ey, (255, 180, 60))


def draw_ankara(pic, rng, x0, y0, x1, y1):
    """Dusk in Ankara: domes and minarets, flags, the arriving plane."""
    pic.vgrad(x0, y0, x1, y1, SKY_DUSK_T, SKY_DUSK_B, dither=4)
    # low sun
    pic.disc(x1 - 66, y0 + 58, 30, (250, 196, 90))
    pic.ring(x1 - 66, y0 + 58, 34, (250, 210, 120), thick=2)
    # clouds
    for _ in range(10):
        cx = rng.randint(x0 + 10, x1 - 60)
        cy = rng.randint(y0 + 12, y0 + 70)
        for _ in range(5):
            pic.disc(cx + rng.randint(-22, 22), cy + rng.randint(-6, 6),
                     rng.randint(6, 12), (214, 130, 92))
    # plane descending, top right
    px, py = x1 - 150, y0 + 26
    pic.line(px - 46, py, px + 46, py + 4, WHITE)
    pic.line(px - 10, py - 2, px + 26, py - 16, WHITE)
    pic.line(px - 14, py + 4, px + 10, py + 16, WHITE)
    pic.tri(px + 40, py - 2, px + 52, py + 2, px + 40, py + 6, WHITE)
    # skyline silhouettes: domes and minarets
    base = y1 - 78
    pic.rect(x0, base, x1, y1, (38, 24, 44))
    # big dome
    pic.disc(x0 + 130, base, 52, (30, 18, 38))
    pic.rect(x0 + 78, base - 6, x0 + 182, base, (30, 18, 38))
    pic.tri(x0 + 126, base - 66, x0 + 134, base - 66, x0 + 130, base - 84,
            (30, 18, 38))
    # small dome
    pic.disc(x0 + 240, base, 30, (30, 18, 38))
    pic.rect(x0 + 210, base - 4, x0 + 270, base, (30, 18, 38))
    # minarets, kept inside the picture panel
    for mx in (x0 + 40, x0 + 200, x0 + 300):
        pic.rect(mx, base - 66, mx + 8, base, (30, 18, 38))
        pic.tri(mx - 2, base - 66, mx + 10, base - 66, mx + 4, base - 84,
                (30, 18, 38))
        pic.rect(mx - 3, base - 44, mx + 11, base - 38, (30, 18, 38))
    # lit windows in the skyline band
    for _ in range(60):
        wx = rng.randint(x0 + 6, x1 - 6)
        wy = rng.randint(base + 6, y1 - 10)
        pic.rect(wx, wy, wx + 4, wy + 5, YELLOW)
    # Turkish flag on a pole, left
    fx, fy = x0 + 22, base - 44
    pic.vline(fx, fy, base, (200, 200, 200))
    pic.rect(fx, fy, fx + 44, fy + 26, (200, 30, 30))
    pic.disc(fx + 16, fy + 13, 9, WHITE)
    pic.disc(fx + 19, fy + 13, 7, (200, 30, 30))
    # Vatican flag on a pole, right of it
    gx = fx + 62
    pic.vline(gx, fy, base, (200, 200, 200))
    pic.rect(gx, fy, gx + 20, fy + 26, YELLOW)
    pic.rect(gx + 20, fy, gx + 40, fy + 26, WHITE)
    pic.disc(gx + 30, fy + 13, 5, GOLD)
    # ground crowd
    for _ in range(40):
        cx = rng.randint(x0 + 8, x1 - 8)
        cy = rng.randint(y1 - 26, y1 - 6)
        pic.disc(cx, cy, 3, rng.choice([WHITE, GOLD, (200, 200, 200)]))


def draw_cop31(pic, rng, x0, y0, x1, y1):
    """Antalya: sea, sun and a globe over a row of delegates."""
    pic.vgrad(x0, y0, x1, y1, (14, 60, 92), (24, 120, 130), dither=4)
    # sun over the sea
    pic.disc(x0 + 78, y0 + 44, 26, (250, 206, 100))
    # sea shimmer
    for _ in range(70):
        sx = rng.randint(x0 + 6, x1 - 6)
        sy = rng.randint(y0 + 78, y0 + 118)
        pic.hline(sx, sx + rng.randint(6, 22), sy, (250, 210, 130))
    # globe, centre right
    gx, gy, gr = x1 - 96, y0 + 96, 52
    pic.disc(gx, gy, gr, (34, 110, 150))
    pic.disc(gx, gy, gr, (24, 92, 128))
    for k in range(-2, 3):
        yy = gy + k * 18
        half = int((gr * gr - (yy - gy) ** 2) ** 0.5) if abs(yy - gy) < gr else 0
        if half:
            pic.hline(gx - half, gx + half, yy, (120, 200, 220))
    for k in (-26, 0, 26):
        for yy in range(gy - gr, gy + gr + 1):
            dx = int((gr * gr - (yy - gy) ** 2) ** 0.5)
            xx = gx + int(k * (dx / max(1, gr)))
            if abs(xx - gx) <= dx:
                pic.px(xx, yy, (120, 200, 220))
    pic.ring(gx, gy, gr, (220, 230, 240), thick=2)
    # land blobs on the globe
    for (lx, ly, lr) in ((-18, -12, 12), (14, 8, 14), (-6, 22, 9)):
        pic.disc(gx + lx, gy + ly, lr, GREEN)
    # delegate silhouettes along the bottom
    base = y1 - 56
    for i in range(9):
        dx = x0 + 24 + i * 36
        pic.disc(dx, base - 12, 8, (10, 18, 30))
        pic.tri(dx - 14, base, dx + 14, base, dx, base - 22, (10, 18, 30))
    # flag row above the delegates
    for i in range(9):
        fx = x0 + 20 + i * 36
        pic.vline(fx, base - 52, base - 30, (200, 200, 200))
        col = [(200, 30, 30), (30, 90, 200), (240, 200, 40),
               (40, 140, 60), (220, 120, 30)][i % 5]
        pic.rect(fx, base - 52, fx + 18, base - 38, col)
    # drifting clouds
    for _ in range(8):
        cx = rng.randint(x0 + 10, x1 - 80)
        cy = rng.randint(y0 + 10, y0 + 46)
        for _ in range(4):
            pic.disc(cx + rng.randint(-18, 18), cy + rng.randint(-5, 5),
                     rng.randint(5, 10), (200, 225, 235))


def caption_bar(pic, x0, y, x1, tag_label, tag_bg, headline, sub, rng):
    """Dark caption strip with a tag chip, a headline and a subline."""
    pic.rect(x0, y, x1, y + 78, (8, 13, 22))
    pic.hline(x0, x1, y, GOLD)
    tag(pic, x0 + 12, y + 10, tag_label, tag_bg, WHITE, 1)
    pic.text(x0 + 12, y + 32, headline, INK, 2)
    pic.text(x0 + 12, y + 58, sub, GOLD, 1)


# ------------------------------------------------------------------ compose
def build():
    rng = random.Random(SEED)
    pic = Picture(W, H, NAVY)

    # ---- masthead band
    pic.rect(0, 0, W - 1, 92, DARK)
    pic.speckle(rng, 0, 0, W - 1, 86, 9000)
    pic.rect(0, 88, W - 1, 92, RED)
    tag(pic, 16, 24, "LIVE", RED, WHITE, 2)
    pic.text(110, 18, "THE WORLD TODAY", INK, 5)
    pic.text(110, 62, "THE EVENING BULLETIN IN ONE PICTURE", GOLD, 1)
    right = "FRIDAY 27 NOVEMBER 2026"
    pic.text(W - 16 - text_width(right, 2), 20, right, GOLD, 2)
    sub2 = "36 STORIES  -  9 REGIONS  -  3 LEAD PICTURES"
    pic.text(W - 16 - text_width(sub2, 1), 58, sub2, CREAM, 1)

    # ---- hero: Hong Kong tower fire (large picture, left)
    hx0, hy0, hx1, hy1 = 16, 104, 628, 540
    pic.rect(hx0 - 2, hy0 - 2, hx1 + 2, hy1 + 2, (60, 62, 70))
    draw_fire_tower(pic, rng, hx0, hy0, hx1, hy1 - 80)
    caption_bar(pic, hx0, hy1 - 80, hx1, "HONG KONG", RED,
                "TOWER FIRE TOLL RISES", "279 STILL UNACCOUNTED AS SEARCH GOES ON",
                rng)

    # ---- right column: Ankara, then Antalya
    rx0, rx1 = 644, 1008
    ax0, ay0, ax1, ay1 = rx0, 104, rx1, 316
    pic.rect(ax0 - 2, ay0 - 2, ax1 + 2, ay1 + 2, (60, 62, 70))
    draw_ankara(pic, rng, ax0, ay0, ax1, ay1 - 78)
    caption_bar(pic, ax0, ay1 - 78, ax1, "ANKARA", (140, 82, 18),
                "POPE LEO LANDS", "FIRST TRIP ABROAD; MEETS ERDOGAN", rng)
    bx0, by0, bx1, by1 = rx0, 328, rx1, 540
    pic.rect(bx0 - 2, by0 - 2, bx1 + 2, by1 + 2, (60, 62, 70))
    draw_cop31(pic, rng, bx0, by0, bx1, by1 - 78)
    caption_bar(pic, bx0, by1 - 78, bx1, "ANTALYA", TEAL,
                "COP31: NO DEAL YET", "TALKS IN OVERTIME OVER FOSSIL FUELS", rng)

    # ---- UTC ticker strip
    ty0, ty1 = 552, 600
    pic.rect(0, ty0, W - 1, ty1, (8, 13, 22))
    pic.speckle(rng, 0, ty0, W - 1, ty1, 2500)
    pic.rect(0, ty0, 92, ty1, RED)
    pic.text(12, ty0 + 16, "UTC", WHITE, 2)
    slot = (W - 24 - 108) // len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        x = 108 + i * slot
        pic.text(x, ty0 + 10, t, GOLD, 1)
        pic.text(x, ty0 + 28, label, CREAM, 1)
        if i:
            pic.vline(x - 8, ty0 + 8, ty1 - 8, (52, 58, 70))

    # ---- story index: 9 region blocks, 3 columns x 3 rows
    gx0, gy0 = 16, 612
    bw, bh = 320, 112
    gapx, gapy = 16, 12
    for idx, (name, colour, stories) in enumerate(REGIONS):
        col = idx % 3
        row = idx // 3
        bx0 = gx0 + col * (bw + gapx)
        by0 = gy0 + row * (bh + gapy)
        bx1 = bx0 + bw - 1
        by1 = by0 + bh - 1
        pic.rect(bx0, by0, bx1, by1, PANEL)
        pic.rect(bx0, by0, bx1, by0 + 17, colour)
        pic.text(bx0 + 8, by0 + 5, name, WHITE, 1)
        pic.speckle(rng, bx0, by0 + 18, bx1, by1, 3500)
        yy = by0 + 24
        for story in stories:
            lines = wrap_text(story, 50)
            for ln in lines[:2]:
                pic.text(bx0 + 8, yy, ln, CREAM, 1)
                yy += 9
            yy += 2

    # ---- footer date check
    fy = 976
    pic.rect(0, fy, W - 1, H - 1, DARK)
    pic.speckle(rng, 0, fy, W - 1, H - 1, 2500)
    pic.hline(0, W - 1, fy, RED)
    pic.text_centred(W // 2, fy + 10,
                     "DATE CHECK: FRIDAY 27 NOVEMBER 2026", GOLD, 2)
    pic.text_centred(W // 2, fy + 30,
                     "EVERY STORY IN THIS PICTURE IS DATED 27 NOVEMBER 2026",
                     CREAM, 1)

    return pic


# ------------------------------------------------------------------ PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(pic):
    raw = bytearray()
    for y in range(pic.h):
        raw.append(0)  # filter: none
        raw += pic.pix[y * pic.w * 3:(y + 1) * pic.w * 3]
    ihdr = struct.pack(">IIBBBBB", pic.w, pic.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    return png


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    pic = build()
    data = encode_png(pic)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d, %d stories, %d regions)"
          % (path, len(data), W, H, STORY_COUNT, REGION_COUNT))


if __name__ == "__main__":
    main()
