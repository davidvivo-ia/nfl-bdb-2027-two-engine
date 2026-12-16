# NFL Big Data Bowl 2027 - per player-play movement summaries from in-game tracking (all seasons)
import pandas as pd, numpy as np, glob, os, time
IN='/kaggle/input/nfl-big-data-bowl-2027/'
if not os.path.exists(IN):
    IN=glob.glob('/kaggle/input/**/game_tracking_2023.csv',recursive=True)[0].rsplit('/',1)[0]+'/'
print(IN, os.listdir(IN))
def play_feats(g):
    g=g.sort_values(['game_id','play_id','nfl_id','time'])
    key=['game_id','play_id','nfl_id']
    g['fi']=g.groupby(key).cumcount()
    snap=g[g.event=='ball_snap'].groupby(key).fi.min().rename('snap')
    g=g.join(snap,on=key); g=g[g.snap.notna()]
    g['k']=(g.fi-g.snap).astype(int)
    g=g[(g.k>=0)&(g.k<=60)].copy()
    g['ss']=g.groupby(key).s.transform(lambda v:v.rolling(3,center=True,min_periods=1).mean())
    g['acc']=g.groupby(key).ss.diff()*10
    g['step']=np.hypot(g.groupby(key).x.diff(),g.groupby(key).y.diff()).fillna(0)
    g['cum']=g.groupby(key).step.cumsum()
    agg=g.groupby(key).agg(vmax=('ss','max'),amax=('acc','max'),dmax=('acc','min'),n=('k','size'),path=('step','sum'))
    for thr,nm in [(1.0,'t1'),(2.0,'t2'),(5.0,'t5')]:
        agg[nm]=g[g.cum>=thr].groupby(key).k.min()/10
    for kk in [5,10,20]:
        agg[f's{kk}']=g[g.k==kk].set_index(key).ss
        agg[f'd{kk}']=g[g.k==kk].set_index(key).cum
    # biggest 0.5 s heading change at speed in the first 4 s (route break / pursuit cut)
    vx=g.groupby(key).x.diff(); vy=g.groupby(key).y.diff()
    g['hd']=np.arctan2(vy,vx)
    g['hd']=g.groupby(key).hd.transform(lambda h:pd.Series(np.unwrap(h.fillna(0).values),index=h.index))
    g['dh5']=(g.groupby(key).hd.shift(-5)-g.hd).abs()
    g['ss5']=g.groupby(key).ss.shift(-5)
    m=g[(g.k<=40)&(g.ss>2.5)&(g.ss5>1.5)]
    idx=m.groupby(key).dh5.idxmax()
    c=g.loc[idx.values,key+['k','dh5','ss']].set_index(key)
    c.columns=['cut_k','cut_angle','cut_in']
    c['cut_angle']=np.degrees(c.cut_angle)
    # min speed in the 0.5 s after the cut start, and speed 1 s later
    gi=g.set_index(key)
    tmp=g.merge(c.reset_index()[key+['cut_k']],on=key)
    w=tmp[(tmp.k>=tmp.cut_k)&(tmp.k<=tmp.cut_k+5)].groupby(key).ss.min().rename('cut_min')
    o=tmp[tmp.k==tmp.cut_k+10].set_index(key).ss.rename('cut_out')
    agg=agg.join(c).join(w).join(o)
    return agg.reset_index()
out=[]
for yr in [2023,2024,2025]:
    t0=time.time()
    cols=['game_id','play_id','nfl_id','time','x','y','s','a','o','dir','event']
    g=pd.read_csv(f'{IN}game_tracking_{yr}.csv',usecols=cols)
    gids=g.game_id.unique(); parts=[]
    for chunk in np.array_split(gids, 8):
        parts.append(play_feats(g[g.game_id.isin(chunk)].copy()))
    f=pd.concat(parts); f['season']=yr; out.append(f)
    print(yr, len(g), len(f), round(time.time()-t0), 's', flush=True)
    del g
F=pd.concat(out)
F.to_csv('/kaggle/working/game_play_feats.csv.gz',index=False,compression='gzip')
print(F.describe().T)
