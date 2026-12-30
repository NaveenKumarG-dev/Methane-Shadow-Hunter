"""Run actual Django worker synchronously in a disposable in-memory database."""
from offline import *
import django,io,contextlib,re,random,json
from unittest.mock import patch
import server.settings as settings
settings.DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':':memory:'}}
django.setup()
from django.core.management import call_command
from django.db import connection
assert connection.vendor=='sqlite' and connection.settings_dict['NAME']==':memory:'
from api import views as v, sms_alerts
from api.models import Facility, PipelineRun, MethaneHotspot, PlumeObservation, AttributedEmission, InversionResult
from django.db.models import F
from rest_framework.test import APIRequestFactory
from rest_framework.authentication import TokenAuthentication
from rest_framework.pagination import PageNumberPagination
from src.data.sentinel5p import Sentinel5PClient
from src.data.carbonmapper import CarbonMapperClient
from src.data.infrastructure import InfrastructureDB
from src.fusion.hotspot_detector import HotspotDetector
from src.plume.inversion import PlumeInverter
from src.plume.wind import WindField
from src.config import config
from src.agent.reporting_agent import ComplianceAuditAgent
from src.agent.gemini_service import GeminiSearchService
import torch
torch.set_num_threads(1)
random.seed(870)
log=io.StringIO()
record={}
with contextlib.redirect_stdout(log):
    call_command('check',deploy=True)
    call_command('makemigrations','api',dry_run=True,interactive=False)
    record['migration_plan']=log.getvalue()
    call_command('test','api',interactive=False,verbosity=1)
    call_command('migrate',interactive=False,verbosity=0)
    call_command('seed_data')
    frame=Sentinel5PClient().load_hotspots_csv()
    record['after_seed']=MethaneHotspot.objects.count()
    det=HotspotDetector()
    candidates=det.get_tasking_candidates(det.detect(frame))
    cm=CarbonMapperClient()
    p=cm.generate_synthetic_plumes([(h.latitude,h.longitude) for h in candidates])
    # Ensure some matches for downstream branch coverage. No real facilities.
    for i,pl in enumerate(p[:3]):
        Facility.objects.create(facility_id=f'FIX-{i}',name=f'Fixture {i}',type='well',
            operator='Fixture',latitude=pl.latitude,longitude=pl.longitude)
    actual=[]
    original=PlumeInverter.invert
    def capture(*a,**k):
        result=original(*a,**k)
        actual.append([result.true_Q_kg_hr,result.estimated_Q_kg_hr,result.error_pct,result.converged])
        return result
    record['runs']=[]
    with patch.object(sms_alerts,'_send_sms',return_value=True) as sms, \
        patch.object(PlumeInverter,'invert',capture), \
        patch.object(Sentinel5PClient,'fetch_hotspots_gee',return_value=frame), \
        patch.object(CarbonMapperClient,'search_plumes',return_value=[]), \
        patch.object(WindField,'get_wind',return_value=WindField().get_wind(20,80)), \
        patch.object(ComplianceAuditAgent,'_init_llm',return_value=False) as llm, \
        patch.object(GeminiSearchService,'search_facility_owner',return_value=None) as owner, \
        patch.object(GeminiSearchService,'search_industry_compliance',return_value=None):
        for mode in ['live','demo','demo']:
            run=PipelineRun.objects.create(mode=mode,status='running',use_llm=True)
            actual.clear()
            sms.reset_mock()
            console=io.StringIO()
            with contextlib.redirect_stdout(console):
                v._run_pipeline_background(run.pk,mode,True)
            run.refresh_from_db()
            s=re.sub(r'\x1b\[[0-9;]*m','',console.getvalue())
            record['runs'].append(dict(mode=mode,status=run.status,error=bool(run.error_message),
                counts=[run.detected_hotspots_count,run.plumes_count,run.attributions_count,run.reports_count],
                linked=[getattr(run,x).count() for x in ['detected_hotspots','plumes','attributions','reports','inversions','tasking_requests']],
                synthetic_id_flag_false=run.plumes.filter(plume_id__startswith='SYN-',is_synthetic=False).count(),
                foreign_run_plume=run.attributions.exclude(plume__pipeline_run=run).count(),
                sms_attempts_stub=sms.call_count,actual=list(actual),
                displayed=[line.strip() for line in s.splitlines() if any(m in line for m in ['Estimated  :','Error      :','Mean inversion error'])]))
        record['reports_after_all']=list(PipelineRun.objects.order_by('id').values_list('id','reports_count'))
        record['reports_still_linked']=[z.reports.count() for z in PipelineRun.objects.order_by('id')]
        record['raw_after_runs']=MethaneHotspot.objects.count()
        record['attribution_rate_sum']=round(sum(AttributedEmission.objects.values_list('emission_rate_kg_hr',flat=True)),2)
        record['inversions']=InversionResult.objects.count()
        record['token_scheme']=TokenAuthentication.keyword
        record['page_size_param']=PageNumberPagination.page_size_query_param
        record['page_size']=PageNumberPagination.page_size
        record['trend']=v.DashboardTrendView().get(None).data
        record['fallback_points']=v.heatmap_fallback(APIRequestFactory().get('/')).data['stats']['count']
        # Exercise the CLI orchestrator with output captured in memory.
        import src.pipeline as cli
        llm.reset_mock()
        owner.reset_mock()
        with patch.object(Path,'write_text',return_value=0) as saves,patch.object(Path,'mkdir'):
            results=cli.MethaneHunterPipeline(use_demo=True,use_llm=False).run()
            record['cli_no_llm']=dict(llm_init_calls=llm.call_count,owner_calls=owner.call_count,
                report_write_calls=saves.call_count,metrics=results['attribution_metrics'],
                solver_errors=[r.error_pct for r in results['inversion_results']])
        record['notebook_missing']=[x for x in ['featherless_model','featherless_base_url','featherless_api_key'] if not hasattr(config,x)]
record['checks']=log.getvalue().split('===')[0][:400]
(out/'worker.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record,indent=2))
