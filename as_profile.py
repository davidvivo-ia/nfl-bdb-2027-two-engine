# NFL Big Data Bowl 2027 - in-game acceleration-speed (A-S) and braking-speed profiles per player, from 10 Hz tracking
import pandas as pd, numpy as np, glob, os, time
IN='/kaggle/input/nfl-big-data-bowl-2027/'
if not os.path.exists(IN):
    IN=glob.glob('/kaggle/input/**/game_tracking_2023.csv',recursive=True)[0].rsplit('/',1)[0]+'/'
out=[]
for yr in [2023,2024,2025]:
    t0=time.time()
    g=pd.read_csv(f'{IN}game_tracking_{yr}.csv',usecols=['game_id','play_id','nfl_id','time','s'])
    g=g.sort_values(['game_id','play_id','nfl_id','time'])
    key=['game_id','play_id','nfl_id']
    g['ss']=g.groupby(key).s.transform(lambda v:v.rolling(3,center=True,min_periods=1).mean())
    g['acc']=g.groupby(key).ss.diff()*10
    g=g[g.acc.notna()&(g.acc.abs()<12)&(g.ss>=0.5)]
    g['b']=(g.ss*2).round()/2
    g['half']=(g.game_id%2).astype(int)
    pos=g[g.acc>0]; neg=g[g.acc<0].assign(acc=lambda d:-d.acc)
    for sign,d in [('acc',pos),('dec',neg)]:
        for h in [0,1,2]:
            dd=d if h==2 else d[d.half==h]
            q=dd.groupby(['nfl_id','b']).acc.quantile([.90,.95,.98]).unstack()
            q.columns=['q90','q95','q98']; q['n']=dd.groupby(['nfl_id','b']).size()
            q=q.reset_index(); q['kind']=sign; q['half']=h; q['season']=yr; out.append(q)
    print(yr,len(g),round(time.time()-t0),'s',flush=True)
    del g,pos,neg
F=pd.concat(out); F.to_csv('/kaggle/working/as_profiles.csv.gz',index=False,compression='gzip'); print(F.shape)
