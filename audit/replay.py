"""Clean-default demo and notebook replay with DB and external providers disconnected."""
from offline import *
import contextlib,io,json,runpy
from unittest.mock import patch
import pandas as pd,numpy as np
from src.data.infrastructure import InfrastructureDB
from src.agent.reporting_agent import ComplianceAuditAgent
from src.agent.gemini_service import GeminiSearchService
from src.config import config
import src.pipeline as cli
import torch
torch.set_num_threads(1)
info={}
with contextlib.redirect_stdout(io.StringIO()),patch.object(InfrastructureDB,'_load_from_database',return_value=[]), \
    patch.object(ComplianceAuditAgent,'_init_llm',return_value=False),patch.object(GeminiSearchService,'_init_llm',return_value=False), \
    patch.object(Path,'write_text',return_value=0),patch.object(Path,'mkdir'):
    for sigma in [.1,2]:
        config.hotspot_threshold_sigma=sigma
        result=cli.MethaneHunterPipeline(use_demo=True,use_llm=False).run()
        info[str(sigma)]=dict(above=result['detection_summary']['above_threshold'],tasks=result['tasking_summary']['total_requests'],
           attributed=result['attribution_metrics'],reports=len(result['reports']),inversion_errors=[r.error_pct for r in result['inversion_results']])
    ns={'display':lambda *a:None}
    for i,cell in enumerate(json.loads((root/'demo_pipeline.ipynb').read_text(encoding='utf8'))['cells'],1):
        if cell['cell_type']!='code': continue
        try:exec(''.join(cell['source']),ns)
        except Exception as e:
            info['notebook_failure']=[i,type(e).__name__,str(e)]
            break
    with patch.object(sys,'argv',['generate_demo_industries.py','--offline']),patch.object(pd.DataFrame,'to_csv',autospec=True) as save:
        runpy.run_path(str(root/'generate_demo_industries.py'),run_name='__main__')
        generated=save.call_args.args[0]
        info['generator_rows']=len(generated)
        info['same_as_bundled']=generated.equals(pd.read_csv(config.dataset_dir/'demo_industries.csv'))
        info['generator_matches']=len(cli.SpatialJoiner().join(ns['plumes'],[__import__('src.data.infrastructure',fromlist=['Facility']).Facility(**f) for f in generated.rename(columns={'type':'facility_type'}).to_dict('records')]))
    with patch.object(sys,'argv',['test_carbonmapper.py']):
        try:runpy.run_path(str(root/'test_carbonmapper.py'),run_name='__main__')
        except SystemExit as e:info['smoke_no_credentials_exit']=e.code
print(json.dumps(info,indent=2))
(out/'replay.json').write_text(json.dumps(info,indent=2))
