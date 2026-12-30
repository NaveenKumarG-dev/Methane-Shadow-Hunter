"""Secondary calculations and regression checks for audit deliverables."""
from offline import *
import numpy as np,pandas as pd,json,re
from scipy.ndimage import label
from src.data.infrastructure import InfrastructureDB
from src.data.carbonmapper import CarbonMapperClient
from src.plume.gaussian_plume import GaussianPlumeModel
from src.plume.wind import WindField
import torch
import importlib.util
os.environ['PROJ_DATA']=str(Path(importlib.util.find_spec('rasterio').origin).parent/'proj_data')
import rasterio
results={}
with rasterio.open(root/'models/dataset/India_Methane_Map.tif') as s, rasterio.open(root/'models/dataset/India_Methane_Hotspot_Map.tif') as mask:
    z=s.read(1)
    a=mask.read(1)
    results['grid']={'same_grid':s.transform==mask.transform and s.crs==mask.crs and s.shape==mask.shape,
        'nan':int(np.isnan(z).sum()),'positive_without_finite_value':int(((a>0)&~np.isfinite(z)).sum()),
        'components_4_8':[int(label(a,np.array([[0,1,0],[1,1,1],[0,1,0]]))[1]),int(label(a,np.ones((3,3)))[1])],
        'min_positive_mask_ch4':float(np.nanmin(z[a>0])),'max_outside_positive_mask_ch4':float(np.nanmax(z[a==0]))}
    df=pd.read_csv(root/'models/dataset/India_Methane_Hotspots.csv')
    lon,lat=np.array([json.loads(v)['coordinates'] for v in df['.geo']]).T
    y,x=rasterio.transform.rowcol(s.transform,lon,lat)
    results['grid']['unique_csv_cells']=len(set(zip(y,x)))
    results['grid']['positive_among_top_5']=int(a[y,x][df['count'].nlargest(5).index].sum())
    results['grid']['top5_counts']=df['count'].nlargest(5).tolist()
    results['grid']['top5_lat_lon']=np.stack([lat,lon],axis=1)[df['count'].nlargest(5).index].round(3).tolist()
    results['grid']['top5_count_fraction']=float(df['count'].nlargest(5).sum()/df['count'].sum())
    trimmed=df['count'].drop(df['count'].idxmax())
    results['leave_max_out_flags_2sigma']=int((trimmed>trimmed.mean()+2*trimmed.std()).sum())
q=GaussianPlumeModel(.01)
r=torch.tensor([1000.,1000.,1000.,-1000.],dtype=torch.float64)
y=torch.tensor([-50.,0.,50.,0.],dtype=torch.float64)
z=torch.zeros_like(y)
c=q(r,y,z,3)
expected=.01/(np.pi*3*80*60)*np.exp(-25/(2*60**2))
assert np.isclose(c[1].item(),expected,atol=1e-17) and c[0]==c[2] and c[3]==0
assert torch.allclose(c,2*q(r,y,z,6),atol=1e-17)
results['forward_test']={'centre_1km':c[1].item(),'reflection_symmetry':True,'inverse_wind':True,'far_upwind_zero':True}
results['distance_1deg_at_equator']=InfrastructureDB._haversine(0,0,0,1)
assert np.isclose(results['distance_1deg_at_equator'],111.195,atol=.001)
a=pd.read_csv(out/'replicates.csv')
records=[]
for pair,g in a.groupby(['generate','fit']):
    records.append(dict(classes=''.join(pair),mean_ape=g.ape.mean(),sd=g.ape.std(),median_ape=g.ape.median(),max_ape=g.ape.max(),mean_signed_error=(g.estimated-100).mean(),median_origin_error=g.origin_error_m.median(),covered=int(g.covered.sum()),mean_fixed_ls_ape=g.ls_ape.mean(),converged=int(g.converged.sum())))
results['replicates']=records
g=a.pivot(index='seed',columns=['generate','fit'],values='ape')
d=(g['C','D']-g['C','C']).values
results['paired_delta_and_ci']=[d.mean(),*np.quantile(np.random.default_rng(72).choice(d,(10000,len(d))).mean(axis=1),[.025,.975])]
b=pd.read_csv(out/'fits.csv')
assert len(a)==90 and len(b)==80 and b.equals_30pct_band.sum()==80
results['sweep']=b.groupby(['design','generate_class']).agg({'APE':['mean','median','max'],'covered':'sum','equals_30pct_band':'sum','converged':'sum'}).round(3).to_string()
worker=json.loads((out/'worker.json').read_text())
results['actual_mean_ape_worker']=np.mean([z[2] for z in worker['runs'][0]['actual']])
assert all(x['status']=='completed' and x['linked'][4]==0 for x in worker['runs'])
results['distinct_report_plume_ids']=len(set(re.search(r'\| Plume ID \| (.*?) \|',f.read_text(encoding='utf8')).group(1) for f in (root/'reports').glob('*.md')))
(out/'checks.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
