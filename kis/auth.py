import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Self

import requests

from .config import AppConfig

@dataclass
class AccessToken:
    """
    한국투자증권 API 접근 토큰을 관리하는 클래스.

    Attributes
    ----------
    access_token: str
        발급 받은 엑세스 토큰
    expire_at: str
        토큰의 만료 시간
    token_type: str
        토큰 타입

    Methods
    -------
    request(appconfig)
        API에 새로운 접근 토큰의 발급을 요청한다.
    load()
        저장된 접근 토큰 정보를 파일에서 불러온다.
    save()
        접근 토큰 정보를 파일에 저장한다.
    is_valid()
        접근 토큰의 유효성을 검사한다.
    get(appconfig)
        유효한 접근 토큰을 반환하며, 필요한 경우 재발급 및 저장한다.
    """
    access_token: str
    expire_at: str
    token_type: str

    token_path = Path("./access_token.json")

    @classmethod
    def request(cls, appconfig:AppConfig) -> Self:
        """
        새로운 접근 토큰을 발급

        Parameters
        ----------
        appconfig: AppConfig
            환경 변수 불러온 AppConfig객체

        Returns
        -------
            AccessToken 객체

        URL
        ---
        https://apiportal.koreainvestment.com/apiservice-apiservice?/oauth2/tokenP

        """
        URL = appconfig.base_url + "/oauth2/tokenP"

        body = {
            "grant_type": "client_credentials",
            "appkey": appconfig.appkey,
            "appsecret": appconfig.appsecret,
        }

        response = requests.post(
            url=URL,
            json=body,
        )

        response.raise_for_status()

        data = response.json()

        return cls(
            access_token=data.get("access_token", ""),
            expire_at=data.get("access_token_token_expired", ""),
            token_type=data.get("token_type", ""),
        )
    
    @classmethod
    def load(cls) -> Self:
        """
        저장된 JSON 파일에서 토큰을 불러온다.

        Returns
        -------
        Self
            토큰 파일이 존재하는 경우 파일의 토큰 정보를 담은 AccessToken 객체, 파일이 존재하지 않는 경우 비어있는 값(`''`)을 담은 AccessToken 객체
        """

        if cls.token_path.exists():    
            with cls.token_path.open("r", encoding='utf-8') as f:
                token_data = json.load(f)
            return cls(
                access_token = token_data['access_token'],
                expire_at = token_data['expire_at'],
                token_type = token_data['token_type'],
            )

        else:
            return cls(
                access_token = '',
                expire_at = '',
                token_type = '',
            )

    def save(self) -> None:
        """
        현재 토큰 정보를 access_token.json파일로 저장
        """

        token_data = {
            "access_token": self.access_token,
            "expire_at": self.expire_at,
            "token_type": self.token_type,
        }
        with self.token_path.open("w", encoding="utf-8") as f:
            json.dump(token_data, f, ensure_ascii=False, indent=2)
        

    def is_valid(self) -> bool:
        """현재 토큰이 유효한지 확인한다.

        토큰이 없거나 만료까지 남은 시간이 1시간 미만이면 유효하지 않은 것으로 본다.

        Returns
        -------
        bool
            토큰이 존재하고 만료까지 1시간 이상 남아 있으면 True, 그렇지 않으면 False.
        """
        if not(self.access_token and self.expire_at):
            return False

        expire_time = datetime.strptime(
                    self.expire_at,
                    "%Y-%m-%d %H:%M:%S",
                )
        
        return datetime.now() < expire_time - timedelta(hours=1)

    @classmethod
    def get(cls, appconfig:AppConfig) -> Self:
        """
        유효한 접근 토큰을 반환한다.

        저장된 접근 토큰이 유효하면 기존 토큰을 반환하고,
        유효하지 않으면 새로운 토큰을 발급받아 저장한 후 반환한다.

        Parameters
        ----------
        appconfig: AppConfig
            환경 변수 불러온 AppConfig객체

        Returns
        -------
        Self
            유효한 접근 토큰 정보를 담은 AccessToken 객체

        Raises
        ------
        RuntimeError
            저장된 토큰이 유효하지 않고, 발급도 실패한 경우
        requests.exceptions.RequestException
        접근 토큰 발급을 위한 HTTP 요청이 실패한 경우.
        """
        token = cls.load()

        if token.is_valid():
            return token

        token = cls.request(appconfig=appconfig)

        if not token.is_valid():
            raise RuntimeError("유효한 접근 토큰을 발급받지 못했습니다.")

        token.save()

        return token