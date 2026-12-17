# Two Engines in One 40: the acceleration the stopwatch can't see

**For a front office, in brief:**
- Fit the standard sprint curve to every tracked 40 and you get a number the stopwatch cannot see: **A0, how hard a player gets going**.
- After draft slot, weight, top speed and the 10-yard split, one SD of A0 means **1.30× the odds of starting any given game** (about 30% → 34% of games). That is worth being picked **13% earlier** (pick 100 plays like pick 87).
- **The draft-room test:** of two same-position players picked a few slots apart on day two or three, the bigger engine started more **56–61%** of the time, as often as the draft board itself; the faster official 40 only **41%**.
- It is not one lucky definition: 72 reasonable ways to measure early acceleration all point the same way (joint p = 0.004).
- The signal lives in the **launch**, the first third of a second. The official 10-yard split is blind to it (r = −0.03). Two timestamps taken from the true start recover A0 almost exactly (r = 0.97).

![Two engines race](figures/fig_race.gif)

## The question

A 40-yard dash is a curve, and the Combine tracking records it ten times a second. Sprint science describes it with a simple law: speed rises toward a ceiling and the gap shrinks exponentially, v(t) = V0 · (1 − e^(−t/τ)). **V0** is the speed a player is heading for; **τ** is how long he takes to get there. Their ratio, **A0 = V0/τ**, is his acceleration at the start, in yd/s².

A 40 time mixes the two engines. **Does the start engine tell teams anything about NFL careers that draft slot, size, top speed and the 10-yard split do not?** For 418 rookies from the 2023–25 classes: yes, modestly but consistently.

## Data and three traps

We use `combine_tracking`, `combine_results`, `players`, `player_career_successes`, and for the on-field check `game_tracking_2023–2025` with `player_play`. Three traps:

1. In `combine_tracking`, `dis` is the **square** of the step length and `a` is unsigned, so we work from `x`, `y` and `s`.
2. **Each 40 clip starts with the player already moving.** Only 1.3% of clips have a frame below 0.3 yd/s, and the median first frame is 0.63 yd/s. "Start" below means the start of the clip; a fit that ignores where the clip begins gives the same answer.
3. **The set-up changes between Combines.** Mean A0 is 8.1, 7.9 and 7.2 yd/s² in the 2023, 2024 and 2025 classes, so every model compares players within their class.

The 92 players without a usable tracked 40 look like the rest (start share 26% vs 25%).

## Method

We fit V0 and τ to each dash by least squares, from the start of the clip to half a second past peak speed. Median R² is 0.993 over 793 dashes. We average each player's dashes.

**Figure 1.** Jalen McMillan and Luke McCaffrey ran the same official 40 (4.47 and 4.46) and 10-yard split (1.53 and 1.52). McMillan's speed jumps off the line; McCaffrey's builds slowly. A0: 9.1 vs 5.3. Picked eight slots apart, McMillan has 14 NFL starts, McCaffrey 4.

![Figure 1](figures/fig1_two_engines.png)

**A0 is not the split in disguise.** Within position it correlates −0.15 with the official 10-yard split and +0.11 with top speed.

**Model.** OLS with HC3 errors, all variables z-scored within position: *start share ~ A0 + top speed + 10-yard split + weight + log(draft pick) + class*. Undrafted players get pick 300.

## How noisy is one 40?

Before trusting any metric we asked how well it repeats from a player's first dash to his second (centred within class). Top speed repeats almost perfectly. A0 does not, and how much it repeats depends on position:

**Table 1. First vs second dash, correlation**

| | OL | DL | DB | TE | WR | all |
|---|---|---|---|---|---|---|
| A0 | 0.61 | 0.52 | 0.33 | 0.24 | **0.00** | 0.40 |
| top speed | 0.92 | 0.98 | 0.92 | 0.94 | 0.87 | 0.99 |
| pairs | 84 | 84 | 91 | 31 | 80 | 370 |

For receivers a single 40 says almost nothing repeatable about the start, matching the most-voted public audit of this data. Noise like this pulls effects toward zero; it cannot create them.

## Results

**A0 adds information after draft slot.** One SD more A0: **+0.11 SD in share of games started** (95% CI 0.03 to 0.19, p = 0.007) and +0.10 SD in snaps per game (p = 0.009). Treating starts as counts (a fractional logit of games started out of games active): **1.30× the odds of starting a given game** (CI 1.11 to 1.53, p = 0.001), from 29.6% to 34.0% of games. The 10-yard split (p = 0.36) and top speed (p = 0.55) add nothing once draft slot is known, in line with public work showing that top speed's link to playing time vanishes after draft position. A within-position permutation test gives p = 0.002.

**Corrected for noise, the effect roughly doubles.** A player's mean A0 has reliability 0.59 (0.50 after the controls). Regression calibration puts the effect of true A0 at about **0.22 SD per SD**.

**In a GM's currency.** Start share falls with the log of the pick, so one SD of A0 is worth being picked at **0.87 times the pick number** (bootstrap 95% CI 0.78 to 0.96): pick 64 plays like pick 56, pick 150 like pick 131. The draft already prices A0 a little (players go about 9% earlier per SD, p = 0.04; top speed earns 20%), but not enough.

**It holds almost everywhere (Figure 2):** positive in every class (2023 +0.08, 2024 +0.12, 2025 +0.09), among drafted players (+0.14, p = 0.005) and in four of five position groups. The positions do not differ more than chance would make them (Q = 2.0 on 4 df, p = 0.73), so the honest per-position estimate is the pooled one, +0.11 for each; the larger raw receiver figure (+0.20) is not evidence of a receiver-specific effect, given Table 1. It is not "force per pound" either: adding broad jump divided by weight leaves A0 at +0.10 (p = 0.02) and the jump ratio adds nothing (p = 0.46).

