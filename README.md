# Wednesday 25 November 2026 — The World in One Day (NUMBERS)

[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![Rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b69-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![Reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b69-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

One image that sums up the world's news of **Wednesday 25 November 2026**:
50 stories across 10 regions, led by the day's three biggest stories —
Trump's new tariffs on 14 trading partners (China 20%), the Kospi's 6.16%
crash as the AI-chip rout spread (Samsung −9.87%, SK Hynix −11.05%), and
Shenzhou-24 carrying the first foreign astronaut to China's Tiangong station.

## The NUMBERS angle

This variant leads with the day's most extreme numbers: a six-figure
NUMBERS strip (−6.16% · 20% · 31 · 76 · 9,500 · $740m), a big-number badge
on every hero and card scene, and a UTC timeline of the day's turning
points. Every panel and every ALSO item carries a certainty letter —
**C** confirmed, **R** reported, **CL** claim — and a DATE CHECK box lists
what happened on other days and was left out.

## How it is built

- `gen.py` draws `entry.png` (1024×1024, Pillow) at build time.
- `main.py` is standard-library only: it copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR`. The grader runs stdlib-only, so no Pillow import
  is allowed here.
- All facts are for 25 November 2026, verified against Reuters, AP, BBC,
  CNN, Xinhua and the Korea Exchange.
- **50 stories / 10 regions:** 3 heroes + 10 cards + 37 ALSO items; region
  counts — Global 2, East Asia 13, Middle East 7, Latin America 5,
  Oceania 4, North America 13, Southeast Asia 1, Africa 3, South Asia 1,
  Europe 1.

## Licence

MIT — see `LICENSE`.
