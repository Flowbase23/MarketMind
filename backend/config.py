import os

def readiness():
    mode=os.getenv('ALPACA_TRADING_MODE','paper').lower()
    live=mode=='live'
    issues=[]
    if live: issues.append('live trading is not enabled by this application')
    if os.getenv('ENVIRONMENT','development')=='production':
        if not os.getenv('MARKETMIND_AUTH_TOKENS'): issues.append('MARKETMIND_AUTH_TOKENS required')
        if os.getenv('ALPACA_API_KEY') or os.getenv('ALPACA_API_SECRET'): issues.append('broker credentials require independent live approval')
    return {'ready':not issues,'mode':'PAPER','live_enabled':False,'issues':issues}