![Figure 2](figures/fig3_effects.png)

**It predicts a class the model has not seen.** Fit on two classes, predict the third: adding A0 cut the error in every held-out class (3.3%, 4.1%, 4.2%).

## The draft-room test

On day two or three a team often weighs two players at the same position who will go a few picks apart. For every such pair (both drafted at pick 65 or later, same position and class, at most 20 picks apart: 355 pairs with a winner) we asked which tiebreaker would have chosen the player who went on to start a larger share of his games (**Figure 3**). Shuffling each measure within position and class 2,000 times shows what a coin flip does.

- **The bigger engine wins 56%** (p = 0.045); 61% when the picks are at most 10 apart, 57% at 32. On average it meant 1.4 more career starts.
- **The draft board itself**, taking the earlier pick, wins 55%. A0 is as good a tiebreaker as all the scouting between two nearby picks, and it is already in the tracking.
- **The faster official 40 loses: 41%** (p = 0.009 for doing worse than chance; 43% and 42% at 10 and 32 picks). Teams already pay for speed (one SD of top speed moves a player 20% up the board), so at the same price the faster runner is the one scouts rated lower as a football player, and he loses the job more often.

![Figure 3](figures/fig_tiebreak.png)

## Is it one lucky definition?

Every analysis has forks, so we ran all the reasonable ones at once, a specification curve (**Figure 4**): six measures of early acceleration (A0 from the clip start; A0 from a fit with a free start time, which does not care where the clip begins; peak sensor acceleration in the first second; speed gained in the first second; speed at 0.5 s; quick launch), three ways to combine dashes (mean, best, first), two standardisations (position; position × class) and two outcomes (games started; snaps). **All 72 estimates are positive, 76% have p < 0.05, median +0.089 SD** (range 0.040 to 0.128). Shuffling the six measures together across players within position and class 500 times, the median effect and the share significant were matched once each: **joint p = 0.004**. The free-start A0 sits at the weak end (median +0.06), so the start of the curve carries the signal, as the next section shows.

![Figure 4](figures/fig_spec_curve.png)

## Where the signal lives: the launch

We split each dash into the **launch** (clip start to 2 yd/s; median 0.4 s) and the **drive** (A0 refitted on frames above 2 yd/s). The launch carries the signal: one SD quicker launch means +0.10 SD start share (p = 0.004), while the drive adds nothing (p = 0.26); together, only the launch survives. Other cut-offs (1.5 to 3 yd/s) give 0.08 to 0.10 SD.

The official clock does not see the launch (**Figure 5**). Players reach 10 yards a median 0.32 s later, timed from the clip start, than their official split says, and that gap tracks launch time (r = 0.74). The official split itself is uncorrelated with it (r = −0.03).

![Figure 5](figures/fig_launch.png)

## Does it show up on Sundays?

For every 2023–25 player-play we take peak acceleration in the first six seconds after the snap, then each player's 90th percentile on plays built for straight-line acceleration (deep routes for receivers and tight ends, runs for linemen, passes for defenders; 30+ plays). With weight held fixed (**Figure 6**), A0 tracks it for **offensive linemen** (partial ρ 0.35, p = 0.001; split 0.19, top speed 0.17; n = 88), the group where A0 repeats best, and for **receivers** (0.34, n = 71), where, given Table 1, we read it as a lead to confirm. For defensive linemen the stopwatch wins (top speed 0.33, A0 ≈ 0): a pass rush starts with a reaction the 40 cannot test.

![Figure 6](figures/fig5_in_game.png)

## How a team can use it

1. **Start the clock at the first movement and keep two timestamps.** Timed from the clip start, the 10- and 40-yard marks give A0 with r = 0.97 to the full-curve value (645 dashes). A0 solved from the official 10 and 40 correlates only 0.26: the official clock starts too late.
2. **Run it twice and average,** especially for receivers and tight ends, where one dash is mostly noise.
3. **Use it as a day-two and day-three tiebreaker** (Figure 3).
4. **Look for burst the stopwatch hides.** The notebook lists players whose A0 percentile far exceeds their 40 percentile, e.g. tackle Dawand Jones (40 in the 9th percentile of linemen, A0 in the 81st; 20 starts in 26 games as a fourth-rounder) and cornerback Jaylon Jones (pick 221, 29 starts).
5. **Train the right engine.** In sprint units, one SD of A0 is about 1 N of horizontal force per kg of body mass (about 150 N for a 310-lb tackle). A big-V0, low-A0 rookie needs start and sled work.

## Limitations

- **Many ideas came first.** Drill-to-route metrics, cut-speed retention, fatigue slopes and generic feature sets were null after adjustment. The specification curve answers forking within the acceleration idea, not across ideas; counting a dozen of those, a Bonferroni bar sits near p = 0.004, about where the joint test lands. Treat it as a strong hypothesis to confirm on the 2026 class.
- **One dash is noisy**, and the launch most of all (test-retest 0.29); it may partly reflect stance technique as well as power.
- **Starts are a coaching decision.** A0 may predict being trusted more than playing well. Rookie separation and pressure samples were too small to tell.
- **The draft-room pairs share players**, which the shuffle test respects but a reader should know; WR, TE, DB, DL and OL only.

## Reproducibility

Every number and figure comes from the attached notebook (competition files only, CPU, a few minutes). Code: github.com/davidvivo-ia/nfl-bdb-2027-two-engine.
