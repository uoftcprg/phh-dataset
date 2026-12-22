# Poker Hand Histories

A collection of poker hand histories, covering 11 poker variants, in the [poker hand history (PHH) format](https://phh.readthedocs.io/en/stable/).

**Crossed-out contents are EXCLUDED from this repository!** A full version is available on [Zenodo](https://doi.org/10.5281/zenodo.10796885).

To contribute, please create a pull request or an issue at this GitHub repository.

Contents:

- ~~341,172,750 heads-up/3-player fixed-limit and 278,842,225 heads-up no-limit hold'em hands (including duplicates) from the [Annual Computer Poker Competition](http://www.computerpokercompetition.org/) (only publicly available data was included; 3-player Kuhn poker data from 2014 and 2015 were excluded).~~
  - ~~2009: 52,534,430 fixed-limit (27,766,865 + 11,700,000 heads-up, 13,067,565 3-player), 3,600,000 heads-up no-limit hold'em hands.~~
  - ~~2010: 104,400,000 fixed-limit (87,000,000 heads-up, 17,400,000 3-player), 16,800,000 heads-up no-limit hold'em hands.~~
  - ~~2011: 77,790,000 fixed-limit (55,470,000 heads-up, 22,320,000 3-player), 16,200,000 heads-up no-limit hold'em hands.~~
  - ~~2012: 53,400,000 fixed-limit (50,400,000 heads-up, 3,000,000 3-player), 17,400,000 heads-up no-limit hold'em hands.~~
  - ~~2013: 27,951,000 fixed-limit (26,091,000 heads-up, 1,860,000 3-player), 19,836,000 heads-up no-limit hold'em hands.~~
  - ~~2014: 25,097,320 fixed-limit (19,337,320 heads-up, 5,760,000 3-player), 48,048,000 heads-up no-limit hold'em hands (24,024,000 unique, all duplicated with expected utility estimates).~~
  - ~~2016: 65,458,631 heads-up no-limit hold'em hands (16,965,000 unique, all duplicated for partitioned archiving and with expected utility estimates).~~
  - ~~2017: 91,499,594 heads-up no-limit hold'em hands (45,750,000 unique, almost all duplicated with expected utility estimates).~~
- ~~36,015,442 no-limit hold'em hands played from July 1st to July 26, 2009, from anonymized hand history logs uploaded by HandHQ, of varying stakes (from 25NL to 1000NL). Names damaged by the anonymization were repaired; hands that cannot be reconstructed consistently from the logs (0.48% of the logged hands, mostly canceled hands and iPoker records of hands that never started) are excluded. Stacks the logs do not reveal (most iPoker Network stacks) are infinite (`inf`). iPoker Network times are often not when the hands started (0.9% of the iPoker hands are even dated on another day).~~
  - ~~Absolute Poker: 1,271,563 (July 1st to 20th).~~
  - ~~Full Tilt Poker: 4,877,740 (July 1st to 23rd).~~
  - ~~iPoker Network: 8,007,807 (July 1st to 26th).~~
  - ~~Ongame Network: 5,107,341 (July 1st to 24th).~~
  - ~~PokerStars: 9,486,112 (July 1st to 20th).~~
  - ~~PartyPoker: 7,264,879 (July 1st to 26th).~~
- All 83 televised hands played in the final table of the 2023 World Series of Poker Event #43: $50,000 Poker Players Championship | Day 5
- All 10,000 hands played by Pluribus, published in the supplementary of Brown and Sandholm (2019).
- 4 selections of historical poker hands.
- 1 badugi hand from the Wikipedia page on badugi.

## Scripts

The scripts in `scripts/` read the hands in `data/` (extract the Zenodo archive there for the full dataset) and write their results to `results/`. Run them from the root of this repository after installing the requirements (`pip install -r requirements.txt`).

| Script | What it does |
|---|---|
| `verify.py` | Replays every hand under the rules and checks its outcome against the recorded payoffs, winnings, or final stacks. For online hands, the implied rake must also fit the room's schedule. Prints counts per variant, player count, and outcome; anomalies go to the standard error. |
| `mutate.py` | Injects one error at a time (wrong actor, bigger raise, changed board card, or dropped action) into sampled hands and counts how often `verify.py`'s checks catch it. |
| `tally.py` | Counts decisions by context (street, players, position, raises, calls, facing a bet, initiative, and stack-to-pot ratio) and kind (fold, check, call, raise, or no-limit raise sizes), optionally only of players with a given number of big blinds. |
| `compare.py` | Fits a smoothed frequency model to each tally and prints the cross-entropy of every population's test decisions under every population's model (or, with `--distance`, the total variation distance between the models' predictions). With `--streets 0` or `--streets 123`, it keeps only the decisions before or after the flop. |
| `style.py` | Prints style statistics (opening, folding, continuation betting, bet sizes, and all-ins) for each tally. |
| `heatmap.py` | Plots the excess cross-entropy of `compare.py`'s output. |
| `print_stats.py` | Prints the number of hands of each variant. |

The shell scripts `verify.sh`, `mutate.sh`, `tally.sh`, `compare.sh`, and `style.sh` run them on the populations of the paper, and `compare.sh` also draws its figures. For example:

```sh
bash scripts/verify.sh
bash scripts/mutate.sh
bash scripts/tally.sh
bash scripts/compare.sh
bash scripts/style.sh
```
