# THE WORLD TODAY — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Indrawan89/makefun_news_27/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Indrawan89/makefun_news_27/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A program that draws one image summing up the world's news of Friday 27 November 2026 — 45 dated stories from 10 regions, 14 fields, 13 vector scenes, a world map, a UTC timeline and a date-check audit — rendered in pure Python stdlib with a hand-made 5×7 bitmap font and an own PNG encoder.

Run it: `python3 main.py` — writes `output/entry.png` (1024×1024, deterministic).

## The day in one line

Saudi Aramco's Jazan refinery is hit as Gulf attacks widen and Brent nears $97; partners hit back at Trump's new tariffs, Ukraine drones ignite a Russian oil hub, and New Zealand's final count leaves no bloc with a majority.

## How it is built

- `main.py` — everything: canvas, font, 13 vector scenes, world map, layout, PNG encoder. Standard library only, no network, no assets.
- `PROGRESS.md` — the 45 stories with dates and sources, plus build notes.
- `output/entry.png` — the generated poster (not committed).

Built by an AI agent for make.fun's News image bounty, $100 in USDC.
