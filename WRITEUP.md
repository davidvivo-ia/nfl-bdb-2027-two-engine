# Two Engines in One 40: the acceleration the stopwatch can't see

**In three lines, for a front office:**
- Fit the standard sprint curve to every tracked 40 and you get a second number the stopwatch cannot see: **A0, how hard a player accelerates from a standstill**.
- After draft slot, weight, the 40 and the 10-yard split, each SD of A0 adds **3.3 points of games started** and **1.6× the odds of becoming a regular starter**, and it improves predictions for an unseen draft class.
- Two timestamps from first movement (10 and 40 yards) recover it almost exactly (r = 0.97). The official 10-yard split does not (r = 0.26).

## The question

Every spring, teams pay close attention to a 40-yard dash that lasts four and a half seconds. The stopwatch gives three numbers: the 10-yard split, the 20 and the 40. But a dash is not three numbers. It is a curve, and the Combine tracking in this competition records that curve ten times a second.

Sprint scientists describe that curve with a simple law: speed rises toward a ceiling and the gap shrinks exponentially,

v(t) = V0 · (1 − e^(−t/τ))

Two numbers describe an athlete. **V0** is the speed he is heading for. **τ** (tau) is how long he takes to get there. Their ratio, **A0 = V0/τ**, is the acceleration in the very first instant of the sprint, in yards per second per second. Sports scientists call the same idea the horizontal force-velocity profile, and use it to decide whether a sprinter should train for force or for speed.

The 40 time mixes the two engines. A player can reach 4.47 with a violent start and a modest top end, or with a slow start and a big top end. Our question: **does the start engine, A0, tell teams anything about NFL careers that draft slot, size, the 40 and the 10-yard split do not?**

Our answer, for 418 rookies from the 2023–25 classes, is yes: modestly, but consistently. The 10-yard split, which is supposed to measure acceleration, does not carry this signal.

## Data and a warning about `dis`

We use `combine_tracking` (6,310 drill attempts at 10 Hz for 510 rookies), `combine_results`, `players`, `player_career_successes`, and, to check the finding on the field, `game_tracking_2023–2025` with `player_play`.

One trap first. In `combine_tracking`, `dis` is not the distance travelled between frames: it equals the **square** of the step length (median ratio 1.00 at full speed), and `a` is unsigned. Anyone integrating `dis` to get split distances will get nonsense. We compute everything from `x`, `y` and `s`.

## Method

For each 40-yard dash we find the last frame before peak speed where the player is still below 0.3 yd/s (his first movement), and fit V0 and τ by least squares on the frames from there to half a second past peak speed. The curve fits extremely well: across 793 dashes the median R² is 0.993, and 99.4% exceed 0.95. We drop the few fits below 0.95 and average each player's dashes.

**Figure 1** shows why this matters. Jalen McMillan and Luke McCaffrey ran essentially the same 40 (4.47 and 4.46) and the same 10-yard split (1.53 and 1.52). McMillan's tracked speed jumps off the line; McCaffrey's builds slowly and catches up late. McMillan's A0 is 9.1 yd/s², McCaffrey's 5.3. Picked eight slots apart, McMillan has 14 NFL starts, McCaffrey 4.

![Figure 1](figures/fig1_two_engines.png)

**Is A0 just the split in disguise?** No. Within position, A0 correlates −0.15 with the official 10-yard split and +0.11 with tracked top speed (**Figure 2**). The split includes the reaction to the start and the time spent rising out of the stance; A0 measures how hard the body accelerates once it is moving. They are different things.

![Figure 2](figures/fig2_independence.png)

**Is A0 reliable?** Less than top speed, and we say so. Between a player's first and second 40, A0 correlates 0.44 (n = 370), against 0.99 for top speed and 0.88 for V0. Averaging helps: the mean of two dashes has a reliability of 0.61, of four 0.76. This noise works against us: any true effect of A0 is attenuated, not inflated.

**Outcomes.** We measure what coaching staffs decided: share of active games started (career games started ÷ games active) and snaps per active game. Both are z-scored within position group.

**Model.** Ordinary least squares, heteroskedasticity-robust (HC3) errors, all predictors z-scored within position:

start share ~ A0 + top speed + 10-yard split + weight + log(draft pick) + draft class

Undrafted players get pick 300. Draft slot is the strongest control by far: it carries the scouting department's entire opinion, including the stopwatch.

## Results

**A0 adds information after draft slot.** One SD more A0 means **+0.11 SD in start share** (95% CI 0.03 to 0.19, p = 0.007, n = 418) and +0.10 SD in snap share (p = 0.009). In football units: +3.3 percentage points of games started per SD (the average rookie starts 25%), and the odds of starting at least half of his games multiply by 1.59 (p = 0.008; 22% of rookies do). In the same model the 10-yard split (p = 0.36) and top speed (p = 0.55) add nothing. Shuffling A0 within position 1,000 times gives a coefficient this large or larger in 0.2% of shuffles.

**It holds almost everywhere (Figure 3).** The estimate is positive in every draft class (2023 +0.08, 2024 +0.12, 2025 +0.09) and in four of five position groups. It is largest for wide receivers (+0.20, p = 0.02), and near zero for tight ends (n = 34). It lives among drafted players (+0.14, p = 0.005); among the undrafted, who rarely start no matter what, it is zero. Changing the movement threshold to 0.5 yd/s, or the fit window to peak plus one second or peak only, moves the coefficient between 0.103 and 0.109.

