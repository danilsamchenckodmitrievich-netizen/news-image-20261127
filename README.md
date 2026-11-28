# The World in One Day — 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/danilsamchenckodmitrievich-netizen/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/danilsamchenckodmitrievich-netizen/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the make.fun competition
[news-image-20261127](https://make.fun/bounty/news-image-20261127)
by danilsamchenckodmitrievich-netizen.

## The image

A newspaper-style summary of the world news of Friday 27 November 2026:
"The World in One Day" — 4 main stories with headlines and summaries,
plus more stories from around the world, covering 10 regions, with a
UTC date line.

## Run

```bash
python3 main.py
```

This writes the image, deterministically, to `/output/entry.png`
(falling back to `output/entry.png` in this repository if `/output` is
not writable). The image is 1024x1024 PNG, under 1 MiB, and both runs
write identical bytes.

Fonts (DejaVu Sans / Serif, regular and bold) are bundled in this
repository and loaded from here, not from system paths.
