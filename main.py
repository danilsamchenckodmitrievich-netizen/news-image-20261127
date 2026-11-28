#!/usr/bin/env python3
"""The World in One Day — 27 November 2026.

Deterministic newspaper-style image of the world news of
Friday 27 November 2026. No network, no clock, no randomness:
the same program always writes the same PNG bytes.

Writes /output/entry.png (fallback: output/entry.png next to
this file), PNG, 1024x1024, under 1 MiB.
"""

import hashlib
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 246, 227)
INK = (17, 17, 17)
RED = (139, 26, 26)
BLUE = (26, 58, 107)
GREY = (90, 90, 90)
RULE = (17, 17, 17)

MASTHEAD = "THE WORLD IN ONE DAY"
DATELINE = "FRIDAY, 27 NOVEMBER 2026  •  ALL TIMES UTC  •  ONE DAY, TEN REGIONS"

MAIN = [
    (
        "EUROPE — BRUSSELS",
        "EU budget talks fail as Ukraine loan stalls",
        "After more than 12 hours in Brussels, EU leaders could "
        "not agree the 2028–2034 budget. Twenty-four states backed "
        "a 45bn euro loan for Ukraine in 2027, but no final "
        "decision until December.",
    ),
    (
        "MIDDLE EAST — KUWAIT",
        "Two Italians killed in Kuwait drone attack",
        "Two Italian defence technicians died after a drone attack "
        "on a vital facility in Kuwait, which Kuwaiti authorities "
        "attributed to Iran. Tehran denied involvement.",
    ),
    (
        "NORTH AMERICA — NEW YORK",
        "Thanksgiving storm cuts power to 800,000",
        "A powerful storm swept the US East Coast on Thanksgiving, "
        "flooding streets, delaying flights and leaving more than "
        "800,000 people without power. New York postponed the "
        "Macy's parade.",
    ),
    (
        "AFRICA — CONGO",
        "Ebola cases pass 12,000 in Congo",
        "The Ebola outbreak in the Democratic Republic of Congo "
        "reached 12,021 confirmed cases and 5,904 deaths, "
        "government data showed, as fighting in Ituri forced "
        "aid workers out.",
    ),
]

MORE = [
    (
        "EASTERN EUROPE",
        "Russia launches 155 drones overnight",
        "Air defences downed 110; strikes hit 27 sites and killed "
        "one man in Zaporizhzhia.",
    ),
    (
        "MIDDLE EAST",
        "Israeli strikes kill 10 in Gaza",
        "Hamas said it would consult other factions on how to "
        "answer the continued attacks.",
    ),
    (
        "ARABIAN PENINSULA",
        "Houthi strike hits Aramco refinery",
        "An attack on the Jazan refinery killed one Nepali worker "
        "and halted some operations.",
    ),
    (
        "OCEANIA",
        "Election ends in a deadlocked parliament",
        "New Zealand's ruling coalition holds 65 of 130 seats, "
        "one short of a majority.",
    ),
    (
        "SOUTHERN EUROPE",
        "Snap election looms over housing crisis",
        "Spain votes on 29 November as protests over housing grow.",
    ),
    (
        "EAST ASIA",
        "North Korea calls for nuclear expansion",
        "Kim Jong Un urged a bigger nuclear programme.",
    ),
]

TICKER = (
    "ALSO: Puerto Rico protests soaring power bills  •  France slips "
    "into a technical recession  •  Indonesia mine flood kills 13"
)

FOOTER = (
    "REGIONS: EUROPE • MIDDLE EAST • NORTH AMERICA • AFRICA • "
    "EASTERN EUROPE • ARABIAN PENINSULA • OCEANIA • "
    "SOUTHERN EUROPE • EAST ASIA • CARIBBEAN"
)


def _font(name, size):
    here = Path(__file__).resolve().parent
    candidates = [
        here / name,
        Path("/usr/share/fonts/truetype/dejavu") / name,
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(str(path), size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def fonts():
    return {
        "mast": _font("DejaVuSerif-Bold.ttf", 56),
        "date": _font("DejaVuSans-Bold.ttf", 16),
        "kicker": _font("DejaVuSans-Bold.ttf", 15),
        "head": _font("DejaVuSerif-Bold.ttf", 26),
        "body": _font("DejaVuSans.ttf", 16),
        "more_head": _font("DejaVuSans-Bold.ttf", 17),
        "more_body": _font("DejaVuSans.ttf", 14),
        "section": _font("DejaVuSans-Bold.ttf", 18),
        "small": _font("DejaVuSans.ttf", 13),
    }


def wrap(draw, text, font, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=font) <= max_width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, max_width, fill, spacing=4):
    for line in wrap(draw, text, font, max_width):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y


def pick_destination():
    preferred = Path("/output/entry.png")
    try:
        preferred.parent.mkdir(parents=True, exist_ok=True)
        return preferred
    except OSError:
        local = Path(__file__).resolve().parent / "output" / "entry.png"
        local.parent.mkdir(parents=True, exist_ok=True)
        return local


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f = fonts()
    mx = 32

    # Masthead.
    d.text((mx, 26), MASTHEAD, font=f["mast"], fill=INK)
    d.line([(mx, 104), (W - mx, 104)], fill=RULE, width=3)
    d.text((mx, 114), DATELINE, font=f["date"], fill=RED)
    d.line([(mx, 142), (W - mx, 142)], fill=RULE, width=1)

    # Four main stories, 2 x 2 grid.
    col_w = (W - 2 * mx - 24) // 2
    row_h = 246
    top = 156
    for i, (kicker, head, body) in enumerate(MAIN):
        col = i % 2
        row = i // 2
        x = mx + col * (col_w + 24)
        y = top + row * row_h
        d.line([(x, y), (x + col_w, y)], fill=RED, width=3)
        d.text((x, y + 10), kicker, font=f["kicker"], fill=RED)
        y2 = draw_wrapped(d, x, y + 34, head, f["head"], col_w, INK, spacing=2)
        draw_wrapped(d, x, y2 + 6, body, f["body"], col_w, INK, spacing=3)

    # More stories section.
    sec_y = 656
    d.line([(mx, sec_y), (W - mx, sec_y)], fill=RULE, width=3)
    d.text((mx, sec_y + 10), "MORE FROM AROUND THE WORLD", font=f["section"], fill=BLUE)
    more_top = sec_y + 42
    more_row_h = 82
    for i, (kicker, head, body) in enumerate(MORE):
        col = i % 2
        row = i // 2
        x = mx + col * (col_w + 24)
        y = more_top + row * more_row_h
        d.text((x, y), kicker, font=f["kicker"], fill=RED)
        y2 = draw_wrapped(d, x, y + 20, head, f["more_head"], col_w, INK, spacing=1)
        draw_wrapped(d, x, y2 + 2, body, f["more_body"], col_w, GREY, spacing=2)

    # Ticker and footer.
    tick_y = 940
    d.line([(mx, tick_y), (W - mx, tick_y)], fill=RULE, width=1)
    draw_wrapped(d, mx, tick_y + 8, TICKER, f["more_body"], W - 2 * mx, INK, spacing=2)
    d.line([(mx, 972), (W - mx, 972)], fill=RULE, width=1)
    draw_wrapped(d, mx, 980, FOOTER, f["small"], W - 2 * mx, GREY, spacing=2)
    return img


def main():
    dest = pick_destination()
    img = build()
    img.save(dest, format="PNG")
    data = dest.read_bytes()
    print(f"Wrote {len(data)} bytes to {dest}")
    print(f"Size: {img.size}, SHA256: {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
