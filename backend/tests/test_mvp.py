from backend.indicators import sma,ema,rsi,macd,atr
from backend.risk import HardRiskGate
from backend.broker import PaperBroker
def test_indicators():
 v=list(range(1,31)); assert sma(v,5)==28; assert ema(v,5)>25; assert rsi(v)>90; assert macd(v)[2]>0; assert atr([3,4],[1,2],[2,3])==2
def test_risk_rejects_size_and_breaker():
 r=HardRiskGate(max_position_value=100); assert not r.validate('A','BUY',2,60)[0]; r.daily_pnl=-1000; assert not r.validate('A','BUY',1,1)[0]
def test_paper_flow():
 b=PaperBroker(HardRiskGate()); o=b.submit('AAPL','BUY',2,100,'test'); assert o.status=='FILLED'; assert b.positions['AAPL'].quantity==2; assert len(b.orders)==1
