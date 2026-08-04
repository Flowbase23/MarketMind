from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Protocol

@dataclass(frozen=True)
class Candle:
    timestamp: datetime; open: float; high: float; low: float; close: float; volume: float
@dataclass(frozen=True)
class Signal:
    symbol: str; action: Literal['BUY','SELL','HOLD']; confidence: float; reason: str; indicators: dict[str,float]
@dataclass
class Position:
    symbol: str; quantity: int; average_price: float
@dataclass(frozen=True)
class Order:
    id: str; symbol: str; side: Literal['BUY','SELL']; quantity: int; price: float; status: str; reason: str; timestamp: datetime
class MarketData(Protocol):
    def candles(self, symbol: str, limit: int = 100) -> list[Candle]: ...
class Broker(Protocol):
    def submit(self, symbol: str, side: str, quantity: int, price: float, reason: str) -> Order: ...
class Strategy(Protocol):
    def evaluate(self, symbol: str, candles: list[Candle]) -> Signal: ...
class RiskGate(Protocol):
    def validate(self, symbol: str, side: str, quantity: int, price: float) -> tuple[bool,str]: ...
