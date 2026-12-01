import os

from dotenv import load_dotenv

from dataclasses import dataclass

from typing import Self


@dataclass(frozen=True)
class AppConfig:
    """
    환경 변수에서 한국투자증권 API 접속에 필요한 정보를 불러오고 관리하는 클래스

    Attributes
    ----------
    appkey: str
        한국투자증권 API 애플리케이션 키
    appsecret: str
        한국투자증권 API 애플리케이션 시크릿 키
    custtype: str
        고객 유형 (P: 개인, B: 법인)
    BASE_URL: str
        한국투자증권 실전투자 API의 기본 URL
    """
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