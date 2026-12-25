"""Plot non-overlapping 10-iteration averages on two labeled scales."""
from pathlib import Path
import csv, statistics
root=Path('evidence')
rows=list(csv.DictReader((root/'summary.csv').open()))
colors=['#1645a6','#9b5610','#057869','#783aa2','#bd2849']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="610" viewBox="0 0 960 610" font-family="Arial,sans-serif" fill="#162843"><rect width="960" height="610" fill="#fff"/>']
def label(x,y,s,size=14,color='#162843'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{s}</text>')
label(68,36,'PandaPickCube  /  Средняя награда за эпизод',22)
label(68,61,'Средние по блокам из 10 итераций. Нижняя панель имеет отдельную шкалу.')
groups=[]
for r,c in zip(rows,colors):
    key=r['run']
    data=list(csv.DictReader((root/(key+'_reward.csv')).open()))
    vals=[(int(g[-1]['iteration_index']),statistics.mean(float(t['mean_reward']) for t in g)) for i in range(0,len(data),10) if (g:=data[i:i+10])]
    groups.append((key,c,vals))
for panel,top,h,step in [(0,120,230,200),(1,439,122,1250)]:
    curves=[g for g in groups if (g[0]=='qpos_strong')==bool(panel)]
    maximum=step*max(4,1+int(max(v for _,_,vals in curves for _,v in vals)/step))
    for tick in range(0,maximum+1,step):
        y=top+h-h*tick/maximum
        svg.append(f'<path d="M68 {y}h840" stroke="#dce4ed"/>')
        label(14,y+4,tick,13)
    for i in range(0,1001,200):label(60+.84*i,top+h+20,i,13)
    for j,(key,c,vals) in enumerate(curves):
        label(68+210*j,top-17,key,16,c)
        pts=' '.join(f'{68+.84*i:.1f},{top+h-h*v/maximum:.1f}' for i,v in vals)
        svg.append(f'<polyline points="{pts}" stroke="{c}" stroke-width="2.4" fill="none"/>')
label(765,601,'Индекс итерации',13)
(root/'curves.svg').write_text('\n'.join(svg+['</svg>']))
