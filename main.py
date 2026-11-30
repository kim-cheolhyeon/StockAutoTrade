import os
from dotenv import load_dotenv

from dataclasses import dataclass

from typing import Self

@dataclass(frozen=True)
class AppConfig:
    APPKEY: str
    APPSECRET: str
    CUSTTYPE: str

    BASE_URL =  "https://openapi.koreainvestment.com:9443"

    @classmethod
    def from_env(cls) -> Self:
        load_dotenv()

        APPKEY = os.getenv("APPKEY")
        APPSECRET = os.getenv("APPSECRET")
        CUSTTYPE = os.getenv("CUSTTYPE")

        if not APPKEY or not APPSECRET or not CUSTTYPE:
            raise ValueError(".env에 APPKEY, APPSECRET, CUSTTYPE를 설정해 주세요.")

        return cls(APPKEY=APPKEY, APPSECRET=APPSECRET, CUSTTYPE=CUSTTYPE)