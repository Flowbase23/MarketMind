from dataclasses import dataclass
from typing import Protocol
@dataclass(frozen=True)
class Mismatch: kind:str; symbol:str; local:object; broker:object
class ReconciliationBroker(Protocol):
    def positions(self): ...
    def orders(self): ...
def reconcile(local_positions, local_orders, remote_positions, remote_orders):
    out=[]
    for symbol in set(local_positions)|set(remote_positions):
        l=local_positions.get(symbol,0); r=remote_positions.get(symbol,0)
        if l != r: out.append(Mismatch('position',symbol,l,r))
    local_ids=set(local_orders); remote_ids=set(remote_orders)
    for oid in local_ids-remote_ids: out.append(Mismatch('order_missing_remote',oid,local_orders[oid],None))
    for oid in remote_ids-local_ids: out.append(Mismatch('order_missing_local',oid,None,remote_orders[oid]))
    return out
