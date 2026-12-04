[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/leonsis6/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/leonsis6/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Bounty: https://make.fun/bounty/news-image-20261204

# news-image-20261204 — Friday 4 December 2026, in one image

A one-page newspaper summing up Friday 4 December 2026 (UTC): 29 stories across
6 continents — Papua riot toll 62, Kyiv mourns 13, RBI hikes to 6.00%, KOSPI
-5.01%, Woolworths 14M breach, Sydney 40°C+ heatwave, Kim heads home by train,
US jobs due 13:30 UTC, Italy general strike, Hormuz mine claim, and more.

Built to the live top leaderboard's standard: big detailed drawn scenes, warm
cream paper, sharp readable type at phone size, THE DAY IN NUMBERS, a UTC
timeline, a world map, and a red DATE CHECK box.

## Files

- `render.py` — draws the whole newspaper with Python PIL (no AI image
  generation). Renders at 2048x2048, then downscales LANCZOS to 1024x1024.
- `entry.png` — the submitted newspaper, 1024x1024, under 1 MiB.
- `main.py` — entrypoint: copies `entry.png` to `/output/entry.png`.

## Run

```sh
python3 render.py   # writes entry.png (1024x1024)
```
