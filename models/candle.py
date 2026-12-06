from dataclasses import dataclass
from datetime import datetime

from .interval import Interval

@dataclass(frozen=True)
class Candle:
    """
    캔들 지표를 나타내는 클래스.

    Attributes
    ----------
    symbol: str
        주식 종목 코드
    start_time: datetime
        캔들 시작 시간
    interval: Interval
        캔들의 시간 가격
    open: int
        시가
    high: int
        고가
    low: int
        저가
    close: int
        종가
    volume: int
        거래량

    """
    symbol: str
    start_time: datetime
    interval: Interval
    open: int
    high: int
    low: int
    close: int
    volume: int