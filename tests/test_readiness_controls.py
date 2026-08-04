from backend.auth import Auth
from backend.audit import MemoryAuditRepository
from backend.config import readiness
from backend.observability import Metrics
from backend.reconciliation import reconcile

def test_rbac_and_fail_closed():
 a=Auth('{"r":"read-only","o":"operator","x":"admin"}')
 assert a.require('Bearer r',{'read-only'}).role=='read-only'
 try: a.require('Bearer r',{'operator'}); assert False
 except Exception as e: assert getattr(e,'status_code',None)==403
 assert Auth('{}').tokens=={}
def test_redaction_and_metrics():
 r=MemoryAuditRepository(); r.append({'actor':'a','api_key':'secret','order_intent':{'symbol':'AAPL'}})
 assert r.list()[0]['api_key']=='[REDACTED]'
 m=Metrics(); m.inc('orders'); m.inc('risk_rejections'); m.shutdown=True; assert m.snapshot()['orders']==1 and m.snapshot()['shutdown']
def test_reconciliation_reports_only():
 x=reconcile({'AAPL':1},{'local':{}},{'AAPL':2,'MSFT':1},{'remote':{}})
 assert {m.kind for m in x}=={'position','order_missing_remote','order_missing_local'}
def test_readiness_fails_live(monkeypatch):
 monkeypatch.setenv('ALPACA_TRADING_MODE','live'); assert not readiness()['ready']
