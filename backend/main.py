from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from .market import SeededMarketData
from .strategy import TrendFollowingStrategy
from .risk import HardRiskGate
from .broker import PaperBroker
app=FastAPI(title='QuantPilot AI MVP',version='0.1.0'); app.add_middleware(CORSMiddleware,allow_origins=['*'])
market=SeededMarketData(); strategy=TrendFollowingStrategy(); risk=HardRiskGate(); broker=PaperBroker(risk)
@app.get('/api/health')
def health(): return {'status':'ok','mode':'PAPER_ONLY'}
@app.get('/api/market')
def market_view():
 return [{'symbol':s,'signal':(x:=strategy.evaluate(s,market.candles(s))).__dict__} for s in market.symbols]
@app.get('/api/portfolio')
def portfolio(): return {'cash':broker.cash,'positions':[p.__dict__ for p in broker.positions.values() if p.quantity],'orders':[o.__dict__ for o in broker.orders]}
@app.post('/api/orders')
def order(payload:dict):
 symbol=payload.get('symbol','AAPL'); sig=strategy.evaluate(symbol,market.candles(symbol)); return broker.submit(symbol,payload.get('side',sig.action),int(payload.get('quantity',1)),sig.indicators['price'],payload.get('reason',sig.reason)).__dict__
@app.get('/')
def index(): return FileResponse('frontend/index.html')
