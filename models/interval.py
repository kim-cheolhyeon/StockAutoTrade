from enum import Enum

class Interval(Enum):
    """
    캔들의 시간 간격을 정의하는 열거형.
    """
    DAILY = "1d"
    WEEKLY = "1w"
    MONTHLY = "1M"
    YEARLY = "1y"
