"""Offline numerical controls. No database, settings or network clients."""
import sys, csv, time
from pathlib import Path
out = Path(__file__).resolve().parent
sys.path.insert(0,str(out.parent))
import numpy as np
import torch
from src.plume.inversion import PlumeInverter

torch.set_num_threads(1)
solver=PlumeInverter()
with (out/'fits.csv').open('w',newline='') as stream:
    writer=csv.writer(stream)
    writer.writerow('design,truth_kg_h,generate_class,fit_class,noise,wind_true,wind_fit,estimate,APE,ci_low,ci_high,covered,equals_30pct_band,converged,steps,loss,dx_m,dy_m,oracle_fixed_origin_LS,seconds'.split(','))
    for design,cls,fit,n,noise,u in [
        ('cli','D','D',200,.05,3),('cli','C','D',200,.05,3),
        ('api','D','D',500,.02,3),('api','C','D',500,.02,3),
        ('api_control','C','C',500,.02,3),('wind_bias','D','D',500,.02,4.5),
        ('high_noise','D','D',500,.15,3),('noiseless','D','D',500,0,3)]:
        for q in [10,25,50,75,100,150,250,500,750,1000]:
            x=solver.create_synthetic_observation(q/3600,3,stability_class=cls,n_receptors=n,noise_level=noise)
            args={k:x[k] for k in ['observed_concentrations','receptor_x','receptor_y','receptor_z']}
            t=time.perf_counter()
            r=PlumeInverter(stability_class=fit).invert(**args,wind_speed=u,true_Q_kg_hr=q)
            lo,hi=r.confidence_interval
            # Fixed known origin, fit class and wind. Fit amplitude by least squares.
            from src.plume.gaussian_plume import GaussianPlumeModel
            with torch.no_grad():
                h=GaussianPlumeModel(emission_rate=1/3600,stability_class=fit)(*[
                    torch.as_tensor(x['receptor_'+k]) for k in 'xyz'],u).numpy()
            ls=max(0,h@x['observed_concentrations']/(h@h))
            writer.writerow([design,q,cls,fit,noise,3,u,r.estimated_Q_kg_hr,r.error_pct,lo,hi,int(lo<=q<=hi),
                int(np.allclose([lo,hi],np.array([.7,1.3])*r.estimated_Q_kg_hr,atol=.0001)),int(r.converged),
                r.n_iterations,r.final_loss,r.estimated_source_x,r.estimated_source_y,round(ls,5),round(time.perf_counter()-t,3)])
            stream.flush()
import pandas as pd
a=pd.read_csv(out/'fits.csv')
a['ls_ape']=100*abs(a.oracle_fixed_origin_LS/a.truth_kg_h-1)
print(a.groupby(['design','generate_class']).agg({'APE':['mean','median','max'],'covered':'sum','equals_30pct_band':'sum','converged':'sum','ls_ape':'mean','seconds':'sum'}).round(3).to_string())
