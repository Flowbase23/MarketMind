from .models import Position
class HardRiskGate:
    def __init__(self,max_position_value=10000,max_daily_loss=500,circuit_breaker_loss=1000): self.max_position_value=max_position_value; self.max_daily_loss=max_daily_loss; self.circuit_breaker_loss=circuit_breaker_loss; self.daily_pnl=0.; self.positions={}
    def validate(self,symbol,side,quantity,price):
        if quantity<=0:return False,'Quantity must be positive.'
        if quantity*price>self.max_position_value:return False,f'Position value exceeds ${self.max_position_value:,.0f} limit.'
        if self.daily_pnl<=-self.circuit_breaker_loss:return False,'Circuit breaker active after daily loss limit.'
        if self.daily_pnl<=-self.max_daily_loss:return False,'Maximum daily loss reached.'
        return True,'Risk checks passed.'
