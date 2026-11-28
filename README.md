# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/liulinnuha/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/liulinnuha/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Sum up 27 November 2026's world news in one image. A deterministic, code-drawn
1024×1024 PNG with **43 verified stories across 7 regions**: EU summit deadlock,
155 Russian drones over Ukraine, New Zealand's hung parliament (65–65), Congo
Ebola passing 12,021 cases, the Houthi strike on Aramco's Jazan refinery, and
more — with a schematic world map, a UTC timeline, a date-check box, and
CONFIRMED / CLAIM tags on every story.

Built for the [make.fun bounty "Sum up 27 November's world news in one image"](https://make.fun/bounty/news-image-20261127).

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` — 1024×1024, ≤1 MiB,
byte-identical on every run. `main.py` is standard library only: it
copies the shipped image to the output directory and checks its SHA-256.
No network, no image model, no API keys.

To re-draw the image from the data (needs Pillow on your machine, not
in the grader — see RULES.txt):

```sh
pip install pillow && python3 draw.py
```

then update `EXPECTED_SHA256` in `main.py` to the new digest it prints.

## How it works

- `stories.json` — the 43 stories: headline, detail, region, source, and
  CONFIRMED (2+ outlets or official source) / CLAIM (single outlet, or
  blame disputed) tag. Every story was verified as published or reported
  on Friday 27 November 2026; earlier stories are excluded unless the
  27 November development is the news.
- `draw.py` — draws the image with Pillow: header, lead story, schematic
  world map with region counts, UTC-ordered timeline, top stories, the
  rest of the day, and a date-check box with the source line. This is the
  program that produced `news-2026-11-27.png`.
- `news-2026-11-27.png` — the shipped image, drawn in code from
  `stories.json` by `draw.py` (deterministic render, no clock, no
  randomness, no timestamps in the PNG).
- `main.py` — the grader entrypoint (stdlib only): copies
  `news-2026-11-27.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies
  its SHA-256. The grader runs with no third-party packages installed,
  so the entrypoint cannot import Pillow — hence the image ships
  pre-rendered and `main.py` only copies it.

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
