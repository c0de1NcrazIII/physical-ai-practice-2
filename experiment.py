"""Sequential runs, each with a fresh PPO model and shared evaluation seeds."""
import csv, json, re, shutil, subprocess, sys
from pathlib import Path

runs = dict(baseline=[], max_iters_500=['--max_iters','500'],
            box_target_strong=["--box_target","40"],
            qpos_strong=['--robot_target_qpos','30'],
            learning_rate_3e4=['--learning_rate','0.0003'])

def execute(args, path):
    print(' '.join(args),flush=True)
    with path.open('x') as out:
        subprocess.run([sys.executable,'-u',*args], stdout=out, stderr=subprocess.STDOUT,check=True)

def run(name):
    folder=Path('logs')/name
    folder.mkdir(exist_ok=True, parents=True)
    command=['train.py','--exp_name',name,'--device','cpu',*runs[name]]
    if not (folder/'train.log').exists():
        if shutil.disk_usage('.').free<3*10**9:
            raise RuntimeError('Мало свободного места')
        execute(command,folder/'train.log')
    from tensorboard.backend.event_processing.event_accumulator import EventAccumulator
    events=EventAccumulator(str(folder)).Reload()
    metric=events.Scalars("Training/mean_reward")[-1]
    last=499 if name=='max_iters_500' else 1000
    ckpt=folder/f'model_{last}.pt'
    if not ckpt.exists() or metric.step!=last:
        raise RuntimeError(f'Incomplete run {name}')
    report=folder/'evaluation.log'
    if not report.exists():
        execute(['inference.py','--device','cpu','--headless','--episodes','10','--checkpoint',str(ckpt)],report)
    text=report.read_text()
    g,k=map(int,re.search(r'захватов (\d+)/10, success rate = (\d+)/10',text).groups())
    resume=json.loads((folder/'run.json').read_text()).get("resume")
    if resume:
        command.extend(["--resume", resume])
    return [name,' '.join(command),metric.value,k,g]

if __name__=='__main__':
    rows=[]
    for name in runs:
        row=run(name)
        rows.append(row)
        with open('results.csv','w') as f:
            w=csv.writer(f)
            w.writerow(['run','command','mean_reward','SR k/10','grasps/10','delta_reward','delta_SR_pp'])
            for r in rows:
                w.writerow(r+[r[2]-rows[0][2],10*(r[3]-rows[0][3])])
