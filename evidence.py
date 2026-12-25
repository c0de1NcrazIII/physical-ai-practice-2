"""Validate logs and export compact evidence without binary checkpoints."""
from experiment import runs
from pathlib import Path
import csv, json, re, statistics
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
dest=Path('evidence')
dest.mkdir(exist_ok=True)
out=[]
for name in runs:
    d=Path('logs')/name
    if not (d/'evaluation.log').exists():continue
    s=(d/'evaluation.log').read_text()
    if 'Итого:' not in s:continue
    episodes=re.findall(r'Эпизод (\d+)/10: reward = ([-.\d]+), захват: (.), успех: (.) .*?до цели = ([.\d]+)',s)
    assert len(episodes)==10
    assert all((float(e[4])<.05)==(e[3]=='✔') or float(e[4])==.05 for e in episodes)
    ev=EventAccumulator(str(d)).Reload()
    points=ev.Scalars('Training/mean_reward')
    cfg=json.loads((d/'run.json').read_text())
    if cfg.get('resume'):
        prior=Path(cfg['resume']).parent
        if prior.exists():
            prefix=EventAccumulator(str(prior)).Reload().Scalars('Training/mean_reward')
            points=[x for x in prefix if x.step<points[0].step]+points
    assert points[-1].step+1==cfg['max_iters']
    (dest/(name+'.json')).write_text(json.dumps(cfg,indent=2)+'\n')
    with (dest/(name+'_reward.csv')).open('w') as f:
        w=csv.writer(f)
        w.writerow(['iteration_index','mean_reward'])
        w.writerows((p.step,p.value) for p in points)
    with (dest/(name+'_episodes.csv')).open('w') as f:
        w=csv.writer(f)
        w.writerow(['episode','seed','return','grasp','success','distance_m'])
        w.writerows((i,int(i)+41,r,int(g=='✔'),int(k=='✔'),a) for i,r,g,k,a in episodes)
    err=[float(ep[-1]) for ep in episodes]
    out.append((name,round(points[-1].value,2),sum(e[3]=='✔' for e in episodes),sum(e[2]=='✔' for e in episodes),round(statistics.mean(err),4),min(err), max(err),round(statistics.mean(p.value for p in points[-50:]),2)))
for row in out:print(*row)
with (dest/'summary.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['run','last_mean_reward','successes','grasps','mean_dist_m','best_dist_m','worst_dist_m','last_50_mean_reward'])
    w.writerows(out)
