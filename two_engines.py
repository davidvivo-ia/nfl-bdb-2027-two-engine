# %% [markdown]
# # Two Engines in One 40: the acceleration the stopwatch can't see
# **NFL Big Data Bowl 2027.** Companion notebook. It reproduces every number and figure in the writeup from the raw competition files.
#
# A 40-yard time blends two different physical qualities: how hard a player can accelerate from a standstill, and how fast he can eventually run. The 10 Hz Combine tracking lets us separate them by fitting the standard sprint-mechanics curve to every dash. We then ask whether the acceleration part, which the stopwatch splits barely see, tells us anything about NFL careers that draft position, size, top speed and the 10-yard split do not.

# %%
import os, glob, time, warnings
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy.optimize import curve_fit
warnings.filterwarnings('ignore')
IN = '/kaggle/input/nfl-big-data-bowl-2027/'
if not os.path.exists(IN + 'players.csv'):
    hits = glob.glob('/kaggle/input/**/players.csv', recursive=True) or glob.glob(os.environ.get('BDB_DATA', '.') + '/players.csv')
    IN = hits[0].rsplit('/', 1)[0] + '/'
OUT = '/kaggle/working/' if os.path.exists('/kaggle/working') else './'
players = pd.read_csv(IN + 'players.csv').set_index('nfl_id')
combine = pd.read_csv(IN + 'combine_results.csv').set_index('nfl_id')
career = pd.read_csv(IN + 'player_career_successes.csv').set_index('nfl_id')
ct = pd.read_csv(IN + 'combine_tracking.csv')
print(IN, len(players), 'players,', ct.event_id.nunique(), 'Combine drill attempts')

# one palette for every chart (validated categorical slots 1-3 + neutral greys)
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'figure.dpi': 110, 'savefig.dpi': 160, 'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK,
                     'xtick.color': INK2, 'ytick.color': INK2, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.8,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.titleweight': 'bold', 'axes.titlesize': 11})
POS = ['WR', 'DB', 'DL', 'OL', 'TE']
POS_NAME = {'WR': 'Wide receivers', 'DB': 'Defensive backs', 'DL': 'Defensive line', 'OL': 'Offensive line', 'TE': 'Tight ends'}

# %% [markdown]
# ## 1. A data note before anything else
# In `combine_tracking.csv` the `dis` column is the **square** of the distance moved since the previous frame, not the distance itself (a 9.5 yd/s sprinter covers 0.95 yd per 0.1 s; `dis` shows 0.90). We never use `dis`; distances come from `x` and `y`. Speed `s` agrees with the positions.

# %%
f = ct[(ct.entity_type == 'PLAYER') & (ct.drill_type == 'FORTY_YARD_DASH')].sort_values(['event_id', 'time']).copy()
f['step'] = np.hypot(f.groupby('event_id').x.diff(), f.groupby('event_id').y.diff())
chk = f[f.s > 9].dropna(subset=['step'])
print('median dis / step^2 at speed > 9 yd/s:', round((chk.dis / chk.step**2).median(), 3), '| median step*10 / s:', round((chk.step * 10 / chk.s).median(), 3))

# %% [markdown]
# ## 2. Fitting the sprint curve
# **A second data note.** Each tracked 40 clip begins with the player already moving: almost no clip has a frame below 0.3 yd/s, and the median first-frame speed is about 0.6 yd/s (printed below). So the curve starts at the first frame of the clip (the rule "last frame below 0.3 yd/s" falls back to it). Section 4c shows that a fit with a free start time, and other definitions of early acceleration, give the same answer.
#
# For each dash we take the speed trace from the start of the clip to half a second after the peak, and fit
#
# $$v(t) = V_0\,(1 - e^{-t/\tau})$$
#
# the mono-exponential model used in sprint science (Furusawa, Hill and Parkinson; Samozino and Morin). Its slope at the start, **A0 = V0 / τ**, is the player's maximal acceleration capacity in yd/s². We average A0 over a player's dashes.

# %%
def model(t, V0, tau):
    return V0 * (1 - np.exp(-t / tau))

def fit_dashes(f, thr=0.3, extra=5):
    rows = []
    for (eid, pid), d in f.groupby(['event_id', 'nfl_id']):
        s = d.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < thr)[0]
        on = int(low[-1]) if len(low) else 0
        t = np.arange(len(s) - on) / 10.0; v = s[on:]; end = min(len(v), pk - on + extra)
        try:
            (V0, tau), _ = curve_fit(model, t[:end], v[:end], p0=[10, 1.0], maxfev=5000)
        except Exception:
            continue
        pred = model(t[:end], V0, tau)
        r2 = 1 - ((v[:end] - pred) ** 2).sum() / ((v[:end] - v[:end].mean()) ** 2).sum()
        rows.append((eid, pid, int(d.attempt.iloc[0]), V0, tau, V0 / tau, s.max(), r2))
    return pd.DataFrame(rows, columns=['event_id', 'nfl_id', 'attempt', 'V0', 'tau', 'A0', 'vmax', 'r2'])

first = f.groupby(['event_id', 'nfl_id']).s.agg(['first', 'min'])
print(f"clips with any frame below 0.3 yd/s: {(first['min'] < 0.3).mean():.1%}; median first-frame speed {first['first'].median():.2f} yd/s")
dash = fit_dashes(f)
print(len(dash), 'dashes fitted; median R2 =', round(dash.r2.median(), 4), '| share R2 > 0.95:', round((dash.r2 > 0.95).mean(), 3))
dash = dash[dash.r2 > 0.95]
dash['rk'] = dash.sort_values('attempt').groupby('nfl_id').cumcount()
pairs = dash[dash.rk < 2].pivot(index='nfl_id', columns='rk', values=['A0', 'vmax', 'V0']).dropna()
rel = {k: round(pairs[k].corr().iloc[0, 1], 2) for k in ['A0', 'vmax', 'V0']}
print('test-retest between a player\'s first two dashes (n=%d):' % len(pairs), rel)
# repeatability by position (each value centred within draft class, because the set-up drifts between Combines)
rp = dash[dash.rk < 2].merge(combine[['combine_position', 'draft_year']], left_on='nfl_id', right_index=True)
rp[['A0c', 'vmaxc']] = rp.groupby(['draft_year', 'rk'])[['A0', 'vmax']].transform(lambda v: v - v.mean())
rel_pos = {}
for p_, g in list(rp.groupby('combine_position')) + [('all', rp)]:
    w_ = g.pivot(index='nfl_id', columns='rk', values=['A0c', 'vmaxc']).dropna()
    rel_pos[p_] = {'pairs': len(w_), 'A0': round(w_['A0c'].corr().iloc[0, 1], 2), 'top speed': round(w_['vmaxc'].corr().iloc[0, 1], 2)}
print('first-vs-second dash repeatability by position:'); print(pd.DataFrame(rel_pos).T.to_string())
eng = dash.groupby('nfl_id').agg(A0=('A0', 'mean'), V0=('V0', 'mean'), vmax=('vmax', 'max'), dashes=('A0', 'size'))

# %% [markdown]
# ## 3. Outcomes and the comparison set
# Outcome: **share of active games started** (career games started / career games active) and **snaps per active game**. Both measure what NFL coaching staffs decided, which is the outcome teams care most about when they draft. Every model controls for log draft slot (undrafted = pick 300), weight, top speed, the official 10-yard split and draft class, and works **within position group** (all variables are z-scored inside the group).

