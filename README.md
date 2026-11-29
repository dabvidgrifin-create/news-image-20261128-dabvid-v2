# The World Today — 28 November 2026 in One Image

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![Rank](https://make.fun/badge/news-image-20261128/dabvidgrifin-create/news-image-20261128-dabvid-v2/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/dabvidgrifin-create/news-image-20261128-dabvid-v2/reward.svg)](https://make.fun/bounty/news-image-20261128)

A newspaper front page that sums up Saturday, 28 November 2026 in a single
1024×1024 image — built from scratch in pure Python, no external libraries.
41 dated stories from 31 places, every fact checked against dated reports
in `FACTS.md`.

## What's on the page

- **Date check, printed on the page:** every story was reported on
  Saturday 28 November 2026; stories whose event happened on an earlier
  day are marked (THU), (FRI), (WED) or (MON) on the page. Nothing from
  Sunday 29 November appears.
- **Hero — Los Angeles earthquake:** magnitude 5.0 off Manhattan Beach at
  9:30 a.m. PT, the biggest LA quake since 2014, felt by 15.8 million
  people; windows shattered at LAX and Delta 1972 was ordered to
  "go around" on short final. Skyline with depth, a redrawn plane with a
  real contrail, and a seismogram with a labelled M4.5 aftershock.
- **4 leads with illustrations:** the school blast in Kunar, Afghanistan
  (10 killed, 110 wounded); Taiwan votes YES to nuclear power, 61.99%,
  and re-elects Taipei mayor Chiang Wan-an; the Myanmar military bombs a
  wedding in Moe Bye (21 killed); the 100th Macy's parade, two days late —
  the first weather postponement ever.
- **World map:** redrawn continents (the Atlantic gap, the Mediterranean
  between Europe and Africa, South America tapering south, the African
  horn and west bulge, Australia with Cape York and the Bight) with a dot
  for 18 key locations, each labelled with a leader line kept clear of
  its dot and the other labels.
- **36 more stories** in four columns: Victoria's landslide (Coalition 61,
  Labor 4; Wilson the first woman to win the premiership at the polls),
  the record drone night (Russia claims 1,246 downed), Sea Lion (ITLOS
  18–3, no drilling before 21 March 2027), MSF in Gaza (17th staff member killed),
  Spain's Sunday election, 14 migrants dead off the Canaries, Black
  Friday's record $13.1bn, and 29 more from Europe, Africa, Asia, Latin
  America, the Middle East and Oceania.
- **UTC timeline** of the day (05:30 Kunar blast to 19:41 aftershock) and
  an **ALSO TODAY** ticker with eight more items.

Every fact comes from `FACTS.md` — nothing invented, no numbers or names
beyond the verified sources listed there.

## How it is built

`main.py` uses only the Python standard library (`os`, `struct`, `zlib`,
`math`). It draws with its own primitives (rectangles, lines, polygons,
ellipses), renders headlines with a hand-drawn serif stroke font (the 5×7
bitmap font is kept only for small text and the ticker), and encodes the
PNG by hand. The output is deterministic: two runs produce byte-for-byte
identical files.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# -> out/entry.png (1024x1024)
```
