# 암호화폐 매수 타이밍 분석 도구

실시간 시장 데이터를 기반으로 암호화폐 매수 시기와 전략을 제공하는 Python 스크립트입니다.

## 주요 기능

### 📊 실시간 데이터 수집
- 여러 거래소(Binance, Coinbase 등)에서 실시간 가격 데이터 수집
- OHLCV 데이터 (시가, 고가, 저가, 종가, 거래량)
- 선물 시장 펀딩비율 및 미결제약정(Open Interest)

### 📈 기술적 지표 계산
- **추세 지표**: SMA(50, 200일), EMA(20, 50, 200일)
- **모멘텀 지표**: RSI(7, 14), MACD, Stochastic
- **변동성 지표**: Bollinger Bands, ATR
- **거래량 지표**: OBV (On-Balance Volume)
- **지지/저항선 자동 탐지**

### 🎯 매수 신호 생성
- 다중 지표 기반 종합 분석
- 신뢰도 점수 (0-100%)
- 리스크 수준 평가 (LOW/MEDIUM/HIGH)
- 구체적인 진입/손절/목표가 제시

### 💰 포지션 플래닝
- 위험 성향별 포지션 크기 조정
- **DCA (Dollar Cost Averaging) 전략**
  - 6주간 분할 매수 계획
  - 매주 정액 투자
- **딥 바잉 (Dip Buying) 전략**
  - 3단계 지지선 기반
  - 하락 시 추가 매수 계획

### 📋 포트폴리오 분석
- 여러 코인 동시 분석
- 신뢰도 기반 자동 비중 조정
- 전체 포트폴리오 최적화

## 설치 방법

### 1. 필수 패키지 설치

```bash
pip install -r requirements.txt
```

또는 개별 설치:

```bash
pip install ccxt pandas ta numpy requests
```

### 2. (선택) 시각화 라이브러리 추가

```bash
pip install matplotlib plotly
```

## 사용 방법

### 기본 사용법: 단일 코인 분석

```bash
python crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate
```

- `--ticker`: 분석할 코인 (BTC, ETH, SOL, XRP 등)
- `--budget`: 투자 예산 (원화 또는 달러)
- `--risk`: 위험 성향
  - `conservative`: 보수적 (최대 10% 포지션)
  - `moderate`: 중립적 (최대 15% 포지션)
  - `aggressive`: 공격적 (최대 20% 포지션)

### 포트폴리오 분석

```bash
python crypto_analyzer.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate
```

여러 코인을 동시에 분석하고 자동으로 비중을 분배합니다.

### 다른 거래소 사용

```bash
python crypto_analyzer.py --ticker BTC --budget 5000000 --exchange coinbase
```

지원하는 거래소: binance, coinbase, kraken, bybit 등 (ccxt 지원 거래소)

### 결과 파일 저장

```bash
python crypto_analyzer.py --ticker BTC --budget 5000000 --output result.json
```

분석 결과를 JSON 파일로 저장합니다.

## 출력 예시

```
======================================================================
  BTC Analysis Report
======================================================================

📊 MARKET OVERVIEW
  Current Price:     $63,450.25
  24h Change:        +2.35%
  24h High/Low:      $64,120.00 / $61,890.00
  24h Volume:        $28,450,123,456
  Trend:             UPTREND

📈 TECHNICAL INDICATORS
  RSI (14):          58.3
  RSI (7):           62.1
  MACD:              245.32 / 198.45
  SMA 50:            $61,234.50
  SMA 200:           $58,123.40
  Bollinger Bands:   $59,850.20 - $67,340.80
  ATR (14):          $1,234.56

💱 DERIVATIVES DATA
  Funding Rate:      0.0085%
  Open Interest:     $15,234,567,890

🎯 KEY LEVELS
  Support:           $62,100.00, $60,500.00, $58,800.00
  Resistance:        $65,200.00, $67,500.00, $70,000.00

🟢 TRADING SIGNAL
  Action:            BUY
  Confidence:        75%
  Risk Level:        LOW

  Reasoning:
    ✓ Strong uptrend: Price above key moving averages
    ✓ RSI neutral (58.3): Healthy range for entry
    ✓ MACD bullish: Positive momentum
    ✓ Near support level ($62,100.00): Good risk/reward
    ✓ Neutral funding rate: Balanced market
    ✓ High volume: Strong participation

  Entry Price:       $63,450.25
  Stop Loss:         $60,982.13 (-3.9%)
  Take Profit:
    TP1:            $67,152.44 (+5.8%)
    TP2:            $69,620.56 (+9.7%)
    TP3:            $73,322.75 (+15.6%)

💰 POSITION PLAN
  Total Allocation:  $750,000.00
  Risk per Trade:    3.9%

  Immediate Buy:     $75,000.00

  DCA Strategy:
    Total:           $450,000.00
    Frequency:       Weekly
    Periods:         6
    Per Period:      $75,000.00

  Dip Buying:
    Total:           $300,000.00
    Levels:
      Tier 1: $62,100.00 (-2.1%) - $150,000.00
      Tier 2: $60,500.00 (-4.6%) - $105,000.00
      Tier 3: $58,800.00 (-7.3%) - $45,000.00

======================================================================
```

