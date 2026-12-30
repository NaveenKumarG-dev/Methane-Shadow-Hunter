"""Shared isolation for the local audit. Start in a fresh interpreter."""
import os,sys,socket
from pathlib import Path
out=Path(__file__).resolve().parent
root=out.parent
sys.path[:0]=[str(root/'server'),str(root)]
def blocked(*args,**kwargs):
    raise RuntimeError('network disabled for audit')
socket.socket.connect=socket.socket.connect_ex=socket.create_connection=socket.getaddrinfo=blocked
import dotenv
dotenv.load_dotenv=lambda *a,**k:False
for key in list(os.environ):
    if key.startswith(('DJANGO_', 'DRF_', 'GEE_', 'TWILIO_', 'DB_', 'AOI_', 'CARBONMAPPER_', 'OLLAMA_', 'GEMINI_', 'LLM_', 'HOTSPOT_', 'SPATIAL_JOIN_', 'USE_DEMO_', 'CORS_')):
        del os.environ[key]
os.environ.update(DJANGO_SETTINGS_MODULE='server.settings', DJANGO_SECRET_KEY=os.urandom(48).hex(), PROJ_NETWORK='OFF')
