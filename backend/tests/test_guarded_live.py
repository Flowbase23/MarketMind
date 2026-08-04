import json
import pytest
from backend.broker import AlpacaBroker, AlpacaBrokerError
from backend.risk import HardRiskGate

class Response:
    def __init__(self, data): self.data=data
    def read(self): return json.dumps(self.data).encode()

def opener(request, timeout):
    opener.requests.append(request)
    return Response({'id':'safe-id','symbol':'AAPL','side':'buy','qty':'1','status':'accepted','submitted_at':'2025-01-01T12:00:00Z'})
opener.requests=[]

def make(**kwargs):
    return AlpacaBroker('KEY','SECRET', risk=HardRiskGate(), opener=opener, **kwargs)

def test_default_paper_and_endpoint():
    b=make(); assert b.mode=='paper' and b.endpoint==AlpacaBroker.PAPER_ENDPOINT

def test_live_requires_exact_confirmation():
    with pytest.raises(AlpacaBrokerError): make(mode='live')
    with pytest.raises(AlpacaBrokerError): make(mode='live', confirmation='I_UNDERSTAND_LIVE_TRADING ')

def test_live_endpoint_only_after_confirmation():
    b=make(mode='live', confirmation=AlpacaBroker.LIVE_CONFIRMATION)
    assert b.is_live and b.endpoint==AlpacaBroker.LIVE_ENDPOINT
    opener.requests.clear(); b.submit('AAPL','BUY',1,100,'test')
    assert opener.requests[-1].full_url.startswith(AlpacaBroker.LIVE_ENDPOINT)

def test_risk_rejection_precedes_broker_call():
    opener.requests.clear(); b=make(); o=b.submit('AAPL','BUY',200,100,'too big')
    assert o.status=='REJECTED' and not opener.requests and b.audit_log[-1]['validation']['ok'] is False

def test_kill_switch_blocks_order():
    opener.requests.clear(); b=make(); b.emergency_shutdown()
    with pytest.raises(AlpacaBrokerError): b.submit('AAPL','BUY',1,100,'test')
    assert not opener.requests

def test_audit_redacts_secrets():
    b=make(); b.submit('AAPL','BUY',1,100,'normal')
    text=json.dumps(b.audit_log)
    assert 'KEY' not in text and 'SECRET' not in text and 'APCA' not in text
    assert b.audit_log[0]['mode']=='PAPER' and 'order_intent' in b.audit_log[0] and 'broker_response' in b.audit_log[0]
