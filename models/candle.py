from dataclasses import dataclass
from datetime import date
from typing import Literal

from .interval import Interval

@dataclass(frozen=True)
class Candle:
    """
    하나의 캔들을 나타내는 클래스.

    Attributes
    ----------
    start_time: datetime
        캔들 시작 시간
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
    start_time: date
    open: int
    high: int
    low: int
    close: int
    volume: int

@dataclass(frozen=True)
class Candles:
    """
    여려 개의 캔들 및 메타데이터을 관리하는 클래스.

    Attributes
    ----------
    interval: Interval
        캔들의 시간 간격
    symbol: str
        주식 종목 코드
    market_code: str
        시장 분류 코드
        - 'J': KRX
        - 'NX': NXT
        - 'UN': 통합
    adjusted: bool
        수정 주가 여부
    candles: list[Candle]
        캔들 데이터
    """
    interval: Interval
    symbol: str
    market_code: Literal['J', 'NX', 'UN']
    adjusted: bool
    candles: list[Candle]