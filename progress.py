from pathlib import Path
from time import sleep,strftime
import re, sys
from experiment import runs
def display():
    done=total=0
    lines=[]
    for key in runs:
        folder=Path('logs')/key
        def read(file):
            p=folder/file
            if not p.exists():return ''
            with p.open('rb') as f:
                f.seek(max(0,p.stat().st_size-32000))
                return f.read().decode(errors='ignore')
        train=read('train.log')
        evaluation=read('evaluation.log')
        n=500 if key=='max_iters_500' else 1001
        its=re.findall(r'Learning iteration (\d+)/',train)
        k=int(its[-1])+1 if its else 0
        if key=="box_target_strong" and not k and (folder/"run.json").exists() and "model_950.pt" in (folder/"run.json").read_text():k=951
        eps=len(re.findall('Эпизод [0-9]+/10',evaluation))
        speed=re.findall(r'Iteration time: ([0-9.]+)s',train)
        state='в очереди'
        if train:state='подготовка'
        if k:state=f'{speed[-1]} с/шаг' if speed else 'обучение'
        if evaluation:state=f'проверка {eps}/10'
        if 'Итого:' in evaluation:state='проверено'
        if 'Traceback' in evaluation+train:state='ОШИБКА'
        done+=k+eps
        total+=n+10
        lines.append(f'{key:<20} {k:4}/{n:<4}   {100*(k+eps)/(n+10):5.1f}%   {state}')
    ratio=done/total
    print('\033[2J\033[H'+'PANDA  /  ПРАКТИКА 2                       '+strftime('%H:%M:%S'))
    print(f'\nВсего выполнено   {100*ratio:.2f}%    {done} / {total}\n')
    print('█'*int(50*ratio)+'░'*(50-int(50*ratio))+'\n')
    print('\n'.join(lines))
    print('\nУчтены 4504 итерации обучения и 50 эпизодов проверки.')
    print('Отчёт и сдача в процент не входят. Обновление каждые 3 с.')
    log=Path('../work/p2/series.log')
    if log.exists() and 'Traceback' in log.read_text():print(log.read_text()[-350:])
    print('Ctrl+C закрывает только монитор.',flush=True)
    return done==total
try:
    while not display() and '--once' not in sys.argv:sleep(3)
except KeyboardInterrupt:pass
