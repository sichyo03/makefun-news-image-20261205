# News Image — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sichyo03/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/sichyo03/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for the make.fun bounty [Sum up 5 December's world news in one image](https://make.fun/bounty/news-image-20261205):
one 1024×1024 broadsheet front page summing up Saturday 5 December 2026 —
29 stories across 11 regions, every one happened or first reported that day,
each panel with a named source and a "how sure" badge (OFFICIAL / CONFIRMED /
REPORTED / CLAIM / ONGOING), a world map with the pictured stories pinned
(the Tianwen-2 asteroid sample happened in space, so story 8 has no pin),
plus a DATE CHECK footer listing the big stories from other days (the EU budget
summit collapse, China's satellite weapon test, Trump's $1.5tn defence budget)
that were deliberately left out because they are not 5 December news.

## How it works

- `draw_frontpage.py` draws the page with PIL (vector-style scenes, no
  photos, no network) and writes `entry.png`.
- `main.ts` (Node 22, standard library only) copies `entry.png` to the
  output directory (`MAKEFUN_OUTPUT_DIR`, default `/output`).

Run locally:

```sh
python3 draw_frontpage.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Licence

MIT — see LICENSE.

---

<sub>Entered on [make.fun](https://make.fun/?ref=p3gwn12d&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
