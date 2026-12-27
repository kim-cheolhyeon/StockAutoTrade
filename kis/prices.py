from typing import Literal
from datetime import date, datetime, timedelta

from .client import KISClient
from models import Interval, Candle, Candles

class DomesticStockPeriodPrice:
    """
    국내 주식 기간별 시세(일/주/월/년) 조회 클래스.

    한국투자증권 Open API를 이용하여 국내 주식의 OHLCV 데이터를 조회하고 Candle 객체로 변환한다.

    Attributes
    ----------
    PATH : str
        API 엔드포인트의 상대 경로.
    TR_ID : str
        국내주식 기간별 시세조회 API의 거래 ID.
    PERIOD_CODE : dict[Interval, str]
        Interval 객체를 API에서 사용하는 기간 구분 코드로
        변환하기 위한 매핑.
    client : KISClient
        한국투자증권 Open API와의 HTTP 통신을 담당하는 객체.

    Methods
    -------
    request(symbol, start_date, end_date, market_code="UN",
            interval=Interval.DAILY, adjusted=True)
        국내주식 기간별 시세를 단일 요청으로 조회한다.
    _parse_start_date(str_date, interval)
        API에서 반환한 영업 일자를 캔들의 시작 일자로 변환한다.
    _parse_response(data, symbol, interval)
        API 응답 데이터를 Candle 객체의 리스트로 변환한다.
    _fetch_candles(symbol, interval, start_date, end_date, market_code="UN", adjusted=True)
        페이지네이션을 수행하여 지정된 기간의 시세 데이터를 조회한다.
    daily(symbol, start_date, end_date, market_code="UN", adjusted=True)
        지정된 기간의 일봉 데이터를 조회한다.
    weekly(symbol, start_date, end_date, market_code="UN", adjusted=True)
        지정된 기간의 주봉 데이터를 조회한다.
    monthly(symbol, start_date, end_date, market_code="UN", adjusted=True)
        지정된 기간의 월봉 데이터를 조회한다.
    yearly(symbol, start_date, end_date, market_code="UN", adjusted=True)
        지정된 기간의 연봉 데이터를 조회한다.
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
        국내주식 기간별 시세를 단일 API 요청으로 조회한다.

        한 번의 요청으로 최대 100건의 시세 데이터를 조회할 수 있다. API 요청에 필요한 형식으로 조회 일자와 기간 구분 코드를 변환한 후 요청을 전송한다.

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
        interval : Interval, optional
            조회할 캔들의 시간 간격. 기본값은 Interval.DAILY.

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
        KeyError
            지원하지 않는 Interval이 입력된 경우.
        requests.exceptions.RequestException
            HTTP 통신 또는 응답 처리 중 오류가 발생한 경우.
        RuntimeError
            JSON 역직렬화에 성공했으나 HTTP 상태 검사를 통과하지
            못하거나 API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.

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

    def _parse_start_date(self, str_date, interval)->date:
        """
        API에서 반환한 영업 일자를 캔들의 시작 일자로 변환한다.

        캔들의 시간 간격에 따라 영업 일자를 다음과 같이 정규화한다.
        - 일봉: API에서 반환한 영업 일자.
        - 주봉: API에서 반환한 영업 일자.
        - 월봉: 해당 월의 첫 번째 일자.
        - 연봉: 해당 연도의 첫 번째 일자.

        Parameters
        ----------
        str_date : str
            API에서 반환한 YYYYMMDD 형식의 영업 일자.
        interval : Interval
            캔들의 시간 간격.

        Returns
        -------
        datetime.date
            정규화된 캔들의 시작 일자.

        Raises
        ------
        ValueError
            영업 일자의 형식이 올바르지 않거나 지원하지 않는 Interval이 입력된 경우.
        """
        start_datetime = datetime.strptime(str_date,"%Y%m%d")

        if interval in [Interval.DAILY, Interval.WEEKLY]:
            return start_datetime.date()
        
        elif interval == Interval.MONTHLY:
            return start_datetime.replace(day=1).date()

        elif interval == Interval.YEARLY:
            return start_datetime.replace(month=1, day=1).date()

        raise ValueError(f"지원하지 않는 Interval: {interval}")
    
    def _parse_response(
            self, data: dict,
            symbol: str,
            interval: Interval,
    ) -> list[Candle]:
        """
        국내주식 기간별 시세조회 API의 응답을 Candle 객체로 변환한다.

        응답 데이터의 output2에서 영업 일자 및 OHLCV를 추출한다. 영업 일자는 캔들의 시간 간격에 따라 시작 일자로 정규화하고, OHLCV는 정수형으로 변환한 후 시간 오름차순으로 정렬한다.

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
            조회한 주식 종목 코드.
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
            날짜 또는 수치 데이터의 자료형 변환에 실패하거나 지원하지 않는 Interval이 입력된 경우.
        """
        candles =  [
            Candle(
                start_time = self._parse_start_date(str_date=item['stck_bsop_date'], interval=interval),
                open = int(item['stck_oprc']),
                high = int(item['stck_hgpr']),
                low = int(item['stck_lwpr']),
                close = int(item['stck_clpr']),
                volume = int(item['acml_vol']),
            )
            for item in data["output2"]
        ]

        return sorted(candles, key=lambda candle: candle.start_time)

    def _fetch_candles(
            self,
            symbol: str,
            interval: Interval,
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    )->Candles:
        """
        조회 종료 일자를 기준으로 과거 방향으로 API 요청을 반복하여 전체 기간의 시세 데이터를 조회한다.

        다음 조건 중 하나를 충족하면 조회를 종료한다.
        - 조회된 시세 데이터가 없는 경우.
        - 조회 종료 일자가 조회 시작 일자보다 이전인 경우.

        Parameters
        ----------
        symbol : str
            조회할 주식 종목 코드.
        interval : Interval
            조회할 캔들의 시간 간격.
        start_date : datetime.date
            조회 시작 일자.
        end_date : datetime.date
            조회 종료 일자.
        market_code : {"J", "NX", "UN"}, optional
            조회할 시장 코드. 기본값은 "UN".
            - "J": KRX
            - "NX": NXT
            - "UN": 통합
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

        Returns
        -------
        Candles
            지정된 기간에 대해 조회된 Candle 객체의 리스트. start_time을 기준으로 오름차순 정렬되어 있으며, 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.

        Raises
        ------
        KeyError
            지원하지 않는 Interval이 입력되거나 응답 데이터에 필요한 필드가 존재하지 않는 경우.
        ValueError
            날짜 또는 수치 데이터의 자료형 변환에 실패한 경우.
        requests.exceptions.RequestException
            HTTP 통신 또는 응답 처리 중 오류가 발생한 경우.
        RuntimeError
            JSON 역직렬화에 성공했으나 HTTP 상태 검사를 통과하지 못하거나 API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.
        """
        candles = []
        while start_date <= end_date:
            data = self.request(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                market_code=market_code,
                interval=interval,
                adjusted=adjusted
            )

            parsed_data = self._parse_response(data=data, symbol=symbol, interval=interval)

            if not parsed_data:
                break

            end_date = parsed_data[0].start_time - timedelta(days=1)

            candles = parsed_data + candles


        return Candles(
            interval = interval,
            symbol = symbol,
            market_code = market_code,
            adjusted = adjusted,
            candles = candles
        )


    def daily(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> Candles:
        """
        지정된 기간의 국내주식 일봉 데이터를 조회한다.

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
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

        Returns
        -------
        Candles
            시작 일자를 기준으로 오름차순 정렬된 일봉 데이터. 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.
        """
        return self._fetch_candles(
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
    ) -> Candles:
        """
        지정된 기간의 국내주식 주봉 데이터를 조회한다.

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
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

        Returns
        -------
        Candles
            시작 일자를 기준으로 오름차순 정렬된 주봉 데이터. 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.
        """
        return self._fetch_candles(
            symbol = symbol,
            interval = Interval.WEEKLY,
            start_date = start_date,
            end_date = end_date,
            market_code = market_code,
            adjusted = adjusted,
        )

    def monthly(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> Candles:
        """
        지정된 기간의 국내주식 월봉 데이터를 조회한다.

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
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

        Returns
        -------
        Candles
            시작 일자를 기준으로 오름차순 정렬된 월봉 데이터. 각 캔들의 시작 일자는 해당 월의 첫 번째 일자이며, 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.
        """
        return self._fetch_candles(
            symbol = symbol,
            interval = Interval.MONTHLY,
            start_date = start_date,
            end_date = end_date,
            market_code = market_code,
            adjusted = adjusted,
        )
    
    def yearly(
            self,
            symbol: str, 
            start_date: date,
            end_date: date,
            market_code: Literal['J', 'NX', 'UN'] = "UN",
            adjusted: bool = True
    ) -> Candles:
        """
        지정된 기간의 국내주식 연봉 데이터를 조회한다.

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
        adjusted : bool, optional
            수정주가 반영 여부. 기본값은 True.

        Returns
        -------
        Candles
            시작 일자를 기준으로 오름차순 정렬된 연봉 데이터. 각 캔들의 시작 일자는 해당 연도의 첫 번째 일자이며, 조회된 시세 데이터가 없는 경우 빈 리스트를 반환한다.
        """

        return self._fetch_candles(
            symbol = symbol,
            interval = Interval.YEARLY,
            start_date = start_date,
            end_date = end_date,
            market_code = market_code,
            adjusted = adjusted,
        )