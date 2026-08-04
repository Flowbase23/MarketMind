import json, logging
class Metrics:
    def __init__(self): self.counters={k:0 for k in ('orders','risk_rejections','broker_errors')}; self.shutdown=False
    def inc(self,key): self.counters[key]=self.counters.get(key,0)+1
    def snapshot(self): return {**self.counters,'shutdown':self.shutdown}
def event(name, **fields): logging.getLogger('marketmind').info(json.dumps({'event':name,**fields}, default=str))
