import requests
import time
from .config import AppConfig
from .auth import AccessToken

class KISClient:
    """
    HTTP 방식으로 KIS와 통신하는 Client 클래스.

    Attributes
    ----------
    config: AppConfig
        API 접속에 필요한 정보를 불러오고 관리하는 AppConfig 객체
    token: AccessToken
        API 접근 토큰을 관리하는 AccessToken 객체
    timeout: float
        get(), post()에서 사용할 연결 및 응답 읽기 대기 시간 제한(초). 기본 10초

    Methods
    -------
    _headers(tr_id, extra=None)
        API 요청에 사용할 공통 헤더를 생성한다.
    _handle_response(response)
        HTTP 및 API 응답의 정상 여부를 검사하고 데이터를 반환한다.
    get(path, tr_id, params=None, extra=None, timeout=10)
        HTTP GET 요청을 전송하고 응답 데이터를 반환한다.
    post(path, tr_id, body=None, extra=None, timeout=10)
        HTTP POST 요청을 전송하고 응답 데이터를 반환한다.
    """
    def __init__(self, config: AppConfig, timeout:float = 10):
        self.config = config
        self.token = AccessToken.get(appconfig=self.config)
        self.timeout = timeout

    def _headers(
            self, 
            tr_id: str,
            extra: dict[str, str] | None = None,
    ) -> dict[str, str]:
        """
        API 요청에 사용할 공통 헤더를 생성한다.

        접근 토큰의 유효성을 검사하고, 필요한 경우 토큰을 갱신한다.

        Parameters
        ----------
        tr_id: str
            거래ID
        extra: dict[str, str] or None, optional
            기본 헤더에 추가할 헤더 정보. 기본값은 None.

        Returns
        -------
        dict[str, str]
            인증 정보, 거래 ID 및 추가 헤더 정보를 포함한
            API 요청용 헤더.
        """
        time.sleep(0.1)

        if not self.token.is_valid():
            print("토큰이 유효하지 않습니다. 재발급을 시도합니다.")
            self.token = AccessToken.get(appconfig=self.config)

        headers = {
            "content-type": "application/json; charset=utf-8",
            "authorization": f"{self.token.token_type} {self.token.access_token}",
            "appkey": self.config.appkey,
            "appsecret": self.config.appsecret,
            "tr_id": tr_id,
            "custtype": self.config.custtype,
        }

        if extra:
            headers.update(extra)

        return headers

    def _handle_response(self, response:requests.Response) -> dict:
        """
        통신 응답의 결과를 확인하고 문제가 없는 경우 data를 반환한다.

        Parameters
        ----------
        response
            _description_

        Returns
        -------
            _description_

        Raises
        ------
        requests.exceptions.HTTPError
            응답 데이터를 JSON으로 역직렬화할 수 없고,
            HTTP 응답 상태 코드가 4xx 또는 5xx인 경우.
        requests.exceptions.JSONDecodeError
            HTTP 상태 검사를 통과했으나 응답 데이터를
            JSON으로 역직렬화할 수 없는 경우.
        RuntimeError
            JSON 역직렬화에 성공했으나 HTTP 상태 검사를 통과하지 못하거나,
            API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.
        """
        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError:
            response.raise_for_status()
            raise

        if not response.ok or data.get("rt_cd") != "0":
            raise RuntimeError(
                f'HTTP {response.status_code} | '
                f'{data.get("msg_cd")}: {data.get("msg1")}'
            )

        return data

    def get(
        self,
        path: str,
        tr_id: str,
        headers_extra: dict | None = None,
        params: dict | None = None,
    ) -> dict:
        """
        HTTP GET 요청을 전송하고 응답 데이터를 반환한다.

        Parameters
        ----------
        path: str
            API 엔드포인트의 상대 경로.
        tr_id: str
            API 요청에 사용할 거래ID
        headers_extra: dict or None, optional
            헤더에 추가하거나 덮어쓸 헤더 정보. 기본값은 None.
        params: dict[str, str] or None, optional
            URL에 전달할 쿼리 파라미터. 기본값은 None.

        Returns
        -------
        dict
            JSON 응답을 역직렬화한 딕셔너리.

        Raises
        ------
        requests.exceptions.RequestException
            HTTP 요청 또는 응답 처리 중 오류가 발생한 경우.
        RuntimeError
            API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.
        """

        response = requests.get(
            url = self.config.base_url + path,
            headers = self._headers(tr_id=tr_id, extra=headers_extra),
            params = params,
            timeout=self.timeout,
        )

        return self._handle_response(response)

    def post(
        self,
        path: str,
        tr_id: str,
        headers_extra: dict | None = None,
        body: dict | None = None,
    ) -> dict:
        """
        HTTP POST 요청을 전송하고 응답 데이터를 반환한다.

        Parameters
        ----------
        path : str
            API 엔드포인트의 상대 경로.
        tr_id : str
            API 요청에 사용할 거래 ID.
        body : dict or None, optional
            JSON 형식으로 전송할 요청 본문. 기본값은 None.
        headers_extra : dict[str, str] or None, optional
            기본 헤더에 추가하거나 기존 값을 덮어쓸 헤더 정보. 기본값은 None.

        Returns
        -------
        dict
            JSON 응답을 역직렬화한 딕셔너리.

        Raises
        ------
        requests.exceptions.RequestException
            HTTP 요청 또는 응답 처리 중 오류가 발생한 경우.
        RuntimeError
            API 응답의 결과 코드(rt_cd)가 "0"이 아닌 경우.
        """

        response = requests.post(
            url = self.config.base_url + path,
            headers = self._headers(tr_id=tr_id, extra=headers_extra),
            json = body,
            timeout=self.timeout,
        )

        return self._handle_response(response)