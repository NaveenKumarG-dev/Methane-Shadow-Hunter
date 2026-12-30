"""Reproduce data, sensitivity and robustness checks offline."""
from offline import *
import json,io,contextlib,dataclasses
import importlib.util
os.environ['PROJ_DATA']=str(Path(importlib.util.find_spec('rasterio').origin).parent/'proj_data')
import numpy as np,pandas as pd,rasterio
from src.data.sentinel5p import Sentinel5PClient
from src.data.carbonmapper import CarbonMapperClient
from src.data.infrastructure import InfrastructureDB,Facility
from src.fusion.hotspot_detector import HotspotDetector
from src.fusion.spatial_join import SpatialJoiner
from src.fusion.tasking_simulator import TaskingSimulator
from src.plume.inversion import PlumeInverter
from src.config import config
from generate_demo_industries import _seed_facilities
from unittest.mock import patch,MagicMock
s=Sentinel5PClient()
df=s.load_hotspots_csv()
cm=CarbonMapperClient()
stats=s.get_summary_stats_from_df(df)
stats.update(duplicates=int(df.duplicated(['latitude','longitude']).sum()),labels=df.label.value_counts().to_dict(),
    count_percentiles=df['count'].quantile([0,.25,.5,.75,.85,.95,.99,1]).to_dict(),
    std=df['count'].std(),sum_count=df['count'].sum(),ones=int((df['count']==1).sum()),
    seed_severity_disagrees=int((np.select([df['count']>=50,df['count']>=10],['Severe','Moderate'],'Low')!=df.severity).sum()),
    outside_bbox=int((~(df.longitude.between(68,97.5)&df.latitude.between(6.5,37))).sum()))
record={'csv':stats}
rasters={}
for path in sorted(config.dataset_dir.glob('*.tif')):
    with rasterio.open(path) as src:
        a=src.read(1)
        good=(src.read_masks(1)>0)&np.isfinite(a)
        assert src.crs.to_epsg()==4326
        y,x=rasterio.transform.rowcol(src.transform,df.longitude.values,df.latitude.values)
        ok=(np.array(y)>=0)&(np.array(y)<src.height)&(np.array(x)>=0)&(np.array(x)<src.width)
        vals=a[np.array(y)[ok],np.array(x)[ok]]
        valid=good[np.array(y)[ok],np.array(x)[ok]]
        z=a[good]
        rasters[path.name]=dict(shape=a.shape,bands=src.count,dtype=str(a.dtype),crs=str(src.crs),
            affine=list(src.transform)[:6],bounds=list(src.bounds),nodata=str(src.nodata),units=src.units,descriptions=src.descriptions,
            mask_valid=int((src.read_masks(1)>0).sum()),n_finite=int(np.isfinite(a).sum()),n_valid=int(good.sum()),
            nonzero=int(np.count_nonzero(z)),minimum=float(z.min()),maximum=float(z.max()),mean=float(z.mean()),
            csv_in_bounds=int(sum(ok)),csv_valid=int(sum(valid)),csv_positive=int(sum((vals>0)&valid)))
        if valid.sum()>2 and vals[valid].std()>0:
            rasters[path.name]['pearson_at_csv']=np.corrcoef(vals[valid],df['count'].values[ok][valid])[0,1]
record['rasters']=rasters
inventory={'default_no_db':InfrastructureDB(use_database=False).load_facilities(),
    'explicit_demo_csv':InfrastructureDB(config.dataset_dir/'demo_industries.csv',False).load_facilities()}