# %%
X = eng.join(combine).join(players[['display_name', 'nfl_position', 'draft_overall_pick']]).join(career)
X = X[X.combine_position.isin(POS)].copy()
X['start_rate'] = X.career_games_started / X.career_games_active.clip(lower=1)
X['snap_share'] = (X.career_offensive_snaps + X.career_defensive_snaps) / X.career_games_active.clip(lower=1)
X['lpick'] = np.log(X.draft_overall_pick.fillna(300))
X['drafted'] = X.draft_overall_pick.notna()
for c in ['A0', 'V0', 'vmax', 'combine_weight', 'ten_yd_split', 'forty', 'start_rate', 'snap_share']:
    X[c + '_z'] = X.groupby('combine_position')[c].transform(lambda v: (v - v.mean()) / v.std())
print(len(X), 'players with a fitted 40;', X.combine_position.value_counts().to_dict())
print('within-position correlations:')
print(X[['A0_z', 'ten_yd_split_z', 'vmax_z', 'forty_z', 'combine_weight_z']].corr().round(2))

# %%
# Figure 1: same 40 time, different engines
pair = [('Jalen McMillan', BLUE), ('Luke McCaffrey', ORANGE)]
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for name, col in pair:
    pid = X.index[X.display_name == name][0]
    d = dash[dash.nfl_id == pid].sort_values('A0').iloc[-1]
    tr = f[(f.event_id == d.event_id) & (f.nfl_id == pid)]; s = tr.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
    t = np.arange(len(s) - on) / 10; ax.plot(t, s[on:], 'o', ms=3.5, color=col, alpha=0.55)
    tt = np.linspace(0, min(t.max(), (pk - on + 5) / 10), 200); ax.plot(tt, model(tt, d.V0, d.tau), color=col, lw=2)
    r = X.loc[pid]
    ax.annotate(f"{name}\n40: {r.forty:.2f}s | 10-yd: {r.ten_yd_split:.2f}s\nA0 {r.A0:.1f} yd/s² | pick {int(r.draft_overall_pick)}\n{int(r.career_games_started)} NFL starts",
                xy=(0.75 if col == BLUE else 1.9, model(0.75 if col == BLUE else 1.9, d.V0, d.tau)), xytext=(0.05 if col == BLUE else 2.4, 9.6 if col == BLUE else 4.2),
                fontsize=8.5, color=INK, arrowprops=dict(arrowstyle='-', color=col, lw=1))
ax.set_xlabel('seconds from the start of the tracked clip'); ax.set_ylabel('speed (yd/s)'); ax.set_ylim(0, 12); ax.set_xlim(0, 5)
ax.set_title('Same 40 time, two different engines')
plt.tight_layout(); plt.savefig(OUT + 'fig1_two_engines.png'); plt.show()

# %%
# Figure 2: A0 is nearly invisible to the stopwatch split
fig, axs = plt.subplots(1, 2, figsize=(8.4, 3.6), sharey=True)
for ax, (c, lab) in zip(axs, [('ten_yd_split_z', 'official 10-yard split (z, within position)'), ('vmax_z', 'tracked top speed (z, within position)')]):
    d = X[['A0_z', c]].dropna(); r = d.corr().iloc[0, 1]
    ax.scatter(d[c], d.A0_z, s=12, color=BLUE, alpha=0.55, edgecolor='white', linewidth=0.4)
    ax.set_xlabel(lab); ax.set_title(f'r = {r:+.2f}  (n = {len(d)})', fontweight='normal')
axs[0].set_ylabel('acceleration capacity A0 (z)')
fig.suptitle('A0 is a separate quality, not a re-labelled split', fontweight='bold', fontsize=11)
plt.tight_layout(); plt.savefig(OUT + 'fig2_independence.png'); plt.show()

# %% [markdown]
# ## 4. Does A0 predict who plays?

# %%
FORM = '{y} ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)'
main = {}
for y in ['start_rate_z', 'snap_share_z']:
    m = smf.ols(FORM.format(y=y), data=X).fit(cov_type='HC3'); main[y] = m
    print(y, 'n=%d' % m.nobs, ' | '.join(f'{k}: {m.params[k]:+.3f} (p={m.pvalues[k]:.3f})' for k in ['A0_z', 'vmax_z', 'ten_yd_split_z', 'combine_weight_z']))
rng = np.random.default_rng(2027); b0 = main['start_rate_z'].params['A0_z']; perm = []
for i in range(1000):
    Xp = X.copy(); Xp['A0_z'] = Xp.groupby('combine_position').A0_z.transform(lambda v: rng.permutation(v.values))
    perm.append(smf.ols(FORM.format(y='start_rate_z'), data=Xp).fit().params['A0_z'])
print('permutation p (two-sided, A0 shuffled within position):', np.mean(np.abs(perm) >= abs(b0)))

# %%
# robustness: subsets and alternative fits
rows = []
def coef(d, form, lab):
    m = smf.ols(form, data=d).fit(cov_type='HC3'); lo, hi = m.conf_int().loc['A0_z']
    rows.append((lab, m.params['A0_z'], lo, hi, m.pvalues['A0_z'], int(m.nobs)))
coef(X, FORM.format(y='start_rate_z'), 'All players')
for p in POS:
    coef(X[X.combine_position == p], '{y} ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)'.format(y='start_rate_z'), POS_NAME[p])
for yr in [2023, 2024, 2025]:
    coef(X[X.draft_year == yr], '{y} ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick'.format(y='start_rate_z'), f'{yr} draft class')
coef(X[X.drafted], FORM.format(y='start_rate_z'), 'Drafted only')
coef(X[~X.drafted], FORM.format(y='start_rate_z').replace(' + lpick', ''), 'Undrafted only')
R = pd.DataFrame(rows, columns=['subset', 'b', 'lo', 'hi', 'p', 'n']); print(R.round(3).to_string(index=False))
alt = []
for thr, extra, lab in [(0.5, 5, 'start threshold 0.5 yd/s'), (0.3, 10, 'fit to peak + 1.0 s'), (0.3, 0, 'fit to peak only')]:
    e2 = fit_dashes(f, thr, extra); e2 = e2[e2.r2 > 0.95].groupby('nfl_id').A0.mean().rename('A0b')
    Y = X.join(e2); Y['A0_z'] = Y.groupby('combine_position').A0b.transform(lambda v: (v - v.mean()) / v.std())
    m = smf.ols(FORM.format(y='start_rate_z'), data=Y).fit(cov_type='HC3'); alt.append((lab, round(m.params['A0_z'], 3), round(m.pvalues['A0_z'], 4)))
# the tracking set-up seems to differ between Combines (mean A0 by class below), so also standardise within position AND class
print('mean A0 by draft class:', X.groupby('draft_year').A0.mean().round(2).to_dict())
Y = X.copy()
for c in ['A0', 'vmax', 'ten_yd_split', 'combine_weight', 'start_rate']:
    Y[c + '_z'] = Y.groupby(['combine_position', 'draft_year'])[c].transform(lambda v: (v - v.mean()) / v.std())
