# StockAutoTrade
수익 창출을 목표로 다양한 AI 및 통계적 방법론을 적용·검증하며, 연구개발 역량을 축적하는 자동매매 시스템 개발 프로젝트.

## 관련 링크
- [한국투자증권 Open API 개발자센터](https://apiportal.koreainvestment.com/intro)
- [StockAutoTrade GitHub 저장소](https://github.com/kim-cheolhyeon/StockAutoTrade)

## 프로젝트 구조
```
StockAutoTrade/
├── kis/                    # 한국투자증권 Open API
│   ├── __init__.py
│   ├── config.py           # API 환경 설정
│   ├── auth.py             # 접근 토큰 발급 및 관리
│   ├── client.py           # HTTP 요청 및 응답 처리
│   └── prices.py           # 주가 데이터 조회
├── models/                 # 공통 데이터 모델 및 타입
│   ├── __init__.py
│   ├── candle.py           # Candle, Candles
│   └── interval.py         # Interval
├── storage/                # 데이터 저장 및 조회
│   ├── __init__.py
│   └── storage.py          # CSVCandleStorage
├── data/                   # 수집 데이터
│   └── candles/            # 캔들 데이터 저장 경로
├── main.py                 # 프로그램 실행 진입점
├── test.ipynb              # 기능 개발 및 테스트
├── .env                    # 환경 변수
├── .gitignore              # Git 추적 제외 설정
├── access_token.json       # 접근 토큰 저장
└── README.md               # 프로젝트 설명
```

## 커밋 규칙

- 한 커밋에는 하나의 목적에 해당하는 변경만 담는다.
- 커밋 메시지는 `type: 변경 내용` 형식으로 작성한다.
- 변경 내용은 한국어로 간단하고 구체적으로 적는다.

### 타입

- `feat`: 기능 추가
- `fix`: 오류 수정
- `refactor`: 동작을 바꾸지 않는 코드 구조 개선
- `docs`: 문서 수정
- `test`: 테스트 추가 또는 수정
- `chore`: 설정이나 개발 환경 정리
- `remove`: 삭제

### 예시

- `feat: 한국투자증권 시세 조회 추가`
- `fix: 주문 수량 계산 오류 수정`
- `docs: 설치 방법 수정`
- `refactor: API 요청 코드 정리`

API 키, 비밀번호, 계좌번호 등 민감한 정보는 커밋하지 않는다.