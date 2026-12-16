# Two Engines in One 40: the acceleration the stopwatch can't see

**For a front office, in four lines:**
- Fit the standard sprint curve to every tracked 40 and you get a number the stopwatch cannot see: **A0, how hard a player gets going from a standstill**.
- After draft slot, weight, the 40 and the 10-yard split, one SD of A0 adds **3.3 points of games started** and **1.6× the odds of becoming a regular starter**. That is worth being picked **13% earlier** (pick 100 → 87), and it improves predictions for an unseen draft class.
- The signal lives in the **launch**, the first third of a second after first movement. The official clock starts about 0.32 s after it, so the official 10-yard split is blind to it (r = −0.03).
- Fix: start the clock at first movement. Two timestamps, 10 and 40 yards, then recover A0 almost exactly (r = 0.97).

![Two engines race](figures/fig_race.gif)

## The question

A 40-yard dash is not three stopwatch numbers. It is a curve, and the Combine tracking records it ten times a second. Sprint science describes that curve with a simple law: speed rises toward a ceiling and the gap shrinks exponentially, v(t) = V0 · (1 − e^(−t/τ)). **V0** is the speed a player is heading for; **τ** is how long he takes to get there. Their ratio, **A0 = V0/τ**, is his acceleration at the very first instant, in yd/s². Sport scientists use this "force-velocity profile" to decide whether a sprinter should train for force or for speed.

A 40 time mixes the two engines. **Does the start engine tell teams anything about NFL careers that draft slot, size, the 40 and the 10-yard split do not?** For 418 rookies from the 2023–25 classes: yes, modestly but consistently.

## Data and a warning about `dis`

We use `combine_tracking` (6,310 drill attempts, 510 rookies), `combine_results`, `players`, `player_career_successes`, and for the on-field check `game_tracking_2023–2025` with `player_play`. Two traps first. In `combine_tracking`, `dis` equals the **square** of the step length (median ratio 1.00 at full speed) and `a` is unsigned, so we compute everything from `x`, `y` and `s`. And the tracking set-up seems to change between Combines: mean A0 is 8.1, 7.9 and 7.2 yd/s² in the 2023, 2024 and 2025 classes, so we always compare players within their class. The 92 players without a usable tracked 40 look like the rest (median pick 174 vs 161, start share 26% vs 25%).

## Method

For each 40 we find the player's first movement (the last frame below 0.3 yd/s before peak speed) and fit V0 and τ by least squares up to half a second past peak speed. The law fits extremely well: median R² 0.993 over 793 dashes, 99.4% above 0.95. We average each player's dashes.

**Figure 1.** Jalen McMillan and Luke McCaffrey ran the same official 40 (4.47 and 4.46) and 10-yard split (1.53 and 1.52). McMillan's speed jumps off the line; McCaffrey's builds slowly. A0: 9.1 vs 5.3. Picked eight slots apart, McMillan has 14 NFL starts, McCaffrey 4.

![Figure 1](figures/fig1_two_engines.png)

**A0 is not the split in disguise.** Within position it correlates −0.15 with the official 10-yard split and +0.11 with top speed (**Figure 2**).

![Figure 2](figures/fig2_independence.png)

**Reliability, honestly.** Between a player's first and second 40, A0 correlates 0.44 (top speed 0.99). Two dashes give 0.61, four 0.76. This noise attenuates any true effect; it cannot create one.

**Model.** OLS with HC3 errors, everything z-scored within position: *start share ~ A0 + top speed + 10-yard split + weight + log(draft pick) + class*. Undrafted players get pick 300. Draft slot carries the scouts' whole opinion, stopwatch included.

## Results

**A0 adds information after draft slot.** One SD more A0: **+0.11 SD in share of games started** (95% CI 0.03 to 0.19, p = 0.007) and +0.10 SD in snaps per game (p = 0.009). In football units, +3.3 percentage points of games started (average 25%) and 1.59× the odds of starting half or more of his games (p = 0.008). The 10-yard split (p = 0.36) and top speed (p = 0.55) add nothing. Shuffling A0 within position 1,000 times beats the real coefficient 0.2% of the time.

**In a GM's currency.** Start share falls with the log of the pick, so one SD of A0 is worth being picked at **0.87 times the pick number** (bootstrap 95% CI 0.78 to 0.96): pick 64 plays like pick 56, pick 150 like pick 131. The draft already prices A0 a little (players are picked about 9% earlier per SD, p = 0.04; top speed earns 20%), but not enough: on top of that price it is still worth another 13%.

**It holds almost everywhere (Figure 3):** positive in every class (2023 +0.08, 2024 +0.12, 2025 +0.09) and in four of five position groups, largest for receivers (+0.20, p = 0.02), near zero for tight ends (n = 34). It lives among drafted players (+0.14, p = 0.005). Other start thresholds and fit windows move it between 0.103 and 0.109; standardising within position and class gives 0.100 (p = 0.008).