m = smf.ols(FORM.format(y='start_rate_z'), data=Y).fit(cov_type='HC3'); alt.append(('z-scores within position x class', round(m.params['A0_z'], 3), round(m.pvalues['A0_z'], 4)))
print(pd.DataFrame(alt, columns=['alternative fit', 'b', 'p']).to_string(index=False))
# who is missing: players with no fitted 40 (skipped it or no usable tracking)
allp = players.join(combine[['combine_position']]).join(career); allp = allp[allp.combine_position.isin(POS)].copy()
allp['has_40'] = allp.index.isin(X.index); allp['pick'] = allp.draft_overall_pick.fillna(300)
allp['start_rate'] = allp.career_games_started / allp.career_games_active.clip(lower=1)
print(allp.groupby('has_40').agg(players=('pick', 'size'), median_pick=('pick', 'median'), share_drafted=('draft_overall_pick', lambda v: v.notna().mean()), start_share=('start_rate', 'mean')).round(3))

# %%
# Figure 3: coefficient plot
fig, ax = plt.subplots(figsize=(7.2, 4.6))
R2 = R.iloc[::-1].reset_index(drop=True)
for i, r in R2.iterrows():
    col = BLUE if r.subset == 'All players' else (INK2 if 'class' in r.subset or 'rafted' in r.subset else AQUA)
    ax.plot([r.lo, r.hi], [i, i], color=col, lw=2); ax.plot(r.b, i, 'o', color=col, ms=7, markeredgecolor='white')
    ax.text(1.02, i, f'n={r.n}', transform=ax.get_yaxis_transform(), va='center', fontsize=8, color=INK2)
ax.axvline(0, color=INK, lw=1); ax.set_yticks(range(len(R2))); ax.set_yticklabels(R2.subset)
ax.set_xlabel('change in start share (SD) per 1 SD more acceleration capacity\n(controls: draft slot, weight, top speed, 10-yd split, class)')
ax.set_title('More acceleration capacity, more starts, almost everywhere')
plt.tight_layout(); plt.savefig(OUT + 'fig3_effects.png'); plt.show()

# %%
# what the stopwatch-only model sees (for the table in the writeup)
for lab, form in [('stopwatch only', '{y} ~ ten_yd_split_z + forty_z + combine_weight_z + lpick + C(draft_year)'),
                  ('stopwatch + A0', '{y} ~ A0_z + ten_yd_split_z + forty_z + combine_weight_z + lpick + C(draft_year)')]:
    m = smf.ols(form.format(y='start_rate_z'), data=X).fit(cov_type='HC3')
    print(lab, ' | '.join(f'{k}: {m.params[k]:+.3f} (p={m.pvalues[k]:.3f})' for k in m.params.index if k.endswith('_z')), '| adj R2', round(m.rsquared_adj, 3))

# %%
# Out of sample: fit on two draft classes, predict the third (leave-one-class-out)
from sklearn.metrics import roc_auc_score
X['starter'] = (X.start_rate >= 0.5).astype(int)
BASE = 'start_rate_z ~ vmax_z + ten_yd_split_z + combine_weight_z + lpick'
oos = []
for yr in sorted(X.draft_year.unique()):
    tr, te = X[X.draft_year != yr], X[X.draft_year == yr]
    for lab, frm in [('without A0', BASE), ('with A0', BASE + ' + A0_z')]:
        mse = ((te.start_rate_z - smf.ols(frm, data=tr).fit().predict(te)) ** 2).mean()
        auc = roc_auc_score(te.starter, smf.logit(frm.replace('start_rate_z', 'starter'), data=tr).fit(disp=0).predict(te))
        oos.append((yr, lab, mse, auc))
OOS = pd.DataFrame(oos, columns=['held-out class', 'model', 'MSE', 'AUC (regular starter)'])
print(OOS.round(3).to_string(index=False))
w = OOS.pivot(index='held-out class', columns='model', values='MSE')
print('MSE reduction from adding A0, by held-out class (%):', (100 * (1 - w['with A0'] / w['without A0'])).round(1).to_dict())

# %%
# The effect in football units
CTRL = ' ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)'
m = smf.ols('start_rate' + CTRL, data=X).fit(cov_type='HC3')
print(f"share of games started: {100 * m.params['A0_z']:+.1f} percentage points per SD of A0 (p={m.pvalues['A0_z']:.3f}); mean {100 * X.start_rate.mean():.0f}%")
lg = smf.logit('starter' + CTRL, data=X).fit(disp=0)
print(f"odds of becoming a regular starter (>=50% of games): x{np.exp(lg.params['A0_z']):.2f} per SD (p={lg.pvalues['A0_z']:.3f}); base rate {100 * X.starter.mean():.0f}%")
r1 = rel['A0']
print('reliability of mean A0 over k dashes (Spearman-Brown):', {k: round(k * r1 / (1 + (k - 1) * r1), 2) for k in [1, 2, 3, 4]})

# %%
# Finer models of the same question
import statsmodels.api as sm
# (a) games started is a count out of games active: fractional logit with robust errors (one row per player)
G_ = X[X.career_games_active > 0]
fl = smf.glm('start_rate' + CTRL, data=G_, family=sm.families.Binomial()).fit(cov_type='HC1')
G2_ = G_.copy(); G2_['A0_z'] += 1
print(f"fractional logit: odds of starting a game x{np.exp(fl.params['A0_z']):.2f} per SD (95% CI {np.exp(fl.conf_int().loc['A0_z'][0]):.2f} to {np.exp(fl.conf_int().loc['A0_z'][1]):.2f}, p={fl.pvalues['A0_z']:.4f}); "
      f"predicted start share {100 * fl.predict(G_).mean():.1f}% -> {100 * fl.predict(G2_).mean():.1f}% (n={int(fl.nobs)})")
nb = smf.glm('career_games_started' + CTRL, data=G_, family=sm.families.NegativeBinomial(alpha=1.0), offset=np.log(G_.career_games_active)).fit()
print(f"negative binomial with games active as exposure: rate ratio x{np.exp(nb.params['A0_z']):.2f} per SD (p={nb.pvalues['A0_z']:.3f})")
# (b) measurement error: one dash repeats at r1, so the mean of a player's dashes is a noisy A0. Regression calibration:
k_ = X.dashes.clip(upper=2); Rk = (k_ * r1 / (1 + (k_ - 1) * r1)).mean()
res_ = smf.ols('A0_z ~ vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)', data=X).fit().resid
Rp = 1 - (1 - Rk) * X.A0_z.var() / res_.var(); b_ = main['start_rate_z'].params['A0_z']
print(f"reliability of a player's mean A0 {Rk:.2f}; after the controls {Rp:.2f}; corrected effect {b_ / Rp:.2f} SD per SD of true A0 (observed {b_:.3f})")
# (c) do positions differ? random-effects pooling of the five position slopes (DerSimonian-Laird)
Rpos = R[R.subset.isin(POS_NAME.values())].copy(); Rpos['se'] = (Rpos.hi - Rpos.lo) / 3.92
w_ = 1 / Rpos.se ** 2; bf = (w_ * Rpos.b).sum() / w_.sum(); Qh = (w_ * (Rpos.b - bf) ** 2).sum()
tau2 = max(0, (Qh - 4) / (w_.sum() - (w_ ** 2).sum() / w_.sum()))
Rpos['pooled'] = (Rpos.b / Rpos.se ** 2 + bf / max(tau2, 1e-9)) / (1 / Rpos.se ** 2 + 1 / max(tau2, 1e-9))
from scipy.stats import chi2
print(f"heterogeneity across positions: Q = {Qh:.2f} on 4 df (p = {chi2.sf(Qh, 4):.2f}), tau^2 = {tau2:.4f}")
print(Rpos[['subset', 'b', 'se', 'pooled', 'n']].round(3).to_string(index=False))
# (d) is A0 just 'force per pound' (broad jump / weight)?
X['jump_per_lb'] = X.broad_jump / X.combine_weight
X['jump_per_lb_z'] = X.groupby('combine_position').jump_per_lb.transform(lambda v: (v - v.mean()) / v.std())
Yj = X.dropna(subset=['jump_per_lb_z'])
for lab, extra in [('same players, no jump', ''), ('plus broad jump / weight', ' + jump_per_lb_z')]:
    mj = smf.ols('start_rate_z' + CTRL + extra, data=Yj).fit(cov_type='HC3')
    print(f"{lab:26s} n={int(mj.nobs)} A0 {mj.params['A0_z']:+.3f} (p={mj.pvalues['A0_z']:.3f})" + (f" | jump/lb {mj.params['jump_per_lb_z']:+.3f} (p={mj.pvalues['jump_per_lb_z']:.2f})" if extra else ''))
