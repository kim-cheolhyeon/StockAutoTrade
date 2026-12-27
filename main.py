from kis import DomesticStockPeriodPrice, AppConfig, KISClient
from storage import CSVCandleStorage
from models import Interval

from datetime import date

appconfig = AppConfig.from_env()

client = KISClient(config=appconfig)

period_price = DomesticStockPeriodPrice(client=client)
candle_storage = CSVCandleStorage()

symbol = "005930"
start_date = date(year=2026, month=12, day=1)
end_date = date(year=2026, month=12, day=25)
adjusted = False
market_code = "UN"
interval = Interval.DAILY

candles = period_price.fetch(symbol=symbol, interval=interval, start_date=start_date, end_date=end_date, adjusted=adjusted, market_code=market_code)

candle_storage.save(candles)