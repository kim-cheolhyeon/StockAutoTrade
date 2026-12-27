from datetime import date
from pathlib import Path
import csv
from typing import Literal

from models import Interval
from models import Candle, Candles

class CSVCandleStorage:
    def __init__(
        self,
        base_path: Path = Path("./data/candles")
    ) -> None:
        self.base_path = base_path

    def _validate_duplicates(self, candles: Candles) -> None:
        times = [candle.start_time for candle in candles.candles]
        if len(times) != len(set(times)):
            raise ValueError("중복된 날짜가 있습니다.")


    def _get_path(self, symbol: str, interval:Interval, market_code:Literal['J', 'NX', "UN",]="UN", adjusted:bool = True) -> Path:
        return Path(
            self.base_path / 
            symbol /
            market_code /
            f"{'adjusted' if adjusted else 'unadjusted'}/"
            f"{interval.value}.csv"
        )

    def load(self, symbol: str, interval:Interval, market_code:Literal['J', 'NX', "UN",]="UN", adjusted:bool = True)->Candles:
        path = self._get_path(symbol=symbol, interval=interval, market_code=market_code, adjusted=adjusted)

        candles = []
        with path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                candle = Candle(
                    start_time=date.fromisoformat(row["start_time"]),
                    open=int(row["open"]),
                    high=int(row["high"]),
                    low=int(row["low"]),
                    close=int(row["close"]),
                    volume=int(row["volume"])
                )

                candles.append(candle)
                
        candles = Candles(
            interval = interval,
            symbol = symbol,
            market_code = market_code,
            adjusted = adjusted,
            candles = candles
        )
        self._validate_duplicates(candles=candles)
        
        return candles

    def _merge(self, new_candles:Candles, old_candles:Candles) -> Candles:
        if (
            new_candles.symbol != old_candles.symbol
            or new_candles.interval != old_candles.interval
            or new_candles.market_code != old_candles.market_code
            or new_candles.adjusted != old_candles.adjusted
        ):
            raise ValueError("캔들 메타데이터가 일치하지 않습니다.")

        merged = {
            candle.start_time: candle
            for candle in old_candles.candles
        }

        for candle in new_candles.candles:
            merged[candle.start_time] = candle

        return Candles(
            symbol=new_candles.symbol,
            interval=new_candles.interval,
            market_code=new_candles.market_code,
            adjusted=new_candles.adjusted,
            candles=sorted(
                merged.values(),
                key=lambda candles: candles.start_time
            )
        )

    def _write(self, candles:Candles) -> None:
        path = self._get_path(
            symbol=candles.symbol,
            interval=candles.interval,
            market_code=candles.market_code,
            adjusted=candles.adjusted,
        )
        path.parent.mkdir(parents=True, exist_ok=True)

        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)

            writer.writerow(["start_time", "open", "high", "low", "close", "volume"])

            for candle in sorted(candles.candles, key=lambda candle: candle.start_time):
                writer.writerow([
                    candle.start_time.isoformat(),
                    candle.open,
                    candle.high,
                    candle.low,
                    candle.close,
                    candle.volume
                ])

    def save(self, candles: Candles) -> None:
        if not candles.candles:
            return
            
        self._validate_duplicates(candles=candles)

        path = self._get_path(
            symbol=candles.symbol,
            market_code=candles.market_code,
            interval=candles.interval,
            adjusted=candles.adjusted
        )

        if path.exists():
            old_candles = self.load(
                symbol=candles.symbol,
                market_code=candles.market_code,
                interval=candles.interval,
                adjusted=candles.adjusted
            )
        
            candles = self._merge(new_candles=candles, old_candles=old_candles)

        self._write(candles=candles)