record['inventory_sizes']={k:len(v) for k,v in inventory.items()}
table=[]
for t in [0,.1,.5,1,1.5,2,2.5,3,4]:
    d=HotspotDetector(t)
    allrows=d.detect(df)
    c=d.get_tasking_candidates(allrows)
    coords=[(h.latitude,h.longitude) for h in c]
    p=cm.generate_synthetic_plumes(coords)
    row=dict(sigma=t,threshold=df['count'].mean()+t*df['count'].std(),flagged=len(c),
        tasked=len(TaskingSimulator().create_tasking_requests(c,15)),plumes=len(p),
        critical=sum(h.priority==1 for h in allrows),critical_unflagged=sum(h.priority==1 and not h.requires_highres for h in allrows))
    inv=dict(inventory)
    if coords:
        demo=_seed_facilities([(lat,lon,'gee') for lat,lon in coords[:15]],55,np.random.RandomState(42),['A','B','C'])
        inv['anchored']=[Facility(**{('facility_type' if k=='type' else k):v for k,v in f.items()}) for f in demo]
    for k,fac in inv.items():
        for rad in [0.5,1,2,5,10]:
            j=SpatialJoiner(rad)
            attrs=j.join(p,fac)
            table.append(dict(**row,facilities=k,radius_km=rad,**j.metrics(attrs)))
pd.DataFrame(table).to_csv(out/'thresholds.csv',index=False)
record['sigma_2']=[r for r in table if r['sigma']==2 and r['radius_km']==5]
record['invalid']={}
def check(name,fn):
    try: record['invalid'][name]=fn()
    except Exception as e: record['invalid'][name]=type(e).__name__+': '+str(e)[:90]
check('constant_counts',lambda:HotspotDetector().summary(HotspotDetector().detect(df.assign(count=1))))
check('missing_count',lambda:len(HotspotDetector().detect(df.assign(count=np.nan))))
check('empty',lambda:HotspotDetector().detect(pd.DataFrame()))
check('zero_coords_stac',lambda:dataclasses.asdict(cm._parse_stac_features([{'properties':{'cm:plume_latitude':0,'cm:plume_longitude':75}}])[0]))
check('polygon_square',lambda:dataclasses.asdict(cm._parse_stac_features([{'geometry':{'type':'Polygon','coordinates':[[[70,20],[71,20],[71,21],[70,21],[70,20]]]}}])[0]))
check('null_geometry',lambda:cm._parse_stac_features([{'geometry':None}]))
obs=PlumeInverter().create_synthetic_observation()
args={k:obs[k] for k in ['observed_concentrations','receptor_x','receptor_y','receptor_z']}
check('short_fit',lambda:PlumeInverter(max_iterations=10).invert(**args).converged)
for case,bad in [('zero',np.zeros(200)),('one_nan',np.r_[np.nan,obs['observed_concentrations'][1:]])]:
    args['observed_concentrations']=bad
    check(case,lambda:str(PlumeInverter(max_iterations=3001).invert(**args)))
# Verify transformation with fixed synthetic Earth Engine responses, not a remote call.
band='CH4_column_volume_mixing_ratio_dry_air'
features=[{'geometry':{'coordinates':[72,21]},'properties':{band:1800+z*10}} for z in [1.6,1.8,2.1,2.6,3.1,4.1,8]]
with patch('src.data.sentinel5p.ee',MagicMock()),patch.object(s,'initialize_gee'),patch.object(s,'_gee_getinfo_with_retry',side_effect=[12,{band+'_mean':1800,band+'_stdDev':10},{'features':features}]):
    frame=s.fetch_hotspots_gee(config.aoi_bbox)
    record['mock_s5p']={'rows':frame[['ch4_val','count','severity']].to_dict('records'),'post_filter':HotspotDetector().summary(HotspotDetector().detect(frame))}
reports=[p.read_text(encoding='utf8') for p in (root/'reports').glob('*.md')]
record['reports']={'n':len(reports),**{key:sum(key in text for text in reports) for key in ['+ synthetic','+ carbonmapper','SYN-','2024-06-15','Detailed LLM','Facility Owner Intelligence','GWP-20']}}
(out/'observations.json').write_text(json.dumps(record,indent=2,default=lambda x:x.item(),allow_nan=False),encoding='utf8')
print((out/'observations.json').read_text())
