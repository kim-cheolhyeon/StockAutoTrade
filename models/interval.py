from enum import Enum

class Interval(Enum):
    """
    캔들의 시간 간격을 정의하는 열거형.
    """
    DAILY = "minute"
    WEEKLY = "daily"
    MONTHLY = "monthly"
    YEARLY = "yearly"
