#!/usr/bin/env python3
"""news-image-20261206: draw a one-page newspaper front page summing up
the world news of Sunday 6 December 2026.

Pure Python standard library only: no network, no system fonts, no PIL.
The image is rasterised into an RGB buffer with an embedded 5x7 bitmap
font and encoded to PNG by hand (zlib + CRC32). Output is deterministic:
no timestamps, no randomness, no environment-dependent data.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels, "#" = ink, "." = blank.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "00111", "01001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "10110", "11001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "00111", "01001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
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
    ";": ("00000", "01100", "00000", "01100", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (139, 0, 0)
GREY = (90, 90, 90)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0:1] * 0)  # placeholder, replaced below
        self.px = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, w * h * 3, 3):
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def text_width(self, text, scale):
        return len(text) * 6 * scale

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                raise ValueError("no glyph for character: %r" % ch)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(x + col * scale + dx,
                                         y + row * scale + dy, color)
            x += 6 * scale
        return x

    def draw_centered(self, y, text, scale, color, cx=512):
        w = self.text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, scale, color)

    def wrap(self, text, scale, max_width):
        """Greedy word wrap; returns list of lines."""
        lines = []
        for para in text.split("\n"):
            words = para.split(" ")
            cur = ""
            for word in words:
                trial = word if not cur else cur + " " + word
                if self.text_width(trial, scale) <= max_width:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines


# ---------------------------------------------------------------- png
def encode_png(canvas):
    def chunk(ctype, data):
        out = struct.pack(">I", len(data)) + ctype + data
        out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------- content
# Every fact below was verified against at least two independent sources
# on 6 December 2026 (Reuters/AP/AFP/WSJ/CNN/Al Jazeera/Dawn/SCMP).
LEAD = {
    "kicker": "UNITED STATES",
    "headline": ["FORT HOOD GUNMAN", "EXECUTED BY FIRING SQUAD"],
    "deck": ("Nidal Hasan, who killed 13 people in the 2009 shooting at "
             "Fort Hood, Texas, was executed on Saturday: the first US "
             "military execution since 1961, and the first by firing "
             "squad since 1945. President Trump called it an act of "
             "justice."),
    "source": "Sources: US Army, CNN, WSJ, Al Jazeera",
}

STORIES = [
    {
        "kicker": "PAKISTAN",
        "headline": "EIGHT HOSTAGES KILLED IN RAID ON COPPER MINE",
        "body": ("Gunmen stormed the Reko Diq copper-gold mine in "
                 "Balochistan and seized dozens of workers. Troops ended "
                 "the siege on Saturday, but eight hostages were killed: "
                 "five Pakistanis, two South Africans and one Australian. "
                 "More than 950 people were rescued. The separatist "
                 "Balochistan Liberation Front claimed the attack."),
        "source": "Sources: Al Jazeera, SCMP, Daily Star",
    },
    {
        "kicker": "CHINA",
        "headline": "26 KILLED IN HIGHWAY TUNNEL FIRE",
        "body": ("A truck caught fire inside the Jikeng tunnel in Fujian "
                 "province late on Friday, trapping vehicles behind it in "
                 "thick smoke. Twenty-six people were killed, most of them "
                 "passengers on a bus behind the truck. It was called the "
                 "deadliest road tunnel fire in years."),
        "source": "Sources: AFP, Dawn, Geo News",
    },
    {
        "kicker": "MIDDLE EAST",
        "headline": "US F-16 DOWN NEAR HORMUZ; PILOT RESCUED",
        "body": ("An American F-16 went down near the Strait of Hormuz on "
                 "Friday and its pilot ejected. A US drone boat picked him "
                 "up; he is in good condition. The cause is under "
                 "investigation: US officials suspect a missile strike, "
                 "while Iran claims friendly fire."),
        "source": "Sources: WSJ, Dawn, Military Times",
    },
    {
        "kicker": "UNITED STATES",
        "headline": "TRUMP DEFENDS IRAN WAR AT REAGAN LIBRARY",
        "body": ("President Donald Trump used a speech at the Reagan "
                 "National Defense Forum to defend his war in Iran, his "
                 "tariffs and the US operation in Venezuela, weeks after "
                 "Republicans lost both houses of Congress. He urged "
                 "Congress to approve $1.5 trillion in military spending."),
        "source": "Sources: AP, Breaking Defense, NY Post",
    },
]

TICKER = [
    "RIYADH: Saudi air defences shot down a Houthi missile and a drone "
    "aimed at the capital; the coalition hit back at the Houthis.",
    "WASHINGTON: Trump named UN ambassador Mike Waltz as his new White "
    "House press secretary.",
]


def draw_page():
    c = Canvas(W, H, PAPER)
    mx = 36                      # side margin
    cw = W - 2 * mx              # content width = 952

    # ---- masthead
    c.draw_centered(26, "THE WORLD TODAY", 8, INK)
    c.hline(mx, 96, cw, INK, 2)
    c.draw_centered(106, "SUNDAY  \u2022  6 DECEMBER 2026", 3, RED)
    c.hline(mx, 136, cw, INK, 4)
    c.hline(mx, 143, cw, INK, 1)

    # ---- lead story
    y = 156
    c.draw_text(mx, y, LEAD["kicker"], 2, RED)
    y += 22
    for line in LEAD["headline"]:
        c.draw_text(mx, y, line, 5, INK)
        y += 40
    y += 6
    for line in c.wrap(LEAD["deck"], 2, cw):
        c.draw_text(mx, y, line, 2, INK)
        y += 19
    y += 4
    c.draw_text(mx, y, LEAD["source"], 1, GREY)
    y += 22
    c.hline(mx, y, cw, INK, 2)
    y += 14

    # ---- 2x2 story grid
    col_w = (cw - 24) // 2
    row_h = 260
    for idx, st in enumerate(STORIES):
        row, col = divmod(idx, 2)
        x0 = mx + col * (col_w + 24)
        y0 = y + row * (row_h + 12)
        if col == 1:
            c.vline(x0 - 12, y0, row_h, INK, 1)
        cy = y0
        c.draw_text(x0, cy, st["kicker"], 2, RED)
        cy += 22
        for line in c.wrap(st["headline"], 3, col_w):
            c.draw_text(x0, cy, line, 3, INK)
            cy += 26
        cy += 4
        for line in c.wrap(st["body"], 2, col_w):
            c.draw_text(x0, cy, line, 2, INK)
            cy += 19
        cy += 4
        c.draw_text(x0, cy, st["source"], 1, GREY)
        assert cy + 7 <= y0 + row_h, "cell overflow: %s" % st["kicker"]
        if row == 0:
            c.hline(mx, y0 + row_h, cw, INK, 1)
    y = y + 2 * row_h + 12 + 12

    # ---- footer ticker
    c.hline(mx, y, cw, INK, 2)
    y += 8
    ticker_lines = []
    for item in TICKER:
        ticker_lines.extend(c.wrap(item, 2, cw - 24))
    band_h = 12 + 19 * len(ticker_lines)
    c.rect(mx, y, cw, band_h, INK)
    ty = y + 8
    for line in ticker_lines:
        c.draw_text(mx + 12, ty, line, 2, WHITE)
        ty += 19
    y = y + band_h + 8
    c.draw_centered(y, "Sources: Reuters, AP, AFP, WSJ, CNN, Al Jazeera, "
                    "Dawn, SCMP. Every fact checked against two sources.",
                    1, GREY)
    assert y + 7 <= H, "page overflow: content ends at y=%d" % (y + 7)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    data = encode_png(draw_page())
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
