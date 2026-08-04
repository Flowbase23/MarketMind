from datetime import datetime, timezone
from uuid import uuid4
from .models import Order,Position
from .risk import HardRiskGate
class PaperBroker:
    def __init__(self,risk): self.risk=risk; self.orders=[]; self.positions={}; self.cash=100000.; self.shutdown=False
    def emergency_shutdown(self): self.shutdown=True
    def submit(self,symbol,side,quantity,price,reason):
        if self.shutdown: raise RuntimeError('emergency shutdown active')
        ok,msg=self.risk.validate(symbol,side,quantity,price)
        status='FILLED' if ok else 'REJECTED';
        if ok:
            cost=quantity*price*(1 if side=='BUY' else -1); self.cash-=cost; p=self.positions.get(symbol,Position(symbol,0,price)); p.quantity += quantity if side=='BUY' else -quantity; p.average_price=price; self.positions[symbol]=p
        order=Order(str(uuid4())[:8],symbol,side,quantity,price,status,f'{reason} Risk: {msg}',datetime.now(timezone.utc)); self.orders.insert(0,order); return order
