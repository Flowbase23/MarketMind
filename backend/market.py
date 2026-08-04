from datetime import datetime, timedelta
from .models import Candle
class SeededMarketData:
    def __init__(self): self.symbols=['AAPL','MSFT','NVDA','TSLA','SPY']; self._cache={}
    def candles(self,symbol,limit=100):
        if symbol not in self._cache:
            base={'AAPL':190,'MSFT':420,'NVDA':120,'TSLA':240,'SPY':520}.get(symbol,100); out=[]
            for i in range(120):
                close=base+i*.18+((i*17)%11-5)*.42; out.append(Candle(datetime.now()-timedelta(minutes=5*(120-i)),close-.3,close+1.1,close-1.1,close,100000+i*100))
            self._cache[symbol]=out
        return self._cache[symbol][-limit:]
