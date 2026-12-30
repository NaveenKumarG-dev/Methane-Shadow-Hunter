"""Paired alternate random layouts, keeping project equations and solver defaults."""
import sys,csv
from pathlib import Path
out=Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import numpy as np, torch
from src.plume.gaussian_plume import GaussianPlumeModel
from src.plume.inversion import PlumeInverter
torch.set_num_threads(1)
with (out/'replicates.csv').open('w',newline='') as fp:
    w=csv.writer(fp)
    w.writerow('seed,generate,fit,estimated,ape,covered,converged,origin_error_m,ls_ape'.split(','))
    for seed in range(1100,1130):
        rng=np.random.RandomState(seed)
        x=rng.uniform(100,3000,500)
        y=rng.uniform(-1000,1000,500)
        z=np.zeros_like(x)
        noise=rng.normal(size=len(x))
        def predict(cls,q):
            with torch.no_grad():
                return GaussianPlumeModel(emission_rate=q/3600,stability_class=cls)(*map(torch.as_tensor,[x,y,z]),3).numpy()
        for gen,fit in [('C','D'),('C','C'),('D','D')]:
            c=predict(gen,100)
            a=np.maximum(0,c+noise*.02*c.max())
            h=predict(fit,1)
            r=PlumeInverter(stability_class=fit).invert(a,x,y,z,wind_speed=3,true_Q_kg_hr=100)
            low,high=r.confidence_interval
            w.writerow([seed,gen,fit,r.estimated_Q_kg_hr,r.error_pct,int(low<=100<=high),int(r.converged),
                round(np.hypot(r.estimated_source_x,r.estimated_source_y),3),round(abs(100-h@a/(h@h)),3)])
            fp.flush()
import pandas as pd
a=pd.read_csv(out/'replicates.csv')
for pair,g in a.groupby(['generate','fit']):
    print(pair,g.ape.describe(),g.covered.sum(),g.ls_ape.mean(),g.converged.sum())
g=a.pivot(index='seed',columns=['generate','fit'],values='ape')
delta=(g['C','D']-g['C','C']).values
print('paired mean delta in percentage points, 95% percentile bootstrap',delta.mean(),
      np.quantile(np.random.default_rng(72).choice(delta,(10000,len(delta))).mean(axis=1),[.025,.975]))
