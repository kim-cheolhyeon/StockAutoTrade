import os
from dotenv import load_dotenv

load_dotenv()

APPKEY = os.getenv("APPKEY")
APPSECRET = os.getenv("APPSECRET")
CUSTTYPE = os.getenv("CUSTTYPE")