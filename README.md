# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/a5044673838-gif/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/a5044673838-gif/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A one-page newspaper front page summing up the world news of Sunday
6 December 2026: the Fort Hood firing-squad execution, the deadly raid on
Pakistan's Reko Diq mine, the Fujian tunnel fire, the US F-16 lost near the
Strait of Hormuz, and President Trump's speech at the Reagan Library — plus
a footer ticker with the day's other headlines. Every fact was checked
against at least two independent news sources.

`main.py` is pure Python standard library: it draws the page with an
embedded 5x7 bitmap font and encodes the PNG by hand. No network, no
system fonts, deterministic output.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024x1024, under 1 MiB) to `$MAKEFUN_OUTPUT_DIR`,
or `/output` when that variable is not set.