# (e) the same numbers in sprint-science units (Samozino): F0 = A0 in m/s2 per kg, Pmax = F0 * V0 / 4
YD = 0.9144
X['F0_N_per_kg'] = X.A0 * YD; X['Pmax_W_per_kg'] = X.F0_N_per_kg * X.V0 * YD / 4; X['F0_N'] = X.F0_N_per_kg * X.combine_weight * 0.4536
print(X.groupby('combine_position')[['F0_N_per_kg', 'F0_N', 'Pmax_W_per_kg']].median().round(1).to_string())
print('1 SD of A0 within position, in N per kg of body mass:', (X.groupby('combine_position').A0.std() * YD).round(2).to_dict())

# %%
# In a GM's currency: how many draft slots is one SD of A0 worth?
# start share falls with log(pick), so +1 SD of A0 equals multiplying the pick number by exp(b_A0 / b_logpick)
FPICK = 'start_rate ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)'
m = smf.ols(FPICK, data=X).fit(cov_type='HC3'); fac = np.exp(m.params['A0_z'] / m.params['lpick'])
rng = np.random.default_rng(7); boot = []
for _ in range(1000):
    mb = smf.ols(FPICK, data=X.sample(len(X), replace=True, random_state=int(rng.integers(1e9)))).fit()
    boot.append(np.exp(mb.params['A0_z'] / mb.params['lpick']))
lo, hi = np.percentile(boot, [2.5, 97.5])
print(f"+1 SD of A0 ~ being picked at {fac:.2f} x the pick number (bootstrap 95% CI {lo:.2f} to {hi:.2f})")
print('examples:', {p: round(p * fac) for p in [32, 64, 100, 150, 200]})
# did the draft already price A0? log(pick) on the Combine measures
mp = smf.ols('lpick ~ A0_z + vmax_z + ten_yd_split_z + combine_weight_z + C(draft_year)', data=X).fit(cov_type='HC3')
print('draft price per SD (pick multiplier):', {k: f"x{np.exp(mp.params[k]):.2f} (p={mp.pvalues[k]:.3f})" for k in ['A0_z', 'vmax_z', 'ten_yd_split_z', 'combine_weight_z']})

# %%
# Figure 4: games started by A0 quartile, among players drafted in the same range
X['A0_q'] = X.groupby('combine_position').A0.transform(lambda v: pd.qcut(v.rank(method='first'), 4, labels=False) + 1)
X['round_grp'] = pd.cut(X.draft_overall_pick.fillna(300), [0, 64, 160, 400], labels=['picks 1-64', 'picks 65-160', 'pick 161+ / undrafted'])
T = X.groupby(['round_grp', 'A0_q']).start_rate.agg(['mean', 'size']).reset_index()
fig, ax = plt.subplots(figsize=(7.2, 3.8)); w = 0.2
cols = ['#cfe2f8', '#8dbbef', '#4f97e6', BLUE]
for q in range(1, 5):
    d = T[T.A0_q == q]; xs = np.arange(3) + (q - 2.5) * w
    ax.bar(xs, d['mean'] * 100, width=w - 0.02, color=cols[q - 1], label=f'A0 quartile {q}' + (' (lowest)' if q == 1 else ' (highest)' if q == 4 else ''))
    for xx, (mn, n) in zip(xs, zip(d['mean'], d['size'])): ax.text(xx, mn * 100 + 1, f'{mn*100:.0f}', ha='center', fontsize=7.5, color=INK2)
ax.set_xticks(range(3)); ax.set_xticklabels(T.round_grp.cat.categories); ax.set_ylabel('% of active games started')
ax.legend(frameon=False, fontsize=8, ncol=2); ax.set_title('Outside the top 64 picks, the highest-A0 quartile starts most')
plt.tight_layout(); plt.savefig(OUT + 'fig4_quartiles.png'); plt.show()

# %% [markdown]
# ## 4d. The draft-room test: two players, a few picks apart, who wins the job?
# The question a front office actually faces on day two and three: two players at the same position, picked close together in the same draft. Which one ends up starting more of his games? For every such pair (picks 65 and later, both drafted, same position and class, picks at most 20 apart; 10 and 32 as checks) we ask how often each tiebreaker picks the player who started a larger share of his games. 50% is a coin flip. The null band comes from shuffling each measure across players within position and class 2,000 times.

# %%
TB = X[(X.draft_overall_pick >= 65)].copy()
def pair_index(win):
    I = []
    for _, g in TB.groupby(['combine_position', 'draft_year']):
        ix, pk = g.index.values, g.draft_overall_pick.values
        I += [(ix[i], ix[j]) for i in range(len(ix)) for j in range(i + 1, len(ix)) if abs(pk[i] - pk[j]) <= win]
    return I
pos_tb = {k: TB.index.get_loc(k) for k in TB.index}; sr_tb = TB.start_rate.values
cells_tb = [TB.index.get_indexer(g.index) for _, g in TB.groupby(['combine_position', 'draft_year'])]
def win_rate(v, I):
    v = np.asarray(v, float); ii = np.array([pos_tb[i] for i, _ in I]); jj = np.array([pos_tb[j] for _, j in I])
    a = v[ii] - v[jj]; b = sr_tb[ii] - sr_tb[jj]; ok = (a != 0) & (b != 0) & ~np.isnan(a)
    return np.mean(np.sign(a[ok]) == np.sign(b[ok])), ok.sum()
def shuffled(v):
    v = np.asarray(v, float).copy()
    for c in cells_tb: v[c] = v[rng.permutation(c)]
    return v
CRIT = [('bigger engine (A0)', 'A0', 1), ('earlier pick (the draft board)', 'draft_overall_pick', -1), ('faster 10-yd split', 'ten_yd_split', -1),
        ('higher top speed', 'vmax', 1), ('faster official 40', 'forty', -1)]
