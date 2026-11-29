# The World Today — 28 November 2026 in One Image

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/dabvidgrifin-create/news-image-20261128-dabvid-v2/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/dabvidgrifin-create/news-image-20261128-dabvid-v2/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper front page that sums up Saturday, 28 November 2026 in a single
1024×1024 image — built from scratch in pure Python, no external libraries.

## What's on the page

- **Hero — Los Angeles earthquake:** magnitude 5.0 off Manhattan Beach at
  9:30 a.m. PT, 40+ aftershocks, windows shattered at LAX, and Delta 1972
  ordered to "go around" on short final. Skyline, plane on approach and a
  clean seismograph strip.
- **New York:** the 100th Macy's parade, two days late — the first weather
  postponement in 102 years.
- **Taiwan:** the KMT keeps Taipei; Mayor Chiang Wan-an re-elected.
- **Australia:** the Coalition wins Victoria, ending 12 years of Labor rule;
  Jess Wilson set to become the first woman premier.
- **Falklands:** a tribunal rejects Argentina's bid to halt UK oil drilling.
- **Gaza:** MSF says two of its staff were killed in a strike on its Gaza
  City clinic and demands an inquiry.
- **Economy:** US Black Friday online spending up 11% to a record $13.1bn.
- **Ticker:** the UK DWP cyberattack, Netanyahu's rotation offer to
  Eisenkot, protests in Tirana, 162 drones over Ukraine, Hera's crater on
  Dimorphos, and France's technical recession.

Every fact comes from `FACTS.md` — nothing invented, no numbers or names
beyond the verified sources listed there.

## How it is built

`main.py` uses only the Python standard library (`os`, `struct`, `zlib`,
`math`). It draws with its own primitives (rectangles, lines, polygons,
ellipses), renders text with a hand-written 5×7 bitmap font (ASCII only),
and encodes the PNG by hand. The output is deterministic: two runs produce
byte-for-byte identical files.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# -> out/entry.png (1024x1024)
```
