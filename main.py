import os
from pathlib import Path
from dotenv import load_dotenv

from dataclasses import dataclass

from typing import Self

from datetime import timedelta, datetime

import json

import requests

@dataclass(frozen=True)
class AppConfig:
    appkey: str
    appsecret: str
    custtype: str

    BASE_URL =  "https://openapi.koreainvestment.com:9443"

    @classmethod
    def from_env(cls) -> Self:
        load_dotenv()

        appkey = os.getenv("APPKEY")
        appsecret = os.getenv("APPSECRET")
        custtype = os.getenv("CUSTTYPE")

        if not appkey or not appsecret or not custtype:
            raise ValueError(".env에 APPKEY, APPSECRET, CUSTTYPE를 설정해 주세요.")

        return cls(appkey=appkey, appsecret=appsecret, custtype=custtype)

@dataclass
class AccessToken:
    """
    한국투자증권 API 접근 토큰을 관리.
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
        URL = appconfig.BASE_URL + "/oauth2/tokenP"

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


        Parameters
        ----------
        appconfig: AppConfig
            환경 변수 불러온 AppConfig객체

        Returns
        -------
        Self


        Raises
        ------
        RuntimeError
            저장된 토큰이 유효하지 않고, 발급도 실패한 경우
        """
        token = cls.load()

        if token.is_valid():
            return token

        token = cls.request(appconfig=appconfig)

        if token.is_valid():
            raise RuntimeError("유효한 접근 토큰을 발급받지 못했습니다.")

        token.save()

        return token