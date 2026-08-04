from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from .market import SeededMarketData
from .strategy import TrendFollowingStrategy
from .risk import HardRiskGate
from .broker import PaperBroker
from .auth import Auth
from .audit import SQLiteAuditRepository
from .observability import Metrics, event
from .config import readiness
app=FastAPI(title='MarketMind',version='0.2.0'); app.add_middleware(CORSMiddleware,allow_origins=[])
market=SeededMarketData(); strategy=TrendFollowingStrategy(); risk=HardRiskGate(); broker=PaperBroker(risk); auth=Auth(); audit=SQLiteAuditRepository(); metrics=Metrics()
def require(authorization, roles): return auth.require(authorization, roles)
@app.get('/api/health')
def health(): return {'status':'ok',**readiness(), 'metrics':metrics.snapshot()}
@app.get('/api/readiness')
def ready():
 r=readiness(); return r if r['ready'] else ({**r,'status':'not_ready'})
@app.get('/api/metrics')
def metric_view(authorization: str|None=Header(default=None)): require(authorization,{'read-only','operator','admin'}); return metrics.snapshot()
@app.get('/api/market')
def market_view(authorization: str|None=Header(default=None)):
 require(authorization,{'read-only','operator','admin'}); return [{'symbol':s,'signal':(x:=strategy.evaluate(s,market.candles(s))).__dict__} for s in market.symbols]
@app.get('/api/portfolio')
def portfolio(authorization: str|None=Header(default=None)):
 require(authorization,{'read-only','operator','admin'}); return {'mode':'PAPER','cash':broker.cash,'positions':[p.__dict__ for p in broker.positions.values() if p.quantity],'orders':[o.__dict__ for o in broker.orders]}
@app.post('/api/orders')
def order(payload:dict, authorization: str|None=Header(default=None)):
 a=require(authorization,{'operator','admin'}); symbol=payload.get('symbol','AAPL'); sig=strategy.evaluate(symbol,market.candles(symbol)); qty=int(payload.get('quantity',1)); side=payload.get('side',sig.action); price=sig.indicators['price']; reason=payload.get('reason',sig.reason)
 ok,msg=risk.validate(symbol,side,qty,price); audit.append({'type':'order','order_intent':{'symbol':symbol,'side':side,'quantity':qty,'price':price,'reason':reason},'validation':{'ok':ok,'message':msg},'mode':'PAPER','actor':a.name,'broker_result':None if not ok else 'paper-filled','broker_error':None})
 if not ok: metrics.inc('risk_rejections')
 else: metrics.inc('orders')
 event('order',actor=a.name,mode='PAPER',accepted=ok)
 return {'mode':'PAPER','order':broker.submit(symbol,side,qty,price,reason).__dict__}
@app.post('/api/emergency-shutdown')
def emergency_shutdown(authorization: str|None=Header(default=None)):
 a=require(authorization,{'admin'}); metrics.shutdown=True; broker.emergency_shutdown() if hasattr(broker,'emergency_shutdown') else None; audit.append({'type':'shutdown','actor':a.name,'mode':'PAPER'}); return {'status':'shutdown','mode':'PAPER'}
@app.get('/api/audit')
def audit_view(authorization: str|None=Header(default=None)): require(authorization,{'admin'}); return audit.list()
@app.get('/')
def index(): return FileResponse('frontend/index.html')