rng = np.random.default_rng(2027); tb = []
for win in [10, 20, 32]:
    I = pair_index(win)
    for lab, col, sg in CRIT:
        obs, n = win_rate(TB[col].values * sg, I); null = []
        for _ in range(2000):
            null.append(win_rate(shuffled(TB[col].values * sg), I)[0])
        null = np.array(null)
        tb.append((win, lab, n, obs, np.percentile(null, 2.5), np.percentile(null, 97.5), (1 + (null >= obs).sum()) / 2001, (1 + (null <= obs).sum()) / 2001))
TBR = pd.DataFrame(tb, columns=['window', 'tiebreaker', 'pairs', 'win_rate', 'null_lo', 'null_hi', 'p_better', 'p_worse'])
print(TBR.round(3).to_string(index=False))
I20 = pair_index(20); gain = []
for i, j in I20:
    if X.A0[i] != X.A0[j]:
        hi, lo = (i, j) if X.A0[i] > X.A0[j] else (j, i); gain.append(X.career_games_started[hi] - X.career_games_started[lo])
print(f"picks at most 20 apart: taking the bigger engine meant {np.mean(gain):+.1f} career starts on average ({len(gain)} pairs)")

# %%
# Figure: the draft-room test
d20 = TBR[TBR.window == 20].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(7.6, 3.6)); ys = np.arange(len(d20))[::-1]
for y, (_, r) in zip(ys, d20.iterrows()):
    col = BLUE if r.p_better < 0.05 else (ORANGE if r.p_worse < 0.05 else '#9fb4cc')
    ax.fill_betweenx([y - 0.32, y + 0.32], r.null_lo * 100, r.null_hi * 100, color=GRID, lw=0)
    ax.barh(y, r.win_rate * 100 - 50, left=50, height=0.5, color=col, zorder=3)
    ax.text(66.5, y, f'{r.win_rate * 100:.0f}%', va='center', ha='right', fontsize=9.5, color=INK, fontweight='bold')
    for w_, mk in [(10, 'o'), (32, 'D')]:
        v = TBR[(TBR.window == w_) & (TBR.tiebreaker == r.tiebreaker)].win_rate.iloc[0] * 100
        ax.plot(v, y, mk, ms=4.5, color=INK2, markerfacecolor='white', zorder=4)
ax.axvline(50, color=INK, lw=1, zorder=5); ax.grid(axis='y', visible=False); ax.set_yticks(ys); ax.set_yticklabels(d20.tiebreaker); ax.set_xlim(37, 67)
ax.set_xlabel('% of pairs where the tiebreaker picks the player who started more\n(same position and class, both drafted at pick 65+, picks at most 20 apart)')
ax.set_title('Two players, a few picks apart: the bigger engine wins the job, the faster 40 loses it', fontsize=10, pad=16)
ax.text(0, 1.01, 'grey band: 95% of random shuffles   markers: pairs at most 10 (circle) or 32 (diamond) picks apart', transform=ax.transAxes, fontsize=7.5, color=INK2)
plt.tight_layout(); plt.savefig(OUT + 'fig_tiebreak.png'); plt.show()

# %% [markdown]
# ## 4b. Where the signal lives: the launch the clock does not see
# A0 is the slope of the curve at the start of the clip, so it is shaped by the first few tenths of a second. We split each dash into the **launch** (time from the start of the clip, when the player is already moving at about 0.6 yd/s, to 2 yd/s) and the **drive** (A0 refitted only on frames above 2 yd/s with a free start time), and compare both with the official clock: the gap between the tracked 10-yard time (from the start of the clip) and the official 10-yard split tells us how much of the start the official clock leaves out.

# %%
def m3(t, V0, tau, t0):
    tt = np.clip(t - t0, 0, None); return V0 * (1 - np.exp(-tt / tau))
parts = []
for (eid, pid), d in f.groupby(['event_id', 'nfl_id']):
    s = d.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
    i2 = on + int(np.argmax(s[on:] > 2.0)); seg = s[i2:pk + 5]
    try:
        (V0, tau, t0), _ = curve_fit(m3, np.arange(len(seg)) / 10, seg, p0=[11, 1.2, -0.2], bounds=([5, 0.2, -2], [16, 5, 0.5]), maxfev=5000)
    except Exception:
        continue
    cum = np.r_[0, np.cumsum(np.hypot(np.diff(d.x.values[on:]), np.diff(d.y.values[on:])))]
    parts.append((eid, pid, (i2 - on) / 10, V0 / tau, np.interp(10, cum, np.arange(len(cum)) / 10)))
parts = pd.DataFrame(parts, columns=['event_id', 'nfl_id', 'launch', 'A0_drive', 't10_tracked']).merge(dash[['event_id', 'nfl_id', 'A0', 'attempt']], on=['event_id', 'nfl_id'])
print(f'median launch time: {parts.launch.median():.2f} s');
print('per-dash correlations:'); print(parts[['launch', 'A0_drive', 'A0']].corr().round(2))
parts['rk'] = parts.sort_values('attempt').groupby('nfl_id').cumcount()
pr_ = parts[parts.rk < 2].pivot(index='nfl_id', columns='rk', values=['launch', 'A0_drive']).dropna()
print('test-retest (first two dashes):', {k: round(pr_[k].corr().iloc[0, 1], 2) for k in ['launch', 'A0_drive']}, 'n =', len(pr_))
X = X.join(parts.groupby('nfl_id').agg(launch=('launch', 'mean'), A0_drive=('A0_drive', 'mean'), t10_tracked=('t10_tracked', 'min')))
for c in ['launch', 'A0_drive']:
    X[c + '_z'] = X.groupby('combine_position')[c].transform(lambda v: (v - v.mean()) / v.std())
X['clock_gap'] = X.t10_tracked - X.ten_yd_split
print(f"official clock starts {X.clock_gap.median():.2f} s after the tracked clip starts (median); r(gap, launch) = {X[['clock_gap', 'launch']].corr().iloc[0, 1]:.2f}; r(official 10-yd split, launch) = {X[['ten_yd_split', 'launch']].corr().iloc[0, 1]:.2f}")
# the 2 yd/s cut-off is our choice: show the launch effect for other cut-offs too
lr = []; keep = set(zip(dash.event_id, dash.nfl_id))   # same dashes as the A0 fits
for hi in [1.5, 2.0, 2.5, 3.0]:
    L = {}
    for (eid, pid), d in f.groupby(['event_id', 'nfl_id']):
        if (eid, pid) not in keep: continue
        s = d.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
        L.setdefault(pid, []).append(np.argmax(s[on:] > hi) / 10)
    Y = X.join(pd.Series({k: np.mean(v) for k, v in L.items()}, name='Lh'))
    Y['Lh_z'] = Y.groupby('combine_position').Lh.transform(lambda v: (v - v.mean()) / v.std())
    m = smf.ols('start_rate_z ~ Lh_z + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)', data=Y).fit(cov_type='HC3')
    lr.append((hi, round(m.params['Lh_z'], 3), round(m.pvalues['Lh_z'], 4)))
