from typing import Literal
from datetime import date, datetime, timedelta

from .client import KISClient
from models import Candle, Interval

class DomesticStockPeriodPrice:
    """
    국내 주식 기간별 시세(일/주/월/년) 조회 클래스.

    Attributes
    ----------
    PATH: str
        API 엔드포인트의 상대 경로.
    TR_ID: str
        거래ID
    PERIOD_CODE: dic[Interval, str]

        
    clietn: KISClient
        HTTP 방식으로 KIS와 통신하는 Client 클래스.

    Methods
    -------
    request(
        symbol, 
        start_date,
        end_date,
        market_code = 'UN',
        period_code = 'D',
        adjusted = True
    )   
        국내주식 기간별 시세 조회를 요청한다.
        
    _parse_response(data, symbol, interval)
        국내주식 기간별 시세조회 API의 응답을 Candle 객체로 변환한다.
        
    daily(self, ...)
        
    weekly(self, ...)
        
    monthly(self, ...)
        
    yearly(self, ...)

    """
    PATH = '/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice'
    TR_ID = 'FHKST03010100'

    PERIOD_CODE = {
        Interval.DAILY: "D",
        Interval.WEEKLY: "W",
        Interval.MONTHLY: "M",
        Interval.YEARLY: "Y",
    }

    def __init__(self, client: KISClient):
        self.client = client

    def request(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        market_code: Literal["J", "NX", "UN"] = "UN",
        interval: Interval = Interval.DAILY,
        adjusted: bool = True,
    ) -> dict:
        """
        국내주식 기간별 시세 조회를 요청한다.

        한 번의 요청으로 최대 100건의 시세 데이터를 조회할 수 있다.

        Parameters
        ----------
        symbol : str
            조회할 주식 종목 코드.
        start_date : datetime.date
            조회 시작 일자. 
        end_date : datetime.date
            조회 종료 일자.
        market_code : {"J", "NX", "UN"}, optional
            조회할 시장 코드. 기본값은 "UN".

            - "J": KRX
            - "NX": NXT
            - "UN": 통합
        interval : Interval
            조회할 봉의 시간 단위 코드. 기본값은 Interval.DAILY

            - Interval.DAILY: 일봉
            - Interval.WEEKLY: 주봉
            - Interval.MONTHLY: 월봉
            - Interval.YEARLY: 연봉
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

            - True: 수정주가
            - False: 원주가

        Returns
        -------
        dict
            한국투자증권 국내주식 기간별 시세조회 API의 원본 응답 데이터.

        Raises
        ------
        requests.exceptions.RequestException
            HTTP 요청 또는 응답 처리 중 오류가 발생한 경우.
        RuntimeError
            API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.

        References
        ----------
        한국투자증권 Open API - 국내주식기간별시세(일/주/월/년)
        https://apiportal.koreainvestment.com/apiservice-apiservice?/uapi/domestic-stock/v1/quotations/inquire-daily-itemchartprice
        """

        params = {
            "FID_COND_MRKT_DIV_CODE": market_code,
            "FID_INPUT_ISCD": symbol,
            "FID_INPUT_DATE_1": start_date.strftime("%Y%m%d"),
            "FID_INPUT_DATE_2": end_date.strftime("%Y%m%d"),
            "FID_PERIOD_DIV_CODE": self.PERIOD_CODE[interval],
            "FID_ORG_ADJ_PRC": "0" if adjusted else "1",
        }

        return self.client.get(
            path=self.PATH,
            tr_id=self.TR_ID,
            params=params,
        )
    
    def _parse_response(
            self, data: dict,
            symbol: str,
            interval: Interval,
    ) -> list[Candle]:
        """
        국내주식 기간별 시세조회 API의 응답을 Candle 객체로 변환한다.

        응답 데이터의 output2에서 영업 일자 및 OHLCV를 추출하고, 각 필드를 적절한 자료형으로 변환한 후 시간 오름차순으로 정렬한다.

        Parameters
        ----------
        data : dict
            국내주식 기간별 시세조회 API의 원본 응답 데이터. output2의 다음 필드를 사용한다.
            - stck_bsop_date: 주식 영업 일자
            - stck_oprc: 시가
            - stck_hgpr: 고가
            - stck_lwpr: 저가
            - stck_clpr: 종가
            - acml_vol: 누적 거래량

        symbol : str
            주식 종목 코드.
        interval : Interval
            캔들의 시간 간격.

        Returns
        -------
        list[Candle]
            start_time을 기준으로 오름차순 정렬된 Candle 객체의 리스트. 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.

        Raises
        ------
        KeyError
            응답 데이터에 필요한 필드가 존재하지 않는 경우.
        ValueError
            날짜 또는 수치 데이터의 자료형 변환에 실패한 경우.
        """
        candles =  [
            Candle(
                symbol = symbol,
                start_time = datetime.strptime(
                    item['stck_bsop_date'],
                    "%Y%m%d",
                ),
                interval = interval,
                open = int(item['stck_oprc']),
                high = int(item['stck_hgpr']),
                low = int(item['stck_lwpr']),
                close = int(item['stck_clpr']),
                volume = int(item['acml_vol']),
            )
            for item in data["output2"]
        ]

        return sorted(candles, key=lambda candle: candle.start_time)

    def _fatch_candles(
            self,
            symbol: str,
            interval: Interval,
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ):

        candles = []
        while True:
            data = self.request(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                market_code=market_code,
                interval=interval,
                adjusted=adjusted
            )

            parsed_data = self._parse_response(data=data, symbol=symbol, interval=interval)

            if len(parsed_data) == 0:
                break

            end_date = parsed_data[0].start_time.date()

            candles = candles + parsed_data
        return candles

    def daily(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> list[Candle]:

        return self._fatch_candles(
            symbol = symbol,
            interval = Interval.DAILY,
            start_date = start_date,
            end_date = end_date,
            market_code = market_code,
            adjusted = adjusted,
        )


    def weekly(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> list[Candle]:

        data = self.request(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            market_code=market_code,
            interval=Interval.WEEKLY,
            adjusted=adjusted
        )

        return self._parse_response(data=data, symbol=symbol, interval=Interval.WEEKLY)

    def monthly(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> list[Candle]:

        data = self.request(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            market_code=market_code,
            interval=Interval.MONTHLY,
            adjusted=adjusted
        )

        return self._parse_response(data=data, symbol=symbol, interval=Interval.MONTHLY)
    
    def yearly(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> list[Candle]:

        data = self.request(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            market_code=market_code,
            interval=Interval.YEARLY,
            adjusted=adjusted
        )

        return self._parse_response(data=data, symbol=symbol, interval=Interval.YEARLY)