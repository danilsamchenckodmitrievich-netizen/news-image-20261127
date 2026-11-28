"""The World in One Day - 27 November 2026.

Deterministic newspaper-style image, 1024x1024 PNG under 1 MiB.
Pure Python standard library only. No PIL, no network, no clock,
no randomness. Text is rendered with a built-in 5x7 bitmap font
drawn pixel by pixel onto an RGB canvas, then encoded as PNG
manually with zlib (filter 0, IHDR / IDAT / IEND, CRCs).

Writes /output/entry.png, falling back to output/entry.png next
to this file when /output is not writable.
"""

import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

PAPER = (253, 251, 243)
INK = (17, 17, 17)
GREY = (90, 88, 80)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RULE = (17, 17, 17)
LIGHT = (232, 228, 214)

# 5x7 bitmap font: each glyph is 7 rows of 5 characters, '#' = ink.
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
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01111", "01000", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10111", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11111", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "00000", "01100", "00000", "01100", "01100"),
    ";": ("00000", "01100", "00000", "01100", "00100", "01000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    "*": ("00000", "01010", "01110", "11111", "01110", "01010", "00000"),
    "&": ("01110", "10001", "10100", "01000", "10101", "10001", "01111"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "\u2013": ("00000", "00000", "00000", "01111", "00000", "00000", "00000"),
    "\u2019": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "\u201c": ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "\u201d": ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}

# Normalise characters the font has no separate glyph for.
ALIASES = {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"'}


def glyph(ch):
    if ch in FONT:
        return FONT[ch]
    if ch in ALIASES:
        return FONT[ALIASES[ch]]
    return FONT["?"]


def text_width(text, scale):
    return len(text) * 6 * scale


def line_height(scale):
    return 7 * scale + 3


class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)
        r, g, b = colour
        for i in range(0, len(self.pixels), 3):
            self.pixels[i] = r
            self.pixels[i + 1] = g
            self.pixels[i + 2] = b

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = colour[0]
                self.pixels[i + 1] = colour[1]
                self.pixels[i + 2] = colour[2]

    def draw_text(self, x, y, text, scale, colour):
        cx = x
        for ch in text:
            rows = glyph(ch)
            for ry in range(7):
                row = rows[ry]
                for rx in range(5):
                    if row[rx] == "1":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set_pixel(cx + rx * scale + dx, y + ry * scale + dy, colour)
            cx += 6 * scale
        return cx

    def draw_centered(self, y, text, scale, colour, cx0=0, cx1=None):
        if cx1 is None:
            cx1 = self.width
        w = text_width(text, scale)
        self.draw_text(cx0 + (cx1 - cx0 - w) // 2, y, text, scale, colour)


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    max_chars = max(1, max_width // (6 * scale))
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur == "":
            candidate = word
        else:
            candidate = cur + " " + word
        if len(candidate) <= max_chars:
            cur = candidate
        else:
            if cur != "":
                lines.append(cur)
            # A single over-long word is hard-split.
            while len(word) > max_chars:
                lines.append(word[:max_chars])
                word = word[max_chars:]
            cur = word
    if cur != "":
        lines.append(cur)
    return lines


def draw_wrapped(canvas, x, y, text, scale, colour, max_width, max_lines=None):
    lines = wrap_text(text, scale, max_width)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        # Mark truncation on the last line.
        last = lines[-1]
        if len(last) > 3:
            lines[-1] = last[:-3] + "..."
    for i, line in enumerate(lines):
        canvas.draw_text(x, y + i * line_height(scale), line, scale, colour)
    return lines


def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for yy in range(canvas.height):
        raw.append(0)
        start = yy * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


MASTHEAD = "THE WORLD IN ONE DAY"
DATELINE = "FRIDAY, 27 NOVEMBER 2026 \u2022 ALL TIMES UTC \u2022 ONE DAY, TEN REGIONS"

MAIN = [
    ("EUROPE \u2014 BRUSSELS",
     "EU budget talks fail as Ukraine loan stalls",
     "After more than 12 hours in Brussels, EU leaders could not agree the 2028\u20132034 budget. Twenty-four states backed a 45bn euro loan for Ukraine in 2027, but no final decision until December."),
    ("MIDDLE EAST \u2014 KUWAIT",
     "Two Italians killed in Kuwait drone attack",
     "Two Italian defence technicians died after a drone attack on a vital facility in Kuwait, which Kuwaiti authorities attributed to Iran. Tehran denied involvement."),
    ("NORTH AMERICA \u2014 NEW YORK",
     "Thanksgiving storm cuts power to 800,000",
     "A powerful storm swept the US East Coast on Thanksgiving, flooding streets, delaying flights and leaving more than 800,000 people without power. New York postponed the Macy's parade."),
    ("AFRICA \u2014 CONGO",
     "Ebola cases pass 12,000 in Congo",
     "The Ebola outbreak in the Democratic Republic of Congo reached 12,021 confirmed cases and 5,904 deaths, government data showed, as fighting in Ituri forced aid workers out."),
]

MORE = [
    ("EASTERN EUROPE",
     "Russia launches 155 drones overnight",
     "Air defences downed 110; strikes hit 27 sites and killed one man in Zaporizhzhia."),
    ("MIDDLE EAST",
     "Israeli strikes kill 10 in Gaza",
     "Hamas said it would consult other factions on how to answer the continued attacks."),
    ("ARABIAN PENINSULA",
     "Houthi strike hits Aramco refinery",
     "An attack on the Jazan refinery killed one Nepali worker and halted some operations."),
    ("OCEANIA",
     "Election ends in a deadlocked parliament",
     "New Zealand's ruling coalition holds 65 of 130 seats, one short of a majority."),
    ("SOUTHERN EUROPE",
     "Snap election looms over housing crisis",
     "Spain votes on 29 November as protests over housing grow."),
    ("EAST ASIA",
     "North Korea calls for nuclear expansion",
     "Kim Jong Un urged a bigger nuclear programme."),
]

TICKER = "ALSO: Puerto Rico protests soaring power bills \u2022 France slips into a technical recession \u2022 Indonesia mine flood kills 13"
FOOTER = "REGIONS: EUROPE \u2022 MIDDLE EAST \u2022 NORTH AMERICA \u2022 AFRICA \u2022 EASTERN EUROPE \u2022 ARABIAN PENINSULA \u2022 OCEANIA \u2022 SOUTHERN EUROPE \u2022 EAST ASIA \u2022 CARIBBEAN"


def render():
    c = Canvas(W, H, PAPER)
    # Outer frame.
    c.fill_rect(14, 14, W - 28, 4, INK)
    c.fill_rect(14, H - 18, W - 28, 4, INK)
    c.fill_rect(14, 14, 4, H - 28, INK)
    c.fill_rect(W - 18, 14, 4, H - 28, INK)

    # Masthead.
    c.draw_centered(36, MASTHEAD, 6, INK)
    c.fill_rect(36, 92, W - 72, 3, INK)
    c.fill_rect(36, 98, W - 72, 1, INK)
    c.draw_centered(110, DATELINE, 2, GREY)
    c.fill_rect(36, 132, W - 72, 2, INK)

    # Four main stories, 2 x 2 grid.
    cell_w = 464
    cell_h = 232
    gap_x = 24
    gap_y = 12
    x0 = 36
    y0 = 146
    for idx, (kicker, headline, body) in enumerate(MAIN):
        col = idx % 2
        row = idx // 2
        x = x0 + col * (cell_w + gap_x)
        y = y0 + row * (cell_h + gap_y)
        c.draw_text(x, y, kicker, 2, RED)
        c.fill_rect(x, y + 18, cell_w, 1, LIGHT)
        draw_wrapped(c, x, y + 26, headline, 3, INK, cell_w, max_lines=2)
        draw_wrapped(c, x, y + 26 + 2 * line_height(3), body, 2, INK, cell_w, max_lines=5)
        if col == 0:
            c.fill_rect(x + cell_w + 12, y, 1, cell_h, LIGHT)

    # More stories header.
    more_y = 146 + 2 * cell_h + gap_y + 14
    c.draw_text(36, more_y, "MORE STORIES", 2, NAVY)
    c.fill_rect(36, more_y + 20, W - 72, 2, INK)

    # Six more stories, 2 columns x 3 rows.
    m_y0 = more_y + 30
    m_h = 74
    m_gap = 6
    for idx, (kicker, headline, body) in enumerate(MORE):
        col = idx % 2
        row = idx // 2
        x = x0 + col * (cell_w + gap_x)
        y = m_y0 + row * (m_h + m_gap)
        c.draw_text(x, y, kicker, 2, RED)
        head_lines = draw_wrapped(c, x, y + 18, headline, 2, INK, cell_w, max_lines=2)
        body_max = 1 if len(head_lines) > 1 else 2
        body_y = y + 18 + len(head_lines) * line_height(2)
        draw_wrapped(c, x, body_y, body, 2, GREY, cell_w, max_lines=body_max)
        if col == 0:
            c.fill_rect(x + cell_w + 12, y, 1, m_h, LIGHT)

    # Ticker band.
    tick_y = m_y0 + 3 * m_h + 2 * m_gap + 8
    c.fill_rect(36, tick_y, W - 72, 42, BLACK)
    tick_lines = wrap_text(TICKER, 2, W - 72 - 24)
    ty = tick_y + 5
    for line in tick_lines[:2]:
        c.draw_centered(ty, line, 2, WHITE, cx0=36, cx1=W - 36)
        ty += line_height(2)

    # Footer.
    foot_y = tick_y + 42 + 8
    draw_wrapped(c, 36, foot_y, FOOTER, 2, GREY, W - 72, max_lines=2)
    return c


def main():
    canvas = render()
    data = encode_png(canvas)
    target = Path("/output/entry.png")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    except OSError:
        fallback = Path(__file__).resolve().parent / "output" / "entry.png"
        fallback.parent.mkdir(parents=True, exist_ok=True)
        fallback.write_bytes(data)
        target = fallback
    print("wrote %s (%d bytes)" % (target, len(data)))


if __name__ == "__main__":
    main()