print(pd.DataFrame(lr, columns=['launch ends at (yd/s)', 'b', 'p']).to_string(index=False))
for lab, rhs in [('launch only', 'launch_z'), ('drive only', 'A0_drive_z'), ('both', 'launch_z + A0_drive_z')]:
    m = smf.ols(f'start_rate_z ~ {rhs} + vmax_z + ten_yd_split_z + combine_weight_z + lpick + C(draft_year)', data=X).fit(cov_type='HC3')
    print(f'{lab:12s}', ' | '.join(f'{k}: {m.params[k]:+.3f} (p={m.pvalues[k]:.3f})' for k in ['launch_z', 'A0_drive_z'] if k in m.params))

# %%
# Figure: the hidden third of a second
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.7), gridspec_kw={'width_ratios': [1.15, 1]})
for name, col in pair:
    pid = X.index[X.display_name == name][0]
    d = dash[dash.nfl_id == pid].sort_values('A0').iloc[-1]
    tr = f[(f.event_id == d.event_id) & (f.nfl_id == pid)]; s = tr.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
    v = s[on:on + 21]; t = np.arange(len(v)) / 10; i2 = int(np.argmax(v > 2.0))
    a1.axvspan(0, t[i2], color=col, alpha=0.10, lw=0)
    a1.plot(t, v, color=col, lw=2.2); a1.text(t[i2] + 0.03, 0.35 if col == ORANGE else 1.1, f'{name.split()[1]} launch {t[i2]:.1f} s', color=col, fontsize=8.5)
a1.axhline(2.0, color=INK2, lw=0.8, ls=':'); a1.set_xlim(0, 2); a1.set_ylim(0, 10)
a1.set_xlabel('seconds from the start of the tracked clip'); a1.set_ylabel('speed (yd/s)'); a1.set_title('The launch: clip start to 2 yd/s', fontsize=10)
a2.scatter(X.launch, X.clock_gap, s=11, color=BLUE, alpha=0.5, edgecolor='white', linewidth=0.4)
r = X[['launch', 'clock_gap']].corr().iloc[0, 1]
a2.set_xlabel('launch time at the Combine (s, mean of dashes)'); a2.set_ylabel('tracked 10-yd time minus\nofficial 10-yd split (s)')
a2.set_title(f'The official clock misses the launch (r = {r:.2f})', fontsize=10)
plt.tight_layout(); plt.savefig(OUT + 'fig_launch.png'); plt.show()

# %% [markdown]
# ## 4c. Is it one lucky definition? A specification curve
# "Early acceleration" can be measured many reasonable ways, and every choice is a fork where a researcher could fool himself. So we run all of them at once (Simonsohn, Simmons and Nelson's specification curve): **6 measures** (A0 from the clip start; A0 from a fit with a free start time, which does not care where the clip begins; peak sensor acceleration in the first second; speed gained in the first second; speed 0.5 s into the clip; minus the launch time) **x 3 ways to combine dashes** (mean, best, first) **x 2 standardisations** (within position; within position and class) **x 2 outcomes** (share of games started; snaps per game) = 72 models, all with the same controls. Joint test: shuffle all six measures together across players within position and class 500 times and see how often the shuffled curve looks as good as the real one.

# %%
ms = []
for (eid, pid), d in f.groupby(['event_id', 'nfl_id']):
    s_ = d.s.values; a_ = d.a.values; pk = int(np.argmax(s_)); t_ = np.arange(len(s_)) / 10
    try:
        (V0f, tauf, t0f), _ = curve_fit(m3, t_[:pk + 5], s_[:pk + 5], p0=[10, 1, -0.1], bounds=([5, 0.2, -1.5], [16, 5, 0.5]), maxfev=5000)
    except Exception:
        continue
    ms.append((eid, pid, V0f / tauf, a_[:11].max(), s_[min(10, len(s_) - 1)] - s_[0], s_[5]))
ms = pd.DataFrame(ms, columns=['event_id', 'nfl_id', 'A0_free_start', 'peak_accel_1s', 'speed_gain_1s', 'speed_at_0.5s'])
ms = ms.merge(dash[['event_id', 'nfl_id', 'A0', 'rk']], on=['event_id', 'nfl_id']).merge(parts[['event_id', 'nfl_id', 'launch']], on=['event_id', 'nfl_id'], how='left')
ms['minus_launch'] = -ms.launch
METS = ['A0', 'A0_free_start', 'peak_accel_1s', 'speed_gain_1s', 'speed_at_0.5s', 'minus_launch']
print('per-dash correlations of the six measures:'); print(ms[METS].corr().round(2))
AGG = {'mean': ms.groupby('nfl_id')[METS].mean(), 'best': ms.groupby('nfl_id')[METS].max(), 'first': ms[ms.rk == 0].set_index('nfl_id')[METS]}
import itertools
SPECS = list(itertools.product(METS, AGG, ['position', 'position x class'], ['start_rate_z', 'snap_share_z']))
pos_, cls_ = X.combine_position.values, X.draft_year.values
Cm = np.column_stack([np.ones(len(X)), X.vmax_z, X.ten_yd_split_z, X.combine_weight_z, X.lpick, cls_ == 2024, cls_ == 2025]).astype(float)
GID = {'position': pd.factorize(pos_)[0], 'position x class': pd.factorize(pd.Series(pos_) + pd.Series(cls_).astype(str))[0]}
def zgrp(v, st):
    g = GID[st]; n = np.bincount(g); m = np.bincount(g, v) / n; d = v - m[g]
    return d / np.sqrt(np.bincount(g, d ** 2) / (n - 1))[g]
def curve(order=None):
    out = []
    for m_, a_, st_, y_ in SPECS:
        v = AGG[a_][m_].reindex(X.index).values
        if order is not None: v = v[order]
        A = np.column_stack([zgrp(v, st_), Cm]); y = X[y_].values
        bb = np.linalg.lstsq(A, y, rcond=None)[0]; r_ = y - A @ bb
        se = np.sqrt(r_ @ r_ / (len(y) - A.shape[1]) * np.linalg.inv(A.T @ A)[0, 0]); out.append((bb[0], se))
    return np.array(out)
obs = curve()
SC = pd.DataFrame(SPECS, columns=['measure', 'dashes', 'standardised within', 'outcome']); SC['b'], SC['se'] = obs[:, 0], obs[:, 1]
SC['sig'] = SC.b / SC.se > 1.96
rng = np.random.default_rng(2027); cells = pd.Series(np.arange(len(X))).groupby([pos_, cls_]); nullc = []
for i in range(500):
    order = np.empty(len(X), int)
    for _, ix in cells: order[ix.values] = rng.permutation(ix.values)
    r_ = curve(order); nullc.append((np.median(r_[:, 0]), np.mean(r_[:, 0] / r_[:, 1] > 1.96)))
nullc = np.array(nullc)
p_med = (1 + (nullc[:, 0] >= SC.b.median()).sum()) / (1 + len(nullc)); p_sig = (1 + (nullc[:, 1] >= SC.sig.mean()).sum()) / (1 + len(nullc))
print(f"{len(SC)} specifications: {100 * (SC.b > 0).mean():.0f}% positive, {100 * SC.sig.mean():.0f}% with p < 0.05; median effect {SC.b.median():.3f} SD (range {SC.b.min():.3f} to {SC.b.max():.3f})")
print(f"joint permutation test: p = {p_med:.3f} for the median effect, p = {p_sig:.3f} for the share significant (null median share {100 * np.median(nullc[:, 1]):.0f}%)")
print(SC.groupby('measure').b.median().round(3).to_dict())

