from .indicators import atr,ema,macd,rsi,sma
from .models import Signal
class TrendFollowingStrategy:
    def evaluate(self,symbol,candles):
        closes=[c.close for c in candles]; e=ema(closes,20); s=sma(closes,50); m,ms,md=macd(closes); rv=rsi(closes); av=atr([c.high for c in candles],[c.low for c in candles],closes)
        if closes[-1]>e>s and md>0: action='BUY'; confidence=min(0.99,.65+min(.3,abs(md)/(av or 1)*.1)); reason='Price is above EMA20 and SMA50; MACD momentum is positive.'
        elif closes[-1]<e<s and md<0: action='SELL'; confidence=min(.99,.65+min(.3,abs(md)/(av or 1)*.1)); reason='Price is below EMA20 and SMA50; MACD momentum is negative.'
        else: action='HOLD'; confidence=.54; reason='Trend filters are not aligned; waiting avoids a low-quality entry.'
        return Signal(symbol,action,confidence,reason,{'rsi':rv,'ema20':e,'sma50':s,'macd':m,'macd_signal':ms,'atr':av,'price':closes[-1]})
