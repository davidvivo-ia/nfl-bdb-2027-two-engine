# Two Engines in One 40

NFL Big Data Bowl 2027 entry. A 40-yard dash mixes two physical qualities: how hard a player accelerates from a standstill and how fast he eventually runs. Fitting the sprint curve v(t) = V0(1 − e^(−t/τ)) to every 10 Hz Combine dash separates them. The start engine, **A0 = V0/τ**, is nearly independent of the 10-yard split and predicts NFL starts beyond draft slot, size, top speed and the split. Its signal lives in the launch, the first third of a second, which the official clock starts too late to see. In a draft-room test, of two same-position players picked a few slots apart the bigger engine started more 56-61% of the time and the faster official 40 only 41%. A specification curve over 72 reasonable definitions shows it is not one lucky choice (all positive, joint permutation p = 0.004).

![race](figures/fig_race.gif)

| File | What it is |
|---|---|
| `WRITEUP.md` | the competition writeup (figures in `figures/`) |
| `two_engines.py` / `.ipynb` | companion notebook: reproduces every number and figure from the raw competition files |
| `game_agg.py` / `.ipynb` | per player-play movement summaries from all game tracking seasons |
| `as_profile.py` / `.ipynb` | in-game acceleration-speed profiles (explored, not used in the final story) |

Run on Kaggle with the `nfl-big-data-bowl-2027` competition data attached, or locally with `BDB_DATA=/path/to/csvs python two_engines.py`. CPU only, about 4 minutes. The in-game section uses whichever `game_tracking_*.csv` seasons are present.

Data note: in `combine_tracking.csv`, `dis` is the squared step length and `a` is unsigned, so all distances here come from `x` and `y`.

Code is released under the Apache 2.0 licence. The competition data is not included and is licensed by the NFL under its own terms.
