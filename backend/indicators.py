from math import sqrt

def sma(values: list[float], period: int) -> float:
    return sum(values[-period:]) / min(period, len(values))
def ema(values: list[float], period: int) -> float:
    if not values: return 0.0
    k=2/(period+1); result=values[0]
    for value in values[1:]: result=value*k+result*(1-k)
    return result
def rsi(values: list[float], period: int=14) -> float:
    if len(values)<2: return 50.0
    changes=[values[i]-values[i-1] for i in range(1,len(values))][-period:]
    gains=sum(max(x,0) for x in changes)/period; losses=sum(max(-x,0) for x in changes)/period
    return 100.0 if losses==0 and gains else (50.0 if losses==0 else 100-100/(1+gains/losses))
def macd(values: list[float], fast=12, slow=26, signal=9) -> tuple[float,float,float]:
    line=ema(values,fast)-ema(values,slow); history=[ema(values[:i],fast)-ema(values[:i],slow) for i in range(max(1,signal),len(values)+1)]
    sig=ema(history,signal); return line,sig,line-sig
def atr(highs: list[float], lows: list[float], closes: list[float], period=14) -> float:
    if not highs:return 0.0
    trs=[max(highs[i]-lows[i], abs(highs[i]-closes[i-1]) if i else highs[i]-lows[i], abs(lows[i]-closes[i-1]) if i else highs[i]-lows[i]) for i in range(len(highs))]
    return sum(trs[-period:])/min(period,len(trs))