![Figure 3](figures/fig3_effects.png)

**Where it matters (Figure 4).** In the first two rounds, draft capital decides (60–68% of games started in every A0 quartile). From pick 65 to 160 the top A0 quartile starts 41% of its games, the bottom 22%. After pick 160, 12% vs 6%. Day three is where teams most need a tiebreaker.

![Figure 4](figures/fig4_quartiles.png)

**It predicts a class the model has not seen.** Fit on two classes, predict the third: adding A0 cut the error in every held-out class (3.3%, 4.1%, 4.2%) and improved the ranking of future regular starters in two of three (AUC 0.908 → 0.919, 0.873 → 0.884; 2023 0.895 → 0.885).

**The receiver engine map (Figure 5).** Thirteen of the fifteen rookie receivers who became regular starters sit above the receiver median in A0; only seven above the median in top speed. McMillan, Rashee Rice and Ladd McConkey, none of them burners, all sit in the explosive half.

![Figure 5](figures/fig6_engine_map.png)

## Where the signal lives: the launch

We split each dash into the **launch** (first movement to 2 yd/s; median 0.4 s) and the **drive** (A0 refitted on frames above 2 yd/s). The launch carries the signal: one SD quicker launch means +0.10 SD start share (p = 0.004), while the drive adds nothing (p = 0.26); together, only the launch survives. The 2 yd/s cut-off is our choice; ending the launch at 1.5, 2.5 or 3 yd/s gives effects of 0.08 to 0.10 SD (p 0.009 to 0.037), and the drive is never significant.

The official clock does not see the launch (**Figure 6**). Timed from first movement, players take a median 0.32 s longer to reach 10 yards than their official split says, and that gap tracks launch time (r = 0.74). The official split itself is uncorrelated with it (r = −0.03). Timed from first movement, McCaffrey's dash takes half a second longer than McMillan's, most of it in a 0.7 s launch (McMillan: 0.4 s) that the stopwatch never recorded.

![Figure 6](figures/fig_launch.png)

## Does it show up on Sundays?

For every 2023–25 player-play we take peak acceleration in the first six seconds after the snap, then each player's 90th percentile on plays built for straight-line acceleration: go, post and corner routes for receivers and tight ends, run plays for linemen, pass plays for defenders (30+ plays). With weight held fixed (**Figure 7**), A0 tracks it best for **receivers** (partial ρ 0.34, p = 0.004; split 0.15, top speed 0.06; n = 71) and **offensive linemen** (0.35, p = 0.001; 0.19 and 0.17; n = 88). For receivers it is again the launch (−0.36) and not the drive (−0.04). For defensive linemen the stopwatch wins (split 0.31, top speed 0.33, A0 ≈ 0): a pass rush starts from a reaction to the snap, which the 40 cannot test. For defensive backs nothing from the 40 tracks it.

![Figure 7](figures/fig5_in_game.png)

## How a team can use it

1. **Start the clock at first movement and keep two timestamps.** Timed that way, the 10- and 40-yard marks give A0 with r = 0.97 to the full-curve value (645 dashes). A0 solved from the official 10 and 40 correlates only 0.26: the official clock starts too late. A 30 fps Pro Day video should be enough.
2. **Use it as a day-three tiebreaker**, worth about 13% of draft position per SD.
3. **Look for burst the stopwatch hides.** The notebook lists players whose A0 percentile far exceeds their 40 percentile, e.g. Cedric Tillman (40 in the 24th percentile of receivers, A0 in the 99th; 19 starts as a third-rounder) and Elijah Higgins (sixth round, 18 starts).
4. **Train the right engine.** A big-V0, low-A0 rookie has a launch problem that start and sled work target; the same fit on practice tracking shows whether training moved it.

## Limitations

- **Many tests came first.** Route-matched drill metrics, cut-speed retention, man vs zone, fatigue slopes and generic feature sets were all null after adjusting for size and draft slot. Counting roughly a dozen ideas, a Bonferroni bar would sit near p = 0.004; the main result (p = 0.007, permutation 0.002, every class positive, out-of-sample gain) is close to it. Treat it as a strong hypothesis to confirm on the 2026 class.
- **The launch is noisy per rep** (test-retest 0.29) and may partly reflect stance technique as well as power; it is coachable either way.
- **Starts are a coaching decision.** A0 may predict being trusted more than playing well. Rookie samples of separation and pressure were too small to tell (all n.s.).
- **Positions:** WR, TE, DB, DL and OL only; tight ends are few.

## Reproducibility

Every number and figure comes from the attached public notebook, which reads only the competition files (CPU, about 4 minutes). Code: github.com/davidvivo-ia/nfl-bdb-2027-two-engine.