## 분석 로직

### 신호 점수 계산 (0-100)

기본 점수 50에서 시작하여 다음 요소들을 평가:

1. **추세 분석** (±15점)
   - 상승추세: +15
   - 하락추세: -15
   
2. **RSI 분석** (±20점)
   - 과매도(<30): +20
   - 과매수(>70): -20
   - 중립(40-60): +10

3. **MACD** (±10점)
   - 골든크로스: +10
   - 데드크로스: -10

4. **볼린저 밴드** (±15점)
   - 하단 근처(<20%): +15
   - 상단 근처(>80%): -15

5. **지지/저항선** (±12점)
   - 지지선 근처(5% 이내): +12
   - 저항선 근처(3% 이내): -12

6. **펀딩비** (±15점)
   - 높은 펀딩비(>2%): -15 (롱 과밀)
   - 음수 펀딩비(<-1%): +10 (숏 스퀴즈 가능성)
   - 중립: +5

7. **거래량** (±8점)
   - 평균 대비 1.5배 이상: +8
   - 평균 대비 0.5배 이하: -5

### 행동 결정

- **70점 이상**: BUY (매수)
- **55-69점**: CAUTION (신중한 매수)
- **40-54점**: WAIT (대기)
- **40점 미만**: WAIT (위험, 매수 금지)

## 위험 성향별 전략

### Conservative (보수적)
- 최대 포지션: 10%
- DCA 비율: 70%
- Dip 비율: 30%
- 포트폴리오: BTC 60%, ETH 30%, XRP 5%, SOL 5%

### Moderate (중립)
- 최대 포지션: 15%
- DCA 비율: 60%
- Dip 비율: 40%
- 포트폴리오: BTC 45%, ETH 35%, XRP 10%, SOL 10%

### Aggressive (공격적)
- 최대 포지션: 20%
- DCA 비율: 50%
- Dip 비율: 50%
- 포트폴리오: BTC 35%, ETH 35%, XRP 15%, SOL 15%

## 주의사항

⚠️ **이 도구는 교육 목적으로 제공됩니다**

- 실제 투자 결정은 반드시 자신의 판단과 책임 하에 하세요
- 과거 데이터와 기술적 지표가 미래 수익을 보장하지 않습니다
- 암호화폐는 변동성이 매우 크므로 손실 위험이 있습니다
- 투자 전 충분한 리서치와 전문가 상담을 권장합니다

## 개선 계획

- [ ] 온체인 메트릭 추가 (MVRV, SOPR, NUPL)
- [ ] ETF 플로우 데이터 통합
- [ ] 웹 대시보드 구축
- [ ] 알림 시스템 (텔레그램, 이메일)
- [ ] 백테스팅 기능
- [ ] 실시간 모니터링 모드
- [ ] 다중 거래소 가격 비교
- [ ] 자동 매매 연동 (선택적)

## 기술 스택

- **Python 3.8+**
- **ccxt**: 거래소 API 통합
- **pandas**: 데이터 처리
- **ta**: 기술적 지표 계산
- **numpy**: 수치 연산

## 라이선스

MIT License

## 기여

버그 리포트, 기능 제안, Pull Request 환영합니다!

## 문의

이슈 트래커를 통해 문의해주세요.