# %%
# Figure: the specification curve
SCs = SC.sort_values('b').reset_index(drop=True)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.2, 5.6), sharex=True, gridspec_kw={'height_ratios': [1.25, 1]})
xs = np.arange(len(SCs)); col_ = np.where(SCs.sig, BLUE, '#9fb4cc')
ax1.vlines(xs, SCs.b - 1.96 * SCs.se, SCs.b + 1.96 * SCs.se, color=col_, lw=1.2, alpha=0.6)
ax1.scatter(xs, SCs.b, s=14, color=col_, zorder=3, edgecolor='white', linewidth=0.4)
ax1.axhline(0, color=INK, lw=1); ax1.set_ylabel('effect on playing time\n(SD per SD)')
ax1.set_title(f"72 reasonable ways to measure early acceleration: all positive, {100 * SC.sig.mean():.0f}% significant (joint p = {p_med:.3f})", fontsize=10)
ax1.text(0.01, 0.95, 'blue: p < 0.05   bars: 95% CI', transform=ax1.transAxes, fontsize=8, color=INK2, va='top')
LAB = {'A0': 'A0, clip start', 'A0_free_start': 'A0, free start', 'peak_accel_1s': 'peak accel., 1st s', 'speed_gain_1s': 'speed gain, 1st s',
       'speed_at_0.5s': 'speed at 0.5 s', 'minus_launch': 'quick launch', 'mean': 'mean of dashes', 'best': 'best dash', 'first': 'first dash',
       'position': 'z within position', 'position x class': 'z within position x class', 'start_rate_z': 'games started', 'snap_share_z': 'snaps per game'}
rowsets = [('measure', METS), ('dashes', ['mean', 'best', 'first']), ('standardised within', ['position', 'position x class']), ('outcome', ['start_rate_z', 'snap_share_z'])]
yl, yt, yy = [], [], 0
for colname, vals in rowsets:
    for v in vals:
        on_ = SCs[colname] == v; ax2.scatter(xs[on_], np.full(on_.sum(), yy), s=7, color=np.array(col_)[on_.values], marker='s')
        yt.append(yy); yl.append(LAB[v]); yy -= 1
    yy -= 0.6
ax2.set_yticks(yt); ax2.set_yticklabels(yl, fontsize=7.5); ax2.grid(False); ax2.set_xlabel('specifications, sorted by effect')
ax2.spines['left'].set_visible(False); ax2.tick_params(axis='y', length=0)
plt.tight_layout(); plt.savefig(OUT + 'fig_spec_curve.png'); plt.show()

# %% [markdown]
# ## 5. Does Combine A0 show up on the field?
# We look for the same quality in the 10 Hz game tracking: the 90th percentile of each player's peak acceleration per play (first 6 s after the snap), on plays where he is asked to accelerate hard in a straight line (receivers and tight ends on go, post and corner routes; offensive linemen on run plays; defenders on pass plays). Body weight drives both Combine times and in-game acceleration (especially on the defensive line, where edge rushers and interior linemen share a group), so we hold weight fixed with a partial rank correlation.

# %%
pp = pd.read_csv(IN + 'player_play.csv', usecols=['game_id', 'play_id', 'nfl_id', 'route_ran', 'pass_result'])
peak = []
for yr in [2023, 2024, 2025]:
    fn = f'{IN}game_tracking_{yr}.csv'
    if not os.path.exists(fn):
        continue
    g = pd.read_csv(fn, usecols=['game_id', 'play_id', 'nfl_id', 'time', 's', 'event'])
    g = g.sort_values(['game_id', 'play_id', 'nfl_id', 'time']); key = ['game_id', 'play_id', 'nfl_id']
    g['fi'] = g.groupby(key).cumcount()
    snap = g[g.event == 'ball_snap'].groupby(key).fi.min().rename('snap'); g = g.join(snap, on=key)
    g = g[(g.fi >= g.snap) & (g.fi <= g.snap + 60)]
    g['ss'] = g.groupby(key).s.transform(lambda v: v.rolling(3, center=True, min_periods=1).mean())
    g['acc'] = g.groupby(key).ss.diff() * 10
    peak.append(g.groupby(key).acc.max().rename('amax').reset_index()); del g
peak = pd.concat(peak).merge(pp, on=['game_id', 'play_id', 'nfl_id'])
sel = {'WR': peak.route_ran.isin(['GO', 'POST', 'CORNER']), 'TE': peak.route_ran.isin(['GO', 'POST', 'CORNER']),
       'OL': peak.pass_result.isna(), 'DL': peak.pass_result.notna(), 'DB': peak.pass_result.notna()}
pos_of = combine.combine_position
from scipy.stats import rankdata, pearsonr
def partial_rho(a, b, c):
    """Spearman correlation of a and b after removing c (weight) from both ranks."""
    a, b, c = (rankdata(v) for v in (a, b, c))
    res = lambda y: y - np.polyval(np.polyfit(c, y, 1), c)
    return pearsonr(res(a), res(b))[0]
gres = []
for p, m in sel.items():
    q = peak[m & peak.nfl_id.map(pos_of).eq(p)].groupby('nfl_id').amax.agg(['size', lambda v: v.quantile(.9)])
    q.columns = ['plays', 'game_peak']; q = q[q.plays >= 30]
    d = X[X.combine_position == p].join(q, how='inner').dropna(subset=['ten_yd_split', 'combine_weight', 'launch', 'A0_drive'])
    if len(d) < 15: continue
    gres.append((p, len(d), partial_rho(d.game_peak, d.A0, d.combine_weight), partial_rho(d.game_peak, d.ten_yd_split, d.combine_weight),
                 partial_rho(d.game_peak, d.vmax, d.combine_weight), partial_rho(d.game_peak, d.launch, d.combine_weight), partial_rho(d.game_peak, d.A0_drive, d.combine_weight)))
G = pd.DataFrame(gres, columns=['pos', 'n', 'rho_A0', 'rho_10yd_split', 'rho_top_speed', 'rho_launch', 'rho_drive']); print(G.round(2).to_string(index=False))

# %%
# Figure 5: in-game check
fig, ax = plt.subplots(figsize=(7.0, 3.4)); xs = np.arange(len(G)); w = 0.26
for k, (c, lab, col) in enumerate([('rho_A0', 'Combine A0', BLUE), ('rho_10yd_split', '10-yard split (sign flipped)', ORANGE), ('rho_top_speed', 'Combine top speed', AQUA)]):
    vals = -G[c] if c == 'rho_10yd_split' else G[c]
    ax.bar(xs + (k - 1) * w, vals, width=w - 0.03, color=col, label=lab)
ax.axhline(0, color=INK, lw=1); ax.set_xticks(xs); ax.set_xticklabels([f'{p}\n(n={n})' for p, n in zip(G.pos, G.n)])
ax.set_ylabel('partial Spearman ρ with in-game\npeak acceleration (weight held fixed)'); ax.legend(frameon=False, fontsize=8, ncol=3, loc='upper left'); ax.set_ylim(-0.4, 0.6)
ax.set_title('Where Combine acceleration reappears in games')
plt.tight_layout(); plt.savefig(OUT + 'fig5_in_game.png'); plt.show()