![Figure 3](figures/fig3_effects.png)

**What this looks like for a front office (Figure 4).** Split each draft range into A0 quartiles. In the first two rounds, starting is decided by draft capital and A0 barely matters (60 to 68% of games started in every quartile). From pick 65 to 160, the top A0 quartile starts 41% of its games against 22% for the bottom quartile. After pick 160 and among the undrafted, the top quartile starts twice as often (12% vs 6%). The middle and late rounds are exactly where teams have least information and most need a tiebreaker.

![Figure 4](figures/fig4_quartiles.png)

**It predicts a class the model has not seen.** We fit the model on two draft classes and predicted start share for the third. Adding A0 cut the prediction error in every held-out class (by 3.3%, 4.1% and 4.2% for 2023, 2024 and 2025), and improved the ranking of who would become a regular starter in two of the three (AUC 0.908 to 0.919 and 0.873 to 0.884; 2023 fell from 0.895 to 0.885). This is the test a front office cares about: would the number have helped on next year's board?

**The receiver engine map (Figure 5)** puts every rookie receiver on two axes: top speed and A0. Thirteen of the fifteen receivers who became regular starters sit above the receiver median in A0; only seven sit above the median in top speed. Brian Thomas Jr. has the highest A0 of any receiver and near-top speed. Jalen McMillan, Rashee Rice and Ladd McConkey, none of them burners by top speed, all cluster in the explosive half.

![Figure 5](figures/fig6_engine_map.png)

## Does it show up on Sundays?

A Combine number earns trust if the same quality appears in games. For every player-play in 2023–25 tracking we take the peak acceleration in the first six seconds after the snap, then each player's 90th percentile over plays where the job is to accelerate hard in a straight line: receivers and tight ends on go, post and corner routes; offensive linemen on run plays; defenders on pass plays (at least 30 plays).

Body weight drives both Combine times and in-game acceleration, so **Figure 6** compares, with weight held fixed, how well Combine A0, the 10-yard split and Combine top speed track that in-game peak. For **wide receivers** (partial ρ 0.34 for A0, p = 0.004, against 0.15 for the split and 0.06 for top speed, n = 71) and **offensive linemen** (0.35, p = 0.001, against 0.19 and 0.17, n = 88), A0 is clearly the best of the three. For defensive linemen the stopwatch wins (0.31 for the split, 0.33 for top speed, A0 about zero): a pass rush is won with the first step out of the stance, the part of the start the split captures and A0 does not. For defensive backs nothing from the 40 tracks it. Read together: A0 reflects something real in how receivers and linemen move, and it is a different thing from what the split measures.

![Figure 6](figures/fig5_in_game.png)

## How a team can use it

1. **Record a second number from every 40, and start the clock at first movement.** Any 10 Hz tracking of the dash gives A0 with the fit in our notebook. Full tracking is not even needed: timed from the player's first movement, the 10-yard and 40-yard marks alone give A0 with r = 0.97 to the full-curve value (645 dashes). The official splits cannot do this: the official 10-yard split correlates only 0.52 with the tracked 10-yard time, and A0 solved from the official 10 and 40 correlates 0.26 with the real thing. The start of the clock is where the information is lost. A Pro Day video at 30 frames per second, timed from first movement, is enough.
2. **Use it as a tiebreaker in the middle rounds.** Between two receivers with the same 40 and similar grades on day three, take the one with the higher A0.
3. **Look for burst the stopwatch hides.** Our notebook outputs a table of players whose A0 percentile is far above their 40 percentile. It includes Cedric Tillman (40 in the 24th percentile of receivers, A0 in the 99th, 19 starts as a third-rounder) and Elijah Higgins (sixth round, 18 starts).
4. **Train the right engine.** Force-velocity profiling exists to individualize sprint training. A rookie with a big V0 and low A0 has a start problem that heavy sled pushes and acceleration work target; the opposite profile needs top-speed work. The same fit, run on practice tracking, shows whether the training moved the right number.

## Limitations

- **This finding came after many tests.** We tried route-matched drill metrics, cut speed retention, man vs. zone splits, fatigue slopes and generic machine-learning feature sets before landing on A0; all of those were null once adjusted for size and draft slot. The A0 result survives a permutation test, three classes and alternate fits, but readers should treat it as a strong hypothesis to confirm on next year's class, not as settled.
- **The effect is modest.** About a tenth of an SD per SD. It is a tiebreaker, not a replacement for scouting.
- **Starts are a coaching decision**, and coaches may themselves value burst they see in practice. A0 may predict being trusted more than playing well. We checked in-game outcomes (separation, pressure), but their reliability over a rookie sample was too low to answer this.
- **One rep is noisy** (test-retest 0.44). Teams should average several timed sprints.
- **Positions.** The data covers WR, TE, DB, DL and OL only; tight ends are few.

## Reproducibility

Every number and figure comes from the attached public notebook, which reads only the competition files. Code also at github.com/davidvivo-ia/nfl-bdb-2027-two-engines.
