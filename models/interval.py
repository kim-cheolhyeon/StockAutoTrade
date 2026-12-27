from enum import Enum

class Interval(Enum):
    """
    캔들의 시간 간격을 정의하는 열거형.
    """
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