# %% [markdown]
# ## 6. A scouting view
# A0 on a familiar scale: the table converts each player's A0 into a percentile within his position group at his Combine, next to his 40 time. These are the players whose 40 understates (or overstates) their burst.

# %%
X['A0_pct'] = X.groupby('combine_position').A0.rank(pct=True) * 100
X['forty_pct'] = 100 - X.groupby('combine_position').forty.rank(pct=True) * 100
X['gap'] = X.A0_pct - X.forty_pct
cols = ['display_name', 'combine_position', 'draft_year', 'draft_overall_pick', 'forty', 'ten_yd_split', 'A0', 'A0_pct', 'forty_pct', 'career_games_started']
print('Burst hidden by the 40 (A0 percentile far above 40 percentile):')
print(X.sort_values('gap', ascending=False)[cols].head(12).round(2).to_string(index=False))
X[['display_name', 'combine_position', 'draft_year', 'draft_overall_pick', 'forty', 'ten_yd_split', 'vmax', 'A0', 'V0', 'dashes', 'A0_pct', 'forty_pct',
   'start_rate', 'snap_share']].round(4).to_csv(OUT + 'acceleration_capacity_by_player.csv')
print('saved acceleration_capacity_by_player.csv')

# %% [markdown]
# ## 7. Can a team get A0 without full tracking?
# A0 needs the start of the curve. We time each tracked dash from the start of the clip to the 10-yard and 40-yard marks, solve the sprint model exactly from those two times, and compare with the full-curve A0. We also compare the official 10-yard split with the tracked 10-yard time.

# %%
from scipy.optimize import brentq
def two_point(t10, t40):
    """V0 and tau that make the sprint model pass 10 yd at t10 and 40 yd at t40 (clock started at the start of the clip)."""
    pos = lambda t, V0, tau: V0 * (t - tau * (1 - np.exp(-t / tau)))
    V0_of = lambda tau: 40 / (t40 - tau * (1 - np.exp(-t40 / tau)))
    try:
        tau = brentq(lambda tau: pos(t10, V0_of(tau), tau) - 10, 0.05, 5)
        return V0_of(tau) / tau
    except ValueError:
        return np.nan
gates = []
for (eid, pid), d in f.groupby(['event_id', 'nfl_id']):
    s = d.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
    cum = np.r_[0, np.cumsum(np.hypot(np.diff(d.x.values[on:]), np.diff(d.y.values[on:])))]
    if cum[-1] < 40: continue
    tx = lambda D: np.interp(D, cum, np.arange(len(cum)) / 10)
    gates.append((eid, pid, tx(10), tx(40)))
gates = pd.DataFrame(gates, columns=['event_id', 'nfl_id', 't10', 't40']).merge(dash[['event_id', 'nfl_id', 'A0']], on=['event_id', 'nfl_id'])
gates['A0_two_times'] = [two_point(a, b) for a, b in zip(gates.t10, gates.t40)]
print(f"A0 from two timestamps vs full-curve A0: r = {gates[['A0_two_times', 'A0']].corr().iloc[0, 1]:.2f} (n = {len(gates)} dashes)")
off = X[['ten_yd_split', 'forty']].join(gates.groupby('nfl_id')[['t10', 't40']].min(), how='inner')
print(f"official 10-yd split vs tracked 10-yd time: r = {off.ten_yd_split.corr(off.t10):.2f}; official 40 vs tracked 40: r = {off.forty.corr(off.t40):.2f} (n = {len(off)} players)")
X['A0_official'] = [two_point(a, b) for a, b in zip(X.ten_yd_split, X.forty)]
print(f"A0 solved from the official 10 and 40 vs full-curve A0: r = {X[['A0_official', 'A0']].corr().iloc[0, 1]:.2f}")

# %%
# Animation for the writeup: the two engines race (real 10 Hz tracking, played at half speed)
from matplotlib.animation import FuncAnimation, PillowWriter
race = []
for name, col in pair:
    pid = X.index[X.display_name == name][0]
    d = dash[dash.nfl_id == pid].sort_values('A0').iloc[-1]
    tr = f[(f.event_id == d.event_id) & (f.nfl_id == pid)]
    s = tr.s.values; pk = int(np.argmax(s)); low = np.where(s[:pk + 1] < 0.3)[0]; on = int(low[-1]) if len(low) else 0
    cum = np.r_[0, np.cumsum(np.hypot(np.diff(tr.x.values[on:]), np.diff(tr.y.values[on:])))]
    race.append((name, col, cum, s[on:], X.loc[pid].A0))
n = min(int(np.searchsorted(r[2], 40.5)) + 6 for r in race)
fig, (axf, axv) = plt.subplots(2, 1, figsize=(7.2, 4.6), gridspec_kw={'height_ratios': [1, 1.25]})
axf.set_xlim(-1, 41); axf.set_ylim(-0.5, 2.5); axf.set_yticks([]); axf.set_xticks(range(0, 41, 10)); axf.set_xticklabels([f'{v} yd' for v in range(0, 41, 10)])
for v in range(0, 41, 5): axf.axvline(v, color=GRID, lw=1.6 if v % 10 == 0 else 0.8, zorder=0)
axf.spines['left'].set_visible(False); axf.grid(False)
dots, trails, lines, labels = [], [], [], []
for k, (name, col, cum, s, a0) in enumerate(race):
    yk = 1.6 - 1.2 * k
    trails.append(axf.plot([], [], color=col, lw=3, alpha=0.35, solid_capstyle='round')[0])
    dots.append(axf.plot([], [], 'o', ms=11, color=col, markeredgecolor='white', markeredgewidth=1.5)[0])
    labels.append(axf.text(-0.8, yk + 0.42, f'{name}  (A0 {a0:.1f} yd/s²)', fontsize=8.5, color=INK, va='bottom'))
    lines.append(axv.plot([], [], color=col, lw=2.2, label=name)[0])
axv.set_xlim(0, (n - 1) / 10); axv.set_ylim(0, 12); axv.set_xlabel('seconds from the start of the tracked clip'); axv.set_ylabel('speed (yd/s)')
clock = axf.text(41, 2.35, '', ha='right', va='top', fontsize=9, color=INK2)
axf.set_title('Same official 40, two engines: real Combine tracking at half speed', fontsize=10.5)
def draw(i):
    for k, (name, col, cum, s, a0) in enumerate(race):
        yk = 1.6 - 1.2 * k; j = min(i, len(cum) - 1)
        dots[k].set_data([cum[j]], [yk]); trails[k].set_data([0, cum[j]], [yk, yk])
        lines[k].set_data(np.arange(j + 1) / 10, s[:j + 1])
    lead = race[0][2][min(i, len(race[0][2]) - 1)] - race[1][2][min(i, len(race[1][2]) - 1)]
    clock.set_text(f't = {i / 10:.1f} s   gap {lead:+.1f} yd')
    return dots + trails + lines + [clock]
plt.tight_layout()
FuncAnimation(fig, draw, frames=n + 8, blit=False).save(OUT + 'fig_race.gif', writer=PillowWriter(fps=5), dpi=90)
draw(int(np.searchsorted(race[0][2], 10))); plt.savefig(OUT + 'fig_race_still.png'); plt.show()
print({r[0]: round(float(np.interp(40, r[2], np.arange(len(r[2])) / 10)), 2) for r in race}, 'tracked time to 40 yd from the start of the clip')
