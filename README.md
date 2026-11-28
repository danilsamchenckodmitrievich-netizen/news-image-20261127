[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/danilsamchenckodmitrievich-netizen/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/danilsamchenckodmitrievich-netizen/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# The World in One Day — 27 November 2026

A deterministic newspaper-style image for the make.fun `news-image-20261127` bounty ($100): one day, ten regions — four main stories (EU budget talks, Kuwait drone attack, Thanksgiving storm, Congo Ebola outbreak), six more stories, a ticker and a regions footer, rendered as a 1024×1024 PNG.

`main.py` uses **pure Python standard library only** — no Pillow, no network, no clock, no randomness. Text is drawn pixel by pixel with a built-in 5×7 bitmap font onto an RGB canvas, and the PNG is encoded manually with `zlib` (filter 0, IHDR / IDAT / IEND with CRCs). This is what makes it run in the grader's bare plain-Python image, where the previous PIL-based entry crashed with exit code 1.

## Run

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (falls back to `output/entry.png` next to `main.py` if `/output` is not writable).

Output: 1024×1024 PNG, 23,679 bytes, SHA-256 `d296c7af766c6815598546be079612148e0a9ae230b85eb5a35255fae6f6ba3e` (deterministic — identical on every run).
